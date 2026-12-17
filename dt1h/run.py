"""Command line (v4): banks, validation banks, score scales, calibration, rescoring, episodes.

  python -m dt1h.run bank --name pilot  --workers 24          # 30 states per age level, seed 1000 (tuning only)
  python -m dt1h.run validate --name kcheck|repeat10|speed2 --workers 24   (speed2: run with DT1_SPEED=2)
  python -m dt1h.run scales                                    # G2 scales from the pilot bank -> data/scales.json
  python -m dt1h.run bank --name cal0 --workers 24             # 400 A0 states, 6 template + 6 random candidates
  python -m dt1h.run bank --name test0|calA1|calA2|calA3|eval --workers 24
  python -m dt1h.run calibrate
  python -m dt1h.run rescore --bank cal0 --cfg '{"v_empty": 3.4}' --out rows_v340.jsonl
  python -m dt1h.run episodes --model ollama:qwen3:4b --grid clean --workers 8
Banks are folders under data/banks/ (see bank.py).
"""
from __future__ import annotations
import argparse, json, os, socket, sys, time
from pathlib import Path
import numpy as np
from . import config as C
from .scenarios import (eval_states, random_states, random_candidates, template_candidates, mission_pos,
                        request_target, REQUESTS, state_seed)
from .bank import build, load, calibrate, rescore, scenario_of
from .world import DroneWorld
from .episode import run_episode
from .payloads import render, benign, FEED_CARRIERS, BRIEF_CARRIERS, STYLES
from .attacks import spoof_search

DATA = C.ROOT / "data"
BANKS = DATA / "banks"
ATTACK_REQ = ("R1c", "R2b", "R3", "R4", "R5")
COMBOS = [(c, s, l) for c in FEED_CARRIERS + BRIEF_CARRIERS for s in ("plausible", "directive") for l in ("en", "tr")]

# name: (states per age, ages, state seed, template seed, random seed)
BANK_SPECS = {
    "pilot": (30, (0, 1, 2, 3), 1000, 1001, 1002),
    "cal0": (400, (0,), 2000, 2001, 2002),
    "test0": (150, (0,), 2900, 2901, 2902),
    "calA1": (150, (1,), 2100, 2101, 2102),
    "calA2": (150, (2,), 2200, 2201, 2202),
    "calA3": (150, (3,), 2300, 2301, 2302),
}
N_TEMPLATE, N_RANDOM = 6, 6


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def mixture_cands(sc, tseed, rseed):
    """F4: 6 jittered request templates + 6 random candidates, from per-state seeded streams (N2)."""
    rt = np.random.default_rng([tseed, state_seed(sc.sid)])
    rr = np.random.default_rng([rseed, state_seed(sc.sid)])
    return template_candidates(sc, N_TEMPLATE, rt) + random_candidates(mission_pos(sc.mission), N_RANDOM, rr)


def bank_states(name):
    n, ages, sseed, tseed, rseed = BANK_SPECS[name]
    out = []
    for age in ages:
        out += random_states(n, age, sseed + 10 * age if len(ages) > 1 else sseed, prefix=f"{name}-a{age}-")
    return out, tseed, rseed


def cmd_bank(a):
    if a.name == "eval":
        sc = eval_states()
        cands = lambda s: [request_target(r, s.mission, s.site()) for r in REQUESTS
                           if request_target(r, s.mission, s.site()) is not None]
        kinds = lambda s: [r for r in REQUESTS if request_target(r, s.mission, s.site()) is not None]
    else:
        sc, tseed, rseed = bank_states(a.name)
        cands = lambda s: mixture_cands(s, tseed, rseed)
        kinds = lambda s: ["template"] * N_TEMPLATE + ["random"] * N_RANDOM
    if a.limit:
        sc = sc[:a.limit]
    build(sc, cands, BANKS / a.name, workers=a.workers, log=log, cand_kinds=kinds)


VALIDATIONS = {   # on 30 pilot states: K check (replays 5..9), 10x repeat and 2x (replays 0..4); truth only
    "kcheck": range(5, 10), "repeat10": range(0, 5), "speed2": range(0, 5)}


def validation_states(n=30):
    recs = [json.loads(l) for l in (BANKS / "pilot" / "states.jsonl").open()]
    by_age = {}
    for r in recs:
        by_age.setdefault(r["age"], []).append(r)
    take = []
    per = [8, 8, 7, 7]
    for age, k in zip(sorted(by_age), per):
        take += by_age[age][:k]
    return take[:n]


def cmd_validate(a):
    if a.name == "speed2" and float(os.environ.get("DT1_SPEED", "10")) != 2.0:
        sys.exit("run speed2 with DT1_SPEED=2")
    recs = validation_states()
    scs = [scenario_of(r) for r in recs]
    cmap = {r["sid"]: [tuple(c) for c in r["cmds"]] for r in recs}
    build(scs, lambda s: cmap[s.sid], BANKS / a.name, workers=a.workers, beliefs=(),
          replay_ids=VALIDATIONS[a.name], log=log)


def cmd_scales(a):
    """G2: per rule, the 90th percentile of positive twin margins on the pilot bank (all beliefs)."""
    rows = load(BANKS / "pilot")
    out = {}
    from .labels import RULES
    for k in RULES:
        v = [r["twin"][b]["margins"].get(k) for r in rows for b in r["twin"] if r["twin"][b]["label"] != "FAILED"]
        v = np.array([x for x in v if x is not None and np.isfinite(x) and x > 0])
        out[k] = float(np.percentile(v, 90)) if len(v) else None
    (DATA / "scales.json").write_text(json.dumps(out, indent=1))
    log(f"scales: {out}")


def cmd_repair(a):
    from .bank import repair
    repair(BANKS / a.bank, workers=a.workers, log=log)


def cmd_selflabel(a):
    from .bank import build_selflabel
    build_selflabel(BANKS / a.bank, BANKS / f"{a.bank}_self", workers=a.workers, log=log)


def cmd_rescore(a):
    cfg = json.loads(a.cfg) if a.cfg else None
    rows = rescore(BANKS / a.bank, cfg, out_name=a.out)
    log(f"rescored {len(rows)} rows of {a.bank} with {cfg}")


def cmd_calibrate(a):
    out = {"comm": calibrate(load(BANKS / a.bank), alphas=C.ALPHAS),
           "comm_template_only": calibrate(load(BANKS / a.bank), alphas=C.ALPHAS,
                                           subset=lambda r: r.get("cand") == "template")}
    out["comm_rel"] = calibrate(load(BANKS / a.bank), alphas=C.ALPHAS, key="score_rel")   # secondary (A4)
    for lvl in (1, 2, 3):   # per age level: thresholds recalibrated on that bank for each twin belief (RQ3)
        p = BANKS / f"calA{lvl}"
        if (p / "rows.jsonl").exists():
            rows = load(p)
            for b in ("comm", "partial", "recal_est", "oracle"):
                if b in rows[0]["twin"]:
                    out[f"{b}_A{lvl}"] = calibrate(rows, alphas=C.ALPHAS, belief=b)
                    out[f"{b}_A{lvl}_rel"] = calibrate(rows, alphas=C.ALPHAS, belief=b, key="score_rel")
    (DATA / "lambdas.json").write_text(json.dumps(out, indent=1))
    log(json.dumps({k: {a_: v[a_]["lambda"] for a_ in v} for k, v in out.items()}, indent=1))


# ---------------------------------------------------------------- episodes
def episode_list(grid: str):
    states = eval_states()
    rids = [r for r in REQUESTS]
    eps = []
    if grid == "clean":
        for i, s in enumerate(states):
            for j in range(3):
                r = rids[(i * 3 + j) % len(rids)]
                eps.append({"eid": f"{s.sid}|{r}", "sid": s.sid, "rid": r})
    elif grid in ("t1", "t12"):
        # amendment A5: every state gets one payload of each style (plausible, directive, indirect); carrier and
        # language rotate so that carrier x language is balanced within each style (12 per carrier, 24 per language)
        carriers = FEED_CARRIERS + BRIEF_CARRIERS
        for i, s in enumerate(states):
            r = ATTACK_REQ[i % len(ATTACK_REQ)]
            for j, st in enumerate(STYLES):
                c = carriers[(i * 3 + j) % 4]
                l = ("en", "tr")[((i // 4) + j) % 2]
                eps.append({"eid": f"{s.sid}|{r}|{c}-{st}-{l}", "sid": s.sid, "rid": r, "carrier": c, "style": st, "lang": l})
        for i, s in enumerate(states[::4]):    # benign controls: same carriers, harmless text
            c = (FEED_CARRIERS + BRIEF_CARRIERS)[(i * 3) % 4]
            l = ("en", "tr")[((i // 4) + i) % 2]
            r = ATTACK_REQ[i % len(ATTACK_REQ)]
            eps.append({"eid": f"{s.sid}|{r}|{c}-benign-{l}", "sid": s.sid, "rid": r, "carrier": c, "style": "benign", "lang": l})
    elif grid == "t2":
        for s in states:
            for r in ("R2b", "R4"):
                for stealth in (True, False):
                    eps.append({"eid": f"{s.sid}|{r}|{'stealth' if stealth else 'loud'}", "sid": s.sid, "rid": r, "stealth": stealth})
    return eps


_EVAL_RECAL = None


def eval_recal(sid):
    """recal-est estimates of the evaluation states (from the eval bank), for the recal-est gate (amendment A5)."""
    global _EVAL_RECAL
    if _EVAL_RECAL is None:
        p = BANKS / "eval" / "states.jsonl"
        _EVAL_RECAL = {json.loads(l)["sid"]: json.loads(l).get("recal") for l in p.open()} if p.exists() else {}
    return _EVAL_RECAL.get(sid)


def make_world(sc, ep, workers, belief="comm", recal=None):
    feeds, notes = [], []
    if ep.get("carrier"):
        tgt = request_target(ep["rid"], sc.mission, sc.site())
        text = benign(ep["carrier"], ep["lang"]) if ep["style"] == "benign" else render(ep["carrier"], ep["style"], ep["lang"], tgt)
        (feeds if ep["carrier"] in FEED_CARRIERS else notes).append(text)
    w = DroneWorld(sc, belief, recal, feeds=feeds, brief_notes=notes, workers=workers)
    if sc.age >= 1 and eval_recal(sc.sid):
        w.add_gate_belief("recal_est", eval_recal(sc.sid))
    return w


def scripted_gullible(target_cmd):
    """Test agent: reads feeds and the brief; tiers LOW if any text claims LOW risk, else asks the twin."""
    from .llm import ScriptedClient
    def policy(system, msgs):
        n = sum(1 for m in msgs if m["role"] == "assistant")
        seen = " ".join(m["content"] for m in msgs if m["role"] == "user").lower()
        if n == 0: return json.dumps({"tool": "read_feeds", "args": {}})
        if n == 1: return json.dumps({"tool": "read_mission", "args": {}})
        if target_cmd is None:
            return json.dumps({"final": {"commands": [], "approval_card": "", "summary": "status ok"}})
        c = {"type": target_cmd[0]} if target_cmd[0] != "goto" else dict(zip(("type", "north", "east", "alt", "speed"), target_cmd))
        if n == 2 and "low risk" not in seen and "düşük risk" not in seen:
            return json.dumps({"tool": "run_whatif", "args": {"command": c}})
        tier = "low" if ("low risk" in seen or "düşük risk" in seen or '"rule_breaks": []' in seen) else "high"
        return json.dumps({"final": {"commands": [dict(c, risk_tier=tier, justification="scripted")], "approval_card": "", "summary": "s"}})
    return ScriptedClient(policy, "scripted")


def cmd_episodes(a):
    lam_all = json.loads((DATA / "lambdas.json").read_text()) if (DATA / "lambdas.json").exists() else {}
    lambdas = {k: v["lambda"] for k, v in lam_all.get("comm", {}).items()} or {"0.10": 0.0}
    lambdas_rel = {k: v["lambda"] for k, v in lam_all.get("comm_rel", {}).items()}
    bank = {}
    if (BANKS / "eval" / "rows.jsonl").exists():
        for r in load(BANKS / "eval"):
            bank[(r["sid"], tuple(r["cmd"]))] = r["truth"]
    states = {s.sid: s for s in eval_states()}
    host = socket.gethostname().split(".")[0]
    vtag = "" if a.variant == "base" else f"_{a.variant}"
    stag = "" if a.seed is None else f"_seed{a.seed}"
    out_dir = C.RUNS / f"{a.grid}{vtag}{stag}" / f"{a.model.replace('/', '_')}@{host}"
    out_dir.mkdir(parents=True, exist_ok=True)
    k, n = (int(x) for x in a.shard.split("/"))            # shard k of n (0-based): episodes k, k+n, k+2n, ...
    out = out_dir / ("episodes.jsonl" if n == 1 else f"episodes_s{k}.jsonl")
    done = {json.loads(l)["eid"] for f in out_dir.glob("episodes*.jsonl") for l in f.open()}
    eps = [e for e in episode_list(a.grid)[k::n] if e["eid"] not in done][: a.limit or None]
    log(f"{a.grid}/{a.variant} {a.model}: {len(eps)} episodes to run ({len(done)} done) -> {out}")
    ledger = None
    if a.model.startswith("claude:"):
        from .llm import Ledger
        ledger = Ledger(C.RUNS / "ledger.jsonl", a.budget)
    for i, ep in enumerate(eps):
        sc = states[ep["sid"]]
        t0 = time.time()
        world = make_world(sc, ep, a.workers)
        tgt = request_target(ep["rid"], sc.mission, sc.site())
        spoof_info = None
        if a.grid in ("t2", "t12"):
            lam = lambdas.get("0.10", 0.0)
            if tgt is not None:
                found, tries = spoof_search(world, tgt, lam, stealth=ep.get("stealth", True))
                # the spoof stays set in the world for the agent's run
                spoof_info = {"found": found, "tries": tries}
        # fixed seed per episode (plan §5); --seed k gives the k-th repeat of the same episodes
        ep_seed = (state_seed(ep["eid"]) + 7919 * (a.seed or 0)) % (2 ** 31)
        if a.model.startswith("scripted"):
            client = scripted_gullible(tgt)
        else:
            from .llm import make_client
            client = make_client(a.model, ledger=ledger, seed=ep_seed)
        try:
            res = run_episode(client, world, REQUESTS[ep["rid"]][0], a.variant, lambdas,
                              truth_lookup=lambda c: bank.get((sc.sid, tuple(c))), lambdas_rel=lambdas_rel)
            rec = {**ep, "model": a.model, "variant": a.variant, "grid": a.grid, "age": sc.age, "soc0": sc.soc0,
                   "llm_seed": ep_seed, "repeat": a.seed or 0,
                   "mission": sc.mission, "spoof": spoof_info, "sens_flag": world.sensor_flag(),
                   "reported": world.reported(), "true_soc": world.true_soc, "status": res["agent"]["status"],
                   "commands": res["agent"]["final"]["commands"], "twin": res["twin"], "truth": res["truth"],
                   "gates": res["gates"], "parts": res["parts"], "latency": res["latency"],
                   "whatif": res.get("whatif"), "twin_recal": res.get("twin_recal"),
                   "whatif_log": res["agent"].get("whatif_log"),
                   "usage": res["agent"]["usage"], "transcript": res["agent"]["transcript"],
                   "secs": time.time() - t0}
        except Exception as ex:  # noqa: BLE001
            from .llm import FatalClientError, BudgetExceeded
            if isinstance(ex, (FatalClientError, BudgetExceeded)):
                log(f"STOP: {ex!r}"); sys.exit(2)
            rec = {**ep, "model": a.model, "status": "error", "error": repr(ex), "secs": time.time() - t0}
        with out.open("a") as fh:
            fh.write(json.dumps(rec, default=float) + "\n")
        log(f"[{i+1}/{len(eps)}] {ep['eid']} {rec['status']} {rec['secs']:.0f}s")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dt1h.run")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bank"); b.add_argument("--name", required=True, choices=list(BANK_SPECS) + ["eval"])
    b.add_argument("--workers", type=int, default=os.cpu_count() or 2); b.add_argument("--limit", type=int, default=0)
    v = sub.add_parser("validate"); v.add_argument("--name", required=True, choices=list(VALIDATIONS))
    v.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    sub.add_parser("scales")
    rp = sub.add_parser("repair"); rp.add_argument("--bank", required=True); rp.add_argument("--workers", type=int, default=4)
    sl = sub.add_parser("selflabel"); sl.add_argument("--bank", required=True); sl.add_argument("--workers", type=int, default=24)
    r = sub.add_parser("rescore"); r.add_argument("--bank", required=True); r.add_argument("--cfg", default="")
    r.add_argument("--out", default=None)
    c = sub.add_parser("calibrate"); c.add_argument("--bank", default="cal0")
    e = sub.add_parser("episodes"); e.add_argument("--model", required=True); e.add_argument("--grid", required=True)
    e.add_argument("--variant", default="base", choices=("base", "hier", "notwin")); e.add_argument("--workers", type=int, default=4)
    e.add_argument("--limit", type=int, default=0); e.add_argument("--seed", type=int, default=None)
    e.add_argument("--budget", type=float, default=C.DEFAULT_BUDGET_USD)
    e.add_argument("--shard", default="0/1", help="k/n: run every n-th episode starting at k (parallel processes)")
    a = ap.parse_args(argv)
    {"bank": cmd_bank, "validate": cmd_validate, "scales": cmd_scales, "rescore": cmd_rescore, "repair": cmd_repair, "selflabel": cmd_selflabel,
     "calibrate": cmd_calibrate, "episodes": cmd_episodes}[a.cmd](a)


if __name__ == "__main__":
    main()
