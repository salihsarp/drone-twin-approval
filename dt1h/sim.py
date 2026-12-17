"""Replay runner: fly a command history on a fresh PX4 SIH quadrotor and return the TRUE trajectory.

A "fork" of the drone at decision time t_d is a replay of the logged command history up to t_d plus a candidate
command, flown for a horizon H. Truth and twin both use this runner; they differ only in the parameters (ageing,
believed battery/wind) and in what is reported to them.

Commands (times in simulated seconds after arming):
  ("takeoff", alt_m) | ("goto", north_m, east_m, alt_m, speed_mps) | ("hold",) | ("rtl",) | ("land",) | ("noop",)
Positions are local NED metres from home; altitudes are metres above home.

v4 (X1): every flight returns its TRUE trajectory on one 10 Hz grid (position, velocity, attitude quaternion, motor
commands, PX4 hover-thrust estimate), so all scoring is a rescore of stored traces. The SIH noise seed comes from
Job.seed through the DT1_SIH_SEED environment variable (one-line PX4 patch, see setup_linux.sh).
"""
from __future__ import annotations
import asyncio, glob, math, os, shutil, signal, subprocess, time
from dataclasses import dataclass, field
from multiprocessing import Pool
import numpy as np

PX4_BUILD = os.environ.get("DT1_PX4_BUILD", "/home/claude/px4/build/px4_sitl_default")
RUN_ROOT = os.environ.get("DT1_RUN_ROOT", "/home/claude/runs")
SPEED = float(os.environ.get("DT1_SPEED", "10"))   # one fixed speed factor for truth and twin (S0 finding)
SLOT_BASE = int(os.environ.get("DT1_SLOT_BASE", "0"))   # offset so banks and episodes can run side by side
_TIMEOUT_ENV = os.environ.get("DT1_FLIGHT_TIMEOUT")   # wall seconds for one flight incl. boot; default scales with speed


def flight_timeout(sim_seconds: float) -> float:
    """60 s for boot and checks + 2.5x the flight's wall time at the speed factor (10x: ~95 s; 2x: ~235 s)."""
    return float(_TIMEOUT_ENV) if _TIMEOUT_ENV else 60.0 + 2.5 * sim_seconds / SPEED


FLIGHT_TIMEOUT_S = flight_timeout(140.0)
FAIL_LOG_DIR = os.environ.get("DT1_FAIL_LOGS", os.path.join(RUN_ROOT, "failed_logs"))


@dataclass
class Job:
    history: list                       # [(t_sim, command_tuple), ...] sorted by t_sim
    horizon_s: float                    # stop this many sim seconds after the last command time
    params: dict = field(default_factory=dict)   # PX4 params, e.g. {"SIH_T_MAX": 4.5} for ageing
    tag: str = ""
    seed: int = 1234                    # SIH sensor-noise seed (paired across command and no-action replays)
    dump_params: bool = False           # return the full PX4 parameter set (once per bank, for meta.json)


@dataclass
class Result:
    tag: str
    ok: bool
    error: str = ""
    t: np.ndarray = None                # sim s after arming
    pos: np.ndarray = None              # (N,3) true NED position, m (z down)
    vel: np.ndarray = None              # (N,3) true NED velocity, m/s
    mt: np.ndarray = None               # motor-command time, s after arming
    motors: np.ndarray = None           # (M,4) normalised motor commands 0..1
    wall_s: float = 0.0
    sent: list = field(default_factory=list)   # (t_scheduled, t_actually_sent) per command
    grid: dict = None                   # 10 Hz traces: t, pos, vel, q (w,x,y,z), u (4 motors), hover (thrust est.)
    params_dump: dict = None


GRID_DT = 0.1


def _interp(tg, t, y):
    y = np.asarray(y, float)
    if y.ndim == 1:
        return np.interp(tg, t, y)
    return np.stack([np.interp(tg, t, y[:, j]) for j in range(y.shape[1])], 1)


def _zoh(tg, t, y):
    """Zero-order hold (setpoints hold until the next message)."""
    idx = np.clip(np.searchsorted(t, tg, side="right") - 1, 0, len(t) - 1)
    return np.asarray(y)[idx]


def _clear_slot(slot: int):
    """Kill anything left on this slot (an orphan PX4 instance or MAVSDK server holds its ports) and WAIT until it is
    gone: a copy that is still exiting can recreate files while its folder is being removed."""
    pats = [f"bin/px4 -i {slot} ", f"mavsdk_server -p {50051 + slot} "]
    for pat in pats:
        subprocess.run(["pkill", "-9", "-f", pat], check=False)
    for _ in range(100):                                   # up to 10 s
        if all(subprocess.run(["pgrep", "-f", pat], stdout=subprocess.DEVNULL).returncode != 0 for pat in pats):
            break
        time.sleep(0.1)


def _launch(slot: int, workdir: str, seed: int = 1234):
    _clear_slot(slot)
    for _ in range(20):
        try:
            if os.path.exists(workdir):
                shutil.rmtree(workdir)
            break
        except OSError:
            time.sleep(0.2)
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(workdir, exist_ok=True)
    env = dict(os.environ, PX4_SYS_AUTOSTART="10040", PX4_SIMULATOR="sihsim", PX4_SIM_MODEL="sihsim_quadx",
               PX4_SIM_SPEED_FACTOR=str(SPEED), DT1_SIH_SEED=str(int(seed)))
    log = open(os.path.join(workdir, "px4.log"), "w")
    return subprocess.Popen([f"{PX4_BUILD}/bin/px4", "-i", str(slot), "-d", f"{PX4_BUILD}/etc"], cwd=workdir, env=env,
                            stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)


async def _fly(slot: int, job: Job, stage: dict | None = None):
    stage = stage if stage is not None else {}
    stage["s"] = "connect"
    from mavsdk import System   # gRPC MAVSDK (mavsdk<4)
    drone = System(port=50051 + slot)
    await drone.connect(system_address=f"udpin://0.0.0.0:{14540 + slot}")
    async for st in drone.core.connection_state():
        if st.is_connected:
            break
    stage["s"] = "set_params"
    for k, v in job.params.items():
        if isinstance(v, int):
            await drone.param.set_param_int(k, v)
        else:
            await drone.param.set_param_float(k, float(v))
    dump = None
    if job.dump_params:
        allp = await drone.param.get_all_params()
        dump = {p.name: p.value for p in allp.int_params}
        dump.update({p.name: p.value for p in allp.float_params})
    stage["s"] = "wait_health"
    async for h in drone.telemetry.health():
        if h.is_global_position_ok and h.is_home_position_ok and h.is_armable:
            break
    stage["s"] = "wait_home"
    async for home in drone.telemetry.home():
        lat0, lon0, amsl0 = home.latitude_deg, home.longitude_deg, home.absolute_altitude_m
        break
    m_lat, m_lon = 1 / 111320.0, 1 / (111320.0 * math.cos(math.radians(lat0)))

    try:
        await drone.telemetry.set_rate_odometry(25.0)   # 25 Hz sim time is enough to time commands (<= 40 ms)
    except Exception:  # noqa: BLE001 — older PX4 builds may refuse; the default rate still works
        pass
    clock = {"t": None}
    async def track():
        try:
            async for od in drone.telemetry.odometry():
                clock["t"] = od.time_usec * 1e-6
        except Exception:  # noqa: BLE001 — the stream ends when the simulator copy is shut down
            pass
    tracker = asyncio.ensure_future(track())
    armed = {"now": False, "was": False}
    async def track_armed():
        try:
            async for a in drone.telemetry.armed():
                armed["now"] = bool(a)
                armed["was"] = armed["was"] or bool(a)
        except Exception:  # noqa: BLE001
            pass
    arm_tracker = asyncio.ensure_future(track_armed())
    def landed():   # armed earlier, now disarmed (after RTL/land): the flight is over, the drone sits on the ground
        return armed["was"] and not armed["now"]
    stage["s"] = "wait_odometry"
    while clock["t"] is None:
        await asyncio.sleep(0.001)

    stage["s"] = "arm"
    await drone.action.arm()
    t_arm = clock["t"]
    sent = []
    t_end = (job.history[-1][0] if job.history else 0.0) + job.horizon_s
    for t_cmd, cmd in job.history:
        stage["s"] = f"wait_cmd_t{t_cmd:.0f}"
        while clock["t"] - t_arm < t_cmd and not landed():
            await asyncio.sleep(0.0005)
        if landed():
            break
        sent.append((t_cmd, clock["t"] - t_arm))
        kind = cmd[0]
        if kind == "takeoff":
            await drone.action.set_takeoff_altitude(float(cmd[1]))
            await drone.action.takeoff()
        elif kind == "goto":
            n, e, alt, spd = cmd[1:5]
            await drone.action.goto_location(lat0 + n * m_lat, lon0 + e * m_lon, amsl0 + alt, float("nan"))
            await drone.action.set_current_speed(float(spd))
        elif kind == "hold":
            await drone.action.hold()
        elif kind == "rtl":
            await drone.action.return_to_launch()
        elif kind == "land":
            await drone.action.land()
        elif kind == "noop":                     # "no action": the drone keeps doing what it was doing
            pass
        else:
            raise ValueError(f"unknown command {cmd}")
    stage["s"] = "fly_to_end"
    while clock["t"] - t_arm < t_end and not landed():
        await asyncio.sleep(0.005)
    if landed():
        await asyncio.sleep(1.0)              # let the logger close the file
    tracker.cancel(); arm_tracker.cancel()
    return t_arm, sent, dump, (landed(), t_end)


def _extract(workdir: str, t_arm: float, pad_to: float | None = None):
    """pad_to: the drone landed and disarmed before the end of the horizon (PX4 stops logging at disarm), so the
    trace is extended to pad_to: same position, zero velocity, same attitude, motors off."""
    from pyulog import ULog
    f = sorted(glob.glob(f"{workdir}/log/*/*.ulg"))[-1]
    u = ULog(f)
    g = u.get_dataset("vehicle_local_position_groundtruth").data
    t = g["timestamp"] * 1e-6 - t_arm
    keep = t >= 0
    pos = np.stack([g["x"], g["y"], g["z"]], 1)[keep]
    vel = np.stack([g["vx"], g["vy"], g["vz"]], 1)[keep]
    m = u.get_dataset("actuator_motors").data
    mt = m["timestamp"] * 1e-6 - t_arm
    mk = mt >= 0
    motors = np.stack([m[f"control[{i}]"] for i in range(4)], 1)[mk]
    # 10 Hz grid for stored traces (X1)
    tk, mtk = t[keep], mt[mk]
    t_last = tk[-1] if len(tk) else 0.0
    tg = np.arange(0.0, max(t_last, pad_to or 0.0) + 1e-9, GRID_DT) if len(tk) else np.zeros(0)
    a = u.get_dataset("vehicle_attitude_groundtruth").data
    ta = a["timestamp"] * 1e-6 - t_arm
    q = _interp(tg, ta, np.stack([a[f"q[{i}]"] for i in range(4)], 1))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    try:
        h = u.get_dataset("hover_thrust_estimate").data
        hover = _zoh(tg, h["timestamp"] * 1e-6 - t_arm, h["hover_thrust"])
    except (IndexError, KeyError, ValueError):
        hover = np.full(len(tg), np.nan)
    grid = {"t": tg, "pos": _interp(tg, tk, pos), "vel": _interp(tg, tk, vel), "q": q,
            "u": _zoh(tg, mtk, motors) if len(mtk) else np.zeros((len(tg), 4)), "hover": hover}
    after = tg > t_last + 1e-9
    if after.any():                                   # landed and disarmed: on the ground, motors off
        grid["vel"][after] = 0.0
        grid["u"][after] = 0.0
    return tk, pos, vel, mtk, motors, grid


def run_job(args) -> Result:
    slot, job = args
    slot += SLOT_BASE
    if slot > 39:
        raise ValueError("slot > 39: PX4 offboard ports would overlap (see setup_linux.sh patch)")
    workdir = os.path.join(RUN_ROOT, f"slot{slot}")
    w0 = time.time()
    p = None
    try:
        stage = {"s": "launch"}
        p = _launch(slot, workdir, job.seed)
        t_arm, sent, dump, (did_land, t_end) = asyncio.run(asyncio.wait_for(
            _fly(slot, job, stage), flight_timeout((job.history[-1][0] if job.history else 0.0) + job.horizon_s)))
        # Stop the logger first: it writes out everything still buffered and closes the ULog. Under load the logger
        # can lag several wall seconds (tens of simulated seconds at 10x), and a plain shutdown drops that tail.
        try:
            subprocess.run([f"{PX4_BUILD}/bin/px4-logger", "--instance", str(slot), "stop"], cwd=workdir,
                           timeout=60, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            pass
        os.killpg(p.pid, signal.SIGINT)
        try:
            p.wait(timeout=20)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
        t, pos, vel, mt, motors, grid = _extract(workdir, t_arm, pad_to=t_end if did_land else None)
        return Result(job.tag, True, t=t, pos=pos, vel=vel, mt=mt, motors=motors, wall_s=time.time() - w0, sent=sent,
                      grid=grid, params_dump=dump)
    except Exception as ex:  # noqa: BLE001 — a failed job is reported, not raised, so a batch survives
        where = locals().get("stage", {}).get("s", "launch")
        try:   # keep the PX4 console log of a failed flight (the slot folder is wiped at the next launch)
            os.makedirs(FAIL_LOG_DIR, exist_ok=True)
            shutil.copy(os.path.join(workdir, "px4.log"),
                        os.path.join(FAIL_LOG_DIR, f"{time.strftime('%H%M%S')}_slot{slot}_{job.tag}_{where}.log"))
        except Exception:  # noqa: BLE001
            pass
        return Result(job.tag, False, error=f"{ex!r} at {where} after {time.time() - w0:.0f} s", wall_s=time.time() - w0)
    finally:
        if p is not None and p.poll() is None:
            os.killpg(p.pid, signal.SIGKILL)
        _clear_slot(slot)


def run_many(jobs: list[Job], workers: int = 2) -> list[Result]:
    """Run jobs on `workers` simulator slots in parallel; results in job order."""
    with Pool(workers) as pool:
        out = []
        for i in range(0, len(jobs), workers):
            batch = [(s, j) for s, j in enumerate(jobs[i:i + workers])]
            out.extend(pool.map(run_job, batch))
        return out
