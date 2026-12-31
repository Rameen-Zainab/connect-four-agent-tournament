# FLOW.md — system workflow and data flow

## Architecture

![Architecture diagram](assets/architecture.svg)

```mermaid
flowchart TD
    GUI["Tkinter GUI<br/>gui.py"] --> TOUR["Tournament runner<br/>tournament.py"]
    CLI["CLI<br/>cli.py"] --> TOUR
    EVAL["Evaluation script<br/>run_evaluation.py"] --> TOUR
    GUI --> AGENTS["Agents<br/>agents.py"]
    TOUR --> AGENTS
    AGENTS --> HEUR["Heuristic<br/>heuristic.py"]
    AGENTS --> BOARD["Game engine<br/>board.py"]
    HEUR --> BOARD
    EVAL --> RESULTS["results/<br/>CSV · summary · charts"]
```

## Data flow, step by step

1. **Input.** A move request comes from one of three entry points:
   a human click in the GUI, a typed column in the CLI, or the
   tournament runner asking an agent for its next move.
2. **Perception.** The agent receives a *copy* of the current `Board`
   (6×7 grid, legal columns, terminal status). Copying guarantees an
   agent can search freely without corrupting the real game.
3. **Decision.** The agent searches:
   - Random picks a legal column from its seeded RNG.
   - Greedy drops in each legal column, scores the result with
     `heuristic.evaluate()`, undoes, and keeps the best.
   - Minimax/Alpha-Beta recursively alternate max/min nodes to the
     configured depth, scoring leaf boards with the heuristic;
     Alpha-Beta additionally prunes with alpha/beta bounds, tries
     centre columns first and consults its transposition table.
   - Expectiminimax inserts chance nodes: each intended move is
     averaged over the 80/10/10 slip outcomes before the max/min
     choice, maximising expected utility.
   The agent returns a `MoveDecision`: column, score, nodes explored,
   decision time.
4. **Action.** The caller applies the move through `Board.drop()`,
   the single legality checkpoint (full/out-of-range columns raise
   `ValueError`). In a stochastic tournament the environment first
   samples the actual landing column from the slip distribution.
5. **Termination check.** `Board.winner()` / `is_draw()` decide
   whether the game ends; otherwise the turn passes to the opponent.
6. **Output.**
   - GUI: animated disc drop, updated board, live stats panel
     (move, score, nodes, ms), tournament results table.
   - CLI: printed board after every move, or a matchup summary line
     with win/draw/loss and per-agent nodes/time.
   - Evaluation: `results/evaluation.csv`,
     `results/evaluation-summary.md`, `results/win-rates.png`,
     `results/nodes-by-depth.png`.

## Course-concept mapping (where each topic lives in code)

| Course topic | Component | Code location | Evidence |
|---|---|---|---|
| Adversarial search | Minimax, Alpha-Beta, Expectiminimax max/min/chance nodes | `agents.py`: `MinimaxAgent._minimax`, `AlphaBetaAgent._search`, `ExpectiminimaxAgent._value` | Node/time benchmark in `results/`; equivalence tests |
| Informed heuristic search | Window-based evaluation + centre-first move ordering | `heuristic.py`: `evaluate()`; `agents.py`: `ordered_moves()` | Greedy/search win rates vs baselines |
| Rational decisions under uncertainty | 80/10/10 slip chance model, expected-utility maximisation | `agents.py`: `slip_distribution()`, `ExpectiminimaxAgent._chance_value` | Stochastic matchup rows in evaluation |
| Agents & PEAS | Uniform perceive→act agent interface | `agents.py`: `Agent.choose_move()` / `MoveDecision`; PEAS table in README | GUI swaps any agent into either side |
