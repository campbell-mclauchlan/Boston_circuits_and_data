# Boston 20260717 Bell-fidelity

This package contains the Boston lattice-surgery data used for the Bell-fidelity analyses.

The standard-code workbook covers both d=3, combined 3x6 placements: `28+87` and `47+108`.  It uses a PyMatching logical-gap filter.  The saved table uses BeliefMatching for the \<XX\> and \<ZZ\> observables  and PyMatching for the gap score.

The dynamic-code workbook covers the dynamic compass code 47+108 4x3-per-patch experiment, which is the combined 4x6 surgery region. BeliefMatching BP convergence was used for post-selection.

## Data

`data/results/` holds all 128 downloaded IBM result pickles for each selected experiment.  `data/bundles/` holds the submitted transpiled QPY, readout Stim, decoder Stim, and per-circuit metadata for each experiment.  The decoder Stim circuits are retained separately because they carry the detector/observable definitions used in analysis.

The notebooks carry out the raw-data analysis:

- `notebooks/standard_3x6_pymatching_gap.ipynb` reads every bundled result
  pickle at both standard locations, decodes the ZZ and XX channels with
  PyMatching, scans the logical gap, and writes
  `outputs/tables/standard_3x6_pymatching_gap_*_from_results.csv`.
- `notebooks/dynamic_4x6_bp_convergence.ipynb` reads the dynamic result
  pickles, runs BeliefMatching shot-by-shot, and writes
  `outputs/tables/dynamic_4x6_bp_convergence_*_from_results.csv`. It defaults
  to the 16-repeat diagnostic subset used for the convergence reference; set
  `MAX_RESULT_FILES = None` in the first code cell to analyse all 128 repeats.

`notebooks/standalone_decode_common.py` is a helper for the Qiskit-bitstring ordering, Stim conversion, and leakage masks. It imports no code from the HeavyHex repository.

## Figures

The paper figures are drawn from the four `*_paper_source.csv` tables in the shared
`Lattice_surgery/tables/` folder, and are written to `outputs/figures/`:
`standard_28_47_clean_pre_gap_paper_modified` (3x3 Bell fidelity vs logical-gap threshold),
`dynamic_4x3_bp_convergence_paper` (4x3 Bell fidelity with the BP-convergence filter), and
`standard_28_87_gap_heatmap_paper_modified` / `standard_47_108_gap_heatmap_paper_modified`
(pre-filter by gap-threshold heat maps), each as PDF and PNG. The notebooks' tables
(`*_from_results.csv`) and the reference tables are in `outputs/tables/`.
Regenerate the figures with:

```bash
python scripts/plot_bell_fidelity_figures.py
```

The package pins the runtime dependencies in `requirements.txt`.
