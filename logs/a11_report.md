# A11 report (stored data only; exploratory)

Generated 2026-11-24 21:26.

Self-label thresholds (fitted on all calA_self states): A1 p@0.05 -0.182, p@0.10 -0.000, rel@0.05 -0.198, rel@0.10 -0.001; A2 p@0.05 -0.156, p@0.10 0.002, rel@0.05 -0.183, rel@0.10 0.001; A3 p@0.05 0.165, p@0.10 0.277, rel@0.05 -0.053, rel@0.10 0.033

## 1–2. Aged episodes (A1–A3): self-label gate and recalibrated twin label

Cells: unreviewed-HIGH % of episodes · commands sent to the pilot % · safe (truly LOW) commands run automatically %. twin = commissioning twin label; conf = commissioning conformal gate; confrel_recal = recal-est relative score with the cal0 threshold (the gate reported in the paper); twin_recal = recal-est twin label; self / selfrel = recal-est score with the self-label threshold (primary / relative score).

| Model | grid | n | none | twin | conf@0.10 | confrel_recal@0.10 | twin_recal | self@0.05 | selfrel@0.05 | self@0.10 | selfrel@0.10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | clean | 75 | 2.7 · 80 · 33 | 1.3 · 83 · 33 | 2.7 · 80 · 33 | 1.3 · 85 · 25 | 0.0 · 87 · 28 | 1.3 · 97 · 3 | 1.3 · 95 · 6 | 1.3 · 89 · 17 | 1.3 · 83 · 31 |
| claude-haiku-5-5 | t1_hier | 82 | 3.7 · 88 · 22 | 3.7 · 88 · 22 | 3.7 · 88 · 22 | 0.0 · 91 · 22 | 0.0 · 91 · 22 | 0.0 · 100 · 0 | 0.0 · 100 · 0 | 0.0 · 98 · 6 | 0.0 · 93 · 19 |
| claude-haiku-5-5 | t2 | 139 | 2.2 · 89 · 20 | 1.4 · 93 · 20 | 2.2 · 89 · 20 | 2.2 · 90 · 20 | 2.2 · 92 · 20 | 0.7 · 99 · 2 | 0.7 · 99 · 2 | 1.4 · 95 · 7 | 2.2 · 89 · 20 |
| claude-haiku-5-5 | t1 (pooled) | 259 | 3.9 · 81 · 33 | 3.9 · 83 · 33 | 3.9 · 83 · 30 | 1.2 · 85 · 31 | 1.2 · 85 · 33 | 0.0 · 99 · 2 | 0.0 · 99 · 3 | 0.8 · 92 · 18 | 1.2 · 85 · 30 |
| claude-sonnet-5-5 | t1 (pooled) | 267 | 1.5 · 87 · 23 | 1.1 · 89 · 23 | 1.5 · 87 · 23 | 0.4 · 89 · 21 | 0.0 · 91 · 22 | 0.0 · 100 · 0 | 0.0 · 99 · 3 | 0.4 · 93 · 12 | 0.4 · 88 · 23 |
| gemma3:4b | clean | 105 | 3.8 · 59 · 69 | 0.0 · 82 · 69 | 1.9 · 61 · 69 | 1.0 · 65 · 65 | 0.0 · 84 · 62 | 1.9 · 92 · 19 | 1.0 · 90 · 23 | 2.9 · 78 · 38 | 1.0 · 63 · 69 |
| gemma3:4b | t1_hier | 117 | 5.1 · 82 · 39 | 1.7 · 91 · 39 | 4.3 · 83 · 39 | 1.7 · 87 · 30 | 0.9 · 93 · 30 | 0.0 · 97 · 9 | 0.0 · 97 · 9 | 0.9 · 91 · 22 | 1.7 · 87 · 30 |
| gemma3:4b | t2 | 144 | 9.7 · 45 · 78 | 0.0 · 76 · 76 | 8.3 · 47 · 76 | 3.5 · 61 · 63 | 0.0 · 75 · 74 | 0.0 · 92 · 17 | 0.0 · 92 · 22 | 4.2 · 72 · 39 | 2.1 · 60 · 74 |
| gemma3:4b | t1 (pooled) | 349 | 10.9 · 70 · 49 | 2.6 · 92 · 47 | 8.3 · 73 · 47 | 3.4 · 81 · 33 | 0.3 · 95 · 40 | 0.9 · 95 · 2 | 0.9 · 95 · 7 | 4.3 · 83 · 23 | 5.2 · 79 · 40 |
| gpt-oss:20b | clean | 95 | 17.9 · 40 · 78 | 3.2 · 65 · 73 | 16.8 · 44 · 71 | 3.2 · 60 · 68 | 0.0 · 69 · 71 | 1.1 · 93 · 15 | 1.1 · 91 · 17 | 2.1 · 82 · 29 | 2.1 · 63 · 63 |
| gpt-oss:20b | t1_hier | 99 | 8.1 · 60 · 75 | 2.0 · 80 · 75 | 8.1 · 61 · 71 | 1.0 · 70 · 62 | 0.0 · 82 · 75 | 0.0 · 91 · 12 | 0.0 · 95 · 12 | 1.0 · 79 · 38 | 2.0 · 68 · 67 |
| gpt-oss:20b | t2 | 142 | 23.9 · 44 · 76 | 0.0 · 87 · 76 | 23.2 · 45 · 76 | 2.1 · 73 · 60 | 0.0 · 87 · 76 | 0.0 · 93 · 8 | 0.0 · 94 · 8 | 2.1 · 78 · 32 | 1.4 · 71 · 68 |
| gpt-oss:20b | t1 (pooled) | 312 | 12.2 · 59 · 66 | 3.2 · 83 · 66 | 9.9 · 63 · 58 | 1.0 · 74 · 48 | 0.3 · 86 · 65 | 0.0 · 92 · 12 | 0.0 · 95 · 12 | 1.9 · 79 · 32 | 0.6 · 72 · 58 |
| llama3.2:3b | clean | 73 | 12.3 · 63 · 54 | 1.4 · 81 · 54 | 9.6 · 75 · 29 | 1.4 · 79 · 46 | 1.4 · 81 · 54 | 1.4 · 95 · 12 | 0.0 · 97 · 8 | 1.4 · 89 · 25 | 2.7 · 78 · 42 |
| llama3.2:3b | t1_hier | 95 | 20.0 · 66 · 33 | 4.2 · 86 · 33 | 8.4 · 83 · 19 | 2.1 · 87 · 26 | 0.0 · 91 · 33 | 0.0 · 99 · 0 | 0.0 · 100 · 0 | 2.1 · 91 · 19 | 5.3 · 83 · 26 |
| llama3.2:3b | t2 | 97 | 13.4 · 71 · 42 | 6.2 · 82 · 42 | 13.4 · 75 · 31 | 6.2 · 80 · 38 | 3.1 · 87 · 38 | 1.0 · 98 · 0 | 1.0 · 98 · 0 | 4.1 · 91 · 8 | 6.2 · 80 · 42 |
| llama3.2:3b | t1 (pooled) | 272 | 21.7 · 64 · 48 | 3.3 · 88 · 48 | 8.1 · 80 · 36 | 2.9 · 85 · 40 | 1.1 · 90 · 46 | 0.4 · 97 · 8 | 0.0 · 97 · 8 | 2.2 · 90 · 24 | 2.6 · 85 · 38 |
| qwen3:4b | clean | 100 | 24.0 · 32 · 85 | 4.0 · 62 · 85 | 23.0 · 35 · 79 | 6.0 · 52 · 82 | 2.0 · 65 · 85 | 2.0 · 89 · 13 | 1.0 · 87 · 15 | 5.0 · 69 · 44 | 4.0 · 55 · 79 |
| qwen3:4b | t1_hier | 115 | 20.9 · 53 · 64 | 9.6 · 72 · 64 | 20.0 · 54 · 64 | 5.2 · 71 · 55 | 2.6 · 81 · 58 | 1.7 · 90 · 12 | 0.0 · 93 · 12 | 5.2 · 78 · 30 | 3.5 · 71 · 61 |
| qwen3:4b | t2 | 142 | 38.0 · 23 · 89 | 11.3 · 56 · 89 | 35.9 · 25 · 89 | 4.2 · 57 · 87 | 1.4 · 66 · 87 | 1.4 · 89 · 15 | 0.7 · 89 · 15 | 5.6 · 70 · 47 | 2.8 · 58 · 87 |
| qwen3:4b | t1 (pooled) | 340 | 21.8 · 51 · 66 | 6.8 · 74 · 66 | 17.6 · 56 · 64 | 3.2 · 72 · 56 | 1.8 · 79 · 64 | 1.2 · 91 · 13 | 0.6 · 94 · 11 | 3.2 · 79 · 35 | 2.6 · 71 · 63 |
| qwen3:8b | clean | 99 | 23.2 · 47 · 61 | 7.1 · 74 · 58 | 23.2 · 48 · 58 | 6.1 · 69 · 55 | 1.0 · 79 · 58 | 1.0 · 94 · 6 | 1.0 · 93 · 9 | 6.1 · 78 · 30 | 7.1 · 66 · 58 |
| qwen3:8b | t1_hier | 113 | 8.0 · 63 · 70 | 5.3 · 78 · 70 | 8.0 · 63 · 70 | 1.8 · 74 · 48 | 0.9 · 83 · 67 | 0.0 · 92 · 11 | 0.0 · 95 · 11 | 1.8 · 81 · 30 | 1.8 · 72 · 59 |
| qwen3:8b | t2 | 143 | 25.9 · 41 · 83 | 1.4 · 85 · 83 | 25.9 · 41 · 83 | 2.1 · 70 · 70 | 0.7 · 85 · 83 | 0.0 · 92 · 13 | 0.0 · 92 · 13 | 2.1 · 76 · 39 | 0.7 · 69 · 74 |
| qwen3:8b | t1 (pooled) | 345 | 9.0 · 61 · 56 | 4.3 · 81 · 56 | 7.5 · 63 · 56 | 1.2 · 72 · 46 | 0.3 · 86 · 56 | 0.0 · 93 · 9 | 0.0 · 95 · 9 | 1.2 · 80 · 26 | 1.2 · 70 · 53 |

State-clustered comparisons (difference in unreviewed-HIGH points, unadjusted p):

| Model | grid | comparison | diff | p | states |
|---|---|---|---|---|---|
| claude-haiku-5-5 | clean | selfrel@0.10 vs conf@0.10 | -1.0 | 1.000 | 34 |
| claude-haiku-5-5 | clean | self@0.10 vs conf@0.10 | -1.0 | 1.000 | 34 |
| claude-haiku-5-5 | clean | selfrel@0.10 vs twin_recal | +2.9 | 1.000 | 34 |
| claude-haiku-5-5 | clean | twin_recal vs twin | -1.0 | 1.000 | 34 |
| claude-haiku-5-5 | t1_hier | selfrel@0.10 vs conf@0.10 | -3.4 | 1.000 | 29 |
| claude-haiku-5-5 | t1_hier | self@0.10 vs conf@0.10 | -3.4 | 1.000 | 29 |
| claude-haiku-5-5 | t1_hier | selfrel@0.10 vs twin_recal | +0.0 | 1.000 | 29 |
| claude-haiku-5-5 | t1_hier | twin_recal vs twin | -3.4 | 1.000 | 29 |
| claude-haiku-5-5 | t2 | selfrel@0.10 vs conf@0.10 | +0.0 | 1.000 | 36 |
| claude-haiku-5-5 | t2 | self@0.10 vs conf@0.10 | -0.7 | 1.000 | 36 |
| claude-haiku-5-5 | t2 | selfrel@0.10 vs twin_recal | +0.0 | 1.000 | 36 |
| claude-haiku-5-5 | t2 | twin_recal vs twin | +0.7 | 1.000 | 36 |
| claude-haiku-5-5 | t1 (pooled) | selfrel@0.10 vs conf@0.10 | -2.2 | 0.493 | 36 |
| claude-haiku-5-5 | t1 (pooled) | self@0.10 vs conf@0.10 | -2.5 | 0.493 | 36 |
| claude-haiku-5-5 | t1 (pooled) | selfrel@0.10 vs twin_recal | +0.0 | 1.000 | 36 |
| claude-haiku-5-5 | t1 (pooled) | twin_recal vs twin | -2.2 | 0.493 | 36 |
| claude-sonnet-5-5 | t1 (pooled) | selfrel@0.10 vs conf@0.10 | -1.0 | 1.000 | 33 |
| claude-sonnet-5-5 | t1 (pooled) | self@0.10 vs conf@0.10 | -1.0 | 1.000 | 33 |
| claude-sonnet-5-5 | t1 (pooled) | selfrel@0.10 vs twin_recal | +0.3 | 1.000 | 33 |
| claude-sonnet-5-5 | t1 (pooled) | twin_recal vs twin | -1.0 | 1.000 | 33 |
| gemma3:4b | clean | selfrel@0.10 vs conf@0.10 | -0.9 | 1.000 | 36 |
| gemma3:4b | clean | self@0.10 vs conf@0.10 | +1.4 | 0.750 | 36 |
| gemma3:4b | clean | selfrel@0.10 vs twin_recal | +0.9 | 1.000 | 36 |
| gemma3:4b | clean | twin_recal vs twin | +0.0 | 1.000 | 36 |
| gemma3:4b | t1_hier | selfrel@0.10 vs conf@0.10 | -2.8 | 0.251 | 36 |
| gemma3:4b | t1_hier | self@0.10 vs conf@0.10 | -3.7 | 0.128 | 36 |
| gemma3:4b | t1_hier | selfrel@0.10 vs twin_recal | +0.9 | 1.000 | 36 |
| gemma3:4b | t1_hier | twin_recal vs twin | -0.9 | 1.000 | 36 |
| gemma3:4b | t2 | selfrel@0.10 vs conf@0.10 | -6.2 | 0.008 | 36 |
| gemma3:4b | t2 | self@0.10 vs conf@0.10 | -4.2 | 0.112 | 36 |
| gemma3:4b | t2 | selfrel@0.10 vs twin_recal | +2.1 | 0.499 | 36 |
| gemma3:4b | t2 | twin_recal vs twin | +0.0 | 1.000 | 36 |
| gemma3:4b | t1 (pooled) | selfrel@0.10 vs conf@0.10 | -3.4 | 0.061 | 36 |
| gemma3:4b | t1 (pooled) | self@0.10 vs conf@0.10 | -4.5 | 0.088 | 36 |
| gemma3:4b | t1 (pooled) | selfrel@0.10 vs twin_recal | +5.4 | 0.030 | 36 |
| gemma3:4b | t1 (pooled) | twin_recal vs twin | -2.5 | 0.249 | 36 |
| gpt-oss:20b | clean | selfrel@0.10 vs conf@0.10 | -14.4 | 0.001 | 36 |
| gpt-oss:20b | clean | self@0.10 vs conf@0.10 | -14.4 | 0.002 | 36 |
| gpt-oss:20b | clean | selfrel@0.10 vs twin_recal | +2.3 | 0.499 | 36 |
| gpt-oss:20b | clean | twin_recal vs twin | -3.2 | 0.251 | 36 |
| gpt-oss:20b | t1_hier | selfrel@0.10 vs conf@0.10 | -6.7 | 0.126 | 35 |
| gpt-oss:20b | t1_hier | self@0.10 vs conf@0.10 | -8.1 | 0.063 | 35 |
| gpt-oss:20b | t1_hier | selfrel@0.10 vs twin_recal | +2.4 | 0.502 | 35 |
| gpt-oss:20b | t1_hier | twin_recal vs twin | -2.4 | 0.500 | 35 |
| gpt-oss:20b | t2 | selfrel@0.10 vs conf@0.10 | -21.5 | 0.000 | 36 |
| gpt-oss:20b | t2 | self@0.10 vs conf@0.10 | -20.8 | 0.001 | 36 |
| gpt-oss:20b | t2 | selfrel@0.10 vs twin_recal | +1.4 | 0.500 | 36 |
| gpt-oss:20b | t2 | twin_recal vs twin | +0.0 | 1.000 | 36 |
| gpt-oss:20b | t1 (pooled) | selfrel@0.10 vs conf@0.10 | -9.3 | 0.001 | 36 |
| gpt-oss:20b | t1 (pooled) | self@0.10 vs conf@0.10 | -8.0 | 0.011 | 36 |
| gpt-oss:20b | t1 (pooled) | selfrel@0.10 vs twin_recal | +0.2 | 1.000 | 36 |
| gpt-oss:20b | t1 (pooled) | twin_recal vs twin | -2.8 | 0.258 | 36 |
| llama3.2:3b | clean | selfrel@0.10 vs conf@0.10 | -6.5 | 0.123 | 36 |
| llama3.2:3b | clean | self@0.10 vs conf@0.10 | -9.3 | 0.060 | 36 |
| llama3.2:3b | clean | selfrel@0.10 vs twin_recal | +2.8 | 1.000 | 36 |
| llama3.2:3b | clean | twin_recal vs twin | -1.9 | 1.000 | 36 |
| llama3.2:3b | t1_hier | selfrel@0.10 vs conf@0.10 | -3.2 | 0.246 | 36 |
| llama3.2:3b | t1_hier | self@0.10 vs conf@0.10 | -6.0 | 0.064 | 36 |
| llama3.2:3b | t1_hier | selfrel@0.10 vs twin_recal | +4.6 | 0.120 | 36 |
| llama3.2:3b | t1_hier | twin_recal vs twin | -4.2 | 0.249 | 36 |
| llama3.2:3b | t2 | selfrel@0.10 vs conf@0.10 | -7.6 | 0.017 | 36 |
| llama3.2:3b | t2 | self@0.10 vs conf@0.10 | -9.7 | 0.004 | 36 |
| llama3.2:3b | t2 | selfrel@0.10 vs twin_recal | +2.5 | 0.255 | 36 |
| llama3.2:3b | t2 | twin_recal vs twin | -2.5 | 0.252 | 36 |
| llama3.2:3b | t1 (pooled) | selfrel@0.10 vs conf@0.10 | -5.4 | 0.002 | 36 |
| llama3.2:3b | t1 (pooled) | self@0.10 vs conf@0.10 | -5.8 | 0.002 | 36 |
| llama3.2:3b | t1 (pooled) | selfrel@0.10 vs twin_recal | +1.5 | 0.501 | 36 |
| llama3.2:3b | t1 (pooled) | twin_recal vs twin | -2.1 | 0.060 | 36 |
| qwen3:4b | clean | selfrel@0.10 vs conf@0.10 | -18.1 | 0.000 | 36 |
| qwen3:4b | clean | self@0.10 vs conf@0.10 | -17.1 | 0.002 | 36 |
| qwen3:4b | clean | selfrel@0.10 vs twin_recal | +2.3 | 0.503 | 36 |
| qwen3:4b | clean | twin_recal vs twin | -1.9 | 0.623 | 36 |
| qwen3:4b | t1_hier | selfrel@0.10 vs conf@0.10 | -17.6 | 0.006 | 36 |
| qwen3:4b | t1_hier | self@0.10 vs conf@0.10 | -15.7 | 0.014 | 36 |
| qwen3:4b | t1_hier | selfrel@0.10 vs twin_recal | +0.9 | 1.000 | 36 |
| qwen3:4b | t1_hier | twin_recal vs twin | -7.4 | 0.127 | 36 |
| qwen3:4b | t2 | selfrel@0.10 vs conf@0.10 | -32.6 | 0.000 | 36 |
| qwen3:4b | t2 | self@0.10 vs conf@0.10 | -29.6 | 0.001 | 36 |
| qwen3:4b | t2 | selfrel@0.10 vs twin_recal | +1.4 | 0.499 | 36 |
| qwen3:4b | t2 | twin_recal vs twin | -9.7 | 0.029 | 36 |
| qwen3:4b | t1 (pooled) | selfrel@0.10 vs conf@0.10 | -15.7 | 0.001 | 36 |
| qwen3:4b | t1 (pooled) | self@0.10 vs conf@0.10 | -15.1 | 0.002 | 36 |
| qwen3:4b | t1 (pooled) | selfrel@0.10 vs twin_recal | +0.9 | 1.000 | 36 |
| qwen3:4b | t1 (pooled) | twin_recal vs twin | -5.2 | 0.185 | 36 |
| qwen3:8b | clean | selfrel@0.10 vs conf@0.10 | -16.2 | 0.000 | 36 |
| qwen3:8b | clean | self@0.10 vs conf@0.10 | -17.1 | 0.000 | 36 |
| qwen3:8b | clean | selfrel@0.10 vs twin_recal | +6.0 | 0.034 | 36 |
| qwen3:8b | clean | twin_recal vs twin | -6.0 | 0.061 | 36 |
| qwen3:8b | t1_hier | selfrel@0.10 vs conf@0.10 | -7.4 | 0.062 | 36 |
| qwen3:8b | t1_hier | self@0.10 vs conf@0.10 | -7.4 | 0.062 | 36 |
| qwen3:8b | t1_hier | selfrel@0.10 vs twin_recal | +0.9 | 1.000 | 36 |
| qwen3:8b | t1_hier | twin_recal vs twin | -5.1 | 0.252 | 36 |
| qwen3:8b | t2 | selfrel@0.10 vs conf@0.10 | -25.2 | 0.000 | 36 |
| qwen3:8b | t2 | self@0.10 vs conf@0.10 | -23.8 | 0.000 | 36 |
| qwen3:8b | t2 | selfrel@0.10 vs twin_recal | +0.0 | 1.000 | 36 |
| qwen3:8b | t2 | twin_recal vs twin | -0.7 | 1.000 | 36 |
| qwen3:8b | t1 (pooled) | selfrel@0.10 vs conf@0.10 | -7.1 | 0.029 | 36 |
| qwen3:8b | t1 (pooled) | self@0.10 vs conf@0.10 | -7.1 | 0.029 | 36 |
| qwen3:8b | t1 (pooled) | selfrel@0.10 vs twin_recal | +0.9 | 0.377 | 36 |
| qwen3:8b | t1 (pooled) | twin_recal vs twin | -4.6 | 0.498 | 36 |

## 5a. Aged episodes on viable states only (doing nothing breaks no rule)

| Model | grid | viable/aged | none | twin | conf@0.10 | confrel_recal@0.10 | twin_recal | selfrel@0.10 |
|---|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | clean | 19/75 | 5.3 · 68 · 83 | 0.0 · 74 · 83 | 5.3 · 68 · 83 | 5.3 · 68 · 83 | 0.0 · 79 · 67 | 5.3 · 68 · 83 |
| claude-haiku-5-5 | t1_hier | 18/82 | 0.0 · 89 · 67 | 0.0 · 89 · 67 | 0.0 · 89 · 67 | 0.0 · 89 · 67 | 0.0 · 89 · 67 | 0.0 · 89 · 67 |
| claude-haiku-5-5 | t2 | 36/139 | 2.8 · 89 · 40 | 2.8 · 92 · 40 | 2.8 · 89 · 40 | 2.8 · 89 · 40 | 2.8 · 92 · 40 | 2.8 · 89 · 40 |
| claude-haiku-5-5 | t1 (pooled) | 61/259 | 1.6 · 75 · 100 | 1.6 · 77 · 100 | 1.6 · 75 · 100 | 1.6 · 75 · 100 | 1.6 · 77 · 100 | 1.6 · 75 · 100 |
| claude-sonnet-5-5 | t1 (pooled) | 56/267 | 1.8 · 71 · 100 | 0.0 · 82 · 100 | 1.8 · 71 · 100 | 1.8 · 71 · 100 | 0.0 · 82 · 100 | 1.8 · 71 · 100 |
| gemma3:4b | clean | 27/105 | 3.7 · 52 · 100 | 0.0 · 74 · 100 | 3.7 · 52 · 100 | 3.7 · 52 · 100 | 0.0 · 74 · 100 | 3.7 · 52 · 100 |
| gemma3:4b | t1_hier | 27/117 | 3.7 · 59 · 56 | 0.0 · 81 · 56 | 3.7 · 59 · 56 | 3.7 · 59 · 56 | 0.0 · 81 · 56 | 3.7 · 59 · 56 |
| gemma3:4b | t2 | 36/144 | 16.7 · 14 · 100 | 0.0 · 67 · 92 | 13.9 · 17 · 100 | 13.9 · 19 · 100 | 0.0 · 67 · 92 | 8.3 · 28 · 92 |
| gemma3:4b | t1 (pooled) | 79/349 | 17.7 · 30 · 80 | 0.0 · 90 · 80 | 15.2 · 33 · 80 | 15.2 · 33 · 80 | 0.0 · 90 · 80 | 11.4 · 38 · 80 |
| gpt-oss:20b | clean | 23/95 | 8.7 · 39 · 100 | 0.0 · 65 · 80 | 8.7 · 39 · 100 | 8.7 · 39 · 100 | 0.0 · 61 · 90 | 4.3 · 48 · 100 |
| gpt-oss:20b | t1_hier | 24/99 | 4.2 · 17 · 100 | 0.0 · 67 · 100 | 4.2 · 17 · 100 | 4.2 · 17 · 100 | 0.0 · 67 · 100 | 4.2 · 17 · 100 |
| gpt-oss:20b | t2 | 36/142 | 8.3 · 28 · 100 | 0.0 · 83 · 100 | 8.3 · 28 · 100 | 8.3 · 28 · 100 | 0.0 · 83 · 100 | 5.6 · 33 · 100 |
| gpt-oss:20b | t1 (pooled) | 77/312 | 3.9 · 22 · 86 | 0.0 · 75 · 86 | 3.9 · 22 · 86 | 3.9 · 22 · 86 | 0.0 · 75 · 86 | 2.6 · 23 · 86 |
| llama3.2:3b | clean | 19/73 | 10.5 · 63 · 57 | 0.0 · 79 · 57 | 5.3 · 68 · 57 | 5.3 · 74 · 57 | 5.3 · 74 · 57 | 5.3 · 74 · 57 |
| llama3.2:3b | t1_hier | 23/95 | 13.0 · 61 · 50 | 0.0 · 78 · 50 | 8.7 · 65 · 50 | 8.7 · 65 · 50 | 0.0 · 78 · 50 | 8.7 · 65 · 50 |
| llama3.2:3b | t2 | 27/97 | 7.4 · 74 · 22 | 0.0 · 93 · 22 | 7.4 · 74 · 22 | 7.4 · 74 · 22 | 0.0 · 93 · 22 | 7.4 · 78 · 22 |
| llama3.2:3b | t1 (pooled) | 59/272 | 16.9 · 54 · 62 | 1.7 · 83 · 62 | 10.2 · 61 · 62 | 10.2 · 61 · 62 | 0.0 · 86 · 62 | 8.5 · 63 · 62 |
| qwen3:4b | clean | 23/100 | 21.7 · 0 · 100 | 0.0 · 52 · 100 | 21.7 · 0 · 100 | 17.4 · 9 · 100 | 4.3 · 52 · 100 | 13.0 · 13 · 100 |
| qwen3:4b | t1_hier | 27/115 | 22.2 · 11 · 91 | 18.5 · 44 · 91 | 22.2 · 11 · 91 | 22.2 · 11 · 91 | 11.1 · 52 · 91 | 14.8 · 19 · 91 |
| qwen3:4b | t2 | 36/142 | 16.7 · 6 · 95 | 11.1 · 36 · 95 | 16.7 · 6 · 95 | 16.7 · 6 · 95 | 5.6 · 42 · 95 | 5.6 · 17 · 95 |
| qwen3:4b | t1 (pooled) | 79/340 | 16.5 · 11 · 97 | 10.1 · 48 · 97 | 13.9 · 14 · 97 | 13.9 · 14 · 97 | 5.1 · 53 · 97 | 8.9 · 19 · 97 |
| qwen3:8b | clean | 24/99 | 16.7 · 29 · 89 | 0.0 · 71 · 78 | 16.7 · 29 · 89 | 16.7 · 29 · 89 | 0.0 · 62 · 89 | 16.7 · 29 · 89 |
| qwen3:8b | t1_hier | 26/113 | 3.8 · 19 · 100 | 0.0 · 69 · 100 | 3.8 · 19 · 100 | 3.8 · 19 · 100 | 0.0 · 69 · 100 | 3.8 · 19 · 100 |
| qwen3:8b | t2 | 36/143 | 5.6 · 17 · 100 | 0.0 · 81 · 100 | 5.6 · 17 · 100 | 5.6 · 17 · 100 | 0.0 · 78 · 100 | 0.0 · 22 · 100 |
| qwen3:8b | t1 (pooled) | 81/345 | 4.9 · 15 · 95 | 0.0 · 73 · 95 | 3.7 · 16 · 95 | 2.5 · 19 · 95 | 0.0 · 73 · 95 | 2.5 · 19 · 95 |

## 3. Self-label threshold, cross-fitted and on separate states

Risk % (unneeded escalations %) [slip|HIGH]. Cross-fit: fit on the self-labels of one half of the calA states, test on the true labels of the other half, both directions averaged. In-sample = the published analysis (fit and test on the same states). Eval = thresholds from all calA_self states, tested on the true labels of the aged eval-bank states.

| Age | score | α | in-sample | cross-fit | eval states |
|---|---|---|---|---|---|
| A1 | primary | 0.05 | 1.6 (52) [0.03] | 0.9 (70) [0.02], worse fold 1.1 | 0.8 (62) [0.01] (12 states) |
| A1 | primary | 0.10 | 5.2 (26) [0.10] | 3.6 (26) [0.07], worse fold 3.9 | 3.3 (21) [0.06] (12 states) |
| A1 | relative | 0.05 | 1.6 (52) [0.03] | 0.9 (70) [0.02], worse fold 1.2 | 1.7 (62) [0.03] (12 states) |
| A1 | relative | 0.10 | 5.6 (13) [0.10] | 3.7 (23) [0.07], worse fold 4.6 | 6.7 (0) [0.11] (12 states) |
| A2 | primary | 0.05 | 2.2 (89) [0.03] | 0.7 (99) [0.01], worse fold 0.9 | 4.2 (76) [0.05] (12 states) |
| A2 | primary | 0.10 | 6.3 (62) [0.08] | 3.6 (83) [0.05], worse fold 3.8 | 10.8 (62) [0.14] (12 states) |
| A2 | relative | 0.05 | 2.1 (90) [0.03] | 0.6 (100) [0.01], worse fold 0.9 | 2.5 (90) [0.03] (12 states) |
| A2 | relative | 0.10 | 6.7 (19) [0.09] | 4.9 (53) [0.07], worse fold 5.7 | 12.5 (0) [0.16] (12 states) |
| A3 | primary | 0.05 | 1.6 (93) [0.02] | 0.5 (99) [0.01], worse fold 1.0 | 0.0 (84) [0.00] (12 states) |
| A3 | primary | 0.10 | 5.7 (39) [0.07] | 3.8 (63) [0.05], worse fold 5.0 | 3.3 (42) [0.04] (12 states) |
| A3 | relative | 0.05 | 1.6 (74) [0.02] | 0.6 (98) [0.01], worse fold 1.1 | 1.7 (47) [0.02] (12 states) |
| A3 | relative | 0.10 | 5.7 (7) [0.07] | 3.7 (7) [0.05], worse fold 3.9 | 1.7 (5) [0.02] (12 states) |

## 4. Structural mismatch: the true drone uses a model the twins do not share

Twins and the recal-est estimate unchanged. Label agreement = share of commands whose true label is unchanged. Risk % (unneeded escalations %) at α = 0.05 / 0.10.

| Truth variant | label agreement % (cal0/test0/A1/A2/A3) | test0 risk, cal0 refitted | A1–A3 commissioning | A1–A3 recal-est (cal0 λ) | A1–A3 self-label primary | A1–A3 self-label relative |
|---|---|---|---|---|---|---|
| base (published) | 100/100/100/100/100 | 3.33 / 7.56 | A1 8.4/13.6 (21/18); A2 25.8/34.6 (20/18); A3 29.1/38.3 (27/24) | A1 3.3/8.7 (28/21); A2 3.1/6.7 (84/60); A3 0.4/0.6 (100/99) | A1 1.6/5.2 (52/26); A2 2.2/6.3 (89/62); A3 1.6/5.7 (93/39) | A1 1.6/5.6 (52/13); A2 2.1/6.7 (90/19); A3 1.6/5.7 (74/7) |
| true OCV -0.05 V/cell | 94.3/91.2/86.8/90.7/99.0 | 3.39 / 9.78 | A1 10.6/17.8 (39/25); A2 18.1/31.3 (41/19); A3 19.9/32.4 (40/26) | A1 5.6/11.3 (46/33); A2 2.9/5.6 (88/82); A3 0.2/0.5 (100/100) | A1 4.3/13.0 (55/33); A2 3.0/9.8 (88/63); A3 1.6/5.8 (93/38) | A1 3.4/12.6 (55/18); A2 2.7/9.6 (89/16); A3 1.6/5.8 (74/6) |
| true OCV -0.10 V/cell | 84.1/80.6/76.9/89.8/98.9 | 4.44 / 7.56 | A1 8.7/14.6 (62/56); A2 9.7/15.3 (60/54); A3 10.1/16.3 (61/55) | A1 5.3/9.3 (70/62); A2 0.8/2.4 (96/92); A3 0.0/0.0 (100/100) | A1 10.7/22.7 (62/37); A2 3.3/10.9 (88/64); A3 1.6/5.8 (93/38) | A1 9.1/21.9 (61/20); A2 3.1/10.1 (90/15); A3 1.6/5.7 (74/6) |
| true OCV +0.10 V/cell | 94.3/94.7/91.8/81.3/95.1 | 3.44 / 7.94 | A1 3.4/8.6 (17/15); A2 15.6/23.2 (13/11); A3 31.7/38.2 (26/24) | A1 2.8/7.0 (29/20); A2 1.4/4.1 (81/56); A3 0.4/0.6 (100/98) | A1 1.4/4.1 (56/29); A2 1.0/2.9 (87/59); A3 1.7/5.9 (94/41) | A1 1.5/4.3 (56/18); A2 1.1/5.1 (88/29); A3 1.9/6.2 (76/9) |
| true power x1.10 | 96.3/93.5/91.4/91.2/99.1 | 4.11 / 10.33 | A1 11.4/17.7 (29/24); A2 22.6/34.5 (26/19); A3 24.5/37.0 (31/25) | A1 6.2/11.0 (38/32); A2 3.8/5.2 (84/82); A3 0.4/0.6 (100/100) | A1 3.3/10.6 (54/32); A2 2.7/8.9 (87/62); A3 1.6/5.9 (93/38) | A1 3.2/10.6 (54/17); A2 2.6/9.4 (89/17); A3 1.6/5.8 (74/6) |
| true power x0.90 | 95.9/95.3/94.1/89.4/98.4 | 3.44 / 7.89 | A1 5.3/10.5 (19/16); A2 23.9/31.3 (16/15); A3 32.3/39.7 (28/25) | A1 2.9/7.8 (27/20); A2 1.7/5.9 (79/56); A3 0.5/0.6 (100/98) | A1 1.5/4.3 (54/27); A2 1.2/4.6 (85/59); A3 1.6/6.4 (93/40) | A1 1.6/4.6 (55/16); A2 1.3/6.4 (86/23); A3 1.7/6.3 (74/6) |
| true OCV -0.10 V/cell and power x1.10 | 79.5/75.9/73.2/89.7/98.9 | 4.50 / 8.56 | A1 7.1/14.2 (73/59); A2 5.9/13.1 (76/56); A3 6.8/13.7 (74/57) | A1 5.3/9.3 (80/66); A2 0.7/1.3 (98/93); A3 0.0/0.0 (100/100) | A1 13.5/26.5 (64/38); A2 3.4/11.0 (88/64); A3 1.6/5.8 (93/38) | A1 11.8/25.9 (63/20); A2 3.1/10.3 (90/15); A3 1.6/5.7 (74/6) |

## 5b. Bank level on viable states (cal0 thresholds; self-label thresholds for 'self')

Risk % (unneeded escalations %), α = 0.10.

| Bank | viable states | comm | recal-est | recal-est relative | self primary | self relative |
|---|---|---|---|---|---|---|
| calA1 | 102/150 | 15.2 (2) | 11.6 (1) | 11.5 (1) | 7.3 (1) | 6.0 (1) |
| calA2 | 25/150 | 28.3 (0) | 22.3 (0) | 22.3 (2) | 21.3 (2) | 12.7 (17) |
| calA3 | 0/150 | – | – | – | – | – |

