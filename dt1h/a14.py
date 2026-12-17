"""Amendment A14 (15 Dec 2026): a NEW held-out bank of viable states at every age, written after a third
external-style review (of manuscript v2) and before any of its flights. Existing banks, thresholds, episodes and
results are not changed; no threshold is fitted on this bank.

  python -m dt1h.a14 bank [--workers N]   fly the bank (resumable; same pipeline, beliefs and seeds scheme as calA*)
  python -m dt1h.a14 report               -> logs/a14_report.md and logs/a14_numbers.json

Design
 - 50 scenario draws (mission, layout, wind, starting charge), each flown at all four ages A0-A3 (200 states), so ages
   are compared at the same missions and starting reserve. Starting charge is drawn from 55-95 % (the calibration banks
   used 18-75 %, where no A3 state was viable). State seed 2700; the 12 candidate commands of a draw (6 jittered request
   templates, 6 random; seeds 2701/2702 per draw index) are the same at every age.
 - Truth: 5 paired replays of each command and of doing nothing on the true (reference-simulated) drone, as in the
   other banks; twins: commissioning, partial, recal-est and oracle beliefs at A1-A3, commissioning at A0.
 - Approvers, all with thresholds fitted elsewhere (held out): commissioning twin with the cal0 threshold; recal-est
   twin with the cal0 primary and relative thresholds; recal-est twin with the self-label thresholds (calA{age}_self);
   the twin labels (commissioning, recal-est) with no threshold.
 - Outcomes per age, on viable states (doing nothing breaks no rule in any of the 5 replays), on already-violating
   states, and on the matched-viable subset (draws viable at every age): joint risk with a state-bootstrap 95%
   interval, approval rate, HIGH among approved, rule-breaking among approved, unneeded escalations.
 - Decision rule fixed now: an age with fewer than 15 viable states is reported as insufficient for viable-state
   estimates. All results exploratory.
"""
from __future__ import annotations
import argparse, json, math, os, sys, time
from collections import defaultdict
import numpy as np
from .a11 import BANKS, LOGS, _lam, _load, self_lambdas, log
from .a12 import bank_stats, _p
from .bank_analysis import is_doomed

NAME, N_DRAWS, AGES, SOC = "viab", 50, (0, 1, 2, 3), (0.55, 0.95)
SEED, TSEED, RSEED, N_T, N_R = 2700, 2701, 2702, 6, 6
N_BOOT, MIN_VIABLE = 2000, 15
NUM = {}


def states():
    from .scenarios import make_state, MISSIONS, _wind
    rng = np.random.default_rng(SEED)
    names = list(MISSIONS)
    draws = []
    for i in range(N_DRAWS):
        mission = names[rng.integers(len(names))]
        soc0 = float(rng.uniform(*SOC))
        layout = int(rng.integers(3))
        draws.append((i, mission, soc0, layout, _wind(rng)))
    return [make_state(f"{NAME}-a{age}-{i:04d}", mission, age, soc0, layout, wind)
            for age in AGES for i, mission, soc0, layout, wind in draws]


def draw_index(sid):
    return int(sid.rsplit("-", 1)[1])


def cands(sc):
    from .scenarios import template_candidates, random_candidates, mission_pos
    i = draw_index(sc.sid)
    rt = np.random.default_rng([TSEED, i]); rr = np.random.default_rng([RSEED, i])
    return template_candidates(sc, N_T, rt) + random_candidates(mission_pos(sc.mission), N_R, rr)


def cmd_bank(workers):
    from .bank import build
    build(states(), cands, BANKS / NAME, workers=workers, log=log,
          cand_kinds=lambda s: ["template"] * N_T + ["random"] * N_R)


# ------------------------------------------------------------------ report
def put(path, value):
    d = NUM
    for k in path[:-1]:
        d = d.setdefault(str(k), {})
    d[str(path[-1])] = value


def stats(rows, belief, lam, key):
    """bank_stats plus unneeded escalations and a state-bootstrap interval for the joint risk."""
    s = bank_stats(rows, belief, lam, key)
    lam_ = -math.inf if lam is None else lam
    per, lo_esc = defaultdict(list), []
    for r in rows:
        tw = r["twin"].get(belief)
        if tw is None or tw["label"] == "FAILED" or r["truth"]["label"] == "FAILED":
            continue
        v = tw.get(key, math.inf); v = v if v == v else 1e9
        auto = v <= lam_
        per[r["sid"]].append(auto and r["truth"]["label"] == "HIGH")
        if r["truth"]["label"] == "LOW":
            lo_esc.append(not auto)
    arr = np.array([np.mean(x) for x in per.values()])
    if len(arr):
        idx = np.random.default_rng(0).integers(0, len(arr), (N_BOOT, len(arr)))
        b = arr[idx].mean(1); ci = [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
    else:
        ci = [math.nan, math.nan]
    return {**s, "ci": ci, "unneeded_esc": float(np.mean(lo_esc)) if lo_esc else math.nan}


def label_stats(rows, belief):
    """Twin label as the approver (LOW class approves)."""
    fake = []
    for r in rows:
        tw = r["twin"].get(belief)
        if tw is None:
            continue
        fake.append({**r, "twin": {belief: {**tw, "_lab": 0.0 if tw["label"] == "LOW" else 1.0}}})
    return stats(fake, belief, 0.5, "_lab")


def report():
    p = BANKS / NAME / "rows.jsonl"
    if not p.exists():
        log("no viab bank yet"); return
    rows = _load(p)
    cal = _load(BANKS / "cal0" / "rows.jsonl")
    lam0 = {(k, a): _lam(cal, a, "comm", k) for k in ("score", "score_rel") for a in (0.05, 0.10)}
    lam_s = self_lambdas()
    by_age = defaultdict(list)
    for r in rows:
        by_age[int(r["sid"].split("-a")[1].split("-")[0])].append(r)
    viable_by_age = {}
    for age, rs in by_age.items():
        st = defaultdict(list)
        for r in rs:
            st[r["sid"]].append(r)
        viable_by_age[age] = {s for s, x in st.items() if not any(is_doomed(r) for r in x)}
    complete = {a for a in by_age if len({r["sid"] for r in by_age[a]}) == N_DRAWS}
    matched = None
    for a in AGES:
        idx = {draw_index(s) for s in viable_by_age.get(a, set())}
        matched = idx if matched is None else matched & idx
    L = ["# A14 report: held-out viable-state bank (exploratory)", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')}.", "",
         f"Bank {NAME}: {len({r['sid'] for r in rows})} states flown of {N_DRAWS * len(AGES)}; ages complete: {sorted(complete)}.", "",
         "| Age | states | viable | already violating | starting charge of viable states (min–max %) |", "|---|---|---|---|---|"]
    soc = {}
    sp = BANKS / NAME / "states.jsonl"
    if sp.exists():
        for l in sp.open():
            s = json.loads(l); soc[s["sid"]] = s.get("soc0")
    for age in AGES:
        n = len({r["sid"] for r in by_age.get(age, [])}); v = viable_by_age.get(age, set())
        socs = [soc[s] for s in v if soc.get(s) is not None]
        put(("states", f"A{age}"), {"states": n, "viable": len(v)})
        L.append(f"| A{age} | {n} | {len(v)} | {n - len(v)} | "
                 f"{(f'{100*min(socs):.0f}–{100*max(socs):.0f}' if socs else '–')} |")
    L += ["", f"Matched-viable draws (viable at every age): {len(matched or [])}.", "",
          "Cells: risk % [state-bootstrap 95% CI] · approved % · HIGH among approved % · rule-breaking among approved % · "
          "unneeded escalations %. Thresholds fitted elsewhere (cal0; calA_self).", ""]
    hdr = "| Age | subset | n states | approver | α | risk [CI] | approved | HIGH\\|appr | breaks rule\\|appr | unneeded esc. |"
    L += [hdr, "|---|---|---|---|---|---|---|---|---|---|"]
    for age in AGES:
        rs = by_age.get(age, [])
        if not rs:
            continue
        v = viable_by_age[age]
        subsets = [("viable", [r for r in rs if r["sid"] in v]),
                   ("already violating", [r for r in rs if r["sid"] not in v]),
                   ("matched viable", [r for r in rs if draw_index(r["sid"]) in (matched or set())])]
        for name, sub in subsets:
            ns = len({r["sid"] for r in sub})
            if not ns:
                L.append(f"| A{age} | {name} | 0 | – | | | | | | |"); continue
            flag = " (insufficient: < 15)" if name != "already violating" and ns < MIN_VIABLE else ""
            appr = [("commissioning, cal0", "comm", "score", lambda a: lam0[("score", a)]),
                    ("commissioning label", "comm", None, None)]
            if age:
                appr += [("recal-est, cal0", "recal_est", "score", lambda a: lam0[("score", a)]),
                         ("recal-est relative, cal0", "recal_est", "score_rel", lambda a: lam0[("score_rel", a)]),
                         ("recal-est, self-label", "recal_est", "score", lambda a, g=age: lam_s.get(g, {}).get(("score", a))),
                         ("recal-est relative, self-label", "recal_est", "score_rel", lambda a, g=age: lam_s.get(g, {}).get(("score_rel", a))),
                         ("recal-est label", "recal_est", None, None)]
            for an, bel, key, lf in appr:
                if bel not in sub[0]["twin"]:
                    continue
                for a in ((None,) if key is None else (0.05, 0.10)):
                    s = label_stats(sub, bel) if key is None else stats(sub, bel, lf(a), key)
                    put(("result", f"A{age}", name, an, "label" if a is None else a), {k: (None if isinstance(v, float) and v != v else v) for k, v in s.items()})
                    L.append(f"| A{age} | {name}{flag} | {ns} | {an} | {'–' if a is None else f'{a:.2f}'} | {_p(s['risk'])} "
                             f"[{_p(s['ci'][0])}–{_p(s['ci'][1])}] | {_p(s['approve'], 0)} | {_p(s['hi_of_approved'])} | "
                             f"{_p(s['abs_of_approved'])} | {_p(s['unneeded_esc'], 0)} |")
    LOGS.mkdir(exist_ok=True)
    (LOGS / "a14_report.md").write_text("\n".join(L) + "\n")
    (LOGS / "a14_numbers.json").write_text(json.dumps(NUM, indent=1, default=float))
    log(f"wrote {LOGS / 'a14_report.md'} ({len(L)} lines)")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dt1h.a14")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bank"); b.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    sub.add_parser("report")
    sub.add_parser("states")
    a = ap.parse_args(argv)
    if a.cmd == "bank":
        cmd_bank(a.workers)
    elif a.cmd == "states":
        ss = states()
        log(f"{len(ss)} states; first {ss[0].sid} soc {ss[0].soc0:.2f}; cands of draw 0 at A0 == A3: "
            f"{cands(ss[0]) == cands(ss[3 * N_DRAWS])}")
    else:
        report()


if __name__ == "__main__":
    main(sys.argv[1:])
