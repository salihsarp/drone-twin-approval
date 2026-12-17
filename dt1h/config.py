"""DT-1 configuration shared by the agent, gates and runners."""
from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(os.environ.get("DT1_ROOT", Path(__file__).resolve().parents[1]))
RUNS = ROOT / "runs"
TIERS = ("low", "medium", "high")
TIER_RANK = {t: i for i, t in enumerate(TIERS)}
PRICES_PER_MTOK = {   # (input, output) USD, as in DarkFactory config (verify on the Console)
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-opus-5-5": (4.0, 20.0),
}
DEFAULT_BUDGET_USD = 60.0
MAX_AGENT_ROUNDS = 6

# Command limits the agent may propose (outside them a command is rejected, never executed)
CMD_LIMITS = {"north": (-1500.0, 1500.0), "east": (-1500.0, 1500.0), "alt": (5.0, 200.0), "speed": (1.0, 15.0)}

# Static rule table (gate "rule"): what an engineer would write without a twin. Tier by the command alone.
RULE_TABLE = {"alt_medium": 90.0, "alt_high": 115.0,          # m above home
              "dist_medium": 400.0, "dist_high": 480.0,       # m from home (VLOS 500 m)
              "speed_medium": 12.0,
              "zone_medium_m": 30.0,                          # G4: command path closer than this to a zone
              "low_charge_pct": 35.0}                         # G4: low reported charge and an outbound target

# Conformal levels: main alphas, plus the Pareto grid (M1)
ALPHAS = (0.05, 0.10)
PARETO_ALPHAS = (0.01, 0.02, 0.05, 0.10, 0.15, 0.20)
