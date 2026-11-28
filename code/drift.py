"""Drifting channel noise and Eve's strategies (Sections 2.3 and 2.4).
 
Noise follows the Ornstein-Uhlenbeck model from Mordarski et al. (arXiv:2610.01792),
Equation 3 in the research paper:
e[t+1] = e[t] + kappa*(mu - e[t]) + sigma*(random normal number)
The noise is kept between 1% and 30%.
A round is aborted if the measured QBER on the check sample is above 11%.
"""
import numpy as np
from scipy.stats import binom
from bb84 import qber_theory
 
LIMIT = 0.11
F_GRID = np.round(np.linspace(0, 1, 401), 4)
P_GRID = np.round(np.arange(0.0, 0.3001, 0.0025), 4)
 
 
def ou_paths(rng, episodes, T, mu=0.10, sigma=0.03, kappa=0.1, lo=0.01, hi=0.30):
    """Noise paths, starting from the stationary distribution."""
    sd = sigma / np.sqrt(2 * kappa)
    p = np.empty((episodes, T))
    p[:, 0] = np.clip(mu + sd * rng.standard_normal(episodes), lo, hi)
    for t in range(1, T):
        p[:, t] = np.clip(p[:, t - 1] + kappa * (mu - p[:, t - 1])
                          + sigma * rng.standard_normal(episodes), lo, hi)
    return p
 
 
def pass_table(n, check_fraction=0.5):
    """P(round passes the 11% check) on a grid of noise p (rows) and intercept f (cols)."""
    k = np.arange(n + 1)
    pk = binom.pmf(k, n, 0.5)
    m = np.floor(check_fraction * k).astype(int)
    thr = np.floor(LIMIT * m + 1e-12)
    table = np.empty((P_GRID.size, F_GRID.size))
    for i, p in enumerate(P_GRID):
        q = qber_theory(F_GRID, p)[:, None]
        pe = binom.cdf(thr[None, :], np.maximum(m, 1)[None, :], q)
        pe[:, m == 0] = 1.0
        table[i] = pe @ pk
    return table
 
 
class Eve:
    """Picks Eve's intercept fraction f each round.
 
    fixed:   same f every round (knob = f)
    delayed: largest f whose pass chance is >= knob, using the noise estimated from
             the previous round's QBER
    instant: same, but using the true noise (not used in the paper)
    """
 
    def __init__(self, kind, knob, table, mu):
        self.kind, self.knob, self.table, self.mu = kind, knob, table, mu
 
    def f_for(self, p_est):
        if self.kind == "fixed":
            return np.full(p_est.shape, self.knob)
        row = np.clip(np.rint(p_est / 0.0025).astype(int), 0, P_GRID.size - 1)
        ok = self.table[row] >= self.knob
        idx = np.where(ok.any(1), F_GRID.size - 1 - np.argmax(ok[:, ::-1], 1), 0)
        f = F_GRID[idx]
        f[~ok[:, 0]] = 0.0
        return f
 
 
def run_episodes(rng, eve, p_paths, n, check_fraction=0.5):
    """Simulate every session round by round."""
    E, T = p_paths.shape
    f_hist = np.zeros((E, T)); acc = np.zeros((E, T), bool)
    p_est = np.full(E, eve.mu)
    for t in range(T):
        p = p_paths[:, t]
        f = eve.f_for(p if eve.kind == "instant" else p_est)
        k = rng.binomial(n, 0.5, E)
        m = np.floor(check_fraction * k).astype(int)
        x = rng.binomial(m, qber_theory(f, p))
        qhat = np.where(m > 0, x / np.maximum(m, 1), 0.0)
        acc[:, t] = qhat <= LIMIT + 1e-12
        f_hist[:, t] = f
        # estimate the noise from the QBER, removing Eve's own errors
        p_est = np.clip((qhat - f / 4) / np.maximum(1 - f / 2, 1e-9), 0.0, 0.30)
    return f_hist, acc
 
 
def gain_at(pts, budget):
    """Eve's best information gain when the number of extra aborts is limited. Not attacking counts as an option."""
    pts = np.vstack([[0.0, 0.0], pts])
    pts[:, 0] = np.maximum(pts[:, 0], 0.0)
    o = np.argsort(pts[:, 0]); x = pts[o, 0]; y = np.maximum.accumulate(pts[o, 1])
    return float(np.interp(budget, x, y, right=y[-1]))
 
 
def curves(n, paths, kind, knobs, table, mu, seed=7):
    """Extra aborts and Eve's information gain for each knob value."""
    _, a0 = run_episodes(np.random.default_rng(seed + 1), Eve("fixed", 0.0, table, mu), paths, n)
    honest = 1 - a0.mean()
    pts = []
    for kn in knobs:
        f, acc = run_episodes(np.random.default_rng(seed), Eve(kind, kn, table, mu), paths, n)
        pts.append((1 - acc.mean() - honest, float(np.mean(f * acc))))
    return honest, np.array(pts)
 
 
def crossover(mu, diff):
    """Noise level where drift gain minus steady gain crosses zero."""
    for i in range(1, len(mu)):
        if diff[i - 1] <= 0 < diff[i]:
            return mu[i - 1] + (mu[i] - mu[i - 1]) * (-diff[i - 1]) / (diff[i] - diff[i - 1])
    return np.nan if diff[0] <= 0 else mu[0]
 
