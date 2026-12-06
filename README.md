# Hybrid PV / Wind / Fuel-Cell / Battery / Grid System — Open-Source Model

An open-source Python model of a hybrid renewable energy system, built with
[PyPSA](https://pypsa.org) (least-cost hourly dispatch) and
[pandapower](https://www.pandapower.org) (power-flow check of the grid connection).

It goes with an ongoing research paper on a hybrid system that supplies up to
**50 kW on a sunny day and 30 kW in the worst case**. The original study uses a
MATLAB simulation app. This repository rebuilds the system-level analysis with open tools.

> **Important:** the component sizes, prices and weather profiles in `config.py`
> are **example values**. They show how the model works. Replace them with the
> real site data and MATLAB results before you quote any figure.

## What the model does

1. **Dispatch (PyPSA):** for each hour of a 24-hour day, it chooses how much PV,
   wind, fuel cell, battery and grid power to use at the lowest cost while meeting the load.
2. **Grid check (pandapower):** it applies the hourly grid exchange at the point
   of common coupling (PCC), behind a 250 kVA 20/0.4 kV transformer and a 300 m
   LV cable, and reports the PCC voltage and transformer loading.
3. **Figures:** it plots the hourly dispatch and the grid impact.

### System (example values)

| Component | Size |
| --- | --- |
| PV array | 60 kWp |
| Wind turbine | 20 kW |
| Fuel cell | 20 kW |
| Battery | 100 kWh / 25 kW |
| Grid connection limit | 40 kW import/export |
| Transformer | 250 kVA, 20/0.4 kV |
| LV cable | 300 m, NAYY 4x150 |

### Scenarios

| Scenario | Weather | Grid |
| --- | --- | --- |
| `sunny_grid` | Sunny, moderate wind | Connected |
| `worst_grid` | Cloudy, almost no wind | Connected |
| `worst_island` | Cloudy, almost no wind | Disconnected (islanded) |

## Results with the example values

![Hourly dispatch](fig_dispatch.png)

![Grid impact](fig_grid_impact.png)

| Scenario | Load (kWh) | PV (kWh) | Wind (kWh) | Fuel cell (kWh) | Grid import (kWh) | Grid export (kWh) | Unserved (kWh) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sunny, connected | 754 | 420 | 168 | 0 | 206 | 30 | 0 |
| Worst case, connected | 754 | 99 | 38 | 0 | 618 | 0 | 0 |
| Worst case, islanded | 754 | 99 | 38 | 480 | 0 | 0 | 137 |

- **Connected:** the load is always met. The PCC voltage stays between
  0.982 and 1.006 pu, and the transformer is loaded at no more than 16.5 %.
- **Islanded worst case:** the fuel cell runs at its full 20 kW all day, and
  137 kWh still goes unserved (up to 28 kW at the evening peak). With these
  example sizes, islanded operation would need about 50 kW of firm capacity
  (a larger fuel cell) or much more storage.

## How to run

Requires Python 3.10+.

```bash
pip install -r requirements.txt
./run_all.sh
```

Tables go to `results/` and figures to `figures/`. To use your own data,
edit `config.py`: the sizes, prices and the `load_profile`, `pv_profile`
and `wind_profile` functions (they can read hourly CSV data instead).

## Files

| File | Role |
| --- | --- |
| `config.py` | Sizes, prices, profiles and scenarios |
| `dispatch_pypsa.py` | Least-cost hourly dispatch with PyPSA |
| `grid_check_pandapower.py` | Hourly power flow of the grid connection |
| `plots.py` | Figures |
| `run_all.sh` | Runs everything in order |

## Author

**Aymen FLAH**, Associate Professor in Electrical Engineering
National School of Engineers of Gabès (ENIG), University of Gabès, Tunisia ·
Researcher, CEET, VŠB – Technical University of Ostrava, Czech Republic

[Scopus](https://www.scopus.com/authid/detail.uri?authorId=55247309600) ·
[ResearchGate](https://www.researchgate.net/profile/Aymen_Flah) ·
[LinkedIn](https://tn.linkedin.com/in/flah-aymen-71057b3a)

## License

MIT. See `LICENSE`. If you use this model, please cite it (see `CITATION.cff`).
