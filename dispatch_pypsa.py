"""Least-cost hourly dispatch of the hybrid system with PyPSA (one LV bus)."""
import pandas as pd
import pypsa

import os

import config as c

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)


def build_network(scenario):
    s = c.SCENARIOS[scenario]
    n = pypsa.Network()
    n.set_snapshots(pd.RangeIndex(c.HOURS, name="hour"))
    n.add("Bus", "LV", carrier="AC")
    n.add("Load", "site_load", bus="LV", p_set=c.load_profile())

    n.add("Generator", "PV", bus="LV", p_nom=c.PV_KWP,
          p_max_pu=c.pv_profile(s["sunny"]), marginal_cost=0.0)
    n.add("Generator", "wind", bus="LV", p_nom=c.WIND_KW,
          p_max_pu=c.wind_profile(s["sunny"]), marginal_cost=0.0)
    n.add("Generator", "fuel_cell", bus="LV", p_nom=c.FUEL_CELL_KW,
          marginal_cost=c.COST_FUEL_CELL)
    n.add("StorageUnit", "battery", bus="LV", p_nom=c.BATTERY_KW,
          max_hours=c.BATTERY_KWH / c.BATTERY_KW,
          efficiency_store=c.BATTERY_EFF, efficiency_dispatch=c.BATTERY_EFF,
          cyclic_state_of_charge=True, marginal_cost=0.001)

    if s["grid"]:
        n.add("Generator", "grid_import", bus="LV", p_nom=c.GRID_LIMIT_KW,
              marginal_cost=c.PRICE_GRID_IMPORT)
        n.add("Generator", "grid_export", bus="LV", p_nom=c.GRID_LIMIT_KW,
              p_min_pu=-1.0, p_max_pu=0.0, marginal_cost=c.PRICE_GRID_EXPORT)

    # Unserved energy: a costly dummy generator, so the problem stays feasible
    n.add("Generator", "unserved", bus="LV", p_nom=1e3,
          marginal_cost=c.COST_UNSERVED)
    return n


def run(scenario):
    n = build_network(scenario)
    n.optimize(solver_name="highs")
    g = n.generators_t.p
    out = pd.DataFrame({
        "load": n.loads_t.p_set["site_load"],
        "PV": g["PV"], "wind": g["wind"], "fuel_cell": g["fuel_cell"],
        "battery": n.storage_units_t.p["battery"],          # + discharge, - charge
        "battery_soc": n.storage_units_t.state_of_charge["battery"],
        "grid": (g.get("grid_import", 0) + g.get("grid_export", 0)),  # + import
        "unserved": g["unserved"],
    })
    out["pv_curtailed"] = c.PV_KWP * n.generators_t.p_max_pu["PV"] - out["PV"]
    return out


def summary(df):
    return {
        "load_kWh": df["load"].sum(),
        "pv_kWh": df["PV"].sum(),
        "wind_kWh": df["wind"].sum(),
        "fuel_cell_kWh": df["fuel_cell"].sum(),
        "fuel_cell_peak_kW": df["fuel_cell"].max(),
        "grid_import_kWh": df["grid"].clip(lower=0).sum(),
        "grid_export_kWh": -df["grid"].clip(upper=0).sum(),
        "unserved_kWh": df["unserved"].sum(),
        "unserved_peak_kW": df["unserved"].max(),
        "pv_curtailed_kWh": df["pv_curtailed"].sum(),
    }


if __name__ == "__main__":
    rows = {}
    for sc in c.SCENARIOS:
        df = run(sc)
        df.to_csv(f"results/dispatch_{sc}.csv")
        rows[sc] = summary(df)
    table = pd.DataFrame(rows).T.round(1)
    table.to_csv("results/summary.csv")
    print(table.to_string())
