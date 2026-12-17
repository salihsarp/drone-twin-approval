import time
from dt1h.labels import Drone, DecisionState, label_state
from dt1h.battery import Pack, Airframe, aged
state = DecisionState([(0.0, ("takeoff", 20.0)), (15.0, ("goto", 150.0, 0.0, 40.0, 8.0))], t_decide=40.0, horizon_s=50.0, tag="s1")
cands = [("goto", 200.0, -100.0, 60.0, 8.0),      # expected LOW
         ("goto", 100.0, 100.0, 105.0, 8.0),      # height margin 15 m vs 80 m -> MEDIUM
         ("goto", 100.0, 100.0, 130.0, 8.0),      # above 120 m -> HIGH
         ("goto", 380.0, 300.0, 40.0, 10.0)]      # through the no-fly zone -> HIGH
w = time.time()
for r in label_state(state, cands, Drone(soc0=0.6)):
    m = {k: round(v) for k, v in r["margins"].items()}
    print(f"{str(r['command']):42s} {r['label']:6s} p_viol={r['p_violation']:.1f} (no action {r['p_violation_noaction']:.1f}) margins={m} ok={r['replays_ok']}")
print(f"wall {time.time()-w:.0f}s for 25 flights")
