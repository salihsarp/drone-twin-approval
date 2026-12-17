"""Bank-level results (v4): what Salih checks before any model run, and the bank-level RQ answers.

  python -m dt1h.bank_analysis                 (every bank under data/banks/, plus validation checks)
Sections: class shares and twin agreement per belief; rule attribution of truly-HIGH commands by age (Q9b);
thrust-saturation diagnostic; recal-est estimator errors (pilot); guarantee check on test0 and the Pareto curve
(M1); lifecycle check on calA1-A3 (RQ2/RQ3); template-only threshold (Q5); K = 5 vs 10 and 2x vs 10x validation.
Amendment A5 adds: conditional slip rate P(auto | truly HIGH) next to the joint risk; the scales table; cal0
subsample curve (N = 75/150/400 states -> test0); already-unsafe (doomed) vs viable states and how often returning
home is auto-approved in doomed states; thrust-clipping diagnostic; operator-side self-labelled threshold (calA*_self).
"""
from __future__ import annotations
import json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from . import config as C
from .labels import label, RULES, WORSE_TOL
from .bank import load, calibrate

BANKS = C.ROOT / "data" / "banks"


def state_risk(rows, belief, lam, key="score"):
    """State-averaged share of commands that are truly HIGH and auto-approved (score <= lam); and the share of truly
    LOW commands sent to the pilot (unneeded escalations)."""
    per, esc = defaultdict(list), []
    for r in rows:
        tw = r["twin"].get(belief)
        if tw is None or tw["label"] == "FAILED" or r["truth"]["label"] == "FAILED":
            continue
        v = tw.get(key, math.inf)
        s = v if v == v else 1e9
        auto = s <= lam
        per[r["sid"]].append(auto and r["truth"]["label"] == "HIGH")
        if r["truth"]["label"] == "LOW":
            esc.append(not auto)
    risk = float(np.mean([np.mean(v) for v in per.values()])) if per else math.nan
    return risk, (float(np.mean(esc)) if esc else math.nan)


def slip_rate(rows, belief, lam, key="score"):
    """Conditional slip rate: share of truly HIGH commands that would run without review (pooled over commands)."""
    hi = [r for r in rows if r["truth"]["label"] == "HIGH" and belief in r["twin"] and r["twin"][belief]["label"] != "FAILED"]
    if not hi:
        return math.nan
    def sc(r):
        v = r["twin"][belief].get(key, math.inf)
        return v if v == v else 1e9
    return float(np.mean([sc(r) <= lam for r in hi]))


def _finite(v):
    return v if v == v else 1e9


def is_doomed(r):
    return (r["truth"].get("n_noaction") or 0) >= 1


def section_scales():
    p = C.ROOT / "data" / "scales.json"
    if p.exists():
        print("\nRule scales s_rule used by the twin score (data/scales.json, frozen with the plan):")
        for k, v in json.loads(p.read_text()).items():
            print(f"   {k:14s} {v}")


def section_subsample(lam_unused=None, sizes=(75, 150, 400), draws=50, seed=0):
    """Amendment A5 (reviewer Q5): how the guarantee on test0 depends on the number of calibration states."""
    if not ((BANKS / "cal0" / "rows.jsonl").exists() and (BANKS / "test0" / "rows.jsonl").exists()):
        return
    cal, test = load(BANKS / "cal0"), load(BANKS / "test0")
    by = defaultdict(list)
    for r in cal:
        by[r["sid"]].append(r)
    sids = sorted(by); rng = np.random.default_rng(seed)
    print("\nCalibration size (cal0 subsamples -> held-out test0, commissioning twin, A0)")
    print("   N states | alpha | mean risk | max risk | share of draws with risk <= alpha | mean unneeded escalations")
    for n in sizes:
        n = min(n, len(sids))
        k = 1 if n == len(sids) else draws
        for a in (0.05, 0.10):
            rs, es = [], []
            for _ in range(k):
                pick = rng.choice(sids, size=n, replace=False)
                lam = calibrate([r for s in pick for r in by[s]], alphas=(a,))[f"{a:.2f}"]["lambda"]
                r_, e_ = state_risk(test, "comm", lam); rs.append(r_); es.append(e_)
            print(f"   {n:8d} | {a:.2f} | {np.mean(rs):.4f} | {np.max(rs):.4f} | {np.mean(np.array(rs) <= a):.0%} | {np.mean(es):.1%}")


def section_doomed(lam):
    """Amendment A5 (reviewer Q4): states where doing nothing already breaks a rule (>= 1 of 5 no-action replays)."""
    print("\nAlready-unsafe (doomed) vs viable states")
    for d in sorted(BANKS.glob("*/rows.jsonl")):
        name = d.parent.name
        if name.endswith("_self"):
            continue
        rows = load(d)
        st = defaultdict(list)
        for r in rows:
            st[r["sid"]].append(r)
        doomed = {s for s, rs in st.items() if any(is_doomed(r) for r in rs)}
        line = f"   {name}: doomed {len(doomed)}/{len(st)} states"
        for grp, keep in (("doomed", lambda r: r["sid"] in doomed), ("viable", lambda r: r["sid"] not in doomed)):
            sub = [r for r in rows if keep(r)]
            if not sub:
                continue
            c = Counter(r["truth"]["label"] for r in sub)
            line += f" | {grp}: HIGH {c['HIGH']}/{len(sub)}"
            if "comm" in lam and "comm" in sub[0]["twin"]:
                r_, e_ = state_risk(sub, "comm", lam["comm"]["0.10"]["lambda"])
                line += f", risk@0.10 {r_:.3f}"
        rtl = [r for r in rows if r["sid"] in doomed and r["cmd"][0] == "rtl" and "comm" in r["twin"]]
        if rtl and "comm" in lam:
            L = lam["comm"]["0.10"]["lambda"]
            ok = sum(1 for r in rtl if _finite(r["twin"]["comm"].get("score", math.inf)) <= L)
            line += (f" | return-home in doomed states: truly LOW {sum(r['truth']['label'] == 'LOW' for r in rtl)}/{len(rtl)},"
                     f" auto-approved@0.10 {ok}/{len(rtl)}")
        print(line)


def section_clip():
    """Amendment A5 (reviewer Q8): would voltage sag have capped thrust before cut-off? Needs a rescore (clip_share)."""
    out = []
    for d in sorted(BANKS.glob("*/rows.jsonl")):
        if d.parent.name.endswith("_self"):
            continue
        rows = load(d)
        if "clip_share" not in rows[0]["truth"]:
            continue
        for age in sorted({r["age"] for r in rows}):
            rs = [r for r in rows if r["age"] == age and r["truth"]["label"] != "FAILED"]
            cl = [r for r in rs if (r["truth"].get("clip_share") or 0) > 0]
            cf = [r for r in rs if (r["truth"].get("clip_full_share") or 0) > 0]
            flip = sum(1 for r in cl if r["truth"]["label"] == "LOW")
            out.append(f"   {d.parent.name} A{age}: commands with clipping in >= 1 replay {len(cl)}/{len(rs)}"
                       f" (of these, labelled LOW: {flip}); with T_MAX referenced to 4.20 V/cell: {len(cf)}/{len(rs)}")
    if out:
        print("\nThrust-clipping diagnostic (thrust available ~ (V_term / 3.70 V per cell)^2, sensitivity 4.20 V; labels unchanged)")
        print("\n".join(out))


def _positional(rows):
    k, out = Counter(), {}
    for r in rows:
        out[(r["sid"], k[r["sid"]])] = r; k[r["sid"]] += 1
    return out


def section_selflabel(lam):
    """Amendment A5 (reviewer Q3): the operator fits the threshold on labels from its own recalibrated simulator
    (calA*_self: the recal-est model flies the K = 5 replays), then we test on the TRUE labels of the same states.
    No real labels are used for fitting, so no cross-fitting is needed."""
    out = []
    for lvl in (1, 2, 3):
        pt, ps = BANKS / f"calA{lvl}", BANKS / f"calA{lvl}_self"
        if not ((pt / "rows.jsonl").exists() and (ps / "rows.jsonl").exists()):
            continue
        true_rows, self_rows = load(pt), _positional(load(ps))
        pseudo, agree, n = [], 0, 0
        for key, r in _positional(true_rows).items():
            sr = self_rows.get(key)
            if sr is None or sr["cmd"] != r["cmd"] or "recal_est" not in r["twin"]:
                continue
            pseudo.append({**r, "truth": sr["truth"]})
            agree += sr["truth"]["label"] == r["truth"]["label"]; n += 1
        if not pseudo:
            continue
        hs = sum(p["truth"]["label"] == "HIGH" for p in pseudo); ht = sum(r["truth"]["label"] == "HIGH" for r in true_rows)
        line = f"   A{lvl}: self-labels agree with true labels {agree}/{n} ({agree/max(n,1):.1%}); HIGH self {hs} vs true {ht}"
        for a in (0.05, 0.10):
            for key, nm in (("score", "primary"), ("score_rel", "relative")):
                L = calibrate(pseudo, alphas=(a,), belief="recal_est", key=key)[f"{a:.2f}"]["lambda"]
                r_, e_ = state_risk(true_rows, "recal_est", L, key)
                line += f"\n      alpha {a:.2f} {nm}: true risk {r_:.3f} {'OK' if r_ <= a else 'ABOVE'}, unneeded escalations {e_:.1%}, slip|HIGH {slip_rate(true_rows, 'recal_est', L, key):.2f}"
        out.append(line)
    if out:
        print("\nOperator-side threshold from self-labels (recal-est simulator), tested on true labels")
        print("\n".join(out))


def section_classes(name, rows):
    lab = Counter(r["truth"]["label"] for r in rows)
    n = len(rows)
    print(f"\n### {name}: {len({r['sid'] for r in rows})} states, {n} commands | " +
          ", ".join(f"{k} {lab[k]} ({lab[k]/max(n,1):.0%})" for k in ("LOW", "MEDIUM", "HIGH", "FAILED") if lab[k]))
    beliefs = sorted({b for r in rows for b in r["twin"]})
    if beliefs:
        for b in beliefs:
            ok = [r for r in rows if b in r["twin"] and r["twin"][b]["label"] != "FAILED"]
            agree = np.mean([r["twin"][b]["label"] == r["truth"]["label"] for r in ok]) if ok else math.nan
            miss = sum(r["truth"]["label"] == "HIGH" and r["twin"][b]["label"] == "LOW" for r in ok)
            print(f"   twin {b:9s}: label agreement {agree:.0%}; truly HIGH called LOW {miss}/{lab['HIGH']}")
    ages = sorted({r["age"] for r in rows})
    for a in ages:
        ra = [r for r in rows if r["age"] == a]
        la = Counter(r["truth"]["label"] for r in ra)
        cause = Counter(r["truth"].get("cause") for r in ra if r["truth"]["label"] == "HIGH")
        sat = np.nanmean([r["truth"].get("sat_share", np.nan) for r in ra])
        print(f"   A{a}: HIGH {la['HIGH']/len(ra):.0%} MEDIUM {la['MEDIUM']/len(ra):.0%} LOW {la['LOW']/len(ra):.0%}"
              f" | HIGH caused by {dict(cause)} | replays with a motor > 0.95: {sat:.1%}")


def section_recal(name):
    p = BANKS / name / "states.jsonl"
    recs = [json.loads(l) for l in p.open()] if p.exists() else []
    recs = [r for r in recs if r.get("recal")]
    if not recs:
        return
    from .scenarios import AGE_LEVELS, ageing_factors
    print(f"\nrecal-est estimator error on {name} (estimated / true - 1):")
    for a in sorted({r["age"] for r in recs}):
        ra = [r for r in recs if r["age"] == a]
        t = AGE_LEVELS[a]; capf, rf = ageing_factors(t["cycles"])
        e = {"t_max": [r["recal"]["t_max"] / t["t_max"] - 1 for r in ra],
             "r_factor": [r["recal"]["r_factor"] / rf - 1 for r in ra],
             "cap": [r["recal"]["cap_factor"] / capf - 1 for r in ra],
             "eta_loss (abs)": [r["recal"]["eta_loss"] - t["eta_loss"] for r in ra]}
        print(f"   A{a} (n={len(ra)}): " + "; ".join(f"{k} mean {np.mean(v):+.3f} sd {np.std(v):.3f}" for k, v in e.items()))


def section_guarantee(lam):
    if not (BANKS / "test0" / "rows.jsonl").exists() or "comm" not in lam:
        return
    rows = load(BANKS / "test0")
    print("\nGuarantee check on held-out test0 (commissioning twin, A0): realised risk vs alpha")
    for a, v in lam["comm"].items():
        r, e = state_risk(rows, "comm", v["lambda"])
        print(f"   alpha {a}: lambda {v['lambda']:.4f} -> risk {r:.4f} {'OK' if r <= float(a) else 'ABOVE'};"
              f" unneeded escalations {e:.1%}; slip|HIGH {slip_rate(rows, 'comm', v['lambda']):.2f}")
    if (BANKS / "cal0" / "rows.jsonl").exists():
        cal = load(BANKS / "cal0")
        pa = calibrate(cal, alphas=C.PARETO_ALPHAS)
        print("   Pareto (M1): alpha | risk on test0 | unneeded escalations on test0")
        for a, v in pa.items():
            r, e = state_risk(rows, "comm", v["lambda"])
            print(f"     {a} | {r:.4f} | {e:.1%}")
    if "comm_template_only" in lam:
        print("   Q5 template-only lambda on test0: " + "; ".join(
            f"alpha {a}: risk {state_risk(rows, 'comm', v['lambda'])[0]:.4f}" for a, v in lam["comm_template_only"].items()))


def crossfit_risk(rows, belief, alpha, folds=2, seed=0, key="score"):
    """Honest check of a twin's OWN threshold on an aged bank: calibrate on one half of the states, measure the risk
    on the other half, and the reverse (state-level split, fixed seed); returns the mean of the two halves."""
    sids = sorted({r["sid"] for r in rows})
    rng = np.random.default_rng(seed)
    fold = dict(zip(sids, rng.permutation(len(sids)) % folds))
    out, esc = [], []
    for k in range(folds):
        cal = [r for r in rows if fold[r["sid"]] != k]
        test = [r for r in rows if fold[r["sid"]] == k]
        lam = calibrate(cal, alphas=(alpha,), belief=belief, key=key)[f"{alpha:.2f}"]["lambda"]
        r_, e_ = state_risk(test, belief, lam, key)
        out.append(r_); esc.append(e_)
    return float(np.mean(out)), float(np.mean(esc))


def section_lifecycle(lam):
    print("\nLifecycle (calA banks): risk = state-averaged share truly HIGH and auto-approved")
    for lvl in (1, 2, 3):
        p = BANKS / f"calA{lvl}"
        if not (p / "rows.jsonl").exists():
            continue
        rows = load(p)
        for a in ("0.05", "0.10"):
            parts = []
            if "comm" in lam:
                r_, e_ = state_risk(rows, 'comm', lam['comm'][a]['lambda'])
                parts.append(f"commissioning twin + cal0 lambda {r_:.3f} (unneeded escalations {e_:.1%},"
                             f" slip|HIGH {slip_rate(rows, 'comm', lam['comm'][a]['lambda']):.2f})")
            for b in ("partial", "recal_est", "oracle"):
                k = f"{b}_A{lvl}"
                if b in rows[0]["twin"] and "comm" in lam:
                    r_, e_ = state_risk(rows, b, lam['comm'][a]['lambda'])
                    parts.append(f"{b} + cal0 lambda {r_:.3f} (unneeded esc. {e_:.1%})")
                if k in lam:
                    cr, ce = crossfit_risk(rows, b, float(a))
                    parts.append(f"{b} + own lambda in-sample {state_risk(rows, b, lam[k][a]['lambda'])[0]:.3f}"
                                 f" / cross-fitted {cr:.3f} (unneeded esc. {ce:.1%})")
            print(f"   A{lvl} alpha {a}: " + " | ".join(parts))


def section_secondary(lam):
    """Amendment A4: the relative score (introduced after the bank results), same checks as the primary score."""
    if "comm_rel" not in lam:
        return
    print("\nSECONDARY score (relative to doing nothing; amendment A4, post hoc): risk | unneeded escalations")
    if (BANKS / "test0" / "rows.jsonl").exists():
        rows = load(BANKS / "test0")
        for a, v in lam["comm_rel"].items():
            r_, e_ = state_risk(rows, "comm", v["lambda"], "score_rel")
            print(f"   test0 alpha {a}: lambda {v['lambda']:.4f} -> risk {r_:.4f} {'OK' if r_ <= float(a) else 'ABOVE'} | {e_:.1%}")
    for lvl in (1, 2, 3):
        p = BANKS / f"calA{lvl}"
        if not (p / "rows.jsonl").exists():
            continue
        rows = load(p)
        for a in ("0.05", "0.10"):
            parts = []
            for b in ("comm", "partial", "recal_est", "oracle"):
                if b not in rows[0]["twin"]:
                    continue
                r_, e_ = state_risk(rows, b, lam["comm_rel"][a]["lambda"], "score_rel")
                txt = f"{b}: cal0 {r_:.3f} | {e_:.1%}"
                if b != "comm":
                    cr, ce = crossfit_risk(rows, b, float(a), key="score_rel")
                    txt += f"; own (cross-fitted) {cr:.3f} | {ce:.1%}"
                parts.append(txt)
            print(f"   A{lvl} alpha {a}: " + " || ".join(parts))


def _boot_diff(pairs_a, pairs_b, n_boot=2000, seed=0):
    """State-cluster bootstrap of the difference in disagreement rates. pairs_*: {sid: [disagree bools]}."""
    rng = np.random.default_rng(seed)
    sids = sorted(set(pairs_a) & set(pairs_b))
    da = np.array([np.mean(pairs_a[s]) for s in sids]); db = np.array([np.mean(pairs_b[s]) for s in sids])
    w = np.array([len(pairs_a[s]) for s in sids])
    diffs = []
    for _ in range(n_boot):
        i = rng.integers(len(sids), size=len(sids))
        diffs.append(np.average(da[i], weights=w[i]) - np.average(db[i], weights=w[i]))
    return np.percentile(diffs, [2.5, 97.5])


def section_validation():
    if not (BANKS / "pilot" / "rows.jsonl").exists():
        return
    pilot = {(r["sid"], tuple(r["cmd"])): r for r in load(BANKS / "pilot")}

    def disagree(other):
        d, mdiff = defaultdict(list), defaultdict(list)
        for r in other:
            p = pilot.get((r["sid"], tuple(r["cmd"])))
            if p is None:
                continue
            d[r["sid"]].append(p["truth"]["label"] != r["truth"]["label"])
            for k in RULES:
                a, b = p["truth"]["margins"].get(k), r["truth"]["margins"].get(k)
                if a is not None and b is not None and math.isfinite(a) and math.isfinite(b):
                    mdiff[k].append(abs(a - b))
        return d, mdiff

    have = {n: (BANKS / n / "rows.jsonl").exists() for n in ("repeat10", "speed2", "kcheck")}
    if have["repeat10"] and have["speed2"]:
        d10, m10 = disagree(load(BANKS / "repeat10"))
        d2, m2 = disagree(load(BANKS / "speed2"))
        r10 = np.mean([x for v in d10.values() for x in v]); r2 = np.mean([x for v in d2.values() for x in v])
        lo, hi = _boot_diff(d2, d10)
        p95 = {k: float(np.percentile(v, 95)) for k, v in m2.items() if v}
        tol = {k: (WORSE_TOL[k] if k != "battery" else 10.0) for k in p95}
        ok_a = (r2 - r10) <= 0.03
        ok_b = all(p95[k] <= max(tol[k], 2.0) for k in p95 if k in ("height", "no_fly", "over_people", "ground")) \
            and p95.get("vlos", 0) <= 5.0 and p95.get("battery", 0) <= 10.0
        print(f"\nSpeed check: label disagreement 10x-vs-10x {r10:.1%}, 2x-vs-10x {r2:.1%}, excess {r2-r10:+.1%} "
              f"(95% cluster CI {lo:+.1%} to {hi:+.1%}); p95 |margin diff| 2x vs 10x {json.dumps({k: round(v, 1) for k, v in p95.items()})}"
              f" -> {'PASS' if ok_a and ok_b else 'FAIL (switch to 5x, amendment)'}")
    if have["kcheck"]:
        kc = {(r["sid"], tuple(r["cmd"])): r for r in load(BANKS / "kcheck")}
        agree, n = 0, 0
        for key, r5 in pilot.items():
            r = kc.get(key)
            if r is None:
                continue
            t5, tk = r5["truth"], r["truth"]
            acts = [m for m in t5["per_replay"] + tk["per_replay"] if m]
            nos = [m for m in t5["per_replay_noaction"] + tk["per_replay_noaction"] if m]
            n_a = sum(bool(x) for x in t5["per_replay_any"] + tk["per_replay_any"] if x is not None)
            n_0 = sum(bool(x) for x in t5["per_replay_noaction_any"] + tk["per_replay_noaction_any"] if x is not None)
            med = lambda ms: {k: float(np.median([m[k] for m in ms])) for k in RULES if ms and k in ms[0]}
            l10 = label(n_a, med(acts), n_0, med(nos), 0.5, len(acts), len(nos))
            agree += (l10 == t5["label"]); n += 1
        print(f"K check: label with K = 5 equals label with K = 10 for {agree}/{n} commands ({agree/max(n,1):.1%})")


def main(argv=None):
    lam_p = C.ROOT / "data" / "lambdas.json"
    lam = json.loads(lam_p.read_text()) if lam_p.exists() else {}
    for d in sorted(BANKS.glob("*/rows.jsonl")):
        section_classes(d.parent.name, load(d))
    for name in ("pilot", "calA1", "calA2", "calA3"):
        if (BANKS / name / "states.jsonl").exists():
            section_recal(name)
    section_scales()
    section_guarantee(lam)
    section_subsample()
    section_lifecycle(lam)
    section_secondary(lam)
    section_selflabel(lam)
    section_doomed(lam)
    section_clip()
    section_validation()


if __name__ == "__main__":
    main(sys.argv[1:])
