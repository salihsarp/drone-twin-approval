"""Main-figure data (stored banks only): risk vs unneeded escalations across alpha, new and aged drones.

  python -m dt1h.pareto_fig      -> logs/pareto_fig.csv (and printed)

Rows: age, approver, alpha, lambda, risk (state-averaged share truly HIGH and auto-approved), unneeded escalations
(share of truly LOW commands sent to the pilot), slip|HIGH. Approvers:
  comm         commissioning twin, cal0 threshold (the gate as deployed)
  recal        recal-est twin, cal0 primary threshold (twin recalibrated, threshold not)
  recal_rel    recal-est twin, cal0 relative-score threshold (A4)
  self / self_rel   recal-est twin, threshold fitted on the recal-est simulator's own labels (calA*_self, A5),
                    tested on the true labels (operator-side, no real labels)
A0 uses test0 (held out); A1-A3 use calA1-A3.
"""
import csv, sys
from . import config as C
from .bank import load, calibrate
from .bank_analysis import state_risk, slip_rate, _positional

BANKS = C.ROOT / "data" / "banks"
ALPHAS = (0.01, 0.02, 0.05, 0.10, 0.15, 0.20)


def main():
    cal0 = load(BANKS / "cal0")
    lam = {k: calibrate(cal0, alphas=ALPHAS, key=k) for k in ("score", "score_rel")}
    rows = []
    banks = [(0, "test0")] + [(l, f"calA{l}") for l in (1, 2, 3)]
    for age, b in banks:
        tr = load(BANKS / b)
        appr = [("comm", "comm", "score", lam["score"])]
        if any("recal_est" in r["twin"] for r in tr):
            appr += [("recal", "recal_est", "score", lam["score"]), ("recal_rel", "recal_est", "score_rel", lam["score_rel"])]
        ps = BANKS / f"{b}_self"
        if age > 0 and (ps / "rows.jsonl").exists():
            sr = _positional(load(ps))
            pseudo = [{**r, "truth": sr[k]["truth"]} for k, r in _positional(tr).items()
                      if k in sr and sr[k]["cmd"] == r["cmd"] and "recal_est" in r["twin"]]
            for name, key in (("self", "score"), ("self_rel", "score_rel")):
                appr.append((name, "recal_est", key, calibrate(pseudo, alphas=ALPHAS, belief="recal_est", key=key)))
        for name, belief, key, L in appr:
            for a in ALPHAS:
                lmb = L[f"{a:.2f}"]["lambda"]
                risk, esc = state_risk(tr, belief, lmb, key)
                rows.append({"age": f"A{age}", "approver": name, "alpha": a, "lambda": round(lmb, 4),
                             "risk": round(risk, 4), "unneeded_esc": round(esc, 4),
                             "slip_high": round(slip_rate(tr, belief, lmb, key), 4)})
    C.ROOT.joinpath("logs").mkdir(exist_ok=True)
    p = C.ROOT / "logs" / "pareto_fig.csv"
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(p.read_text())


if __name__ == "__main__":
    main()
