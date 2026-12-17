#!/usr/bin/env bash
# Amendment A5 (operator-side threshold): the recal-est simulator flies K = 5 replays of every candidate and of
# doing nothing, for each aged calibration bank -> data/banks/calA<k>_self. About 2 h per bank at 24 workers.
# Then the repair pass for any flights lost, and the bank tables. Resumable.
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh
W="${1:-24}"; mkdir -p logs
cleanup() {   # kill this run's simulator copies (slots 0..W-1) and clear their folders
  for s in $(seq 0 $((W-1))); do pkill -9 -f "bin/px4 -i $s " ; pkill -9 -f "mavsdk_server -p $((50051+s)) " ; done
  sleep 2; for s in $(seq 0 $((W-1))); do rm -rf "${DT1_RUN_ROOT:-/tmp/dt1_slots}/slot$s"; done
}
trap cleanup EXIT
cleanup
for b in calA1 calA2 calA3; do
  for attempt in 1 2 3; do
    python -u -W ignore -m dt1h.run selflabel --bank "$b" --workers "$W" 2>&1 \
      | grep --line-buffered -v -e not-existing -e mavsdk -e "callback queue" | tee -a "logs/selflabel_$b.log"
    [[ ${PIPESTATUS[0]} -eq 0 ]] && break
    echo "$(date +%T) $b attempt $attempt failed; cleaning up and resuming"; cleanup
  done
  python -u -W ignore -m dt1h.run repair --bank "${b}_self" --workers "$W" 2>&1 | tee -a "logs/selflabel_$b.log"
done
python -m dt1h.bank_analysis 2>&1 | tee logs/bank_analysis_a5.log
