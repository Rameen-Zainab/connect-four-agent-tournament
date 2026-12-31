# DECISIONS.md — technical and architectural decisions

## 1. Game choice: Connect Four instead of Chess/Tic-Tac-Toe
- **Decision:** Connect Four on the standard 6×7 board.
- **Why:** Tic-Tac-Toe is trivially solved, so agents cannot be
  meaningfully separated. Chess has a branching factor (~35) that makes
  plain Minimax/Expectiminimax in Python too slow to demonstrate live.
  Connect Four (branching factor ≤ 7, 42 plies) is deep enough that
  search depth, pruning and heuristics visibly matter, yet fast enough
  for a live viva demo.
- **Trade-off:** Connect Four is a solved game in theory, but solving
  it needs far deeper search than our depth limits, so the comparison
  of practical agents remains valid.

## 2. Python standard library only for the core
- **Decision:** `src/connect_four/` imports nothing outside the stdlib.
- **Why:** The viva requires demonstrating on a fresh device. Zero
  installs removes the biggest reproducibility risk.
- **Alternatives considered:** pygame (nicer graphics, extra install),
  web frontend (deployment risk). Tkinter ships with Python.
- **Trade-off:** Tkinter styling is limited; we compensated with a
  custom canvas-drawn dark theme and animated disc drops.

## 3. Heuristic: window-based evaluation with threat weighting
- **Decision:** Score all 69 windows of four cells; 3-in-a-row = 120,
  2-in-a-row = 12, centre column bonus 6/disc, opponent threats
  weighted ×1.15.
- **Why:** Simple, explainable in viva, and the opponent weighting
  makes agents block instead of only building their own threats.
- **Trade-off:** Hand-tuned weights are not learned; a learned
  evaluation (e.g. logistic regression on self-play) is future work.

## 4. Alpha-Beta extras: centre-first ordering + transposition table
- **Decision:** Try columns in order 3,2,4,1,5,0,6 and cache exact
  values keyed by (board, depth, side to move).
- **Why:** Ordering is what makes pruning effective; the table reuses
  positions reached by different move orders.
- **Important correctness choice:** only *exact* values are cached.
  Caching an alpha/beta bound as if it were exact would silently
  corrupt later scores; the equivalence tests guard this.

## 5. Expectiminimax chance model: 80/10/10 slip
- **Decision:** An intended move lands in the chosen column with
  p=0.80 and slips one column left/right with p=0.10 each,
  renormalised when a neighbour is off-board or full.
- **Why:** It creates genuine uncertainty with a clean, explainable
  probability model, and the same model drives the stochastic
  tournament environment, so the agent is evaluated in the world it
  plans for.
- **Trade-off:** Chance nodes multiply the tree by up to 3 per ply, so
  Expectiminimax is capped at depth 3 in practice (documented
  limitation; see REFLECTION.md).

## 6. Fair, reproducible evaluation
- **Decision:** Seeded RNG everywhere; first player alternates between
  games; each game starts with 4 seeded random opening plies; fixed
  benchmark positions for node/time comparison.
- **Why openings:** two deterministic agents otherwise replay the
  identical game, so a "20-game" matchup would really be one game
  repeated 20 times. Varied openings make each game a fresh test.
- **Why:** Connect Four has a first-player advantage, so without
  alternation win rates would measure move order, not agent quality.
  Seeds make every table in `results/` exactly reproducible.
- **Trade-off:** 20–50 games per matchup keeps runtime sane but leaves
  ±7–11 percentage points of sampling noise; we state this instead of
  hiding it.

## 7. Baselines: Random and Greedy
- **Decision:** Two baselines of increasing strength.
- **Why:** Beating Random proves only that an agent plays legally.
  Greedy (1-ply heuristic) is the meaningful bar: search must beat it
  to demonstrate that lookahead adds value.
