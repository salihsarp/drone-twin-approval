"""Flights per hour at several worker counts (decides --workers for the banks). v4: 90 s horizon, stored traces."""
import os, time
from dt1h.sim import Job
from dt1h.pool import fly
hist = [(0.0, ("takeoff", 25.0)), (12.0, ("goto", 200.0, 0.0, 50.0, 8.0))]
cpu = os.cpu_count() or 2
for w in sorted({2, max(2, cpu // 4), max(2, cpu // 2), max(2, min(cpu - 2, 39))}):
    items = [((i,), Job(hist + [(45.0, ("goto", 250.0, 50.0, 60.0, 8.0))], 90.0, {"SIH_KDV": 0.25}, seed=i))
             for i in range(2 * w)]
    ok = []
    t0 = time.time(); fly(items, w, lambda k, g, e, d: ok.append(g is not None)); dt = time.time() - t0
    print(f"workers {w:3d}: {sum(ok)}/{len(items)} ok, {len(items)/dt*3600:.0f} flights/hour", flush=True)
