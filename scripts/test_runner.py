import time, numpy as np
from dt1h.sim import Job, run_many
base = [(0.0, ("takeoff", 20.0)), (15.0, ("goto", 100.0, 0.0, 40.0, 8.0))]
cand = ("goto", 100.0, 100.0, 130.0, 8.0)
jobs = [Job(base + [(40.0, cand)], 50.0, tag="with_candidate"),
        Job(base + [(40.0, ("hold",))], 50.0, tag="no_action")]
w = time.time(); res = run_many(jobs, workers=2); print(f"batch wall {time.time()-w:.1f}s")
for r in res:
    if not r.ok: print(r.tag, "FAILED", r.error); continue
    alt = -r.pos[:, 2]
    lag = [round(s - c, 3) for c, s in r.sent]
    print(f"{r.tag}: {len(r.t)} samples to t={r.t[-1]:.0f}s | max alt {alt.max():.1f} m | final pos "
          f"{r.pos[-1,:2].round(1)} | motors {r.motors.shape}, mean cmd {r.motors.mean():.2f} | "
          f"command lag (sim s) {lag} | wall {r.wall_s:.1f}s")
