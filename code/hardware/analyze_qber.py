"""Analyse Experiment 1: build BB84 rounds from real hardware shots.

For each attack fraction f, simulate many rounds of n qubits. For every qubit:
pick Alice's bit, Alice's basis and Bob's basis at random; with probability f Eve
attacks in a random basis. If the bases match (kept after sifting), Bob's result
is a randomly drawn real shot of the matching circuit. Half of the sifted bits are
used for the check, as in the paper.

Compares the measured QBER with Eq. 1, QBER = e + (f/4)(1 - 2e), where e is the
hardware's own error rate measured from the no-Eve circuits, and fits a line to
QBER vs f to compare the slope with (1 - 2e)/4.

    python code/hardware/analyze_qber.py results/hardware/qber_hardware.json
"""
import json
import os
import sys
import numpy as np
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from bb84 import qber_theory  # noqa: E402

path = sys.argv[1] if len(sys.argv) > 1 else "results/hardware/qber_hardware.json"
d = json.load(open(path))
pool = {k: np.array(v) for k, v in d["results"].items()}
rng = np.random.default_rng(2026)

# Hardware error rate with no Eve (averaged over the 4 no-Eve circuits).
e_errs = [np.mean(pool[f"bit{b}_{B}_evenone"] != b) for b in (0, 1) for B in ("Z", "X")]
e_hw = float(np.mean(e_errs))
n_noeve = sum(len(pool[f"bit{b}_{B}_evenone"]) for b in (0, 1) for B in ("Z", "X"))
print(f"Backend {d['backend']} (qubit {d['qubit']}, job {d['job_id']}, {d['time']})")
print(f"Hardware error rate with no Eve: e = {e_hw:.4f} (from {n_noeve} shots; "
      + ", ".join(f"{x:.4f}" for x in e_errs) + ")")


def one_round(n, f):
    a_bit = rng.integers(0, 2, n)
    a_basis = rng.integers(0, 2, n)
    b_basis = rng.integers(0, 2, n)
    eve = rng.random(n) < f
    e_basis = rng.integers(0, 2, n)
    keep = np.flatnonzero(a_basis == b_basis)
    check = rng.choice(keep, size=len(keep) // 2, replace=False)
    errs = 0
    for i in check:
        B = "ZX"[a_basis[i]]
        ev = "ZX"[e_basis[i]] if eve[i] else "none"
        shots = pool[f"bit{a_bit[i]}_{B}_eve{ev}"]
        errs += shots[rng.integers(len(shots))] != a_bit[i]
    return errs / len(check)


fs = [0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0]
rounds = int(os.environ.get("ROUNDS", 300))
rows = []
print(f"\n{rounds} rounds per f; check sample ~n/4 bits")
print(f"{'n':>5} {'f':>5} {'mean QBER':>10} {'95% CI':>18} {'Eq.1':>7} {'pass 11%':>9}")
for n in (1024, 4096):
    for f in fs:
        q = np.array([one_round(n, f) for _ in range(rounds)])
        m, s = q.mean(), q.std(ddof=1)
        ci = 1.96 * s / np.sqrt(rounds)
        rows.append(dict(n=n, f=f, mean=m, sd=s, lo=m - ci, hi=m + ci,
                         theory=qber_theory(f, e_hw), pass_rate=float(np.mean(q <= 0.11))))
        print(f"{n:5d} {f:5.2f} {m:10.4f}   [{m-ci:.4f}, {m+ci:.4f}] "
              f"{qber_theory(f, e_hw):7.4f} {np.mean(q <= 0.11):9.3f}")

# Direct estimate from all shots (no round sampling): QBER(f) is linear in f.
p_eve = float(np.mean([np.mean(pool[f"bit{b}_{B}_eve{E}"] != b)
                       for b in (0, 1) for B in ("Z", "X") for E in ("Z", "X")]))
slope_shots = p_eve - e_hw
sub = [r for r in rows if r["n"] == 4096]
fit = stats.linregress([r["f"] for r in sub], [r["mean"] for r in sub])
print(f"\nError rate on attacked qubits: {p_eve:.4f}  (theory e + (1-2e)/4 = {e_hw + (1-2*e_hw)/4:.4f})")
print(f"Slope of QBER vs f: from shots {slope_shots:.4f}, from round fit {fit.slope:.4f} "
      f"+/- {1.96*fit.stderr:.4f} (95%), theory (1-2e)/4 = {(1-2*e_hw)/4:.4f}")
print(f"Intercept: {fit.intercept:.4f} (theory e = {e_hw:.4f}), R^2 = {fit.rvalue**2:.4f}")

out = os.path.splitext(path)[0] + "_analysis.json"
json.dump(dict(e_hw=e_hw, p_eve=p_eve, slope_shots=slope_shots, slope_fit=fit.slope,
               slope_fit_se=fit.stderr, intercept=fit.intercept, r2=fit.rvalue**2,
               rows=rows, source=os.path.basename(path)), open(out, "w"), indent=1)
print("Saved", out)
