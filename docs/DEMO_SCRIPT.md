# Demo Script — 2–3 minute recorded demonstration

Record your screen with voiceover. Practise once first; keep the GUI
and a terminal ready. Total target: about 2 minutes 40 seconds.

## Before recording
- `python run_gui.py` open, Red = Human, Yellow = Alpha-Beta, depth 5.
- Terminal open in the project folder.
- `results/win-rates.png` and `results/nodes-by-depth.png` ready to show.

## Script

**0:00–0:25 — Problem and solution (GUI visible)**
"This is our CCP project B05, a game-playing agent tournament. The
problem: how do different AI search strategies actually compare —
in strength, speed and robustness — on the same game? We built a
Connect Four system with five agents: Random and Greedy baselines,
Minimax, Alpha-Beta, and Expectiminimax for uncertain environments."

**0:25–1:05 — Live game vs Alpha-Beta**
Click two or three columns, let Yellow reply each time.
"I'm playing Red against Alpha-Beta at depth 5. Watch the live stats:
chosen column, score, nodes explored and decision time. The disc
drop is animated, and search runs in a background thread so the
interface never freezes."

**1:05–1:35 — Agent vs agent + tournament panel**
Set Red = Expectiminimax, Yellow = Greedy, press New Game, let a few
moves play. Then click **Run Tournament**.
"Any agent can play any side. Expectiminimax plans for a disc that
can slip into a neighbouring column — 80 percent intended, 10
percent each side. The tournament panel runs 20 seeded games,
alternating who starts, because Connect Four favours the first
player."

**1:35–2:10 — CLI reproducibility (terminal)**
Run:
`python run_cli.py tournament --a alphabeta --b greedy --games 20 --depth 4 --seed 42`
"Everything is seeded, so this exact result reproduces on any
machine. The core uses only the Python standard library — zero
installs."

**2:10–2:40 — Evaluation evidence (charts)**
Show `results/win-rates.png`, then `results/nodes-by-depth.png`.
"Our evaluation compares every agent against Random and Greedy
baselines, and in a stochastic slip environment. The key result:
Alpha-Beta returns exactly Minimax's scores while exploring far
fewer nodes, which buys deeper search in the same time. All numbers
are in results/evaluation.csv with game counts and seeds."

**2:40–2:55 — Close**
"Course topics integrated: adversarial search, heuristic search, and
rational decisions under uncertainty, with agents and PEAS as the
design frame. Thank you."

## If something fails during recording
- GUI slow at depth 7: drop to depth 5 (that is the trade-off story).
- Tournament panel busy: the CLI command shows the same evidence.
- Never fake a result on camera; re-run with the stated seed instead.
