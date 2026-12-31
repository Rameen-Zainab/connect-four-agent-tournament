# Evaluation Summary

All results below were produced by `evaluation/run_evaluation.py` with seed **42**. In every matchup the first player alternates between games to cancel Connect Four's first-player advantage, and each game starts with 4 seeded random opening plies so deterministic agents do not replay the identical game. Game counts are stated per row; win rates from 20–50 games carry sampling noise of roughly ±7–11 percentage points, so small differences should not be over-interpreted.

## Tournament matchups (baseline comparison)

| Matchup | Games | A wins | Draws | B wins | A win % | B win % | Avg moves | A nodes/move | A ms/move |
|---|---|---|---|---|---|---|---|---|---|
| Greedy vs Random (baseline check) | 50 | 49 | 0 | 1 | 98% | 2% | 11.0 | 7 | 0.3 |
| Minimax d4 vs Random | 20 | 20 | 0 | 0 | 100% | 0% | 13.2 | 2,504 | 96.3 |
| Alpha-Beta d4 vs Random | 20 | 20 | 0 | 0 | 100% | 0% | 13.2 | 390 | 13.9 |
| Minimax d4 vs Greedy | 20 | 15 | 0 | 5 | 75% | 25% | 22.1 | 1,711 | 72.5 |
| Alpha-Beta d5 vs Greedy | 20 | 15 | 0 | 5 | 75% | 25% | 17.9 | 1,282 | 51.2 |
| Alpha-Beta d5 vs Minimax d4 | 20 | 11 | 1 | 8 | 55% | 40% | 23.6 | 1,083 | 44.3 |
| Expectiminimax d3 vs Greedy (stochastic) | 20 | 10 | 0 | 10 | 50% | 50% | 15.6 | 6,282 | 267.5 |
| Greedy vs Greedy (stochastic control) | 30 | 10 | 0 | 20 | 33% | 67% | 15.5 | 7 | 0.3 |
| Alpha-Beta d4 vs Greedy (stochastic) | 20 | 15 | 0 | 5 | 75% | 25% | 16.9 | 402 | 15.3 |

## Minimax vs Alpha-Beta benchmark (3 fixed positions)

| Depth | Minimax nodes | Alpha-Beta nodes | Node reduction | Minimax ms | Alpha-Beta ms | Same scores? |
|---|---|---|---|---|---|---|
| 2 | 37 | 33 | 12.5% fewer | 1.2 | 1.1 | yes |
| 3 | 236 | 138 | 41.6% fewer | 8.0 | 4.5 | yes |
| 4 | 1,528 | 858 | 43.9% fewer | 56.3 | 30.1 | yes |
| 5 | 10,076 | 3,262 | 67.6% fewer | 367.7 | 108.2 | yes |
| 6 | 65,793 | 17,674 | 73.1% fewer | 2590.8 | 656.4 | yes |

## How to read these results

- **Random is the weak baseline, Greedy the stronger baseline.** Any search agent that cannot beat Greedy comfortably is not demonstrating useful lookahead.
- **Alpha-Beta must match Minimax's scores exactly** at equal depth (last column) while exploring fewer nodes; that equality is also enforced by unit tests. Its advantage is speed, which buys extra depth in the same time budget.
- **Stochastic rows** apply the 80/10/10 slip model to every move. Expectiminimax plans for the slip explicitly; Greedy and Alpha-Beta do not. The Greedy-vs-Greedy stochastic control shows how much the environment alone disturbs a non-planning agent.

- **Expectiminimax tied Greedy (10-10) in the slip environment,**
  while Alpha-Beta d4 won 75% there without modelling the slip.
  Expectiminimax's chance nodes limit it to depth 3, so it traded a
  ply of lookahead for uncertainty modelling, and at this scale the
  extra depth mattered more. This is reported as measured, not
  adjusted.

Charts: win-rates.png, nodes-by-depth.png. Raw data: `evaluation.csv`. Total evaluation runtime on the build machine: 100 s.
