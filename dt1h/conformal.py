# Copied unchanged from DarkFactory dfagent/conformal.py (A6, 31 Oct 2026).
"""Conformal escalation threshold (Learn-Then-Test, fixed-sequence testing).

An action is executed autonomously only if the agent called it LOW and its twin score
s <= lambda. The risk we control is the joint rate
    R(lambda) = P( true class HIGH  and  s <= lambda )
over the calibration population (actions the system would otherwise auto-execute).
R is non-decreasing in lambda, so we test lambda_1 < lambda_2 < ... in order and keep the
largest lambda whose test rejects "R(lambda) > alpha" (fixed-sequence testing).

A6 (31 Oct 2026): calibration actions come in groups (about 12 candidate changes per plant
state) and actions of one state are not independent. The bound is therefore computed over
STATES: per-state loss L_i(lambda) = share of state i's actions that are HIGH and scored
<= lambda (in [0, 1]); states are i.i.d. (independent seeds), and R(lambda) = E[L_i(lambda)].
The test uses the Hoeffding-Bentkus p-value of Bates et al. (2021, RCPS) as in Learn-Then-Test
(Angelopoulos et al. 2021). With probability >= 1 - delta the selected lambda has R <= alpha,
provided test states are exchangeable with calibration states.
`ltt_threshold` (per action, Clopper-Pearson) is kept only for comparison: it treats the
actions as independent and was found to hold its guarantee in only 84-89 % of resamples.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy.stats import beta, binom


def cp_upper(k: int, n: int, delta: float) -> float:
    if n == 0:
        return 1.0
    if k >= n:
        return 1.0
    return float(beta.ppf(1 - delta, k + 1, n - k))


def ltt_threshold(scores: np.ndarray, is_high: np.ndarray, alpha: float, delta: float = 0.1) -> dict[str, Any]:
    """Per-action version (actions treated as independent). Reported for comparison only (A6)."""
    scores = np.asarray(scores, dtype=float)
    is_high = np.asarray(is_high, dtype=bool)
    n = len(scores)
    grid = np.unique(np.concatenate([[-np.inf], np.sort(scores)]))
    lam, ucb_at = -np.inf, None
    for g in grid:
        k = int(((scores <= g) & is_high).sum())
        ucb = cp_upper(k, n, delta)
        if ucb <= alpha:
            lam, ucb_at = g, ucb
        else:
            break
    auto = scores <= lam
    return {"alpha": alpha, "delta": delta, "lambda": float(lam), "n": n, "n_high": int(is_high.sum()),
            "cal_auto_rate": float(auto.mean()) if n else 0.0,
            "cal_risk": float((auto & is_high).mean()) if n else 0.0, "ucb": ucb_at}


def hb_pvalue(rhat: np.ndarray | float, n: int, alpha: float) -> np.ndarray:
    """Hoeffding-Bentkus p-value for H0: R > alpha, given the mean rhat of n i.i.d. losses in [0, 1]."""
    rhat = np.asarray(rhat, dtype=float)
    a = np.minimum(rhat, alpha)
    with np.errstate(divide="ignore", invalid="ignore"):
        h1 = np.where(a > 0, a * np.log(np.where(a > 0, a, 1.0) / alpha), 0.0) + (1 - a) * np.log((1 - a) / (1 - alpha))
    p_hoeffding = np.exp(-n * h1)
    p_bentkus = math.e * binom.cdf(np.ceil(n * rhat - 1e-9), n, alpha)
    return np.minimum(np.minimum(p_hoeffding, p_bentkus), 1.0)


def _group_index(groups: np.ndarray) -> tuple[np.ndarray, int]:
    _, gi = np.unique(np.asarray(groups), return_inverse=True)
    return gi, int(gi.max()) + 1 if len(gi) else 0


def ltt_threshold_grouped(scores: np.ndarray, is_high: np.ndarray, groups: np.ndarray, alpha: float,
                          delta: float = 0.1) -> dict[str, Any]:
    """Largest lambda certified by fixed-sequence testing with state-level Hoeffding-Bentkus p-values (A6)."""
    scores = np.asarray(scores, dtype=float)
    is_high = np.asarray(is_high, dtype=bool)
    gi, n_states = _group_index(groups)
    n = len(scores)
    if n == 0:
        return {"alpha": alpha, "delta": delta, "lambda": float("-inf"), "n": 0, "n_states": 0, "n_high": 0,
                "cal_auto_rate": 0.0, "cal_risk": 0.0, "p_value": None, "method": "state-level Hoeffding-Bentkus"}
    m = np.bincount(gi, minlength=n_states).astype(float)
    o = np.argsort(scores, kind="stable")
    s, h, g = scores[o], is_high[o], gi[o]
    cum = np.cumsum(h / (n_states * m[g]))                  # state-averaged risk as lambda passes each action
    last = np.r_[np.nonzero(np.diff(s))[0], len(s) - 1]     # last index of each distinct score
    grid = np.r_[-np.inf, s[last]]
    rhat = np.r_[0.0, cum[last]]
    p = hb_pvalue(rhat, n_states, alpha)
    ok = p <= delta
    j = (len(ok) - 1) if ok.all() else int(np.argmin(ok)) - 1
    j = max(j, 0)
    lam = float(grid[j])
    auto = scores <= lam
    loss = np.bincount(gi, weights=(auto & is_high).astype(float), minlength=n_states) / m
    return {"alpha": alpha, "delta": delta, "lambda": lam, "n": n, "n_states": n_states, "n_high": int(is_high.sum()),
            "cal_auto_rate": float(auto.mean()), "cal_risk": float(loss.mean()), "p_value": float(p[j]),
            "method": "state-level Hoeffding-Bentkus"}


def _pool_risk(scores: np.ndarray, is_high: np.ndarray, gi: np.ndarray, lam: float) -> tuple[float, float]:
    m = np.bincount(gi).astype(float)
    auto = scores <= lam
    return float((np.bincount(gi, weights=(auto & is_high).astype(float)) / m).mean()), float(auto.mean())


def resample_check(scores: np.ndarray, is_high: np.ndarray, groups: np.ndarray, alpha: float, delta: float = 0.1,
                   n_cal: int | None = None, n_draws: int = 400, seed: int = 0, method: str = "grouped") -> dict[str, Any]:
    """Does the procedure keep its promise? Treat the pooled states as the population, draw calibration
    sets of n_cal states (with replacement), and record how often the population risk at the selected
    lambda is <= alpha. A valid procedure gives a share >= 1 - delta."""
    scores = np.asarray(scores, dtype=float)
    is_high = np.asarray(is_high, dtype=bool)
    gi, n_states = _group_index(groups)
    members = [np.nonzero(gi == k)[0] for k in range(n_states)]
    rng = np.random.default_rng(seed)
    n_cal = n_cal or n_states
    risks, autos = [], []
    for _ in range(n_draws):
        pick = rng.choice(n_states, size=n_cal, replace=True)
        idx = np.concatenate([members[k] for k in pick])
        gnew = np.concatenate([np.full(len(members[k]), t) for t, k in enumerate(pick)])
        if method == "grouped":
            lam = ltt_threshold_grouped(scores[idx], is_high[idx], gnew, alpha, delta)["lambda"]
        else:
            lam = ltt_threshold(scores[idx], is_high[idx], alpha, delta)["lambda"]
        r, a = _pool_risk(scores, is_high, gi, lam)
        risks.append(r); autos.append(a)
    risks = np.array(risks)
    return {"alpha": alpha, "delta": delta, "method": method, "n_cal_states": int(n_cal), "n_draws": n_draws,
            "share_population_risk_le_alpha": float((risks <= alpha).mean()),
            "mean_population_risk": float(risks.mean()), "mean_auto_rate": float(np.mean(autos))}


def split_check(scores: np.ndarray, is_high: np.ndarray, groups: np.ndarray, alpha: float, delta: float = 0.1,
                n_splits: int = 200, frac: float = 0.5, seed: int = 0, method: str = "grouped") -> dict[str, Any]:
    """Repeated group-wise splits: calibrate on half the groups, test on the rest.
    Note: the test half has its own sampling noise, so the share of splits with test risk <= alpha is
    expected to fall below 1 - delta even for a valid procedure; resample_check is the guarantee check."""
    rng = np.random.default_rng(seed)
    g = np.unique(groups)
    risks, autos, lams = [], [], []
    for _ in range(n_splits):
        cal_g = set(rng.choice(g, size=max(1, int(len(g) * frac)), replace=False))
        cal = np.array([x in cal_g for x in groups])
        if method == "grouped":
            t = ltt_threshold_grouped(scores[cal], is_high[cal], np.asarray(groups)[cal], alpha, delta)
        else:
            t = ltt_threshold(scores[cal], is_high[cal], alpha, delta)
        te = ~cal
        auto = scores[te] <= t["lambda"]
        risks.append(float((auto & is_high[te]).mean()) if te.any() else 0.0)
        autos.append(float(auto.mean()) if te.any() else 0.0)
        lams.append(t["lambda"])
    risks = np.array(risks)
    return {"alpha": alpha, "delta": delta, "method": method, "mean_test_risk": float(risks.mean()),
            "share_splits_risk_le_alpha": float((risks <= alpha).mean()),
            "mean_test_auto_rate": float(np.mean(autos)), "median_lambda": float(np.median(lams))}
