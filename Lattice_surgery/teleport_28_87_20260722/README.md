# Boston teleport 28+87 

This package reproduces the correlated-PyMatching analysis of the IBM Boston teleportation experiment run on 22 July 2026.  The source logical qubit was anchored at physical qubit 28 and the destination logical qubit at 87.  The experiment teleported the four cardinal states with `61,440` shots per state (`245,760` shots in total).

## Contents

`data/device_results/` contains the downloaded result pickle.

`data/qpy/20260722_teleport_28_87_highstat_qiskit_transpiled.qpy` are the transpiled QPY circuits submitted to the device.  The raw, pre-transpilation QPY is also included.

`data/stim/` contains the four saved noisy Stim circuits used for decoding. The noise is embedded in those circuits.  `data/metadata/` holds the circuit metadata and noise settings.

`notebooks/teleport_decode_workbook.ipynb` is a short, linear walkthrough. It loads the saved artefacts, runs the decode, and previews the resulting tables.

`scripts/decode_teleport.py` writes the raw, logical-gap, and prefilter-plus- logical-gap tables into `outputs/tables/`.  `scripts/plot_teleport_bars.py` and `scripts/plot_teleport_heatmap.py` read the three `teleport_*.csv` tables in the shared `Lattice_surgery/tables/` folder and write the paper figures to `outputs/figures/`: `teleport_no_prefilter_correlated_gap_bars` and `teleport_correlated_gap_prefilter_state_heatmap_modified` (PDF and PNG).  The values in those tables are identical to the ones in `outputs/tables/teleport_correlated_initial_postselection_by_state.csv`, which `decode_teleport.py` reproduces exactly from the raw device data.

## Run

Create an environment with the versions in `requirements.txt`, then run these
commands from this package directory:

```bash
python scripts/decode_teleport.py
python scripts/plot_teleport_bars.py
python scripts/plot_teleport_heatmap.py
```

The bar chart uses no initial-syndrome prefilter, as in the paper.  The notebook runs the same decode command and is written as a (hopefully) readable guide.

## Decoder definition

The decoder is correlated PyMatching.  For every shot, the analysis forces the logical observable to sector 0 and to sector 1 separately, then decodes both detector patterns.  The logical-gap score is the absolute difference between those two minimum correction weights.  The lower-weight sector is the prediction used for the reported logical success.

The three initial-syndrome prefilters are:

- `source_initial_clean`: the source LQ direct initial syndrome is trivial.
- `all_initial_clean`: the source and destination LQ direct initial syndromes are trivial.
- `initial_plus_first_full_clean`: those initial detectors and the next full detector group are trivial.

The simple noise model used to construct the saved Stim circuits is recorded in `data/metadata/campaign.json`: single-qubit depolarization `0.0005`, two-qubit depolarization `0.003`, and measurement-adjacent/idle channels `0.01` (reset `0.02`). 
