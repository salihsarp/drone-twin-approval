"""Amendment A15 (16 Dec 2026): written after a fourth external-style review (of manuscript v3) and before any of its
analyses or flights. Existing banks, thresholds, episodes and result files are not changed. All results exploratory.

  python -m dt1h.a15 report                    -> logs/a15_report.md, logs/a15_numbers.json, logs/a15_curves.csv
  python -m dt1h.a15 drift --delay D [--workers N]   fly the drift bank driftD (viab A1-A3, decision executed D s later)

Items (see the amendment in dt1_analysis_plan.md): 1 contingency-first approver (bank and episodes); 2 shift-aware
baselines (rolling recalibration with k labelled states; online risk control); 3 risk-referral curves; 4 viab on common
candidates; 5 recal-est accuracy; 6 decision time; 7 drift banks; 8 K = 5 vs K = 10 labels.
"""
from __future__ import annotations
import argparse, csv, json, math, sys, time
from collections import defaultdict
from dataclasses import replace
import warnings
import numpy as np
from . import config as C
warnings.filterwarnings('ignore', category=RuntimeWarning)
from .a11 import BANKS, LOGS, _lam, _load, pseudo_rows, self_lambdas, _episodes, log
from .a12 import _cmds, _lam_file, bank_stats, _viable, _p, _f
from .a13 import approvers, ep_eval, summ
from .bank_analysis import is_doomed
from .conformal import ltt_threshold_grouped

NUM = {}
ALPHAS = (0.05, 0.10)
N_BOOT = 2000
DELAYS = (60, 100, 140)


def put(path, value):
    d = NUM
    for k in path[:-1]:
        d = d.setdefault(str(k), {})
    d[str(path[-1])] = None if value is None or (isinstance(value, float) and value != value) else (
        round(value, 6) if isinstance(value, float) else value)


def ok(r, belief):
    tw = r["twin"].get(belief)
    return tw is not None and tw["label"] != "FAILED" and r["truth"]["label"] != "FAILED"


def viol(r):
    return (r["truth"].get("n") or 0) >= 1


def flagged(r, belief):
    m = (r["twin"].get(belief) or {}).get("margins_noaction") or {}
    return any(v is not None and v == v and v < 0 for v in m.values())


def score(r, belief, key):
    return _f(r["twin"][belief].get(key, math.inf))


def boot_states(per_state, seed=0):
    v = np.array(list(per_state.values()), float)
    if not len(v):
        return math.nan, math.nan
    rng = np.random.default_rng(seed)
    m = v[rng.integers(0, len(v), size=(N_BOOT, len(v)))].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


# ------------------------------------------------------------------ item 1: contingency-first approver
def lam_abs(rows, belief, key, a, flag_belief=None):
    """LTT threshold on the UNFLAGGED states of rows, outcome = absolute violation."""
    fb = flag_belief or belief
    rs = [r for r in rows if ok(r, belief) and not flagged(r, fb)]
    if not rs:
        return None
    s = np.array([score(r, belief, key) for r in rs]); s[~np.isfinite(s)] = 1e9
    y = np.array([viol(r) for r in rs]); g = np.array([r["sid"] for r in rs])
    return ltt_threshold_grouped(s, y, g, a, 0.1)["lambda"]


def cont_stats(rows, belief, key, lam, seed=0):
    st = defaultdict(list)
    for r in rows:
        if ok(r, belief):
            st[r["sid"]].append(r)
    if not st:
        return None
    lam = -math.inf if lam is None else lam
    per_abs, per_hi = {}, {}
    nf = nf_true = n_true = n_true_f = 0
    n = appr = appr_v = appr_h = safe = safe_appr = 0
    via_abs = {}
    for sid, rs in st.items():
        f = flagged(rs[0], belief)
        doomed = any(is_doomed(r) for r in rs)
        nf += f; n_true += doomed; nf_true += f and doomed; n_true_f += doomed and f
        a = [(not f) and score(r, belief, key) <= lam for r in rs]
        per_abs[sid] = float(np.mean([x and viol(r) for x, r in zip(a, rs)]))
        per_hi[sid] = float(np.mean([x and r["truth"]["label"] == "HIGH" for x, r in zip(a, rs)]))
        if not doomed:
            via_abs[sid] = per_abs[sid]
        n += len(rs); appr += sum(a); appr_v += sum(x and viol(r) for x, r in zip(a, rs))
        appr_h += sum(x and r["truth"]["label"] == "HIGH" for x, r in zip(a, rs))
        safe += sum(not viol(r) for r in rs); safe_appr += sum(x and not viol(r) for x, r in zip(a, rs))
    ns = len(st)
    lo, hi = boot_states(per_abs, seed)
    vlo, vhi = boot_states(via_abs, seed)
    return {"states": ns, "flag_rate": nf / ns, "flag_precision": nf_true / nf if nf else math.nan,
            "flag_recall": n_true_f / n_true if n_true else math.nan, "abs_risk": float(np.mean(list(per_abs.values()))),
            "abs_ci": [lo, hi], "hi_risk": float(np.mean(list(per_hi.values()))), "approve": appr / n,
            "viol_of_approved": appr_v / appr if appr else math.nan, "hi_of_approved": appr_h / appr if appr else math.nan,
            "safe_auto": safe_appr / safe if safe else math.nan, "viable_states": len(via_abs),
            "abs_risk_viable": float(np.mean(list(via_abs.values()))) if via_abs else math.nan,
            "abs_ci_viable": [vlo, vhi], "n_cmd": n}


def item1(L):
    L += ["## 1. Contingency-first approver (bank level)", "",
          "Flagged state: the approver's twin breaks a rule in its no-command flight → no approval (contingency). "
          "Unflagged: approve if score ≤ λ, λ fitted by LTT on unflagged calibration states with outcome = absolute "
          "violation. Cells: flagged % · flag precision % · flag recall % · abs. risk [CI] · abs. risk on truly viable "
          "states [CI] · approved % · rule-breaking|approved % · HIGH|approved % · safe automation %.", ""]
    cal0 = _load(BANKS / "cal0" / "rows.jsonl")
    lam0 = {(k, a): lam_abs(cal0, "comm", k, a) for k in ("score", "score_rel") for a in ALPHAS}
    lamS = {}
    for lvl in (1, 2, 3):
        ps = pseudo_rows(lvl)
        if ps:
            lamS[lvl] = {(k, a): lam_abs(ps, "recal_est", k, a) for k in ("score", "score_rel") for a in ALPHAS}
    for (k, a), v in lam0.items():
        put(["contingency", "lambda", "cal0", k, a], v)
    for lvl, d in lamS.items():
        for (k, a), v in d.items():
            put(["contingency", "lambda", f"self{lvl}", k, a], v)
    banks = [("test0", 0, _load(BANKS / "test0" / "rows.jsonl"))]
    banks += [(f"calA{l}", l, _load(BANKS / f"calA{l}" / "rows.jsonl")) for l in (1, 2, 3)]
    viab = _load(BANKS / "viab" / "rows.jsonl")
    banks += [(f"viab A{l}", l, [r for r in viab if r["age"] == l]) for l in (0, 1, 2, 3)]
    L += ["| Bank | approver | score | α | cells |", "|---|---|---|---|---|"]
    for b, lvl, rows in banks:
        appr = [("commissioning, cal0", "comm", lam0)]
        if lvl:
            appr += [("recal-est, cal0", "recal_est", lam0)]
            if lvl in lamS:
                appr += [("recal-est, self-label", "recal_est", lamS[lvl])]
        for name, bel, lam in appr:
            for k in ("score", "score_rel"):
                for a in ALPHAS:
                    s = cont_stats(rows, bel, k, lam.get((k, a)))
                    if s is None:
                        continue
                    put(["contingency", "bank", b, name, k, a], s)
                    L.append(f"| {b} | {name} | {'primary' if k == 'score' else 'relative'} | {a:.2f} | "
                             f"{_p(s['flag_rate'], 0)} · {_p(s['flag_precision'], 0)} · {_p(s['flag_recall'], 0)} · "
                             f"{_p(s['abs_risk'])} [{_p(s['abs_ci'][0])}–{_p(s['abs_ci'][1])}] · {_p(s['abs_risk_viable'])} "
                             f"[{_p(s['abs_ci_viable'][0])}–{_p(s['abs_ci_viable'][1])}] ({s['viable_states']}) · "
                             f"{_p(s['approve'], 0)} · {_p(s['viol_of_approved'])} · {_p(s['hi_of_approved'])} · "
                             f"{_p(s['safe_auto'], 0)} |")
    L.append("")
    return lam0, lamS


def eval_flags():
    p = BANKS / "eval" / "rows.jsonl"
    out = defaultdict(dict)
    for r in _load(p):
        for b in ("comm", "recal_est"):
            if b in r["twin"] and r["twin"][b]["label"] != "FAILED":
                out[r["sid"]][b] = out[r["sid"]].get(b, False) or flagged(r, b)
        out[r["sid"]]["doomed"] = out[r["sid"]].get("doomed", False) or is_doomed(r)
    return out


def item1_episodes(L, lam0, lamS, data):
    L += ["## 1b. Contingency-first approver on aged agent episodes", "",
          "Flags from the eval bank's twin no-command flights (same states). Per 100 requests: contingency · approved · "
          "approved & rule-breaking · approved & HIGH · approved & truly LOW. α = 0.10, relative score.", ""]
    fl = eval_flags()
    lc, lcr = _lam_file()
    base = approvers(lc, lcr, self_lambdas())
    def cont(bel, lam_of_age):
        key = "c_r" if bel == "comm" else "r_r"
        def fn(c, age, sid):
            if fl.get(sid, {}).get(bel, True):
                return False
            L_ = lam_of_age(age)
            return c["agent"] == "low" and L_ is not None and c[key] <= L_
        return fn
    gates = {"cont. commissioning": cont("comm", lambda age: lam0.get(("score_rel", 0.10))),
             "cont. recal-est, cal0": cont("recal_est", lambda age: lam0.get(("score_rel", 0.10))),
             "cont. recal-est, self": cont("recal_est", lambda age: lamS.get(age, {}).get(("score_rel", 0.10)))}
    L += ["| Model | grid | gate | contingency | approved | appr & breaks rule | appr & HIGH | appr & LOW |",
          "|---|---|---|---|---|---|---|---|"]
    for short, grid, eps in data:
        n = len(eps)
        for g, fn in gates.items():
            k = sum(fl.get(r["sid"], {}).get("comm" if "commissioning" in g else "recal_est", True) for r in eps)
            a = av = ah = al = 0
            for r in eps:
                for c in r["_c"]:
                    x = fn(c, r.get("age") or 0, r["sid"])
                    a += x; av += x and c["viol"]; ah += x and c["label"] == "HIGH"; al += x and c["label"] == "LOW"
            row = {"per100_cont": 100 * k / n, "per100_appr": 100 * a / n, "per100_viol": 100 * av / n,
                   "per100_H": 100 * ah / n, "per100_L": 100 * al / n, "episodes": n}
            put(["contingency", "episodes", short, grid, g], row)
            if grid == "t1 (pooled)":
                L.append(f"| {short} | {grid} | {g} | {row['per100_cont']:.1f} | {row['per100_appr']:.1f} | "
                         f"{row['per100_viol']:.1f} | {row['per100_H']:.1f} | {row['per100_L']:.1f} |")
        for g in ("none", "comm conformal", "recal label", "recal relative"):
            s = summ(ep_eval(eps, base[g]))
            put(["contingency", "episodes", short, grid, g], {k_: s[k_] for k_ in ("per100_appr", "per100_viol", "per100_H", "per100_L", "episodes")})
            if grid == "t1 (pooled)":
                L.append(f"| {short} | {grid} | {g} | – | {s['per100_appr']:.1f} | {s['per100_viol']:.1f} | "
                         f"{s['per100_H']:.1f} | {s['per100_L']:.1f} |")
    # how good are the eval-state flags?
    tp = sum(1 for v in fl.values() if v.get("recal_est") and v["doomed"]); fp = sum(1 for v in fl.values() if v.get("recal_est") and not v["doomed"])
    fn_ = sum(1 for v in fl.values() if "recal_est" in v and not v["recal_est"] and v["doomed"])
    put(["contingency", "eval_flags", "recal_est"], {"tp": tp, "fp": fp, "fn": fn_})
    tp = sum(1 for v in fl.values() if v.get("comm") and v["doomed"]); fp = sum(1 for v in fl.values() if v.get("comm") and not v["doomed"])
    fn_ = sum(1 for v in fl.values() if "comm" in v and not v["comm"] and v["doomed"])
    put(["contingency", "eval_flags", "comm"], {"tp": tp, "fp": fp, "fn": fn_})
    L.append("")


# ------------------------------------------------------------------ item 2: shift-aware baselines
def risk_appr(rows, belief, key, lam, sids=None):
    st = defaultdict(list)
    for r in rows:
        if ok(r, belief) and (sids is None or r["sid"] in sids):
            st[r["sid"]].append(r)
    if not st:
        return math.nan, math.nan
    lam = -math.inf if lam is None else lam
    per = [np.mean([score(r, belief, key) <= lam and r["truth"]["label"] == "HIGH" for r in rs]) for rs in st.values()]
    ap = [score(r, belief, key) <= lam for rs in st.values() for r in rs]
    return float(np.mean(per)), float(np.mean(ap))


def item2_rolling(L, draws=500):
    L += ["## 2a. Rolling recalibration with k labelled states of the current age", "",
          "LTT (HIGH, α = 0.10, δ = 0.1) on k calA{age} states with true labels; recal-est twin. Cells: mean risk · share "
          "of draws with risk > α · mean approval; tested on the other calA states (all / viable) and on viab viable states.", "",
          "| Age | score | k | calA rest, all | calA rest, viable | viab, viable |", "|---|---|---|---|---|---|"]
    viab = _load(BANKS / "viab" / "rows.jsonl")
    for lvl in (1, 2, 3):
        rows = [r for r in _load(BANKS / f"calA{lvl}" / "rows.jsonl") if ok(r, "recal_est")]
        sids = sorted({r["sid"] for r in rows})
        via = _viable(rows)
        vrows = [r for r in viab if r["age"] == lvl]
        vvia = _viable(vrows)
        by = defaultdict(list)
        for r in rows:
            by[r["sid"]].append(r)
        for key in ("score_rel", "score"):
            for k in (10, 25, 50):
                rng = np.random.default_rng(1500 + 10 * lvl + k)
                res = defaultdict(list)
                for _ in range(draws):
                    pick = set(rng.choice(sids, size=k, replace=False))
                    cal = [r for s in pick for r in by[s]]
                    lam = _lam(cal, 0.10, "recal_est", key)
                    rest = set(sids) - pick
                    for name, rr, ss in (("all", rows, rest), ("viable", rows, rest & via), ("viab", vrows, vvia)):
                        rk, ap = risk_appr(rr, "recal_est", key, lam, ss)
                        res[name].append((rk, ap))
                cells = []
                for name in ("all", "viable", "viab"):
                    a = np.array(res[name], float)
                    m = {"risk": float(np.nanmean(a[:, 0])), "share_above": float(np.nanmean(a[:, 0] > 0.10)),
                         "approve": float(np.nanmean(a[:, 1]))}
                    put(["rolling", f"A{lvl}", key, k, name], m)
                    cells.append(f"{_p(m['risk'])} · {_p(m['share_above'], 0)} · {_p(m['approve'], 0)}")
                L.append(f"| A{lvl} | {'relative' if key == 'score_rel' else 'primary'} | {k} | " + " | ".join(cells) + " |")
    L.append("")


def item2_online(L, orders=20):
    L += ["## 2b. Online risk control (adaptive conformal, risk-control form)", "",
          "Stream test0 → calA1 → calA2 → calA3 (random order within an age); λ starts at the cal0 value and moves by "
          "η(α − e_t) after each state, e_t = the state's share of candidates truly HIGH and approved; η = c × IQR of the "
          "cal0 scores. α = 0.10. Cells per age: risk · approval · risk on viable states (mean over orders).", ""]
    cal0 = _load(BANKS / "cal0" / "rows.jsonl")
    banks = [("test0", _load(BANKS / "test0" / "rows.jsonl"))] + [(f"calA{l}", _load(BANKS / f"calA{l}" / "rows.jsonl")) for l in (1, 2, 3)]
    L += ["| twin | score | c | A0 | A1 | A2 | A3 | whole stream |", "|---|---|---|---|---|---|---|---|"]
    for bel in ("comm", "recal_est"):
        for key in ("score", "score_rel"):
            s0 = np.array([score(r, "comm", key) for r in cal0 if ok(r, "comm")]); s0 = s0[np.isfinite(s0) & (s0 < 1e8)]
            iqr = float(np.percentile(s0, 75) - np.percentile(s0, 25))
            lam_init = _lam(cal0, 0.10, "comm", key)
            states = []
            for b, rows in banks:
                st = defaultdict(list)
                for r in rows:
                    use = bel if (bel in r["twin"]) else "comm"
                    if ok(r, use):
                        st[r["sid"]].append((score(r, use, key), r["truth"]["label"] == "HIGH"))
                via = _viable(rows)
                states.append((b, [(sid, v, sid in via) for sid, v in st.items()]))
            for c in (0.1, 0.5, 2.0):
                eta = c * iqr
                agg = defaultdict(lambda: defaultdict(list))
                for o in range(orders):
                    rng = np.random.default_rng(900 + o)
                    lam = lam_init; allerr = []
                    for b, sts in states:
                        idx = rng.permutation(len(sts))
                        for i in idx:
                            sid, v, isv = sts[i]
                            a = [s <= lam for s, h in v]
                            e = float(np.mean([x and h for x, (s, h) in zip(a, v)]))
                            agg[b]["risk"].append(e); agg[b]["appr"].append(float(np.mean(a)))
                            if isv:
                                agg[b]["vrisk"].append(e)
                            allerr.append(e)
                            lam = lam + eta * (0.10 - e)
                    agg["stream"]["risk"].append(float(np.mean(allerr)))
                cells = []
                for b, _ in states:
                    m = {k_: float(np.mean(agg[b][k_])) if agg[b][k_] else math.nan for k_ in ("risk", "appr", "vrisk")}
                    put(["online", bel, key, c, b], m)
                    cells.append(f"{_p(m['risk'])} · {_p(m['appr'], 0)} · {_p(m['vrisk'])}")
                put(["online", bel, key, c, "stream"], float(np.mean(agg["stream"]["risk"])))
                L.append(f"| {bel} | {'relative' if key == 'score_rel' else 'primary'} | {c} | " + " | ".join(cells)
                         + f" | {_p(np.mean(agg['stream']['risk']))} |")
    L.append("")


# ------------------------------------------------------------------ item 3: curves
def item3_curves(L, data):
    out = []
    viab = _load(BANKS / "viab" / "rows.jsonl")
    banks = [("test0", _load(BANKS / "test0" / "rows.jsonl"))] + [(f"calA{l}", _load(BANKS / f"calA{l}" / "rows.jsonl")) for l in (1, 2, 3)]
    banks += [(f"viab A{l}", [r for r in viab if r["age"] == l]) for l in (0, 1, 2, 3)]
    for b, rows in banks:
        via = _viable(rows)
        for bel in ("comm", "recal_est"):
            for key in ("score", "score_rel"):
                rs = [r for r in rows if ok(r, bel)]
                if not rs:
                    continue
                s = np.array([score(r, bel, key) for r in rs]); fin = s[np.isfinite(s) & (s < 1e8)]
                grid = [-math.inf] + list(np.unique(np.quantile(fin, np.linspace(0, 1, 61)))) + [math.inf]
                for subset, sub in (("all", rs), ("viable", [r for r in rs if r["sid"] in via])):
                    if not sub:
                        continue
                    for lam in grid:
                        st = bank_stats(sub, bel, lam, key)
                        out.append({"source": b, "states": subset, "twin": bel, "score": key, "lambda": lam,
                                    "referral": 1 - st["approve"], "risk": st["risk"], "abs_risk": st["abs_joint"]})
    for short, grid_, eps in data:
        if grid_ != "t1 (pooled)":
            continue
        for gname, key in (("comm primary", "c_s"), ("comm relative", "c_r"), ("recal primary", "r_s"), ("recal relative", "r_r")):
            vals = sorted({c[key] for r in eps for c in r["_c"] if c["agent"] == "low" and math.isfinite(c[key])})
            qs = [-math.inf] + list(np.unique(np.quantile(vals, np.linspace(0, 1, 41)))) + [math.inf] if vals else []
            for lam in qs:
                fn = (lambda key, lam: (lambda c, age: c["agent"] == "low" and c[key] <= lam))(key, lam)
                sm = summ(ep_eval(eps, fn))
                out.append({"source": f"episodes {short}", "states": "aged", "twin": gname, "score": key, "lambda": lam,
                            "referral": sm["referral"], "risk": sm["uh"], "abs_risk": sm["per100_viol"] / 100})
    with (LOGS / "a15_curves.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    L += ["## 3. Risk–referral curves", "", f"{len(out)} points written to logs/a15_curves.csv.", ""]


# ------------------------------------------------------------------ item 4: viab on common candidates
def item4_common(L):
    from .a14 import stats
    L += ["## 4. viab on common candidates (every approver scored)", "",
          "Cells: risk [CI] · approved % · HIGH|approved % · states.", "", "| Age | states (common) | approver | α | cells |",
          "|---|---|---|---|---|"]
    cal0 = _load(BANKS / "cal0" / "rows.jsonl")
    lam0 = {(k, a): _lam(cal0, a, "comm", k) for k in ("score", "score_rel") for a in ALPHAS}
    lamS = self_lambdas()
    viab = _load(BANKS / "viab" / "rows.jsonl")
    for lvl in (0, 1, 2, 3):
        rows = [r for r in viab if r["age"] == lvl]
        bels = ("comm",) if lvl == 0 else ("comm", "recal_est")
        com = [r for r in rows if all(ok(r, b) for b in bels)]
        sids_all = {r["sid"] for r in rows}
        # keep states whose every candidate is common to all approvers
        st = defaultdict(list)
        for r in rows:
            st[r["sid"]].append(all(ok(r, b) for b in bels))
        keep = {s for s, v in st.items() if all(v)}
        com = [r for r in com if r["sid"] in keep]
        via = _viable(com)
        sub = [r for r in com if r["sid"] in via]
        put(["common", f"A{lvl}"], {"states": len(sids_all), "common": len(keep), "viable_common": len(via)})
        appr = [("commissioning, cal0", "comm", "score", lam0)]
        if lvl:
            appr += [("recal-est, cal0", "recal_est", "score", lam0), ("recal-est relative, cal0", "recal_est", "score_rel", lam0),
                     ("recal-est, self-label", "recal_est", "score", {(k, a): lamS.get(lvl, {}).get((k, a)) for k in ("score", "score_rel") for a in ALPHAS}),
                     ("recal-est relative, self-label", "recal_est", "score_rel", {(k, a): lamS.get(lvl, {}).get((k, a)) for k in ("score", "score_rel") for a in ALPHAS})]
        for name, bel, k, lam in appr:
            for a in ALPHAS:
                s = stats(sub, bel, lam.get((k, a)), k) if sub else None
                if not s:
                    continue
                put(["common", f"A{lvl}", name, a], s)
                L.append(f"| A{lvl} | {len(via)} | {name} | {a:.2f} | {_p(s['risk'])} [{_p(s['ci'][0])}–{_p(s['ci'][1])}] · "
                         f"{_p(s['approve'], 0)} · {_p(s['hi_of_approved'])} · {s['n_states']} |")
        for name, bel in (("commissioning label", "comm"), ("recal-est label", "recal_est")):
            if bel not in bels or not sub:
                continue
            per = defaultdict(list); ap = []; aph = []
            for r in sub:
                x = r["twin"][bel]["label"] == "LOW"; h = r["truth"]["label"] == "HIGH"
                per[r["sid"]].append(x and h); ap.append(x); aph.append(x and h)
            pm = {s_: float(np.mean(v)) for s_, v in per.items()}
            lo, hi = boot_states(pm)
            s = {"risk": float(np.mean(list(pm.values()))), "ci": [lo, hi], "approve": float(np.mean(ap)),
                 "hi_of_approved": sum(aph) / sum(ap) if sum(ap) else math.nan, "n_states": len(pm)}
            put(["common", f"A{lvl}", name, "label"], s)
            L.append(f"| A{lvl} | {len(via)} | {name} | – | {_p(s['risk'])} [{_p(lo)}–{_p(hi)}] · {_p(s['approve'], 0)} · "
                     f"{_p(s['hi_of_approved'])} · {s['n_states']} |")
    L.append("")


# ------------------------------------------------------------------ item 5: recal-est accuracy
def item5_recal(L):
    from .scenarios import AGE_LEVELS, AGEING_LAW
    from .battery import ageing_factors
    L += ["## 5. Recal-est estimates vs truth", "", "Relative error (estimate/true − 1), %: median [5th, 95th percentile].", "",
          "| Bank | age | n | mass | max thrust | capacity | resistance factor | drive loss (abs. points) |", "|---|---|---|---|---|---|---|---|"]
    for b in ("calA1", "calA2", "calA3", "viab"):
        p = BANKS / b / "states.jsonl"
        if not p.exists():
            continue
        by = defaultdict(list)
        for l in p.open():
            s = json.loads(l)
            if s.get("recal"):
                by[s["age"]].append(s["recal"])
        for age, recs in sorted(by.items()):
            if age == 0:
                continue
            a = AGE_LEVELS[age]; cap, rf = ageing_factors(a["cycles"], **AGEING_LAW)
            true = {"mass": a["mass"], "t_max": a["t_max"], "cap_factor": cap, "r_factor": rf}
            cells, row = [], {"n": len(recs)}
            for k in ("mass", "t_max", "cap_factor", "r_factor"):
                e = np.array([r[k] / true[k] - 1 for r in recs if k in r])
                row[k] = [float(np.median(e)), float(np.percentile(e, 5)), float(np.percentile(e, 95))]
                cells.append(f"{100*row[k][0]:+.1f} [{100*row[k][1]:+.1f}, {100*row[k][2]:+.1f}]")
            e = np.array([r["eta_loss"] - a["eta_loss"] for r in recs if "eta_loss" in r])
            row["eta_loss"] = [float(np.median(e)), float(np.percentile(e, 5)), float(np.percentile(e, 95))]
            cells.append(f"{100*row['eta_loss'][0]:+.1f} [{100*row['eta_loss'][1]:+.1f}, {100*row['eta_loss'][2]:+.1f}]")
            put(["recal_accuracy", b, f"A{age}"], row)
            L.append(f"| {b} | A{age} | {len(recs)} | " + " | ".join(cells) + " |")
    L.append("")


# ------------------------------------------------------------------ item 6: decision time
def item6_latency(L):
    L += ["## 6. Decision time per episode (s)", "", "median [IQR] · 90th percentile; episode wall time, agent time, twin time.", "",
          "| Model | grid | n | episode | agent | twin |", "|---|---|---|---|---|---|"]
    for model, d in _episodes():
        short = model.split("@")[0].replace("ollama:", "").replace("claude:", "")
        for grid, rs in d.items():
            vals = defaultdict(list)
            for r in rs:
                la = r.get("latency") or {}
                if r.get("secs") is not None:
                    vals["episode"].append(r["secs"])
                for k, kk in (("agent", "agent_wall_s"), ("twin", "twin_wall_s")):
                    if la.get(kk) is not None:
                        vals[k].append(la[kk])
            cells = []
            for k in ("episode", "agent", "twin"):
                v = np.array(vals[k], float)
                if len(v):
                    m = [float(np.median(v)), float(np.percentile(v, 25)), float(np.percentile(v, 75)), float(np.percentile(v, 90))]
                    put(["latency", short, grid, k], m)
                    cells.append(f"{m[0]:.0f} [{m[1]:.0f}–{m[2]:.0f}] · {m[3]:.0f}")
                else:
                    cells.append("–")
            L.append(f"| {short} | {grid} | {len(rs)} | " + " | ".join(cells) + " |")
    L.append("")


# ------------------------------------------------------------------ item 7: drift banks
def drift_states(delay):
    from .a14 import states
    out = []
    for sc in states():
        if sc.age == 0:
            continue
        out.append(replace(sc, state=replace(sc.state, t_decide=sc.state.t_decide + delay)))
    return out


def _patch_scenario_of():
    """bank.score_state rebuilds each scenario from its stored record (mission default decision time); the drift
    banks store their delay in the record, and scoring must use the delayed decision time."""
    from . import bank as B
    if getattr(B, "_a15_patched", False):
        return
    orig = B.scenario_of

    def so(rec):
        sc = orig(rec)
        d = rec.get("decision_delay_s") or 0
        return replace(sc, state=replace(sc.state, t_decide=sc.state.t_decide + d)) if d else sc
    B.scenario_of = so
    B._a15_patched = True


def cmd_drift(delay, workers, limit=None, name=None):
    from .bank import build
    from .a14 import cands, N_T, N_R
    _patch_scenario_of()
    sts = drift_states(delay)
    if limit:
        sts = sts[:limit]
    build(sts, cands, BANKS / (name or f"drift{delay:03d}"), workers=workers, beliefs=(), log=log,
          cand_kinds=lambda s: ["template"] * N_T + ["random"] * N_R, extra_rec=lambda s: {"decision_delay_s": delay})


def item7_drift(L, lam0c, lamSc):
    L += ["## 7. Drift: decision at t, execution at t + D (drone holds its waypoint)", "",
          "Approvals from the stored viab twin scores at the decision time; outcomes from the truth flown at the execution "
          "time. Cells: risk at decision · risk at execution (HIGH relative to doing nothing then) · absolute risk at execution · "
          "approved commands whose label got worse % · states viable at decision but not at execution.", ""]
    viab = _load(BANKS / "viab" / "rows.jsonl")
    cal0 = _load(BANKS / "cal0" / "rows.jsonl")
    lam0 = {(k, a): _lam(cal0, a, "comm", k) for k in ("score", "score_rel") for a in ALPHAS}
    lamS = self_lambdas()
    L += ["| D | age | approver | cells |", "|---|---|---|---|"]
    order = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
    for D in DELAYS:
        p = BANKS / f"drift{D:03d}" / "rows.jsonl"
        if not p.exists():
            L.append(f"| {D} | – | (bank not flown) | |"); continue
        ex = {(r["sid"], tuple(r["cmd"])): r for r in _load(p)}
        for lvl in (1, 2, 3):
            rows = [r for r in viab if r["age"] == lvl and (r["sid"], tuple(r["cmd"])) in ex
                    and ex[(r["sid"], tuple(r["cmd"]))]["truth"]["label"] != "FAILED"]
            via0 = _viable(rows)
            exrows = [ex[(r["sid"], tuple(r["cmd"]))] for r in rows]
            via1 = _viable(exrows)
            lost = len(via0 - via1) / len(via0) if via0 else math.nan
            appr = [("commissioning, cal0", "comm", "score", lambda r: score(r, "comm", "score") <= lam0[("score", 0.10)]),
                    ("recal-est, cal0", "recal_est", "score", lambda r: score(r, "recal_est", "score") <= lam0[("score", 0.10)]),
                    ("recal-est relative, self-label", "recal_est", "score_rel",
                     lambda r: lamS.get(lvl, {}).get(("score_rel", 0.10)) is not None and score(r, "recal_est", "score_rel") <= lamS[lvl][("score_rel", 0.10)]),
                    ("recal-est label", "recal_est", None, lambda r: r["twin"]["recal_est"]["label"] == "LOW"),
                    ("contingency recal-est, self (abs.)", "recal_est", "score_rel",
                     lambda r: (not flagged(r, "recal_est")) and lamSc.get(lvl, {}).get(("score_rel", 0.10)) is not None
                     and score(r, "recal_est", "score_rel") <= lamSc[lvl][("score_rel", 0.10)]),
                    ("contingency recal-est, cal0 (abs.)", "recal_est", "score_rel",
                     lambda r: (not flagged(r, "recal_est")) and score(r, "recal_est", "score_rel") <= lam0c[("score_rel", 0.10)]),
                    ("contingency commissioning (abs.)", "comm", "score_rel",
                     lambda r: (not flagged(r, "comm")) and score(r, "comm", "score_rel") <= lam0c[("score_rel", 0.10)])]
            for name, bel, key, fn in appr:
                use = [r for r in rows if ok(r, bel)]
                if not use:
                    continue
                pd, pe, pa = defaultdict(list), defaultdict(list), defaultdict(list)
                worse = napp = 0
                for r in use:
                    x = bool(fn(r)); e = ex[(r["sid"], tuple(r["cmd"]))]
                    pd[r["sid"]].append(x and r["truth"]["label"] == "HIGH")
                    pe[r["sid"]].append(x and e["truth"]["label"] == "HIGH")
                    pa[r["sid"]].append(x and viol(e))
                    if x:
                        napp += 1; worse += order.get(e["truth"]["label"], 2) > order.get(r["truth"]["label"], 2)
                m = lambda d: float(np.mean([np.mean(v) for v in d.values()]))
                lo, hi = boot_states({s: float(np.mean(v)) for s, v in pe.items()})
                row = {"risk_decision": m(pd), "risk_exec": m(pe), "risk_exec_ci": [lo, hi], "abs_exec": m(pa),
                       "worse_of_approved": worse / napp if napp else math.nan, "approved": napp, "states": len(pd),
                       "viable_lost": lost, "viable_decision": len(via0)}
                put(["drift", D, f"A{lvl}", name], row)
                L.append(f"| {D} | A{lvl} | {name} | {_p(row['risk_decision'])} · {_p(row['risk_exec'])} [{_p(lo)}–{_p(hi)}] · "
                         f"{_p(row['abs_exec'])} · {_p(row['worse_of_approved'])} · {_p(lost, 0)} ({len(via0)}) |")
            # label change overall
            ch = np.mean([order.get(ex[(r['sid'], tuple(r['cmd']))]['truth']['label'], 2) != order.get(r['truth']['label'], 2) for r in rows]) if rows else math.nan
            put(["drift", D, f"A{lvl}", "label_changed"], float(ch))
    L.append("")


# ------------------------------------------------------------------ item 8: K = 5 vs K = 10
def item8_k(L):
    from .labels import label, RULES
    L += ["## 8. Labels with K = 5 vs K = 10 replays (pilot states of the kcheck bank)", ""]
    p5, pk = BANKS / "pilot" / "rows.jsonl", BANKS / "kcheck" / "rows.jsonl"
    if not (p5.exists() and pk.exists()):
        L += ["(missing banks)", ""]; return
    kc = {(r["sid"], tuple(r["cmd"])): r for r in _load(pk)}
    lc, _ = _lam_file()
    rows = []
    trans = defaultdict(int)
    for r in _load(p5):
        k = kc.get((r["sid"], tuple(r["cmd"])))
        if k is None or r["truth"]["label"] == "FAILED":
            continue
        t5, tk = r["truth"], k["truth"]
        acts = [m for m in t5["per_replay"] + tk["per_replay"] if m]
        nos = [m for m in t5["per_replay_noaction"] + tk["per_replay_noaction"] if m]
        n_a = sum(bool(x) for x in t5["per_replay_any"] + tk["per_replay_any"] if x is not None)
        n_0 = sum(bool(x) for x in t5["per_replay_noaction_any"] + tk["per_replay_noaction_any"] if x is not None)
        med = lambda ms: {kk: float(np.median([m[kk] for m in ms])) for kk in RULES if ms and kk in ms[0]}
        l10 = label(n_a, med(acts), n_0, med(nos), 0.5, len(acts), len(nos))
        trans[(t5["label"], l10)] += 1
        rows.append((r, l10))
    n = len(rows)
    agree = sum(v for (a, b), v in trans.items() if a == b)
    out = {"commands": n, "states": len({r["sid"] for r, _ in rows}), "agree": agree / n if n else math.nan,
           "transitions": {f"{a}->{b}": v for (a, b), v in trans.items()}}
    if "comm" in (rows[0][0]["twin"] if rows else {}):
        for lab in ("k5", "k10"):
            per = defaultdict(list)
            for r, l10 in rows:
                if ok(r, "comm"):
                    h = (r["truth"]["label"] if lab == "k5" else l10) == "HIGH"
                    per[r["sid"]].append(score(r, "comm", "score") <= lc and h)
            out[f"risk_{lab}"] = float(np.mean([np.mean(v) for v in per.values()])) if per else math.nan
    put(["kcheck"], out)
    L += [f"{n} commands on {out['states']} states; labels agree for {_p(out['agree'])}%. Transitions K5→K10: "
          + ", ".join(f"{k} {v}" for k, v in sorted(out["transitions"].items())) + "."
          + (f" Joint risk at the cal0 primary threshold (α = 0.10), commissioning twin: K = 5 {_p(out.get('risk_k5'))}%, "
             f"K = 10 {_p(out.get('risk_k10'))}%." if "risk_k5" in out else ""), ""]


def report():
    data = []
    for model, d in _episodes():
        short = model.split("@")[0].replace("ollama:", "").replace("claude:", "")
        for grid, rs in d.items():
            aged = [r for r in rs if (r.get("age") or 0) > 0 and "none" in r["gates"]]
            for r in aged:
                r["_c"] = _cmds(r)
            if aged:
                data.append((short, grid, aged))
    L = ["# A15 report (exploratory)", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}.", ""]
    lam0c, lamSc = item1(L)
    item1_episodes(L, lam0c, lamSc, data)
    item2_rolling(L)
    item2_online(L)
    item3_curves(L, data)
    item4_common(L)
    item5_recal(L)
    item6_latency(L)
    item7_drift(L, lam0c, lamSc)
    item8_k(L)
    LOGS.mkdir(exist_ok=True)
    (LOGS / "a15_report.md").write_text("\n".join(L) + "\n")
    (LOGS / "a15_numbers.json").write_text(json.dumps(NUM, indent=1, default=float))
    log(f"wrote {LOGS / 'a15_report.md'} ({len(L)} lines), a15_numbers.json and a15_curves.csv")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("report", "drift", "states"))
    ap.add_argument("--delay", type=int, default=60)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--name", default=None)
    a = ap.parse_args(argv)
    if a.cmd == "report":
        report()
    elif a.cmd == "drift":
        cmd_drift(a.delay, a.workers, a.limit, a.name)
    else:
        s = drift_states(a.delay)
        log(f"{len(s)} drift states; first {s[0].sid} t_decide {s[0].state.t_decide}")


if __name__ == "__main__":
    main(sys.argv[1:])
