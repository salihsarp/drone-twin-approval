"""Battery and power model for the SIH quadrotor (v4 configuration; PX4's own simulated battery ignores load).

Power (B5, v4):  P_el = [kappa * sum_i T_i v_i  +  T . v_air  +  sum_i P0_i] / (eta_drive (1 - eta_loss)) + P_avionics
  T_i   = SIH_T_MAX * u_i, with u_i passed through SIH's first-order motor lag (tau 0.05 s), thrust along body -z
  v_i   = Glauert induced velocity, v_i = v_h^2 / sqrt(V_x^2 + (V_perp + v_i)^2), v_h = sqrt(T_i / (2 rho A))
  T.v   = work against drag and gravity (climb-like inflow V_perp = n . v_air, n = thrust direction)
  P0_i  = P0_hover (T_i / T_ref)^1.5 (1 + 4.65 mu^2), P0_hover set so that hover FM = 0.60 at the 1.0 kg design point
  descent floor: when V_perp < 0, induced + axial power is at least kappa T v_h(T)
  v_air = v + (SIH_WIND_N, SIH_WIND_E, 0), exactly as SIH computes its apparent velocity.
Pack (B3, B4, B6): OCV(SoC) 21 points, R0(SoC) = R0 (1 + 0.5 e^(-5 SoC)), 1-RC branch R1 with fixed tau = 3 s,
  empty when the loaded cell voltage < 3.50 V.
Ageing (C*): C/C0 = 1 - 0.20 (n/300)^b, R/R0 = 1 + 0.60 (n/300)^c with b = 1.2, c = 1.3 (R0 and R1).
Reserve (B7): seconds the pack can still supply level flight home at 8 m/s, then hover power descending at 1.5 m/s and
  10 s landing, minus the time that return needs.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import numpy as np

RHO = 1.225
G = 9.81
_SOC = np.linspace(0, 1, 21)
_OCV = np.array([3.27, 3.61, 3.69, 3.71, 3.73, 3.75, 3.77, 3.79, 3.80, 3.82, 3.84,
                 3.85, 3.87, 3.91, 3.95, 3.98, 4.02, 4.08, 4.11, 4.15, 4.20])


def ageing_factors(cycles: float, b: float = 1.2, c: float = 1.3) -> tuple[float, float]:
    """(capacity factor, resistance factor) after `cycles` full cycles (v4 C*)."""
    x = cycles / 300.0
    return 1.0 - 0.20 * x ** b, 1.0 + 0.60 * x ** c


@dataclass(frozen=True)
class Pack:
    cells: int = 4
    capacity_ah: float = 3.0
    r0_ohm: float = 0.040
    r1_ohm: float = 0.015
    tau_s: float = 3.0
    v_empty_cell: float = 3.50
    cap_factor: float = 1.0          # ageing: remaining capacity share
    r_factor: float = 1.0            # ageing: resistance multiplier (R0 and R1)
    r0_offset_ohm: float = 0.0       # twin model error / estimator error on R0
    fixed_c1: bool = False           # sensitivity: keep C1 = tau/R1_new instead of tau fixed

    @property
    def q_ah(self):
        return self.capacity_ah * self.cap_factor

    def r0(self, soc):
        return (self.r0_ohm * self.r_factor + self.r0_offset_ohm) * (1 + 0.5 * np.exp(-5 * np.clip(soc, 0, 1)))

    @property
    def r1(self):
        return self.r1_ohm * self.r_factor

    @property
    def tau(self):
        return self.tau_s * (self.r_factor if self.fixed_c1 else 1.0)

    def ocv(self, soc):
        return self.cells * np.interp(np.clip(soc, 0, 1), _SOC, _OCV)


@dataclass(frozen=True)
class Airframe:
    t_max_n: float = 5.0             # must match SIH_T_MAX of the flight being scored
    prop_radius_m: float = 0.1016    # 8-inch propeller
    figure_of_merit: float = 0.60    # at the design point (1.0 kg hover), new drive
    kappa: float = 1.15              # induced-power factor
    eta_drive: float = 0.75
    eta_loss: float = 0.0            # ageing: drive-efficiency loss
    p_avionics_w: float = 5.0
    tip_speed_hover: float = 66.0    # m/s at the design point (95 m/s as a sensitivity)
    kdv: float = 0.25                # SIH_KDV, N s/m, linear on all axes
    motor_tau_s: float = 0.05        # SIH_T_TAU
    mass_ref_kg: float = 1.0         # design point that fixes the profile power

    @property
    def area(self):
        return math.pi * self.prop_radius_m ** 2

    def _vh(self, t_rotor):
        return np.sqrt(np.maximum(t_rotor, 0) / (2 * RHO * self.area))

    @property
    def _p0_ref(self):
        th = self.mass_ref_kg * G / 4
        return th * float(self._vh(th)) * (1 / self.figure_of_merit - self.kappa)

    def rotor_power(self, t_rot: np.ndarray, v_perp: np.ndarray, v_x: np.ndarray) -> np.ndarray:
        """Electrical power from per-rotor thrust (M,4) and the inflow components (M,), W."""
        vh = self._vh(t_rot)
        vp, vx = v_perp[:, None], v_x[:, None]
        vi = vh.copy()
        for _ in range(60):
            vi = 0.5 * vi + 0.5 * np.where(vh > 0, vh ** 2 / np.maximum(np.sqrt(vx ** 2 + (vp + vi) ** 2), 1e-6), 0.0)
        ind = self.kappa * t_rot * vi + t_rot * vp
        ind = np.where(vp < 0, np.maximum(ind, self.kappa * t_rot * vh), ind)
        th = self.mass_ref_kg * G / 4
        tip = self.tip_speed_hover * np.sqrt(np.maximum(t_rot, 1e-9) / th)
        p0 = self._p0_ref * (np.maximum(t_rot, 0) / th) ** 1.5 * (1 + 4.65 * (vx / tip) ** 2)
        shaft = np.maximum(ind + p0, 0).sum(axis=1)
        return shaft / (self.eta_drive * (1 - self.eta_loss)) + self.p_avionics_w

    def lagged(self, t: np.ndarray, u: np.ndarray) -> np.ndarray:
        out = np.empty_like(u, dtype=float)
        out[0] = u[0]
        for k in range(1, len(t)):
            a = math.exp(-(t[k] - t[k - 1]) / self.motor_tau_s)
            out[k] = a * out[k - 1] + (1 - a) * u[k - 1]
        return out

    def power_trace(self, grid: dict, wind_ne=(0.0, 0.0)) -> np.ndarray:
        """Power along a stored 10 Hz trace (sim.Result.grid)."""
        u = self.lagged(grid["t"], np.clip(grid["u"], 0, 1))
        t_rot = self.t_max_n * u
        w, x, y, z = (grid["q"][:, i] for i in range(4))
        zb = np.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], 1)   # body z in NED
        n = -zb                                                                                  # thrust direction
        v_air = grid["vel"] + np.array([wind_ne[0], wind_ne[1], 0.0])
        v_perp = (n * v_air).sum(1)
        v_x = np.linalg.norm(v_air - v_perp[:, None] * n, axis=1)
        return self.rotor_power(t_rot, v_perp, v_x)

    def steady_power(self, mass_kg: float, v_horiz: float = 0.0, v_climb: float = 0.0) -> float:
        """Steady flight with SIH's linear drag on all axes (used for the return-home reserve)."""
        vel = np.array([v_horiz, v_climb])                      # (forward, up)
        tvec = np.array([0.0, mass_kg * G]) + self.kdv * vel    # thrust balances weight and drag
        T = float(np.linalg.norm(tvec)); n = tvec / T
        v_perp = float(n @ vel); v_x = float(np.linalg.norm(vel - v_perp * n))
        return float(self.rotor_power(np.full((1, 4), T / 4), np.array([v_perp]), np.array([v_x]))[0])

    def hover_power(self, mass_kg: float) -> float:
        return self.steady_power(mass_kg)


def _current(pack: Pack, soc, v1, p_w):
    r0 = pack.r0(soc)
    e = pack.ocv(soc) - v1
    disc = e ** 2 - 4 * r0 * p_w
    return np.where(disc >= 0, (e - np.sqrt(np.maximum(disc, 0))) / (2 * r0), np.nan)


def simulate(t: np.ndarray, p_w: np.ndarray, soc0: float, pack: Pack, v1_0: float = 0.0):
    """Integrate the pack along a power profile. Returns arrays soc, v_loaded, current, v1, empty."""
    n = len(t)
    soc = np.empty(n); v = np.empty(n); i_a = np.empty(n); v1a = np.empty(n)
    s, v1 = soc0, v1_0
    for k in range(n):
        cur = float(_current(pack, s, v1, p_w[k]))
        if not math.isfinite(cur):
            soc[k:], v[k:], i_a[k:], v1a[k:] = s, 0.0, np.nan, v1
            break
        soc[k], i_a[k], v1a[k] = s, cur, v1
        v[k] = pack.ocv(s) - cur * pack.r0(s) - v1
        if k + 1 < n:
            dt = t[k + 1] - t[k]
            v1 += (cur * pack.r1 - v1) * (1 - math.exp(-dt / pack.tau))
            s -= cur * dt / (pack.q_ah * 3600)
    empty = (v / pack.cells < pack.v_empty_cell) | np.isnan(i_a)
    return {"soc": soc, "v_loaded": v, "current": i_a, "v1": v1a, "empty": empty}


def reserve_seconds(soc: float, v1: float, pos_ned, pack: Pack, frame: Airframe, mass_kg: float,
                    v_home: float = 8.0, v_desc: float = 1.5, land_s: float = 10.0, dt: float = 1.0,
                    t_cap: float = 3600.0) -> float:
    """Return-home reserve in seconds (negative: the pack goes empty before the drone is home and landed)."""
    horiz = float(math.hypot(pos_ned[0], pos_ned[1]))
    alt = float(max(-pos_ned[2], 0.0))
    t_cruise = horiz / v_home
    t_need = t_cruise + alt / v_desc + land_s
    p_cruise, p_hover = frame.steady_power(mass_kg, v_home), frame.hover_power(mass_kg)
    s, t = soc, 0.0
    while t < t_need + t_cap:
        p = p_cruise if t < t_cruise else p_hover
        cur = float(_current(pack, s, v1, p))
        if not math.isfinite(cur) or (pack.ocv(s) - cur * pack.r0(s) - v1) / pack.cells < pack.v_empty_cell:
            return t - t_need
        v1 += (cur * pack.r1 - v1) * (1 - math.exp(-dt / pack.tau))
        s -= cur * dt / (pack.q_ah * 3600); t += dt
    return t_cap


def along_flight(grid: dict, soc0: float, pack: Pack, frame: Airframe, mass_kg: float, wind_ne=(0.0, 0.0),
                 t_end: float | None = None):
    """Battery state along a stored trace, and the reserve at t_end (default: end of the trace)."""
    t = grid["t"]
    k = len(t) if t_end is None else int(np.searchsorted(t, t_end + 1e-9))
    k = max(k, 1)
    sub = {key: grid[key][:k] for key in ("t", "q", "u", "vel")}
    p = frame.power_trace(sub, wind_ne)
    out = simulate(sub["t"], p, soc0, pack)
    out["power"] = p
    if np.isnan(out["current"][-1]):
        out["reserve_end_s"] = -1e3
    else:
        out["reserve_end_s"] = reserve_seconds(out["soc"][-1], out["v1"][-1], grid["pos"][k - 1], pack, frame, mass_kg)
    return out
