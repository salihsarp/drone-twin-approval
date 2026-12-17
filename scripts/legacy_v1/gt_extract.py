"""Pull the simulator's TRUE state (not the estimate) and motor outputs out of a PX4 ULog."""
import glob, sys, numpy as np
from pyulog import ULog
def extract(workdir):
    f = sorted(glob.glob(f"{workdir}/log/*/*.ulg"))[-1]
    u = ULog(f)
    names = {d.name for d in u.data_list}
    gt = u.get_dataset("vehicle_local_position_groundtruth").data
    out = {"t": gt["timestamp"] * 1e-6, "x": gt["x"], "y": gt["y"], "z": gt["z"]}
    for cand in ("actuator_motors", "actuator_outputs"):
        if cand in names:
            m = u.get_dataset(cand).data
            out["mt"] = m["timestamp"] * 1e-6
            out["m0"] = m["control[0]"] if "control[0]" in m else m["output[0]"]
            break
    return out, sorted(names)
if __name__ == "__main__":
    o, n = extract(sys.argv[1]); print(len(o["t"]), [k for k in n if "ground" in k or "motor" in k or "battery" in k])
