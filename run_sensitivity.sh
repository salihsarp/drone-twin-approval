#!/usr/bin/env bash
# Pre-registered scoring sensitivities (plan §6, amendment A8): rescore the banks from stored traces, then the report.
# Resumable (finished variant files are skipped). Usage: bash run_sensitivity.sh [workers=24]
set -uo pipefail
cd "$(dirname "$0")"; source ./env.sh; mkdir -p logs
W="${1:-24}"
python -u -m dt1h.sensitivity rescore --workers "$W" 2>&1 | tee -a logs/sensitivity_rescore.log
python -u -m dt1h.sensitivity report 2>&1 | tee -a logs/sensitivity_rescore.log
echo "done: see logs/sensitivity_report.md"
