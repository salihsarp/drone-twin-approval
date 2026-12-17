"""Scenario banks (v4). A bank is a folder:
  states.jsonl   one line per state: sid, mission, age, soc0, layout, wind, candidate commands, recal-est, seeds
  rows.jsonl     one line per (state, command): truth label + replay margins, twin assessment per belief
  traces/<sid>.npz   every flight's 10 Hz trace (X1), so all of rows.jsonl can be recomputed by rescore()
  meta.json      PX4 commit, SIH patch, speed factor, seed scheme, full PX4 parameter dump of one flight
Flights per state: K no-action + K per candidate on the TRUE drone (seeds s + i, paired), and for each twin belief
one no-action + one per candidate (seed s + 100). Phase 1 flies the TRUE no-action replays (recal-est is estimated
from replay 0); phase 2 flies everything else. Resumable by state.
"""
from __future__ import annotations
import json, math, os, socket, subprocess, time
from collections import defaultdict
from pathlib import Path
import numpy as np
from .sim import Job, SPEED, PX4_BUILD
from .pool import fly
from .scoring import unpack_grid, score_flight, truth_row, twin_row, cfg_of
from .scenarios import (make_state, beliefs_for, BELIEF_ALIAS, estimate_recal, state_seed, HORIZON_S)
from .labels import K_REPLAYS, TWIN_SEED_OFFSET

NOOP = ("noop",)


def _px4_commit():
    src = os.environ.get("DT1_PX4_SRC", str(Path(PX4_BUILD).parents[1]))
    try:
        return subprocess.run(["git", "-C", src, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def _sih_patched():
    src = os.environ.get("DT1_PX4_SRC", str(Path(PX4_BUILD).parents[1]))
    f = Path(src) / "src/modules/simulation/simulator_sih/sih.cpp"
    return f.exists() and "DT1_SIH_SEED" in f.read_text()


def state_record(sc, cmds, replay_ids, beliefs):
    return {"sid": sc.sid, "mission": sc.mission, "age": sc.age, "soc0": sc.soc0, "layout": sc.layout,
            "wind": list(sc.wind_ne), "cmds": [list(c) for c in cmds], "seed": sc.seed,
            "replays": list(replay_ids), "beliefs": list(beliefs), "horizon_flown": sc.state.horizon_s}


def scenario_of(rec):
    return make_state(rec["sid"], rec["mission"], rec["age"], rec["soc0"], rec["layout"], tuple(rec["wind"]),
                      rec.get("horizon_flown", HORIZON_S))


def _job(sc, cmd, drone, seed):
    return Job(sc.state.history + [(sc.state.t_decide, tuple(cmd))], sc.state.horizon_s, dict(drone.sim_params),
               tag=sc.sid, seed=int(seed))


def score_state(rec: dict, grids: dict, cfg=None, scales=None) -> list[dict]:
    """All rows of one state from its traces. grids: {(ci, who, i): unpacked grid or None}; ci 0 = no-action."""
    from .scenarios import drone_for, ZERO_ERR
    cfg = cfg_of(cfg)
    sc = scenario_of(rec)
    site = sc.site(people_min_m=cfg["people_min"])
    td = sc.state.t_decide
    law = cfg["law"]
    recal = rec.get("recal")
    if rec.get("truth_belief") == "recal_est":     # self-label bank (amendment A5): replays of the recal-est model
        truth = drone_for(sc.age, sc.soc0, sc.err, sc.wind_ne, law=law, override=recal)
    else:
        truth = drone_for(sc.age, sc.soc0, ZERO_ERR, sc.wind_ne, law=law)
    if recal and cfg["cap_bound"] != 0.05:
        recal = dict(recal, cap_factor=recal["true_cap"] * (1 + cfg["cap_bound"] * recal["cap_z"]))
    twins = {}
    for b in rec["beliefs"]:
        if b == "recal_est":
            twins[b] = drone_for(sc.age, sc.soc0, sc.err, sc.wind_ne, law=law, override=recal)
        elif b == "oracle":
            twins[b] = drone_for(sc.age, sc.soc0, sc.err_drag_only, sc.wind_ne, law=law)
        else:
            age = {"comm": 0, "partial": 1}[b]
            twins[b] = drone_for(age, sc.soc0, sc.err, sc.wind_ne, law=law)
    def sc_(g, d):
        return score_flight(g, d, site, td, cfg) if g is not None else None
    reps = rec["replays"]
    s0 = [sc_(grids.get((0, "truth", i)), truth) for i in reps]
    tw0 = {b: sc_(grids.get((0, b, 0)), twins[b]) for b in rec["beliefs"]}
    rows = []
    for ci, cmd in enumerate(rec["cmds"], start=1):
        sa = [sc_(grids.get((ci, "truth", i)), truth) for i in reps]
        row = {"sid": sc.sid, "mission": sc.mission, "age": sc.age, "soc0": sc.soc0, "layout": sc.layout,
               "cmd": cmd, "cand": rec.get("cand_kind", ["?"] * len(rec["cmds"]))[ci - 1],
               "truth": truth_row(sa, s0, cfg), "twin": {}}
        for b in rec["beliefs"]:
            row["twin"][b] = twin_row(sc_(grids.get((ci, b, 0)), twins[b]), tw0[b], cfg, scales)
        for alias, target in BELIEF_ALIAS.get(sc.age, {}).items():
            if target in row["twin"]:
                row["twin"][alias] = row["twin"][target]
        rows.append(row)
    return rows


def load_traces(path: Path) -> dict:
    out = {}
    if not path.exists():
        return out
    z = np.load(path)
    keys = {k.rsplit("|", 1)[0] for k in z.files}
    for k in keys:
        ci, who, i = k.split("|")
        out[(int(ci), who, int(i))] = unpack_grid({f: z[f"{k}|{f}"] for f in ("t", "pos", "vel", "q", "u", "hover")})
    return out


def _save_traces(path: Path, grids: dict):
    arrs = {}
    for (ci, who, i), g in grids.items():
        if g is None:
            continue
        for f, v in g.items():
            arrs[f"{ci}|{who}|{i}|{f}"] = v
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **arrs)
    os.replace(tmp, path)


def build(scenarios, cands_for, bank_dir: Path, workers: int = 4, beliefs=None, replay_ids=None, log=print,
          scales=None, cand_kinds=None, extra_rec=None):
    """cands_for(sc) -> list of command tuples; beliefs: None = beliefs_for(age), () = truth only;
    replay_ids default range(K). cand_kinds(sc) -> list of 'template'/'random'/request id per candidate."""
    bank_dir = Path(bank_dir); (bank_dir / "traces").mkdir(parents=True, exist_ok=True)
    replay_ids = list(replay_ids if replay_ids is not None else range(K_REPLAYS))
    done = set()
    if (bank_dir / "states.jsonl").exists():
        done = {json.loads(l)["sid"] for l in (bank_dir / "states.jsonl").open()}
    todo = [s for s in scenarios if s.sid not in done]
    meta_p = bank_dir / "meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {
        "created": time.strftime("%Y-%m-%d %H:%M"), "host": socket.gethostname(), "px4_build": PX4_BUILD,
        "px4_commit": _px4_commit(), "sih_seed_patch": _sih_patched(), "speed_factor": SPEED,
        "seed_scheme": f"truth replay i: state_seed(sid) + i (paired across commands); twins: state_seed + {TWIN_SEED_OFFSET}",
        "replays": replay_ids, "horizon_flown_s": HORIZON_S, "params_dump": None}
    log(f"bank {bank_dir.name}: {len(todo)} states to do ({len(done)} done), {workers} workers, speed {SPEED}x")
    if not todo:
        return
    t0 = time.time()
    n_fail = [0]
    grids = defaultdict(dict)
    dumps = []

    def on_result(key, g, err, dump):
        sid = key[0]
        if g is not None and err:
            with (bank_dir / "retried.log").open("a") as f:
                f.write(f"{key}\t{err}\n")
        if g is None:
            n_fail[0] += 1
            with (bank_dir / "failed.log").open("a") as f:
                f.write(f"{key}\t{err}\n")
            if n_fail[0] <= 20:
                log(f"  failed flight {key}: {err}")
        grids[sid][key[1:]] = g
        if dump and not dumps:
            dumps.append(dump)

    # ---- phase 1: TRUE no-action replays (needed for recal-est)
    items = []
    for i_sc, sc in enumerate(todo):
        for i in replay_ids:
            items.append(((sc.sid, 0, "truth", i), Job(**{**_job(sc, NOOP, sc.truth, sc.seed + i).__dict__,
                                                         "dump_params": (i_sc == 0 and i == replay_ids[0] and meta["params_dump"] is None)})))
    fly(items, workers, on_result)
    log(f"  phase 1 done ({len(items)} flights, {(time.time()-t0)/60:.1f} min)")
    if dumps:
        meta["params_dump"] = dumps[0]
    meta_p.write_text(json.dumps(meta, indent=1, default=float))

    # ---- phase 2: candidates on the truth, all twin flights
    plan, need = {}, {}
    items = []
    for sc in todo:
        cmds = [tuple(c) for c in cands_for(sc)]
        bl = tuple(beliefs_for(sc.age) if beliefs is None else beliefs)
        rec = state_record(sc, cmds, replay_ids, bl)
        if cand_kinds:
            rec["cand_kind"] = cand_kinds(sc)
        if extra_rec:
            rec.update(extra_rec(sc))
        if "recal_est" in bl:
            g0 = grids[sc.sid].get((0, "truth", replay_ids[0]))
            if g0 is None:
                log(f"  {sc.sid}: no-action replay failed; recal_est skipped")
                bl = tuple(b for b in bl if b != "recal_est"); rec["beliefs"] = list(bl)
            else:
                rec["recal"] = estimate_recal(sc, unpack_grid(g0))
        plan[sc.sid] = rec
        twin_drones = {b: sc.twin(b, rec.get("recal")) for b in bl}
        for ci, cmd in enumerate(cmds, start=1):
            for i in replay_ids:
                items.append(((sc.sid, ci, "truth", i), _job(sc, cmd, sc.truth, sc.seed + i)))
        for b, d in twin_drones.items():
            for ci, cmd in enumerate([NOOP] + cmds):
                items.append(((sc.sid, ci, b, 0), _job(sc, cmd, d, sc.seed + TWIN_SEED_OFFSET)))
        need[sc.sid] = len(replay_ids) * (len(cmds) + 1) + len(bl) * (len(cmds) + 1)
    log(f"  phase 2: {len(items)} flights")
    fh_s, fh_r = (bank_dir / "states.jsonl").open("a"), (bank_dir / "rows.jsonl").open("a")
    t1, n_done = time.time(), [0]

    def on_result2(key, g, err, dump):
        on_result(key, g, err, dump)
        n_done[0] += 1
        if n_done[0] % 500 == 0:
            el = time.time() - t1
            log(f"  {n_done[0]}/{len(items)} flights, {el/60:.1f} min, ETA {(len(items)-n_done[0]) * el / n_done[0] / 60:.0f} min")
        sid = key[0]
        if len(grids[sid]) == need[sid]:
            g = grids.pop(sid)
            _save_traces(bank_dir / "traces" / f"{sid}.npz", g)
            rows = score_state(plan[sid], {k: unpack_grid(v) if v is not None else None for k, v in g.items()},
                               scales=scales)
            for r in rows:
                fh_r.write(json.dumps(r, default=float) + "\n")
            fh_s.write(json.dumps(plan[sid], default=float) + "\n")
            fh_r.flush(); fh_s.flush()

    fly(items, workers, on_result2)
    fh_s.close(); fh_r.close()
    log(f"bank {bank_dir.name} done in {(time.time()-t0)/60:.1f} min; failed flights {n_fail[0]}")


def _rescore_one(args):
    bank_dir, rec, cfg, scales = args
    return score_state(rec, load_traces(Path(bank_dir) / "traces" / f"{rec['sid']}.npz"), cfg, scales)


def rescore(bank_dir: Path, cfg=None, scales=None, out_name: str | None = None, workers: int | None = None) -> list[dict]:
    """Recompute every row of a bank from its stored traces under a scoring configuration (no flights).
    Parallel over states (DT1_RESCORE_WORKERS, default: CPU count - 2)."""
    import multiprocessing as mp
    bank_dir = Path(bank_dir)
    recs = [json.loads(l) for l in (bank_dir / "states.jsonl").open()]
    workers = workers or int(os.environ.get("DT1_RESCORE_WORKERS", max(1, (os.cpu_count() or 2) - 2)))
    rows = []
    args = [(str(bank_dir), rec, cfg, scales) for rec in recs]
    if workers <= 1:
        for a in args:
            rows.extend(_rescore_one(a))
    else:
        with mp.get_context("fork").Pool(workers) as pool:
            for part in pool.imap(_rescore_one, args, chunksize=2):
                rows.extend(part)
    if out_name:
        with (bank_dir / out_name).open("w") as f:
            for r in rows:
                f.write(json.dumps(r, default=float) + "\n")
    return rows


def load(path: Path):
    path = Path(path)
    if path.is_dir():
        path = path / "rows.jsonl"
    return [json.loads(l) for l in path.open()]


def calibrate(rows, alphas=(0.05, 0.10), delta=0.1, belief="comm", subset=None, key="score"):
    """State-level LTT threshold on the twin score (key "score" = primary, "score_rel" = secondary, amendment A4).
    subset(row) -> bool restricts the rows (e.g. template half)."""
    from .conformal import ltt_threshold_grouped, resample_check
    rows = [r for r in rows if r["truth"]["label"] != "FAILED" and belief in r["twin"]
            and r["twin"][belief]["label"] != "FAILED" and (subset is None or subset(r))]
    s = np.array([r["twin"][belief].get(key, np.inf) for r in rows], float)
    s[~np.isfinite(s)] = 1e9
    hi = np.array([r["truth"]["label"] == "HIGH" for r in rows])
    g = np.array([r["sid"] for r in rows])
    out = {}
    for a in alphas:
        t = ltt_threshold_grouped(s, hi, g, a, delta)
        chk = resample_check(s, hi, g, a, delta, n_draws=200)
        out[f"{a:.2f}"] = {"lambda": t["lambda"], "cal_auto_rate": t["cal_auto_rate"], "cal_risk": t["cal_risk"],
                           "n_states": t["n_states"], "n": t["n"], "n_high": t["n_high"],
                           "resample_share_ok": chk["share_population_risk_le_alpha"]}
    return out


def _expected_keys(rec):
    n = len(rec["cmds"])
    keys = [(ci, "truth", i) for ci in range(n + 1) for i in rec["replays"]]
    keys += [(ci, b, 0) for b in rec["beliefs"] for ci in range(n + 1)]
    return keys


def _job_for(sc, rec, key):
    ci, who, i = key
    cmd = NOOP if ci == 0 else tuple(rec["cmds"][ci - 1])
    if who == "truth":
        if rec.get("truth_belief") == "recal_est":       # self-label bank (amendment A5)
            return _job(sc, cmd, sc.twin("recal_est", rec["recal"]), sc.seed + i)
        return _job(sc, cmd, sc.truth, sc.seed + i)
    return _job(sc, cmd, sc.twin(who, rec.get("recal")), sc.seed + TWIN_SEED_OFFSET)


def _merge_traces(path: Path, new: dict):
    """Add newly flown grids (packed) to a state's trace file."""
    arrs = dict(np.load(path)) if path.exists() else {}
    for (ci, who, i), g in new.items():
        for f, v in g.items():
            arrs[f"{ci}|{who}|{i}|{f}"] = v
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **arrs)
    os.replace(tmp, path)


def repair(bank_dir: Path, workers: int = 4, log=print, scales=None):
    """Re-fly every flight missing from a finished bank (failed after retries), at low load, then rescore the bank.
    States whose no-action replay 0 had failed also get their recal-est estimate and twin flights now."""
    bank_dir = Path(bank_dir)
    recs = [json.loads(l) for l in (bank_dir / "states.jsonl").open()]
    by_sid = {r["sid"]: r for r in recs}
    for rnd in (1, 2):                       # round 2: recal-est twins that needed a repaired no-action replay
        items = []
        for rec in recs:
            if rnd == 2 and rec["age"] >= 1 and "recal_est" not in rec["beliefs"] and "partial" in rec["beliefs"]:
                g0 = load_traces(bank_dir / "traces" / f"{rec['sid']}.npz").get((0, "truth", rec["replays"][0]))
                if g0 is None:
                    continue
                rec["recal"] = estimate_recal(scenario_of(rec), g0)
                rec["beliefs"] = list(rec["beliefs"]) + ["recal_est"]
            path = bank_dir / "traces" / f"{rec['sid']}.npz"
            have = set()
            if path.exists():
                with np.load(path) as z:
                    have = {tuple(int(x) if j != 1 else x for j, x in enumerate(k.rsplit("|", 1)[0].split("|")))
                            for k in z.files}
            missing = [k for k in _expected_keys(rec) if k not in have]
            if missing:
                sc = scenario_of(rec)
                items += [((rec["sid"],) + k, _job_for(sc, rec, k)) for k in missing]
        if not items:
            continue
        log(f"repair {bank_dir.name} round {rnd}: {len(items)} missing flights, {workers} workers")
        got, still = defaultdict(dict), []
        fly(items, workers, lambda key, g, err, d: got[key[0]].__setitem__(key[1:], g) if g is not None
            else still.append((key, err)))
        for sid, new in got.items():
            _merge_traces(bank_dir / "traces" / f"{sid}.npz", new)
        log(f"  repaired {sum(len(v) for v in got.values())}; still missing {len(still)}")
        for key, err in still[:10]:
            log(f"   still failed {key}: {err}")
    with (bank_dir / "states.jsonl").open("w") as f:
        for rec in recs:
            f.write(json.dumps(rec, default=float) + "\n")
    old = bank_dir / "rows.jsonl"
    if old.exists():
        os.replace(old, bank_dir / "rows_before_repair.jsonl")
    rows = rescore(bank_dir, scales=scales, out_name="rows.jsonl")
    log(f"repair {bank_dir.name}: rescored {len(rows)} rows")


def build_selflabel(src_dir: Path, out_dir: Path, workers: int = 24, log=print):
    """Amendment A5 (reviewer Q3): operator-side threshold without real flights. For every state of an aged bank,
    the recal-est model (the operator's recalibrated simulator) flies K = 5 replays of each candidate and of doing
    nothing, with the same paired seeds as the truth. Its labels are 'self-labels'; the threshold fitted on them is
    then tested on the TRUE labels of the same states."""
    from dataclasses import replace as _replace
    src_dir = Path(src_dir)
    recs = {json.loads(l)["sid"]: json.loads(l) for l in (src_dir / "states.jsonl").open()}
    recs = {k: v for k, v in recs.items() if v.get("recal")}
    scs = []
    for sid, rec in recs.items():
        sc = scenario_of(rec)
        scs.append(_replace(sc, truth=sc.twin("recal_est", rec["recal"])))
    build(scs, lambda sc: [tuple(c) for c in recs[sc.sid]["cmds"]], Path(out_dir), workers=workers, beliefs=(),
          log=log, extra_rec=lambda sc: {"truth_belief": "recal_est", "recal": recs[sc.sid]["recal"],
                                         "cand_kind": recs[sc.sid].get("cand_kind")})
