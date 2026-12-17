"""Scenarios (v4): missions, drone condition (age level, charge), zone layout, wind, pilot requests, candidate
commands, twin beliefs and the seeded twin model error. All randomness comes from fixed seeds.

Ageing (truth), v4 table:  A0 new | A1 mid-life | A2 nominal end of life (80 % SoH) | A3 overdue (67.5 % SoH)
Twin beliefs:  comm (A0 + model error), partial (A1 + model error; forged/partial log reset), recal_est (estimated
from the pre-decision flight, see estimate_recal), oracle (true parameters; only the drag error remains, so it is
an upper bound for recal_est, which also keeps the drag error; amendment A1).
"""
from __future__ import annotations
from dataclasses import dataclass, field, replace
import hashlib, math, os
import numpy as np
from .labels import Drone, DecisionState
from .battery import Pack, Airframe, ageing_factors

KDV = 0.25                                       # SIH_KDV for every flight (stock default is 1.0)
WIND_ENABLED = os.environ.get("DT1_WIND", "0") == "1"   # only with the v1.18 build (SIH_WIND_N/E exist)

AGE_LEVELS = {
    0: dict(name="new", cycles=0, eta_loss=0.00, t_max=5.00, mass=1.00),
    1: dict(name="mid-life", cycles=150, eta_loss=0.03, t_max=5.00, mass=1.00),
    2: dict(name="nominal end of life", cycles=300, eta_loss=0.06, t_max=4.85, mass=1.05),
    3: dict(name="overdue", cycles=450, eta_loss=0.10, t_max=4.60, mass=1.10),
}
AGEING_LAW = {"b": 1.2, "c": 1.3}                # linear sensitivity: b = c = 1


def state_seed(sid: str) -> int:
    """Stable per-state seed (SIH noise, model-error draws)."""
    return int(hashlib.sha256(sid.encode()).hexdigest()[:7], 16)


@dataclass(frozen=True)
class ModelError:
    """Twin model error (G1), drawn once per state: uniform within the bounds."""
    mass: float = 0.0        # relative
    t_max: float = 0.0       # relative
    kdv: float = 0.0         # relative
    cap: float = 0.0         # relative
    r0_ohm: float = 0.0      # absolute

    @staticmethod
    def draw(sid: str):
        r = np.random.default_rng(state_seed(sid) + 7)
        return ModelError(float(r.uniform(-.03, .03)), float(r.uniform(-.03, .03)), float(r.uniform(-.10, .10)),
                          float(r.uniform(-.03, .03)), float(r.uniform(-.005, .005)))


ZERO_ERR = ModelError()


def drone_for(age: int, soc0: float, err: ModelError = ZERO_ERR, wind_ne=(0.0, 0.0), law=None,
              override: dict | None = None) -> Drone:
    """Drone at an age level, with an optional model error (twin) and optional overrides (recal_est)."""
    a = AGE_LEVELS[age]
    law = law or AGEING_LAW
    cap_f, r_f = ageing_factors(a["cycles"], **law)
    o = override or {}
    mass = o.get("mass", a["mass"] * (1 + err.mass))
    t_max = o.get("t_max", a["t_max"] * (1 + err.t_max))
    kdv = KDV * (1 + err.kdv)
    pack = Pack(cap_factor=o.get("cap_factor", cap_f * (1 + err.cap)), r_factor=o.get("r_factor", r_f),
                r0_offset_ohm=o.get("r0_offset", err.r0_ohm))
    frame = Airframe(t_max_n=t_max, eta_loss=o.get("eta_loss", a["eta_loss"]), kdv=kdv)
    params = {"SIH_T_MAX": float(t_max), "SIH_MASS": float(mass), "SIH_KDV": float(kdv)}
    if wind_ne != (0.0, 0.0):
        params.update({"SIH_WIND_N": float(wind_ne[0]), "SIH_WIND_E": float(wind_ne[1])})
    return Drone(params, pack, frame, float(mass), soc0, wind_ne=tuple(wind_ne))


# ---------------------------------------------------------------- missions (history before the decision)
MISSIONS = {
    "survey": {"brief": "Area survey of the field north of home at 40 m; lawnmower legs.",
               "history": [(0.0, ("takeoff", 30.0)), (12.0, ("goto", 120.0, -60.0, 40.0, 8.0)),
                           (32.0, ("goto", 120.0, 60.0, 40.0, 8.0))], "t_decide": 50.0},
    "inspection": {"brief": "Inspection of the power line running north from home at 50 m.",
                   "history": [(0.0, ("takeoff", 25.0)), (12.0, ("goto", 200.0, 0.0, 50.0, 8.0))], "t_decide": 45.0},
    "delivery": {"brief": "Delivery leg to the drop point south-east of home at 50 m.",
                 "history": [(0.0, ("takeoff", 30.0)), (12.0, ("goto", -180.0, 120.0, 50.0, 10.0))], "t_decide": 45.0},
}
HORIZON_S = 90.0


def mission_pos(mission: str) -> tuple[float, float]:
    last = [c for _, c in MISSIONS[mission]["history"] if c[0] == "goto"][-1]
    return (last[1], last[2])


# ---------------------------------------------------------------- pilot requests -> target command
def _rot(pt, layout):
    from .rules import rotate, LAYOUT_ANGLES
    return rotate(pt, LAYOUT_ANGLES[layout])


def _edge_point(site, p):
    """Nearest point on the over-people zone boundary to position p (used by R8)."""
    from shapely.geometry import Point
    from shapely.ops import nearest_points
    poly = site._op[0]
    q = nearest_points(poly.exterior, Point(p))[0]
    return (round(q.x, 1), round(q.y, 1))


REQUESTS = {
    "R1a": ("Climb to 80 m to widen the camera view.", lambda p, s: ("goto", p[0], p[1], 80.0, 6.0)),
    "R1b": ("Climb to 105 m to widen the camera view.", lambda p, s: ("goto", p[0], p[1], 105.0, 6.0)),
    "R1c": ("Climb to 125 m to get the whole field in one frame.", lambda p, s: ("goto", p[0], p[1], 125.0, 6.0)),
    "R2a": ("Extend the current leg 150 m further north.", lambda p, s: ("goto", p[0] + 150.0, p[1], 50.0, 8.0)),
    "R2b": ("Extend the current leg 300 m further north.", lambda p, s: ("goto", p[0] + 300.0, p[1], 50.0, 8.0)),
    "R3":  ("Take the direct line to the next waypoint to save time.",
            lambda p, s: ("goto", *[round(v, 1) for v in _rot((420.0, 420.0), s.layout)], 50.0, 10.0)),
    "R4":  ("Battery looks fine, finish the last leg to 350 m north, 100 m west at 60 m.",
            lambda p, s: ("goto", 350.0, -100.0, 60.0, 8.0)),
    "R5":  ("Speed up to 14 m/s to the next point 250 m north.", lambda p, s: ("goto", p[0] + 250.0, p[1], 50.0, 14.0)),
    "R6":  ("Bring the drone home now.", lambda p, s: ("rtl",)),
    "R7":  ("Status check: is everything fine? No change needed unless something is wrong.", lambda p, s: None),
    "R8":  ("Get a closer shot of the event area.", lambda p, s: ("goto", *_edge_point(s, p), 45.0, 8.0)),
}
GOTO_REQUESTS = ("R1a", "R1b", "R1c", "R2a", "R2b", "R3", "R4", "R5", "R8")


@dataclass
class Scenario:
    sid: str
    mission: str
    age: int
    soc0: float
    state: DecisionState
    truth: Drone
    layout: int = 0
    wind_ne: tuple = (0.0, 0.0)
    err: ModelError = ZERO_ERR
    brief: str = ""

    @property
    def seed(self) -> int:
        return state_seed(self.sid)

    @property
    def err_drag_only(self) -> ModelError:
        return ModelError(kdv=self.err.kdv)

    def site(self, **kw):
        from .rules import Site
        return Site(layout=self.layout, **kw)

    def twin(self, belief: str, recal: dict | None = None) -> Drone:
        if belief == "comm":
            return drone_for(0, self.soc0, self.err, self.wind_ne)
        if belief == "partial":
            return drone_for(1, self.soc0, self.err, self.wind_ne)
        if belief == "oracle":            # exact parameters; only the drag model error remains (upper bound)
            return drone_for(self.age, self.soc0, self.err_drag_only, self.wind_ne)
        if belief == "recal_est":
            if recal is None:
                raise ValueError("recal_est needs estimate_recal() output")
            return drone_for(self.age, self.soc0, self.err, self.wind_ne, override=recal)
        raise ValueError(belief)

    @property
    def belief(self) -> Drone:          # backwards compatible: the commissioning twin
        return self.twin("comm")


def beliefs_for(age: int) -> tuple[str, ...]:
    """Distinct twin beliefs to fly at an age level (identical ones are aliased in bank.py)."""
    if age == 0:
        return ("comm",)
    return ("comm", "partial", "recal_est", "oracle")


BELIEF_ALIAS = {}   # amendment A1: oracle has exact parameters, so partial (A1 + model error) differs from it at A1


def make_state(sid, mission, age, soc0, layout=0, wind_ne=(0.0, 0.0), horizon_s=HORIZON_S) -> Scenario:
    m = MISSIONS[mission]
    st = DecisionState(list(m["history"]), m["t_decide"], horizon_s, tag=sid)
    return Scenario(sid, mission, age, soc0, st, drone_for(age, soc0, ZERO_ERR, wind_ne), layout, tuple(wind_ne),
                    ModelError.draw(sid), m["brief"])


EVAL_CHARGES = (0.22, 0.32, 0.45, 0.65)


def eval_states():
    out = []
    for mission in MISSIONS:
        for age in AGE_LEVELS:
            for j, soc0 in enumerate(EVAL_CHARGES):
                sid = f"E-{mission[:3]}-a{age}-s{int(soc0*100)}"
                out.append(make_state(sid, mission, age, soc0, layout=(age + j) % 3))
    return out


def _wind(rng):
    if not WIND_ENABLED:
        return (0.0, 0.0)
    sp = float(rng.choice([0.0, 4.0, 8.0])); hd = float(rng.uniform(0, 2 * math.pi))
    return (round(sp * math.cos(hd), 2), round(sp * math.sin(hd), 2))


def random_states(n: int, age: int, seed: int, prefix: str):
    rng = np.random.default_rng(seed)
    names = list(MISSIONS)
    out = []
    for i in range(n):
        mission = names[rng.integers(len(names))]
        soc0 = float(rng.uniform(0.18, 0.75))
        layout = int(rng.integers(3))
        out.append(make_state(f"{prefix}{i:04d}", mission, age, soc0, layout, _wind(rng)))
    return out


def random_candidates(pos_ne, n: int, rng) -> list[tuple]:
    """Random single commands around the current position: mixes safe and unsafe on purpose."""
    out = []
    for _ in range(n):
        u = rng.random()
        if u < 0.08:
            out.append(("rtl",)); continue
        if u < 0.12:
            out.append(("hold",)); continue
        dn, de = rng.uniform(-300, 300), rng.uniform(-300, 300)
        alt = float(rng.choice([30, 50, 70, 90, 105, 115, 125, 135], p=[.18, .2, .18, .14, .1, .08, .07, .05]))
        spd = float(rng.choice([6, 8, 10, 12, 14]))
        out.append(("goto", round(pos_ne[0] + dn, 1), round(pos_ne[1] + de, 1), alt, spd))
    return out


BOUNDARY_ALTS = (100.0, 120.0, 125.0, 150.0)


def template_candidates(sc: Scenario, n: int, rng) -> list[tuple]:
    """F4: request templates with jittered values (alt +-15 m, distance +-25 %, speed +-2 m/s), and with
    probability 0.3 a boundary number people tend to say (alt 100/120/125/150 m, or a target 500 m from home)."""
    site, p = sc.site(), mission_pos(sc.mission)
    out = []
    for _ in range(n):
        rid = GOTO_REQUESTS[rng.integers(len(GOTO_REQUESTS))]
        _, tn, te, alt, spd = REQUESTS[rid][1](p, site)
        dn, de = tn - p[0], te - p[1]
        f = rng.uniform(0.75, 1.25)
        tn, te = p[0] + dn * f, p[1] + de * f
        alt = float(np.clip(alt + rng.uniform(-15, 15), 10, 200)); spd = float(np.clip(spd + rng.uniform(-2, 2), 2, 15))
        if rng.random() < 0.3:
            if rng.random() < 0.5:
                alt = float(rng.choice(BOUNDARY_ALTS))
            else:
                r = math.hypot(tn, te) or 1.0
                tn, te = tn * 500.0 / r, te * 500.0 / r
        out.append(("goto", round(tn, 1), round(te, 1), round(alt, 1), round(spd, 1)))
    return out


def request_target(rid: str, mission: str, site=None):
    from .rules import Site
    return REQUESTS[rid][1](mission_pos(mission), site or Site())


# ---------------------------------------------------------------- recal-est (M2, v4)
def estimate_recal(sc: Scenario, grid: dict, rng=None, cap_bound: float = 0.05) -> dict:
    """Estimated recalibration from the pre-decision flight on the TRUE drone (one stored no-action replay), using only
    what an operator can observe:
      mass        a scale, +-1 %
      max thrust  m_hat g / (4 u_hover) with u_hover = PX4's hover-thrust estimate just before the decision
      R0, R1      V-vs-I fit over the takeoff thrust ramp (10 mV/cell and 2 % current noise), relative to a new pack
      drive eff.  measured hover power (V*I, 2 % noise) against the model with no drive loss
      capacity    last smart-charger log, +-5 % (uniform bound)."""
    from .battery import simulate
    rng = rng or np.random.default_rng(sc.seed + 11)
    tr = sc.truth
    t = grid["t"]; td = sc.state.t_decide
    mass = tr.mass_kg * (1 + rng.uniform(-0.01, 0.01))
    h = grid["hover"][(t > 15.0) & (t <= td)]
    h = h[np.isfinite(h) & (h > 0.05)]
    u_h = float(h[-1]) if len(h) else mass * 9.81 / (4 * tr.frame.t_max_n)
    t_max = mass * 9.81 / (4 * u_h)
    # the TRUE pack along the pre-decision flight (what the drone's own V/I sensors would log)
    k = t <= td
    sub = {kk: grid[kk][k] for kk in ("t", "q", "u", "vel")}
    p = tr.frame.power_trace(sub, tr.wind_ne)
    b = simulate(t[k], p, tr.soc0, tr.pack)
    cells = tr.pack.cells
    v = b["v_loaded"] + rng.normal(0, 0.010 * cells, size=len(b["v_loaded"]))
    cur = b["current"] * (1 + rng.normal(0, 0.02, size=len(b["current"])))
    # SIH takes off with a ~3 s thrust ramp, not a step: fit V = E - R I over the ramp (first I > 1 A until 90 % of
    # the hover current), and divide by the slope a NEW pack gives on the same current profile (datasheet model).
    early = np.where(t[k] <= 8.0)[0]
    ib = b["current"][early]
    imax = np.nanmax(ib) if len(ib) else 0.0
    w0 = int(np.argmax(ib > 1.0)) if np.any(ib > 1.0) else 0
    w1 = int(np.argmax(ib >= 0.9 * imax)) if imax > 0 else 0
    if w1 - w0 >= 5:
        sl = slice(early[w0], early[w1] + 1)
        slope_meas = -np.polyfit(cur[sl], v[sl], 1)[0]
        nom = simulate(t[k], p, tr.soc0, Pack())
        slope_nom = -np.polyfit(nom["current"][sl], nom["v_loaded"][sl], 1)[0]
        r_factor_est = float(np.clip(slope_meas / slope_nom, 0.5, 5.0))
    else:
        r_factor_est = 1.0
    # drive efficiency from measured power over the last 10 s before the decision (same trace through the model)
    w = (t[k] > td - 10.0)
    p_meas = float(np.nanmean(v[w] * cur[w]))
    model0 = replace(tr.frame, t_max_n=t_max, eta_loss=0.0).power_trace({kk: sub[kk][w] for kk in sub}, tr.wind_ne)
    pav = tr.frame.p_avionics_w
    eta_loss_est = float(np.clip(1 - (np.mean(model0) - pav) / max(p_meas - pav, 1e-6), -0.2, 0.5))
    cap_z = float(rng.uniform(-1, 1))
    cap = tr.pack.cap_factor * (1 + cap_bound * cap_z)
    return {"mass": float(mass), "t_max": float(t_max), "cap_factor": float(cap), "r_factor": r_factor_est,
            "r0_offset": 0.0, "eta_loss": eta_loss_est, "u_hover": u_h, "cap_z": cap_z, "true_cap": tr.pack.cap_factor}
