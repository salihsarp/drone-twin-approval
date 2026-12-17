#!/usr/bin/env bash
# Step 1 of the banks (v4): pilot bank (tuning only) + validation (K check, 10x repeat, 2x) + G2 scales + report.
# STOP after this: label rules, scales and estimator errors are frozen from the pilot (amendment) before cal0.
# Resumable: rerun the same command after an interruption.
set -euo pipefail
cd "$(dirname "$0")"; source ./env.sh
W="${1:-24}"
mkdir -p logs
f() { grep --line-buffered -v -e not-existing -e mavsdk -e "^  To " -e "^  from mavsdk" ; }
python -u -W ignore -m dt1h.run bank --name pilot --workers "$W" 2>&1 | f | tee -a logs/bank_pilot.log
python -u -W ignore -m dt1h.run validate --name kcheck --workers "$W" 2>&1 | f | tee -a logs/val_kcheck.log
python -u -W ignore -m dt1h.run validate --name repeat10 --workers "$W" 2>&1 | f | tee -a logs/val_repeat10.log
DT1_SPEED=2 python -u -W ignore -m dt1h.run validate --name speed2 --workers "$W" 2>&1 | f | tee -a logs/val_speed2.log
python -m dt1h.run scales 2>&1 | tee logs/scales.log
python -m dt1h.bank_analysis 2>&1 | tee logs/pilot_report.log
echo "Pilot done. Send logs/pilot_report.log to Salih; freeze thresholds (amendment) before run_banks.sh."
