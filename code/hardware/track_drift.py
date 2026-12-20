"""Experiment 2b: measure BB84's error rate on real hardware repeatedly over time.

Each run sends the 4 no-Eve BB84 circuits (bit 0/1, basis Z/X) on the same physical
qubit and appends the measured QBER, with a timestamp, to
results/hardware/drift_track_<backend>.csv. Run it every few hours for about a week,
for example with cron on a Mac or Linux computer:

    0 */6 * * * cd /path/to/bb84-research-paper && python3 code/hardware/track_drift.py --backend ibm_torino --qubit 10

Each run is 4 x 2000 shots, a few seconds of QPU time, so 28 runs (every 6 hours
for a week) fits in the free plan.
"""
import argparse
import csv
import os

from common import RESULTS, bb84_circuit, circuit_types, get_backend, now_utc, run_circuits

p = argparse.ArgumentParser()
p.add_argument("--backend")
p.add_argument("--fake")
p.add_argument("--qubit", type=int, required=True, help="keep the same physical qubit every run")
p.add_argument("--shots", type=int, default=2000)
a = p.parse_args()

backend = get_backend(a.backend, a.fake)
types = circuit_types(include_eve=False)
shots, job_id, qubit = run_circuits(backend, [bb84_circuit(**t) for t in types], a.shots, a.qubit)
errs = total = 0
for t in types:
    res = shots[f"bit{t['bit']}_{t['basis']}_evenone"]
    errs += sum(b != t["bit"] for b in res)
    total += len(res)
qber = errs / total

os.makedirs(RESULTS, exist_ok=True)
path = os.path.join(RESULTS, f"drift_track_{backend.name}{'_fake' if a.fake else ''}.csv")
new = not os.path.exists(path)
with open(path, "a", newline="") as fh:
    w = csv.writer(fh)
    if new:
        w.writerow(["time", "backend", "qubit", "shots", "errors", "qber", "job_id"])
    w.writerow([now_utc(), backend.name, qubit, total, errs, f"{qber:.5f}", job_id])
print(f"{now_utc()} {backend.name} q{qubit}: QBER {qber:.4f} ({errs}/{total}) -> {path}")
