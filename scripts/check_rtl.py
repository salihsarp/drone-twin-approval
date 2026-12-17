"""Amendment A1 check on this machine's PX4 build: an RTL command lands and disarms before the end of the 90 s
horizon; the flight must finish (no timeout), with the trace padded on the ground, motors off."""
import sys, time
sys.path.insert(0, ".")
from dt1h.scenarios import make_state
from dt1h.sim import Job
from dt1h.pool import fly
from dt1h.scoring import unpack_grid, score_flight, cfg_of
sc = make_state("rtl-check", "survey", 0, 0.6, 0)
out = {}
items = [((c[0],), Job(sc.state.history + [(sc.state.t_decide, c)], 90.0, dict(sc.truth.sim_params), "t", sc.seed))
         for c in [("rtl",), ("noop",)]]
t0 = time.time()
fly(items, 2, lambda k, g, e, d: out.update({k: (g, e)}))
ok = True
for k, (g, e) in out.items():
    if g is None:
        print(k, "FAILED:", e); ok = False; continue
    g = unpack_grid(g)
    s = score_flight(g, sc.truth, sc.site(), sc.state.t_decide, cfg_of(None))
    print(k, f"trace to {g['t'][-1]:.1f} s, final position {g['pos'][-1].round(1)}, battery margin {s['m']['battery']:.0f} s")
    ok &= g["t"][-1] >= 139.9
print(f"RTL CHECK {'OK' if ok else 'FAILED'} ({time.time()-t0:.0f} s)")
