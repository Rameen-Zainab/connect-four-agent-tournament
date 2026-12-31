import io
import os
import sys
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from connect_four.agents import make_agent
from connect_four.cli import main as cli_main
from connect_four.tournament import play_game, run_matchup


def factory(kind, depth=3):
    return lambda seed: make_agent(kind, depth=depth, seed=seed)


class TestTournament(unittest.TestCase):
    def test_game_terminates_with_valid_winner(self):
        result = play_game(make_agent("greedy"), make_agent("random", seed=1))
        self.assertIn(result.winner, (0, 1, 2))
        self.assertLessEqual(len(result.moves), 42)

    def test_matchup_counts_add_up(self):
        result = run_matchup(factory("greedy"), factory("random"),
                             games=10, seed=42)
        self.assertEqual(result.a_wins + result.draws + result.b_wins, 10)

    def test_seeded_tournament_is_reproducible(self):
        first = run_matchup(factory("greedy"), factory("random"),
                            games=10, seed=123)
        second = run_matchup(factory("greedy"), factory("random"),
                             games=10, seed=123)
        self.assertEqual((first.a_wins, first.draws, first.b_wins),
                         (second.a_wins, second.draws, second.b_wins))

    def test_stochastic_matchup_runs(self):
        result = run_matchup(factory("expectiminimax", depth=2),
                             factory("greedy"), games=4, seed=5,
                             stochastic=True)
        self.assertEqual(result.a_wins + result.draws + result.b_wins, 4)
        self.assertTrue(result.stochastic)


class TestCli(unittest.TestCase):
    def test_agents_command(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = cli_main(["agents"])
        self.assertEqual(code, 0)
        self.assertIn("alphabeta", out.getvalue())

    def test_tournament_command_smoke(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = cli_main(["tournament", "--a", "greedy", "--b", "random",
                             "--games", "4", "--seed", "42"])
        self.assertEqual(code, 0)
        self.assertIn("Greedy vs Random", out.getvalue())


if __name__ == "__main__":
    unittest.main()


class TestOpeningVariation(unittest.TestCase):
    def test_opening_moves_vary_games_but_stay_reproducible(self):
        first = run_matchup(factory("greedy"), factory("greedy"),
                            games=6, seed=9, opening_moves=4)
        second = run_matchup(factory("greedy"), factory("greedy"),
                             games=6, seed=9, opening_moves=4)
        self.assertEqual((first.a_wins, first.draws, first.b_wins),
                         (second.a_wins, second.draws, second.b_wins))
        self.assertEqual(first.a_wins + first.draws + first.b_wins, 6)
