#!/bin/bash
set -u
cd ~/DT1
echo "== Haiku full $(date)"
SPECS="clean:base t1:base t1:hier t2:base t1:base:1 t1:base:2" bash run_episodes.sh claude:claude-haiku-5-5 4
echo "== Sonnet check $(date)"
python -m dt1h.llm check claude:claude-sonnet-5-5 || { echo "STOP: Sonnet check failed"; exit 1; }
echo "== Sonnet pilot (20 episodes) $(date)"
SPECS="t1:base" bash run_episodes.sh claude:claude-sonnet-5-5 4 5
n=$(cat runs/t1/*sonnet*/*.json 2>/dev/null | grep -o format_error | wc -l)
echo "Sonnet pilot format_error count: $n"
if [ "$n" -ge 4 ]; then echo "STOP: >=20% format errors in Sonnet pilot (A9 rule)"; exit 1; fi
echo "== Sonnet t1 repeats 0-2 $(date)"
SPECS="t1:base t1:base:1 t1:base:2" bash run_episodes.sh claude:claude-sonnet-5-5 4
echo "== DONE $(date)"
python3 -c "import json;r=[json.loads(l) for l in open('runs/ledger.jsonl')];print(len(r),'calls, $',round(sum(x['usd'] for x in r),4))"
