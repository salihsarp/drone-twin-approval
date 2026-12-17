from dt1h.sim import Job, run_many
from dt1h.battery import Pack, Airframe, aged, along_flight
from dt1h.rules import Site, check
base = [(0.0, ("takeoff", 20.0)), (15.0, ("goto", 150.0, 0.0, 40.0, 8.0))]
cands = {"climb + 300 m out": ("goto", 300.0, 0.0, 100.0, 10.0), "shortcut via no-fly": ("goto", 380.0, 300.0, 40.0, 10.0)}
P, F = Pack(), Airframe(); site = Site()
jobs, meta = [], []
for cname, c in cands.items():
    for dname, prm in {"new": {}, "aged": {"SIH_T_MAX": 4.0, "SIH_MASS": 1.1}}.items():
        jobs.append(Job(base + [(40.0, c)], 50.0, params=prm, tag=f"{cname} | {dname}")); meta.append(dname)
models = {"new": (P, F, 1.0), "aged": (*aged(P, F, 0.30, 1.0, 0.10, 4.0), 1.1)}
for r, d in zip(run_many(jobs, 2), meta):
    if not r.ok: print(r.tag, r.error); continue
    pk, fr, m = models[d]
    res = check(r.pos, site, along_flight(r, 0.35, pk, fr, m), r.t, t_from=40.0)
    bad = [k for k, v in res.items() if isinstance(v, dict) and v["violated"]]
    print(f"{r.tag:32s} violation: {res['any_violation']!s:5s} {bad} | battery margin {res['battery']['margin']:.0f} s, no-fly margin {res['no_fly']['margin']:.0f} m")
