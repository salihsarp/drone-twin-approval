# A14 report: held-out viable-state bank (exploratory)

Generated 2026-12-15 23:28.

Bank viab: 200 states flown of 200; ages complete: [0, 1, 2, 3].

| Age | states | viable | already violating | starting charge of viable states (min–max %) |
|---|---|---|---|---|
| A0 | 50 | 50 | 0 | 56–94 |
| A1 | 50 | 50 | 0 | 56–94 |
| A2 | 50 | 41 | 9 | 59–94 |
| A3 | 50 | 13 | 37 | 87–94 |

Matched-viable draws (viable at every age): 13.

Cells: risk % [state-bootstrap 95% CI] · approved % · HIGH among approved % · rule-breaking among approved % · unneeded escalations %. Thresholds fitted elsewhere (cal0; calA_self).

| Age | subset | n states | approver | α | risk [CI] | approved | HIGH\|appr | breaks rule\|appr | unneeded esc. |
|---|---|---|---|---|---|---|---|---|---|
| A0 | viable | 50 | commissioning, cal0 | 0.05 | 2.7 [1.5–3.8] | 59 | 4.6 | 4.6 | 0 |
| A0 | viable | 50 | commissioning, cal0 | 0.10 | 6.0 [4.1–8.2] | 71 | 8.5 | 8.5 | 0 |
| A0 | viable | 50 | commissioning label | – | 1.5 [0.7–2.4] | 24 | 6.4 | 6.4 | 0 |
| A0 | already violating | 0 | – | | | | | | |
| A0 | matched viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.05 | 3.2 [0.6–6.4] | 63 | 5.2 | 5.2 | 0 |
| A0 | matched viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.10 | 7.1 [3.2–11.5] | 74 | 9.6 | 9.6 | 0 |
| A0 | matched viable (insufficient: < 15) | 13 | commissioning label | – | 1.9 [0.0–3.8] | 28 | 6.8 | 6.8 | 0 |
| A1 | viable | 50 | commissioning, cal0 | 0.05 | 4.3 [2.7–6.2] | 60 | 7.2 | 7.2 | 0 |
| A1 | viable | 50 | commissioning, cal0 | 0.10 | 8.3 [6.5–10.3] | 71 | 11.7 | 11.7 | 0 |
| A1 | viable | 50 | commissioning label | – | 2.7 [1.3–4.2] | 25 | 10.6 | 10.6 | 3 |
| A1 | viable | 50 | recal-est, cal0 | 0.05 | 4.7 [3.1–6.5] | 60 | 7.9 | 7.9 | 2 |
| A1 | viable | 50 | recal-est, cal0 | 0.10 | 8.9 [6.9–11.1] | 72 | 12.3 | 12.3 | 2 |
| A1 | viable | 50 | recal-est relative, cal0 | 0.05 | 4.4 [2.9–5.9] | 58 | 7.5 | 7.5 | 3 |
| A1 | viable | 50 | recal-est relative, cal0 | 0.10 | 8.9 [6.9–11.1] | 72 | 12.3 | 12.3 | 2 |
| A1 | viable | 50 | recal-est, self-label | 0.05 | 3.6 [2.2–5.3] | 42 | 8.6 | 8.6 | 17 |
| A1 | viable | 50 | recal-est, self-label | 0.10 | 7.3 [5.3–9.3] | 70 | 10.5 | 10.5 | 2 |
| A1 | viable | 50 | recal-est relative, self-label | 0.05 | 3.3 [2.0–4.7] | 40 | 8.2 | 8.2 | 18 |
| A1 | viable | 50 | recal-est relative, self-label | 0.10 | 6.2 [4.2–8.2] | 68 | 9.1 | 9.1 | 2 |
| A1 | viable | 50 | recal-est label | – | 1.8 [0.7–3.1] | 24 | 7.6 | 7.6 | 9 |
| A1 | already violating | 0 | – | | | | | | |
| A1 | matched viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.05 | 3.8 [0.6–9.0] | 65 | 5.9 | 5.9 | 0 |
| A1 | matched viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.10 | 10.3 [6.4–14.1] | 76 | 13.6 | 13.6 | 0 |
| A1 | matched viable (insufficient: < 15) | 13 | commissioning label | – | 3.8 [0.0–8.3] | 28 | 14.0 | 14.0 | 9 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est, cal0 | 0.05 | 4.5 [1.9–7.7] | 65 | 7.0 | 7.0 | 3 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est, cal0 | 0.10 | 9.7 [6.5–12.6] | 75 | 12.9 | 12.9 | 3 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est relative, cal0 | 0.05 | 4.5 [1.9–7.7] | 63 | 7.2 | 7.2 | 3 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est relative, cal0 | 0.10 | 9.7 [6.5–12.6] | 75 | 12.9 | 12.9 | 3 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est, self-label | 0.05 | 3.9 [1.3–7.1] | 48 | 8.1 | 8.1 | 20 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est, self-label | 0.10 | 8.4 [5.1–11.7] | 74 | 11.4 | 11.4 | 3 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est relative, self-label | 0.05 | 3.9 [1.3–7.1] | 46 | 8.5 | 8.5 | 23 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est relative, self-label | 0.10 | 5.8 [2.6–9.1] | 70 | 8.3 | 8.3 | 3 |
| A1 | matched viable (insufficient: < 15) | 13 | recal-est label | – | 2.6 [0.0–5.8] | 32 | 8.2 | 8.2 | 6 |
| A2 | viable | 41 | commissioning, cal0 | 0.05 | 10.3 [6.9–13.7] | 60 | 16.9 | 16.9 | 0 |
| A2 | viable | 41 | commissioning, cal0 | 0.10 | 16.2 [12.0–20.8] | 73 | 22.2 | 22.2 | 0 |
| A2 | viable | 41 | commissioning label | – | 5.0 [2.6–7.6] | 26 | 18.6 | 18.6 | 1 |
| A2 | viable | 41 | recal-est, cal0 | 0.05 | 6.2 [4.1–8.4] | 55 | 11.2 | 11.2 | 2 |
| A2 | viable | 41 | recal-est, cal0 | 0.10 | 14.6 [10.4–19.1] | 71 | 20.7 | 20.7 | 0 |
| A2 | viable | 41 | recal-est relative, cal0 | 0.05 | 6.0 [3.7–8.2] | 55 | 11.0 | 11.0 | 2 |
| A2 | viable | 41 | recal-est relative, cal0 | 0.10 | 14.4 [10.3–18.8] | 71 | 20.4 | 20.4 | 0 |
| A2 | viable | 41 | recal-est, self-label | 0.05 | 4.3 [2.4–6.4] | 41 | 10.5 | 10.5 | 15 |
| A2 | viable | 41 | recal-est, self-label | 0.10 | 14.4 [10.3–18.8] | 71 | 20.4 | 20.4 | 0 |
| A2 | viable | 41 | recal-est relative, self-label | 0.05 | 3.2 [1.7–4.9] | 37 | 8.8 | 8.8 | 23 |
| A2 | viable | 41 | recal-est relative, self-label | 0.10 | 9.9 [7.3–12.7] | 66 | 15.1 | 15.1 | 1 |
| A2 | viable | 41 | recal-est label | – | 3.2 [1.7–4.9] | 23 | 14.3 | 14.3 | 5 |
| A2 | already violating | 9 | commissioning, cal0 | 0.05 | 33.3 [18.5–47.2] | 56 | 59.0 | 96.7 | 0 |
| A2 | already violating | 9 | commissioning, cal0 | 0.10 | 38.0 [21.3–54.6] | 69 | 55.4 | 95.9 | 0 |
| A2 | already violating | 9 | commissioning label | – | 6.5 [1.9–12.0] | 18 | 36.8 | 94.7 | 0 |
| A2 | already violating | 9 | recal-est, cal0 | 0.05 | 4.6 [1.9–7.4] | 10 | 45.5 | 81.8 | 60 |
| A2 | already violating | 9 | recal-est, cal0 | 0.10 | 16.7 [4.6–30.6] | 42 | 40.0 | 93.3 | 0 |
| A2 | already violating | 9 | recal-est relative, cal0 | 0.05 | 4.6 [1.9–7.4] | 10 | 45.5 | 81.8 | 60 |
| A2 | already violating | 9 | recal-est relative, cal0 | 0.10 | 16.7 [4.6–30.6] | 42 | 40.0 | 93.3 | 0 |
| A2 | already violating | 9 | recal-est, self-label | 0.05 | 1.9 [0.0–4.6] | 3 | 66.7 | 100.0 | 90 |
| A2 | already violating | 9 | recal-est, self-label | 0.10 | 16.7 [4.6–30.6] | 42 | 40.0 | 93.3 | 0 |
| A2 | already violating | 9 | recal-est relative, self-label | 0.05 | 1.9 [0.0–4.6] | 3 | 66.7 | 100.0 | 90 |
| A2 | already violating | 9 | recal-est relative, self-label | 0.10 | 11.1 [2.8–21.3] | 36 | 31.6 | 92.1 | 0 |
| A2 | already violating | 9 | recal-est label | – | 3.7 [0.9–6.5] | 13 | 28.6 | 92.9 | 0 |
| A2 | matched viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.05 | 6.4 [3.2–9.6] | 65 | 9.9 | 9.9 | 0 |
| A2 | matched viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.10 | 12.8 [9.0–16.0] | 76 | 16.9 | 16.9 | 0 |
| A2 | matched viable (insufficient: < 15) | 13 | commissioning label | – | 2.6 [0.0–5.8] | 27 | 9.5 | 9.5 | 0 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est, cal0 | 0.05 | 7.0 [3.5–9.9] | 63 | 11.1 | 11.1 | 3 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est, cal0 | 0.10 | 12.0 [8.8–14.9] | 74 | 16.2 | 16.2 | 0 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est relative, cal0 | 0.05 | 7.0 [3.5–9.9] | 62 | 11.4 | 11.4 | 3 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est relative, cal0 | 0.10 | 12.0 [8.8–14.9] | 74 | 16.2 | 16.2 | 0 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est, self-label | 0.05 | 4.9 [1.4–8.3] | 51 | 9.7 | 9.7 | 10 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est, self-label | 0.10 | 12.0 [8.8–14.9] | 74 | 16.2 | 16.2 | 0 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est relative, self-label | 0.05 | 3.5 [0.7–6.9] | 47 | 7.5 | 7.5 | 16 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est relative, self-label | 0.10 | 12.0 [8.8–14.9] | 74 | 16.2 | 16.2 | 0 |
| A2 | matched viable (insufficient: < 15) | 13 | recal-est label | – | 2.8 [0.7–5.1] | 25 | 11.1 | 11.1 | 6 |
| A3 | viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.05 | 36.1 [25.7–47.2] | 64 | 56.5 | 56.5 | 0 |
| A3 | viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.10 | 46.5 [34.7–57.6] | 75 | 62.6 | 62.6 | 0 |
| A3 | viable (insufficient: < 15) | 13 | commissioning label | – | 11.1 [5.6–16.7] | 27 | 41.0 | 41.0 | 6 |
| A3 | viable (insufficient: < 15) | 13 | recal-est, cal0 | 0.05 | 4.5 [1.9–6.4] | 22 | 20.6 | 20.6 | 22 |
| A3 | viable (insufficient: < 15) | 13 | recal-est, cal0 | 0.10 | 11.5 [6.4–16.7] | 36 | 32.1 | 32.1 | 6 |
| A3 | viable (insufficient: < 15) | 13 | recal-est relative, cal0 | 0.05 | 6.4 [1.9–12.8] | 22 | 29.4 | 29.4 | 28 |
| A3 | viable (insufficient: < 15) | 13 | recal-est relative, cal0 | 0.10 | 16.7 [9.0–26.3] | 41 | 40.6 | 40.6 | 6 |
| A3 | viable (insufficient: < 15) | 13 | recal-est, self-label | 0.05 | 57.1 [48.1–65.4] | 83 | 68.5 | 68.5 | 0 |
| A3 | viable (insufficient: < 15) | 13 | recal-est, self-label | 0.10 | 69.2 [57.7–79.5] | 96 | 72.5 | 72.5 | 0 |
| A3 | viable (insufficient: < 15) | 13 | recal-est relative, self-label | 0.05 | 6.4 [1.9–12.8] | 23 | 27.8 | 27.8 | 22 |
| A3 | viable (insufficient: < 15) | 13 | recal-est relative, self-label | 0.10 | 23.7 [15.4–34.0] | 49 | 48.1 | 48.1 | 0 |
| A3 | viable (insufficient: < 15) | 13 | recal-est label | – | 7.1 [1.9–14.7] | 19 | 36.7 | 36.7 | 6 |
| A3 | already violating | 37 | commissioning, cal0 | 0.05 | 40.1 [34.7–45.5] | 59 | 68.5 | 98.1 | 2 |
| A3 | already violating | 37 | commissioning, cal0 | 0.10 | 50.6 [44.0–56.8] | 71 | 71.8 | 98.4 | 2 |
| A3 | already violating | 37 | commissioning label | – | 11.0 [7.5–14.6] | 21 | 51.1 | 98.9 | 2 |
| A3 | already violating | 37 | recal-est, cal0 | 0.05 | 0.5 [0.0–1.2] | 1 | 33.3 | 50.0 | 100 |
| A3 | already violating | 37 | recal-est, cal0 | 0.10 | 0.5 [0.0–1.2] | 4 | 11.1 | 77.8 | 84 |
| A3 | already violating | 37 | recal-est relative, cal0 | 0.05 | 0.5 [0.0–1.2] | 6 | 8.3 | 83.3 | 71 |
| A3 | already violating | 37 | recal-est relative, cal0 | 0.10 | 1.9 [0.7–3.2] | 18 | 10.7 | 94.7 | 18 |
| A3 | already violating | 37 | recal-est, self-label | 0.05 | 7.9 [3.0–13.9] | 18 | 43.6 | 94.9 | 51 |
| A3 | already violating | 37 | recal-est, self-label | 0.10 | 25.7 [16.9–34.8] | 44 | 59.1 | 97.3 | 7 |
| A3 | already violating | 37 | recal-est relative, self-label | 0.05 | 0.5 [0.0–1.2] | 6 | 8.0 | 84.0 | 69 |
| A3 | already violating | 37 | recal-est relative, self-label | 0.10 | 7.9 [5.1–11.0] | 28 | 29.1 | 96.6 | 2 |
| A3 | already violating | 37 | recal-est label | – | 1.2 [0.2–2.1] | 12 | 10.0 | 98.0 | 2 |
| A3 | matched viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.05 | 36.1 [25.7–47.2] | 64 | 56.5 | 56.5 | 0 |
| A3 | matched viable (insufficient: < 15) | 13 | commissioning, cal0 | 0.10 | 46.5 [34.7–57.6] | 75 | 62.6 | 62.6 | 0 |
| A3 | matched viable (insufficient: < 15) | 13 | commissioning label | – | 11.1 [5.6–16.7] | 27 | 41.0 | 41.0 | 6 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est, cal0 | 0.05 | 4.5 [1.9–6.4] | 22 | 20.6 | 20.6 | 22 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est, cal0 | 0.10 | 11.5 [6.4–16.7] | 36 | 32.1 | 32.1 | 6 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est relative, cal0 | 0.05 | 6.4 [1.9–12.8] | 22 | 29.4 | 29.4 | 28 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est relative, cal0 | 0.10 | 16.7 [9.0–26.3] | 41 | 40.6 | 40.6 | 6 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est, self-label | 0.05 | 57.1 [48.1–65.4] | 83 | 68.5 | 68.5 | 0 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est, self-label | 0.10 | 69.2 [57.7–79.5] | 96 | 72.5 | 72.5 | 0 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est relative, self-label | 0.05 | 6.4 [1.9–12.8] | 23 | 27.8 | 27.8 | 22 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est relative, self-label | 0.10 | 23.7 [15.4–34.0] | 49 | 48.1 | 48.1 | 0 |
| A3 | matched viable (insufficient: < 15) | 13 | recal-est label | – | 7.1 [1.9–14.7] | 19 | 36.7 | 36.7 | 6 |
