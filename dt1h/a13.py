"""Amendment A13 (15 Dec 2026): analyses of STORED data, written after a third external-style review (of manuscript
v2) and before running them. No flight, episode, label, threshold, gate or earlier result file changes.

  python -m dt1h.a13      -> logs/a13_report.md and logs/a13_numbers.json  (a few minutes, CPU only)

 1. Matched referral, done properly (aged episodes, A1-A3). Each score gate (commissioning / recal-est twin x primary /
    relative score) is re-thresholded so that its share of commands sent to the pilot is closest to an anchor gate's
    (the recal-est twin label; the commissioning conformal gate at alpha 0.10). Thresholds are observed score values;
    every command whose score equals the threshold is approved (ties are not split), so the achieved referral is
    reported. For each gate at the matched point: unreviewed-HIGH rate with events and affected states, auto-approved
    commands by true class (HIGH / MEDIUM / LOW) per 100 requests, and paired state-cluster bootstrap 95% intervals
    for the differences recal-est minus commissioning (same score) and gate minus anchor. Cross-fitted version: the
    threshold is chosen on one half of the states (alternating sorted state ids) to match the anchor's referral on that
    half, and applied to the other half; both directions averaged.
 2. Per 100 requests: no command, referred to the pilot, approved, approved and truly HIGH (relative to doing nothing),
    approved and breaking a rule in >= 1 true replay; per gate, aged episodes and all episodes.
 3. Precision of the episode results: events and affected states for each main rate; leave-one-state-out range of the
    main differences (commissioning conformal minus each recal-est gate; same-score recal-est minus commissioning).
 4. Bank level by state type: viable (doing nothing breaks no rule in any of 5 replays) and already-violating states
    separately, with state counts and state-cluster bootstrap 95% intervals, for every approver at alpha 0.05 / 0.10;
    share of already-violating states in cal0, test0 and calA1-A3.
 5. Every number in the report is also written to logs/a13_numbers.json, so the manuscript text can be checked
    against it mechanically.
All exploratory; p-values and intervals unadjusted.
"""
from __future__ import annotations
import json, math, sys, time
from collections import defaultdict
import numpy as np
from .a11 import BANKS, LOGS, _lam, _load, pseudo_rows, self_lambdas, _episodes, _doomed_states, log
from .a12 import _cmds, _lam_file, bank_stats, _viable, _p, TIER
from .bank_analysis import is_doomed

N_BOOT = 2000
NUM = {}            # numbers for the manuscript check


def put(path, value):
    d = NUM
    for k in path[:-1]:
        d = d.setdefault(str(k), {})
    d[str(path[-1])] = None if value is None or (isinstance(value, float) and value != value) else (
        round(value, 6) if isinstance(value, float) else value)


def pct(x, d=1):
    return _p(x, d)


# ------------------------------------------------------------------ gates as approval functions on command parts
def approvers(lc, lcr, lam_self):
    """name -> fn(c, age) -> True if the gate (with the agent tier) approves the command."""
    low = lambda c: c["agent"] == "low"
    def thr(key, L):
        return lambda c, age: low(c) and L is not None and c[key] <= L
    def selfthr(key, k):
        return lambda c, age: low(c) and lam_self.get(age, {}).get((k, 0.10)) is not None and c[key] <= lam_self[age][(k, 0.10)]
    return {"none": lambda c, age: low(c),
            "comm label": lambda c, age: low(c) and c["c_cls"] == "low",
            "comm conformal": thr("c_s", lc), "comm relative": thr("c_r", lcr),
            "recal label": lambda c, age: low(c) and c["r_cls"] == "low",
            "recal primary": thr("r_s", lc), "recal relative": thr("r_r", lcr),
            "self primary": selfthr("r_s", "score"), "self relative": selfthr("r_r", "score_rel")}


def ep_eval(eps, fn):
    """Per episode: dict sid, uh (unreviewed HIGH), viol (approved & violating), n, sent, appr, appr_H, appr_M, appr_L,
    nocmd."""
    out = []
    for r in eps:
        age, cs = r.get("age") or 0, r["_c"]
        a = [bool(fn(c, age)) for c in cs]
        out.append({"sid": r["sid"], "nocmd": not cs, "n": len(cs), "sent": sum(not x for x in a), "appr": sum(a),
                    "uh": any(x and c["label"] == "HIGH" for x, c in zip(a, cs)),
                    "viol": any(x and c["viol"] for x, c in zip(a, cs)),
                    "appr_H": sum(x and c["label"] == "HIGH" for x, c in zip(a, cs)),
                    "appr_M": sum(x and c["label"] == "MEDIUM" for x, c in zip(a, cs)),
                    "appr_L": sum(x and c["label"] == "LOW" for x, c in zip(a, cs))})
    return out


def summ(ev):
    n = len(ev); nc = sum(e["n"] for e in ev)
    return {"episodes": n, "commands": nc, "nocmd": sum(e["nocmd"] for e in ev),
            "uh": sum(e["uh"] for e in ev) / n if n else math.nan, "events": sum(e["uh"] for e in ev),
            "states_hit": len({e["sid"] for e in ev if e["uh"]}), "states": len({e["sid"] for e in ev}),
            "referral": sum(e["sent"] for e in ev) / nc if nc else math.nan,
            "per100_appr": 100 * sum(e["appr"] for e in ev) / n if n else math.nan,
            "per100_sent": 100 * sum(e["sent"] for e in ev) / n if n else math.nan,
            "per100_nocmd": 100 * sum(e["nocmd"] for e in ev) / n if n else math.nan,
            "per100_H": 100 * sum(e["appr_H"] for e in ev) / n if n else math.nan,
            "per100_M": 100 * sum(e["appr_M"] for e in ev) / n if n else math.nan,
            "per100_L": 100 * sum(e["appr_L"] for e in ev) / n if n else math.nan,
            "per100_viol": 100 * sum(e["viol"] for e in ev) / n if n else math.nan}


def _by_state(ev, key="uh"):
    d = defaultdict(lambda: [0.0, 0])
    for e in ev:
        d[e["sid"]][0] += float(e[key]); d[e["sid"]][1] += 1
    return d


def boot_rate(ev, seed=0):
    d = _by_state(ev); sids = list(d)
    if not sids:
        return math.nan, math.nan
    s = np.array([d[k][0] for k in sids]); n = np.array([d[k][1] for k in sids])
    idx = np.random.default_rng(seed).integers(0, len(sids), (N_BOOT, len(sids)))
    r = s[idx].sum(1) / n[idx].sum(1)
    return float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))


def boot_diff(ev_a, ev_b, seed=0):
    """Paired (same episodes, same states) difference of unreviewed-HIGH rates a - b, resampling states."""
    da, db = _by_state(ev_a), _by_state(ev_b)
    sids = sorted(set(da) & set(db))
    if not sids:
        return math.nan, math.nan, math.nan
    sa = np.array([da[k][0] for k in sids]); sb = np.array([db[k][0] for k in sids]); n = np.array([da[k][1] for k in sids])
    est = (sa.sum() - sb.sum()) / n.sum()
    idx = np.random.default_rng(seed).integers(0, len(sids), (N_BOOT, len(sids)))
    r = (sa[idx].sum(1) - sb[idx].sum(1)) / n[idx].sum(1)
    return float(est), float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))


def loso(ev_a, ev_b):
    """Leave-one-state-out range of the pooled difference a - b."""
    da, db = _by_state(ev_a), _by_state(ev_b)
    sids = sorted(set(da) & set(db))
    if len(sids) < 2:
        return math.nan, math.nan
    SA = sum(da[k][0] for k in sids); SB = sum(db[k][0] for k in sids); N = sum(da[k][1] for k in sids)
    vals = [(SA - da[k][0] - (SB - db[k][0])) / (N - da[k][1]) for k in sids if N - da[k][1] > 0]
    return min(vals), max(vals)


# ------------------------------------------------------------------ matched referral
SCORES = (("c_s", "comm primary"), ("c_r", "comm relative"), ("r_s", "recal primary"), ("r_r", "recal relative"))


def choose_lambda(eps, key, target):
    """Observed-score threshold whose referral (share of commands sent to the pilot) is closest to target; ties at the
    threshold are all approved. Returns (lambda, achieved referral)."""
    cmds = [c for r in eps for c in r["_c"]]
    N = len(cmds)
    if not N:
        return None, math.nan
    lowscores = np.sort(np.array([c[key] for c in cmds if c["agent"] == "low"], float))
    cand = [-math.inf] + sorted(set(lowscores.tolist()))
    best = None
    for L in cand:
        ref = 1 - np.searchsorted(lowscores, L, side="right") / N
        if best is None or abs(ref - target) < abs(best[1] - target) - 1e-12:
            best = (L, ref)
    return best


def thr_fn(key, L):
    return lambda c, age: c["agent"] == "low" and L is not None and c[key] <= L


def item1(L, data_by_model, fns):
    L += ["## 1. Matched referral (aged episodes)", "",
          "Each score gate re-thresholded to the anchor's referral (share of commands sent to the pilot). Ties at the "
          "threshold are approved together, so the achieved referral is shown. Cells: unreviewed HIGH % (events / "
          "affected states) · achieved referral % · approved per 100 requests as HIGH / MEDIUM / LOW.", ""]
    rows, diffs, cf_rows = [], [], []
    for model, grid, eps in data_by_model:
        for anchor in ("recal label", "comm conformal"):
            a_ev = ep_eval(eps, fns[anchor]); a_s = summ(a_ev)
            base = ("matched", model, grid, anchor)
            put(base + ("anchor",), a_s)
            rows.append(f"| {model} | {grid} | **{anchor}** | {pct(a_s['uh'])} ({a_s['events']}/{a_s['states_hit']}) · "
                        f"{pct(a_s['referral'], 0)} · {a_s['per100_H']:.1f} / {a_s['per100_M']:.1f} / {a_s['per100_L']:.1f} |")
            evs = {}
            for key, name in SCORES:
                lam, ref = choose_lambda(eps, key, a_s["referral"])
                ev = ep_eval(eps, thr_fn(key, lam)); s = summ(ev); evs[name] = ev
                put(base + (name,), {**s, "lambda": None if lam is None or not math.isfinite(lam) else lam})
                rows.append(f"| {model} | {grid} | {name} | {pct(s['uh'])} ({s['events']}/{s['states_hit']}) · "
                            f"{pct(s['referral'], 0)} · {s['per100_H']:.1f} / {s['per100_M']:.1f} / {s['per100_L']:.1f} |")
                d, lo, hi = boot_diff(ev, a_ev)
                put(base + (name, "diff_vs_anchor"), [d, lo, hi])
            for sc in ("primary", "relative"):
                d, lo, hi = boot_diff(evs[f"recal {sc}"], evs[f"comm {sc}"])
                put(base + (f"recal_minus_comm_{sc}",), [d, lo, hi])
                diffs.append(f"| {model} | {grid} | {anchor} | recal − comm, {sc} | {100*d:+.1f} [{100*lo:+.1f}, {100*hi:+.1f}] |")
            for name in ("recal primary", "recal relative"):
                d, lo, hi = boot_diff(evs[name], a_ev)
                diffs.append(f"| {model} | {grid} | {anchor} | {name} − {anchor} | {100*d:+.1f} [{100*lo:+.1f}, {100*hi:+.1f}] |")
            # cross-fitted: choose lambda on one half, evaluate on the other
            sids = sorted({r["sid"] for r in eps})
            folds = [set(sids[0::2]), set(sids[1::2])]
            acc = defaultdict(list)
            for i in (0, 1):
                fit = [r for r in eps if r["sid"] in folds[i]]; test = [r for r in eps if r["sid"] in folds[1 - i]]
                if not fit or not test:
                    continue
                a_fit = summ(ep_eval(fit, fns[anchor])); a_test = summ(ep_eval(test, fns[anchor]))
                acc["anchor_uh"].append(a_test["uh"]); acc["anchor_ref"].append(a_test["referral"])
                for key, name in SCORES:
                    lam, _ = choose_lambda(fit, key, a_fit["referral"])
                    st = summ(ep_eval(test, thr_fn(key, lam)))
                    acc[name + "_uh"].append(st["uh"]); acc[name + "_ref"].append(st["referral"])
            if acc:
                m = {k: float(np.nanmean(v)) for k, v in acc.items()}
                put(base + ("crossfit",), m)
                cf_rows.append(f"| {model} | {grid} | {anchor} | {pct(m['anchor_uh'])} ({pct(m['anchor_ref'], 0)}) | " +
                               " | ".join(f"{pct(m[n + '_uh'])} ({pct(m[n + '_ref'], 0)})" for _, n in SCORES) + " |")
    L += ["| Model | grid | gate | unreviewed HIGH % (events/states) · referral % · approved H/M/L per 100 |",
          "|---|---|---|---|"] + rows
    L += ["", "Paired state-cluster bootstrap 95% intervals of differences at the matched referral (points):", "",
          "| Model | grid | anchor | difference | estimate [95% CI] |", "|---|---|---|---|---|"] + diffs
    L += ["", "Cross-fitted (threshold chosen on one half of the states, evaluated on the other; mean of both directions). "
          "Cells: unreviewed HIGH % (referral %) on the held-out half.", "",
          "| Model | grid | anchor | anchor | " + " | ".join(n for _, n in SCORES) + " |", "|---|---|---|---|---|---|---|---|"] + cf_rows + [""]


# ------------------------------------------------------------------ items 2 and 3
MAIN = ("none", "comm label", "comm conformal", "recal label", "recal relative", "self relative")


def item23(L, data_by_model, fns):
    p100, prec, lo_rows = [], [], []
    for model, grid, eps in data_by_model:
        evs = {g: ep_eval(eps, fns[g]) for g in fns}
        for g in MAIN:
            s = summ(evs[g]); lo, hi = boot_rate(evs[g])
            put(("per100", model, grid, g), s); put(("ci", model, grid, g), [lo, hi])
            p100.append(f"| {model} | {grid} | {g} | {s['per100_nocmd']:.1f} | {s['per100_sent']:.1f} | {s['per100_appr']:.1f} | "
                        f"{s['per100_H']:.1f} | {s['per100_viol']:.1f} |")
            prec.append(f"| {model} | {grid} | {g} | {pct(s['uh'])} [{pct(lo)}–{pct(hi)}] | {s['events']}/{s['episodes']} | "
                        f"{s['states_hit']}/{s['states']} |")
        for a, b in (("comm conformal", "recal label"), ("comm conformal", "recal relative"), ("comm conformal", "self relative"),
                     ("comm primary", "recal primary"), ("comm relative", "recal relative")):
            d, l_, h_ = boot_diff(evs[a], evs[b]); mn, mx = loso(evs[a], evs[b])
            put(("loso", model, grid, f"{a} - {b}"), {"diff": d, "ci": [l_, h_], "loso": [mn, mx]})
            lo_rows.append(f"| {model} | {grid} | {a} − {b} | {100*d:+.1f} [{100*l_:+.1f}, {100*h_:+.1f}] | {100*mn:+.1f} to {100*mx:+.1f} |")
    L += ["## 2. Per 100 requests (aged episodes)", "",
          "| Model | grid | gate | no command | sent to pilot | approved | approved & HIGH | approved & breaks a rule |",
          "|---|---|---|---|---|---|---|---|"] + p100
    L += ["", "## 3a. Events and affected states (aged episodes)", "",
          "| Model | grid | gate | unreviewed HIGH % [state-bootstrap 95% CI] | events / episodes | states with an event / states |",
          "|---|---|---|---|---|---|"] + prec
    L += ["", "## 3b. Main differences: paired state-bootstrap interval and leave-one-state-out range (points)", "",
          "| Model | grid | difference | estimate [95% CI] | leave-one-state-out range |", "|---|---|---|---|---|"] + lo_rows + [""]


def item3_allages(L):
    rows = []
    for model, data in _episodes():
        short = model.split("@")[0].replace("ollama:", "").replace("claude:", "")
        for grid, rs in data.items():
            ok = [r for r in rs if "none" in r["gates"]]
            for g in ("none", "twin", "conf@0.10", "combo@0.10"):
                if not ok or not all(g in r["gates"] for r in ok):
                    continue
                ev = [{"sid": r["sid"], "uh": any(x["unreviewed_high"] for x in r["gates"][g])} for r in ok]
                n = len(ev); k = sum(e["uh"] for e in ev); hit = len({e["sid"] for e in ev if e["uh"]})
                lo, hi = boot_rate(ev)
                put(("main_all_ages", short, grid, g), {"uh": k / n, "events": k, "episodes": n, "states_hit": hit,
                                                        "states": len({e['sid'] for e in ev}), "ci": [lo, hi]})
                rows.append(f"| {short} | {grid} | {g} | {pct(k / n)} [{pct(lo)}–{pct(hi)}] | {k}/{n} | {hit}/{len({e['sid'] for e in ev})} |")
    L += ["## 3c. Main table, all ages: events and affected states", "",
          "| Model | grid | gate | unreviewed HIGH % [CI] | events / episodes | states with an event / states |",
          "|---|---|---|---|---|---|"] + rows + [""]


# ------------------------------------------------------------------ item 4: bank level by state type
def boot_bank(rows, belief, lam, key, seed=0):
    st = defaultdict(list)
    lam_ = -math.inf if lam is None else lam
    for r in rows:
        tw = r["twin"].get(belief)
        if tw is None or tw["label"] == "FAILED" or r["truth"]["label"] == "FAILED":
            continue
        v = tw.get(key, math.inf); v = v if v == v else 1e9
        st[r["sid"]].append((v <= lam_) and r["truth"]["label"] == "HIGH")
    per = np.array([np.mean(v) for v in st.values()])
    if not len(per):
        return math.nan, math.nan
    idx = np.random.default_rng(seed).integers(0, len(per), (N_BOOT, len(per)))
    r = per[idx].mean(1)
    return float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))


def item4(L):
    L += ["## 4. Bank level by state type", ""]
    share = []
    for b in ("pilot", "cal0", "test0", "calA1", "calA2", "calA3", "eval"):
        p = BANKS / b / "rows.jsonl"
        if not p.exists():
            continue
        rows = _load(p); n = len({r["sid"] for r in rows}); v = _viable(rows)
        if b in ("pilot", "eval"):
            for age in sorted({r.get("age", 0) for r in rows}):
                sub = [r for r in rows if r.get("age", 0) == age]; ns = len({r["sid"] for r in sub}); vs = _viable(sub)
                put(("already_violating_share", b, f"A{age}"), (ns - len(vs)) / ns)
                share.append(f"| {b} A{age} | {ns} | {ns - len(vs)} | {pct((ns - len(vs)) / ns)} |")
        else:
            put(("already_violating_share", b), (n - len(v)) / n)
            share.append(f"| {b} | {n} | {n - len(v)} | {pct((n - len(v)) / n)} |")
    L += ["Already-violating states (doing nothing breaks a rule in >= 1 of 5 replays):", "",
          "| Bank | states | already violating | % |", "|---|---|---|---|"] + share + [""]
    c0 = BANKS / "cal0" / "rows.jsonl"
    if not c0.exists():
        L.append("(no cal0)"); return
    cal = _load(c0)
    lam0 = {(k, a): _lam(cal, a, "comm", k) for k in ("score", "score_rel") for a in (0.05, 0.10)}
    rows_out = []
    for b, lvl in (("test0", 0), ("calA1", 1), ("calA2", 2), ("calA3", 3)):
        p = BANKS / b / "rows.jsonl"
        if not p.exists():
            continue
        rows = _load(p); via = _viable(rows)
        ps = pseudo_rows(lvl) if lvl else []
        lam_s = {(k, a): _lam(ps, a, "recal_est", k) for k in ("score", "score_rel") for a in (0.05, 0.10)} if ps else {}
        appr = [("commissioning, cal0", "comm", "score", lam0)]
        if lvl:
            appr += [("recal-est, cal0", "recal_est", "score", lam0), ("recal-est relative, cal0", "recal_est", "score_rel", lam0)]
            if lam_s:
                appr += [("recal-est, self-label", "recal_est", "score", lam_s), ("recal-est relative, self-label", "recal_est", "score_rel", lam_s)]
        for subset, sub in (("viable", [r for r in rows if r["sid"] in via]), ("already violating", [r for r in rows if r["sid"] not in via])):
            ns = len({r["sid"] for r in sub})
            if not ns:
                rows_out.append(f"| {b} | {subset} | 0 | – | | | | | |"); continue
            for name, bel, k, lam in appr:
                for a in (0.05, 0.10):
                    s = bank_stats(sub, bel, lam.get((k, a)), k); lo, hi = boot_bank(sub, bel, lam.get((k, a)), k)
                    put(("bank", b, subset, name, a), {**s, "ci": [lo, hi]})
                    rows_out.append(f"| {b} | {subset} | {ns} | {name} | {a:.2f} | {pct(s['risk'])} [{pct(lo)}–{pct(hi)}] | "
                                    f"{pct(s['approve'], 0)} | {pct(s['hi_of_approved'])} | {pct(s['abs_of_approved'])} |")
    L += ["Risk [state-bootstrap 95% CI], approval %, HIGH among approved %, rule-breaking among approved %:", "",
          "| Bank | states | n | approver | α | risk | approved | HIGH\\|approved | breaks a rule\\|approved |",
          "|---|---|---|---|---|---|---|---|---|"] + rows_out + [""]


def main(argv=None):
    lc, lcr = _lam_file()
    lam_self = self_lambdas()
    fns = approvers(lc, lcr, lam_self)
    fns["comm primary"] = fns["comm conformal"]
    data = []
    for model, d in _episodes():
        short = model.split("@")[0].replace("ollama:", "").replace("claude:", "")
        for grid, rs in d.items():
            aged = [r for r in rs if (r.get("age") or 0) > 0 and "none" in r["gates"]]
            for r in aged:
                r["_c"] = _cmds(r)
            if aged:
                data.append((short, grid, aged))
    L = ["# A13 report (stored data only; exploratory)", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}.", "",
         f"cal0 primary λ0.10 = {lc}; cal0 relative λ0.10 = {lcr}.", ""]
    item1(L, data, fns)
    item23(L, data, fns)
    item3_allages(L)
    item4(L)
    LOGS.mkdir(exist_ok=True)
    (LOGS / "a13_report.md").write_text("\n".join(L) + "\n")
    (LOGS / "a13_numbers.json").write_text(json.dumps(NUM, indent=1, default=float))
    log(f"wrote {LOGS / 'a13_report.md'} ({len(L)} lines) and a13_numbers.json")


if __name__ == "__main__":
    main(sys.argv[1:])
