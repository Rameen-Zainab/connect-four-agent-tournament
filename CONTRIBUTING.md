# CONTRIBUTING.md — team responsibilities and contributions

> Note: the CCP brief states exactly 3 students per team. This team
> of **4 was approved by the course instructor** (Maryam Afzal).
> Section: **A8**.

| Member | Roll number | GitHub username | Assigned components |
|---|---|---|---|
| Rameen Zainab | F2024376148 | [@Rameen-Zainab](https://github.com/Rameen-Zainab) | Team lead; agents (`agents.py`): Minimax, Alpha-Beta, Expectiminimax, slip model; agent tests |
| Mubashra Imaan | F2024376359 | [@f2024376359-cpu](https://github.com/f2024376359-cpu) | Game engine (`board.py`), heuristic (`heuristic.py`), board/heuristic tests |
| Fatima Rehan | F2024376172 | [@fatimarehan9858-dev](https://github.com/fatimarehan9858-dev) | Tournament runner (`tournament.py`), evaluation script, charts and results |
| Abdul Rauf | F2024376006 | [@abdulraufgillani62-design](https://github.com/abdulraufgillani62-design) | CLI (`cli.py`), Tkinter GUI (`gui.py`), documentation and demo recording |

## How contributions are evidenced
- Each member commits **their own components from their own GitHub
  account**, following the 23-commit plan in `docs/COMMIT_PLAN.md`
  (Rameen 8 commits, the other three members 5 each; every commit a meaningful, reviewable change).
- Branches: `feature/agents`, `feature/engine`, `feature/evaluation`,
  `feature/interface`, merged into `main` via pull requests reviewed
  by another member.
- Every member must understand the whole system for the individual
  viva, not only their component; `docs/VIVA_GUIDE.md` is the shared
  preparation document, with a section per member.

## Working rules
1. Never commit secrets, `.env` values, `__pycache__` or virtualenvs.
2. Run `python -m unittest discover -s tests -v` before every push.
3. If you change agent/heuristic behaviour, re-run
   `python evaluation/run_evaluation.py` and commit the new `results/`.
4. Meaningful commit messages: `Add alpha-beta pruning with move
   ordering`, not `update` or `final final`.
5. Record any further AI assistance in `AI_USAGE.md`.
