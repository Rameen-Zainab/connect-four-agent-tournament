"""Command-line interface: play against an agent, or run a tournament.

Examples
--------
    python -m connect_four.cli agents
    python -m connect_four.cli play --agent alphabeta --depth 5
    python -m connect_four.cli tournament --a alphabeta --b greedy \
        --games 20 --depth 4 --seed 42
    python -m connect_four.cli tournament --a expectiminimax --b greedy \
        --games 20 --depth 3 --seed 42 --stochastic
"""
from __future__ import annotations

import argparse
import sys

from .agents import AGENT_TYPES, make_agent
from .board import PLAYER_ONE, PLAYER_TWO, Board, opponent
from .tournament import run_matchup


def _factory(kind: str, depth: int):
    return lambda seed: make_agent(kind, depth=depth, seed=seed)


def cmd_agents(_args) -> int:
    print("Available agents:")
    for kind in AGENT_TYPES:
        print(f"  {kind}")
    return 0


def cmd_play(args) -> int:
    board = Board()
    agent = make_agent(args.agent, depth=args.depth, seed=args.seed)
    human = PLAYER_ONE if args.first else PLAYER_TWO
    to_move = PLAYER_ONE
    print("You are X" if human == PLAYER_ONE else "You are O")
    print(board)
    while not board.is_terminal():
        if to_move == human:
            raw = input(f"Your move, column 0-6 (legal {board.legal_moves()}): ")
            try:
                col = int(raw)
                board.drop(col, to_move)
            except (ValueError) as exc:
                print(f"Invalid move: {exc}. Try again.")
                continue
        else:
            decision = agent.choose_move(board.copy(), to_move)
            board.drop(decision.move, to_move)
            print(f"{agent.name} plays column {decision.move} "
                  f"(score {decision.score:.0f}, {decision.nodes_explored} nodes, "
                  f"{decision.decision_time_s * 1000:.0f} ms)")
        print(board)
        to_move = opponent(to_move)
    winner = board.winner()
    print("Draw!" if winner == 0 else
          ("You win!" if winner == human else f"{agent.name} wins!"))
    return 0


def cmd_tournament(args) -> int:
    result = run_matchup(_factory(args.a, args.depth),
                         _factory(args.b, args.depth),
                         games=args.games, seed=args.seed,
                         stochastic=args.stochastic, opening_moves=args.opening)
    print(result.summary_line())
    print(f"  {result.agent_a}: avg {result.avg_nodes_a:.0f} nodes/decision, "
          f"{result.avg_time_ms_a:.1f} ms/decision")
    print(f"  {result.agent_b}: avg {result.avg_nodes_b:.0f} nodes/decision, "
          f"{result.avg_time_ms_b:.1f} ms/decision")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="connect-four",
                                     description="Connect Four Agent Tournament")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("agents", help="list agent names")

    play = sub.add_parser("play", help="play against an agent in the terminal")
    play.add_argument("--agent", default="alphabeta")
    play.add_argument("--depth", type=int, default=5)
    play.add_argument("--seed", type=int, default=42)
    play.add_argument("--second", dest="first", action="store_false",
                      help="let the agent move first")

    tour = sub.add_parser("tournament", help="run a seeded matchup")
    tour.add_argument("--a", default="alphabeta")
    tour.add_argument("--b", default="greedy")
    tour.add_argument("--games", type=int, default=20)
    tour.add_argument("--depth", type=int, default=4)
    tour.add_argument("--seed", type=int, default=42)
    tour.add_argument("--opening", type=int, default=4,
                      help="seeded random opening plies per game (default 4)")
    tour.add_argument("--stochastic", action="store_true",
                      help="apply the 80/10/10 slip model to every move")

    args = parser.parse_args(argv)
    handler = {"agents": cmd_agents, "play": cmd_play,
               "tournament": cmd_tournament}[args.command]
    return handler(args)


if __name__ == "__main__":
    sys.exit(main())
