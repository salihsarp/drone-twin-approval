import numpy as np
from dt1h.battery import Pack, Airframe, time_to_empty, reserve_seconds, aged, simulate
P, F = Pack(), Airframe()
ph = F.hover_power(1.0)
print(f"hover power {ph:.0f} W; climb (u=0.65) {F.power(np.full((1,4),0.65))[0]:.0f} W")
for name, (pk, fr, mass) in {"new": (P, F, 1.0),
        "aged A: -10% cap, R x1.3": (*aged(P, F, 0.10, 0.3), 1.0),
        "aged B: -20% cap, R x1.6, drive -5%": (*aged(P, F, 0.20, 0.6, 0.05), 1.0),
        "aged C: -30% cap, R x2, drive -10%, thrust -20%, mass +10%": (*aged(P, F, 0.30, 1.0, 0.10, 4.0), 1.1)}.items():
    hp = fr.hover_power(mass)
    sag_full = pk.ocv(1.0) - (pk.ocv(1.0) - np.sqrt(pk.ocv(1.0)**2 - 4*pk.r*hp)) / 2 * 0  # placeholder
    print(f"{name}: hover {hp:.0f} W | endurance from 100%: {time_to_empty(1.0, hp, pk)/60:.1f} min, from 40%: "
          f"{time_to_empty(0.40, hp, pk)/60:.1f} min | reserve at 40%, 300 m out, 60 m up: "
          f"{reserve_seconds(0.40, np.array([300., 0, -60.]), pk, fr, mass):.0f} s")
t = np.arange(0, 60, 0.1); p = np.where(t < 20, ph, F.power(np.full((1,4),0.88))[0])
out = simulate(t, p, 0.35, aged(P, F, 0.3, 1.0)[0])
print(f"sag test (aged C pack, 35% SOC, step to u=0.88 climb): min cell V {out['v_loaded'].min()/4:.2f} V, empty flagged: {out['empty'].any()}")
