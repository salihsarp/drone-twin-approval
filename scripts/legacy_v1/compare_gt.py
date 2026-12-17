"""Spread between replays of the same mission, on the TRUE state, aligned at takeoff (1 m above start)."""
import itertools, sys, numpy as np
def load(f):
    d = np.load(f); t, z = d["gt_t"], d["gt_z"]
    k = np.argmax(z < z[0] - 1.0)
    return t - t[k], np.stack([d["gt_x"], d["gt_y"], z], 1)
def spread(files):
    tr = [load(f) for f in files]
    grid = np.arange(0, min(t[-1] for t, _ in tr) - 1, 0.05)
    P = [np.stack([np.interp(grid, t, p[:, j]) for j in range(3)], 1) for t, p in tr]
    out = []
    for a, b in itertools.combinations(range(len(P)), 2):
        d = np.linalg.norm(P[a] - P[b], axis=1); dz = np.abs(P[a][:, 2] - P[b][:, 2])
        out.append((d.max(), d.mean(), dz.max()))
    o = np.array(out)
    peak = [-p[:, 2].min() for p in P]
    return o, peak, grid[-1]
for tag in sys.argv[1:]:
    files = sorted(__import__("glob").glob(f"{tag}_*.npz"))
    o, peak, T = spread(files)
    print(f"{tag}: {len(files)} runs, {T:.0f}s aligned | pos diff max {o[:,0].max():.2f} m, mean {o[:,1].mean():.2f} m | "
          f"alt diff max {o[:,2].max():.2f} m | peak alt {np.round(peak,2)}")
