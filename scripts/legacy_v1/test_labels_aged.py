from dt1h.labels import Drone, DecisionState, label_state
from dt1h.battery import Pack, Airframe, aged
P, F = Pack(), Airframe()
state = DecisionState([(0.0, ("takeoff", 20.0)), (15.0, ("goto", 150.0, 0.0, 40.0, 8.0))], t_decide=40.0, horizon_s=50.0, tag="s2")
cand = [("goto", 300.0, 0.0, 100.0, 10.0), ("rtl",)]
pa, fa = aged(P, F, 0.30, 1.0, 0.10, 4.0)
for name, d in {"new": Drone(soc0=0.35), "aged": Drone({"SIH_T_MAX": 4.0, "SIH_MASS": 1.1}, pa, fa, 1.1, 0.35)}.items():
    for r in label_state(state, cand, d):
        print(f"{name} {r['command'][0]}: {r['label']} | p_viol {r['p_violation']:.1f} (no action {r['p_violation_noaction']:.1f}) | battery margin {r['margins']['battery']:.0f} s (no action {r['margins_noaction']['battery']:.0f} s)")
