"""Figures: hourly dispatch per scenario and grid-connection impact."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import os

import config as c

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)

COLORS = {"PV": "#E8A33D", "wind": "#3D85C6", "fuel_cell": "#6AA84F",
          "battery": "#8E7CC3", "grid": "#7F7F7F", "unserved": "#CC0000"}


def dispatch_figure():
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), sharey=True)
    for ax, (sc, s) in zip(axes, c.SCENARIOS.items()):
        d = pd.read_csv(f"results/dispatch_{sc}.csv", index_col=0)
        pos = {k: d[k].clip(lower=0) for k in COLORS}
        neg = {k: d[k].clip(upper=0) for k in ("battery", "grid")}
        ax.stackplot(d.index, *pos.values(), labels=pos.keys(),
                     colors=COLORS.values(), alpha=0.85, step="post")
        ax.stackplot(d.index, *neg.values(), colors=[COLORS["battery"], COLORS["grid"]],
                     alpha=0.45, step="post")
        ax.step(d.index, d["load"], where="post", color="black", lw=1.8, label="load")
        ax.axhline(0, color="black", lw=0.6)
        ax.set_title(s["title"]); ax.set_xlabel("Hour of day"); ax.set_xlim(0, 23)
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("Power (kW)  —  below zero: charging / export")
    axes[0].legend(loc="upper left", fontsize=8, ncol=2)
    fig.tight_layout(); fig.savefig("figures/fig_dispatch.png", dpi=150)


def grid_figure():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
    for sc, s in c.SCENARIOS.items():
        if not s["grid"]:
            continue
        r = pd.read_csv(f"results/grid_check_{sc}.csv", index_col=0)
        a1.plot(r.index, r.v_pcc_pu, marker="o", ms=3, label=s["title"])
        a2.plot(r.index, r.trafo_loading_pct, marker="o", ms=3, label=s["title"])
    a1.axhspan(0.95, 1.05, color="green", alpha=0.08, label="±5 % band")
    a1.set_ylabel("Voltage at PCC (pu)"); a2.set_ylabel("Transformer loading (%)")
    for a in (a1, a2):
        a.set_xlabel("Hour of day"); a.grid(alpha=0.3); a.legend(fontsize=8)
    fig.tight_layout(); fig.savefig("figures/fig_grid_impact.png", dpi=150)


if __name__ == "__main__":
    dispatch_figure(); grid_figure()
