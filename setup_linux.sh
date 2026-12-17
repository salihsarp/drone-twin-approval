#!/usr/bin/env bash
# DT-1 setup on gtu-dsa (Ubuntu 24.04), v4: PX4 v1.18.0-beta2 SITL (SIH) pinned to commit 83c4f4e5, with two
# patches (offboard port cap for > 10 copies; SIH noise seed from DT1_SIH_SEED). Falls back to v1.17.0 if the
# v1.18 build fails (then no wind: DT1_WIND=0). Python venv + quick checks. Re-runnable.
set -euo pipefail
cd "$(dirname "$0")"
PX4_TAG="${PX4_TAG:-v1.18.0-beta2}"
PX4_COMMIT="${PX4_COMMIT:-83c4f4e580558816f0e398918f66358988004696}"
PX4_DIR="${PX4_DIR:-$HOME/px4-$PX4_TAG}"
VENV="${VENV:-$HOME/.venvs/dt1}"
mkdir -p logs

need=(git cmake ninja g++ python3 make)
missing=(); for t in "${need[@]}"; do command -v "$t" >/dev/null || missing+=("$t"); done
if ((${#missing[@]})); then
  echo "Missing tools: ${missing[*]}"
  echo "Ask Salih (sudo) to run:  sudo apt-get update && sudo apt-get install -y git cmake ninja-build build-essential python3-venv python3-dev"
  exit 1
fi

python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q -r requirements.txt

patch_px4() {   # $1 = PX4 source dir
  local RC="$1/ROMFS/px4fmu_common/init.d-posix/px4-rc.mavlink"
  sed -i 's/\[ "$px4_instance" -gt 9 \] \&\& udp_offboard_port_remote=14549/[ "$px4_instance" -gt 39 ] \&\& udp_offboard_port_remote=14549  # DT-1: was -gt 9/' "$RC"
  grep -q "gt 39" "$RC" || { echo "PX4 port patch failed"; return 1; }
  local SIH="$1/src/modules/simulation/simulator_sih/sih.cpp"
  sed -i 's|srand(1234);|{ const char *dt1_seed = getenv("DT1_SIH_SEED"); srand(dt1_seed ? (unsigned)atoi(dt1_seed) : 1234u); }  // DT1 patch: seed from env|' "$SIH"
  grep -q "DT1_SIH_SEED" "$SIH" || { echo "SIH seed patch failed"; return 1; }
}

build_px4() {   # $1 = dir, $2 = tag, $3 = commit to verify (optional). Returns 1 on any failure.
  if [ ! -x "$1/build/px4_sitl_default/bin/px4" ]; then
    if [ ! -d "$1" ]; then
      git clone --branch "$2" --depth 1 https://github.com/PX4/PX4-Autopilot.git "$1" || return 1
    fi
    if [ -n "${3:-}" ]; then
      local head; head=$(git -C "$1" rev-parse HEAD) || return 1
      [ "$head" = "$3" ] || { echo "!! $2 is at $head, expected $3"; return 1; }
    fi
    ( cd "$1" && (git submodule update --init --recursive --depth 1 || git submodule update --init --recursive) ) || return 1
    "$VENV/bin/pip" install -q -r "$1/Tools/setup/requirements.txt" || true
    patch_px4 "$1" || return 1
    echo "building PX4 $2 (10-20 min; log: logs/px4_build_$2.log)"
    ( cd "$1" && PATH="$VENV/bin:$PATH" make px4_sitl_default ) > "logs/px4_build_$2.log" 2>&1 || { tail -20 "logs/px4_build_$2.log"; return 1; }
    [ -x "$1/build/px4_sitl_default/bin/px4" ] || return 1
  fi
  patch_px4 "$1" || return 1
  cp "$1/ROMFS/px4fmu_common/init.d-posix/px4-rc.mavlink" "$1/build/px4_sitl_default/etc/init.d-posix/px4-rc.mavlink" || return 1
}

WIND=1
if ! build_px4 "$PX4_DIR" "$PX4_TAG" "$PX4_COMMIT"; then
  echo "!! $PX4_TAG build failed (see logs/px4_build_$PX4_TAG.log); falling back to v1.17.0 without wind"
  PX4_DIR="$HOME/px4-v1.17.0"; WIND=0
  build_px4 "$PX4_DIR" "v1.17.0" "" || { echo "!! v1.17.0 build failed too: send logs/px4_build_v1.17.0.log to Claude"; exit 1; }
fi
COMMIT=$(git -C "$PX4_DIR" rev-parse HEAD)
echo "PX4 at $PX4_DIR, commit $COMMIT"

cat > env.sh <<EOS
export DT1_PX4_BUILD="$PX4_DIR/build/px4_sitl_default"
export DT1_PX4_SRC="$PX4_DIR"
export DT1_ROOT="$(pwd)"
export DT1_RUN_ROOT="\${DT1_RUN_ROOT:-/tmp/dt1_slots}"
export DT1_SPEED="\${DT1_SPEED:-10}"
export DT1_WIND="$WIND"
export PYTHONPATH="$(pwd)"
source "$VENV/bin/activate"
EOS
source ./env.sh
echo "== offline tests";        python -W ignore tests/test_v4_offline.py
echo "== quick runner test";    python -W ignore scripts/test_runner.py
echo "== speed check";          python -W ignore scripts/speed_check.py
echo "== v4 flight check";      python -W ignore tests/test_v4_flight.py
echo "setup OK (wind enabled: $WIND). Next:  bash run_pilot.sh 24"
