#!/usr/bin/env bash
# Amendment A14: fly the held-out viable-state bank (resumable: rerun the same command), then write the report.
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh
W="${1:-24}"
mkdir -p logs
cleanup() {   # this run's simulator copies (slots 0..W-1) only
  for s in $(seq 0 $((W-1))); do pkill -9 -f "bin/px4 -i $s " ; pkill -9 -f "mavsdk_server -p $((50051+s)) " ; done
  sleep 2; for s in $(seq 0 $((W-1))); do rm -rf "${DT1_RUN_ROOT:-/tmp/dt1_slots}/slot$s"; done
}
trap cleanup EXIT
f() { grep --line-buffered -v -e not-existing -e mavsdk -e "^  To " -e "^  from mavsdk" ; }
cleanup
for attempt in 1 2 3 4 5; do
  if python -u -W ignore -m dt1h.a14 bank --workers "$W" 2>&1 | f | tee -a logs/bank_viab.log; then break; fi
  echo "$(date +%T) viab bank stopped with an error (attempt $attempt); cleaning up and resuming" | tee -a logs/bank_viab.log
  cleanup
done
python -m dt1h.a14 report 2>&1 | tee logs/a14_run.log
echo "A14 DONE $(date +%T)" | tee -a logs/bank_viab.log
