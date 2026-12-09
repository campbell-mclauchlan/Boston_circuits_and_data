#!/usr/bin/env python3
"""Create the grouped teleport-success and logical-gap-yield bar chart
(teleport_no_prefilter_correlated_gap_bars) from the CSV tables in Lattice_surgery/tables/."""

from __future__ import annotations

import os
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = PACKAGE_ROOT.parent / "tables"             # Lattice_surgery/tables
FIGURE_DIR = PACKAGE_ROOT / "outputs" / "figures"
os.environ.setdefault("MPLCONFIGDIR", str(PACKAGE_ROOT / ".matplotlib_cache"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

STATE_ORDER = ("+", "-", "0", "1")
STATE_LABELS = {"+": r"$|+\rangle$", "-": r"$|-\rangle$", "0": r"$|0\rangle$", "1": r"$|1\rangle$"}
STATE_COLORS = {"+": "#0072B2", "-": "#56B4E9", "0": "#D55E00", "1": "#009E73"}


def main() -> None:
    summary = pd.read_csv(TABLE_DIR / "teleport_no_prefilter_correlated_gap_bars_plot_by_state.csv",
                          dtype={"teleport_state": str})
    average = pd.read_csv(TABLE_DIR / "teleport_no_prefilter_correlated_gap_bars_plot_average_survival.csv")
    thresholds = sorted(summary["threshold"].unique())
    x = np.arange(len(thresholds))
    width = 0.18

    fig, ax = plt.subplots(figsize=(12.8, 6.4))
    for index, state in enumerate(STATE_ORDER):
        part = summary[summary["teleport_state"].eq(state)].set_index("threshold").reindex(thresholds)
        offset = (index - (len(STATE_ORDER) - 1) / 2.0) * width
        ax.bar(x + offset, part["logical_success_pct"], width=width, color=STATE_COLORS[state],
               edgecolor="white", linewidth=0.7, label=STATE_LABELS[state], zorder=3)
        ax.errorbar(x + offset, part["logical_success_pct"], yerr=part["logical_success_se_pct"],
                    fmt="none", ecolor="#222222", elinewidth=0.8, capsize=2, zorder=4)

    # shots surviving the gap filter, as a percentage of all shots (all four states pooled)
    ax_yield = ax.twinx()
    ax_yield.plot(x, average.set_index("threshold").reindex(thresholds)["surviving_after_prefilter_pct"],
                  color="#4D4D4D", marker="o", linewidth=2.2, markersize=5.0, label="_nolegend_", zorder=5)

    ax.set_xticks(x)
    ax.set_xticklabels([f"{value:g}" for value in thresholds], fontsize=15)
    ax.set_xlabel("Correlated PyMatching logical-gap threshold", fontsize=17)
    ax.set_ylabel("Success rate %", fontsize=17)
    ax_yield.set_ylabel("Yield (%)", fontsize=17)
    ax.tick_params(axis="y", labelsize=15)
    ax_yield.tick_params(axis="y", labelsize=15)
    ax.set_ylim(max(0.0, float(np.floor(summary["logical_success_pct"].min() - 1.0))), 100.0)
    ax_yield.set_ylim(0.0, 100.0)
    ax.grid(axis="y", color="0.88", linewidth=0.8, zorder=1)
    ax.set_title("Teleportation protocol, Correlated PyMatching", fontsize=18)
    ax.legend(loc="upper left", bbox_to_anchor=(0.02, 94.0), bbox_transform=ax.get_yaxis_transform(),
              ncol=2, frameon=True, framealpha=0.88, facecolor="white", edgecolor="0.85", fontsize=14)
    fig.tight_layout()

    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    stem = "teleport_no_prefilter_correlated_gap_bars"
    fig.savefig(FIGURE_DIR / f"{stem}.png", dpi=240, bbox_inches="tight")
    fig.savefig(FIGURE_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {FIGURE_DIR / stem}.pdf")


if __name__ == "__main__":
    main()
