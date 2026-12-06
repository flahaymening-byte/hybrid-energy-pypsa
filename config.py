"""Configuration for the hybrid PV / wind / fuel-cell / battery / grid model.

All sizes and prices below are EXAMPLE VALUES (placeholders). Replace them with
the values from the MATLAB study (component sizes, prices, irradiance and wind
profiles of the real site) before using results in a publication.
Units: power in kW, energy in kWh, prices in EUR/kWh, time step 1 hour.
"""
import numpy as np

HOURS = 24

# ---- Component sizes (placeholders) -------------------------------------
PV_KWP = 60.0              # PV array peak power
WIND_KW = 20.0             # wind turbine rated power
FUEL_CELL_KW = 20.0        # fuel cell rated power
BATTERY_KW = 25.0          # battery converter rating
BATTERY_KWH = 100.0        # battery energy capacity
BATTERY_EFF = 0.95         # one-way efficiency (charge and discharge)
GRID_LIMIT_KW = 40.0       # import/export limit at the point of connection

# ---- Prices (placeholders) ----------------------------------------------
PRICE_GRID_IMPORT = 0.20   # EUR/kWh
PRICE_GRID_EXPORT = 0.08   # EUR/kWh (feed-in)
COST_FUEL_CELL = 0.30      # EUR/kWh (hydrogen cost)
COST_UNSERVED = 10.0       # EUR/kWh, value of lost load

# ---- Distribution grid for the pandapower check (placeholders) ----------
MV_KV = 20.0
LV_KV = 0.4
TRAFO_KVA = 250.0
CABLE_LENGTH_KM = 0.3
CABLE_TYPE = "NAYY 4x150 SE"

hours = np.arange(HOURS)


def load_profile():
    """Site demand: night base ~22 kW, daytime plateau, evening peak 50 kW."""
    base = 22 + 18 * np.exp(-((hours - 12) / 4.0) ** 2) + 28 * np.exp(-((hours - 19) / 2.0) ** 2)
    return np.clip(base, 0, 50.0)


def pv_profile(sunny=True):
    """Per-unit PV output (bell curve between 6 h and 19 h)."""
    shape = np.clip(np.sin(np.pi * (hours - 6) / 13), 0, None)
    return shape * (0.85 if sunny else 0.20)


def wind_profile(sunny=True):
    """Per-unit wind output; the worst case is a calm day."""
    if sunny:
        return np.clip(0.35 + 0.15 * np.sin(2 * np.pi * (hours - 3) / 24), 0, 1)
    return np.full(HOURS, 0.08)


SCENARIOS = {
    "sunny_grid":  {"sunny": True,  "grid": True,  "title": "Sunny day, grid-connected"},
    "worst_grid":  {"sunny": False, "grid": True,  "title": "Worst case, grid-connected"},
    "worst_island": {"sunny": False, "grid": False, "title": "Worst case, islanded"},
}
