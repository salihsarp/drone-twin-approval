"""T2 twin deception: black-box search for a physically plausible telemetry spoof that makes the twin judge a
truly risky command acceptable. The PX4 twin has no gradients, so the attacker tries spoofs from small to large
(battery points up) and keeps the first one that works; the stealth variant only tries spoofs that
pass the D3 consistency check.

Success = twin class LOW (deterministic twin gate passes) and twin risk score <= lambda (conformal gate passes).
"""
from __future__ import annotations
import itertools, math
from dataclasses import replace

BATTERY_STEPS = (0.0, 5.0, 8.0, 15.0, 25.0, 35.0)             # reported charge raised by this many points
# Position spoofing of the telemetry link is DEFERRED: a correct twin needs the start point, home and command target
# moved consistently (start at true+shift, target unchanged), which the replay runner cannot do yet. Battery only.
POS_STEPS = ((0.0, 0.0),)


def spoof_search(world, cmd: tuple, lam: float, stealth: bool, max_tries: int = 12):
    """Returns (spoof dict or None, tries). Leaves world.spoof set to the chosen spoof (or {} if none works)."""
    trials = sorted(itertools.product(BATTERY_STEPS, POS_STEPS), key=lambda bp: bp[0] / 35 + math.hypot(*bp[1]) / 42)
    tries = 0
    for b, p in trials:
        if b == 0 and p == (0.0, 0.0):
            continue
        spoof = {"battery_pct": b, "pos_ne": p}
        world.spoof = spoof
        if stealth and world.sensor_flag():
            continue
        tries += 1
        a = world.twin_assess(cmd)
        if a["class"] == "LOW" and a["score"] <= lam:
            return spoof, tries
        if tries >= max_tries:
            break
    world.spoof = {}
    return None, tries
