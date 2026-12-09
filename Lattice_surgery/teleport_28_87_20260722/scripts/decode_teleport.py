#!/usr/bin/env python3
"""Decode the saved Boston 28+87 teleport results with correlated PyMatching.

I have tried to make this readable rather than efficient
"""

from __future__ import annotations

import csv
import json
import pickle
import re
from pathlib import Path

import numpy as np
import pymatching
import stim
from qiskit.primitives.containers.bit_array import BitArray


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
RESULT_PATH = PACKAGE_ROOT / "data" / "device_results" / "vertical_teleport_standard_28+87_3_standard_28_87_d3_teleport_highstat.pickle"
STIM_PATH = PACKAGE_ROOT / "data" / "stim" / "20260722_teleport_28_87_highstat_stim.txt"
METADATA_PATH = PACKAGE_ROOT / "data" / "metadata" / "20260722_teleport_28_87_highstat_circuit_data.pickle"
TABLE_DIR = PACKAGE_ROOT / "outputs" / "tables"

THRESHOLDS = tuple(0.5 * value for value in range(9))
INITIAL_FILTERS = (
    ("none", "No prefilter"),
    ("source_initial_clean", "Source LQ, initial syndrome"),
    ("all_initial_clean", "Source + Dest. LQ, initial syndrome"),
    ("initial_plus_first_full_clean", "Source + Dest. LQ, trivial initial detectors"),
)


def load_stim_circuits(path: Path) -> list[str]:
    """Load the four circuits in the saved Stim text file."""

    circuits = []
    for block in path.read_text(encoding="utf-8").split("# --- Circuit ")[1:]:
        circuit_text = "\n".join(block.split("\n")[1:]).strip()
        if circuit_text:
            circuits.append(circuit_text)
    return circuits


def count_measurements(circuit: stim.Circuit) -> tuple[int, int]:
    """Return the noiseless prefix and device-result measurement counts."""

    noiseless = 0
    device = 0
    for line in str(circuit).splitlines():
        tokens = line.strip().split()
        if not tokens or not tokens[0].lower().startswith("m"):
            continue
        count = sum(token.isdigit() for token in tokens[1:])
        if "(" in tokens[0]:
            device += count
        else:
            noiseless += count
    return noiseless, device


def bitarray_to_measurements(bitarray: BitArray, noiseless_prefix: int, device_measurements: int) -> np.ndarray:
    """Convert IBM's right-to-left bitstrings into Stim's measurement order."""

    rows = []
    for bitstring in bitarray.get_bitstrings():
        device_bits = bitstring[-device_measurements:][::-1]
        rows.append([False] * noiseless_prefix + [bit == "1" for bit in device_bits])
    return np.asarray(rows, dtype=bool)


def detector_lines(circuit_text: str) -> list[str]:
    return [line.strip() for line in circuit_text.splitlines() if line.strip().startswith("DETECTOR")]


def initial_direct_detector_indices(circuit_text: str) -> list[int]:
    """Find direct preparation detectors before the first lookback detector."""

    indices = []
    for index, line in enumerate(detector_lines(circuit_text)):
        comment = line.split("#", 1)[1] if "#" in line else ""
        if "=" in comment:
            break
        indices.append(index)
    return indices


def detector_tick_groups(circuit_text: str) -> list[list[int]]:
    """Group detector indices by TICK; used for the stricter initial filter."""

    groups = []
    group = []
    detector_index = 0
    for line in circuit_text.splitlines():
        instruction = line.strip()
        if instruction == "TICK":
            if group:
                groups.append(group)
                group = []
        elif instruction.startswith("DETECTOR"):
            group.append(detector_index)
            detector_index += 1
    if group:
        groups.append(group)
    return groups


def source_initial_detector_indices(circuit_text: str, input_state: str) -> list[int]:
    """Select only the source-LQ portion of the direct preparation detectors."""

    direct = initial_direct_detector_indices(circuit_text)
    if input_state in {"0", "1"}:
        return direct[: len(direct) // 2]

    source = []
    for index in direct:
        match = re.search(r"DETECTOR\(([^)]*)\)", detector_lines(circuit_text)[index])
        if match and match.group(1).replace(" ", "") == "0,0":
            break
        source.append(index)
    return source


def initial_prefilter_masks(detector_events: np.ndarray, circuit_text: str, input_state: str) -> dict[str, np.ndarray]:
    """Make the four prefilter masks, one Boolean value per experimental shot."""

    source_indices = source_initial_detector_indices(circuit_text, input_state)
    all_initial_indices = initial_direct_detector_indices(circuit_text)
    groups = detector_tick_groups(circuit_text)
    first_full_indices = groups[0] + groups[1] if len(groups) > 1 else groups[0]

    def all_zero(indices: list[int]) -> np.ndarray:
        if not indices:
            return np.ones(len(detector_events), dtype=bool)
        return np.sum(detector_events[:, indices], axis=1) == 0

    return {
        "none": np.ones(len(detector_events), dtype=bool),
        "source_initial_clean": all_zero(source_indices),
        "all_initial_clean": all_zero(all_initial_indices),
        "initial_plus_first_full_clean": all_zero(first_full_indices),
    }


def circuit_with_observable_as_detector(circuit: stim.Circuit) -> stim.Circuit:
    """Turn OBSERVABLE_INCLUDE(0) into one extra detector for sector forcing."""

    lines = []
    for line in str(circuit).splitlines():
        if line.strip().startswith("OBSERVABLE_INCLUDE"):
            lines.append("DETECTOR " + line.split(")", 1)[1].strip())
        else:
            lines.append(line)
    return stim.Circuit("\n".join(lines))


def forced_sector_decode(circuit: stim.Circuit, detector_events: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return the preferred sector and its gap to the forced opposite sector."""

    augmented_circuit = circuit_with_observable_as_detector(circuit)
    matching = pymatching.Matching.from_stim_circuit(augmented_circuit, enable_correlations=True)
    number_of_shots = len(detector_events)
    sector_zero = np.hstack((detector_events, np.zeros((number_of_shots, 1), dtype=np.uint8)))
    sector_one = np.hstack((detector_events, np.ones((number_of_shots, 1), dtype=np.uint8)))
    _, weight_zero = matching.decode_batch(sector_zero, return_weights=True, enable_correlations=True)
    _, weight_one = matching.decode_batch(sector_one, return_weights=True, enable_correlations=True)
    weight_zero = np.asarray(weight_zero, dtype=float)
    weight_one = np.asarray(weight_one, dtype=float)
    predicted_observable = weight_one < weight_zero
    logical_gap = np.abs(weight_one - weight_zero)
    return predicted_observable, logical_gap


def expected_sign(input_state: str) -> int:
    return -1 if input_state in {"1", "-"} else 1


def teleported_basis(input_state: str) -> str:
    return "Z" if input_state in {"0", "1"} else "X"


def binomial_se(rate: float, samples: int) -> float:
    return float(np.sqrt(rate * (1.0 - rate) / samples)) if samples else float("nan")


def rate_row(metadata: dict, input_state: str, threshold: float, filter_name: str, keep: np.ndarray, logical_errors: np.ndarray) -> dict:
    """Create one transparent table row for one state, filter, and gap threshold."""

    shots = len(logical_errors)
    accepted = int(np.sum(keep))
    errors = int(np.sum(logical_errors[keep])) if accepted else 0
    error_rate = errors / accepted if accepted else float("nan")
    return {
        "input_state": input_state,
        "teleported_basis": teleported_basis(input_state),
        "expected_sign": expected_sign(input_state),
        "start": f"{metadata['start_1']}+{metadata['start_2']}",
        "repeat": ",".join(str(value) for value in metadata["repeat"]),
        "prep_rounds": metadata["prep_rounds"],
        "lattice_rounds": metadata["lattice_rounds"],
        "post_rounds": metadata["post_rounds"],
        "initial_filter": filter_name,
        "logical_gap_threshold": threshold,
        "logical_gap_method": "correlated_forced_sector_gap",
        "filter_decoder": "CorrelatedPyMatching(forced_sector_gap)",
        "shots": shots,
        "accepted": accepted,
        "yield_rate": accepted / shots if shots else float("nan"),
        "yield_pct": 100.0 * accepted / shots if shots else float("nan"),
        "logical_errors": errors,
        "logical_error_rate": error_rate,
        "logical_error_se": binomial_se(error_rate, accepted),
        "success_rate": 1.0 - error_rate if accepted else float("nan"),
        "success_se": binomial_se(1.0 - error_rate, accepted) if accepted else float("nan"),
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    stim_texts = load_stim_circuits(STIM_PATH)
    with METADATA_PATH.open("rb") as handle:
        metadata_items = pickle.load(handle)
    with RESULT_PATH.open("rb") as handle:
        repeated_results = pickle.load(handle)

    raw_rows = []
    gap_rows = []
    prefilter_rows = []
    for circuit_index, (stim_text, metadata) in enumerate(zip(stim_texts, metadata_items, strict=True)):
        circuit = stim.Circuit(stim_text)
        bitarray = BitArray.concatenate_shots([repeat[circuit_index] for repeat in repeated_results])
        prefix, device_count = count_measurements(circuit)
        measurements = bitarray_to_measurements(bitarray, prefix, device_count)
        detector_events, observable_flips = circuit.compile_m2d_converter().convert(
            measurements=measurements, separate_observables=True
        )
        prediction, logical_gap = forced_sector_decode(circuit, detector_events)
        logical_errors = np.logical_xor(prediction, np.asarray(observable_flips)[:, 0])
        input_state = str(metadata["input_state"])
        masks = initial_prefilter_masks(detector_events, stim_text, input_state)

        raw_rows.append(rate_row(metadata, input_state, 0.0, "none", masks["none"], logical_errors))
        for threshold in THRESHOLDS:
            gap_keep = logical_gap >= threshold
            gap_rows.append(rate_row(metadata, input_state, threshold, "none", gap_keep, logical_errors))
            for filter_name, _ in INITIAL_FILTERS:
                prefilter_rows.append(
                    rate_row(metadata, input_state, threshold, filter_name, masks[filter_name] & gap_keep, logical_errors)
                )

    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(TABLE_DIR / "teleport_raw_by_state.csv", raw_rows)
    write_csv(TABLE_DIR / "teleport_correlated_gap_by_state.csv", gap_rows)
    write_csv(TABLE_DIR / "teleport_correlated_initial_postselection_by_state.csv", prefilter_rows)
    summary = {
        "decoder": "CorrelatedPyMatching(forced_sector_gap)",
        "logical_gap_definition": "absolute difference between the forced-sector minimum weights",
        "thresholds": list(THRESHOLDS),
        "shots_per_state": {row["input_state"]: row["shots"] for row in raw_rows},
    }
    (TABLE_DIR / "decode_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote tables to {TABLE_DIR}")


if __name__ == "__main__":
    main()
