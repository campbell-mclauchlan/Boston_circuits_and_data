#!/usr/bin/env python3
"""Create the four-state, prefilter-by-correlated-gap heatmap
(teleport_correlated_gap_prefilter_state_heatmap_modified) from the CSV tables in Lattice_surgery/tables/."""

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
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Rectangle

ROW_FILTERS = (
    ("none", "No prefilter"),
    ("source_initial_clean", "Source LQ,\ninitial syndrome"),
    ("all_initial_clean", "Source + Dest. LQ,\ninitial syndrome"),
    ("initial_plus_first_full_clean", "Source + Dest. LQ,\ntrivial initial detectors"),
)
# position of each input state inside a cell: (dx, dy) of the quadrant's lower-left corner
QUADRANTS = {"+": (-0.5, -0.5), "0": (0.0, -0.5), "-": (-0.5, 0.0), "1": (0.0, 0.0)}
STATE_LABELS = {"+": r"$|+\rangle$", "0": r"$|0\rangle$", "-": r"$|-\rangle$", "1": r"$|1\rangle$"}
HEATMAP_CMAP = ListedColormap(["#D5D5D5", "#D9C77A", "#8FC7B5", "#2C6F9F"])
HEATMAP_CMAP.set_bad("#D5D5D5")
HEATMAP_NORM = BoundaryNorm([0.0, 0.85, 0.90, 0.95, 1.01], HEATMAP_CMAP.N)


def _value_color(value: float):
    return HEATMAP_CMAP.get_bad() if not np.isfinite(value) else HEATMAP_CMAP(HEATMAP_NORM(value))


def _text_color(value: float) -> str:
    return "white" if np.isfinite(value) and value >= 0.95 else "black"


def _draw_quadrant_key(ax: plt.Axes, *, x: float, y: float) -> None:
    """The four positions inside every cell always correspond to these states."""
    ax.text(x, y - 0.42, "cell key", ha="center", va="center", fontsize=8.4, color="#333333")
    for state, (dx, dy) in QUADRANTS.items():
        ax.add_patch(Rectangle((x + dx * 0.72, y + dy * 0.72), 0.36, 0.36, facecolor="#F7F7F7",
                               edgecolor="#777777", linewidth=0.8, clip_on=False))
        ax.text(x + dx * 0.72 + 0.18, y + dy * 0.72 + 0.18, STATE_LABELS[state], ha="center",
                va="center", fontsize=8.5, clip_on=False)


def main() -> None:
    summary = pd.read_csv(TABLE_DIR / "teleport_correlated_gap_prefilter_state_heatmap.csv", dtype={"input_state": str})
    thresholds = sorted(summary["logical_gap_threshold"].unique())
    row_lookup = {name: index for index, (name, _) in enumerate(ROW_FILTERS)}
    threshold_lookup = {value: index for index, value in enumerate(thresholds)}

    fig, ax = plt.subplots(figsize=(12.8, 4.8))
    ax.set_xlim(-0.5, len(thresholds) - 0.5)
    ax.set_ylim(len(ROW_FILTERS) - 0.5, -0.5)
    ax.set_facecolor("#F7F7F7")

    for _, row in summary.iterrows():
        filter_name, state = str(row["initial_filter"]), str(row["input_state"])
        if filter_name not in row_lookup or state not in QUADRANTS:
            continue
        i, j = row_lookup[filter_name], threshold_lookup[float(row["logical_gap_threshold"])]
        dx, dy = QUADRANTS[state]
        value = float(row["success_rate"])
        ax.add_patch(Rectangle((j + dx, i + dy), 0.5, 0.5, facecolor=_value_color(value),
                               edgecolor="white", linewidth=0.8))
        # success rate (%) with the total yield (%) in brackets
        label = f"{100.0 * value:.1f}\n({float(row['yield_pct']):.1f})" if np.isfinite(value) else "n/a"
        ax.text(j + dx + 0.25, i + dy + 0.25, label, ha="center", va="center", fontsize=8.4,
                linespacing=1.08, color=_text_color(value))

    for x in range(len(thresholds)):
        ax.axvline(x, color="white", linewidth=0.45, alpha=0.9)
    for y in range(len(ROW_FILTERS)):
        ax.axhline(y, color="white", linewidth=0.45, alpha=0.9)
    for i in range(len(ROW_FILTERS)):
        for j in range(len(thresholds)):
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1.0, 1.0, facecolor="none",
                                   edgecolor="#2B2B2B", linewidth=1.25, zorder=6))

    ax.set_xticks(range(len(thresholds)))
    ax.set_xticklabels([f"{value:g}" for value in thresholds], fontsize=12)
    ax.set_yticks(range(len(ROW_FILTERS)))
    ax.set_yticklabels([label for _, label in ROW_FILTERS], fontsize=12)
    ax.set_xlabel("Correlated PyMatching logical-gap threshold", fontsize=13)
    cbar = fig.colorbar(plt.cm.ScalarMappable(norm=HEATMAP_NORM, cmap=HEATMAP_CMAP), ax=ax,
                        fraction=0.04, pad=0.035)
    bounds = np.asarray(HEATMAP_NORM.boundaries)
    cbar.set_ticks(0.5 * (bounds[:-1] + bounds[1:]))      # one label centred on each colour band
    cbar.set_ticklabels(["<85%", "85-90%", "90-95%", "95%+"])
    cbar.ax.tick_params(which="both", length=0)
    cbar.set_label("Success rate", fontsize=12)
    _draw_quadrant_key(ax, x=len(thresholds) - 0.12, y=len(ROW_FILTERS) + 0.52)
    fig.tight_layout()

    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    stem = "teleport_correlated_gap_prefilter_state_heatmap_modified"
    fig.savefig(FIGURE_DIR / f"{stem}.png", dpi=240, bbox_inches="tight")
    fig.savefig(FIGURE_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {FIGURE_DIR / stem}.pdf")


if __name__ == "__main__":
    main()
