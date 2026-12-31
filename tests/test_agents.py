import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from connect_four.agents import (AlphaBetaAgent, ExpectiminimaxAgent,
                                 GreedyAgent, MinimaxAgent, RandomAgent,
                                 make_agent, slip_distribution)
from connect_four.board import Board, board_from_moves
from connect_four.heuristic import evaluate


class TestHeuristic(unittest.TestCase):
    def test_empty_board_scores_zero(self):
        self.assertEqual(evaluate(Board(), 1), 0)

    def test_three_in_a_row_beats_two(self):
        three = board_from_moves([0, 6, 1, 6, 2])   # X: bottom 0,1,2
        two = board_from_moves([0, 6, 1, 6])        # X: bottom 0,1
        self.assertGreater(evaluate(three, 1), evaluate(two, 1))

    def test_won_board_is_maximum(self):
        board = board_from_moves([0, 0, 1, 1, 2, 2, 3])
        self.assertGreater(evaluate(board, 1), 100_000)
        self.assertLess(evaluate(board, 2), -100_000)


class TestAgentDecisions(unittest.TestCase):
    def test_agents_take_immediate_win(self):
        # X has bottom 0,1,2 and wins by playing column 3.
        board = board_from_moves([0, 6, 1, 6, 2, 5])
        for agent in (GreedyAgent(), MinimaxAgent(3), AlphaBetaAgent(3)):
            decision = agent.choose_move(board.copy(), 1)
            self.assertEqual(decision.move, 3, agent.name)

    def test_search_agents_block_opponent_win(self):
        # O threatens bottom 0,1,2,3; X must block column 3.
        board = board_from_moves([6, 0, 6, 1, 5, 2])
        for agent in (MinimaxAgent(3), AlphaBetaAgent(4)):
            decision = agent.choose_move(board.copy(), 1)
            self.assertEqual(decision.move, 3, agent.name)

    def test_random_agent_is_seeded_and_legal(self):
        board = board_from_moves([3, 3])
        first = RandomAgent(seed=7).choose_move(board.copy(), 1)
        second = RandomAgent(seed=7).choose_move(board.copy(), 1)
        self.assertEqual(first.move, second.move)
        self.assertIn(first.move, board.legal_moves())

    def test_decision_reports_nodes_and_time(self):
        board = board_from_moves([3, 2, 3])
        decision = AlphaBetaAgent(4).choose_move(board.copy(), 2)
        self.assertGreater(decision.nodes_explored, 0)
        self.assertGreaterEqual(decision.decision_time_s, 0)


class TestAlphaBetaEquivalence(unittest.TestCase):
    POSITIONS = [[3], [3, 3, 2, 4], [2, 3, 3, 4, 1, 5],
                 [3, 2, 4, 3, 2, 4, 5, 1]]

    def test_same_score_fewer_or_equal_nodes(self):
        for moves in self.POSITIONS:
            board = board_from_moves(moves)
            player = 1 if len(moves) % 2 == 0 else 2
            minimax = MinimaxAgent(4).choose_move(board.copy(), player)
            alphabeta = AlphaBetaAgent(4).choose_move(board.copy(), player)
            self.assertEqual(minimax.score, alphabeta.score,
                             f"position {moves}")
            self.assertLessEqual(alphabeta.nodes_explored,
                                 minimax.nodes_explored, f"position {moves}")


class TestExpectiminimax(unittest.TestCase):
    def test_slip_distribution_sums_to_one(self):
        board = Board()
        for intended in range(7):
            total = sum(p for _, p in slip_distribution(board, intended))
            self.assertAlmostEqual(total, 1.0)

    def test_slip_renormalises_at_edge(self):
        dist = dict(slip_distribution(Board(), 0))
        self.assertNotIn(-1, dist)
        self.assertAlmostEqual(dist[0], 0.80 / 0.90)
        self.assertAlmostEqual(dist[1], 0.10 / 0.90)

    def test_slip_renormalises_when_neighbour_full(self):
        board = Board()
        for i in range(6):
            board.drop(2, 1 if i % 2 == 0 else 2)
        dist = dict(slip_distribution(board, 3))
        self.assertNotIn(2, dist)
        self.assertAlmostEqual(sum(dist.values()), 1.0)

    def test_expectiminimax_plays_legal_move(self):
        board = board_from_moves([3, 3, 2])
        decision = ExpectiminimaxAgent(2).choose_move(board.copy(), 2)
        self.assertIn(decision.move, board.legal_moves())
        self.assertGreater(decision.nodes_explored, 0)


class TestFactory(unittest.TestCase):
    def test_make_agent_names_and_aliases(self):
        self.assertEqual(make_agent("alpha-beta", depth=2).name, "Alpha-Beta")
        self.assertEqual(make_agent("expecti", depth=2).name, "Expectiminimax")
        with self.assertRaises(ValueError):
            make_agent("stockfish")


if __name__ == "__main__":
    unittest.main()
