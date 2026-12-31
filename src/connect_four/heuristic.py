"""Heuristic evaluation function — the 'informed search' component.

Search cannot reach the end of a Connect Four game (branching factor up
to 7, up to 42 plies), so depth-limited agents score non-terminal boards
with this evaluation function instead. It inspects every window of four
consecutive cells (horizontal, vertical, both diagonals) and rewards
patterns that are close to a win, while penalising the opponent's
threats slightly more than it rewards its own chances, which makes the
agents block when they must.
"""
from __future__ import annotations

from .board import COLS, EMPTY, ROWS, Board, opponent

WIN_SCORE = 1_000_000

# (own discs, empty cells) -> score for one window of four.
_WINDOW_SCORES = {(4, 0): WIN_SCORE, (3, 1): 120, (2, 2): 12, (1, 3): 1}
# Opponent threats are weighted a little higher so blocking is preferred
# over building an equal-sized threat of our own.
_OPPONENT_WEIGHT = 1.15
_CENTER_BONUS = 6  # per own disc in the centre column (most windows)


def _windows():
    """Yield every length-4 window as a list of (row, col) cells."""
    for r in range(ROWS):
        for c in range(COLS - 3):
            yield [(r, c + i) for i in range(4)]            # horizontal
    for r in range(ROWS - 3):
        for c in range(COLS):
            yield [(r + i, c) for i in range(4)]            # vertical
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            yield [(r + i, c + i) for i in range(4)]        # diagonal down
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            yield [(r - i, c + i) for i in range(4)]        # diagonal up


_WINDOWS = list(_windows())  # 69 windows, computed once


def evaluate(board: Board, player: int) -> float:
    """Score `board` from `player`'s point of view. Higher is better."""
    winner = board.winner()
    if winner == player:
        return float(WIN_SCORE)
    if winner == opponent(player):
        return float(-WIN_SCORE)

    foe = opponent(player)
    score = 0.0
    grid = board.grid
    scores = _WINDOW_SCORES
    for (r1, c1), (r2, c2), (r3, c3), (r4, c4) in _WINDOWS:
        own = opp = 0
        for value in (grid[r1][c1], grid[r2][c2], grid[r3][c3], grid[r4][c4]):
            if value == player:
                own += 1
            elif value == foe:
                opp += 1
        if own and opp:
            continue  # contested window can never become four in a row
        empty = 4 - own - opp
        if own:
            score += scores.get((own, empty), 0)
        elif opp:
            score -= _OPPONENT_WEIGHT * scores.get((opp, empty), 0)

    centre = COLS // 2
    score += _CENTER_BONUS * sum(1 for r in range(ROWS) if grid[r][centre] == player)
    score -= _CENTER_BONUS * sum(1 for r in range(ROWS) if grid[r][centre] == foe)
    return score
