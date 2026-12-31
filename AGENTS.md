# AGENTS.md — guidance for AI coding agents working in this repository

## Project context
CCP (Complex Computing Problem) semester project **B05 — Game-Playing
Agent Tournament** for Introduction to Artificial Intelligence
(University of Management and Technology, School of Artificial
Intelligence, instructor Maryam Afzal, section A8; team of four —
Rameen Zainab, Mubashra Imaan, Fatima Rehan, Abdul Rauf — approved by
the instructor although the brief states three per team).

The system is a Connect Four (6×7) tournament comparing five agents —
Random and Greedy (baselines), Minimax, Alpha-Beta with move ordering
and a transposition table, and Expectiminimax with an 80/10/10 slip
chance model — through a Tkinter GUI, a CLI, a seeded tournament
runner, unit tests and a reproducible evaluation.

## Repository structure
```
src/connect_four/board.py       game engine: rules, legal moves, win/draw, undo
src/connect_four/heuristic.py   window-based evaluation function (69 windows)
src/connect_four/agents.py      the five agents + slip chance model
src/connect_four/tournament.py  seeded matchups, alternating first player
src/connect_four/cli.py         terminal interface (play / tournament / agents)
src/connect_four/gui.py         Tkinter GUI (presentation layer only)
run_cli.py / run_gui.py         entry points that work without installation
tests/                          unittest suite (also pytest-compatible)
evaluation/run_evaluation.py    produces results/ CSV, summary and charts
results/                        measured evaluation output + test report
docs/                           viva guide, demo script, commit plan
assets/architecture.svg         architecture diagram
samples/                        sample inputs and outputs
```

## Conventions and constraints
- **Standard library only in `src/`**. The core must run on any
  machine with Python 3.10+ and zero installs (viva requirement).
  `matplotlib`/`pytest` are optional, evaluation/test conveniences only.
- All move legality goes through `Board.drop()`; never write to
  `board.grid` directly outside `board.py` (tests may construct grids).
- Agents receive a **copy** of the board and must return a
  `MoveDecision(move, score, nodes_explored, decision_time_s, name)`.
- Alpha-Beta must return the **same score as Minimax at equal depth**;
  `tests/test_agents.py::TestAlphaBetaEquivalence` enforces this. Only
  cache exact transposition-table values, never alpha/beta bounds.
- All randomness is seeded (`random.Random(seed)`); never use the
  global RNG in tournament/evaluation paths — reproducibility is graded.
- The GUI must never be required by tests, CLI or evaluation, and
  search must run off the UI thread in the GUI.
- No API keys, credentials or `.env` values in the repository. The
  project needs none.
- Do not fabricate results: every number in README/results must come
  from an actual run of `evaluation/run_evaluation.py` or the tests.

## Before committing a change
1. `python -m unittest discover -s tests -v` — all tests pass.
2. `python run_cli.py tournament --a greedy --b random --games 10 --seed 42`
3. If agent/heuristic behaviour changed, re-run
   `python evaluation/run_evaluation.py` and update README numbers.
4. Keep commit messages meaningful and scoped to one component
   (see `docs/COMMIT_PLAN.md`).
