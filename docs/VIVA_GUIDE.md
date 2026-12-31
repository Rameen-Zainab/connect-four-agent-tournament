# Viva Guide — likely questions with easy-words answers

Every member must answer individually, including about parts they did
not personally write. Learn the whole system; your assigned component
is where you should be strongest.

## Everyone must know

**Q: What does your system do, in one line?**
It runs a Connect Four tournament between five AI agents — Random and
Greedy baselines, Minimax, Alpha-Beta and Expectiminimax — and measures
win rates, nodes explored and decision time fairly and reproducibly.

**Q: Which three course topics did you integrate, and where?**
(1) Adversarial search — Minimax/Alpha-Beta/Expectiminimax in
`agents.py`. (2) Informed heuristic search — the window-based
evaluation function in `heuristic.py` plus centre-first move ordering.
(3) Rational decisions under uncertainty — Expectiminimax's chance
nodes with the 80/10/10 slip model. Plus agents/PEAS: one
perceive→act interface for all agents.

**Q: What is PEAS for your agent?**
Performance: win rate, then decision time. Environment: 6×7 Connect
Four board, deterministic normally, stochastic in slip mode.
Actuators: choosing a column 0–6. Sensors: the full board state and
legal moves (fully observable).

**Q: Why Connect Four?**
Branching factor ≤7 and 42 plies: deep enough that search, pruning
and heuristics visibly matter, fast enough to demo live. Tic-Tac-Toe
is trivial; Chess is too slow for plain Minimax in Python.

**Q: What is your baseline and why two of them?**
Random (weak: proves legal play) and Greedy 1-ply heuristic (strong:
search must beat it to prove lookahead adds value).

**Q: How is the evaluation fair and reproducible?**
Seeded RNG, first player alternates (Connect Four favours the first
player), fixed benchmark positions, game counts stated, sampling
noise admitted (±7–11 points).

**Q: How did you use AI assistance?**
Honestly, as recorded in AI_USAGE.md: Muse helped plan, implement,
test and document; we verified with tests and measured evaluation,
and the GitHub commits are our own.

## Mubashra Imaan — engine and heuristic

**Q: How does win detection work?**
From every occupied cell, check four directions (horizontal,
vertical, both diagonals) for four equal discs; bounds-checked so
windows never wrap off the board. All four directions are unit-tested.

**Q: Explain the heuristic.**
Score all 69 windows of four cells: three of mine + one empty = 120,
two + two empty = 12, centre discs +6 each. Opponent patterns count
×1.15 so the agent blocks threats. Contested windows score 0 because
they can never become four in a row.

**Q: Why is depth-limited search needed at all?**
The full game tree is astronomically large; at the depth limit we
cannot see terminal positions, so the heuristic estimates them.

## Rameen Zainab — agents

**Q: Minimax in easy words?**
I assume the opponent always picks the move worst for me. Max nodes
are my choices, min nodes are theirs; I pick the move whose worst
case is best.

**Q: What does Alpha-Beta change — answer or speed?**
Only speed. It prunes branches that cannot affect the final choice,
so it returns exactly Minimax's score at the same depth. Our tests
prove score equality; the benchmark shows the node reduction.

**Q: Why does move ordering matter?**
Pruning works when good moves come first. Centre columns join the
most winning windows, so trying 3,2,4,1,5,0,6 first cuts far more.

**Q: Transposition table — what and what is the trap?**
Cache of already-evaluated positions keyed by (board, depth, side to
move). The trap: after a cut-off the value is only a bound, not exact,
so we cache exact values only.

**Q: Expectiminimax vs Minimax?**
Minimax assumes moves happen exactly as intended. Expectiminimax adds
chance nodes: my disc lands where intended with p=0.8 and slips
left/right with p=0.1 each, so it maximises *expected* utility and
prefers moves that stay good even if the disc slips.

**Q: Why is Expectiminimax only depth 3?**
Chance nodes multiply the tree by up to 3 per ply; depth 4 took ~10 s
per move on our machine. That trade-off is documented, not hidden.

## Fatima Rehan — tournament and evaluation

**Q: How does the tournament runner work?**
It takes agent factories, plays N seeded games alternating who starts,
optionally applies the slip environment to every move, and aggregates
wins/draws/losses, average moves, nodes and milliseconds per decision.

**Q: Why does the GUI run search in a thread?**
So the window stays responsive while an agent thinks; the result is
posted back to the UI thread for the animated drop and stats update.

**Q: What do nodes explored and decision time tell us?**
Search effort. Alpha-Beta's win is same decision, far fewer nodes —
which buys extra depth in the same time budget.

**Q: What are your system's limitations?**
Hand-tuned heuristic, depth limits, Expectiminimax depth 3, 20–50
games per matchup (sampling noise), designed slip probabilities.
Future work: iterative deepening, learned evaluation, opening book.

## Live-modification drills (practise these)
- Change Greedy's opponent weight in `heuristic.py` and re-run tests.
- Change the slip probabilities in `agents.py` and show a stochastic
  tournament from the CLI.
- Add a depth value in the GUI and explain the time/strength trade-off.
- Run one matchup with a different `--seed` and explain why results
  change slightly but conclusions hold.

## Abdul Rauf — CLI, GUI and documentation

**Q: How does the GUI stay responsive while an agent thinks?**
Search runs in a background thread; the finished MoveDecision is
posted back to the UI thread, which animates the disc drop and
updates the live stats panel (move, score, nodes, milliseconds).

**Q: Why Tkinter and not a web frontend?**
Tkinter ships with Python, so the demo runs anywhere with zero
installs. The GUI is only a presentation layer — all rules live in
the tested core modules, so the CLI and tests never depend on it.

**Q: What does the CLI add over the GUI?**
Scriptability and reproducibility: seeded tournaments from one
command, which is how the evaluation evidence was produced and how
an assessor can re-run it.

**Q: Where is AI assistance documented?**
In AI_USAGE.md — tool, representative prompts, decisions, validation
and corrections — as the brief requires.
