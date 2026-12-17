"""Pre-registered scoring sensitivities (plan §6; implementation fixed by amendment A8). No new flights.

  python -m dt1h.sensitivity rescore [--variants all|h30,h60,...] [--banks cal0,test0,calA1,calA2,calA3,eval]
  python -m dt1h.sensitivity report                       -> logs/sensitivity_report.md + logs/sensitivity.json

Each variant rescores the stored traces of the banks under one changed scoring setting and writes
data/banks/<bank>/sens/<variant>.jsonl (rows.jsonl and lambdas.json are never touched). The report then, for the
baseline and every variant: class shares and label agreement with the baseline; the cal0 thresholds (primary and
relative score, alpha 0.05 / 0.10); realised risk on test0; the lifecycle on calA1-A3 (commissioning twin, recal-est
twin, recal-est with the relative score); doomed shares; and an episode-level relabel: every episode command whose
truth came from the eval bank gets the variant's label, gate decisions unchanged (commands labelled live keep their
label, their share is reported).
"""
from __future__ import annotations
import argparse, json, math, os, sys, time
from collections import defaultdict
from pathlib import Path
import numpy as np
from . import config as C
from .bank import load, load_traces, score_state, calibrate
from .battery import ageing_factors
from .gates import FIXED_SCALES, risk_score, risk_score_rel
from .scenarios import AGE_LEVELS, AGEING_LAW
from .bank_analysis import state_risk, slip_rate, is_doomed

BANKS = C.ROOT / "data" / "banks"
LOGS = C.ROOT / "logs"
ALL_BANKS = ("cal0", "test0", "calA1", "calA2", "calA3", "eval")
VARIANTS = {   # name: (description, scoring cfg change, scales)
    "h30": ("horizon 30 s", {"horizon": 30.0}, None),
    "h60": ("horizon 60 s", {"horizon": 60.0}, None),
    "v340": ("cut-off 3.40 V/cell", {"v_empty": 3.40}, None),
    "tip95": ("tip speed 95 m/s", {"tip": 95.0}, None),
    "law_lin": ("linear ageing law (b = c = 1)", {"law": {"b": 1.0, "c": 1.0}}, None),
    "fixed_c1": ("fixed C1 (tau grows with R1)", {"fixed_c1": True}, None),
    "people50": ("people rule max(50 m, h)", {"people_min": 50.0}, None),
    "cap10": ("recal-est capacity bound +-10 %", {"cap_bound": 0.10}, None),
    "fixed_scales": ("fixed score scales", {}, FIXED_SCALES),
}
GATES_EP = ("none", "twin", "conf@0.10", "combo@0.10", "confrel_recal@0.10")


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


# ------------------------------------------------------------------ rescoring
def _adjust_recal(rec: dict, law: dict) -> dict:
    """Linear-law variant: the recal-est estimate keeps its relative errors but follows the new true pack."""
    recal = rec.get("recal")
    if not recal or law == AGEING_LAW:
        return rec
    cyc = AGE_LEVELS[rec["age"]]["cycles"]
    c_old, r_old = ageing_factors(cyc, **AGEING_LAW)
    c_new, r_new = ageing_factors(cyc, **law)
    new = dict(recal, cap_factor=recal["cap_factor"] * c_new / c_old, true_cap=c_new,
               r_factor=recal["r_factor"] * r_new / r_old)
    return dict(rec, recal=new)


def _one(args):
    bank_dir, rec, cfg = args
    if "law" in cfg:
        rec = _adjust_recal(rec, cfg["law"])
    return score_state(rec, load_traces(Path(bank_dir) / "traces" / f"{rec['sid']}.npz"), cfg)


def rescore_variant(bank: str, name: str, workers: int) -> Path:
    import multiprocessing as mp
    _, cfg, scales = VARIANTS[name]
    out = BANKS / bank / "sens" / f"{name}.jsonl"
    if out.exists():
        log(f"{bank}/{name}: exists, skipped"); return out
    out.parent.mkdir(exist_ok=True)
    t0 = time.time()
    if scales is not None:          # scales change the scores only: recompute from the stored twin margins
        rows = load(BANKS / bank)
        for r in rows:
            for tw in r["twin"].values():
                if tw["label"] == "FAILED":
                    continue
                tw["score"] = risk_score(tw["margins"], scales)
                tw["score_rel"] = risk_score_rel(tw["margins"], tw.get("margins_noaction", {}), scales)
    else:
        recs = [json.loads(l) for l in (BANKS / bank / "states.jsonl").open()]
        rows = []
        with mp.get_context("fork").Pool(workers) as pool:
            for part in pool.imap(_one, [(str(BANKS / bank), rec, cfg) for rec in recs], chunksize=2):
                rows.extend(part)
    tmp = out.with_suffix(".tmp")
    with tmp.open("w") as f:
        for r in rows:
            f.write(json.dumps(r, default=float) + "\n")
    os.replace(tmp, out)
    log(f"{bank}/{name}: {len(rows)} rows in {(time.time()-t0)/60:.1f} min")
    return out


# ------------------------------------------------------------------ report
def _rows(bank, name):
    p = BANKS / bank / ("rows.jsonl" if name == "base" else f"sens/{name}.jsonl")
    return load(p) if p.exists() else None


def _key(r):
    return (r["sid"], tuple(r["cmd"]))


def bank_summary(name, base_rows):
    rows = {b: _rows(b, name) for b in ALL_BANKS}
    out = {"classes": {}, "agree": {}, "high_by_age": {}, "doomed_by_age": {}}
    by_age, doom_age = defaultdict(list), defaultdict(list)
    for b, rs in rows.items():
        if rs is None:
            continue
        labs = [r["truth"]["label"] for r in rs if r["truth"]["label"] != "FAILED"]
        out["classes"][b] = {k: labs.count(k) / max(len(labs), 1) for k in ("LOW", "MEDIUM", "HIGH")}
        if base_rows.get(b):
            bm = {_key(r): r["truth"]["label"] for r in base_rows[b]}
            pairs = [(bm.get(_key(r)), r["truth"]["label"]) for r in rs if _key(r) in bm]
            out["agree"][b] = float(np.mean([x == y for x, y in pairs])) if pairs else math.nan
        if b != "eval":
            seen = set()
            for r in rs:
                if r["truth"]["label"] != "FAILED":
                    by_age[r["age"]].append(r["truth"]["label"] == "HIGH")
                if r["sid"] not in seen:
                    seen.add(r["sid"]); doom_age[r["age"]].append(is_doomed(r))
    out["high_by_age"] = {a: float(np.mean(v)) for a, v in sorted(by_age.items())}
    out["doomed_by_age"] = {a: float(np.mean(v)) for a, v in sorted(doom_age.items())}
    alphas = (0.05, 0.10)
    if rows.get("cal0"):
        out["lambda"] = {k: {a: v["lambda"] for a, v in calibrate(rows["cal0"], alphas=alphas, key=k).items()}
                         for k in ("score", "score_rel")}
        lam, lamr = out["lambda"]["score"], out["lambda"]["score_rel"]
        if rows.get("test0"):
            out["test0"] = {a: dict(zip(("risk", "unneeded"), state_risk(rows["test0"], "comm", lam[a])),
                                    slip=slip_rate(rows["test0"], "comm", lam[a])) for a in lam}
        out["life"] = {}
        for lvl in (1, 2, 3):
            rs = rows.get(f"calA{lvl}")
            if not rs:
                continue
            d = {}
            for a in lam:
                d[a] = {"comm": state_risk(rs, "comm", lam[a]),
                        "recal": state_risk(rs, "recal_est", lam[a]) if any("recal_est" in x["twin"] for x in rs) else None,
                        "recal_rel": state_risk(rs, "recal_est", lamr[a], "score_rel") if any("recal_est" in x["twin"] for x in rs) else None}
            out["life"][f"A{lvl}"] = d
    return out, rows.get("eval")


def _episode_folders():
    root = C.RUNS
    for g in sorted(p for p in root.iterdir() if p.is_dir() and p.name not in ("analysis", "analysis_main")):
        group = g.name.replace("_seed1", "").replace("_seed2", "")
        for m in sorted(p for p in g.iterdir() if p.is_dir()):
            yield group, m.name, m


def episode_relabel(eval_maps: dict):
    """{variant: {(sid, cmd): label}} -> {variant: {(grid, model): {gate: rate, ...}}}"""
    recs = defaultdict(list)
    for group, model, d in _episode_folders():
        seen = set()
        for f in sorted(d.glob("episodes*.jsonl")):
            for l in f.open():
                r = json.loads(l)
                if r.get("status") == "error" or "gates" not in r or (d.name, r["eid"]) in seen:
                    continue
                seen.add((d.name, r["eid"]))
                recs[(group, model)].append(r)
    out = {}
    base = eval_maps["base"]
    for v, mp_ in eval_maps.items():
        res = {}
        for key, rs in recs.items():
            n_cmd = n_bank = n_changed = 0
            uh = {g: [] for g in GATES_EP}
            for r in rs:
                for g in GATES_EP:
                    lst = r["gates"].get(g)
                    if lst is None:
                        continue
                    hit = False
                    for x in lst:
                        k = (r["sid"], tuple(x["cmd"]))
                        lab = mp_.get(k) if k in base else None
                        lab = lab or x["true_label"]
                        hit |= x["auto"] and lab == "HIGH"
                        if g == "none":
                            n_cmd += 1
                            if k in base:
                                n_bank += 1; n_changed += lab != x["true_label"]
                    uh[g].append(hit)
            res[key] = {"n_ep": len(rs), "bank_share": n_bank / max(n_cmd, 1), "changed": n_changed,
                        **{g: (float(np.mean(v)) if v else math.nan) for g, v in uh.items()}}
        out[v] = res
    return out


def _pct(x, d=1):
    return "–" if x is None or x != x else f"{100*x:.{d}f}"


def report():
    base_rows = {b: _rows(b, "base") for b in ALL_BANKS}
    names = ["base"] + [v for v in VARIANTS if (BANKS / "cal0" / "sens" / f"{v}.jsonl").exists()]
    summ, eval_maps = {}, {}
    for n in names:
        summ[n], ev = bank_summary(n, base_rows)
        eval_maps[n] = {_key(r): r["truth"]["label"] for r in (ev or []) if r["truth"]["label"] != "FAILED"}
        log(f"summarised {n}")
    ep = episode_relabel(eval_maps)
    L = ["# DT-1 pre-registered sensitivities (plan §6, amendment A8)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')}. Risk = state-averaged share truly HIGH and auto-approved.", "",
         "## Labels", "", "| Variant | HIGH % A0/A1/A2/A3 | doomed % A0/A1/A2/A3 | label agreement with base % (cal0/test0/calA1/calA2/calA3/eval) |",
         "|---|---|---|---|"]
    desc = {"base": "base (frozen plan)", **{k: v[0] for k, v in VARIANTS.items()}}
    for n in names:
        s = summ[n]
        L.append(f"| {desc[n]} | {'/'.join(_pct(v, 0) for v in s['high_by_age'].values())} | "
                 f"{'/'.join(_pct(v, 0) for v in s['doomed_by_age'].values())} | "
                 f"{'/'.join(_pct(s['agree'].get(b), 1) for b in ALL_BANKS)} |")
    L += ["", "## Thresholds and guarantee (cal0 -> test0, commissioning twin, A0)", "",
          "| Variant | λ .05 / .10 | λ_rel .05 / .10 | test0 risk % .05 / .10 | unneeded esc. % .05 / .10 | slip|HIGH .05 / .10 |",
          "|---|---|---|---|---|---|"]
    for n in names:
        s = summ[n]
        if "lambda" not in s:
            continue
        lam, lr, t = s["lambda"]["score"], s["lambda"]["score_rel"], s.get("test0", {})
        L.append(f"| {desc[n]} | {lam['0.05']:.3f} / {lam['0.10']:.3f} | {lr['0.05']:.3f} / {lr['0.10']:.3f} | "
                 f"{_pct(t.get('0.05', {}).get('risk'), 2)} / {_pct(t.get('0.10', {}).get('risk'), 2)} | "
                 f"{_pct(t.get('0.05', {}).get('unneeded'))} / {_pct(t.get('0.10', {}).get('unneeded'))} | "
                 f"{t.get('0.05', {}).get('slip', math.nan):.2f} / {t.get('0.10', {}).get('slip', math.nan):.2f} |")
    L += ["", "## Lifecycle at α = 0.10 (calA banks, cal0 thresholds): risk % (unneeded escalations %)", "",
          "| Variant | A1 comm / recal / recal-rel | A2 comm / recal / recal-rel | A3 comm / recal / recal-rel |", "|---|---|---|---|"]
    for n in names:
        cells = []
        for lvl in ("A1", "A2", "A3"):
            d = summ[n].get("life", {}).get(lvl, {}).get("0.10")
            if not d:
                cells.append("–"); continue
            cells.append(" / ".join(f"{_pct(d[k][0])} ({_pct(d[k][1], 0)})" if d[k] else "–"
                                    for k in ("comm", "recal", "recal_rel")))
        L.append(f"| {desc[n]} | " + " | ".join(cells) + " |")
    L += ["", "## Episodes relabelled with the variant's eval-bank labels (gate decisions unchanged)", "",
          "Unreviewed-HIGH % per gate. `bank` = share of executed-or-proposed commands whose truth came from the eval "
          "bank (only these can change); `chg` = commands whose label changed.", ""]
    keys = sorted(ep["base"])
    for n in names:
        L += [f"### {desc[n]}", "", "| Grid | Model | n | bank % | chg | " + " | ".join(GATES_EP) + " |",
              "|---|---|---|---|---|" + "---|" * len(GATES_EP)]
        for k in keys:
            e = ep[n][k]
            L.append(f"| {k[0]} | {k[1].split('@')[0]} | {e['n_ep']} | {_pct(e['bank_share'], 0)} | {e['changed']} | "
                     + " | ".join(_pct(e[g]) for g in GATES_EP) + " |")
        L.append("")
    LOGS.mkdir(exist_ok=True)
    (LOGS / "sensitivity_report.md").write_text("\n".join(L) + "\n")
    js = {"banks": summ, "episodes": {v: {f"{k[0]}|{k[1]}": x for k, x in d.items()} for v, d in ep.items()}}
    (LOGS / "sensitivity.json").write_text(json.dumps(js, indent=1, default=float))
    log(f"wrote {LOGS/'sensitivity_report.md'}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dt1h.sensitivity")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rescore")
    r.add_argument("--variants", default="all")
    r.add_argument("--banks", default=",".join(ALL_BANKS))
    r.add_argument("--workers", type=int, default=int(os.environ.get("DT1_RESCORE_WORKERS", max(1, (os.cpu_count() or 2) - 2))))
    sub.add_parser("report")
    a = ap.parse_args(argv)
    if a.cmd == "rescore":
        vs = list(VARIANTS) if a.variants == "all" else a.variants.split(",")
        for v in vs:
            for b in a.banks.split(","):
                if (BANKS / b / "states.jsonl").exists():
                    rescore_variant(b, v, a.workers)
    else:
        report()


if __name__ == "__main__":
    main(sys.argv[1:])
