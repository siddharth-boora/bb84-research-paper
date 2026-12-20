"""Experiment 2a: does real quantum hardware noise drift like the model in the paper?

IBM recalibrates its devices about once a day and keeps the history. This script
downloads the past calibration data for one device and records, for each day,
the readout error (the chance a measurement gives the wrong bit, which acts like
BB84's channel bit-flip noise e) and the single-qubit gate error.

    python code/hardware/calibration_drift.py --backend ibm_torino --days 90
    python code/hardware/fit_drift.py results/hardware/calibration_ibm_torino.csv

Uses no QPU time (it only reads stored data).
"""
import argparse
import csv
import datetime as dt
import os
import statistics

from common import RESULTS, get_backend

p = argparse.ArgumentParser()
p.add_argument("--backend", help="IBM backend name (default: least busy)")
p.add_argument("--days", type=int, default=90)
p.add_argument("--step-hours", type=float, default=24)
p.add_argument("--qubits", default="", help="comma list of qubits to record individually (default: 5 qubits)")
a = p.parse_args()

backend = get_backend(a.backend)
nq = backend.num_qubits
watch = [int(x) for x in a.qubits.split(",")] if a.qubits else list(range(0, nq, max(1, nq // 5)))[:5]
now = dt.datetime.now(dt.timezone.utc)
times = [now - dt.timedelta(hours=a.step_hours * k) for k in range(int(a.days * 24 / a.step_hours), -1, -1)]

os.makedirs(RESULTS, exist_ok=True)
path = os.path.join(RESULTS, f"calibration_{backend.name}.csv")
seen = set()
with open(path, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["query_time", "calibration_time", "median_readout_error", "mean_readout_error",
                "median_sx_error"] + [f"readout_q{q}" for q in watch])
    for t in times:
        try:
            props = backend.properties(datetime=t.replace(tzinfo=None))
        except Exception as exc:  # noqa: BLE001
            print(f"{t:%Y-%m-%d %H:%M}: no data ({exc.__class__.__name__}: {exc})")
            continue
        if props is None:
            print(f"{t:%Y-%m-%d %H:%M}: no data")
            continue
        stamp = str(props.last_update_date)
        if stamp in seen:          # same calibration as the previous query
            continue
        seen.add(stamp)
        ro = []
        for q in range(nq):
            try:
                ro.append(props.readout_error(q))
            except Exception:  # noqa: BLE001
                pass
        sx = []
        for q in range(nq):
            try:
                sx.append(props.gate_error("sx", q))
            except Exception:  # noqa: BLE001
                pass
        per_q = []
        for q in watch:
            try:
                per_q.append(props.readout_error(q))
            except Exception:  # noqa: BLE001
                per_q.append("")
        w.writerow([t.isoformat(timespec="minutes"), stamp,
                    statistics.median(ro) if ro else "", statistics.mean(ro) if ro else "",
                    statistics.median(sx) if sx else ""] + per_q)
        print(f"{stamp}: median readout error {statistics.median(ro):.4f}")
print("Saved", path, f"({len(seen)} distinct calibrations)")
