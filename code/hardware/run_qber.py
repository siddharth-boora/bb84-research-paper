"""Experiment 1: does Eq. 1 hold on real quantum hardware?

Runs the 12 BB84 circuit types on an IBM quantum computer and saves every shot.
Then use analyze_qber.py to build BB84 rounds from these shots.

Examples (run from the repo root):
    python code/hardware/run_qber.py                       # least busy real device
    python code/hardware/run_qber.py --backend ibm_torino --qubit 10
    python code/hardware/run_qber.py --fake FakeTorino     # local test, no account needed

About 12 x 4000 = 48,000 shots, which uses well under a minute of the free plan's
10 minutes per month.
"""
import argparse
from common import bb84_circuit, circuit_types, get_backend, run_circuits, save_json, now_utc

p = argparse.ArgumentParser()
p.add_argument("--backend", help="IBM backend name (default: least busy)")
p.add_argument("--fake", help="use a local fake backend instead, e.g. FakeTorino")
p.add_argument("--qubit", type=int, help="physical qubit to use (default: transpiler's choice)")
p.add_argument("--shots", type=int, default=4000)
p.add_argument("--out", default=None, help="output file name in results/hardware/")
a = p.parse_args()

backend = get_backend(a.backend, a.fake)
types = circuit_types()
circs = [bb84_circuit(**t) for t in types]
print(f"Running {len(circs)} circuits x {a.shots} shots on {backend.name} ...")
shots, job_id, qubit = run_circuits(backend, circs, a.shots, a.qubit)

data = dict(backend=backend.name, fake=bool(a.fake), qubit=qubit, job_id=job_id,
            time=now_utc(), shots_per_circuit=a.shots, types=types, results=shots)
name = a.out or ("qber_fake.json" if a.fake else "qber_hardware.json")
print("Saved", save_json(data, name))
for t in types:
    k = f"bit{t['bit']}_{t['basis']}_eve{t['eve']}"
    errs = sum(b != t["bit"] for b in shots[k]) / len(shots[k])
    print(f"  {k:22s} error rate {errs:.4f}")
