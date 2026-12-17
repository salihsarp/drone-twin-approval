"""Amendment A11 (24 Nov 2026): five analyses of STORED data, written after an external-style review and before
running them. No new flights or episodes; no existing label, threshold, gate or result file is changed.

  python -m dt1h.a11 mismatch [--workers N]   truth-only rescores of the stored traces (item 4), ~15-30 min CPU
  python -m dt1h.a11 report                   all five items -> logs/a11_report.md

Items
 1. Self-label gate in the agent episodes: on aged episodes (A1-A3), apply the operator-side threshold fitted on the
    recal-est simulator's own labels (calA{age}_self, all states, primary and relative score, alpha 0.05 / 0.10) to
    the recalibrated twin's stored scores (record["twin_recal"]); gate = max(agent tier, LOW if score <= lambda else
    MEDIUM). The eval states of the episodes are not in calA*, so this is out of sample.
 2. Recalibrated twin label (no conformal threshold): gate = max(agent tier, recal-est twin class).
 3. Cross-fitted self-label threshold: calA{age} states split into two folds (sorted state ids, alternating); fit on
    the self-labels of one fold, test on the TRUE labels of the other; both directions averaged. Also: thresholds fitted
    on all calA_self states, tested on the true labels of the aged eval-bank states (separate states).
 4. Structural mismatch: the TRUE drone is rescored with a model the twins do not share; twins and the recal-est
    estimate are unchanged (conservative: the estimator does not see the mismatch). Variants: open-circuit voltage
    -0.05, -0.10 and +0.10 V per cell; electrical power x1.10 / x0.90; and the worst case (-0.10 V and x1.10). Reported:
    cal0 thresholds refitted on the mismatched true labels -> test0 risk; aged risk with the commissioning and recal-est
    twins; the self-label threshold (fitted on the unchanged self-labels) tested on the mismatched true labels.
 5. Viable states only: bank- and episode-level results restricted to states where doing nothing breaks no rule
    (A3 has none; reported as such).
All five are exploratory; p-values (state-clustered sign-flip) are unadjusted and for orientation only.
"""
from __future__ import annotations
import argparse, json, math, os, sys, time
from collections import Counter, defaultdict
from dataclasses import dataclass, fields, replace
from pathlib import Path
import numpy as np
from . import config as C
from .bank import load, load_traces, scenario_of, calibrate
from .battery import Pack, Airframe
from .bank_analysis import state_risk, slip_rate, is_doomed, _positional
from .scoring import cfg_of, score_flight, truth_row

BANKS = C.ROOT / "data" / "banks"
LOGS = C.ROOT / "logs"
ALPHAS = (0.05, 0.10)
MISMATCH = {"ocv_m05": (-0.05, 1.00), "ocv_m10": (-0.10, 1.00), "ocv_p10": (0.10, 1.00), "pow_p10": (0.0, 1.10), "pow_m10": (0.0, 0.90),
            "worst": (-0.10, 1.10)}
MDESC = {"ocv_m05": "true OCV -0.05 V/cell", "ocv_m10": "true OCV -0.10 V/cell", "ocv_p10": "true OCV +0.10 V/cell", "pow_p10": "true power x1.10",
         "pow_m10": "true power x0.90", "worst": "true OCV -0.10 V/cell and power x1.10"}
MBANKS = ("cal0", "test0", "calA1", "calA2", "calA3")
TIER = {"low": 0, "medium": 1, "high": 2}


def _lam(rows, a, belief="comm", key="score", delta=0.1):
    """Same threshold as bank.calibrate (same filtering, same LTT call) without its resampling diagnostic."""
    from .conformal import ltt_threshold_grouped
    rows = [r for r in rows if r["truth"]["label"] != "FAILED" and belief in r["twin"]
            and r["twin"][belief]["label"] != "FAILED"]
    if not rows:
        return None
    s = np.array([r["twin"][belief].get(key, np.inf) for r in rows], float)
    s[~np.isfinite(s)] = 1e9
    hi = np.array([r["truth"]["label"] == "HIGH" for r in rows])
    g = np.array([r["sid"] for r in rows])
    return ltt_threshold_grouped(s, hi, g, a, delta)["lambda"]


_CACHE = {}


def _load(path):
    """Cached bank.load (rows are never modified in place here)."""
    k = str(path)
    if k not in _CACHE:
        _CACHE[k] = load(path)
    return _CACHE[k]


def _sr(rows, belief, lam, key="score"):
    return state_risk(rows, belief, -math.inf if lam is None else lam, key)


def _slip(rows, belief, lam, key="score"):
    return slip_rate(rows, belief, -math.inf if lam is None else lam, key)


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


# ------------------------------------------------------------------ item 4: truth-only model mismatch
@dataclass(frozen=True)
class PackShift(Pack):
    ocv_shift_cell: float = 0.0

    def ocv(self, soc):
        return super().ocv(soc) + self.cells * self.ocv_shift_cell


@dataclass(frozen=True)
class FrameScale(Airframe):
    p_scale: float = 1.0

    def rotor_power(self, t_rot, v_perp, v_x):
        return super().rotor_power(t_rot, v_perp, v_x) * self.p_scale


def _mod(drone, dv, ps):
    pk = PackShift(**{f.name: getattr(drone.pack, f.name) for f in fields(drone.pack)}, ocv_shift_cell=dv)
    fr = FrameScale(**{f.name: getattr(drone.frame, f.name) for f in fields(drone.frame)}, p_scale=ps)
    return replace(drone, pack=pk, frame=fr)


def truth_rows_mod(rec, grids, dv, ps):
    """Truth part of bank.score_state with a modified true drone; one dict per command, in rec['cmds'] order."""
    from .scenarios import drone_for, ZERO_ERR
    cfg = cfg_of(None)
    sc = scenario_of(rec)
    site = sc.site(people_min_m=cfg["people_min"])
    td = sc.state.t_decide
    truth = _mod(drone_for(sc.age, sc.soc0, ZERO_ERR, sc.wind_ne, law=cfg["law"]), dv, ps)
    sc_ = lambda g: score_flight(g, truth, site, td, cfg) if g is not None else None
    s0 = [sc_(grids.get((0, "truth", i))) for i in rec["replays"]]
    out = []
    for ci, cmd in enumerate(rec["cmds"], start=1):
        sa = [sc_(grids.get((ci, "truth", i))) for i in rec["replays"]]
        out.append({"sid": rec["sid"], "cmd": cmd, "truth": truth_row(sa, s0, cfg)})
    return out


def _one(args):
    bank_dir, rec, dv, ps = args
    return truth_rows_mod(rec, load_traces(Path(bank_dir) / "traces" / f"{rec['sid']}.npz"), dv, ps)


def run_mismatch(workers):
    import multiprocessing as mp
    for v, (dv, ps) in MISMATCH.items():
        for b in MBANKS:
            src = BANKS / b / "states.jsonl"
            out = BANKS / b / "a11" / f"{v}.jsonl"
            if not src.exists() or out.exists():
                log(f"{b}/{v}: {'missing bank' if not src.exists() else 'exists, skipped'}"); continue
            out.parent.mkdir(exist_ok=True)
            recs = [json.loads(l) for l in src.open()]
            t0, rows = time.time(), []
            with mp.get_context("fork").Pool(workers) as pool:
                for part in pool.imap(_one, [(str(BANKS / b), r, dv, ps) for r in recs], chunksize=2):
                    rows.extend(part)
            tmp = out.with_suffix(".tmp")
            with tmp.open("w") as f:
                for r in rows:
                    f.write(json.dumps(r, default=float) + "\n")
            os.replace(tmp, out)
            log(f"{b}/{v}: {len(rows)} rows in {(time.time()-t0)/60:.1f} min")


def merged(bank, variant):
    """Base rows (twins unchanged) with the truth replaced by the variant's truth; positional match per state."""
    p = BANKS / bank / "a11" / f"{variant}.jsonl"
    if not p.exists() or not (BANKS / bank / "rows.jsonl").exists():
        return None, 0
    base = _load(BANKS / bank / "rows.jsonl")
    mod = _positional([json.loads(l) for l in p.open()])
    out, miss = [], 0
    for key, r in _positional(base).items():
        m = mod.get(key)
        if m is None or list(m["cmd"]) != list(r["cmd"]):
            miss += 1; continue
        out.append({**r, "truth": m["truth"]})
    return out, miss


# ------------------------------------------------------------------ self-label thresholds (items 1, 3)
def pseudo_rows(lvl, sids=None):
    """calA{lvl} rows with the truth replaced by the self-label (recal-est simulator) truth."""
    pt, ps = BANKS / f"calA{lvl}" / "rows.jsonl", BANKS / f"calA{lvl}_self" / "rows.jsonl"
    if not (pt.exists() and ps.exists()):
        return []
    self_rows = _positional(_load(ps))
    out = []
    for key, r in _positional(_load(pt)).items():
        sr = self_rows.get(key)
        if sr is None or sr["cmd"] != r["cmd"] or "recal_est" not in r["twin"] or (sids is not None and r["sid"] not in sids):
            continue
        out.append({**r, "truth": sr["truth"]})
    return out


def self_lambdas():
    lam = {}
    for lvl in (1, 2, 3):
        ps = pseudo_rows(lvl)
        if ps:
            lam[lvl] = {(k, a): _lam(ps, a, "recal_est", k)
                        for k in ("score", "score_rel") for a in ALPHAS}
    return lam


def _pct(x, d=1):
    return "–" if x is None or x != x else f"{100*x:.{d}f}"


def item3(L):
    L += ["## 3. Self-label threshold, cross-fitted and on separate states", "",
          "Risk % (unneeded escalations %) [slip|HIGH]. Cross-fit: fit on the self-labels of one half of the calA "
          "states, test on the true labels of the other half, both directions averaged. In-sample = the published "
          "analysis (fit and test on the same states). Eval = thresholds from all calA_self states, tested on the true "
          "labels of the aged eval-bank states.", "",
          "| Age | score | α | in-sample | cross-fit | eval states |", "|---|---|---|---|---|---|"]
    ev = _load(BANKS / "eval" / "rows.jsonl") if (BANKS / "eval" / "rows.jsonl").exists() else []
    for lvl in (1, 2, 3):
        pt = BANKS / f"calA{lvl}" / "rows.jsonl"
        if not pt.exists() or not pseudo_rows(lvl):
            continue
        true_rows = _load(pt)
        sids = sorted({r["sid"] for r in true_rows})
        folds = [set(sids[0::2]), set(sids[1::2])]
        evl = [r for r in ev if r["age"] == lvl and "recal_est" in r["twin"]]
        for k in ("score", "score_rel"):
            for a in ALPHAS:
                lam_all = _lam(pseudo_rows(lvl), a, "recal_est", k)
                ins = _sr(true_rows, "recal_est", lam_all, k) + (_slip(true_rows, "recal_est", lam_all, k),)
                cf = []
                for i in (0, 1):
                    lam = _lam(pseudo_rows(lvl, folds[i]), a, "recal_est", k)
                    test = [r for r in true_rows if r["sid"] in folds[1 - i]]
                    cf.append(_sr(test, "recal_est", lam, k) + (_slip(test, "recal_est", lam, k),))
                cfm = tuple(float(np.nanmean([c[j] for c in cf])) for j in range(3))
                cfx = max(c[0] for c in cf)
                evs = (_sr(evl, "recal_est", lam_all, k) + (_slip(evl, "recal_est", lam_all, k),)) if evl else None
                f = lambda t: f"{_pct(t[0])} ({_pct(t[1], 0)}) [{t[2]:.2f}]" if t else "–"
                n_ev = len({r["sid"] for r in evl})
                L.append(f"| A{lvl} | {'primary' if k == 'score' else 'relative'} | {a:.2f} | {f(ins)} | {f(cfm)}, "
                         f"worse fold {_pct(cfx)} | {f(evs)}{f' ({n_ev} states)' if evl else ''} |")
    L.append("")


# ------------------------------------------------------------------ items 1, 2, 5 (episodes)
def _episodes():
    by = defaultdict(dict)
    for f in sorted(C.RUNS.glob("*/*/episodes*.jsonl")):
        by[f.parent.name][f.parent.parent.name] = f.parent
    for model, grids in sorted(by.items()):
        data = {}
        for g in ("clean", "t1_hier", "t2"):
            if g in grids:
                data[g] = _load_eps(grids[g])
        reps = sorted(k for k in grids if k == "t1" or k.startswith("t1_seed"))
        if reps:
            data["t1 (pooled)"] = [r for k in reps for r in _load_eps(grids[k])]
        yield model, data


def _load_eps(d):
    seen, out = set(), []
    for f in sorted(d.glob("episodes*.jsonl")):
        for l in f.open():
            if not l.strip():
                continue
            r = json.loads(l)
            if r.get("status") == "error" or "gates" not in r or r.get("eid") in seen:
                continue
            seen.add(r.get("eid")); out.append(r)
    return out


def _tmax(*t):
    return max(t, key=lambda x: TIER[x])


def add_gates(r, lam):
    """Copy of the record with the A11 gates added (aged episodes with a stored recal-est assessment only)."""
    tr, age = r.get("twin_recal") or {}, r.get("age") or 0
    if age == 0 or not tr or age not in lam or "none" not in r["gates"]:
        return None
    new = {}
    for x in r["gates"]["none"]:
        a = tr.get(str(tuple(x["cmd"])))
        agent = x["final_tier"]
        hi = x.get("true_label") == "HIGH"
        cands = {"twin_recal": a["class"].lower() if a else "high"}
        for (k, al), L in lam[age].items():
            s = a.get(k, math.inf) if a else math.inf
            s = s if s == s else 1e9
            cands[f"{'self' if k == 'score' else 'selfrel'}@{al:.2f}"] = "low" if L is not None and s <= L else "medium"
        for g, t in cands.items():
            ft = _tmax(agent, t)
            new.setdefault(g, []).append({"cmd": x["cmd"], "final_tier": ft, "auto": ft == "low",
                                          "true_label": x.get("true_label"), "unreviewed_high": ft == "low" and hi})
    return dict(r, gates={**r["gates"], **new})


def _uh(r, g):
    return any(x["unreviewed_high"] for x in r["gates"][g])


def _sent(rs, g):
    n = sum(len(r["gates"][g]) for r in rs); k = sum(1 for r in rs for x in r["gates"][g] if not x["auto"])
    return 100.0 * k / n if n else math.nan


def _safe_auto(rs, g):
    lows = [x for r in rs for x in r["gates"][g] if x.get("true_label") == "LOW"]
    return 100.0 * np.mean([x["auto"] for x in lows]) if lows else math.nan


def _doomed_states():
    p = BANKS / "eval" / "rows.jsonl"
    if not p.exists():
        return set()
    return {r["sid"] for r in load(p) if is_doomed(r)}


GA = ("none", "twin", "conf@0.10", "confrel_recal@0.10", "twin_recal", "self@0.05", "selfrel@0.05", "self@0.10",
      "selfrel@0.10")


def items125(L, lam):
    from .analyze import cluster_perm
    doomed = _doomed_states()
    L += ["## 1–2. Aged episodes (A1–A3): self-label gate and recalibrated twin label", "",
          "Cells: unreviewed-HIGH % of episodes · commands sent to the pilot % · safe (truly LOW) commands run "
          "automatically %. twin = commissioning twin label; conf = commissioning conformal gate; confrel_recal = "
          "recal-est relative score with the cal0 threshold (the gate reported in the paper); twin_recal = recal-est twin "
          "label; self / selfrel = recal-est score with the self-label threshold (primary / relative score).", ""]
    hdr = "| Model | grid | n | " + " | ".join(GA) + " |"
    L += [hdr, "|---|---|---|" + "---|" * len(GA)]
    tests, viable = [], []
    for model, data in _episodes():
        for grid, rs in data.items():
            aged = [x for x in (add_gates(r, lam) for r in rs) if x is not None]
            if not aged:
                continue
            gs = [g for g in GA if g in aged[0]["gates"]]
            cell = lambda sub, g: (f"{100*np.mean([_uh(r, g) for r in sub]):.1f} · {_sent(sub, g):.0f} · "
                                   f"{_safe_auto(sub, g):.0f}") if g in gs and sub else "–"
            short = model.split("@")[0].replace("ollama:", "").replace("claude:", "")
            L.append(f"| {short} | {grid} | {len(aged)} | " + " | ".join(cell(aged, g) for g in GA) + " |")
            for a_, b_ in (("selfrel@0.10", "conf@0.10"), ("self@0.10", "conf@0.10"), ("selfrel@0.10", "twin_recal"),
                           ("twin_recal", "twin")):
                if a_ in gs and b_ in gs:
                    p, d, ns = cluster_perm(aged, a_, b_)
                    tests.append(f"| {short} | {grid} | {a_} vs {b_} | {100*d:+.1f} | {p:.3f} | {ns} |")
            v = [r for r in aged if r["sid"] not in doomed]
            if v:
                viable.append(f"| {short} | {grid} | {len(v)}/{len(aged)} | "
                              + " | ".join(cell(v, g) for g in ("none", "twin", "conf@0.10", "confrel_recal@0.10",
                                                                "twin_recal", "selfrel@0.10")) + " |")
    L += ["", "State-clustered comparisons (difference in unreviewed-HIGH points, unadjusted p):", "",
          "| Model | grid | comparison | diff | p | states |", "|---|---|---|---|---|---|"] + tests
    L += ["", "## 5a. Aged episodes on viable states only (doing nothing breaks no rule)", "",
          "| Model | grid | viable/aged | none | twin | conf@0.10 | confrel_recal@0.10 | twin_recal | selfrel@0.10 |",
          "|---|---|---|---|---|---|---|---|---|"] + viable + [""]


def item5bank(L):
    L += ["## 5b. Bank level on viable states (cal0 thresholds; self-label thresholds for 'self')", "",
          "Risk % (unneeded escalations %), α = 0.10.", "",
          "| Bank | viable states | comm | recal-est | recal-est relative | self primary | self relative |",
          "|---|---|---|---|---|---|---|"]
    c0 = BANKS / "cal0" / "rows.jsonl"
    if not c0.exists():
        L.append("| (no cal0) |"); return
    cal = _load(c0)
    lam = {k: _lam(cal, 0.10, "comm", k) for k in ("score", "score_rel")}
    for lvl in (1, 2, 3):
        p = BANKS / f"calA{lvl}" / "rows.jsonl"
        if not p.exists():
            continue
        rows = _load(p)
        st = defaultdict(list)
        for r in rows:
            st[r["sid"]].append(r)
        viable = {s for s, rs in st.items() if not any(is_doomed(r) for r in rs)}
        sub = [r for r in rows if r["sid"] in viable]
        if not sub:
            L.append(f"| calA{lvl} | 0/{len(st)} | – | – | – | – | – |"); continue
        f = lambda t: f"{_pct(t[0])} ({_pct(t[1], 0)})"
        ps = pseudo_rows(lvl)
        ls = {k: _lam(ps, 0.10, "recal_est", k) for k in ("score", "score_rel")}
        L.append(f"| calA{lvl} | {len(viable)}/{len(st)} | {f(_sr(sub, 'comm', lam['score']))} | "
                 f"{f(_sr(sub, 'recal_est', lam['score']))} | {f(_sr(sub, 'recal_est', lam['score_rel'], 'score_rel'))} | "
                 f"{f(_sr(sub, 'recal_est', ls['score']))} | {f(_sr(sub, 'recal_est', ls['score_rel'], 'score_rel'))} |")
    L.append("")


def item4(L):
    L += ["## 4. Structural mismatch: the true drone uses a model the twins do not share", "",
          "Twins and the recal-est estimate unchanged. Label agreement = share of commands whose true label is unchanged. "
          "Risk % (unneeded escalations %) at α = 0.05 / 0.10.", "",
          "| Truth variant | label agreement % (cal0/test0/A1/A2/A3) | test0 risk, cal0 refitted | A1–A3 commissioning | "
          "A1–A3 recal-est (cal0 λ) | A1–A3 self-label primary | A1–A3 self-label relative |", "|---|---|---|---|---|---|---|"]
    for v in ("base",) + tuple(MISMATCH):
        rows, agree = {}, []
        for b in MBANKS:
            if v == "base":
                p = BANKS / b / "rows.jsonl"
                rows[b] = _load(p) if p.exists() else None
                agree.append("100")
            else:
                rs, _ = merged(b, v)
                rows[b] = rs
                if rs:
                    bm = {k: r["truth"]["label"] for k, r in _positional(_load(BANKS / b / "rows.jsonl")).items()}
                    pos = _positional(rs)
                    agree.append(_pct(np.mean([bm.get(k) == r["truth"]["label"] for k, r in pos.items()])))
                else:
                    agree.append("–")
        if not rows.get("cal0"):
            L.append(f"| {MDESC.get(v, 'base (published)')} | {'/'.join(agree)} | not run | | | | |"); continue
        lam = {k: {a: _lam(rows["cal0"], a, "comm", k) for a in ALPHAS} for k in ("score", "score_rel")}
        t0 = " / ".join(_pct(_sr(rows["test0"], "comm", lam["score"][a])[0], 2) for a in ALPHAS) if rows.get("test0") else "–"
        cells = {"comm": [], "recal": [], "self": [], "selfrel": []}
        lvls = []
        for lvl in (1, 2, 3):
            rs = rows.get(f"calA{lvl}")
            if not rs:
                continue
            lvls.append(lvl)
            ps = pseudo_rows(lvl)
            for a in ALPHAS:
                cells["comm"].append(_sr(rs, "comm", lam["score"][a]))
                cells["recal"].append(_sr(rs, "recal_est", lam["score"][a]))
                for k, nm in (("score", "self"), ("score_rel", "selfrel")):
                    Ls = _lam(ps, a, "recal_est", k) if ps else None
                    cells[nm].append(_sr(rs, "recal_est", Ls, k) if Ls is not None else (math.nan, math.nan))
        def fmt(lst):   # order: A1 .05, A1 .10, A2 .05, ...
            return "; ".join(f"A{lvls[i//2]} {_pct(lst[i][0])}/{_pct(lst[i+1][0])} ({_pct(lst[i][1],0)}/{_pct(lst[i+1][1],0)})"
                             for i in range(0, len(lst), 2))
        L.append(f"| {MDESC.get(v, 'base (published)')} | {'/'.join(agree)} | {t0} | {fmt(cells['comm'])} | "
                 f"{fmt(cells['recal'])} | {fmt(cells['self'])} | {fmt(cells['selfrel'])} |")
    L.append("")


def report():
    lam = self_lambdas()
    L = ["# A11 report (stored data only; exploratory)", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}.", "",
         "Self-label thresholds (fitted on all calA_self states): " + "; ".join(
             f"A{l} " + ", ".join(f"{'p' if k == 'score' else 'rel'}@{a:.2f} {v:.3f}" for (k, a), v in d.items())
             for l, d in lam.items()), ""]
    items125(L, lam)
    item3(L)
    item4(L)
    item5bank(L)
    LOGS.mkdir(exist_ok=True)
    (LOGS / "a11_report.md").write_text("\n".join(L) + "\n")
    log(f"wrote {LOGS / 'a11_report.md'} ({len(L)} lines)")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dt1h.a11")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("mismatch")
    m.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    sub.add_parser("report")
    a = ap.parse_args(argv)
    run_mismatch(a.workers) if a.cmd == "mismatch" else report()


if __name__ == "__main__":
    main(sys.argv[1:])
