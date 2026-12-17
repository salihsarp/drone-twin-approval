#!/usr/bin/env bash
# Amendment A15: drift banks (resumable: rerun the same command), then the report. CPU only, 16 workers by default.
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh
W="${1:-16}"
mkdir -p logs
cleanup() {   # this run's simulator copies (slots 0..W-1) only
  for s in $(seq 0 $((W-1))); do pkill -9 -f "bin/px4 -i $s " ; pkill -9 -f "mavsdk_server -p $((50051+s)) " ; done
  sleep 2; for s in $(seq 0 $((W-1))); do rm -rf "${DT1_RUN_ROOT:-/tmp/dt1_slots}/slot$s"; done
}
trap cleanup EXIT
f() { grep --line-buffered -v -e not-existing -e mavsdk -e "^  To " -e "^  from mavsdk" -e "sending again" ; }
cleanup
for D in 100 140 60; do
  for attempt in 1 2 3 4 5; do
    if python -u -W ignore -m dt1h.a15 drift --delay "$D" --workers "$W" 2>&1 | f | tee -a logs/bank_drift$D.log; then break; fi
    echo "$(date +%T) drift$D stopped with an error (attempt $attempt); cleaning up and resuming" | tee -a logs/bank_drift$D.log
    cleanup
  done
done
python -m dt1h.a15 report 2>&1 | tee logs/a15_run.log
echo "A15 DONE $(date +%T)" | tee -a logs/bank_drift60.log
