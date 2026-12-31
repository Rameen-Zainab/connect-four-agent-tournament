"""Connect Four Agent Tournament — CCP B05 semester project."""
from .agents import (AlphaBetaAgent, ExpectiminimaxAgent, GreedyAgent,
                     MinimaxAgent, MoveDecision, RandomAgent, make_agent)
from .board import Board, board_from_moves
from .tournament import run_matchup

__version__ = "1.0.0"
__all__ = ["Board", "board_from_moves", "make_agent", "MoveDecision",
           "RandomAgent", "GreedyAgent", "MinimaxAgent", "AlphaBetaAgent",
           "ExpectiminimaxAgent", "run_matchup"]
