"""Connect Four game engine (6 rows x 7 columns).

The board is stored as a list of rows, top row first. Cell values:
0 = empty, 1 = player one, 2 = player two.
Only the Python standard library is used, so the core runs anywhere.
"""
from __future__ import annotations

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER_ONE = 1
PLAYER_TWO = 2


def opponent(player: int) -> int:
    return PLAYER_TWO if player == PLAYER_ONE else PLAYER_ONE


class Board:
    """A mutable Connect Four board with copy/undo support for search."""

    def __init__(self, grid: list[list[int]] | None = None):
        if grid is None:
            self.grid = [[EMPTY] * COLS for _ in range(ROWS)]
        else:
            if len(grid) != ROWS or any(len(r) != COLS for r in grid):
                raise ValueError(f"grid must be {ROWS}x{COLS}")
            self.grid = [row[:] for row in grid]
        self._history: list[tuple[int, int]] = []  # (row, col) played

    # -- basic queries -----------------------------------------------------
    def copy(self) -> "Board":
        clone = Board(self.grid)
        clone._history = self._history[:]
        return clone

    def legal_moves(self) -> list[int]:
        """Columns (0-6) that are not full."""
        return [c for c in range(COLS) if self.grid[0][c] == EMPTY]

    def is_full(self) -> bool:
        return not self.legal_moves()

    def column_height(self, col: int) -> int:
        return sum(1 for r in range(ROWS) if self.grid[r][col] != EMPTY)

    def landing_row(self, col: int) -> int | None:
        """Row a disc dropped in `col` would land on, or None if full."""
        for r in range(ROWS - 1, -1, -1):
            if self.grid[r][col] == EMPTY:
                return r
        return None

    # -- moves --------------------------------------------------------------
    def drop(self, col: int, player: int) -> int:
        """Drop `player`'s disc into `col`; return the landing row.

        Raises ValueError for an out-of-range or full column. This is the
        single place where legality is enforced, so the GUI, CLI, agents
        and tournament runner all share identical rules.
        """
        if not 0 <= col < COLS:
            raise ValueError(f"column {col} out of range 0-{COLS - 1}")
        row = self.landing_row(col)
        if row is None:
            raise ValueError(f"column {col} is full")
        self.grid[row][col] = player
        self._history.append((row, col))
        return row

    def undo(self) -> None:
        """Remove the most recently dropped disc (used by search)."""
        if not self._history:
            raise ValueError("no move to undo")
        row, col = self._history.pop()
        self.grid[row][col] = EMPTY

    # -- terminal tests -------------------------------------------------------
    def winner(self) -> int:
        """Return 1 or 2 if that player has four in a row, else 0."""
        g = self.grid
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]  # horiz, vert, diag x2
        for r in range(ROWS):
            for c in range(COLS):
                player = g[r][c]
                if player == EMPTY:
                    continue
                for dr, dc in directions:
                    end_r, end_c = r + 3 * dr, c + 3 * dc
                    if not (0 <= end_r < ROWS and 0 <= end_c < COLS):
                        continue
                    if all(g[r + i * dr][c + i * dc] == player for i in range(4)):
                        return player
        return EMPTY

    def is_draw(self) -> bool:
        return self.is_full() and self.winner() == EMPTY

    def is_terminal(self) -> bool:
        return self.winner() != EMPTY or self.is_full()

    def key(self) -> tuple:
        """Hashable snapshot, used as the transposition-table key."""
        return tuple(tuple(row) for row in self.grid)

    def __str__(self) -> str:
        symbols = {EMPTY: ".", PLAYER_ONE: "X", PLAYER_TWO: "O"}
        lines = [" ".join(symbols[v] for v in row) for row in self.grid]
        lines.append(" ".join(str(c) for c in range(COLS)))
        return "\n".join(lines)


def board_from_moves(moves: list[int]) -> Board:
    """Build a board by replaying columns, alternating X (1) then O (2).

    Used for fixed benchmark/test positions so they are easy to describe
    and reproduce in the viva, e.g. board_from_moves([3, 3, 2, 4]).
    """
    board = Board()
    player = PLAYER_ONE
    for col in moves:
        board.drop(col, player)
        player = opponent(player)
    return board
