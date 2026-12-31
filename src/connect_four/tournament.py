"""Reproducible tournament runner.

A matchup plays N games between two agents, alternating who moves
first (Connect Four has a first-player advantage, so alternating keeps
the comparison fair). With stochastic=True the environment applies the
slip model from agents.slip_distribution to every intended move, which
is the setting Expectiminimax is designed for. All randomness comes
from one seeded RNG, so the same seed always reproduces the same
results table.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

from .agents import Agent, slip_distribution
from .board import PLAYER_ONE, PLAYER_TWO, Board, opponent


@dataclass
class GameResult:
    winner: int  # 0 draw, else the player number (1 or 2) who won
    moves: list[int] = field(default_factory=list)  # columns actually played
    nodes: dict = field(default_factory=dict)       # player -> total nodes
    decision_time_s: dict = field(default_factory=dict)


@dataclass
class MatchupResult:
    agent_a: str
    agent_b: str
    games: int
    a_wins: int
    draws: int
    b_wins: int
    avg_moves: float
    avg_nodes_a: float  # mean nodes per decision
    avg_nodes_b: float
    avg_time_ms_a: float
    avg_time_ms_b: float
    stochastic: bool = False

    @property
    def a_win_rate(self) -> float:
        return self.a_wins / self.games if self.games else 0.0

    @property
    def b_win_rate(self) -> float:
        return self.b_wins / self.games if self.games else 0.0

    def summary_line(self) -> str:
        env = "stochastic" if self.stochastic else "deterministic"
        return (f"{self.agent_a} vs {self.agent_b} ({env}, {self.games} games): "
                f"{self.a_wins}W-{self.draws}D-{self.b_wins}L "
                f"(win rate {self.a_win_rate:.0%} vs {self.b_win_rate:.0%}), "
                f"avg {self.avg_moves:.1f} moves/game")


def play_game(agent_one: Agent, agent_two: Agent,
              rng: random.Random | None = None,
              stochastic: bool = False,
              opening_moves: int = 0) -> GameResult:
    """Play one game; agent_one plays X (1) and moves first.

    `opening_moves` seeded random opening plies are played before the
    agents take over. Without this, two deterministic agents replay
    the identical game every time and a "20-game" matchup is really
    one game repeated; varied openings make each game a fresh test.
    """
    board = Board()
    agents = {PLAYER_ONE: agent_one, PLAYER_TWO: agent_two}
    result = GameResult(winner=0,
                        nodes={PLAYER_ONE: 0, PLAYER_TWO: 0},
                        decision_time_s={PLAYER_ONE: 0.0, PLAYER_TWO: 0.0})
    decisions = {PLAYER_ONE: 0, PLAYER_TWO: 0}
    to_move = PLAYER_ONE
    if opening_moves:
        if rng is None:
            rng = random.Random()
        for _ in range(opening_moves):
            if board.is_terminal():
                break
            col = rng.choice(board.legal_moves())
            board.drop(col, to_move)
            result.moves.append(col)
            to_move = opponent(to_move)
    while not board.is_terminal():
        decision = agents[to_move].choose_move(board.copy(), to_move)
        intended = decision.move
        actual = intended
        if stochastic:
            if rng is None:
                rng = random.Random()
            outcomes = slip_distribution(board, intended)
            roll, cumulative = rng.random(), 0.0
            for col, prob in outcomes:
                cumulative += prob
                if roll <= cumulative:
                    actual = col
                    break
        board.drop(actual, to_move)
        result.moves.append(actual)
        result.nodes[to_move] += decision.nodes_explored
        result.decision_time_s[to_move] += decision.decision_time_s
        decisions[to_move] += 1
        to_move = opponent(to_move)
    result.winner = board.winner()
    result._decisions = decisions  # type: ignore[attr-defined]
    return result


def run_matchup(make_a, make_b, games: int = 20, seed: int = 42,
                stochastic: bool = False,
                opening_moves: int = 0) -> MatchupResult:
    """Play `games` games between agent factories make_a(seed)/make_b(seed).

    Factories (not instances) are used so each game gets fresh agent
    state while remaining fully determined by `seed`. Agent A moves
    first in even-numbered games, agent B in odd-numbered games.
    """
    rng = random.Random(seed)
    a_wins = draws = b_wins = 0
    total_moves = 0
    nodes = {"a": 0, "b": 0}
    times = {"a": 0.0, "b": 0.0}
    decisions = {"a": 0, "b": 0}
    name_a = name_b = ""
    for game_index in range(games):
        agent_a = make_a(rng.randrange(1_000_000))
        agent_b = make_b(rng.randrange(1_000_000))
        name_a, name_b = agent_a.name, agent_b.name
        a_starts = game_index % 2 == 0
        if a_starts:
            result = play_game(agent_a, agent_b, rng=rng, stochastic=stochastic,
                               opening_moves=opening_moves)
            a_player = PLAYER_ONE
        else:
            result = play_game(agent_b, agent_a, rng=rng, stochastic=stochastic,
                               opening_moves=opening_moves)
            a_player = PLAYER_TWO
        total_moves += len(result.moves)
        if result.winner == 0:
            draws += 1
        elif result.winner == a_player:
            a_wins += 1
        else:
            b_wins += 1
        b_player = opponent(a_player)
        nodes["a"] += result.nodes[a_player]
        nodes["b"] += result.nodes[b_player]
        times["a"] += result.decision_time_s[a_player]
        times["b"] += result.decision_time_s[b_player]
        decisions["a"] += result._decisions[a_player]  # type: ignore[attr-defined]
        decisions["b"] += result._decisions[b_player]  # type: ignore[attr-defined]

    def avg(total, count):
        return total / count if count else 0.0

    return MatchupResult(
        agent_a=name_a, agent_b=name_b, games=games,
        a_wins=a_wins, draws=draws, b_wins=b_wins,
        avg_moves=avg(total_moves, games),
        avg_nodes_a=avg(nodes["a"], decisions["a"]),
        avg_nodes_b=avg(nodes["b"], decisions["b"]),
        avg_time_ms_a=avg(times["a"], decisions["a"]) * 1000,
        avg_time_ms_b=avg(times["b"], decisions["b"]) * 1000,
        stochastic=stochastic,
    )
