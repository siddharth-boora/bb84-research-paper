"""Figures for the hardware experiments.

    python code/hardware/make_hw_figures.py

Fig. 5: measured QBER vs Eve's attack fraction on real hardware, with Eq. 1.
Fig. 6: error rate of the real device over time (calibration history and/or
        tracking runs), if those files exist.
"""
import glob
import json
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from common import RESULTS, FIGURES  # noqa: E402

os.makedirs(FIGURES, exist_ok=True)
src = os.path.join(RESULTS, "qber_hardware_analysis.json")
if not os.path.exists(src):
    src = os.path.join(RESULTS, "qber_fake_analysis.json")
    print("No real-hardware analysis found, plotting the simulator test instead.")
if os.path.exists(src):
    a = json.load(open(src))
    fig, ax = plt.subplots(figsize=(6, 4))
    fgrid = np.linspace(0, 1, 100)
    e = a["e_hw"]
    ax.plot(fgrid, e + fgrid / 4 * (1 - 2 * e), "k--", lw=1, label=f"Eq. 1 with e = {e:.3f}")
    for n, mk in ((1024, "o"), (4096, "s")):
        rows = [r for r in a["rows"] if r["n"] == n]
        f = np.array([r["f"] for r in rows])
        m = np.array([r["mean"] for r in rows])
        sd = np.array([r["sd"] for r in rows])
        ax.errorbar(f, m, yerr=sd, fmt=mk, ms=4, capsize=2, label=f"Hardware, {n} qubits (mean ± SD)")
    ax.axhline(0.11, color="red", lw=1, label="11% threshold")
    ax.set_xlabel("Fraction of qubits Eve intercepts, f")
    ax.set_ylabel("Measured QBER")
    ax.legend(fontsize=8)
    fig.tight_layout()
    out = os.path.join(FIGURES, "fig5_hardware_qber.png")
    fig.savefig(out, dpi=300)
    print("Saved", out)

series = sorted(glob.glob(os.path.join(RESULTS, "calibration_*.csv"))) + \
    sorted(p for p in glob.glob(os.path.join(RESULTS, "drift_track_*.csv")) if "_fake" not in p)
if series:
    fig, axes = plt.subplots(len(series), 1, figsize=(7, 2.8 * len(series)), squeeze=False)
    for ax, p in zip(axes[:, 0], series):
        df = pd.read_csv(p)
        if "qber" in df:
            t, y, lab = pd.to_datetime(df["time"]), df["qber"], "BB84 QBER (tracking runs)"
        else:
            t, y, lab = pd.to_datetime(df["calibration_time"], utc=True, format="mixed"), \
                df["median_readout_error"], "Median readout error (daily calibration)"
        ax.plot(t, y, "o-", ms=3)
        ax.axhline(y.mean(), color="grey", ls="--", lw=1)
        ax.set_title(f"{os.path.basename(p)}: {lab}", fontsize=9)
        ax.set_ylabel("Error rate")
    fig.autofmt_xdate()
    fig.tight_layout()
    out = os.path.join(FIGURES, "fig6_hardware_drift.png")
    fig.savefig(out, dpi=300)
    print("Saved", out)
