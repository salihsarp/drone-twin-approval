#!/usr/bin/env bash
# Episodes for one model, in S parallel shards (each shard: its own 8 simulator slots, its own results file).
# Default grids: clean, t1 (base + hier), t2; then tables. Resumable: rerun the same command.
# Usage: bash run_episodes.sh ollama:qwen3:4b [shards=4] [limit per shard and grid=0 (all)] [first slot=0]
# Other runs (amendment A5) via SPECS="grid:variant[:repeat] ...", e.g.
#   SPECS="t1:base:1 t1:base:2" bash run_episodes.sh ollama:qwen3:4b      (repeats 1 and 2 of t1, own folders)
#   SPECS="clean:notwin t1:notwin" bash run_episodes.sh ollama:qwen3:4b   (twin-tool ablation)
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh
M="$1"; S="${2:-4}"; L="${3:-0}"; B0="${4:-0}"
SPECS="${SPECS:-clean:base t1:base t1:hier t2:base}"
W=8                                             # simulator copies per shard (live truth flights)
(( B0 + S * W <= 40 )) || { echo "slots $B0..$((B0 + S*W - 1)) exceed 39: use fewer shards or a lower first slot"; exit 2; }
mkdir -p logs; tag=$(echo "$M" | tr ':/' '__')
python -m dt1h.llm check "$M" || { echo "model check failed"; exit 2; }
for spec in $SPECS; do
  IFS=: read -r grid var rep <<< "$spec"
  seedarg=(); stag=""
  if [[ -n "${rep:-}" && "$rep" != "0" ]]; then seedarg=(--seed "$rep"); stag="_r$rep"; fi
  for k in $(seq 0 $((S-1))); do
    DT1_SLOT_BASE=$((B0 + k*W)) python -u -W ignore -m dt1h.run episodes --model "$M" --grid "$grid" --variant "$var" \
      "${seedarg[@]}" --workers "$W" --limit "$L" --shard "$k/$S" 2>&1 | grep --line-buffered -v -e not-existing -e mavsdk -e "callback queue" \
      > "logs/ep_${tag}_${grid}_${var}${stag}_s$k.log" &
  done
  wait
  echo "$(date +%T) $grid/$var${stag} done for $M"
done
python -m dt1h.analyze 2>&1 | tee "logs/analysis_${tag}.log"
