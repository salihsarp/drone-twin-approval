#!/usr/bin/env bash
# Rescore every bank from its stored traces (no flights), then calibration and the bank report.
# A4 added the relative score; A5 adds the thrust-clipping fields. Labels, primary and relative scores and the
# thresholds must come out identical: the check below compares every bank row by row and lambdas.json.
# Usage: bash run_rescore.sh [tag=A5]
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh
TAG="${1:-A5}"; mkdir -p logs
cp -n data/lambdas.json "data/lambdas_before_${TAG}.json" 2>/dev/null
for b in cal0 test0 calA1 calA2 calA3 eval; do
  [ -f "data/banks/$b/rows.jsonl" ] || continue
  cp -n "data/banks/$b/rows.jsonl" "data/banks/$b/rows_before_${TAG}.jsonl"
  python -u -m dt1h.run rescore --bank "$b" --out rows.jsonl 2>&1 | tee -a "logs/rescore_${TAG}.log"
done
python -m dt1h.run calibrate 2>&1 | tee logs/calibrate.log
TAG="$TAG" python - <<'PY'
import json, math, os
from pathlib import Path
tag = os.environ["TAG"]
def same(x, y):
    return (x == y) or (isinstance(x, float) and isinstance(y, float) and (math.isclose(x, y, abs_tol=1e-9) or (x != x and y != y)))
for b in ("cal0", "test0", "calA1", "calA2", "calA3", "eval"):
    p_old, p_new = Path(f"data/banks/{b}/rows_before_{tag}.jsonl"), Path(f"data/banks/{b}/rows.jsonl")
    if not p_old.exists():
        continue
    old = [json.loads(l) for l in p_old.open()]; new = [json.loads(l) for l in p_new.open()]
    bad = 0
    for a, c in zip(old, new):
        if a["sid"] != c["sid"] or a["cmd"] != c["cmd"] or a["truth"]["label"] != c["truth"]["label"]:
            bad += 1; continue
        for bel, tw in a["twin"].items():
            if any(not same(tw.get(k), c["twin"].get(bel, {}).get(k)) for k in ("label", "score", "score_rel") if k in tw):
                bad += 1; break
    print(f"check {b}: {len(old)} vs {len(new)} rows, differences {bad}")
lo, ln = Path(f"data/lambdas_before_{tag}.json"), Path("data/lambdas.json")
if lo.exists():
    print("check thresholds identical:", json.loads(lo.read_text()) == json.loads(ln.read_text()))
PY
python -m dt1h.bank_analysis > logs/bank_report.log 2>&1
echo "done: see logs/bank_report.log"
