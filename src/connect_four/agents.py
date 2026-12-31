"""The five agents compared in this project.

Course mapping
--------------
* Adversarial search ......... MinimaxAgent, AlphaBetaAgent,
                               ExpectiminimaxAgent (max/min/chance nodes)
* Informed heuristic search .. heuristic.evaluate() + centre-first move
                               ordering in AlphaBetaAgent
* Rational decisions under
  uncertainty ................ ExpectiminimaxAgent's chance model: an
                               intended move lands in the chosen column
                               with probability 0.80 and slips one column
                               left/right with probability 0.10 each,
                               renormalised at edges and full columns.
* Agents & PEAS .............. every agent implements the same interface
                               (perceive a Board, act by returning a
                               column); see README for the PEAS table.

Every agent returns a MoveDecision carrying the chosen column, its
score, how many search nodes were explored and how long the decision
took, which is what the GUI live-stats panel and the evaluation use.
"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass

from .board import Board, opponent
from .heuristic import WIN_SCORE, evaluate

# Centre-first ordering: central columns join the most winning windows,
# so trying them first makes alpha-beta prune far more branches.
CENTER_FIRST = [3, 2, 4, 1, 5, 0, 6]


@dataclass
class MoveDecision:
    move: int
    score: float
    nodes_explored: int
    decision_time_s: float
    agent_name: str


def ordered_moves(board: Board) -> list[int]:
    legal = set(board.legal_moves())
    return [c for c in CENTER_FIRST if c in legal]


def slip_distribution(board: Board, intended: int) -> list[tuple[int, float]]:
    """Chance model: where a disc intended for `intended` actually lands.

    80% intended column, 10% one column left, 10% one column right.
    Outcomes that are off-board or into a full column are removed and
    the remaining probabilities are renormalised to sum to 1.
    """
    raw = [(intended, 0.80), (intended - 1, 0.10), (intended + 1, 0.10)]
    legal = set(board.legal_moves())
    kept = [(col, p) for col, p in raw if col in legal]
    total = sum(p for _, p in kept)
    if total == 0:  # intended column itself illegal; caller must avoid
        return []
    return [(col, p / total) for col, p in kept]


class Agent:
    name = "Agent"

    def choose_move(self, board: Board, player: int) -> MoveDecision:
        raise NotImplementedError


class RandomAgent(Agent):
    """Baseline: uniform random legal move (seeded for reproducibility)."""

    name = "Random"

    def __init__(self, seed: int | None = None):
        self.rng = random.Random(seed)

    def choose_move(self, board, player):
        start = time.perf_counter()
        move = self.rng.choice(board.legal_moves())
        return MoveDecision(move, 0.0, 1, time.perf_counter() - start, self.name)


class GreedyAgent(Agent):
    """Baseline: 1-ply lookahead, picks the move with best heuristic score."""

    name = "Greedy"

    def choose_move(self, board, player):
        start = time.perf_counter()
        best_move, best_score, nodes = None, float("-inf"), 0
        for col in ordered_moves(board):
            board.drop(col, player)
            score = evaluate(board, player)
            board.undo()
            nodes += 1
            if score > best_score:
                best_move, best_score = col, score
        return MoveDecision(best_move, best_score, nodes,
                            time.perf_counter() - start, self.name)


class MinimaxAgent(Agent):
    """Depth-limited minimax: assumes a perfectly rational opponent."""

    name = "Minimax"

    def __init__(self, depth: int = 4):
        if depth < 1:
            raise ValueError("depth must be >= 1")
        self.depth = depth
        self.nodes = 0

    def choose_move(self, board, player):
        start = time.perf_counter()
        self.nodes = 0
        best_move, best_score = None, float("-inf")
        for col in ordered_moves(board):
            board.drop(col, player)
            score = self._minimax(board, self.depth - 1, opponent(player),
                                  player, maximizing=False)
            board.undo()
            if score > best_score:
                best_move, best_score = col, score
        return MoveDecision(best_move, best_score, self.nodes,
                            time.perf_counter() - start, self.name)

    def _minimax(self, board, depth, to_move, root_player, maximizing):
        self.nodes += 1
        if depth == 0 or board.is_full():
            return evaluate(board, root_player)
        winner = board.winner()
        if winner == root_player:
            return WIN_SCORE + depth  # prefer faster wins
        if winner == opponent(root_player):
            return -WIN_SCORE - depth  # delay losses
        scores = []
        for col in ordered_moves(board):
            board.drop(col, to_move)
            scores.append(self._minimax(board, depth - 1, opponent(to_move),
                                         root_player, not maximizing))
            board.undo()
        return max(scores) if maximizing else min(scores)


class AlphaBetaAgent(Agent):
    """Minimax + alpha-beta pruning + move ordering + transposition table.

    Returns exactly the same score as MinimaxAgent at the same depth
    (verified in tests) while exploring far fewer nodes. The
    transposition table caches (board, depth, side to move) results so
    positions reached by different move orders are evaluated once.
    """

    name = "Alpha-Beta"

    def __init__(self, depth: int = 5):
        if depth < 1:
            raise ValueError("depth must be >= 1")
        self.depth = depth
        self.nodes = 0
        self.table_hits = 0
        self._table: dict = {}

    def choose_move(self, board, player):
        start = time.perf_counter()
        self.nodes = 0
        self.table_hits = 0
        self._table = {}
        best_move, best_score = None, float("-inf")
        alpha = float("-inf")
        for col in ordered_moves(board):
            board.drop(col, player)
            score = self._search(board, self.depth - 1, opponent(player),
                                 player, alpha, float("inf"), maximizing=False)
            board.undo()
            if score > best_score:
                best_move, best_score = col, score
            alpha = max(alpha, best_score)
        return MoveDecision(best_move, best_score, self.nodes,
                            time.perf_counter() - start, self.name)

    def _search(self, board, depth, to_move, root_player, alpha, beta, maximizing):
        self.nodes += 1
        if depth == 0 or board.is_full():
            return evaluate(board, root_player)
        winner = board.winner()
        if winner == root_player:
            return WIN_SCORE + depth
        if winner == opponent(root_player):
            return -WIN_SCORE - depth

        key = (board.key(), depth, to_move)
        cached = self._table.get(key)
        if cached is not None:
            self.table_hits += 1
            return cached

        alpha_orig, beta_orig = alpha, beta
        if maximizing:
            value = float("-inf")
            for col in ordered_moves(board):
                board.drop(col, to_move)
                value = max(value, self._search(board, depth - 1,
                            opponent(to_move), root_player, alpha, beta, False))
                board.undo()
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # beta cut-off: opponent will never allow this
        else:
            value = float("inf")
            for col in ordered_moves(board):
                board.drop(col, to_move)
                value = min(value, self._search(board, depth - 1,
                            opponent(to_move), root_player, alpha, beta, True))
                board.undo()
                beta = min(beta, value)
                if alpha >= beta:
                    break  # alpha cut-off

        # Only cache exact values (no cut-off happened), otherwise the
        # stored number would be a bound, not the true minimax value.
        if alpha_orig < value < beta_orig:
            self._table[key] = value
        return value


class ExpectiminimaxAgent(Agent):
    """Expectiminimax: max/min nodes interleaved with chance nodes.

    Models a stochastic environment where a disc can slip into a
    neighbouring column (see slip_distribution). Instead of assuming
    the intended move always happens, it maximises expected utility,
    so it prefers moves that are still good even if the disc slips.
    """

    name = "Expectiminimax"

    def __init__(self, depth: int = 3):
        if depth < 1:
            raise ValueError("depth must be >= 1")
        self.depth = depth
        self.nodes = 0

    def choose_move(self, board, player):
        start = time.perf_counter()
        self.nodes = 0
        best_move, best_score = None, float("-inf")
        for col in ordered_moves(board):
            score = self._chance_value(board, col, player, self.depth,
                                       player, maximizing=True)
            if score > best_score:
                best_move, best_score = col, score
        return MoveDecision(best_move, best_score, self.nodes,
                            time.perf_counter() - start, self.name)

    def _chance_value(self, board, intended, to_move, depth, root_player, maximizing):
        """Expected value of intending `intended`, averaged over slips."""
        expected = 0.0
        for actual, prob in slip_distribution(board, intended):
            board.drop(actual, to_move)
            expected += prob * self._value(board, depth - 1,
                                           opponent(to_move), root_player,
                                           not maximizing)
            board.undo()
        return expected

    def _value(self, board, depth, to_move, root_player, maximizing):
        self.nodes += 1
        if depth == 0 or board.is_full():
            return evaluate(board, root_player)
        winner = board.winner()
        if winner == root_player:
            return WIN_SCORE + depth
        if winner == opponent(root_player):
            return -WIN_SCORE - depth
        values = [self._chance_value(board, col, to_move, depth,
                                     root_player, maximizing)
                  for col in ordered_moves(board)]
        return max(values) if maximizing else min(values)


AGENT_TYPES = {
    "random": RandomAgent,
    "greedy": GreedyAgent,
    "minimax": MinimaxAgent,
    "alphabeta": AlphaBetaAgent,
    "expectiminimax": ExpectiminimaxAgent,
}


def make_agent(kind: str, depth: int = 4, seed: int | None = None) -> Agent:
    kind = kind.lower().replace("-", "").replace("_", "").replace(" ", "")
    aliases = {"alpha": "alphabeta", "ab": "alphabeta", "expecti": "expectiminimax"}
    kind = aliases.get(kind, kind)
    if kind not in AGENT_TYPES:
        raise ValueError(f"unknown agent '{kind}', choose from {sorted(AGENT_TYPES)}")
    if kind == "random":
        return RandomAgent(seed=seed)
    if kind == "greedy":
        return GreedyAgent()
    return AGENT_TYPES[kind](depth=depth)
