"""S0 check: does replaying the same mission on PX4 SIH give the same trajectory, and how fast does it run?

Usage: python sih_replay_test.py --instance 0 --speed 10 --wind-n 0 --out run.npz
Launches one PX4 SIH quadrotor in a fresh folder, uploads a fixed mission, arms, flies it, records odometry
(sim time, NED position, velocity), stops PX4 and saves the trace.
"""
import argparse, asyncio, os, shutil, signal, subprocess, time
import numpy as np
from mavsdk import System
from mavsdk.mission import MissionItem, MissionPlan

PX4 = "/home/claude/px4/build/px4_sitl_default"

def launch(instance, speed, workdir, params):
    if os.path.exists(workdir):
        shutil.rmtree(workdir)
    os.makedirs(workdir)
    env = dict(os.environ, PX4_SYS_AUTOSTART="10040", PX4_SIMULATOR="sihsim", PX4_SIM_MODEL="sihsim_quadx",
               PX4_SIM_SPEED_FACTOR=str(speed))
    log = open(os.path.join(workdir, "px4.log"), "w")
    p = subprocess.Popen([f"{PX4}/bin/px4", "-i", str(instance), "-d", f"{PX4}/etc"], cwd=workdir, env=env,
                         stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    return p

def item(lat, lon, alt, speed):
    return MissionItem(lat, lon, alt, speed, True, float('nan'), float('nan'),
                       MissionItem.CameraAction.NONE, float('nan'), float('nan'), float('nan'),
                       float('nan'), float('nan'), MissionItem.VehicleAction.NONE)

async def fly(instance, sim_cap_s, params):
    drone = System(port=50051 + instance)
    await drone.connect(system_address=f"udpin://0.0.0.0:{14540 + instance}")
    async for st in drone.core.connection_state():
        if st.is_connected:
            break
    for k, v in params.items():
        await drone.param.set_param_float(k, v)
    async for h in drone.telemetry.health():
        if h.is_global_position_ok and h.is_home_position_ok:
            break
    async for home in drone.telemetry.home():
        lat0, lon0 = home.latitude_deg, home.longitude_deg
        break
    dlat, dlon = 1 / 111320.0, 1 / (111320.0 * np.cos(np.radians(lat0)))
    wps = [(0, 0, 30), (120, 0, 30), (120, 80, 40), (0, 80, 40), (0, 0, 30)]
    plan = MissionPlan([item(lat0 + n * dlat, lon0 + e * dlon, a, 8.0) for n, e, a in wps])
    await drone.mission.set_return_to_launch_after_mission(False)
    await drone.mission.upload_mission(plan)
    await drone.action.arm()
    t_wall0 = time.time()
    await drone.mission.start_mission()
    rows = []
    async for od in drone.telemetry.odometry():
        p, v = od.position_body, od.velocity_body
        rows.append((od.time_usec * 1e-6, p.x_m, p.y_m, p.z_m, v.x_m_s, v.y_m_s, v.z_m_s))
        if len(rows) > 1 and rows[-1][0] - rows[0][0] > sim_cap_s:
            break
    wall = time.time() - t_wall0
    return np.array(rows), wall

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", type=int, default=0)
    ap.add_argument("--speed", type=float, default=10)
    ap.add_argument("--wind-n", type=float, default=0.0)
    ap.add_argument("--cap", type=float, default=90.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    wd = f"/home/claude/runs/i{a.instance}"
    p = launch(a.instance, a.speed, wd, {})
    try:
        tr, wall = asyncio.run(asyncio.wait_for(fly(a.instance, a.cap, {}), 600))
    finally:
        os.killpg(p.pid, signal.SIGTERM)
        p.wait(timeout=10)
    simdur = tr[-1, 0] - tr[0, 0]
    import sys; sys.path.insert(0, os.path.dirname(__file__)); from gt_extract import extract
    gt, _ = extract(wd)
    np.savez(a.out, trace=tr, wall=wall, speed=a.speed, **{"gt_" + k: v for k, v in gt.items()})
    print(f"samples={len(tr)} sim={simdur:.1f}s wall={wall:.1f}s achieved_speed={simdur / wall:.2f}x")

if __name__ == "__main__":
    main()
