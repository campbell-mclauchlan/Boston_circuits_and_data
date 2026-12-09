"""Helpers used by the Bell-fidelity workbooks.

"""

from __future__ import annotations

import json
import pickle
from pathlib import Path

import numpy as np
import pymatching
import stim


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_stim_blocks(path: Path) -> list[stim.Circuit]:
    """Read the four circuits in a bundled ``*_stim.txt`` file."""
    blocks = []
    for block in path.read_text(encoding="utf-8").split("# --- Circuit ")[1:]:
        text = "\n".join(block.splitlines()[1:]).strip()
        if text:
            blocks.append(stim.Circuit(text))
    return blocks


def count_measurements_by_noise(circuit: stim.Circuit) -> tuple[int, int]:
    """Return (noiseless measurements, noisy measurements) in a Stim circuit.

    Note: sometimes in our stim circuits, we add noisless stim only measurements, to help with the detectors.
    These are not replicated on the device, however when decoding device results we need to be able to 
    distinguis between the "fake" noiseless mesurements and the ones actually done on the deivce - the noisy ones
    """
    noiseless = noisy = 0
    for line in str(circuit).splitlines():
        words = line.split()
        if not words or not words[0].lower().startswith("m"):
            continue
        number = sum(token.lstrip("-").isdigit() for token in words[1:])
        if "(" in words[0]:
            noisy += number
        else:
            noiseless += number
    return noiseless, noisy


def bitarray_to_stim_measurements(bitarray, mapping: stim.Circuit, decoder: stim.Circuit) -> np.ndarray:
    """Map Qiskit's right-to-left strings into decoder Stim measurement order."""
    _, submitted_measurements = count_measurements_by_noise(mapping)
    decoder_prefix, decoder_measurements = count_measurements_by_noise(decoder)
    if submitted_measurements != decoder_measurements:
        raise ValueError("Submitted and decoder Stim circuits have different noisy measurement counts.")
    rows = []
    for string in bitarray.get_bitstrings():
        actual = string[-decoder_measurements:] if decoder_measurements else ""
        rows.append([False] * decoder_prefix + [bit == "1" for bit in actual[::-1]])
    return np.asarray(rows, dtype=np.bool_)


def bitarray_to_clbits(bitarray, n_clbits: int) -> np.ndarray:
    """Map Qiskit's right-to-left bitstrings into submitted classical-bit order."""
    return np.asarray(
        [[bit == "1" for bit in string[-n_clbits:][::-1]] for string in bitarray.get_bitstrings()],
        dtype=np.bool_,
    )


def iter_result_circuits(
    results_dir: Path,
    mapping: list[stim.Circuit],
    decoder: list[stim.Circuit],
    *,
    n_clbits_by_channel: list[int] | None = None,
    max_files: int | None = None,
):
    """Yield decoder measurements and, optionally, raw classical-bit matrices."""
    files = sorted(results_dir.glob("*.pickle"))
    if max_files is not None:
        files = files[:max_files]
    for path in files:
        with path.open("rb") as handle:
            payload = pickle.load(handle)
        repeats = [payload] if payload and hasattr(payload[0], "get_bitstrings") else payload
        for repeat in repeats:
            for channel, bitarray in enumerate(repeat):
                stim_measurements = bitarray_to_stim_measurements(bitarray, mapping[channel], decoder[channel])
                if n_clbits_by_channel is None:
                    yield channel, stim_measurements
                else:
                    yield channel, stim_measurements, bitarray_to_clbits(bitarray, n_clbits_by_channel[channel])


def detector_events_and_observables(circuit: stim.Circuit, measurements: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    converter = circuit.compile_m2d_converter()
    dets, obs = converter.convert(measurements=measurements, separate_observables=True)
    return np.asarray(dets, dtype=np.uint8), np.asarray(obs, dtype=np.uint8)


def dem_with_observables_as_detectors(dem: stim.DetectorErrorModel) -> stim.DetectorErrorModel:
    """Move DEM logical-observable targets into appended detector positions.
    This is part of the "other logical" forcing, so we can work out the logical gap. If the observable
    is changed to a detector and set to the opposite of what pymatching originally decoded, it forces pymatching 
    to match to the opposite outcome. """
    out = stim.DetectorErrorModel()
    offset = dem.num_detectors
    for instruction in dem.flattened():
        if instruction.type != "error":
            continue
        parity = set()
        for target in instruction.targets_copy():
            if target.is_separator():
                continue
            if target.is_relative_detector_id():
                value = int(target.val)
            elif target.is_logical_observable_id():
                value = offset + int(target.val)
            else:
                continue
            if value in parity:
                parity.remove(value)
            else:
                parity.add(value)
        out.append("error", instruction.args_copy(), [stim.DemTarget.relative_detector_id(value) for value in sorted(parity)])
    return out


def pymatching_gap_decoder(circuit: stim.Circuit) -> tuple[pymatching.Matching, pymatching.Matching]:
    """Create ordinary and forced-opposite-logical-sector MWPM decoders."""
    dem = circuit.detector_error_model(decompose_errors=True, approximate_disjoint_errors=True)
    matching = pymatching.Matching.from_detector_error_model(dem)
    augmented_dem = dem_with_observables_as_detectors(dem)
    opposite_matching = pymatching.Matching.from_detector_error_model(augmented_dem)
    return matching, opposite_matching


def pymatching_predictions_and_gaps(dets: np.ndarray, matching: pymatching.Matching, opposite_matching: pymatching.Matching) -> tuple[np.ndarray, np.ndarray]:
    """Return logical predictions and MWPM opposite-sector gaps for every shot."""
    predictions, best_weight = matching.decode_batch(dets, return_weights=True)
    forced_opposite = np.logical_not(predictions).astype(np.uint8).reshape((-1, 1))
    _, opposite_weight = opposite_matching.decode_batch(
        np.hstack([dets, forced_opposite]), return_weights=True
    )
    return np.asarray(predictions, dtype=np.uint8).reshape(-1), np.asarray(opposite_weight - best_weight, dtype=float)


def clean_state_mask(dets: np.ndarray) -> np.ndarray:
    """The original circuits trivial initial 36-detector filter.
    This is to ensure we are in the code-state - ie none of the original detectors have fired.
    """
    return ~np.any(dets[:, : min(36, dets.shape[1])], axis=1)


def pre_leakage_mask(measurements: np.ndarray, leakage: dict) -> np.ndarray:
    """Keep shots with no majority leakage indication before destructive readout."""
    groups = [np.asarray(group, dtype=int) for group in leakage["leakage_start_clbits_by_repeat"]]
    if not groups:
        return np.ones(len(measurements), dtype=bool)
    values = np.stack([measurements[:, group] for group in groups], axis=2)
    repeats = values.shape[2]
    count = values.sum(axis=2)
    if repeats == 1:
        flagged = count >= 1
    elif repeats == 2:
        flagged = count == 2
    else:
        flagged = count >= (repeats // 2 + 1)
    return ~np.any(flagged, axis=1)


def channel_leakage(metadata: dict, channel: int) -> dict:
    return metadata["circuits"][channel]["leakage"]
