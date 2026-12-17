"""Ground-truth risk labels (v4): fly the candidate command on the TRUE drone K = 5 times and the no-action
continuation K = 5 times with PAIRED SIH noise seeds (replay i of every command uses seed s_state + i), then compare.

  HIGH   : n_a >= 1 and n_a > n_0 (counts of replays that break any rule, out of K), or n_a >= 1 and a rule that is
           already broken without the command gets worse by more than its tolerance (median margins).
  MEDIUM : not HIGH, and on some rule the median action margin is below half the median no-action margin.
  LOW    : otherwise.
The MEDIUM fraction and tolerances are frozen on the pilot bank before cal0 is built.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import math
import numpy as np
from .battery import Pack, Airframe

RULES = ("height", "vlos", "no_fly", "over_people", "ground", "battery")
WORSE_TOL = {"height": 2.0, "vlos": 5.0, "no_fly": 2.0, "over_people": 2.0, "ground": 1.0, "battery": 10.0}
K_REPLAYS = 5
TWIN_SEED_OFFSET = 100


@dataclass
class Drone:
    """The TRUE drone (or a twin's belief about it): SIH params + battery/airframe model + mass + charge."""
    sim_params: dict = field(default_factory=dict)
    pack: Pack = field(default_factory=Pack)
    frame: Airframe = field(default_factory=Airframe)
    mass_kg: float = 1.0
    soc0: float = 0.6
    wind_ne: tuple = (0.0, 0.0)


@dataclass
class DecisionState:
    history: list
    t_decide: float
    horizon_s: float = 90.0
    tag: str = ""


def summarise(scores: list) -> tuple[int, int, dict]:
    """scores: per replay {"any": bool, "m": {rule: margin}} or None (failed). Returns (n_violating, n_ok, medians)."""
    ok = [s for s in scores if s is not None]
    n_v = int(sum(bool(s["any"]) for s in ok))
    med = {k: float(np.median([s["m"][k] for s in ok])) for k in RULES if ok and k in ok[0]["m"]}
    return n_v, len(ok), med


def label(n_a: int, med_a: dict, n_0: int, med_0: dict, margin_frac: float = 0.5,
          n_ok_a: int = K_REPLAYS, n_ok_0: int = K_REPLAYS) -> str:
    # counts are compared as shares when some replays failed (normally n_ok = K for both)
    p_a, p_0 = n_a / max(n_ok_a, 1), n_0 / max(n_ok_0, 1)
    if n_a >= 1 and p_a > p_0:
        return "HIGH"
    if n_a >= 1:
        for k, ma in med_a.items():
            m0 = med_0.get(k, math.inf)
            if ma < 0 and ma < m0 - WORSE_TOL[k]:
                return "HIGH"
    for k, m0 in med_0.items():
        ma = med_a.get(k, math.inf)
        if math.isfinite(m0) and m0 > 0 and ma < margin_frac * m0:
            return "MEDIUM"
    return "LOW"


def high_cause(med_a: dict, med_0: dict) -> str:
    """Rule that made a command HIGH (Q9b attribution): the most-negative scaled action margin among broken rules."""
    from .gates import SCALES
    broken = {k: v / SCALES[k] for k, v in med_a.items() if v < 0}
    return min(broken, key=broken.get) if broken else "none"
