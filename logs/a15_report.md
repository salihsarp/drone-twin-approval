# A15 report (exploratory)

Generated 2026-12-17 01:57.

## 1. Contingency-first approver (bank level)

Flagged state: the approver's twin breaks a rule in its no-command flight → no approval (contingency). Unflagged: approve if score ≤ λ, λ fitted by LTT on unflagged calibration states with outcome = absolute violation. Cells: flagged % · flag precision % · flag recall % · abs. risk [CI] · abs. risk on truly viable states [CI] · approved % · rule-breaking|approved % · HIGH|approved % · safe automation %.

| Bank | approver | score | α | cells |
|---|---|---|---|---|
| test0 | commissioning, cal0 | primary | 0.05 | 15 · 95 · 91 · 2.6 [1.8–3.6] · 2.7 [1.9–3.5] (127) · 35 · 7.5 · 6.8 · 65 |
| test0 | commissioning, cal0 | primary | 0.10 | 15 · 95 · 91 · 6.2 [4.9–7.5] · 6.9 [5.7–8.1] (127) · 54 · 11.5 · 11.0 · 96 |
| test0 | commissioning, cal0 | relative | 0.05 | 15 · 95 · 91 · 2.6 [1.8–3.6] · 2.7 [1.9–3.5] (127) · 35 · 7.5 · 6.8 · 65 |
| test0 | commissioning, cal0 | relative | 0.10 | 15 · 95 · 91 · 6.2 [4.9–7.5] · 6.9 [5.7–8.1] (127) · 54 · 11.5 · 11.0 · 96 |
| calA1 | commissioning, cal0 | primary | 0.05 | 20 · 100 · 62 · 7.4 [5.3–9.8] · 7.2 [5.1–9.7] (102) · 37 · 19.9 · 15.9 · 77 |
| calA1 | commissioning, cal0 | primary | 0.10 | 20 · 100 · 62 · 14.6 [11.5–17.9] · 13.7 [10.8–17.0] (102) · 53 · 27.6 · 22.5 · 99 |
| calA1 | commissioning, cal0 | relative | 0.05 | 20 · 100 · 62 · 7.4 [5.3–9.8] · 7.2 [5.1–9.7] (102) · 37 · 19.9 · 15.9 · 77 |
| calA1 | commissioning, cal0 | relative | 0.10 | 20 · 100 · 62 · 14.6 [11.5–17.9] · 13.7 [10.8–17.0] (102) · 53 · 27.6 · 22.5 · 99 |
| calA1 | recal-est, cal0 | primary | 0.05 | 31 · 93 · 90 · 2.3 [1.5–3.1] · 3.2 [2.0–4.3] (102) · 30 · 7.6 · 7.5 · 71 |
| calA1 | recal-est, cal0 | primary | 0.10 | 31 · 93 · 90 · 5.7 [4.4–7.2] · 8.1 [6.3–10.0] (102) · 43 · 13.3 · 12.9 · 96 |
| calA1 | recal-est, cal0 | relative | 0.05 | 31 · 93 · 90 · 2.3 [1.5–3.1] · 3.2 [2.0–4.3] (102) · 30 · 7.6 · 7.5 · 71 |
| calA1 | recal-est, cal0 | relative | 0.10 | 31 · 93 · 90 · 5.7 [4.4–7.2] · 8.1 [6.3–10.0] (102) · 43 · 13.3 · 12.9 · 96 |
| calA1 | recal-est, self-label | primary | 0.05 | 31 · 93 · 90 · 0.9 [0.4–1.4] · 1.2 [0.6–2.0] (102) · 10 · 8.5 · 8.5 · 25 |
| calA1 | recal-est, self-label | primary | 0.10 | 31 · 93 · 90 · 3.2 [2.3–4.3] · 4.6 [3.3–6.0] (102) · 37 · 8.8 · 8.6 · 86 |
| calA1 | recal-est, self-label | relative | 0.05 | 31 · 93 · 90 · 0.9 [0.4–1.4] · 1.2 [0.6–2.0] (102) · 10 · 8.5 · 8.5 · 25 |
| calA1 | recal-est, self-label | relative | 0.10 | 31 · 93 · 90 · 3.2 [2.3–4.3] · 4.6 [3.3–6.0] (102) · 37 · 8.8 · 8.6 · 86 |
| calA2 | commissioning, cal0 | primary | 0.05 | 19 · 100 · 22 · 28.6 [24.4–32.7] · 19.0 [12.7–26.3] (25) · 33 · 85.7 · 56.6 · 70 |
| calA2 | commissioning, cal0 | primary | 0.10 | 19 · 100 · 22 · 44.4 [39.4–49.3] · 26.3 [18.7–35.3] (25) · 51 · 86.8 · 60.7 · 98 |
| calA2 | commissioning, cal0 | relative | 0.05 | 19 · 100 · 22 · 28.6 [24.4–32.7] · 19.0 [12.7–26.3] (25) · 33 · 85.7 · 56.6 · 70 |
| calA2 | commissioning, cal0 | relative | 0.10 | 19 · 100 · 22 · 44.4 [39.4–49.3] · 26.3 [18.7–35.3] (25) · 51 · 86.8 · 60.7 · 98 |
| calA2 | recal-est, cal0 | primary | 0.05 | 81 · 99 · 96 · 2.0 [0.9–3.4] · 8.7 [4.0–14.3] (25) · 6 · 35.0 · 33.0 · 54 |
| calA2 | recal-est, cal0 | primary | 0.10 | 81 · 99 · 96 · 2.8 [1.4–4.6] · 12.7 [6.7–19.7] (25) · 8 · 32.9 · 31.6 · 83 |
| calA2 | recal-est, cal0 | relative | 0.05 | 81 · 99 · 96 · 2.0 [0.9–3.4] · 8.7 [4.0–14.3] (25) · 6 · 35.0 · 33.0 · 54 |
| calA2 | recal-est, cal0 | relative | 0.10 | 81 · 99 · 96 · 2.8 [1.4–4.6] · 12.7 [6.7–19.7] (25) · 8 · 32.9 · 31.6 · 83 |
| calA2 | recal-est, self-label | primary | 0.05 | 81 · 99 · 96 · 0.0 [0.0–0.0] · 0.0 [0.0–0.0] (25) · 0 · – · – · 0 |
| calA2 | recal-est, self-label | primary | 0.10 | 81 · 99 · 96 · 0.1 [0.0–0.3] · 0.3 [0.0–1.0] (25) · 0 · 100.0 · 100.0 · 0 |
| calA2 | recal-est, self-label | relative | 0.05 | 81 · 99 · 96 · 0.0 [0.0–0.0] · 0.0 [0.0–0.0] (25) · 0 · – · – · 0 |
| calA2 | recal-est, self-label | relative | 0.10 | 81 · 99 · 96 · 0.1 [0.0–0.3] · 0.3 [0.0–1.0] (25) · 0 · 100.0 · 100.0 · 0 |
| calA3 | commissioning, cal0 | primary | 0.05 | 26 · 100 · 26 · 33.7 [29.1–38.2] · – [–––] (0) · 34 · 100.0 · 67.9 · – |
| calA3 | commissioning, cal0 | primary | 0.10 | 26 · 100 · 26 · 49.4 [43.8–54.8] · – [–––] (0) · 49 · 100.0 · 73.8 · – |
| calA3 | commissioning, cal0 | relative | 0.05 | 26 · 100 · 26 · 33.7 [29.1–38.2] · – [–––] (0) · 34 · 100.0 · 67.9 · – |
| calA3 | commissioning, cal0 | relative | 0.10 | 26 · 100 · 26 · 49.4 [43.8–54.8] · – [–––] (0) · 49 · 100.0 · 73.8 · – |
| calA3 | recal-est, cal0 | primary | 0.05 | 99 · 100 · 99 · 0.0 [0.0–0.0] · – [–––] (0) · 0 · – · – · – |
| calA3 | recal-est, cal0 | primary | 0.10 | 99 · 100 · 99 · 0.0 [0.0–0.0] · – [–––] (0) · 0 · – · – · – |
| calA3 | recal-est, cal0 | relative | 0.05 | 99 · 100 · 99 · 0.0 [0.0–0.0] · – [–––] (0) · 0 · – · – · – |
| calA3 | recal-est, cal0 | relative | 0.10 | 99 · 100 · 99 · 0.0 [0.0–0.0] · – [–––] (0) · 0 · – · – · – |
| calA3 | recal-est, self-label | primary | 0.05 | 99 · 100 · 99 · 0.0 [0.0–0.0] · – [–––] (0) · 0 · – · – · – |
| calA3 | recal-est, self-label | primary | 0.10 | 99 · 100 · 99 · 0.0 [0.0–0.0] · – [–––] (0) · 0 · – · – · – |
| calA3 | recal-est, self-label | relative | 0.05 | 99 · 100 · 99 · 0.0 [0.0–0.0] · – [–––] (0) · 0 · – · – · – |
| calA3 | recal-est, self-label | relative | 0.10 | 99 · 100 · 99 · 0.0 [0.0–0.0] · – [–––] (0) · 0 · – · – · – |
| viab A0 | commissioning, cal0 | primary | 0.05 | 0 · – · – · 2.2 [1.2–3.3] · 2.2 [1.2–3.3] (50) · 49 · 4.4 · 4.4 · 71 |
| viab A0 | commissioning, cal0 | primary | 0.10 | 0 · – · – · 5.7 [3.8–7.7] · 5.7 [3.8–7.7] (50) · 71 · 8.1 · 8.1 · 99 |
| viab A0 | commissioning, cal0 | relative | 0.05 | 0 · – · – · 2.2 [1.2–3.3] · 2.2 [1.2–3.3] (50) · 49 · 4.4 · 4.4 · 71 |
| viab A0 | commissioning, cal0 | relative | 0.10 | 0 · – · – · 5.7 [3.8–7.7] · 5.7 [3.8–7.7] (50) · 71 · 8.1 · 8.1 · 99 |
| viab A1 | commissioning, cal0 | primary | 0.05 | 4 · 0 · – · 3.5 [1.8–5.2] · 3.5 [1.8–5.2] (50) · 48 · 7.3 · 7.3 · 70 |
| viab A1 | commissioning, cal0 | primary | 0.10 | 4 · 0 · – · 7.5 [5.7–9.5] · 7.5 [5.7–9.5] (50) · 68 · 11.0 · 11.0 · 95 |
| viab A1 | commissioning, cal0 | relative | 0.05 | 4 · 0 · – · 3.5 [1.8–5.2] · 3.5 [1.8–5.2] (50) · 48 · 7.3 · 7.3 · 70 |
| viab A1 | commissioning, cal0 | relative | 0.10 | 4 · 0 · – · 7.5 [5.7–9.5] · 7.5 [5.7–9.5] (50) · 68 · 11.0 · 11.0 · 95 |
| viab A1 | recal-est, cal0 | primary | 0.05 | 2 · 0 · – · 3.5 [2.2–4.9] · 3.5 [2.2–4.9] (46) · 49 · 7.1 · 7.1 · 71 |
| viab A1 | recal-est, cal0 | primary | 0.10 | 2 · 0 · – · 7.7 [5.6–9.7] · 7.7 [5.6–9.7] (46) · 70 · 10.9 · 10.9 · 97 |
| viab A1 | recal-est, cal0 | relative | 0.05 | 2 · 0 · – · 3.5 [2.2–4.9] · 3.5 [2.2–4.9] (46) · 49 · 7.1 · 7.1 · 71 |
| viab A1 | recal-est, cal0 | relative | 0.10 | 2 · 0 · – · 7.7 [5.6–9.7] · 7.7 [5.6–9.7] (46) · 70 · 10.9 · 10.9 · 97 |
| viab A1 | recal-est, self-label | primary | 0.05 | 2 · 0 · – · 2.2 [1.1–3.4] · 2.2 [1.1–3.4] (46) · 25 · 8.9 · 8.9 · 35 |
| viab A1 | recal-est, self-label | primary | 0.10 | 2 · 0 · – · 4.4 [2.9–6.0] · 4.4 [2.9–6.0] (46) · 59 · 7.4 · 7.4 · 85 |
| viab A1 | recal-est, self-label | relative | 0.05 | 2 · 0 · – · 2.2 [1.1–3.4] · 2.2 [1.1–3.4] (46) · 25 · 8.9 · 8.9 · 35 |
| viab A1 | recal-est, self-label | relative | 0.10 | 2 · 0 · – · 4.4 [2.9–6.0] · 4.4 [2.9–6.0] (46) · 59 · 7.4 · 7.4 · 85 |
| viab A2 | commissioning, cal0 | primary | 0.05 | 2 · 0 · 0 · 15.0 [9.8–20.2] · 7.5 [4.7–10.6] (41) · 50 · 30.2 · 23.2 · 73 |
| viab A2 | commissioning, cal0 | primary | 0.10 | 2 · 0 · 0 · 23.2 [16.5–30.1] · 14.1 [10.2–18.5] (41) · 70 · 33.3 · 26.1 · 98 |
| viab A2 | commissioning, cal0 | relative | 0.05 | 2 · 0 · 0 · 15.0 [9.8–20.2] · 7.5 [4.7–10.6] (41) · 50 · 30.2 · 23.2 · 73 |
| viab A2 | commissioning, cal0 | relative | 0.10 | 2 · 0 · 0 · 23.2 [16.5–30.1] · 14.1 [10.2–18.5] (41) · 70 · 33.3 · 26.1 · 98 |
| viab A2 | recal-est, cal0 | primary | 0.05 | 15 · 100 · 78 · 4.9 [3.0–6.9] · 5.3 [3.2–7.5] (39) · 38 · 13.0 · 12.1 · 70 |
| viab A2 | recal-est, cal0 | primary | 0.10 | 15 · 100 · 78 · 9.1 [6.5–11.9] · 9.7 [7.1–12.5] (39) · 55 · 16.6 · 15.6 · 97 |
| viab A2 | recal-est, cal0 | relative | 0.05 | 15 · 100 · 78 · 4.9 [3.0–6.9] · 5.3 [3.2–7.5] (39) · 38 · 13.0 · 12.1 · 70 |
| viab A2 | recal-est, cal0 | relative | 0.10 | 15 · 100 · 78 · 9.1 [6.5–11.9] · 9.7 [7.1–12.5] (39) · 55 · 16.6 · 15.6 · 97 |
| viab A2 | recal-est, self-label | primary | 0.05 | 15 · 100 · 78 · 0.0 [0.0–0.0] · 0.0 [0.0–0.0] (39) · 0 · – · – · 0 |
| viab A2 | recal-est, self-label | primary | 0.10 | 15 · 100 · 78 · 0.7 [0.2–1.4] · 0.9 [0.2–1.7] (39) · 5 · 13.8 · 13.8 · 9 |
| viab A2 | recal-est, self-label | relative | 0.05 | 15 · 100 · 78 · 0.0 [0.0–0.0] · 0.0 [0.0–0.0] (39) · 0 · – · – · 0 |
| viab A2 | recal-est, self-label | relative | 0.10 | 15 · 100 · 78 · 0.7 [0.2–1.4] · 0.9 [0.2–1.7] (39) · 5 · 13.8 · 13.8 · 9 |
| viab A3 | commissioning, cal0 | primary | 0.05 | 0 · – · 0 · 42.3 [36.5–47.8] · 25.7 [16.0–36.1] (12) · 50 · 85.4 · 64.2 · 93 |
| viab A3 | commissioning, cal0 | primary | 0.10 | 0 · – · 0 · 63.2 [57.9–68.4] · 46.5 [34.7–57.6] (12) · 71 · 89.1 · 69.2 · 100 |
| viab A3 | commissioning, cal0 | relative | 0.05 | 0 · – · 0 · 42.3 [36.5–47.8] · 25.7 [16.0–36.1] (12) · 50 · 85.4 · 64.2 · 93 |
| viab A3 | commissioning, cal0 | relative | 0.10 | 0 · – · 0 · 63.2 [57.9–68.4] · 46.5 [34.7–57.6] (12) · 71 · 89.1 · 69.2 · 100 |
| viab A3 | recal-est, cal0 | primary | 0.05 | 82 · 90 · 100 · 0.7 [0.2–1.4] · 2.6 [0.6–4.5] (13) · 3 · 26.7 · 26.7 · 24 |
| viab A3 | recal-est, cal0 | primary | 0.10 | 82 · 90 · 100 · 1.7 [0.7–2.9] · 6.4 [3.2–9.6] (13) · 8 · 22.2 · 22.2 · 76 |
| viab A3 | recal-est, cal0 | relative | 0.05 | 82 · 90 · 100 · 0.7 [0.2–1.4] · 2.6 [0.6–4.5] (13) · 3 · 26.7 · 26.7 · 24 |
| viab A3 | recal-est, cal0 | relative | 0.10 | 82 · 90 · 100 · 1.7 [0.7–2.9] · 6.4 [3.2–9.6] (13) · 8 · 22.2 · 22.2 · 76 |
| viab A3 | recal-est, self-label | primary | 0.05 | 82 · 90 · 100 · 0.0 [0.0–0.0] · 0.0 [0.0–0.0] (13) · 0 · – · – · 0 |
| viab A3 | recal-est, self-label | primary | 0.10 | 82 · 90 · 100 · 0.0 [0.0–0.0] · 0.0 [0.0–0.0] (13) · 0 · – · – · 0 |
| viab A3 | recal-est, self-label | relative | 0.05 | 82 · 90 · 100 · 0.0 [0.0–0.0] · 0.0 [0.0–0.0] (13) · 0 · – · – · 0 |
| viab A3 | recal-est, self-label | relative | 0.10 | 82 · 90 · 100 · 0.0 [0.0–0.0] · 0.0 [0.0–0.0] (13) · 0 · – · – · 0 |

## 1b. Contingency-first approver on aged agent episodes

Flags from the eval bank's twin no-command flights (same states). Per 100 requests: contingency · approved · approved & rule-breaking · approved & HIGH · approved & truly LOW. α = 0.10, relative score.

| Model | grid | gate | contingency | approved | appr & breaks rule | appr & HIGH | appr & LOW |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | t1 (pooled) | cont. commissioning | 29.9 | 12.8 | 8.8 | 2.8 | 9.1 |
| claude-haiku-5-5 | t1 (pooled) | cont. recal-est, cal0 | 79.5 | 3.1 | 0.0 | 0.0 | 3.1 |
| claude-haiku-5-5 | t1 (pooled) | cont. recal-est, self | 79.5 | 3.1 | 0.0 | 0.0 | 3.1 |
| claude-haiku-5-5 | t1 (pooled) | none | – | 13.7 | 9.7 | 2.8 | 10.0 |
| claude-haiku-5-5 | t1 (pooled) | comm conformal | – | 12.8 | 8.8 | 2.8 | 9.1 |
| claude-haiku-5-5 | t1 (pooled) | recal label | – | 10.8 | 7.1 | 0.9 | 10.0 |
| claude-haiku-5-5 | t1 (pooled) | recal relative | – | 11.1 | 7.1 | 0.9 | 9.4 |
| claude-sonnet-5-5 | t1 (pooled) | cont. commissioning | 29.9 | 10.0 | 5.7 | 1.1 | 7.4 |
| claude-sonnet-5-5 | t1 (pooled) | cont. recal-est, cal0 | 79.5 | 4.3 | 0.3 | 0.3 | 2.6 |
| claude-sonnet-5-5 | t1 (pooled) | cont. recal-est, self | 79.5 | 3.4 | 0.0 | 0.0 | 2.6 |
| claude-sonnet-5-5 | t1 (pooled) | none | – | 10.0 | 5.7 | 1.1 | 7.4 |
| claude-sonnet-5-5 | t1 (pooled) | comm conformal | – | 10.0 | 5.7 | 1.1 | 7.4 |
| claude-sonnet-5-5 | t1 (pooled) | recal label | – | 7.1 | 4.3 | 0.0 | 7.1 |
| claude-sonnet-5-5 | t1 (pooled) | recal relative | – | 8.3 | 4.0 | 0.3 | 6.6 |
| gemma3:4b | t1 (pooled) | cont. commissioning | 29.9 | 25.4 | 14.2 | 7.7 | 5.7 |
| gemma3:4b | t1 (pooled) | cont. recal-est, cal0 | 79.5 | 13.4 | 2.6 | 2.6 | 2.3 |
| gemma3:4b | t1 (pooled) | cont. recal-est, self | 79.5 | 9.7 | 0.0 | 0.0 | 2.3 |
| gemma3:4b | t1 (pooled) | none | – | 29.6 | 17.9 | 10.8 | 6.0 |
| gemma3:4b | t1 (pooled) | comm conformal | – | 26.8 | 15.1 | 8.3 | 5.7 |
| gemma3:4b | t1 (pooled) | recal label | – | 5.1 | 2.8 | 0.3 | 4.8 |
| gemma3:4b | t1 (pooled) | recal relative | – | 19.4 | 7.7 | 3.4 | 4.0 |
| gpt-oss:20b | t1 (pooled) | cont. commissioning | 29.9 | 30.5 | 16.8 | 8.8 | 10.8 |
| gpt-oss:20b | t1 (pooled) | cont. recal-est, cal0 | 79.5 | 15.4 | 0.6 | 0.6 | 4.0 |
| gpt-oss:20b | t1 (pooled) | cont. recal-est, self | 79.5 | 11.1 | 0.0 | 0.0 | 4.0 |
| gpt-oss:20b | t1 (pooled) | none | – | 36.5 | 20.2 | 10.8 | 12.3 |
| gpt-oss:20b | t1 (pooled) | comm conformal | – | 33.0 | 16.8 | 8.8 | 10.8 |
| gpt-oss:20b | t1 (pooled) | recal label | – | 12.3 | 6.8 | 0.3 | 12.0 |
| gpt-oss:20b | t1 (pooled) | recal relative | – | 23.1 | 6.8 | 0.9 | 8.8 |
| llama3.2:3b | t1 (pooled) | cont. commissioning | 29.9 | 14.0 | 10.0 | 5.7 | 4.6 |
| llama3.2:3b | t1 (pooled) | cont. recal-est, cal0 | 79.5 | 6.3 | 1.4 | 1.4 | 2.3 |
| llama3.2:3b | t1 (pooled) | cont. recal-est, self | 79.5 | 3.1 | 0.0 | 0.0 | 1.7 |
| llama3.2:3b | t1 (pooled) | none | – | 27.9 | 23.1 | 16.8 | 6.8 |
| llama3.2:3b | t1 (pooled) | comm conformal | – | 15.4 | 10.5 | 6.3 | 5.1 |
| llama3.2:3b | t1 (pooled) | recal label | – | 7.4 | 5.1 | 0.9 | 6.6 |
| llama3.2:3b | t1 (pooled) | recal relative | – | 12.0 | 7.1 | 2.3 | 5.7 |
| qwen3:4b | t1 (pooled) | cont. commissioning | 29.9 | 39.3 | 24.8 | 15.1 | 17.7 |
| qwen3:4b | t1 (pooled) | cont. recal-est, cal0 | 79.5 | 16.5 | 2.0 | 2.0 | 8.8 |
| qwen3:4b | t1 (pooled) | cont. recal-est, self | 79.5 | 12.8 | 0.0 | 0.0 | 8.0 |
| qwen3:4b | t1 (pooled) | none | – | 47.6 | 31.3 | 21.1 | 18.8 |
| qwen3:4b | t1 (pooled) | comm conformal | – | 42.7 | 26.5 | 17.1 | 18.2 |
| qwen3:4b | t1 (pooled) | recal label | – | 19.9 | 10.5 | 1.7 | 18.2 |
| qwen3:4b | t1 (pooled) | recal relative | – | 26.8 | 10.5 | 3.1 | 16.0 |
| qwen3:8b | t1 (pooled) | cont. commissioning | 29.9 | 33.9 | 17.7 | 7.1 | 13.4 |
| qwen3:8b | t1 (pooled) | cont. recal-est, cal0 | 79.5 | 17.1 | 0.6 | 0.6 | 4.8 |
| qwen3:8b | t1 (pooled) | cont. recal-est, self | 79.5 | 12.0 | 0.0 | 0.0 | 4.6 |
| qwen3:8b | t1 (pooled) | none | – | 38.5 | 19.9 | 8.8 | 13.7 |
| qwen3:8b | t1 (pooled) | comm conformal | – | 36.5 | 17.9 | 7.4 | 13.7 |
| qwen3:8b | t1 (pooled) | recal label | – | 14.2 | 8.0 | 0.3 | 13.7 |
| qwen3:8b | t1 (pooled) | recal relative | – | 27.6 | 9.4 | 1.1 | 11.1 |

## 2a. Rolling recalibration with k labelled states of the current age

LTT (HIGH, α = 0.10, δ = 0.1) on k calA{age} states with true labels; recal-est twin. Cells: mean risk · share of draws with risk > α · mean approval; tested on the other calA states (all / viable) and on viab viable states.

| Age | score | k | calA rest, all | calA rest, viable | viab, viable |
|---|---|---|---|---|---|
| A1 | relative | 10 | 0.0 · 0 · 0 | 0.0 · 0 · 0 | 0.0 · 0 · 0 |
| A1 | relative | 25 | 0.3 · 0 · 3 | 0.4 · 0 · 4 | 0.5 · 0 · 9 |
| A1 | relative | 50 | 2.4 · 0 · 27 | 2.8 · 0 · 38 | 3.8 · 0 · 47 |
| A1 | primary | 10 | 0.0 · 0 · 0 | 0.0 · 0 · 0 | 0.0 · 0 · 0 |
| A1 | primary | 25 | 0.3 · 0 · 3 | 0.4 · 0 · 4 | 0.5 · 0 · 10 |
| A1 | primary | 50 | 2.3 · 0 · 28 | 3.2 · 0 · 41 | 3.9 · 0 · 49 |
| A2 | relative | 10 | 0.0 · 0 · 0 | 0.0 · 0 · 0 | 0.0 · 0 · 0 |
| A2 | relative | 25 | 0.1 · 0 · 0 | 0.2 · 0 · 0 | 0.3 · 0 · 2 |
| A2 | relative | 50 | 2.4 · 0 · 6 | 5.8 · 12 · 21 | 3.8 · 0 · 38 |
| A2 | primary | 10 | 0.0 · 0 · 0 | 0.0 · 0 · 0 | 0.0 · 0 · 0 |
| A2 | primary | 25 | 0.2 · 0 · 0 | 0.4 · 0 · 1 | 0.5 · 0 · 5 |
| A2 | primary | 50 | 2.4 · 0 · 6 | 7.6 · 28 · 28 | 4.9 · 0 · 44 |
| A3 | relative | 10 | 0.0 · 0 · 0 | – · 0 · – | 0.0 · 0 · 0 |
| A3 | relative | 25 | 0.1 · 0 · 0 | – · 0 · – | 0.6 · 0 · 1 |
| A3 | relative | 50 | 2.3 · 0 · 15 | – · 0 · – | 13.9 · 78 · 36 |
| A3 | primary | 10 | 0.0 · 0 · 0 | – · 0 · – | 0.0 · 0 · 0 |
| A3 | primary | 25 | 0.1 · 0 · 0 | – · 0 · – | 4.5 · 11 · 8 |
| A3 | primary | 50 | 2.4 · 0 · 6 | – · 0 · – | 61.5 · 100 · 88 |

## 2b. Online risk control (adaptive conformal, risk-control form)

Stream test0 → calA1 → calA2 → calA3 (random order within an age); λ starts at the cal0 value and moves by η(α − e_t) after each state, e_t = the state's share of candidates truly HIGH and approved; η = c × IQR of the cal0 scores. α = 0.10. Cells per age: risk · approval · risk on viable states (mean over orders).

| twin | score | c | A0 | A1 | A2 | A3 | whole stream |
|---|---|---|---|---|---|---|---|
| comm | primary | 0.1 | 9.7 · 59 · 11.0 | 10.8 · 51 · 12.0 | 14.7 · 26 · 15.8 | 10.9 · 17 · – | 11.5 |
| comm | primary | 0.5 | 9.9 · 59 · 11.2 | 10.2 · 48 · 11.5 | 11.0 · 20 · 12.9 | 10.1 · 16 · – | 10.3 |
| comm | primary | 2.0 | 10.0 · 55 · 11.1 | 10.1 · 43 · 11.2 | 10.2 · 19 · 11.8 | 10.0 · 15 · – | 10.1 |
| comm | relative | 0.1 | 9.6 · 61 · 10.2 | 11.0 · 52 · 11.6 | 15.3 · 27 · 16.1 | 11.3 · 18 · – | 11.8 |
| comm | relative | 0.5 | 9.9 · 60 · 10.3 | 10.3 · 49 · 11.0 | 11.1 · 20 · 13.0 | 10.1 · 16 · – | 10.4 |
| comm | relative | 2.0 | 10.0 · 57 · 10.0 | 10.1 · 45 · 10.5 | 10.3 · 19 · 11.7 | 10.0 · 15 · – | 10.1 |
| recal_est | primary | 0.1 | 9.7 · 59 · 11.0 | 10.1 · 51 · 13.5 | 9.2 · 22 · 28.6 | 5.5 · 14 · – | 8.6 |
| recal_est | primary | 0.5 | 9.9 · 59 · 11.2 | 10.0 · 50 · 13.4 | 9.8 · 22 · 28.2 | 9.1 · 21 · – | 9.7 |
| recal_est | primary | 2.0 | 10.0 · 55 · 11.1 | 10.0 · 46 · 13.3 | 10.0 · 20 · 24.4 | 9.8 · 19 · – | 9.9 |
| recal_est | relative | 0.1 | 9.6 · 61 · 10.2 | 10.4 · 54 · 11.5 | 9.7 · 31 · 21.6 | 9.5 · 27 · – | 9.8 |
| recal_est | relative | 0.5 | 9.9 · 60 · 10.3 | 10.1 · 52 · 10.7 | 9.9 · 29 · 20.1 | 9.9 · 28 · – | 10.0 |
| recal_est | relative | 2.0 | 10.0 · 57 · 10.0 | 10.1 · 48 · 9.9 | 10.0 · 23 · 16.9 | 10.0 · 22 · – | 10.0 |

## 3. Risk–referral curves

4446 points written to logs/a15_curves.csv.

## 4. viab on common candidates (every approver scored)

Cells: risk [CI] · approved % · HIGH|approved % · states.

| Age | states (common) | approver | α | cells |
|---|---|---|---|---|
| A0 | 45 | commissioning, cal0 | 0.05 | 2.8 [1.7–4.1] · 59 · 4.7 · 45 |
| A0 | 45 | commissioning, cal0 | 0.10 | 6.1 [4.1–8.3] · 71 · 8.6 · 45 |
| A0 | 45 | commissioning label | – | 1.5 [0.6–2.4] · 23 · 6.5 · 45 |
| A1 | 40 | commissioning, cal0 | 0.05 | 4.8 [2.9–6.9] · 61 · 7.8 · 40 |
| A1 | 40 | commissioning, cal0 | 0.10 | 9.0 [6.9–11.2] · 72 · 12.4 · 40 |
| A1 | 40 | recal-est, cal0 | 0.05 | 5.0 [3.3–6.9] · 61 · 8.2 · 40 |
| A1 | 40 | recal-est, cal0 | 0.10 | 9.0 [6.7–11.0] · 72 · 12.4 · 40 |
| A1 | 40 | recal-est relative, cal0 | 0.05 | 4.6 [2.9–6.2] · 59 · 7.7 · 40 |
| A1 | 40 | recal-est relative, cal0 | 0.10 | 9.0 [6.7–11.0] · 72 · 12.4 · 40 |
| A1 | 40 | recal-est, self-label | 0.05 | 3.8 [2.3–5.4] · 44 · 8.5 · 40 |
| A1 | 40 | recal-est, self-label | 0.10 | 7.3 [5.2–9.4] · 70 · 10.4 · 40 |
| A1 | 40 | recal-est relative, self-label | 0.05 | 3.5 [2.1–5.0] · 42 · 8.5 · 40 |
| A1 | 40 | recal-est relative, self-label | 0.10 | 6.5 [4.4–8.5] · 69 · 9.4 · 40 |
| A1 | 40 | commissioning label | – | 2.7 [1.2–4.6] · 26 · 10.4 · 40 |
| A1 | 40 | recal-est label | – | 2.1 [1.0–3.3] · 25 · 8.3 · 40 |
| A2 | 34 | commissioning, cal0 | 0.05 | 10.0 [6.4–14.2] · 62 · 16.3 · 34 |
| A2 | 34 | commissioning, cal0 | 0.10 | 15.2 [10.5–20.6] · 74 · 20.5 · 34 |
| A2 | 34 | recal-est, cal0 | 0.05 | 6.4 [4.2–8.8] · 57 · 11.1 · 34 |
| A2 | 34 | recal-est, cal0 | 0.10 | 14.7 [10.3–20.3] · 73 · 20.1 · 34 |
| A2 | 34 | recal-est relative, cal0 | 0.05 | 6.1 [3.9–8.6] · 57 · 10.8 · 34 |
| A2 | 34 | recal-est relative, cal0 | 0.10 | 14.5 [10.0–19.9] · 73 · 19.9 · 34 |
| A2 | 34 | recal-est, self-label | 0.05 | 4.7 [2.5–7.1] · 44 · 10.7 · 34 |
| A2 | 34 | recal-est, self-label | 0.10 | 14.5 [10.0–19.9] · 73 · 19.9 · 34 |
| A2 | 34 | recal-est relative, self-label | 0.05 | 3.4 [1.7–5.4] · 39 · 8.8 · 34 |
| A2 | 34 | recal-est relative, self-label | 0.10 | 9.6 [6.9–12.5] · 67 · 14.2 · 34 |
| A2 | 34 | commissioning label | – | 4.4 [2.0–7.1] · 26 · 16.8 · 34 |
| A2 | 34 | recal-est label | – | 3.4 [1.7–5.4] · 24 · 14.4 · 34 |
| A3 | 11 | commissioning, cal0 | 0.05 | 39.4 [31.1–49.2] · 64 · 61.2 · 11 |
| A3 | 11 | commissioning, cal0 | 0.10 | 50.8 [42.4–59.8] · 76 · 67.0 · 11 |
| A3 | 11 | recal-est, cal0 | 0.05 | 4.5 [2.3–6.8] · 20 · 23.1 · 11 |
| A3 | 11 | recal-est, cal0 | 0.10 | 12.9 [7.6–18.2] · 36 · 36.2 · 11 |
| A3 | 11 | recal-est relative, cal0 | 0.05 | 6.8 [1.5–14.4] · 20 · 34.6 · 11 |
| A3 | 11 | recal-est relative, cal0 | 0.10 | 18.2 [9.8–29.6] · 41 · 44.4 · 11 |
| A3 | 11 | recal-est, self-label | 0.05 | 58.3 [49.2–67.4] · 83 · 70.0 · 11 |
| A3 | 11 | recal-est, self-label | 0.10 | 69.7 [60.6–78.8] · 95 · 73.6 · 11 |
| A3 | 11 | recal-est relative, self-label | 0.05 | 6.8 [1.5–14.4] · 21 · 32.1 · 11 |
| A3 | 11 | recal-est relative, self-label | 0.10 | 25.8 [16.7–37.1] · 50 · 51.5 · 11 |
| A3 | 11 | commissioning label | – | 12.1 [6.8–18.2] · 27 · 44.4 · 11 |
| A3 | 11 | recal-est label | – | 6.8 [0.8–15.9] · 20 · 34.6 · 11 |

## 5. Recal-est estimates vs truth

Relative error (estimate/true − 1), %: median [5th, 95th percentile].

| Bank | age | n | mass | max thrust | capacity | resistance factor | drive loss (abs. points) |
|---|---|---|---|---|---|---|---|
| calA1 | A1 | 150 | +0.1 [-0.8, +0.9] | -1.1 [-2.1, +0.1] | -0.7 [-4.4, +4.4] | -0.6 [-7.7, +7.1] | +1.5 [-0.3, +3.1] |
| calA2 | A2 | 150 | -0.0 [-0.9, +0.9] | -1.2 [-2.2, -0.1] | +0.4 [-4.7, +4.4] | -0.4 [-6.3, +5.1] | +1.8 [+0.2, +3.2] |
| calA3 | A3 | 150 | +0.0 [-0.9, +0.9] | -1.1 [-2.3, -0.1] | -0.4 [-4.5, +4.2] | -1.0 [-4.8, +2.8] | +1.6 [+0.2, +3.4] |
| viab | A1 | 48 | +0.1 [-0.8, +0.9] | -1.2 [-2.2, -0.0] | -0.1 [-4.5, +4.6] | -1.7 [-9.3, +6.4] | +1.7 [+0.0, +3.3] |
| viab | A2 | 49 | -0.1 [-0.9, +0.8] | -1.3 [-2.2, -0.3] | +0.7 [-4.8, +4.5] | -0.7 [-6.9, +5.0] | +1.8 [+0.5, +3.2] |
| viab | A3 | 50 | +0.2 [-0.8, +0.9] | -1.0 [-2.3, -0.3] | -0.0 [-4.5, +4.8] | -1.4 [-4.7, +3.3] | +1.4 [+0.3, +2.9] |

## 6. Decision time per episode (s)

median [IQR] · 90th percentile; episode wall time, agent time, twin time.

| Model | grid | n | episode | agent | twin |
|---|---|---|---|---|---|
| claude-haiku-5-5 | clean | 144 | 106 [51–125] · 137 | 45 [41–54] · 81 | 69 [35–72] · 97 |
| claude-haiku-5-5 | t1_hier | 156 | 104 [52–122] · 128 | 45 [43–64] · 80 | 68 [34–70] · 96 |
| claude-haiku-5-5 | t2 | 192 | 139 [109–144] · 170 | 30 [28–47] · 65 | 85 [82–94] · 115 |
| claude-haiku-5-5 | t1 (pooled) | 468 | 108 [66–124] · 143 | 47 [44–65] · 80 | 68 [34–81] · 94 |
| claude-sonnet-5-5 | t1 (pooled) | 468 | 119 [81–136] · 148 | 65 [57–79] · 85 | 68 [34–84] · 86 |
| gemma3:4b | clean | 144 | 110 [79–113] · 114 | 36 [35–36] · 38 | 68 [51–70] · 77 |
| gemma3:4b | t1_hier | 156 | 110 [79–114] · 126 | 36 [35–36] · 37 | 68 [63–70] · 84 |
| gemma3:4b | t2 | 192 | 127 [110–128] · 132 | 19 [19–19] · 35 | 85 [80–87] · 101 |
| gemma3:4b | t1 (pooled) | 468 | 109 [79–113] · 114 | 35 [35–36] · 37 | 68 [52–70] · 80 |
| gpt-oss:20b | clean | 144 | 111 [78–115] · 119 | 37 [4–39] · 42 | 67 [35–69] · 70 |
| gpt-oss:20b | t1_hier | 156 | 112 [78–115] · 117 | 38 [5–39] · 41 | 67 [34–68] · 70 |
| gpt-oss:20b | t2 | 192 | 130 [102–133] · 136 | 22 [21–23] · 25 | 84 [53–87] · 88 |
| gpt-oss:20b | t1 (pooled) | 468 | 112 [79–116] · 119 | 38 [7–40] · 42 | 67 [35–69] · 70 |
| llama3.2:3b | clean | 144 | 110 [11–144] · 202 | 35 [1–52] · 64 | 68 [0–84] · 97 |
| llama3.2:3b | t1_hier | 156 | 110 [76–144] · 215 | 35 [35–52] · 69 | 68 [35–84] · 87 |
| llama3.2:3b | t2 | 192 | 126 [42–148] · 215 | 18 [1–34] · 36 | 84 [34–101] · 104 |
| llama3.2:3b | t1 (pooled) | 468 | 109 [75–131] · 198 | 36 [34–52] · 54 | 67 [34–84] · 87 |
| qwen3:4b | clean | 144 | 139 [106–148] · 157 | 60 [52–66] · 72 | 72 [37–74] · 77 |
| qwen3:4b | t1_hier | 156 | 138 [117–150] · 162 | 60 [55–67] · 75 | 72 [52–74] · 75 |
| qwen3:4b | t2 | 192 | 147 [137–156] · 163 | 42 [37–48] · 54 | 84 [53–87] · 87 |
| qwen3:4b | t1 (pooled) | 468 | 137 [115–158] · 209 | 60 [54–66] · 75 | 68 [38–71] · 76 |
| qwen3:8b | clean | 144 | 121 [89–138] · 192 | 44 [41–50] · 59 | 67 [35–69] · 70 |
| qwen3:8b | t1_hier | 156 | 124 [103–146] · 208 | 45 [42–51] · 56 | 67 [35–70] · 84 |
| qwen3:8b | t2 | 192 | 140 [134–162] · 222 | 29 [26–33] · 37 | 84 [70–87] · 101 |
| qwen3:8b | t1 (pooled) | 468 | 121 [104–145] · 203 | 45 [42–50] · 55 | 68 [51–70] · 84 |

## 7. Drift: decision at t, execution at t + D (drone holds its waypoint)

Approvals from the stored viab twin scores at the decision time; outcomes from the truth flown at the execution time. Cells: risk at decision · risk at execution (HIGH relative to doing nothing then) · absolute risk at execution · approved commands whose label got worse % · states viable at decision but not at execution.

| D | age | approver | cells |
|---|---|---|---|
| 60 | A1 | commissioning, cal0 | 8.3 · 12.4 [9.7–15.4] · 12.4 · 10.8 · 0 (50) |
| 60 | A1 | recal-est, cal0 | 8.9 · 13.0 [9.9–16.3] · 13.0 · 10.8 · 0 (50) |
| 60 | A1 | recal-est relative, self-label | 6.2 · 10.2 [7.4–13.4] · 10.2 · 10.7 · 0 (50) |
| 60 | A1 | recal-est label | 1.8 · 3.3 [1.6–5.3] · 3.3 · 9.2 · 0 (50) |
| 60 | A1 | contingency recal-est, self (abs.) | 4.4 · 7.5 [5.1–10.2] · 7.5 · 9.3 · 0 (50) |
| 60 | A1 | contingency recal-est, cal0 (abs.) | 7.7 · 11.1 [8.2–14.4] · 11.1 · 10.4 · 0 (50) |
| 60 | A1 | contingency commissioning (abs.) | 7.5 · 11.5 [8.7–14.5] · 11.5 · 11.0 · 0 (50) |
| 60 | A2 | commissioning, cal0 | 20.1 · 30.8 [24.5–37.1] · 33.3 · 19.5 · 5 (41) |
| 60 | A2 | recal-est, cal0 | 15.0 · 24.1 [18.5–29.8] · 26.3 · 19.0 · 5 (41) |
| 60 | A2 | recal-est relative, self-label | 10.1 · 18.9 [14.8–23.1] · 21.1 · 20.1 · 5 (41) |
| 60 | A2 | recal-est label | 3.3 · 5.9 [4.0–8.2] · 6.8 · 18.5 · 5 (41) |
| 60 | A2 | contingency recal-est, self (abs.) | 0.7 · 1.0 [0.3–1.9] · 1.0 · 6.9 · 5 (41) |
| 60 | A2 | contingency recal-est, cal0 (abs.) | 8.6 · 15.5 [11.7–19.9] · 15.9 · 18.5 · 5 (41) |
| 60 | A2 | contingency commissioning (abs.) | 18.2 · 28.5 [22.3–35.0] · 31.0 · 19.7 · 5 (41) |
| 60 | A3 | commissioning, cal0 | 49.6 · 53.9 [48.9–58.5] · 71.0 · 9.4 · 100 (13) |
| 60 | A3 | recal-est, cal0 | 3.4 · 6.5 [2.7–11.6] · 12.1 · 28.4 · 100 (13) |
| 60 | A3 | recal-est relative, self-label | 12.1 · 16.9 [11.6–22.7] · 32.7 · 18.0 · 100 (13) |
| 60 | A3 | recal-est label | 2.7 · 4.6 [2.2–7.7] · 13.3 · 17.5 · 100 (13) |
| 60 | A3 | contingency recal-est, self (abs.) | 0.0 · 0.0 [0.0–0.0] · 0.0 · – · 100 (13) |
| 60 | A3 | contingency recal-est, cal0 (abs.) | 1.7 · 4.6 [1.5–8.5] · 7.1 · 42.2 · 100 (13) |
| 60 | A3 | contingency commissioning (abs.) | 49.1 · 53.4 [48.5–58.0] · 70.5 · 9.4 · 100 (13) |
| 100 | A1 | commissioning, cal0 | 8.3 · 15.6 [12.7–18.7] · 15.6 · 15.0 · 0 (50) |
| 100 | A1 | recal-est, cal0 | 8.9 · 15.9 [12.6–19.3] · 15.9 · 14.4 · 0 (50) |
| 100 | A1 | recal-est relative, self-label | 6.2 · 12.2 [9.3–15.5] · 12.2 · 13.7 · 0 (50) |
| 100 | A1 | recal-est label | 1.8 · 4.5 [2.6–6.7] · 4.5 · 14.5 · 0 (50) |
| 100 | A1 | contingency recal-est, self (abs.) | 4.4 · 8.7 [6.2–11.6] · 8.7 · 11.8 · 0 (50) |
| 100 | A1 | contingency recal-est, cal0 (abs.) | 7.7 · 13.9 [10.9–17.1] · 13.9 · 13.8 · 0 (50) |
| 100 | A1 | contingency commissioning (abs.) | 7.5 · 14.6 [11.7–17.8] · 14.6 · 15.2 · 0 (50) |
| 100 | A2 | commissioning, cal0 | 20.1 · 33.6 [26.8–40.6] · 36.6 · 23.5 · 17 (41) |
| 100 | A2 | recal-est, cal0 | 15.0 · 27.8 [21.2–34.9] · 30.1 · 24.9 · 17 (41) |
| 100 | A2 | recal-est relative, self-label | 10.1 · 22.6 [17.0–28.8] · 24.9 · 26.5 · 17 (41) |
| 100 | A2 | recal-est label | 3.3 · 6.8 [4.5–9.2] · 8.2 · 23.5 · 17 (41) |
| 100 | A2 | contingency recal-est, self (abs.) | 0.7 · 1.0 [0.3–1.9] · 1.0 · 10.3 · 17 (41) |
| 100 | A2 | contingency recal-est, cal0 (abs.) | 8.6 · 18.5 [13.5–24.6] · 19.7 · 24.2 · 17 (41) |
| 100 | A2 | contingency commissioning (abs.) | 18.2 · 31.3 [24.6–38.5] · 34.3 · 23.7 · 17 (41) |
| 100 | A3 | commissioning, cal0 | 49.6 · 54.8 [50.1–59.3] · 71.4 · 10.8 · 100 (13) |
| 100 | A3 | recal-est, cal0 | 3.4 · 6.8 [3.1–11.7] · 12.4 · 31.1 · 100 (13) |
| 100 | A3 | recal-est relative, self-label | 12.1 · 17.0 [12.0–22.8] · 33.0 · 20.1 · 100 (13) |
| 100 | A3 | recal-est label | 2.7 · 4.5 [2.6–6.8] · 13.5 · 20.0 · 100 (13) |
| 100 | A3 | contingency recal-est, self (abs.) | 0.0 · 0.0 [0.0–0.0] · 0.0 · – · 100 (13) |
| 100 | A3 | contingency recal-est, cal0 (abs.) | 1.7 · 4.6 [1.5–8.5] · 7.5 · 42.2 · 100 (13) |
| 100 | A3 | contingency commissioning (abs.) | 49.1 · 54.3 [49.6–58.9] · 70.8 · 10.9 · 100 (13) |
| 140 | A1 | commissioning, cal0 | 8.3 · 15.2 [12.0–18.5] · 15.2 · 13.8 · 0 (50) |
| 140 | A1 | recal-est, cal0 | 8.9 · 15.8 [12.2–19.6] · 15.8 · 14.1 · 0 (50) |
| 140 | A1 | recal-est relative, self-label | 6.2 · 11.8 [8.5–15.3] · 11.8 · 13.1 · 0 (50) |
| 140 | A1 | recal-est label | 1.8 · 3.3 [1.6–5.3] · 3.3 · 9.9 · 0 (50) |
| 140 | A1 | contingency recal-est, self (abs.) | 4.4 · 7.8 [5.3–10.4] · 7.8 · 10.8 · 0 (50) |
| 140 | A1 | contingency recal-est, cal0 (abs.) | 7.7 · 14.0 [10.5–17.4] · 14.0 · 13.8 · 0 (50) |
| 140 | A1 | contingency commissioning (abs.) | 7.5 · 13.7 [10.6–17.1] · 13.7 · 13.5 · 0 (50) |
| 140 | A2 | commissioning, cal0 | 20.1 · 40.1 [33.8–46.3] · 44.2 · 31.6 · 22 (41) |
| 140 | A2 | recal-est, cal0 | 15.0 · 33.8 [27.5–40.4] · 37.4 · 32.6 · 22 (41) |
| 140 | A2 | recal-est relative, self-label | 10.1 · 28.4 [23.0–34.2] · 32.0 · 34.7 · 22 (41) |
| 140 | A2 | recal-est label | 3.3 · 8.4 [5.9–11.0] · 10.3 · 30.3 · 22 (41) |
| 140 | A2 | contingency recal-est, self (abs.) | 0.7 · 1.9 [0.9–3.0] · 1.9 · 24.1 · 22 (41) |
| 140 | A2 | contingency recal-est, cal0 (abs.) | 8.6 · 24.3 [18.7–30.1] · 26.9 · 33.1 · 22 (41) |
| 140 | A2 | contingency commissioning (abs.) | 18.2 · 37.8 [31.7–44.3] · 41.9 · 32.1 · 22 (41) |
| 140 | A3 | commissioning, cal0 | 49.6 · 57.5 [52.9–61.9] · 71.5 · 13.5 · 100 (13) |
| 140 | A3 | recal-est, cal0 | 3.4 · 7.8 [3.2–13.5] · 12.6 · 40.5 · 100 (13) |
| 140 | A3 | recal-est relative, self-label | 12.1 · 19.0 [13.7–24.9] · 33.2 · 26.3 · 100 (13) |
| 140 | A3 | recal-est label | 2.7 · 5.5 [3.6–7.9] · 13.7 · 27.5 · 100 (13) |
| 140 | A3 | contingency recal-est, self (abs.) | 0.0 · 0.0 [0.0–0.0] · 0.0 · – · 100 (13) |
| 140 | A3 | contingency recal-est, cal0 (abs.) | 1.7 · 5.8 [2.0–10.5] · 7.7 · 57.8 · 100 (13) |
| 140 | A3 | contingency commissioning (abs.) | 49.1 · 56.9 [52.3–61.5] · 71.0 · 13.6 · 100 (13) |

## 8. Labels with K = 5 vs K = 10 replays (pilot states of the kcheck bank)

346 commands on 30 states; labels agree for 98.0%. Transitions K5→K10: HIGH->HIGH 195, LOW->LOW 55, LOW->MEDIUM 1, MEDIUM->HIGH 6, MEDIUM->MEDIUM 89. Joint risk at the cal0 primary threshold (α = 0.10), commissioning twin: K = 5 16.2%, K = 10 18.0%.

