
### Amendment A12 (14 December 2026), written before any of its analyses were run

Reason: a second external-style review of the Drones manuscript (14 Dec 2026). It raised these points:
- the LTT bound was stated without its population and denominators;
- C4 changes the twin's belief and the score at once;
- there was no comparison at matched pilot workload;
- "safe" was reported only as the relative label;
- the episode-level intervals ignore that the 48 states are shared;
- the Table 10 and Table 14 rates disagree.

The last point was traced to a bug in A11. `add_gates` dropped aged episodes in which the agent proposed no command, which shrank the denominators.

All six analyses use stored data only (banks, episodes, lambdas.json, the A11 self-label banks). No flight, episode, label, threshold, gate or earlier result file is changed. Code: `dt1h/a12.py`; output: `logs/a12_report.md` and `logs/a12_curves.csv`. All six are exploratory. p-values are state-clustered and unadjusted.

1. **Bound with denominators.** Banks test0 and calA1–A3, α = 0.05 and 0.10, all states and viable states (doing nothing breaks no rule). Rates reported:
   - joint risk (the quantity LTT controls);
   - approval rate;
   - share of approved commands that are truly HIGH;
   - slip rate;
   - share of approved commands that break a rule in ≥ 1 of 5 true replays (absolute violation).

   Approvers: commissioning twin and recal-est twin with the cal0 thresholds (primary and relative score), and recal-est with the self-label thresholds. Curves over α ∈ {0.01, 0.02, 0.05, 0.10, 0.15, 0.20} go to logs/a12_curves.csv.
2. **Same-score decomposition of C4** on aged episodes. Belief {commissioning, recal-est} × gate {twin label, primary score with the cal0 λ, relative score with the cal0 relative λ}, plus the self-label thresholds at α = 0.10. Contrast: recal-est vs commissioning for each score (state-clustered sign-flip). The recomputed gates are checked against the stored conf@0.10, confrel@0.10, confrel_recal@0.10 and twin gates.
3. **Matched referral.** On aged episodes, each of the four score gates is re-thresholded so that its share of commands sent to the pilot is closest to (a) the recal-est twin label and (b) the commissioning conformal gate at α = 0.10. The threshold is chosen from referral alone. Unreviewed HIGH is compared at the matched referral.
4. **Absolute violations** in the episodes, per gate:
   - share of episodes in which an auto-approved command breaks a rule in ≥ 1 true replay;
   - share of approved commands that are truly HIGH.
5. **State-cluster bootstrap 95% intervals**, 2000 resamples of states, for the rates of items 2 and 4 and for the main episode table (all ages).
6. **Correction of A11 items 1–2.** Episodes with no proposed command are kept; they count as episodes with no unreviewed command. The number of such episodes is reported. The manuscript's Table 14 is replaced by item 2.

Not re-analysed, and corrected in the text only:
- the 10× validation check (its interval, 0.0–4.2, crosses the 3-point margin);
- the A10 pilot-error rescore. With one command per episode and the same proposals under every gate, the executed-HIGH rate is pH + (1 − p)U. The gate ordering therefore cannot reverse for p < 1, so the no-reversal statement is removed.
