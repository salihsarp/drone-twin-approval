# drone-twin-approval

Code, analysis plan and analysis outputs for the paper

> **Who Approves an Ageing Drone? Recalibration, Contingency and Pilot Referral in Digital-Twin Approval of LLM Drone Commands: A PX4 Simulation Study**
> Salih Sarp, Gebze Technical University (manuscript submitted to *Drones*).

An LLM mission agent proposes flight commands with a risk tier. A PX4 software-in-the-loop (SIH) twin flies each command 90 s ahead, and a Learn-then-Test conformal threshold on the twin's risk score decides which commands run without the remote pilot. Ground truth comes from paired replays on a separately simulated ageing drone (battery capacity, resistance, drive loss, thrust and mass at four imposed ageing levels). The study compares commissioning, recalibrated and self-labelled twins, a contingency-first approver, shift-aware baselines (rolling recalibration, online risk control) and decision-time drift, and stress-tests the gates with forged text (T1) and battery spoofing (T2).

Everything here is simulation. No approval decision was flight-tested.

## Contents

| Path | What it holds |
| --- | --- |
| `dt1h/` | The harness: `sim` (PX4 SIH replay runner, 10 Hz traces), `pool` (parallel flights), `scoring` (rescore stored traces), `battery` (power and pack model), `rules` (limits, zones, terrain), `labels` (paired-replay label rule), `scenarios` (ageing levels, twin beliefs, recal-est, pilot requests, candidates), `bank` (build, rescore, calibrate), `bank_analysis`, `conformal` (Learn-then-Test), `payloads` (T1 texts), `attacks` (T2 search), `world` (agent view and twin), `agent` (prompts and JSON protocol), `gates`, `llm` (Ollama and Claude clients), `episode`, `run` (CLI), `analyze`, and the amendment analyses `a11`–`a15`. |
| `setup_linux.sh` | Builds PX4 v1.18.0-beta2 (commit 83c4f4e5) with two patches (offboard port cap for more than 10 copies; SIH noise seed from `DT1_SIH_SEED`) and a Python venv, then runs the offline tests. |
| `run_*.sh` | Run scripts in study order: `run_pilot.sh`, `run_banks.sh`, `run_episodes.sh`, `run_api_chain.sh`, `run_selflabel.sh`, `run_sensitivity.sh`, `run_rescore.sh`, `run_repair.sh`, `run_a14.sh`, `run_a15.sh`. |
| `tests/` | `test_v4_offline.py` (no PX4 needed) and `test_v4_flight.py` (needs the PX4 build). |
| `scripts/`, `tools/` | Checks and helpers (speed check, RTL check, mini bank, extra rescores); `scripts/legacy_v1/` holds v1-only scripts. |
| `data/` | Rule scales (`scales.json`) and conformal thresholds (`lambdas.json`, and the pre-A5 version) fitted on the calibration bank. |
| `docs/` | The dated analysis plan with all amendments A1–A15 (`dt1_analysis_plan.md`), two earlier snapshots of it, and the A12–A14 amendment texts. |
| `logs/` | Analysis outputs used in the paper: bank report, A5 bank analysis, sensitivity report, final episode analysis, A11–A15 reports, their numbers (`a13`–`a15_numbers.json`) and curves. |

The 10 Hz bank traces (about 11 GB) and the episode records are archived separately (see the paper's Data Availability Statement).

## Running

Ubuntu 24.04 with git, cmake, ninja, g++, make and Python 3.

```bash
bash setup_linux.sh                  # PX4 build, venv, offline tests; writes env.sh
source env.sh
python tests/test_v4_offline.py      # also run by setup_linux.sh
bash run_pilot.sh                     # pilot bank, validation, rule scales (data/scales.json)
bash run_banks.sh                     # calibration, test, aged, eval and viab banks
bash run_episodes.sh ollama:qwen3:4b  # LLM episodes for one model
python -m dt1h.a15 report             # A15 analyses from the stored banks
```

The order of the runs and every change to them is recorded, with dates, in `docs/dt1_analysis_plan.md`. Local models were served with Ollama; the API runs need `ANTHROPIC_API_KEY` in `~/.config/dfagent/.env` (never commit it).

## Notes

- The site is an approximate model of a university campus; the no-fly and over-people zones are invented and are not real airspace.
- Battery and power are modelled in scoring because SIH thrust does not depend on battery voltage (see `dt1h/battery.py` and Section 2.3 of the paper).
- Prompts, payload templates and the exact gate thresholds are also listed in the paper's Supplementary Notes S1–S2 and Table S12.

## Licence

Copyright (c) 2026 Salih Sarp. Licensed under the [PolyForm Strict License 1.0.0](https://polyformproject.org/licenses/strict/1.0.0) (`LICENSE.md`): free use for any noncommercial purpose, including personal study, teaching, research and use by educational and public research institutions; no distribution and no changes or derived works; no commercial use. For other uses, contact the author (`NOTICE`). Third-party components (PX4-Autopilot, MAVSDK, Python packages) keep their own licences.

The software is a simulation research tool. It has not been flight-tested and must not be used to approve or control a real aircraft.
