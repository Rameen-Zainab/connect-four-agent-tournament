# Commit Plan — 23 meaningful commits across 4 members

The brief requires **at least 20 meaningful commits** with
contributions from **all members using their own accounts**. This
team of 4 was approved by the instructor (the brief states 3).

How to use this plan honestly: the system was developed with AI
assistance (see `AI_USAGE.md`). Each member takes ownership of
their assigned components below — they read the code, run it, run
the related tests, fix or improve anything they find, and only then
commit it from their own account. Committing in the order below
integrates the system step by step, and the repository stays
runnable/testable at each stage. Do not backdate commits or commit
work you have not reviewed and cannot explain in the viva.

Setup (Rameen, once): repository
`connect-four-agent-tournament` created; Mubashra, Fatima and Abdul
added as collaborators and invitations accepted. Everyone clones
the repository (GitHub Desktop is easiest) and pulls before each of
their commits to avoid conflicts.

| # | Member | Commit message | Files |
|---|---|---|---|
| 1 | Rameen Zainab | Initialise repository with README, gitignore and project config | README.md, .gitignore, .env.example, requirements.txt |
| 2 | Mubashra Imaan | Add Connect Four board engine with legal-move and win/draw rules | src/connect_four/board.py, src/connect_four/__init__.py |
| 3 | Mubashra Imaan | Add window-based heuristic evaluation function | src/connect_four/heuristic.py |
| 4 | Rameen Zainab | Add Random, Greedy, Minimax, Alpha-Beta and Expectiminimax agents | src/connect_four/agents.py |
| 5 | Fatima Rehan | Add seeded tournament runner with alternating first player | src/connect_four/tournament.py |
| 6 | Abdul Rauf | Add CLI for playing against agents and running tournaments | src/connect_four/cli.py, run_cli.py |
| 7 | Abdul Rauf | Add Tkinter GUI with animated board, live stats and tournament panel | src/connect_four/gui.py, run_gui.py |
| 8 | Mubashra Imaan | Add board and heuristic unit tests | tests/test_board.py, tests/__init__.py |
| 9 | Rameen Zainab | Add agent tests incl. Alpha-Beta/Minimax score equality | tests/test_agents.py |
| 10 | Fatima Rehan | Add tournament reproducibility and CLI tests | tests/test_tournament_and_cli.py |
| 11 | Fatima Rehan | Add evaluation script with baseline matchups and node benchmark | evaluation/run_evaluation.py |
| 12 | Fatima Rehan | Add measured evaluation results (CSV and summary) | results/evaluation.csv, results/evaluation-summary.md |
| 13 | Fatima Rehan | Add evaluation charts for win rates and nodes by depth | results/win-rates.png, results/nodes-by-depth.png |
| 14 | Rameen Zainab | Add test report from full test-suite run | results/test-report.txt |
| 15 | Mubashra Imaan | Document system flow and architecture | FLOW.md, assets/architecture.svg |
| 16 | Abdul Rauf | Record technical decisions and trade-offs | DECISIONS.md |
| 17 | Abdul Rauf | Document AI-assisted development process | AI_USAGE.md |
| 18 | Mubashra Imaan | Add reflection on challenges, limitations and future work | REFLECTION.md |
| 19 | Abdul Rauf | Add contributing guide and agent instructions | CONTRIBUTING.md, AGENTS.md |
| 20 | Fatima Rehan | Add viva preparation guide for all members | docs/VIVA_GUIDE.md |
| 21 | Fatima Rehan | Add 2-3 minute demonstration recording script | docs/DEMO_SCRIPT.md |
| 22 | Rameen Zainab | Add sample inputs and outputs | samples/sample-input.txt, samples/sample-output.txt |
| 23 | Mubashra Imaan | Add commit plan and contribution record | docs/COMMIT_PLAN.md |

Commit counts: Rameen 5, Mubashra 6, Fatima 7, Abdul 5 — 23 total.

Tips:
- Before your commit, run `python -m unittest discover -s tests`
  and make sure everything still passes.
- Pull before pushing; if GitHub Desktop shows a conflict, stop
  and resolve it together instead of force-pushing.
- After the final commit, verify the repository on GitHub shows
  all four contributors and at least 20 commits, then download the
  final ZIP from GitHub (Code → Download ZIP) for submission so
  the ZIP matches the repository exactly.
