import numpy as np
from dt1h.sim import Job, run_many
from dt1h.battery import Pack, Airframe, aged, along_flight
base = [(0.0, ("takeoff", 20.0)), (15.0, ("goto", 150.0, 0.0, 40.0, 8.0)), (40.0, ("goto", 300.0, 0.0, 100.0, 10.0))]
jobs = [Job(base, 50.0, tag="new"), Job(base, 50.0, params={"SIH_T_MAX": 4.0, "SIH_MASS": 1.1}, tag="aged C")]
P, F = Pack(), Airframe()
models = {"new": (P, F, 1.0), "aged C": (*aged(P, F, 0.30, 1.0, 0.10, 4.0), 1.1)}
for r in run_many(jobs, 2):
    if not r.ok: print(r.tag, r.error); continue
    pk, fr, m = models[r.tag]
    b = along_flight(r, 0.35, pk, fr, m)
    print(f"{r.tag}: peak power {b['power'].max():.0f} W, min cell V {np.nanmin(b['v_loaded'])/4:.2f} V, "
          f"pack empty during flight: {bool(b['empty'].any())}, SOC end {b['soc'][-1]:.2f}, reserve at end {b['reserve_end_s']:.0f} s, "
          f"max alt {-r.pos[:,2].min():.0f} m")
