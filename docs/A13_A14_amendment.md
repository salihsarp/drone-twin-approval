
### Amendment A13 (15 December 2026), written before any of its analyses were run

**Reason.** A third external-style review (of manuscript v2) asked for four things:
- a proper matched-referral analysis (achieved referral, tie handling, paired state-level uncertainty, thresholds chosen on one set of states and evaluated on another, and what happens to MEDIUM and LOW commands);
- counts per 100 requests, including episodes with no command;
- event counts, affected states and leave-one-state-out sensitivity;
- bank results split by state type, with counts and intervals.

It also found three prose numbers that disagreed with the tables. A13 writes every number to a file (`logs/a13_numbers.json`) so the text can be checked against it mechanically.

**Scope.** Stored data only. Code: `dt1h/a13.py`. Output: `logs/a13_report.md` and `logs/a13_numbers.json`. All exploratory.

**Analyses**
1. **Matched referral on aged episodes.**
   - Anchors: the recal-est twin label, and the commissioning conformal gate at α = 0.10.
   - The four score gates are re-thresholded at observed score values. Ties at the threshold are all approved, and the achieved referral is reported.
   - Reported per gate: unreviewed HIGH (events and affected states), and approvals per 100 requests by true class (HIGH, MEDIUM, LOW).
   - Paired state-cluster bootstrap intervals for recal-est minus commissioning (same score) and for each gate minus the anchor.
   - Cross-fitted version: the threshold is chosen on one half of the states (alternating sorted state ids) and evaluated on the other half, both directions averaged.
2. **Per 100 requests:** no command, sent to the pilot, approved, approved and HIGH (relative to doing nothing), approved and breaking a rule in at least one true replay.
3. **Precision:**
   - events and affected states for every main rate (aged episodes and all ages);
   - paired state-cluster bootstrap intervals and leave-one-state-out ranges for the main differences.
4. **Bank level by state type:**
   - viable and already-violating states, with state counts and state-cluster bootstrap intervals, for every approver at α = 0.05 and 0.10;
   - the share of already-violating states in pilot, cal0, test0, calA1–A3 and eval.

### Amendment A14 (15 December 2026), written before any of its flights

**Reason.** The same review noted that A3 has no viable states and A2 only 25. The study therefore cannot estimate approval quality for routine flights of an aged drone.

**New held-out bank `viab`.** Code: `dt1h/a14.py`, runner `run_a14.sh`. Output: `logs/a14_report.md` and `logs/a14_numbers.json`.
- **Design.** 50 scenario draws (mission, layout, wind, starting charge 55–95%), each flown at all four ages, giving 200 states. The 12 candidate commands of a draw (6 jittered templates, 6 random) are the same at every age. Seeds: states 2700, templates 2701, random 2702.
- **Truth and twins** as in the calA banks: 5 paired replays of each command and of doing nothing; twin beliefs commissioning, partial, recal-est and oracle.
- **No threshold is fitted on this bank.** Approvers:
  - the commissioning twin with the cal0 threshold;
  - the recal-est twin with the cal0 primary and relative thresholds;
  - the recal-est twin with the self-label thresholds (calA{age}_self);
  - the twin labels, with no threshold.
- **Outcomes per age**, on viable states, on already-violating states, and on the matched-viable subset (draws viable at every age):
  - joint risk with a state-bootstrap 95% interval;
  - approval rate;
  - HIGH among approved;
  - rule-breaking among approved;
  - unneeded escalations.
- **Decision rule fixed now:** an age with fewer than 15 viable states is reported as insufficient for viable-state estimates.
- All results are exploratory. No existing bank, threshold, episode or result is changed.
