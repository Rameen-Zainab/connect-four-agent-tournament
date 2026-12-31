# REFLECTION.md — challenges, limitations and future work

## What we built
A Connect Four agent tournament that compares two baselines (Random,
Greedy) against Minimax, Alpha-Beta (move ordering + transposition
table) and Expectiminimax (80/10/10 slip chance model), through a
Tkinter GUI with live search statistics, a CLI, a seeded tournament
runner, 31 unit tests and a reproducible evaluation with charts.

## Challenges
- **Search explosion:** Connect Four's branching factor (≤7) makes
  plain Minimax expensive beyond depth ~6 in Python, and
  Expectiminimax's chance nodes multiply the tree by up to 3 per ply
  (a depth-4 decision took ~10 s on the build machine). Depth limits,
  pruning, ordering and caching are therefore not optional extras —
  they are what make the agents usable live.
- **Correct caching:** a transposition table that stores alpha/beta
  bounds as exact values silently corrupts scores. We cache only
  exact values and prove correctness with score-equality tests
  against plain Minimax.
- **Fair evaluation:** Connect Four rewards the first player, so
  naive win rates measure move order. Alternating the first player
  and seeding all randomness were essential for believable numbers.
- **Heuristic tuning:** hand-chosen weights can make agents attack
  when they should block; weighting opponent threats ×1.15 fixed the
  observed behaviour and is verified by block-the-win tests.

## Limitations (stated honestly)
- Depth-limited search with a hand-tuned heuristic is **not** optimal
  Connect Four play; a perfect solver exists but is out of scope.
- Expectiminimax is practical only to depth 3, so in the stochastic
  environment it trades lookahead for uncertainty modelling.
- Matchups use 20–50 games, so win rates carry ±7–11 points of
  sampling noise. More games would tighten the estimates at the cost
  of runtime.
- The slip model (80/10/10) is a designed environment, not measured
  from a physical system.
- The GUI was compile-checked in a headless environment; a visual run
  by the team is still required before recording the demo.

## Lessons learned
- Pruning and move ordering change what depth is affordable, which
  changes playing strength more than small heuristic tweaks.
- An agent that models uncertainty (Expectiminimax) and an agent that
  searches deeper (Alpha-Beta) optimise different things; the right
  choice depends on the environment, which is exactly the trade-off
  the evaluation is designed to expose.
- Reproducibility (seeds, fixed positions, scripted evaluation) is
  what turns "our agent is good" into evidence.

## Future improvements
- Iterative deepening with a time budget instead of fixed depth.
- Learned evaluation function from self-play data.
- Opening book for the first moves.
- Larger tournaments (200+ games) run overnight for tighter statistics.
- A second game (e.g. Gomoku) behind the same agent interface to show
  generality.
