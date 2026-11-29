"""Paired circular blocks; basic intervals and centered equal-tail null evidence."""
import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests


def bootstrap(paired, length=20, replications=9999, confidence=.95, seed=20271101):
    x = paired[["SPY", "EEM"]].to_numpy(dtype=float)
    n = len(x)
    if not np.isfinite(x).all() or not 1 <= length < n or replications < 99 or not 0 < confidence < 1:
        raise ValueError("Invalid bootstrap inputs")
    if paired.index.has_duplicates or not paired.index.is_monotonic_increasing:
        raise ValueError("Bootstrap requires unique ordered dates")
    rng = np.random.default_rng(seed)
    draws = np.empty((replications, 3))
    for b in range(replications):
        starts = rng.integers(0, n, size=int(np.ceil(n/length)))
        indexes = ((starts[:, None]+np.arange(length)) % n).ravel()[:n]
        m = x[indexes].mean(axis=0)
        draws[b] = [m[0], m[1], m[1]-m[0]]
    estimate = np.r_[x.mean(axis=0), np.mean(x[:, 1]-x[:, 0])]
    alpha = 1-confidence
    rows = []
    for j, label in enumerate(("SPY", "EEM", "contrast")):
        lower, upper = np.quantile(draws[:, j], [alpha/2, 1-alpha/2])
        null = draws[:, j]-estimate[j]
        p = min(1., 2*min((1+np.sum(null >= estimate[j]))/(replications+1),
                         (1+np.sum(null <= estimate[j]))/(replications+1)))
        low, high = 2*estimate[j]-upper, 2*estimate[j]-lower
        rows.append({"estimand": label, "estimate": float(estimate[j]), "ci_low": float(low), "ci_high": float(high),
            "p_value": float(p), "n": n, "block_length": length, "replications": replications,
            "confidence": confidence, "seed": seed, "reject_zero_by_ci": bool(low > 0 or high < 0),
            "method": "paired circular moving blocks; basic CI; centered equal-tail null"})
    # One supporting two-market family per block. Primary contrast remains a single distinct hypothesis.
    adjusted = multipletests([rows[0]["p_value"], rows[1]["p_value"]], method="holm")[1]
    for row, p in zip(rows[:2], adjusted):
        row["supporting_holm_p"] = float(p)
    rows[2]["supporting_holm_p"] = None
    return rows


def suite(paired, settings):
    return pd.DataFrame([row for length in settings["block_lengths"] for row in bootstrap(
        paired, length, settings["replications"], settings["confidence"], settings["seed"])])
