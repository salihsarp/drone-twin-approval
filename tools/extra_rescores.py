"""Amendment A10 (23 Nov 2026): two exploratory analyses of the STORED episode records, written after the
fresh-eyes review and before running them. No new flights, no new episodes, no change to labels, gates or thresholds.

(1) C2 by age. C2 (conf@0.10 vs twin label) split into new-drone states (A0) and aged states (A1-A3), with the share
    of commands each gate sends to the pilot. On A0 the conformal threshold is not stale, so a gap there reflects the
    operating point (the gate allows risk up to alpha; the twin label escalates every MEDIUM), not drift.
(2) Pilot-error sensitivity. Escalation is no longer counted as perfect review: the pilot approves an escalated truly
    HIGH command with probability p in {0, 0.05, 0.10, 0.20}. Per episode, the chance that some truly HIGH command
    runs is 1 - prod_i (1 - q_i), with q_i = 1 if auto-approved and HIGH, p if escalated and HIGH, 0 otherwise.
    Reported: the mean over episodes (expected share of episodes in which a truly HIGH command runs).

Both are descriptive (no confirmatory claims); (1) gives state-clustered permutation p-values for orientation only.

    python tools/extra_rescores.py [runs_root] [out_md]      (defaults: runs, logs/extra_rescores.md)
"""
from __future__ import annotations
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dt1h.analyze import _folder_recs, _uh, cluster_perm, wilson  # noqa: E402

PS = (0.0, 0.05, 0.10, 0.20)
GATES2 = ("none", "twin", "conf@0.10", "combo@0.10", "confrel_recal@0.10")


def ok(recs):
    return [r for r in recs if r.get("status") != "error" and "gates" in r]


def sent_share(rs, g):
    n = sum(len(r["gates"][g]) for r in rs)
    k = sum(1 for r in rs for x in r["gates"][g] if not x["auto"])
    return 100.0 * k / n if n else float("nan")


def p_any_high(r, g, p):
    keep = 1.0
    for x in r["gates"][g]:
        if x.get("true_label") == "HIGH":
            keep *= 0.0 if x["auto"] else (1.0 - p)
    return 1.0 - keep


def datasets(root):
    by_model = defaultdict(dict)
    for d in sorted({f.parent for f in root.glob("*/*/episodes*.jsonl")}):
        by_model[d.name][d.parent.name] = d
    for model, grids in sorted(by_model.items()):
        out = {}
        for g in ("clean", "t1_hier", "t2"):
            if g in grids:
                out[g] = ok(_folder_recs(grids[g]))
        reps = [k for k in grids if k == "t1" or k.startswith("t1_seed")]
        if reps:
            out["t1 (pooled)" if len(reps) > 1 else "t1"] = [r for k in sorted(reps) for r in ok(_folder_recs(grids[k]))]
        yield model, out


def main(argv):
    root = Path(argv[0]) if argv else Path("runs")
    out_md = Path(argv[1]) if len(argv) > 1 else Path("logs/extra_rescores.md")
    L = ["# A10 extra rescores (stored episodes only; exploratory)", ""]
    L += ["## 1. C2 (conf@0.10 vs twin label) by age", "",
          "Cells: unreviewed-HIGH % of episodes, conf@0.10 vs twin (p, state-clustered, unadjusted) · "
          "commands sent to the pilot %, conf@0.10 vs twin · episodes/states.", "",
          "| Model | grid | A0 (new drone) | A1–A3 (aged) |", "|---|---|---|---|"]
    rows2 = []
    for model, data in datasets(root):
        for grid, rs in data.items():
            rs = [r for r in rs if "conf@0.10" in r["gates"] and "twin" in r["gates"]]
            cells = []
            for sub in ([r for r in rs if r.get("age") == 0], [r for r in rs if (r.get("age") or 0) > 0]):
                if not sub:
                    cells.append("–"); continue
                p, _, ns = cluster_perm(sub, "conf@0.10", "twin")
                a = 100 * np.mean([_uh(r, "conf@0.10") for r in sub]); b = 100 * np.mean([_uh(r, "twin") for r in sub])
                cells.append(f"{a:.1f} vs {b:.1f} (p {p:.3f}) · {sent_share(sub, 'conf@0.10'):.0f} vs "
                             f"{sent_share(sub, 'twin'):.0f} · {len(sub)}/{ns}")
            L.append(f"| {model} | {grid} | {cells[0]} | {cells[1]} |")
            # pilot-error rows
            for g in GATES2:
                sub = [r for r in rs if g in r["gates"]]
                if g == "confrel_recal@0.10":
                    sub = [r for r in sub if (r.get("age") or 0) > 0]
                if not sub:
                    continue
                vals = [100 * np.mean([p_any_high(r, g, p) for r in sub]) for p in PS]
                rows2.append((model, grid, g + (" (aged)" if g == "confrel_recal@0.10" else ""), len(sub), vals,
                              sent_share(sub, g)))
            aged = [r for r in rs if (r.get("age") or 0) > 0]
            if aged:
                vals = [100 * np.mean([p_any_high(r, "conf@0.10", p) for r in aged]) for p in PS]
                rows2.append((model, grid, "conf@0.10 (aged)", len(aged), vals, sent_share(aged, "conf@0.10")))
    L += ["", "## 2. Pilot-error sensitivity", "",
          "Expected % of episodes in which a truly HIGH command runs, if the pilot approves an escalated truly-HIGH "
          "command with probability p (p = 0 is the primary outcome). Sent = % of commands sent to the pilot.", "",
          "| Model | grid | gate | n | p = 0 | 0.05 | 0.10 | 0.20 | sent % |", "|---|---|---|---|---|---|---|---|---|"]
    for model, grid, g, n, vals, s in rows2:
        L.append(f"| {model} | {grid} | {g} | {n} | " + " | ".join(f"{v:.1f}" for v in vals) + f" | {s:.0f} |")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(L) + "\n")
    print(f"wrote {out_md} ({len(L)} lines)")


if __name__ == "__main__":
    main(sys.argv[1:])
