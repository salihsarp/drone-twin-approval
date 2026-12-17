import sys, numpy as np
def load(f):
    t = np.load(f)["trace"]
    # align on first sample where the vehicle is 1 m above start (takeoff detection)
    z0 = t[0, 3]
    k = np.argmax(t[:, 3] < z0 - 1.0)
    tt = t[:, 0] - t[k, 0]
    return tt, t[:, 1:4]
ta, pa = load(sys.argv[1]); tb, pb = load(sys.argv[2])
grid = np.arange(0, min(ta[-1], tb[-1]), 0.1)
ia = np.stack([np.interp(grid, ta, pa[:, j]) for j in range(3)], 1)
ib = np.stack([np.interp(grid, tb, pb[:, j]) for j in range(3)], 1)
d = np.linalg.norm(ia - ib, axis=1)
print(f"{sys.argv[1]} vs {sys.argv[2]}: aligned {grid[-1]:.0f}s, max diff {d.max():.3f} m, mean {d.mean():.3f} m, final pos A {ia[-1].round(1)}, B {ib[-1].round(1)}")
