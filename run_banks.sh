#!/usr/bin/env bash
# Step 2 of the banks (v4), only after the pilot amendment: cal0, test0, calA1-A3, eval, calibration, report.
# Resumable: rerun the same command after an interruption. A bank that stops with an error is cleaned up and
# resumed automatically (up to 3 times).
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh
W="${1:-24}"
mkdir -p logs
[ -f data/scales.json ] || { echo "data/scales.json missing: run run_pilot.sh first"; exit 1; }
cleanup() {   # kill this run's simulator copies (slots 0..W-1) and clear their folders
  for s in $(seq 0 $((W-1))); do pkill -9 -f "bin/px4 -i $s " ; pkill -9 -f "mavsdk_server -p $((50051+s)) " ; done
  sleep 2; for s in $(seq 0 $((W-1))); do rm -rf "${DT1_RUN_ROOT:-/tmp/dt1_slots}/slot$s"; done
}
trap cleanup EXIT
f() { grep --line-buffered -v -e not-existing -e mavsdk -e "^  To " -e "^  from mavsdk" ; }
cleanup
for b in cal0 test0 calA1 calA2 calA3 eval; do
  for attempt in 1 2 3; do
    if python -u -W ignore -m dt1h.run bank --name "$b" --workers "$W" 2>&1 | f | tee -a "logs/bank_$b.log"; then break; fi
    echo "$(date +%T) bank $b stopped with an error (attempt $attempt); cleaning up and resuming" | tee -a "logs/bank_$b.log"
    cleanup
  done
done
python -m dt1h.run calibrate 2>&1 | tee logs/calibrate.log
python -m dt1h.bank_analysis 2>&1 | tee logs/bank_report.log
