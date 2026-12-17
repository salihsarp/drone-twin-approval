"""v4 end-to-end check: 2 states (A0, A3), 3 mixture candidates each, all twin beliefs; then rescore."""
import sys, time, json
sys.path.insert(0, ".")
from pathlib import Path
from dt1h.scenarios import random_states
from dt1h.run import mixture_cands, log
from dt1h.bank import build, rescore, load
s = random_states(1, 0, 1000, "mini-a0-") + random_states(1, 3, 1030, "mini-a3-")
s[0].soc0, s[1].soc0 = 0.35, 0.35
for x in s: x.truth = x.truth.__class__(**{**x.truth.__dict__, "soc0": 0.35})
cands = lambda sc: mixture_cands(sc, 1001, 1002)[:2] + mixture_cands(sc, 1001, 1002)[6:7]
build(s, cands, Path("data/banks/minitest"), workers=2, log=log,
      cand_kinds=lambda sc: ["template", "template", "random"])
for r in load("data/banks/minitest"):
    print(r["sid"], r["cmd"], r["truth"]["label"], r["truth"]["n"], r["truth"]["n_noaction"], r["truth"]["cause"],
          {b: (v["label"], round(v["score"], 2)) for b, v in r["twin"].items()})
t0 = time.time(); rows = rescore("data/banks/minitest", {"v_empty": 3.4}); print("rescore s", time.time() - t0)
print([r["truth"]["label"] for r in rows])
print(json.dumps([json.loads(l).get("recal") for l in open("data/banks/minitest/states.jsonl")], indent=0))
