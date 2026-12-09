#!/usr/bin/env python
"""Re-decode the raw ibm_boston memory data with the stim circuits provided in data/*/circuits/.

    python decode.py --list                      # the jobs and the files they use
    python decode.py 2026-05-02_memory_d7_simple_matching
    python decode.py --all --workers 16          # a few hours (BeliefMatching)

Run from this folder. Each job decodes every raw file of one experiment against its circuit file
and writes a pickle with the same layout as the shipped file in decoded/, under
decoded_regenerated/<same path>:

    {experiment: [block_|0>, block_|+>, block_|1>, block_|->]},
    block = [(observable flips, logical errors, shots) for each depth]
"""
import argparse
import gzip
import os
import pickle
import re
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEPTHS = [0, 1, 2, 4, 6, 8, 12, 16, 20, 30]     # syndrome-extraction rounds of the 10 circuits per basis


def job(folder, raw, circuits, decoder, output, keep_depth0=True):
    return dict(folder=folder, raw=raw, circuits=circuits, decoder=decoder, output=output,
                keep_depth0=keep_depth0)


D7_MAY = ["raw/Qiskit_ckts_d=7_*_results_0.pickle"]
D7_JUNE = ["raw/Memory_dynamic_2_7_d7_*.pickle"]
PATCHES = ["raw/Memory_dynamic_*_anchor_q*.pickle"]
JOBS = {
    "2026-05-01_memory_d7_aces_belief":
        job("2026-05-01/memory_d7", D7_MAY, "Aces_stim_ckts.pkl.gz", "belief", "Decoded_aces_noise_belief.pkl"),
    "2026-05-02_memory_d7_simple_matching":
        job("2026-05-02/memory_d7", D7_MAY, "Simple_stim_ckts.pkl.gz", "matching", "Decoded_simple_noise_matching.pkl"),
    "2026-05-02_memory_d7_calibration_belief":
        job("2026-05-02/memory_d7", D7_MAY, "Calibration_stim_ckts.pkl.gz", "belief", "Decoded_calibration_noise_belief.pkl"),
    "2026-05-02_memory_d7_aces_belief":
        job("2026-05-02/memory_d7", D7_MAY, "Aces_stim_ckts.pkl.gz", "belief", "Decoded_aces_noise_belief.pkl"),
    "2026-06-01_memory_d7_calibration_belief":
        job("2026-06-01/memory_d7", D7_JUNE, "Calibration_stim_ckts.pkl.gz", "belief", "Decoded_calibration_noise_belief.pkl"),
    "2026-06-01_memory_d7_aces_belief":
        job("2026-06-01/memory_d7", D7_JUNE, "Aces_stim_ckts.pkl.gz", "belief", "Decoded_aces_noise_belief.pkl"),
    "2026-06-01_dummy_defect_d7_aces_belief":    # the published decode omits the 0-round circuits
        job("2026-06-01/dummy_defect_d7",
            ["raw/Memory_dynamic_2_7_d7_dummy_dropout_q89.pickle",
             "../memory_d7/raw/Memory_dynamic_2_7_d7_no_dropouts.pickle"],
            "Aces_stim_ckts.pkl.gz", "belief", "Decoded_aces_noise_belief.pkl", keep_depth0=False),
    "2026-06-01_memory_patches_d3_d5_aces_belief":
        job("2026-06-01/memory_patches_d3_d5", PATCHES, "Aces_stim_ckts_d3_d5.pkl.gz", "belief", "Decoded_belief_d3_d5.pkl"),
    "2026-06-19_memory_d7_aces_belief":
        job("2026-06-19/memory_d7", D7_JUNE, "Aces_stim_ckts.pkl.gz", "belief", "Decoded_aces_noise_belief.pkl"),
    "2026-06-19_memory_patches_d5_aces_belief":
        job("2026-06-19/memory_patches_d5", PATCHES, "Aces_stim_ckts_d5.pkl.gz", "belief", "Decoded_belief_d5.pkl"),
}

PATCH_RE = re.compile(r"Memory_dynamic_(\d+)_(\d+)_d(\d+)_anchor_q(\d+)")


def experiment_key(path):
    """Raw file -> key used in the circuit and decoded pickles."""
    m = PATCH_RE.match(path.stem)
    if m:
        return f"d{m.group(3)}_q{m.group(1)}"
    return re.sub(r"\W+", "_", path.stem).strip("_").lower()


def load_shots(path):
    """40 BitArrays, one per circuit; repeated jobs are concatenated along the shot axis."""
    from qiskit.primitives.containers import BitArray
    with open(path, "rb") as f:
        data = pickle.load(f)
    if isinstance(data[0], BitArray):
        return list(data)
    return [BitArray.concatenate_shots([rep[j] for rep in data]) for j in range(len(data[0]))]


def decode_one(task):
    """Decode one circuit's recorded shots -> (task_id, (observable flips, logical errors, shots))."""
    task_id, circuit_text, shots, decoder = task
    import numpy as np
    import stim

    circuit = stim.Circuit(circuit_text)
    # Measurements without a noise argument are not in the device record; they are padded with 0.
    noiseless = noisy = 0
    for line in str(circuit).splitlines():
        tokens = line.strip().split()
        if tokens and tokens[0].lower().startswith("m"):
            n = sum(t.isdigit() for t in tokens[1:])
            noisy, noiseless = (noisy + n, noiseless) if "(" in tokens[0] else (noisy, noiseless + n)
    # qiskit bitstrings are little-endian: reverse them into stim's measurement-record order
    meas = [[c == "1" for c in (k[-noisy:] + "0" * noiseless)[::-1]] for k in shots.get_bitstrings()]
    dets, obs = circuit.compile_m2d_converter().convert(measurements=np.asarray(meas), separate_observables=True)
    dem = circuit.detector_error_model(decompose_errors=True, approximate_disjoint_errors=True)
    if decoder == "belief":
        from beliefmatching import BeliefMatching
        predictions = BeliefMatching.from_detector_error_model(dem).decode_batch(dets)
    else:
        import pymatching
        predictions = pymatching.Matching.from_detector_error_model(dem).decode_batch(dets)
    flips = int(sum(bool(o[0]) for o in obs))
    errors = int(sum(not np.array_equal(o, p) for o, p in zip(obs, predictions)))
    return task_id, (flips, errors, len(dets))


def run_job(name, out_root, workers, depth_indices=None):
    spec = JOBS[name]
    t0 = time.time()
    folder = ROOT / "data" / spec["folder"]
    if depth_indices is None:
        depth_indices = range(len(DEPTHS)) if spec["keep_depth0"] else range(1, len(DEPTHS))
    depth_indices = list(depth_indices)
    with gzip.open(folder / "circuits" / spec["circuits"], "rb") as f:     # gzip-compressed pickle
        circuits = pickle.load(f)
    raw_files = sorted(p for pattern in spec["raw"] for p in folder.glob(pattern))

    tasks, keys = [], []
    for path in raw_files:
        key = experiment_key(path)
        shots = load_shots(path)
        keys.append(key)
        for b in range(4):
            for d in depth_indices:
                i = b * len(DEPTHS) + d
                tasks.append(((key, b, d), circuits[key][i], shots[i], spec["decoder"]))
    tasks.sort(key=lambda t: len(t[1]), reverse=True)        # biggest circuits first
    print(f"[{name}] {len(keys)} experiment(s), {len(tasks)} circuits, {spec['decoder']}", flush=True)

    results = {}
    every = max(1, len(tasks) // 10)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for fut in as_completed([pool.submit(decode_one, t) for t in tasks]):
            task_id, res = fut.result()
            results[task_id] = res
            if len(results) % every == 0:
                print(f"  {len(results)}/{len(tasks)} circuits ({time.time() - t0:.0f}s)", flush=True)

    decoded = {k: [[results[(k, b, d)] for d in depth_indices] for b in range(4)] for k in keys}
    out = Path(out_root) / "data" / spec["folder"] / "decoded" / spec["output"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "wb") as f:
        pickle.dump(decoded, f)
    print(f"[{name}] saved -> {out}  ({time.time() - t0:.0f}s)", flush=True)
    return decoded


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs", nargs="*", help="job names (see --list)")
    ap.add_argument("--all", action="store_true", help="run every job")
    ap.add_argument("--list", action="store_true", help="list the jobs and exit")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--out-root", default=str(ROOT / "decoded_regenerated"))
    args = ap.parse_args()
    if args.list:
        for name, s in JOBS.items():
            print(f"{name:<46} {s['decoder']:<9} data/{s['folder']}/circuits/{s['circuits']}")
        return
    names = list(JOBS) if args.all else args.jobs
    unknown = [n for n in names if n not in JOBS]
    if not names or unknown:
        ap.error(f"give job names from --list, or --all (unknown: {unknown})")
    for name in names:
        run_job(name, args.out_root, args.workers)


if __name__ == "__main__":
    main()
