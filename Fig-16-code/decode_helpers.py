"""Decoding and fitting helpers for decode.ipynb.

Self-contained: needs only numpy, scipy, stim, pymatching and beliefmatching, so this
file, decode.ipynb and data/ are the whole package -- no HeavyHex_code, no qiskit, no
raw IQ, no GMMs.

The decoder workers live here rather than in the notebook because a process pool on
Windows (and macOS) spawns fresh interpreters, which can only run functions they can
import -- a function defined in a notebook cell cannot be pickled by reference.
"""

import gzip
import os
import time
from pathlib import Path

import numpy as np
import pymatching
import stim
from scipy.optimize import curve_fit

# ---------------------------------------------------------------------------
# Experiment layout
# ---------------------------------------------------------------------------

# The four d = 7 memory experiments (dropout configurations), keyed as in the original
# CreateSubmitDecodeIQ notebook so results can be compared with its pickles directly.
EXPERIMENTS = [
    'memory_dynamic_2_7_d7_no_dropouts',
    'memory_dynamic_2_7_d7_q46_dropout',
    'memory_dynamic_2_7_d7_q85_dropout',
    'memory_dynamic_2_7_d7_both_dropouts',
]

# Each experiment is 40 circuits: 4 initial states x 10 depths, basis-major, so circuit
# index i is basis BASES[i // 10] at ROUNDS_TO_DO[i % 10] syndrome extraction rounds.
BASES = ['|0>', '|+>', '|1>', '|->']
ROUNDS_TO_DO = [0, 1, 2, 4, 6, 8, 12, 16, 20, 30]


def circuit_index(basis_ix, depth_ix):
    """Position of (basis, depth) in an experiment's flat list of 40 circuits."""
    return basis_ix * len(ROUNDS_TO_DO) + depth_ix


def circuit_filename(basis_ix, depth_ix):
    return f'basis{basis_ix}_rounds{ROUNDS_TO_DO[depth_ix]:02d}.stim.gz'


def load_circuits(circuit_dir):
    """
    Read the decoding circuits: {experiment: [40 circuit strings]}.

    These are the ACES-noise stim circuits the original decode used -- the noise
    annotations are what build the detector error model, and the measurement order is
    what the binarised bits are aligned to. They are kept as the original text (gzipped,
    byte for byte) rather than regenerated, since regenerating needs the full HeavyHex
    library and the ACES characterisation.
    """
    circuit_dir = Path(circuit_dir)
    circuits = {}
    for exp in EXPERIMENTS:
        circuits[exp] = []
        for basis_ix in range(len(BASES)):
            for depth_ix in range(len(ROUNDS_TO_DO)):
                path = circuit_dir / exp / circuit_filename(basis_ix, depth_ix)
                with gzip.open(path, 'rb') as f:
                    circuits[exp].append(f.read().decode('utf-8'))
    return circuits


def unpack_bits(packed, n_meas):
    """Packed (nshots, ceil(n_meas / 8)) uint8 -> (nshots, n_meas) bool, stim bit order."""
    return np.unpackbits(packed, axis=1, count=n_meas, bitorder='little').astype(bool)


# ---------------------------------------------------------------------------
# Decoding
# ---------------------------------------------------------------------------

def decode_shots(circuit_text, packed, belief=True):
    """
    Decode every shot of one circuit.

    packed is the bit-packed measurement record, (nshots, ceil(num_measurements / 8))
    uint8 -- an entry of binarised_data[experiment].

    Returns (obs_flip, failed), two bool arrays of shape (nshots,): whether the
    observable was actually flipped, and whether the decoder's prediction got it wrong.

    Both decoders treat each shot independently (BeliefMatching.decode_batch is a loop
    over decode), so a shot's outcome does not depend on which other shots are decoded
    alongside it. That is what lets decode.ipynb decode every shot once and apply any
    post-selection cutoff afterwards as a mask.
    """
    circuit = stim.Circuit(circuit_text)
    if packed.shape[1] != (circuit.num_measurements + 7) // 8:
        raise ValueError(f"expected {(circuit.num_measurements + 7) // 8} bytes per shot "
                         f"for {circuit.num_measurements} measurements, got {packed.shape[1]}")

    measurements = unpack_bits(packed, circuit.num_measurements)
    converter = circuit.compile_m2d_converter()
    detection_events, observable_flips = converter.convert(
        measurements=measurements, separate_observables=True,
    )
    detector_error_model = circuit.detector_error_model(
        decompose_errors=True, approximate_disjoint_errors=True,
    )

    if belief:
        from beliefmatching import BeliefMatching
        matcher = BeliefMatching.from_detector_error_model(detector_error_model)
    else:
        matcher = pymatching.Matching.from_detector_error_model(detector_error_model)
    predictions = matcher.decode_batch(detection_events)

    obs = np.asarray(observable_flips).reshape(len(detection_events), -1)
    pred = np.asarray(predictions).reshape(len(detection_events), -1)
    return obs.any(axis=1), np.any(obs != pred, axis=1)


def _decode_job(job):
    job_id, circuit_text, packed, belief = job
    return job_id, decode_shots(circuit_text, packed, belief=belief)


def decode_circuits_parallel(jobs, belief=True, chunk_shots=2048, max_workers=None,
                             on_circuit_done=None):
    """
    Decode many circuits across a process pool.

    jobs is a list of (key, circuit_text, packed) -- key is any hashable label. Each
    circuit's shots are split into chunks of chunk_shots so the deep circuits, which
    dominate the runtime, are spread over several workers; the chunks are stitched back
    together in order. Deepest circuits are submitted first so the pool does not finish
    on one straggler.

    on_circuit_done(key, obs_flip, failed) is called as each circuit completes, which is
    how decode.ipynb checkpoints its cache.

    Returns {key: (obs_flip, failed)}.
    """
    from concurrent.futures import ProcessPoolExecutor, as_completed

    jobs = sorted(jobs, key=lambda j: len(j[1]), reverse=True)
    chunks, n_chunks = [], {}
    for key, circuit_text, packed in jobs:
        starts = range(0, packed.shape[0], chunk_shots)
        n_chunks[key] = len(starts)
        for c, s in enumerate(starts):
            chunks.append(((key, c), circuit_text, packed[s:s + chunk_shots], belief))

    n_workers = max(1, min(max_workers or os.cpu_count() or 1, len(chunks)))
    pending = {key: {} for key in n_chunks}
    results = {}
    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        futures = [pool.submit(_decode_job, chunk) for chunk in chunks]
        for fut in as_completed(futures):
            (key, c), part = fut.result()
            pending[key][c] = part
            if len(pending[key]) == n_chunks[key]:
                done = pending.pop(key)
                obs_flip = np.concatenate([done[i][0] for i in range(n_chunks[key])])
                failed = np.concatenate([done[i][1] for i in range(n_chunks[key])])
                results[key] = (obs_flip, failed)
                if on_circuit_done is not None:
                    on_circuit_done(key, obs_flip, failed)
                print(f"  {len(results)}/{len(n_chunks)} decoded {key} "
                      f"[{time.perf_counter() - start:.0f} s]", flush=True)
    return results


def tally(obs_flip, failed, accepted):
    """
    Per-shot outcomes -> (flips_obs, num_errors, num_accepted, num_rejected).

    This is the 4-tuple layout of the original decoded_iq_*.pickle files: errors are
    counted over the accepted shots only.
    """
    accepted = np.asarray(accepted, dtype=bool)
    return (int(obs_flip[accepted].sum()), int(failed[accepted].sum()),
            int(accepted.sum()), int((~accepted).sum()))

def exp_decay(x, a, b):
    """0.5 * (1 - a * exp(-x / b))"""
    return 0.5*(1-a*np.exp(-(x/b)))


def extractEpsilon(tau):
    """Logical error per round, epsilon = 1/2 * (1 - exp(-1/tau))."""
    return 1/2*(1-np.exp(-1/tau))


def extractEpsilonUncertainty(tau, sigma_tau):
    """Propagate sigma_tau to epsilon: |d epsilon / d tau| * sigma_tau."""
    return np.exp(-1 / tau) / (2 * tau**2) * sigma_tau


def fit_data(x_data, y_data, sigma=None, return_cov=False):
    """
    Fit each dataset in y_data to exp_decay against x_data.

    sigma, if given, is one array per dataset; the fit is then weighted with
    absolute_sigma=True. Returns the parameter arrays, plus the covariance matrices if
    return_cov.
    """
    param_list = []
    cov_list = []
    sigmas = [None] * len(y_data) if sigma is None else sigma
    if len(sigmas) != len(y_data):
        raise ValueError(
            f"sigma must have one entry per dataset in y_data "
            f"({len(y_data)} expected, {len(sigmas)} given)"
        )
    for y, s in zip(y_data, sigmas):
        params1, pcov = curve_fit(exp_decay, x_data, y, sigma=s,
                                  absolute_sigma=s is not None)
        param_list.append(params1)
        cov_list.append(pcov)
    if return_cov:
        return tuple(param_list), tuple(cov_list)
    return tuple(param_list)
