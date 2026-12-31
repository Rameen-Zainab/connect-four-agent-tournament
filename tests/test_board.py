import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from connect_four.board import Board, board_from_moves


class TestBoard(unittest.TestCase):
    def test_disc_falls_to_bottom(self):
        board = Board()
        self.assertEqual(board.drop(3, 1), 5)
        self.assertEqual(board.drop(3, 2), 4)
        self.assertEqual(board.grid[5][3], 1)

    def test_horizontal_win(self):
        board = board_from_moves([0, 0, 1, 1, 2, 2, 3])
        self.assertEqual(board.winner(), 1)

    def test_vertical_win(self):
        board = board_from_moves([2, 3, 2, 3, 2, 3, 2])
        self.assertEqual(board.winner(), 1)

    def test_diagonal_up_win(self):
        # X builds (5,0),(4,1),(3,2),(2,3)
        board = board_from_moves([0, 1, 1, 2, 3, 2, 2, 3, 3, 6, 3])
        self.assertEqual(board.winner(), 1)

    def test_diagonal_down_win(self):
        # Mirror of the diagonal-up game
        board = board_from_moves([6, 5, 5, 4, 3, 4, 4, 3, 3, 0, 3])
        self.assertEqual(board.winner(), 1)

    def test_no_winner_on_empty_board(self):
        self.assertEqual(Board().winner(), 0)
        self.assertFalse(Board().is_terminal())

    def test_full_column_rejected(self):
        board = Board()
        for i in range(6):
            board.drop(0, 1 if i % 2 == 0 else 2)
        self.assertNotIn(0, board.legal_moves())
        with self.assertRaises(ValueError):
            board.drop(0, 1)

    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            Board().drop(7, 1)
        with self.assertRaises(ValueError):
            Board().drop(-1, 1)

    def test_draw_detection(self):
        # A full board pattern with no four in a row (pairs pattern).
        grid = [
            [1, 1, 2, 2, 1, 1, 2],
            [2, 2, 1, 1, 2, 2, 1],
            [1, 1, 2, 2, 1, 1, 2],
            [2, 2, 1, 1, 2, 2, 1],
            [1, 1, 2, 2, 1, 1, 2],
            [2, 2, 1, 1, 2, 2, 1],
        ]
        board = Board(grid)
        self.assertEqual(board.winner(), 0)
        self.assertTrue(board.is_draw())
        self.assertTrue(board.is_terminal())

    def test_undo_restores_board(self):
        board = board_from_moves([3, 3, 2])
        board.undo()
        self.assertEqual(board.grid[5][2], 0)
        self.assertEqual(board.legal_moves(), list(range(7)))

    def test_copy_is_independent(self):
        board = board_from_moves([3])
        clone = board.copy()
        clone.drop(3, 2)
        self.assertEqual(board.grid[4][3], 0)


if __name__ == "__main__":
    unittest.main()
