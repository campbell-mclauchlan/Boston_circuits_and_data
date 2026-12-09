#!/usr/bin/env python3
"""Regenerate the lattice-surgery Bell-fidelity paper figures from the CSV tables in Lattice_surgery/tables/.

Writes, to outputs/figures/ (PDF + PNG), the figures used in the paper:

* standard_28_47_clean_pre_gap_paper_modified  -- Fig. 9(a): 3x3 Bell fidelity vs logical-gap threshold
* dynamic_4x3_bp_convergence_paper             -- Fig. 9(b): 4x3 Bell fidelity, BP-convergence filter
* standard_28_87_gap_heatmap_paper_modified    -- appendix heat map, start location 28
* standard_47_108_gap_heatmap_paper_modified   -- appendix heat map, start location 47
"""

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
from matplotlib import font_manager
from matplotlib.colors import BoundaryNorm, ListedColormap


def _use_computer_modern() -> None:
    """Typeset in Computer Modern: CMU Serif if installed, else matplotlib's bundled cmr10."""
    for font_dir in (Path.home() / "Library" / "Fonts", Path("/Library/Fonts"),
                     Path("/usr/share/fonts"), Path.home() / ".fonts",
                     Path.home() / ".local" / "share" / "fonts"):
        if font_dir.exists():
            for font_file in font_dir.rglob("cmun*.ttf"):
                try:
                    font_manager.fontManager.addfont(str(font_file))
                except Exception:
                    pass
    cmu = "CMU Serif" in {f.name for f in font_manager.fontManager.ttflist}
    matplotlib.rcParams.update({
        "font.family": "serif",
        "font.serif": (["CMU Serif"] if cmu else []) + ["cmr10", "DejaVu Serif"],
        "mathtext.fontset": "cm",            # Computer Modern for $...$
        "axes.formatter.use_mathtext": True,
        "axes.unicode_minus": False,         # Computer Modern has no unicode-minus glyph
    })


_use_computer_modern()

BLUE = "#206FCE"
GREEN = "#49AB7F"

HEATMAP_BASE_FILTERS = (
    "none",
    "clean_state",
    "pre_majority",
    "clean_state_plus_pre_majority",
)
HEATMAP_FILTER_LABELS = {
    "none": "No pre-selection",
    "clean_state": "Clean state",
    "pre_majority": "Leakage pre-selection",
    "clean_state_plus_pre_majority": "State and leakage",
}
HEATMAP_CMAP = ListedColormap(["#FFFFFF", "#D9C77A", "#8FC7B5", "#2C6F9F"])
HEATMAP_NORM = BoundaryNorm([0.0, 0.85, 0.90, 0.95, 1.01], HEATMAP_CMAP.N)


def _save(fig: plt.Figure, stem: str) -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_DIR / f"{stem}.png", dpi=240, bbox_inches="tight")
    fig.savefig(FIGURE_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_standard_gap_scan() -> None:
    """Fig. 9(a): 3x3 codes at start location 28, after the state and leakage pre-selection filters."""
    data = pd.read_csv(TABLE_DIR / "standard_28_47_clean_pre_gap_paper_source.csv")
    loc = data[data["location"].eq("28+87")].set_index("gap_threshold")
    gaps = sorted(loc.index.unique())
    x = np.arange(len(gaps), dtype=float)
    bar_width = 0.72
    upper = [float(loc.loc[gap, "F_upper_xxzz"]) for gap in gaps]
    lower = [float(loc.loc[gap, "F_lower_xxzz"]) for gap in gaps]
    yields = [float(loc.loc[gap, "relative_yield_after_gap_pct"]) for gap in gaps]
    activity = [float(loc.loc[gap, "detectors_per_accepted_shot_per_round"]) for gap in gaps]

    fig, ax_fid = plt.subplots(figsize=(12.8, 5.8))
    ax_yield = ax_fid.twinx()
    ax_fid.bar(x, upper, width=bar_width, color=BLUE, alpha=0.28, edgecolor=BLUE,
               linewidth=1.2, label="Bell fidelity upper bound", zorder=2)
    ax_fid.bar(x, lower, width=bar_width * 0.85, color=BLUE, alpha=0.92,
               label="Bell fidelity lower bound", zorder=3)
    # detector violations per accepted shot per round, printed on the bars
    for xpos, value in zip(x, activity, strict=True):
        ax_fid.text(xpos, 0.7465, f"{value:.2f}", ha="center", va="bottom", rotation=90,
                    fontsize=15, color="white", fontweight="bold", zorder=5)
    ax_yield.plot(x, yields, color=GREEN, marker="o", markersize=5.8, linewidth=1.9,
                  label="Yield after gap filtering", zorder=4)

    ax_fid.set_title(r"$3\times 3$ lattice surgery, after pre-selection filters", fontsize=18, pad=12)
    ax_fid.set_xlabel("PyMatching logical-gap threshold", fontsize=16)
    ax_fid.set_ylabel("Bell fidelity", fontsize=18)
    ax_yield.set_ylabel("Yield after gap filtering (%)", fontsize=18)
    ax_fid.set_xticks(x)
    ax_fid.set_xticklabels([str(int(gap)) for gap in gaps], fontsize=14)
    ax_fid.set_ylim(0.74, 1.0)
    ax_yield.set_ylim(0, 100)
    ax_fid.tick_params(axis="y", labelsize=16)
    ax_yield.tick_params(axis="y", labelsize=16)
    ax_fid.grid(axis="y", alpha=0.18, linewidth=0.8)

    handles_fid, labels_fid = ax_fid.get_legend_handles_labels()
    handles_yield, labels_yield = ax_yield.get_legend_handles_labels()
    ax_fid.legend(handles_fid + handles_yield, labels_fid + labels_yield, loc="upper left",
                  bbox_to_anchor=(0.055, 0.77), frameon=True, framealpha=0.95, fontsize=15, ncol=1)
    fig.tight_layout()
    _save(fig, "standard_28_47_clean_pre_gap_paper_modified")


def plot_dynamic_bp_convergence() -> None:
    """Fig. 9(b): 4x3 dynamic compass code, with and without the BP-convergence filter."""
    df = pd.read_csv(TABLE_DIR / "dynamic_4x3_bp_convergence_paper_source.csv").sort_values("order")
    labels = {"none": "Raw Belief", "none_plus_bp_converged": "BP converged"}
    x = np.arange(len(df))

    fig, ax = plt.subplots(figsize=(5.8, 4.8))
    ax.bar(x, df["F_upper_xxzz"], width=0.62, color=BLUE, alpha=0.26, edgecolor="#426B7A",
           linewidth=1.2, label="Upper bound", zorder=2)
    ax.bar(x, df["F_lower_xxzz"], width=0.42, color=BLUE, alpha=0.94, label="Lower bound", zorder=3)
    for xpos, value in zip(x, df["F_lower_xxzz"], strict=True):
        ax.text(xpos, value + 0.006, f"{value:.3f}", ha="center", va="bottom", fontsize=14)
    for xpos, value in zip(x, df["detectors_per_accepted_shot_per_round"], strict=True):
        if np.isfinite(value):
            ax.text(xpos, 0.055, f"{value:.2f}", ha="center", va="bottom", rotation=90,
                    fontsize=18, color="white", fontweight="bold", zorder=5)

    ax.set_xticks(x)
    ax.set_xticklabels([f"{labels[value]}\n{yield_pct:.1f}% yield"
                        for value, yield_pct in zip(df["filter"], df["mean_all_channel_yield_pct"], strict=True)],
                       fontsize=13)
    ax.set_ylabel("Bell fidelity", fontsize=15)
    ax.set_ylim(0.0, 1.0)
    ax.set_title(r"$4\times 3$ lattice surgery", fontsize=16, pad=10)
    ax.tick_params(axis="y", labelsize=13)
    ax.grid(axis="y", alpha=0.18, linewidth=0.8, zorder=1)
    ax.spines["top"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, framealpha=0.95, fontsize=11)
    fig.tight_layout()
    _save(fig, "dynamic_4x3_bp_convergence_paper")


def plot_gap_heatmap(table_name: str, title: str, stem: str) -> None:
    """Appendix heat maps: lower-bound Bell fidelity and total yield per pre-filter and gap threshold."""
    data = pd.read_csv(TABLE_DIR / table_name)
    thresholds = sorted(data["gap_threshold"].unique())
    matrix = np.full((len(HEATMAP_BASE_FILTERS), len(thresholds)), np.nan)
    labels = [["" for _ in thresholds] for _ in HEATMAP_BASE_FILTERS]
    for _, row in data.iterrows():
        if row["base_filter"] not in HEATMAP_BASE_FILTERS:
            continue
        i = HEATMAP_BASE_FILTERS.index(row["base_filter"])
        j = thresholds.index(row["gap_threshold"])
        fidelity, yield_pct = float(row["F_lower_xxzz"]), float(row["mean_det_yield_pct"])
        matrix[i, j] = fidelity
        labels[i][j] = f"{fidelity:.3f}\n{yield_pct:.1f}%"

    fig, ax = plt.subplots(figsize=(10.8, 3.8))
    image = ax.imshow(matrix, cmap=HEATMAP_CMAP, norm=HEATMAP_NORM, aspect="auto")
    ax.set_xticks(range(len(thresholds)))
    ax.set_xticklabels([f"{int(v)}" if float(v).is_integer() else f"{v:g}" for v in thresholds])
    ax.set_yticks(range(len(HEATMAP_BASE_FILTERS)))
    ax.set_yticklabels([HEATMAP_FILTER_LABELS[v] for v in HEATMAP_BASE_FILTERS], fontsize=14)
    ax.set_xlabel("PyMatching logical-gap threshold", fontsize=14)
    ax.set_title(title, fontsize=15, pad=10)
    for i in range(len(HEATMAP_BASE_FILTERS)):
        for j in range(len(thresholds)):
            if labels[i][j]:
                ax.text(j, i, labels[i][j], ha="center", va="center", fontsize=13,
                        color="white" if matrix[i, j] >= 0.95 else "black")

    cbar = fig.colorbar(image, ax=ax, fraction=0.046, pad=0.035)
    bounds = np.asarray(HEATMAP_NORM.boundaries)
    cbar.set_ticks(0.5 * (bounds[:-1] + bounds[1:]))      # one label centred on each colour band
    cbar.set_ticklabels(["<85%", "85-90%", "90-95%", "95%+"])
    cbar.ax.tick_params(which="both", length=0)
    fig.tight_layout()
    _save(fig, stem)


def main() -> None:
    plot_standard_gap_scan()
    plot_dynamic_bp_convergence()
    plot_gap_heatmap("standard_28_87_gap_heatmap_paper_source.csv",
                     r"$3\times 3$ Lattice surgery, Start location: 28",
                     "standard_28_87_gap_heatmap_paper_modified")
    plot_gap_heatmap("standard_47_108_gap_heatmap_paper_source.csv",
                     r"$3\times 3$ Lattice surgery, Start location: 47",
                     "standard_47_108_gap_heatmap_paper_modified")
    print(f"Wrote lattice figures to {FIGURE_DIR}")


if __name__ == "__main__":
    main()
