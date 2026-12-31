# AI_USAGE.md — AI-assisted development record

The CCP brief requires AI-assisted development and honest documentation
of it. This file records how AI was actually used for this project.

## Tool used
- **Muse** (Meta's personal AI agent), used as the AI coding/agent
  development tool for planning, implementation, testing, evaluation
  and documentation, under the direction of the team member who
  commissioned the project.

## Representative prompts (paraphrased from the actual requests)
1. "I have a project; I will give you all the details and you will make
   it in the best way possible." — followed by the CCP brief PDF.
2. "This is a difficult project; it is your responsibility to fulfil
   all the requirements, and tell me where my help is needed."
3. After a comparison of catalogue options: "Build B05 Game-Playing
   Agent Tournament."

The AI first analysed the brief, explained every requirement
(3 course topics, 2 beyond-class tools, baseline evaluation, GitHub
history, ZIP contents, demo, viva), recommended B05 over the other
catalogue options with reasoning (same rubric for all tiers; topics
the team had already studied; live-demo friendly), and flagged the
parts only humans can do: creating the GitHub repository, committing
from each member's own account, and recording the demo.

## Development strategy
- **Plan:** specification first — game choice, agent list, course-topic
  mapping, evaluation design — before writing code (see DECISIONS.md).
- **Explore:** beyond-class techniques investigated and actually used:
  transposition tables and move ordering for search optimisation,
  matplotlib for evaluation charts, a unittest/pytest-compatible test
  suite, and a Git/GitHub contribution workflow (docs/COMMIT_PLAN.md).
- **Build:** incremental modules (board → heuristic → agents →
  tournament → CLI → GUI), each verified before the next was added.
- **Verify:** 31 unit tests, seeded tournaments, a node/time benchmark
  and a from-ZIP reproducibility check (results/test-report.txt,
  results/evaluation-summary.md).
- **Reflect:** limitations and corrections recorded below and in
  REFLECTION.md.

## Decisions the AI made, and how they were checked
| Decision | Validation |
|---|---|
| Connect Four over Chess/Tic-Tac-Toe | Branching-factor/runtime reasoning; live agent response times measured in evaluation |
| Stdlib-only core, Tkinter GUI | Tests/CLI run with no installs; GUI code compile-checked |
| Heuristic weights (120/12/6, opponent ×1.15) | Agents take immediate wins and block immediate losses (unit tests); win rates vs baselines measured |
| Cache only exact transposition values | Alpha-Beta vs Minimax score-equality tests on fixed positions |
| 80/10/10 slip model with renormalisation | Probability sums and edge/full-column renormalisation unit-tested |
| Alternating first player in matchups | Removes first-player advantage from win rates |

## Corrections and challenges encountered
- **Expectiminimax cost:** at depth 4 a single decision took ~10 s on
  the build machine because chance nodes multiply the tree by up to
  3 per ply. The agent is therefore used at depth 3, and this
  limitation is documented rather than hidden.
- **pytest availability:** pytest was not installed in the build
  environment, so the suite was written with the standard-library
  `unittest` framework (which pytest can also run unchanged) instead
  of claiming pytest results that were never produced.
- **GUI verification limit:** the build environment is headless, so
  the GUI was verified by compilation and by keeping all rules in the
  tested core modules; the team must do one visual run before the
  demo recording.

## What AI did NOT do
- It did not create the GitHub repository or any commits. The brief
  requires at least 20 meaningful commits with contributions from all
  four members on their own accounts; `docs/COMMIT_PLAN.md` splits
  this codebase into 24 logical commits for the members to make
  themselves. Faking commit history would violate the brief.
- It did not invent team names, section, deadline or results. Every
  number in `results/` and README comes from an actual run.

## Team responsibility
Every member must be able to explain, verify and adapt the submitted
system. `docs/VIVA_GUIDE.md` prepares each member for questions on the
whole system plus their assigned component.
