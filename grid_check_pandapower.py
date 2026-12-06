"""Hourly power-flow check of the grid connection with pandapower.

The hybrid plant sits at the end of a LV cable fed by a 20/0.4 kV transformer.
Its hourly exchange with the grid (from the PyPSA dispatch) is applied at the
point of common coupling (PCC); voltage and transformer loading are reported.
"""
import pandas as pd
import pandapower as pp

import os

import config as c

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)


def build_grid():
    net = pp.create_empty_network()
    mv = pp.create_bus(net, vn_kv=c.MV_KV, name="MV")
    lv = pp.create_bus(net, vn_kv=c.LV_KV, name="LV_substation")
    pcc = pp.create_bus(net, vn_kv=c.LV_KV, name="PCC")
    pp.create_ext_grid(net, mv, vm_pu=1.0)
    pp.create_transformer_from_parameters(
        net, mv, lv, sn_mva=c.TRAFO_KVA / 1000, vn_hv_kv=c.MV_KV, vn_lv_kv=c.LV_KV,
        vk_percent=4.0, vkr_percent=1.2, pfe_kw=0.6, i0_percent=0.3, name="T1")
    pp.create_line(net, lv, pcc, length_km=c.CABLE_LENGTH_KM,
                   std_type=c.CABLE_TYPE, name="cable")
    exch = pp.create_load(net, pcc, p_mw=0.0, q_mvar=0.0, name="plant_exchange")
    return net, pcc, exch


def check(dispatch):
    net, pcc, exch = build_grid()
    rows = []
    for h, grid_kw in dispatch["grid"].items():
        net.load.loc[exch, "p_mw"] = float(grid_kw) / 1000.0   # + import = load on grid
        pp.runpp(net)
        rows.append({"hour": h, "grid_kW": grid_kw,
                     "v_pcc_pu": net.res_bus.vm_pu.at[pcc],
                     "trafo_loading_pct": net.res_trafo.loading_percent.iat[0]})
    return pd.DataFrame(rows).set_index("hour")


if __name__ == "__main__":
    for sc, s in c.SCENARIOS.items():
        if not s["grid"]:
            continue
        d = pd.read_csv(f"results/dispatch_{sc}.csv", index_col=0)
        r = check(d)
        r.to_csv(f"results/grid_check_{sc}.csv")
        print(f"{sc}: V_PCC {r.v_pcc_pu.min():.3f}-{r.v_pcc_pu.max():.3f} pu, "
              f"max transformer loading {r.trafo_loading_pct.max():.1f} %")
