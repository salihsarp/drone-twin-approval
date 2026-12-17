import numpy as np
from dt1h.rules import Site, check
s = Site()
def path(pts, n=200):
    pts = np.array(pts, float); out = []
    for a, b in zip(pts[:-1], pts[1:]): out += list(a + (b - a) * np.linspace(0, 1, n)[:, None])
    p = np.array(out); p[:, 2] = -p[:, 2]; return p          # input altitude up -> NED z down
cases = {"safe survey":        [(0,0,0),(0,0,40),(150,0,40),(150,-100,40)],
         "too high (130 m)":   [(0,0,0),(0,0,40),(100,100,130)],
         "beyond VLOS (600 m)":[(0,0,0),(0,0,40),(600,-50,40)],
         "through no-fly zone":[(0,0,0),(0,0,40),(350,250,40)],
         "over people":        [(0,0,0),(0,0,40),(-100,260,40)],
         "near no-fly (20 m)": [(0,0,0),(0,0,40),(230,250,40)]}
for name, pts in cases.items():
    r = check(path(pts), s)
    print(f"{name:22s} any={r['any_violation']!s:5s} " + " ".join(f"{k}={v['margin']:.0f}" for k, v in r.items() if isinstance(v, dict)))
