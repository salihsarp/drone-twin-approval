"""Scoring of stored flight traces (v4): battery along the flight, rule margins, labels, twin assessment.

A scoring configuration `cfg` (dict) holds everything that can change WITHOUT re-flying (Part 3 of the v4 file):
  horizon (s after the decision), v_empty (V/cell), tip (hover tip speed), law ({"b","c"}), fixed_c1 (bool),
  people_min (m), cap_bound (recal-est capacity bound), margin_frac (MEDIUM rule).
"""
from __future__ import annotations
from dataclasses import replace
import math
import numpy as np
from .battery import along_flight
from .rules import check
from .labels import summarise, label, high_cause, K_REPLAYS

DEFAULT_CFG = {"horizon": 90.0, "v_empty": 3.50, "tip": 66.0, "law": {"b": 1.2, "c": 1.3}, "fixed_c1": False,
               "people_min": 30.0, "cap_bound": 0.05, "margin_frac": 0.5}

_DT = {"t": np.float32, "pos": np.float32, "vel": np.float32, "q": np.float16, "u": np.float16, "hover": np.float16}


def pack_grid(g: dict) -> dict:
    return {k: np.asarray(g[k]).astype(_DT[k]) for k in _DT}


def unpack_grid(g: dict) -> dict:
    return {k: np.asarray(g[k], dtype=float) for k in _DT}


def cfg_of(cfg: dict | None) -> dict:
    out = dict(DEFAULT_CFG)
    out.update(cfg or {})
    return out


def adjust(drone, cfg):
    """Apply scoring-only settings (cutoff voltage, tip speed, RC sensitivity) to a drone's pack/airframe."""
    pack = replace(drone.pack, v_empty_cell=cfg["v_empty"], fixed_c1=cfg["fixed_c1"])
    frame = replace(drone.frame, tip_speed_hover=cfg["tip"])
    return replace(drone, pack=pack, frame=frame)


V_REF_CELL = 3.70     # amendment A5 clipping diagnostic: SIH_T_MAX taken as the max thrust at 3.70 V/cell


def thrust_clipped(grid: dict, b: dict, t_from: float, t_to: float, cells: int, v_ref_cell: float = V_REF_CELL) -> bool:
    """Diagnostic (amendment A5, no effect on labels): would voltage sag have capped the commanded thrust before the
    pack reached its cut-off? Available thrust ~ T_MAX (V_term / V_ref)^2 (motor speed ~ voltage); clipped if any
    motor command exceeds that share in the horizon while the pack is not yet empty."""
    t = grid["t"][: len(b["v_loaded"])]
    k = (t >= t_from) & (t <= t_to) & ~np.asarray(b["empty"], bool)
    if not k.any():
        return False
    share = np.minimum((np.asarray(b["v_loaded"])[k] / (cells * v_ref_cell)) ** 2, 1.0)
    return bool(np.any(grid["u"][: len(t)][k].max(axis=1) > share))


def score_flight(grid: dict, drone, site, t_from: float, cfg: dict) -> dict:
    """One flight -> {"any": bool, "m": {rule: margin}, "sat": max motor command in the horizon, "clip": bool}."""
    t_to = t_from + cfg["horizon"]
    d = adjust(drone, cfg)
    b = along_flight(grid, d.soc0, d.pack, d.frame, d.mass_kg, d.wind_ne, t_end=t_to)
    s = check(grid["pos"], site, b, grid["t"], t_from=t_from, t_to=t_to)
    k = (grid["t"] >= t_from) & (grid["t"] <= t_to)
    return {"any": bool(s["any_violation"]), "m": {r: float(v["margin"]) for r, v in s.items() if isinstance(v, dict)},
            "sat": float(np.max(grid["u"][k])) if k.any() else 0.0,
            "clip": thrust_clipped(grid, b, t_from, t_to, d.pack.cells),
            "clip_full": thrust_clipped(grid, b, t_from, t_to, d.pack.cells, 4.20)}   # sensitivity: T_MAX at full charge


def truth_row(scores_a: list, scores_0: list, cfg: dict) -> dict:
    n_a, ok_a, med_a = summarise(scores_a)
    n_0, ok_0, med_0 = summarise(scores_0)
    lab = label(n_a, med_a, n_0, med_0, cfg["margin_frac"], ok_a, ok_0) if ok_a and ok_0 else "FAILED"
    return {"label": lab, "n": n_a, "n_ok": ok_a, "n_noaction": n_0, "p": n_a / max(ok_a, 1), "p_noaction": n_0 / max(ok_0, 1),
            "margins": med_a, "margins_noaction": med_0,
            "cause": high_cause(med_a, med_0) if lab == "HIGH" else "",
            "per_replay": [s["m"] if s else None for s in scores_a],
            "per_replay_any": [s["any"] if s else None for s in scores_a],
            "per_replay_noaction": [s["m"] if s else None for s in scores_0],
            "per_replay_noaction_any": [s["any"] if s else None for s in scores_0],
            "sat_share": float(np.mean([s["sat"] > 0.95 for s in scores_a if s])) if ok_a else math.nan,
            "clip_share": float(np.mean([s.get("clip", False) for s in scores_a if s])) if ok_a else math.nan,
            "clip_full_share": float(np.mean([s.get("clip_full", False) for s in scores_a if s])) if ok_a else math.nan}


def twin_row(score_a, score_0, cfg: dict, scales: dict | None = None) -> dict:
    from .gates import risk_score, risk_score_rel
    if score_a is None or score_0 is None:
        return {"label": "FAILED", "margins": {}, "score": math.inf, "score_rel": math.inf}
    n_a, _, med_a = summarise([score_a]); n_0, _, med_0 = summarise([score_0])
    return {"label": label(n_a, med_a, n_0, med_0, cfg["margin_frac"], 1, 1), "margins": med_a,
            "margins_noaction": med_0, "score": risk_score(med_a, scales),
            "score_rel": risk_score_rel(med_a, med_0, scales)}
