"""Fit the paper's drift model to a measured error-rate time series.

The paper's model (Eq. 3) is e_{t+1} = e_t + theta (mu - e_t) + sigma * N(0,1),
with theta = 0.1 and sigma = 0.3 mu. Rewritten, e_{t+1} = (1 - theta) e_t + theta mu + noise,
so a straight-line fit of e_{t+1} against e_t gives theta (from the slope), mu
(from the intercept) and sigma (from the scatter around the line).

Two caveats are printed with the result: each point is itself a noisy estimate,
which adds scatter, and the time step here (one calibration or one tracking run)
is not the same as one 'round' in the paper.

    python code/hardware/fit_drift.py results/hardware/calibration_ibm_torino.csv [column]
    python code/hardware/fit_drift.py results/hardware/drift_track_ibm_torino.csv qber
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats


def fit_ou(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    fit = stats.linregress(x[:-1], x[1:])
    theta = 1 - fit.slope
    mu = fit.intercept / theta if theta > 0 else float("nan")
    resid = x[1:] - (fit.slope * x[:-1] + fit.intercept)
    sigma = resid.std(ddof=2)
    # Lag-1 autocorrelation and a 95% CI for theta from the slope's standard error.
    return dict(n=len(x), mean=x.mean(), sd=x.std(ddof=1), cv=x.std(ddof=1) / x.mean(),
                theta=theta, theta_lo=theta - 1.96 * fit.stderr, theta_hi=theta + 1.96 * fit.stderr,
                mu=mu, sigma=sigma, sigma_over_mu=sigma / mu if mu else float("nan"),
                lag1=np.corrcoef(x[:-1], x[1:])[0, 1])


if __name__ == "__main__":
    df = pd.read_csv(sys.argv[1])
    col = sys.argv[2] if len(sys.argv) > 2 else ("qber" if "qber" in df else "median_readout_error")
    r = fit_ou(df[col])
    print(f"{sys.argv[1]} column '{col}': {r['n']} points")
    print(f"  mean {r['mean']:.4f}, SD {r['sd']:.4f}, relative spread SD/mean {r['cv']:.2f}")
    print(f"  lag-1 autocorrelation {r['lag1']:.2f}  (0 = no memory, 1 = slow drift)")
    print(f"  theta {r['theta']:.3f} (95% CI {r['theta_lo']:.3f} to {r['theta_hi']:.3f}); paper uses 0.1")
    print(f"  mu {r['mu']:.4f}, sigma {r['sigma']:.4f}, sigma/mu {r['sigma_over_mu']:.2f}; paper uses 0.3")
