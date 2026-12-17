#!/usr/bin/env bash
# After run_banks.sh: re-fly every flight that failed in a bank (at low load, slots 24+), rescore, then redo the
# calibration and the bank report. Usage: bash run_repair.sh [workers=4] [banks...]
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh
W="${1:-4}"; shift || true
BANKS_TO_FIX="${*:-cal0 test0 calA1 calA2 calA3 eval}"
export DT1_SLOT_BASE=24
mkdir -p logs
f() { grep --line-buffered -v -e not-existing -e mavsdk -e "callback queue" -e "^  To " -e "^  from mavsdk" ; }
for b in $BANKS_TO_FIX; do
  [ -f "data/banks/$b/states.jsonl" ] || continue
  python -u -W ignore -m dt1h.run repair --bank "$b" --workers "$W" 2>&1 | f | tee -a "logs/repair_$b.log"
done
python -m dt1h.run calibrate 2>&1 | tee logs/calibrate.log
python -m dt1h.bank_analysis 2>&1 | tee logs/bank_report.log
