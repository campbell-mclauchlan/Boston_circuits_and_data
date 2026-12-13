# Data and figure code: *Error-Corrected Memory and Logic on a Heavy-Hex Superconducting-Qubit Processor*

C. K. McLauchlan, G. M. Nixon, J. M. Drouet, X. C. Kolesnikow, S.-H. Lee, J. Raftery, K. Siva,
S. D. Bartlett, B. J. Brown and R. Harper, [arXiv:2610.11658](https://arxiv.org/abs/2610.11658) (2026).

This repository holds the experimental data, decoded results and stim circuits behind the data figures
of the paper. All experiments ran on the IBM Quantum processor `ibm_boston`. If you use these data or
this code, please cite the paper (see [Citation](#citation)).

- **Memory and stability** (`regenerate_figures.ipynb`, `decode.py`, `data/`, `figures/`): the dynamic
  compass code with and without defective qubits excluded, measured between 2026-05-01 and
  2026-06-19. Included with the calibration and ACES noise data the decoding circuits were built from.
- **Leakage post-selection** (`Fig-16-code/`): the IQ-classified readout and per-shot leakage
  probabilities of the 2026-06-01 7x7 memory experiments, with the notebook that applies the leakage
  post-selection, decodes, and draws Figure 16.
- **Lattice surgery** (`Lattice_surgery/`): Bell-fidelity experiments (2026-07-17) and logical
  teleportation (2026-07-22). Each experiment has its own package with a README, requirements,
  data, decoding code and figures. The tables the figures are drawn from are collected in
  `Lattice_surgery/tables/`.

## Contents

```
regenerate_figures.ipynb   makes the memory and stability figures from data/*/*/decoded/ (seconds)
decode.py                  re-decodes the raw memory data with the stim circuits in data/*/*/circuits/ (optional, hours)
requirements.txt
figures/                   the memory and stability figures, as produced by the notebook
data/<date>/
  noise_models/            IBM-reported calibration snapshots and ACES noise models for that date
  <experiment>/raw/        device measurement records
  <experiment>/circuits/   stim circuits whose detector error models informed each decoder (gzip-compressed pickles)
  <experiment>/decoded/    decoded logical-error counts (what the figures are made from)
Fig-16-code/
  decode.ipynb             post-selects, decodes and fits the 2026-06-01 7x7 memory data; draws Figure 16
  decode_helpers.py        decoding and fitting helpers used by decode.ipynb
  data/                    binarised readout, leakage maxima, stim circuits (stim.gz), decoded results
  figures/                 Figure 16, as produced by decode.ipynb
Lattice_surgery/
  tables/                  the decoded tables the lattice-surgery figures are drawn from
  bell_fidelity_20260717/  Bell fidelity from lattice surgery: 3x3 heavy-hex codes and 4x3 dynamic compass codes
  teleport_28_87_20260722/ logical teleportation between two 3x3 heavy-hex codes
    data/                  device results, submitted circuits (QPY) and decoder stim circuits, metadata
    notebooks/, scripts/   decoding (raw results -> outputs/tables/) and plotting (tables/ -> figures)
    outputs/tables/        tables written by the decoding code
    outputs/figures/       the lattice-surgery figures
additional_raw_data/       further raw device records not used in the figures (see Additional raw data)
```

Cloning the repository downloads about 1.9 GB. Apart from the two 2026-04-24 files in
`additional_raw_data/` (about 80 MB each), no file is larger than 50 MB. Git LFS is not needed.
Run the memory/stability notebook from the top-level folder: `pip install -r requirements.txt`, then
`jupyter lab regenerate_figures.ipynb`. For the lattice-surgery figures, see
[Lattice surgery](#lattice-surgery-lattice_surgery) below. Every output name matches the
manuscript's `\includegraphics` name.

## Figures

**Memory and stability** (made by `regenerate_figures.ipynb`):

| Figure | Output file (`figures/`) | Data |
|---|---|---|
| 2(a), 2(b) | `improvement_comparison_cutoff_0.9_June01_new_colours.pdf`, `State_averaged_survival_curves_comparison_cutoff_0.9_June01_new_colours.pdf` | `2026-06-01/memory_d7` |
| 3 | `May02_dropout_vs_decoder_comparison_line_vertical_newcols.pdf` | `2026-05-02/memory_d7` |
| 4(a), 4(b) | `patch_cdf_BeliefMatching_19_06_combined.pdf`, `d3_vs_d5_by_memory_BeliefMatching_19_06.pdf` | `2026-06-19/memory_patches_d5`, `2026-06-19/memory_d7` |
| 6(a), 6(b) | `stability_cumulative_improvement_round_new_colours5_round30_cutoff_0p7.pdf`, `stability_cumulative_ler_vs_round_cutoff_0p7_new_colours.pdf` | `2026-06-01/stability_d5` |
| 7 | `stability_soft_info_gain_round5_new_colours.pdf` | `2026-06-01/stability_d5` |
| 13 | `dropout_comparison_OLD_Decoded_aces_noise_belief_run_0_paired_bases_stacked.pdf` | `2026-05-01/memory_d7` |
| 14 | `May02_dropout_vs_decoder_comparison_bar_vertical.pdf` | `2026-05-02/memory_d7` |
| 15 | `Dummy_dropout_comparison_stacked.pdf` | `2026-06-01/dummy_defect_d7` |
| 16 | `iq_post_selection_dropout_comparison.pdf` (see note) | `2026-06-01/memory_d7/decoded/post_selection` |
| 17(a), 17(b) | `patch_cdf_BeliefMatching_01_06.pdf`, `d3_vs_d5_by_memory_BeliefMatching_01_06.pdf` | `2026-06-01/memory_patches_d3_d5`, `2026-06-01/memory_d7` |
| 18 | `stability_ler_vs_round_cutoff_0p7.pdf` | `2026-06-01/stability_d5` |

The notebook also prints the headline numbers quoted in the text. The paper's Figure 16 was made by
`Fig-16-code/decode.ipynb` and is `Fig-16-code/figures/iq_post_selection_dropout_comparison.pdf`.
`regenerate_figures.ipynb` redraws it from the same decoded results, with the same numbers but
slightly different layout.

**Lattice surgery** (made by the plotting scripts in each package):

| Figure | Output file | Table (`Lattice_surgery/tables/`) |
|---|---|---|
| 9(a) | `Lattice_surgery/bell_fidelity_20260717/outputs/figures/standard_28_47_clean_pre_gap_paper_modified.pdf` | `standard_28_47_clean_pre_gap_paper_source.csv` (3x3 codes, start location 28) |
| 9(b) | `Lattice_surgery/bell_fidelity_20260717/outputs/figures/dynamic_4x3_bp_convergence_paper.pdf` | `dynamic_4x3_bp_convergence_paper_source.csv` (4x3 codes, start location 47) |
| 19 | `Lattice_surgery/bell_fidelity_20260717/outputs/figures/standard_28_87_gap_heatmap_paper_modified.pdf`, `standard_47_108_gap_heatmap_paper_modified.pdf` | `standard_28_87_gap_heatmap_paper_source.csv`, `standard_47_108_gap_heatmap_paper_source.csv` |
| 20(a) | `Lattice_surgery/teleport_28_87_20260722/outputs/figures/teleport_no_prefilter_correlated_gap_bars.pdf` | `teleport_no_prefilter_correlated_gap_bars_plot_by_state.csv`, `teleport_no_prefilter_correlated_gap_bars_plot_average_survival.csv` |
| 20(c) | `Lattice_surgery/teleport_28_87_20260722/outputs/figures/teleport_correlated_gap_prefilter_state_heatmap_modified.pdf` | `teleport_correlated_gap_prefilter_state_heatmap.csv` |

The schematic figures (1, 5, 8, 10, 11, 12 and 20(b)) are not part of this repository.

## Memory and stability experiments

| Folder | Experiment | Shots per circuit |
|---|---|---|
| `2026-05-01/memory_d7` | 7x7 memory, four defect configurations (run 0) | 4096 |
| `2026-05-02/memory_d7` | 7x7 memory, four defect configurations | 4096 |
| `2026-06-01/memory_d7` | 7x7 memory, no exclusion and q46 + q85 excluded | 8192 (4 x 2048) |
| `2026-06-01/dummy_defect_d7` | 7x7 memory, q89 excluded (no-exclusion data: `memory_d7/raw`) | 8192 (4 x 2048) |
| `2026-06-01/memory_patches_d3_d5` | 25 3x3 and 9 5x5 memory patches | 4096 |
| `2026-06-01/stability_d5` | 5x5 stability patch, no exclusion and q85 excluded | 8192 (4 x 2048) |
| `2026-06-19/memory_d7` | 7x7 memory, no exclusion and q46 + q85 excluded | 8192 (4 x 2048) |
| `2026-06-19/memory_patches_d5` | 9 5x5 memory patches | 4096 |

Defect configurations: `no_dropout` (full patch), `q46` (qubit 46 and its couplers excluded), `q85`
(qubit 85, its couplers and the resulting semi-isolated qubits excluded), `both` (q46 and q85
excluded), and `q89` (a well-performing qubit excluded in the same way, as a control). Every 7x7 patch
has its top-left qubit at 2. The small patches are named by their top-left qubit, e.g.
`Memory_dynamic_21_5_d5_anchor_q21` / `d5_q21`.

## Memory and stability file formats

All `.pickle` / `.pkl` files are Python pickles. The raw files contain `qiskit` objects.

**Raw memory data** (`raw/*.pickle`). A list of 40 `qiskit.primitives.containers.BitArray`s, one per
circuit, ordered as 4 initial states (`|0>`, `|+>`, `|1>`, `|->`) x 10 depths (0, 1, 2, 4, 6, 8, 12,
16, 20 and 30 rounds of syndrome extraction). Repeated jobs are stored as a list of repeats, each a
list of 40 `BitArray`s, and are concatenated along the shot axis before decoding. The bitstrings are
in qiskit's little-endian order (see `decode_one` in `decode.py`).

**Raw stability data** (`2026-06-01/stability_d5/raw/*.pickle`). 4 repeats x 18 `BitArray`s, one per
depth (1-10, 12, 14, 16, 18, 20, 25, 30 and 35 rounds). These are the hard measurement outcomes.

**Circuits** (`circuits/*.pkl.gz`). A gzip-compressed pickle of a dict
`{experiment: [40 stim circuit strings]}`, in the same order as the raw data; load it with
`pickle.load(gzip.open(path, "rb"))`. Each circuit contains the noise model that informed the decoder,
so its detector error model is the decoder's prior.

**Decoded memory results** (`decoded/*.pkl`). A dict `{experiment: [block_|0>, block_|+>, block_|1>, block_|->]}`.
Each block has one tuple per depth: `(observable flips, logical errors after decoding, shots)`.
The dummy-defect decode omits the 0-round point. The post-selected results in
`2026-06-01/memory_d7/decoded/post_selection` use `(observable flips, logical errors, accepted shots,
rejected shots)`, one file per leakage cutoff (1.0 = no post-selection, 0.9, 0.7).

**Decoded stability results** (`2026-06-01/stability_d5/decoded/*.csv`). One row per noise model,
leakage cutoff, defect configuration and round, with the counts `shots`, `num_fails_hard`,
`num_fails_soft`, `num_accepted_after_leakage`, `num_fails_hard_with_leakage` and
`num_fails_soft_with_leakage`, plus the decoder settings and input hashes.

**ACES noise models** (`noise_models/boston7x7*.json`, `noise_models/aces_boston_file.csv`). One row
per characterised gate: `Gate`, `qubits`, `layer` (position in the syndrome-extraction circuit) and
`value` (Pauli error probabilities, in stim's `PAULI_CHANNEL_1` / `PAULI_CHANNEL_2` order). Gate types
are `CX`, `H`, `I` (idle), `IM` (idle during another qubit's measurement), `M` (mid-circuit
measurement: post-measurement X flip, classical flip, pre-measurement X flip) and `FM`
(final-measurement classification error). Files marked `_reconstructed` were derived, for the
defect-excluded circuit or for another date, from a measured ACES characterisation and the measured
change of a reference circuit.

**Reported noise** (`noise_models/ibm_boston_<date>.csv`). The IBM calibration snapshot for the date
of the experiment. Its `RX error`, `CZ error`, `ID error`, `MEASURE error` (final data-qubit readout)
and `MEASURE_2 error` (mid-circuit readout) set the reported-noise circuits.

## How each memory and stability decoded result was produced

| Decoded file (`data/...`) | Decoder | Circuit file (`circuits/`) and the noise data it was built from |
|---|---|---|
| `2026-05-01/memory_d7/decoded/Decoded_aces_noise_belief.pkl` | BeliefMatching | `Aces_stim_ckts.pkl.gz`: `aces_boston_file.csv` (ACES from an earlier day), layer-averaged |
| `2026-05-02/memory_d7/decoded/Decoded_simple_noise_matching.pkl` | PyMatching | `Simple_stim_ckts.pkl.gz`: uniform noise (see below) |
| `2026-05-02/memory_d7/decoded/Decoded_calibration_noise_belief.pkl` | BeliefMatching | `Calibration_stim_ckts.pkl.gz`: `ibm_boston_20260502.csv` |
| `2026-05-02/memory_d7/decoded/Decoded_aces_noise_belief.pkl` | BeliefMatching | `Aces_stim_ckts.pkl.gz`: `aces_boston_file.csv`, layer-averaged |
| `2026-06-01/memory_d7/decoded/Decoded_calibration_noise_belief.pkl` | BeliefMatching | `Calibration_stim_ckts.pkl.gz`: `ibm_boston_20260601.csv` |
| `2026-06-01/memory_d7/decoded/Decoded_aces_noise_belief.pkl` | BeliefMatching | `Aces_stim_ckts.pkl.gz`: per layer, `boston7x7_20260601_reconstructed.json` (no exclusion), `boston7x7_dropout_20260601.json` (q46 + q85 excluded) |
| `2026-06-01/memory_d7/decoded/post_selection/*.pickle` | BeliefMatching on IQ-classified readout, with leakage post-selection | `Aces_stim_ckts.pkl.gz` (as for the ACES decode). Re-derivable with `Fig-16-code/` |
| `2026-06-01/dummy_defect_d7/decoded/Decoded_aces_noise_belief.pkl` | BeliefMatching | `Aces_stim_ckts.pkl.gz`: `boston7x7_20260601_reconstructed.json`, layer-averaged |
| `2026-06-01/memory_patches_d3_d5/decoded/Decoded_belief_d3_d5.pkl` | BeliefMatching | `Aces_stim_ckts_d3_d5.pkl.gz`: per layer, `boston7x7_20260601_reconstructed.json` |
| `2026-06-01/stability_d5/decoded/*.csv` | BeliefMatching, hard and soft | `Aces_stim_ckts_stability.pkl.gz` (ACES), or reported noise (separate pipeline, see below) |
| `2026-06-19/memory_d7/decoded/Decoded_aces_noise_belief.pkl` | BeliefMatching | `Aces_stim_ckts.pkl.gz`: per layer, `boston7x7_20260619.json`, `boston7x7_dropout_20260619_reconstructed.json` |
| `2026-06-19/memory_patches_d5/decoded/Decoded_belief_d5.pkl` | BeliefMatching | `Aces_stim_ckts_d5.pkl.gz`: per layer, `boston7x7_20260619.json` |

The small patches use the ACES model of the 7x7 circuit. Gates outside it take the layer average.
The uniform ("simple") noise of the 2026-05-02 PyMatching decode is `DEPOLARIZE1(0.0005)` after
single-qubit gates and on qubits idling during two-qubit gates, `DEPOLARIZE2(0.003)` after two-qubit
gates, `X_ERROR(0.01)` before and after each measurement, and a 1% classical measurement flip.
The 2026-06-01 and 2026-06-19 7x7 ACES circuit files also contain q46-only and q85-only circuits, and
the 2026-05-01 file has the same circuits under its run-0 and run-1 keys. Neither is used here.

The decoded files are unchanged copies of those used for the paper. Three were renamed:
`2026-05-01/.../Decoded_aces_noise_belief.pkl` (originally `OLD_Decoded_aces_noise_belief.pkl`),
`2026-06-19/memory_patches_d5/decoded/Decoded_belief_d5.pkl` (originally `Decoded_belief_d3_d5.pkl`),
and `post_selection/decoded_iq_aces_belief_ps_cutoff_<c>.pickle` (originally
`decoded_iq_aces_belief=True,ps_cutoff=<c>.pickle`).

## Re-decoding the memory data (optional)

```bash
python decode.py --list
python decode.py 2026-05-02_memory_d7_simple_matching    # ~10 s
python decode.py --all --workers 16                      # a few hours (BeliefMatching)
```

`decode.py` converts each raw record into detection events with its circuit, decodes it with
PyMatching or BeliefMatching using the circuit's detector error model, and writes results with the
same layout under `decoded_regenerated/`. With `REDECODE = True`, the notebook runs this and draws the
figures from the new results. Decoding the provided circuits reproduces the shipped results exactly,
with the same (flips, errors, shots) at every depth checked. That covers every circuit of the
2026-05-02 simple-noise job and all circuits of up to 2 rounds for every other job. Separately, an
earlier full re-decode from identically regenerated circuits reproduced every circuit of the 2026-05
and 2026-06-01 jobs. For 2026-05-01, only run 0 (the data in Figure 13) is included. The shipped
decode also contains run 1.

**Results from the IQ data.** The leakage post-selection results (Figures 2 and 16) can be re-derived
from the IQ-classified readout and per-shot leakage probabilities in `Fig-16-code/` (see below). The
stability results (Figures 6, 7 and 18) come from a separate soft-decoding pipeline. That pipeline,
the raw IQ data and the classification of the IQ data into bits and leakage probabilities are not in
this repository. The reported-noise stability decode used the
calibration snapshot `ibm_boston_calibrations_before_20260602_1500UTC.csv` (sha256 `e86a67c2...`,
recorded in the CSVs), which is not included.

## Additional raw data (`additional_raw_data/`)

These are raw device records from `ibm_boston` that the figures and the decoded results above do
not use. They are kept here so that the complete set of runs is archived. They are the same kind of
file as `raw/*.pickle`: Python pickles of `qiskit.primitives.containers.BitArray`s, in qiskit's
little-endian order. None of them has a matching circuit or decoded file in this repository.

| Folder | Files | Contents |
|---|---|---|
| `2026-04-24_early_run/` | `DropoutBOSTON_20260424.pickle`, `NodropoutBOSTON_20260424.pickle` | An early 7x7 memory run with and without defect exclusion. Each file is a list of 116 `BitArray`s (4096 shots, 282 bits). This is not the 4 x 10 layout documented above. |
| `2026-05-01/memory_d7/` | `Qiskit_ckts_d=7_*_fewer_rounds_results_1.pickle` (4 files) | Run 1 of the 2026-05-01 job (run 0 is in `data/2026-05-01/memory_d7/raw/`). Same layout as run 0: 40 `BitArray`s, 4096 shots. |
| `2026-05-16_stability_run/` | `stability_results_0`, `stability_dropout_results_0`, `stability_full_measurement_pulse_results_0`, `stability_dropout_full_measurement_pulse_results_0` | An early stability run, with and without defect exclusion and with the standard or full measurement pulse. Each file holds 18 `BitArray`s (4096 shots). The date comes from the file timestamps. |
| `2026-06-01/memory_d7/` | `Memory_dynamic_2_7_d7_q46_dropout.pickle`, `..._q85_dropout.pickle` | The q46-only and q85-only defect configurations of the 2026-06-01 7x7 memory job (no exclusion and both excluded are in `data/2026-06-01/memory_d7/raw/`). 4 repeats x 40 `BitArray`s, 2048 shots each. |
| `2026-06-19/memory_d7/` | `Memory_dynamic_2_7_d7_q46_dropout.pickle`, `..._q85_dropout.pickle` | The same, for the 2026-06-19 job. |

## Leakage post-selection (`Fig-16-code/`)

The 2026-06-01 7x7 memory experiments, all four defect configurations, after the IQ measurement data
were classified into bits and leakage probabilities. `decode.ipynb` keeps or rejects each shot
according to the largest leakage probability of any of its measurements (cutoff 1, 0.9 or 0.7). It
then decodes the shots with BeliefMatching against the ACES-noise circuits and fits the logical error
and abort rate per round. It draws Figure 16 and gives the post-selection column of Figure 2.

| File (`Fig-16-code/data/`) | Contents |
|---|---|
| `binarised_data/<experiment>.pickle` | `[40 uint8 arrays]` per experiment: each shot's measurement record, bit-packed in stim's little-endian order (8192 shots per circuit) |
| `leakage_max.pickle` | `{experiment: [40 float64 arrays]}`: each shot's largest leakage probability over all its measurements |
| `circuits/<experiment>/basis<b>_rounds<rr>.stim.gz` | the ACES-noise stim circuits the decoder used (identical to `data/2026-06-01/memory_d7/circuits/Aces_stim_ckts.pkl.gz`) |
| `decoded_iq_aces_belief=True,ps_cutoff=<c>.pickle` | the decoded results, `(observable flips, logical errors, accepted shots, rejected shots)` per basis and depth (identical to `data/2026-06-01/memory_d7/decoded/post_selection/`) |

Run `Fig-16-code/decode.ipynb` from that folder. With the decoded pickles present it loads them and
draws the figure in seconds. Delete a pickle to decode that cutoff again from the binarised data,
which takes a few hours with BeliefMatching. A decode is checkpointed to
`data/decoded_per_shot_belief=True.pickle`. Decoding the binarised data reproduces the shipped
pickles exactly; this was checked on the 1- and 2-round circuits of two configurations, for all four
states and all three cutoffs.

## Lattice surgery (`Lattice_surgery/`)

One package per experiment, each with its own `README.md` describing the data, decoders and
filters in detail, and its own `requirements.txt`. The tables the figures are drawn from are in the
shared `tables/` folder.

| Package | Experiment | Data |
|---|---|---|
| `bell_fidelity_20260717` | Lattice surgery between two 3x3 heavy-hex codes (start locations 28+87 and 47+108) and two 4x3 dynamic compass codes (47+108), 5 lattice-surgery rounds | 128 jobs x 4 circuits (ZZ, XX, ZX, XZ channels) x 4096 shots per experiment |
| `teleport_28_87_20260722` | Logical teleportation of the four cardinal states from the 3x3 code at 28 to the one at 87 | 61,440 shots per state |

Each package holds the downloaded device results (`data/results/` or `data/device_results/`), the
submitted circuits as QPY, the stim circuits used for decoding, and the run metadata.

```bash
python Lattice_surgery/bell_fidelity_20260717/scripts/plot_bell_fidelity_figures.py   # Figures 9 and 19
python Lattice_surgery/teleport_28_87_20260722/scripts/plot_teleport_bars.py          # Figure 20(a)
python Lattice_surgery/teleport_28_87_20260722/scripts/plot_teleport_heatmap.py       # Figure 20(c)
python Lattice_surgery/teleport_28_87_20260722/scripts/decode_teleport.py             # optional: raw results -> outputs/tables/
```

The plotting scripts read `Lattice_surgery/tables/`, take seconds, and can be run from any folder.

**Teleportation.** `decode_teleport.py` decodes the raw results with correlated PyMatching and writes
`outputs/tables/teleport_correlated_initial_postselection_by_state.csv`. Re-running it (about 10 s)
reproduces that table exactly. Its values are identical to those in the three `teleport_*.csv` tables
in `tables/`, so the teleportation figures can be traced back to the raw device data.

**Bell fidelity.** Figures 9 and 19 are drawn from the four `tables/*_paper_source.csv` tables,
which hold the decoded results used in the paper. The two notebooks in
`bell_fidelity_20260717/notebooks/` decode the raw results again, writing the `*_from_results.csv`
tables in that package's `outputs/tables/`. This is a related analysis with different pre-selection
filters (`initial_36_detectors_clean` and `pre_leakage_clean`, rather than the paper's `clean_state`
and `pre_majority`), so its numbers differ from those in the figures. By default the 4x3 notebook
also decodes only 16 of the 128 jobs. The `*_paper_source.csv` tables record their decoders in their
`noise_model` and `deterministic_decoder` columns. The 47+108 heat map used an ACES-informed
(2026-07-17) BeliefMatching model, and those ACES data are not included.

## Software

Memory and stability figures: Python 3.10+, numpy, scipy, pandas, matplotlib (>= 3.7),
seaborn (>= 0.13), jupyter. Re-decoding the memory data also needs qiskit (to load the raw data),
stim, pymatching and beliefmatching. `Fig-16-code/` needs the same packages except qiskit and
seaborn. The versions used are in `requirements.txt`. Text is set in
Computer Modern: CMU Serif if installed, otherwise matplotlib's bundled `cmr10`.

The lattice-surgery packages list the versions used for their analysis in
`Lattice_surgery/*/requirements.txt`. Their plotting scripts and the teleportation decode also run
with the versions in the top-level `requirements.txt`.

## Citation

If you use these data or this code, please cite the paper:

```bibtex
@misc{McLauchlan2026ErrorCorrected,
  title         = {Error-Corrected Memory and Logic on a Heavy-Hex Superconducting-Qubit Processor},
  author        = {McLauchlan, Campbell K. and Nixon, Georgia M. and Drouet, Julien M. and
                   Kolesnikow, Xanda C. and Lee, Seok-Hyung and Raftery, James and Siva, Karthik and
                   Bartlett, Stephen D. and Brown, Benjamin J. and Harper, Robin},
  year          = {2026},
  eprint        = {2610.11658},
  archivePrefix = {arXiv},
  primaryClass  = {quant-ph},
  url           = {https://arxiv.org/abs/2610.11658}
}
```

and, to cite the repository itself:

```bibtex
@misc{McLauchlan2026BostonData,
  title        = {Data and code for ``{Error-Corrected Memory and Logic on a Heavy-Hex Superconducting-Qubit Processor}''},
  author       = {McLauchlan, Campbell K. and Nixon, Georgia M. and Drouet, Julien M. and
                  Kolesnikow, Xanda C. and Lee, Seok-Hyung and Raftery, James and Siva, Karthik and
                  Bartlett, Stephen D. and Brown, Benjamin J. and Harper, Robin},
  year         = {2026},
  howpublished = {\url{https://github.com/campbell-mclauchlan/Boston_circuits_and_data}},
  url          = {https://github.com/campbell-mclauchlan/Boston_circuits_and_data}
}
```
