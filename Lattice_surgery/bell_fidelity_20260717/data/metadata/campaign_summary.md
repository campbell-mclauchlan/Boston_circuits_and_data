# ibm_boston 20260717_xslow_high_stat_lattice Circuit Campaign

## Pass Managers
- `XY4`: mode `threshold`, sequence `XY4`, threshold `300`, optimization `2`

## Experiments
### xslow_lattice_standard_47_108_d3

- Kind: `lattice`
- Source: `generated`
- Variants: `['standard']`
- Rounds: `[1]`
- Deterministic lattice transitions: `['ZZ->ZZ', 'ZZ->XX']`
- Reset measurements: `False`
- All measurements: `True`
- Express idle: `True`
- Use MCM: `True`
- Reverse stabilizers: `False`
- Hybrid detectors: `False`

Placements:
- starts `[(47, 108)]`, distance `3`, shape `None`, ragged_left `None`, even `False`, orientation `vertical`, entangle `True`

### xslow_lattice_standard_28_87_d3

- Kind: `lattice`
- Source: `generated`
- Variants: `['standard']`
- Rounds: `[1]`
- Deterministic lattice transitions: `['ZZ->ZZ', 'ZZ->XX']`
- Reset measurements: `False`
- All measurements: `True`
- Express idle: `True`
- Use MCM: `True`
- Reverse stabilizers: `False`
- Hybrid detectors: `False`

Placements:
- starts `[(28, 87)]`, distance `3`, shape `None`, ragged_left `None`, even `False`, orientation `vertical`, entangle `True`

### xslow_lattice_dynamic_47_108_4x3

- Kind: `lattice`
- Source: `generated`
- Variants: `['dynamic']`
- Rounds: `[1]`
- Deterministic lattice transitions: `['ZZ->ZZ', 'ZZ->XX']`
- Reset measurements: `False`
- All measurements: `True`
- Express idle: `True`
- Use MCM: `True`
- Reverse stabilizers: `False`
- Hybrid detectors: `False`

Placements:
- starts `[(47, 108)]`, distance `None`, shape `(4, 3)`, ragged_left `False`, even `True`, orientation `vertical`, entangle `True`

| Variant | Anchors | Geometry | LS rounds | Channels | Jobs | Circuits/job |
|---|---:|---:|---:|---|---:|---:|
| standard | 47+108 | d3 | 5 | ZZ->ZZ, ZZ->XX, ZX, XZ | 128 | 4 |
| standard | 28+87 | d3 | 5 | ZZ->ZZ, ZZ->XX, ZX, XZ | 128 | 4 |
| bacon-dynamic | 47+108 | d3 | 5 | ZZ->ZZ, ZZ->XX, ZX, XZ | 128 | 4 |
| dynamic | 47+108 | 4x3 | 5 | ZZ->ZZ, ZZ->XX, ZX, XZ | 128 | 4 |

## Notes

- `ZX` and `XZ` are mixed-readout bound channels; their decoder Stim circuits strip the non-deterministic final observables. We ended up not using them for anything.
