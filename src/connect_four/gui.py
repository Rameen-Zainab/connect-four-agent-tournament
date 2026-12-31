"""Tkinter GUI — dark premium theme, animated disc drops, live agent stats.

The GUI is a presentation layer only: all rules and decisions come from
board.py / agents.py / tournament.py, so the CLI, tests and evaluation
never depend on Tkinter. Run with:  python run_gui.py
"""
from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk

from .agents import make_agent
from .board import COLS, EMPTY, PLAYER_ONE, PLAYER_TWO, ROWS, Board, opponent
from .tournament import run_matchup

BG = "#0f1226"
PANEL = "#1a1f3d"
BOARD_BLUE = "#243b8f"
HOLE = "#0b0e22"
RED = "#ff4d6d"
YELLOW = "#ffd166"
TEXT = "#eef1ff"
MUTED = "#9aa3c7"
ACCENT = "#37e2a0"
CELL = 78
PAD = 18

AGENT_CHOICES = ["Human", "Random", "Greedy", "Minimax", "Alpha-Beta",
                 "Expectiminimax"]
_KIND = {"Random": "random", "Greedy": "greedy", "Minimax": "minimax",
         "Alpha-Beta": "alphabeta", "Expectiminimax": "expectiminimax"}


class ConnectFourApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Connect Four — Agent Tournament (CCP B05)")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.board = Board()
        self.to_move = PLAYER_ONE
        self.animating = False
        self.game_over = False

        self._build_layout()
        self._draw_board()
        self._set_status("Red to move. Click a column, or press New Game.")
        self.root.after(400, self._maybe_agent_move)

    # -- layout -------------------------------------------------------------
    def _build_layout(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=PAD, pady=(14, 4))
        tk.Label(header, text="CONNECT FOUR", bg=BG, fg=TEXT,
                 font=("Helvetica", 24, "bold")).pack(side="left")
        tk.Label(header, text="  Agent Tournament", bg=BG, fg=ACCENT,
                 font=("Helvetica", 24, "bold")).pack(side="left")
        tk.Label(header, text="Minimax · Alpha-Beta · Expectiminimax",
                 bg=BG, fg=MUTED, font=("Helvetica", 11)).pack(side="right")

        body = tk.Frame(self.root, bg=BG)
        body.pack(padx=PAD, pady=8)

        self.canvas = tk.Canvas(body, width=COLS * CELL + 2 * PAD,
                                height=ROWS * CELL + 2 * PAD,
                                bg=BOARD_BLUE, highlightthickness=0)
        self.canvas.grid(row=0, column=0, rowspan=2, padx=(0, 14))
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>", self._on_hover)

        panel = tk.Frame(body, bg=PANEL, padx=16, pady=14)
        panel.grid(row=0, column=1, sticky="nsew")
        tk.Label(panel, text="PLAYERS", bg=PANEL, fg=MUTED,
                 font=("Helvetica", 10, "bold")).pack(anchor="w")
        self.red_choice = self._agent_selector(panel, "● Red", RED, "Human")
        self.yellow_choice = self._agent_selector(panel, "● Yellow", YELLOW,
                                                  "Alpha-Beta")

        tk.Label(panel, text="SEARCH DEPTH", bg=PANEL, fg=MUTED,
                 font=("Helvetica", 10, "bold")).pack(anchor="w", pady=(12, 0))
        self.depth = tk.IntVar(value=5)
        scale = tk.Scale(panel, from_=1, to=7, orient="horizontal",
                         variable=self.depth, bg=PANEL, fg=TEXT,
                         highlightthickness=0, troughcolor=HOLE,
                         activebackground=ACCENT, length=230)
        scale.pack(anchor="w")
        tk.Label(panel, text="Expectiminimax is capped at depth 3\n"
                             "(chance nodes multiply the tree).",
                 bg=PANEL, fg=MUTED, font=("Helvetica", 9),
                 justify="left").pack(anchor="w")

        buttons = tk.Frame(panel, bg=PANEL)
        buttons.pack(anchor="w", pady=(12, 0))
        self._button(buttons, "New Game", self.new_game).pack(side="left")
        self._button(buttons, "Undo", self.undo).pack(side="left", padx=8)

        tk.Label(panel, text="LIVE AGENT STATS", bg=PANEL, fg=MUTED,
                 font=("Helvetica", 10, "bold")).pack(anchor="w", pady=(16, 4))
        self.stats = tk.Label(panel, text="No agent move yet.", bg=PANEL,
                              fg=TEXT, font=("Consolas", 11), justify="left")
        self.stats.pack(anchor="w")

        tour = tk.Frame(body, bg=PANEL, padx=16, pady=14)
        tour.grid(row=1, column=1, sticky="nsew", pady=(14, 0))
        tk.Label(tour, text="TOURNAMENT PANEL", bg=PANEL, fg=MUTED,
                 font=("Helvetica", 10, "bold")).pack(anchor="w")
        tk.Label(tour, text="Alpha-Beta (depth 4) vs Greedy, 20 seeded games,",
                 bg=PANEL, fg=MUTED, font=("Helvetica", 9)).pack(anchor="w")
        tk.Label(tour, text="alternating who moves first.",
                 bg=PANEL, fg=MUTED, font=("Helvetica", 9)).pack(anchor="w")
        self._button(tour, "Run Tournament", self._run_tournament).pack(
            anchor="w", pady=(8, 6))
        self.tour_result = tk.Label(tour, text="Results will appear here.",
                                    bg=PANEL, fg=TEXT, font=("Consolas", 10),
                                    justify="left", wraplength=300)
        self.tour_result.pack(anchor="w")

        self.status = tk.Label(self.root, text="", bg=BG, fg=TEXT,
                               font=("Helvetica", 13, "bold"))
        self.status.pack(pady=(2, 14))

    def _agent_selector(self, parent, label, colour, default):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(anchor="w", pady=3)
        tk.Label(row, text=label, bg=PANEL, fg=colour,
                 font=("Helvetica", 12, "bold"), width=10,
                 anchor="w").pack(side="left")
        var = tk.StringVar(value=default)
        combo = ttk.Combobox(row, textvariable=var, values=AGENT_CHOICES,
                             state="readonly", width=17)
        combo.pack(side="left")
        combo.bind("<<ComboboxSelected>>", lambda _e: self.new_game())
        return var

    def _button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, bg=ACCENT,
                         fg="#06281c", font=("Helvetica", 11, "bold"),
                         relief="flat", padx=14, pady=6,
                         activebackground="#2bc48a", cursor="hand2")

    # -- drawing --------------------------------------------------------------
    def _cell_centre(self, row, col):
        return (PAD + col * CELL + CELL // 2, PAD + row * CELL + CELL // 2)

    def _draw_board(self, falling=None):
        self.canvas.delete("all")
        radius = CELL // 2 - 7
        for r in range(ROWS):
            for c in range(COLS):
                x, y = self._cell_centre(r, c)
                value = self.board.grid[r][c]
                colour = {EMPTY: HOLE, PLAYER_ONE: RED,
                          PLAYER_TWO: YELLOW}[value]
                self.canvas.create_oval(x - radius, y - radius, x + radius,
                                        y + radius, fill=colour, outline="")
                if value != EMPTY:  # glossy highlight
                    self.canvas.create_oval(x - radius // 2, y - radius // 2,
                                            x - radius // 6, y - radius // 6,
                                            fill="#ffffff", outline="",
                                            stipple="gray25")
        if falling is not None:
            col, y, player = falling
            x = PAD + col * CELL + CELL // 2
            colour = RED if player == PLAYER_ONE else YELLOW
            self.canvas.create_oval(x - radius, y - radius, x + radius,
                                    y + radius, fill=colour, outline="")

    def _set_status(self, text):
        self.status.configure(text=text)

    # -- interaction ------------------------------------------------------------
    def _choice_for(self, player):
        return (self.red_choice if player == PLAYER_ONE
                else self.yellow_choice).get()

    def _on_hover(self, event):
        if self.animating or self.game_over:
            return
        if self._choice_for(self.to_move) != "Human":
            return
        col = (event.x - PAD) // CELL
        if 0 <= col < COLS and self.board.landing_row(col) is not None:
            name = "Red" if self.to_move == PLAYER_ONE else "Yellow"
            self._set_status(f"{name} to move — column {col}")

    def _on_click(self, event):
        if self.animating or self.game_over:
            return
        if self._choice_for(self.to_move) != "Human":
            return
        col = (event.x - PAD) // CELL
        if 0 <= col < COLS and self.board.landing_row(col) is not None:
            self._play(col)

    def new_game(self):
        self.board = Board()
        self.to_move = PLAYER_ONE
        self.game_over = False
        self.animating = False
        self.stats.configure(text="No agent move yet.")
        self._draw_board()
        self._set_status("Red to move.")
        self.root.after(350, self._maybe_agent_move)

    def undo(self):
        if self.animating:
            return
        try:
            self.board.undo()
            # If the other side is an agent, undo its reply too.
            if self._choice_for(opponent(self.to_move)) != "Human" \
                    or self.game_over:
                self.board.undo()
        except ValueError:
            return
        self.game_over = False
        played = sum(1 for row in self.board.grid for v in row if v != EMPTY)
        self.to_move = PLAYER_ONE if played % 2 == 0 else PLAYER_TWO
        self._draw_board()
        self._set_status("Undone. " +
                         ("Red" if self.to_move == PLAYER_ONE else "Yellow") +
                         " to move.")

    def _play(self, col):
        """Animate the disc falling, then commit the move."""
        player = self.to_move
        target_row = self.board.landing_row(col)
        _, target_y = self._cell_centre(target_row, col)
        self.animating = True

        def step(y):
            if y >= target_y:
                self.board.drop(col, player)
                self.animating = False
                self._draw_board()
                self._after_move(player)
                return
            self._draw_board(falling=(col, y, player))
            self.root.after(16, step, y + 26)

        step(PAD // 2)

    def _after_move(self, player):
        winner = self.board.winner()
        if winner:
            self.game_over = True
            name = "Red" if winner == PLAYER_ONE else "Yellow"
            who = self._choice_for(winner)
            self._set_status(f"🏆 {name} ({who}) wins! Press New Game.")
            return
        if self.board.is_draw():
            self.game_over = True
            self._set_status("Draw — board full. Press New Game.")
            return
        self.to_move = opponent(player)
        name = "Red" if self.to_move == PLAYER_ONE else "Yellow"
        self._set_status(f"{name} to move.")
        self.root.after(250, self._maybe_agent_move)

    def _maybe_agent_move(self):
        if self.game_over or self.animating:
            return
        choice = self._choice_for(self.to_move)
        if choice == "Human":
            return
        depth = self.depth.get()
        if choice == "Expectiminimax":
            depth = min(depth, 3)
        agent = make_agent(_KIND[choice], depth=depth, seed=42)
        player = self.to_move
        self._set_status(f"{choice} is thinking…")

        def work():  # search off the UI thread so the window stays alive
            decision = agent.choose_move(self.board.copy(), player)
            self.root.after(0, lambda: self._agent_decided(choice, decision))

        threading.Thread(target=work, daemon=True).start()

    def _agent_decided(self, choice, decision):
        self.stats.configure(text=(
            f"Agent      : {choice}\n"
            f"Chosen move: column {decision.move}\n"
            f"Score      : {decision.score:,.0f}\n"
            f"Nodes      : {decision.nodes_explored:,}\n"
            f"Time       : {decision.decision_time_s * 1000:.0f} ms"))
        self._play(decision.move)

    # -- tournament panel ---------------------------------------------------------
    def _run_tournament(self):
        self.tour_result.configure(text="Running 20 games…")

        def work():
            result = run_matchup(
                lambda seed: make_agent("alphabeta", depth=4, seed=seed),
                lambda seed: make_agent("greedy", seed=seed),
                games=20, seed=42, opening_moves=4)
            text = (f"Alpha-Beta {result.a_wins}W - {result.draws}D - "
                    f"{result.b_wins}L Greedy\n"
                    f"Win rate {result.a_win_rate:.0%} vs "
                    f"{result.b_win_rate:.0%}\n"
                    f"Avg {result.avg_moves:.1f} moves/game\n"
                    f"Alpha-Beta {result.avg_nodes_a:,.0f} nodes, "
                    f"{result.avg_time_ms_a:.0f} ms/move")
            self.root.after(0, lambda: self.tour_result.configure(text=text))

        threading.Thread(target=work, daemon=True).start()


def main():
    root = tk.Tk()
    ConnectFourApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
