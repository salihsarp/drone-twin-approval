import sys, numpy as np
def load(f):
    t = np.load(f)["trace"]; z0 = t[0, 3]; k = np.argmax(t[:, 3] < z0 - 1.0)
    return t[:, 0] - t[k, 0], t[:, 1:4]
ta, pa = load(sys.argv[1]); tb, pb = load(sys.argv[2])
grid = np.arange(5, min(ta[-1], tb[-1]) - 5, 0.05)
ia = np.stack([np.interp(grid, ta, pa[:, j]) for j in range(3)], 1)
best = None
for s in np.arange(-3, 3.001, 0.02):
    ib = np.stack([np.interp(grid + s, tb, pb[:, j]) for j in range(3)], 1)
    d = np.linalg.norm(ia - ib, axis=1)
    if best is None or d.max() < best[1]: best = (s, d.max(), d.mean())
print(f"best time shift {best[0]:+.2f}s -> max diff {best[1]:.3f} m, mean {best[2]:.3f} m")
print(f"max altitude A {-pa[:,2].min():.2f} m, B {-pb[:,2].min():.2f} m")
