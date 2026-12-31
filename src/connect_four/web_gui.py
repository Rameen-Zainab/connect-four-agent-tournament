"""Modern web GUI — glassmorphism board served by the Python standard library.

Run with:  python run_gui.py   (opens http://127.0.0.1:8765 in the browser)

No third-party packages: http.server serves one self-contained page and a
small JSON API that calls the real agents in agents.py / tournament.py, so
every move, node count and tournament result shown is computed live by the
same code the CLI, tests and evaluation use. The Tkinter GUI in gui.py is
kept as an offline fallback.
"""
from __future__ import annotations

import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .agents import make_agent
from .board import COLS, EMPTY, PLAYER_ONE, PLAYER_TWO, ROWS, Board
from .tournament import run_matchup

HOST, PORT = "127.0.0.1", 8765
_KIND = {"random": "random", "greedy": "greedy", "minimax": "minimax",
         "alphabeta": "alphabeta", "expectiminimax": "expectiminimax"}


def _board_from_grid(grid) -> Board:
    board = Board()
    if (not isinstance(grid, list) or len(grid) != ROWS
            or any(not isinstance(row, list) or len(row) != COLS
                   for row in grid)):
        raise ValueError("grid must be 6 rows x 7 columns")
    for r in range(ROWS):
        for c in range(COLS):
            value = grid[r][c]
            if value not in (EMPTY, PLAYER_ONE, PLAYER_TWO):
                raise ValueError("grid cells must be 0, 1 or 2")
            board.grid[r][c] = value
    return board


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the console clean for the demo
        pass

    def _send(self, code, body, content_type):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, payload):
        self._send(code, json.dumps(payload), "application/json")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE, "text/html; charset=utf-8")
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
            if self.path == "/api/move":
                self._json(200, self._move(payload))
            elif self.path == "/api/tournament":
                self._json(200, self._tournament())
            else:
                self._json(404, {"error": "not found"})
        except (ValueError, KeyError, TypeError) as exc:
            self._json(400, {"error": str(exc)})

    @staticmethod
    def _move(payload):
        board = _board_from_grid(payload["grid"])
        player = payload["player"]
        if player not in (PLAYER_ONE, PLAYER_TWO):
            raise ValueError("player must be 1 or 2")
        kind = _KIND[payload["agent"]]
        depth = max(1, min(7, int(payload.get("depth", 5))))
        if kind == "expectiminimax":
            depth = min(depth, 3)
        agent = make_agent(kind, depth=depth, seed=42)
        decision = agent.choose_move(board, player)
        return {"move": decision.move, "score": decision.score,
                "nodes": decision.nodes_explored,
                "time_ms": round(decision.decision_time_s * 1000)}

    @staticmethod
    def _tournament():
        result = run_matchup(
            lambda seed: make_agent("alphabeta", depth=4, seed=seed),
            lambda seed: make_agent("greedy", seed=seed),
            games=20, seed=42, opening_moves=4)
        return {"a_wins": result.a_wins, "draws": result.draws,
                "b_wins": result.b_wins,
                "a_win_rate": result.a_win_rate,
                "b_win_rate": result.b_win_rate,
                "avg_moves": round(result.avg_moves, 1),
                "avg_nodes": round(result.avg_nodes_a),
                "avg_time_ms": round(result.avg_time_ms_a)}


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}"
    print(f"Connect Four Agent Tournament running at {url}")
    print("Press Ctrl+C to stop.")
    threading.Timer(0.6, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Connect Four — Agent Tournament (CCP B05)</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  :root{
    --ink:#eef1ff; --muted:#9aa3c7; --accent:#2ee6a8; --accent-dark:#06392a;
    --red:#ff4d6d; --yellow:#ffd166; --card:rgba(20,26,61,.72);
    --edge:rgba(120,140,255,.22);
  }
  body{
    font-family:"Segoe UI", Inter, system-ui, -apple-system, sans-serif;
    color:var(--ink); min-height:100vh; padding:26px 20px 34px;
    background:
      radial-gradient(900px 520px at 12% -8%, rgba(46,230,168,.20), transparent 60%),
      radial-gradient(820px 560px at 96% 4%, rgba(255,77,109,.18), transparent 60%),
      radial-gradient(1000px 700px at 50% 118%, rgba(61,91,224,.35), transparent 62%),
      linear-gradient(160deg,#0a0e24 0%,#0d1332 55%,#0a0e24 100%);
  }
  .wrap{ max-width:1120px; margin:0 auto; }
  header{ display:flex; align-items:center; gap:16px; margin-bottom:20px; }
  .logo{ display:flex; }
  .logo span{ width:34px; height:34px; border-radius:50%; display:block;
    box-shadow:inset -4px -6px 10px rgba(0,0,0,.28), inset 4px 6px 10px rgba(255,255,255,.35), 0 6px 16px rgba(0,0,0,.4); }
  .logo .r{ background:radial-gradient(circle at 32% 30%, #ff8fa3, var(--red) 62%, #c9184a); }
  .logo .y{ background:radial-gradient(circle at 32% 30%, #ffe29a, var(--yellow) 62%, #e0a100); margin-left:-10px; }
  h1{ font-size:30px; letter-spacing:.5px; line-height:1.05; }
  h1 .grad{ background:linear-gradient(90deg,var(--accent),#4cc9f0);
    -webkit-background-clip:text; background-clip:text; color:transparent; }
  .sub{ color:var(--muted); font-size:13.5px; margin-top:3px; }
  .badge{ margin-left:auto; background:linear-gradient(90deg,var(--accent),#4cc9f0);
    color:var(--accent-dark); font-weight:800; font-size:12.5px; letter-spacing:1.5px;
    padding:7px 14px; border-radius:999px; box-shadow:0 6px 18px rgba(46,230,168,.35); }
  .layout{ display:grid; grid-template-columns:minmax(0,1fr) 340px; gap:20px; align-items:start; }
  @media (max-width:900px){ .layout{ grid-template-columns:1fr; } }
  .card{ background:var(--card); border:1px solid var(--edge); border-radius:22px;
    padding:20px; backdrop-filter:blur(14px); box-shadow:0 24px 50px rgba(0,0,0,.42); }
  .board-card{ padding:22px; }
  .board{
    position:relative; border-radius:20px; padding:16px;
    background:linear-gradient(165deg,#335fe0 0%,#2748b8 46%,#1a2c7d 100%);
    box-shadow:inset 0 2px 0 rgba(255,255,255,.28), inset 0 -14px 28px rgba(0,0,0,.32),
               0 20px 44px rgba(20,40,160,.45);
  }
  .grid{ display:grid; grid-template-columns:repeat(7,1fr); gap:10px; }
  .cell{ aspect-ratio:1; border-radius:50%; position:relative;
    background:radial-gradient(circle at 50% 42%, #131b47, #0a0f2e 72%);
    box-shadow:inset 0 5px 12px rgba(0,0,0,.75), inset 0 -2px 3px rgba(140,170,255,.35); }
  .disc{ position:absolute; inset:3%; border-radius:50%;
    box-shadow:inset -5px -8px 14px rgba(0,0,0,.30), inset 5px 8px 14px rgba(255,255,255,.38),
               0 5px 12px rgba(0,0,0,.38); }
  .disc::after{ content:""; position:absolute; inset:17%; border-radius:50%;
    border:2px solid rgba(0,0,0,.14); }
  .disc.red{ background:radial-gradient(circle at 32% 28%, #ffb3c1, var(--red) 58%, #c9184a); }
  .disc.yellow{ background:radial-gradient(circle at 32% 28%, #ffedb3, var(--yellow) 58%, #e0a100); }
  .disc.drop{ animation:drop .38s ease-in; }
  @keyframes drop{ from{ transform:translateY(-560%);} to{ transform:translateY(0);} }
  .cell.ghost .disc{ opacity:.42; }
  .cell.last .disc{ outline:3px dashed rgba(255,255,255,.9); outline-offset:2px; }
  .cell.win .disc{ outline:4px solid #fff; outline-offset:2px;
    animation:pulse .7s ease-in-out infinite alternate; }
  @keyframes pulse{ from{ transform:scale(1);} to{ transform:scale(1.09);} }
  .col-hit{ position:absolute; top:0; bottom:0; cursor:pointer; z-index:3; }
  .status{ margin-top:16px; text-align:center; font-weight:700; font-size:16px;
    padding:13px 16px; border-radius:14px; background:rgba(13,19,50,.78);
    border:1px solid var(--edge); transition:all .3s; }
  .status.win{ background:linear-gradient(90deg,var(--accent),#4cc9f0); color:var(--accent-dark);
    border-color:transparent; box-shadow:0 12px 30px rgba(46,230,168,.35); }
  .side{ display:flex; flex-direction:column; gap:20px; }
  .label{ font-size:11px; font-weight:800; letter-spacing:2.6px; color:var(--muted);
    margin-bottom:12px; }
  .player-row{ display:flex; align-items:center; gap:10px; margin-bottom:12px; }
  .dot{ width:18px; height:18px; border-radius:50%; flex:none;
    box-shadow:inset -2px -3px 6px rgba(0,0,0,.3), inset 2px 3px 6px rgba(255,255,255,.4); }
  .dot.red{ background:radial-gradient(circle at 32% 30%, #ff8fa3, var(--red) 62%, #c9184a); }
  .dot.yellow{ background:radial-gradient(circle at 32% 30%, #ffe29a, var(--yellow) 62%, #e0a100); }
  .player-row b{ width:52px; font-size:15px; }
  select{ flex:1; appearance:none; background:rgba(10,15,40,.85); color:var(--ink);
    border:1px solid var(--edge); border-radius:11px; padding:9px 34px 9px 12px;
    font:inherit; font-size:14px; cursor:pointer;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8'%3E%3Cpath d='M1 1l5 5 5-5' stroke='%239aa3c7' stroke-width='2' fill='none' stroke-linecap='round'/%3E%3C/svg%3E");
    background-repeat:no-repeat; background-position:right 13px center; }
  select:focus{ outline:2px solid var(--accent); outline-offset:1px; }
  .depth-head{ display:flex; justify-content:space-between; align-items:baseline; }
  .depth-val{ color:var(--accent); font-weight:800; font-size:17px; }
  input[type=range]{ width:100%; accent-color:var(--accent); height:26px; cursor:pointer; }
  .hint{ color:var(--muted); font-size:12.5px; line-height:1.45; }
  .btns{ display:flex; gap:10px; margin-top:16px; }
  button{ font:inherit; font-weight:800; font-size:14.5px; border:0; border-radius:13px;
    padding:12px 16px; cursor:pointer; transition:transform .12s, box-shadow .2s, filter .2s; }
  button:hover{ transform:translateY(-1px); filter:brightness(1.07); }
  button:active{ transform:translateY(0) scale(.985); }
  button:disabled{ opacity:.55; cursor:wait; transform:none; }
  .primary{ flex:1; color:var(--accent-dark);
    background:linear-gradient(90deg,var(--accent),#4cc9f0);
    box-shadow:0 10px 24px rgba(46,230,168,.32); }
  .ghost-btn{ flex:1; color:var(--ink); background:rgba(38,48,107,.75);
    border:1px solid var(--edge); }
  .stats{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }
  .stat{ background:rgba(10,15,40,.62); border:1px solid var(--edge);
    border-radius:14px; padding:11px 13px; }
  .stat small{ display:block; color:var(--muted); font-size:11px; letter-spacing:1.2px;
    text-transform:uppercase; margin-bottom:3px; }
  .stat b{ font-size:17px; font-variant-numeric:tabular-nums; }
  .stat.wide{ grid-column:span 2; }
  .tour-result{ margin-top:14px; font-size:13.5px; line-height:1.55; color:var(--ink);
    font-variant-numeric:tabular-nums; }
  .bar{ height:11px; border-radius:999px; overflow:hidden; display:flex;
    background:rgba(10,15,40,.8); margin:9px 0 5px; border:1px solid var(--edge); }
  .bar .a{ background:linear-gradient(90deg,var(--accent),#4cc9f0); transition:width .8s ease; }
  .bar .d{ background:#5b6699; }
  .bar .b{ background:linear-gradient(90deg,#ff8fa3,var(--red)); transition:width .8s ease; }
  .versus{ display:flex; align-items:center; gap:12px; margin-bottom:14px; }
  .turn-card{ flex:1; display:flex; align-items:center; gap:10px; padding:11px 14px;
    border-radius:15px; background:rgba(10,15,40,.62); border:1px solid var(--edge);
    opacity:.55; transition:all .3s; }
  .turn-card.active{ opacity:1; border-color:var(--accent);
    box-shadow:0 0 0 1px var(--accent), 0 10px 26px rgba(46,230,168,.22); }
  .turn-card .who{ font-weight:800; font-size:15px; line-height:1.15; }
  .turn-card .agent-name{ color:var(--muted); font-size:12.5px; }
  .turn-card .turn-tag{ margin-left:auto; font-size:10.5px; font-weight:800;
    letter-spacing:1.6px; color:var(--accent); visibility:hidden; }
  .turn-card.active .turn-tag{ visibility:visible; }
  .vs{ font-weight:800; color:var(--muted); letter-spacing:1px; }
  .scoreboard{ display:flex; gap:10px; margin-top:14px; }
  .score{ flex:1; text-align:center; padding:10px 6px; border-radius:14px;
    background:rgba(10,15,40,.62); border:1px solid var(--edge); }
  .score small{ display:block; color:var(--muted); font-size:10.5px;
    letter-spacing:1.6px; text-transform:uppercase; }
  .score b{ font-size:21px; font-variant-numeric:tabular-nums; }
  .score.red b{ color:var(--red); } .score.yellow b{ color:var(--yellow); }
  .overlay{ position:fixed; inset:0; z-index:60; display:none;
    align-items:center; justify-content:center; padding:20px;
    background:rgba(5,8,26,.66); backdrop-filter:blur(7px); }
  .overlay.show{ display:flex; }
  .modal{ width:min(420px,100%); text-align:center; border-radius:26px; padding:34px 30px 28px;
    background:linear-gradient(165deg, rgba(32,42,96,.96), rgba(16,22,56,.97));
    border:1px solid var(--edge); box-shadow:0 34px 80px rgba(0,0,0,.6);
    animation:pop .38s cubic-bezier(.2,1.4,.4,1); }
  @keyframes pop{ from{ transform:scale(.78) translateY(26px); opacity:0; }
                  to{ transform:scale(1) translateY(0); opacity:1; } }
  .trophy{ font-size:64px; line-height:1; animation:bounce 1s ease-in-out infinite alternate; }
  @keyframes bounce{ from{ transform:translateY(0) rotate(-4deg); }
                     to{ transform:translateY(-9px) rotate(4deg); } }
  .modal h2{ font-size:29px; margin:14px 0 5px; }
  .modal p{ color:var(--muted); font-size:14.5px; line-height:1.5; }
  .modal .winner-disc{ width:58px; height:58px; border-radius:50%; margin:16px auto 2px;
    box-shadow:inset -5px -8px 14px rgba(0,0,0,.3), inset 5px 8px 14px rgba(255,255,255,.4),
               0 12px 28px rgba(0,0,0,.45); }
  .modal .winner-disc.red{ background:radial-gradient(circle at 32% 28%, #ffb3c1, var(--red) 58%, #c9184a); }
  .modal .winner-disc.yellow{ background:radial-gradient(circle at 32% 28%, #ffedb3, var(--yellow) 58%, #e0a100); }
  .modal .btns{ margin-top:22px; }
  footer{ text-align:center; color:var(--muted); font-size:12.5px; margin-top:22px; }
  .confetti{ position:fixed; top:-14px; width:10px; height:15px; z-index:50;
    border-radius:3px; pointer-events:none; animation:fall linear forwards; }
  @keyframes fall{ to{ transform:translateY(108vh) rotate(680deg); opacity:.15; } }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="logo"><span class="r"></span><span class="y"></span></div>
    <div>
      <h1>CONNECT FOUR <span class="grad">Agent Tournament</span></h1>
      <div class="sub">Minimax · Alpha-Beta Pruning · Expectiminimax · Heuristic Search</div>
    </div>
    <div class="badge">CCP&nbsp;&nbsp;B05</div>
  </header>

  <div class="layout">
    <section class="card board-card">
      <div class="versus">
        <div class="turn-card" id="turnRed">
          <span class="dot red"></span>
          <div><div class="who">Red</div><div class="agent-name" id="redAgentName">Human</div></div>
          <span class="turn-tag">● TURN</span>
        </div>
        <div class="vs">VS</div>
        <div class="turn-card" id="turnYellow">
          <span class="dot yellow"></span>
          <div><div class="who">Yellow</div><div class="agent-name" id="yellowAgentName">Alpha-Beta</div></div>
          <span class="turn-tag">● TURN</span>
        </div>
      </div>
      <div class="board" id="board">
        <div class="grid" id="grid"></div>
      </div>
      <div class="status" id="status">Red to move — click a column to drop your disc.</div>
      <div class="scoreboard">
        <div class="score red"><small>Red wins</small><b id="scoreRed">0</b></div>
        <div class="score"><small>Draws</small><b id="scoreDraw">0</b></div>
        <div class="score yellow"><small>Yellow wins</small><b id="scoreYellow">0</b></div>
      </div>
    </section>

    <aside class="side">
      <section class="card">
        <div class="label">PLAYERS</div>
        <div class="player-row"><span class="dot red"></span><b>Red</b>
          <select id="redChoice"></select></div>
        <div class="player-row"><span class="dot yellow"></span><b>Yellow</b>
          <select id="yellowChoice"></select></div>

        <div class="depth-head" style="margin-top:16px">
          <div class="label" style="margin:0">SEARCH DEPTH</div>
          <div class="depth-val" id="depthVal">5</div>
        </div>
        <input type="range" id="depth" min="1" max="7" value="5">
        <div class="hint">Expectiminimax is capped at depth 3 — chance nodes multiply the tree.</div>

        <div class="btns">
          <button class="primary" id="newGame">⟳&nbsp; New Game</button>
          <button class="ghost-btn" id="undo">↩&nbsp; Undo</button>
        </div>
      </section>

      <section class="card">
        <div class="label">LIVE AGENT STATS</div>
        <div class="stats">
          <div class="stat wide"><small>Agent</small><b id="stAgent">—</b></div>
          <div class="stat"><small>Chosen move</small><b id="stMove">—</b></div>
          <div class="stat"><small>Score</small><b id="stScore">—</b></div>
          <div class="stat"><small>Nodes explored</small><b id="stNodes">—</b></div>
          <div class="stat"><small>Decision time</small><b id="stTime">—</b></div>
        </div>
      </section>

      <section class="card">
        <div class="label">TOURNAMENT</div>
        <div class="hint">Alpha-Beta (depth 4) vs Greedy · 20 seeded games,
          alternating who moves first.</div>
        <div class="btns">
          <button class="primary" id="runTour">▶&nbsp; Run Tournament</button>
        </div>
        <div class="tour-result" id="tourResult">Results will appear here.</div>
      </section>
    </aside>
  </div>

  <div class="overlay" id="overlay">
    <div class="modal">
      <div class="trophy" id="modalEmoji">🏆</div>
      <div class="winner-disc red" id="modalDisc"></div>
      <h2 id="modalTitle">Red wins!</h2>
      <p id="modalText">Human connected four in a row.</p>
      <div class="btns">
        <button class="primary" id="playAgain">⟳&nbsp; Play Again</button>
        <button class="ghost-btn" id="closeModal">View Board</button>
      </div>
    </div>
  </div>

  <footer>Introduction to Artificial Intelligence · University of Management and Technology ·
    Section A8 · Rameen Zainab · Mubashra Imaan · Fatima Rehan · Abdul Rauf</footer>
</div>

<script>
const ROWS = 6, COLS = 7;
const AGENTS = [["human","Human"],["random","Random"],["greedy","Greedy"],
  ["minimax","Minimax"],["alphabeta","Alpha-Beta"],["expectiminimax","Expectiminimax"]];
let grid, toMove, gameOver, busy, history, lastMove, winCells;
let wins = {red:0, yellow:0, draws:0};

const $ = id => document.getElementById(id);
for (const sel of [$("redChoice"), $("yellowChoice")]) {
  for (const [value, label] of AGENTS) {
    const opt = document.createElement("option");
    opt.value = value; opt.textContent = label; sel.appendChild(opt);
  }
  sel.addEventListener("change", newGame);
}
$("redChoice").value = "human";
$("yellowChoice").value = "alphabeta";
$("depth").addEventListener("input", e => $("depthVal").textContent = e.target.value);
$("newGame").addEventListener("click", newGame);
$("playAgain").addEventListener("click", () => { hideModal(); newGame(); });
$("closeModal").addEventListener("click", hideModal);
$("overlay").addEventListener("click", e => { if (e.target.id === "overlay") hideModal(); });
function hideModal(){ $("overlay").classList.remove("show"); }
function showModal(player){
  const isDraw = player === 0;
  $("modalEmoji").textContent = isDraw ? "🤝" : "🏆";
  $("modalDisc").style.display = isDraw ? "none" : "block";
  if (!isDraw) $("modalDisc").className =
    "winner-disc " + (player === 1 ? "red" : "yellow");
  $("modalTitle").textContent = isDraw ? "It's a draw!"
    : `${player === 1 ? "Red" : "Yellow"} wins! 🎉`;
  $("modalText").textContent = isDraw
    ? "The board is full and nobody connected four."
    : `${choiceLabel(player)} connected four discs in a row. ` +
      `Score: Red ${wins.red} — ${wins.draws} draws — Yellow ${wins.yellow}.`;
  $("overlay").classList.add("show");
}
function updateTurnCards(){
  $("redAgentName").textContent = choiceLabel(1);
  $("yellowAgentName").textContent = choiceLabel(2);
  $("turnRed").classList.toggle("active", !gameOver && toMove === 1);
  $("turnYellow").classList.toggle("active", !gameOver && toMove === 2);
}
function updateScoreboard(){
  $("scoreRed").textContent = wins.red;
  $("scoreDraw").textContent = wins.draws;
  $("scoreYellow").textContent = wins.yellow;
}
$("undo").addEventListener("click", undo);
$("runTour").addEventListener("click", runTournament);

function choiceFor(player){ return $(player === 1 ? "redChoice" : "yellowChoice").value; }
function choiceLabel(player){
  const sel = $(player === 1 ? "redChoice" : "yellowChoice");
  return sel.options[sel.selectedIndex].text;
}
function landingRow(col){
  for (let r = ROWS - 1; r >= 0; r--) if (grid[r][col] === 0) return r;
  return -1;
}
function setStatus(text, win=false){
  const el = $("status");
  el.textContent = text;
  el.classList.toggle("win", win);
}
function render(ghostCol = -1, animateLast = false){
  const g = $("grid");
  g.innerHTML = "";
  const ghostRow = ghostCol >= 0 ? landingRow(ghostCol) : -1;
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++){
    const cell = document.createElement("div");
    cell.className = "cell";
    const value = grid[r][c];
    if (value !== 0){
      const disc = document.createElement("div");
      disc.className = "disc " + (value === 1 ? "red" : "yellow");
      if (animateLast && lastMove && lastMove[0] === r && lastMove[1] === c) disc.classList.add("drop");
      cell.appendChild(disc);
      if (lastMove && lastMove[0] === r && lastMove[1] === c) cell.classList.add("last");
      if (winCells.some(([wr, wc]) => wr === r && wc === c)) cell.classList.add("win");
    } else if (r === ghostRow && c === ghostCol && !gameOver && !busy
               && choiceFor(toMove) === "human"){
      cell.classList.add("ghost");
      const disc = document.createElement("div");
      disc.className = "disc " + (toMove === 1 ? "red" : "yellow");
      cell.appendChild(disc);
    }
    g.appendChild(cell);
  }
}
let hoverCol = -1;
let animateDrop = false;  // true only for the render right after a move
function buildColumnTargets(){
  // Invisible column click / hover targets, built once so re-rendering
  // the discs never replaces the element under the cursor mid-click.
  const board = $("board");
  for (let c = 0; c < COLS; c++){
    const hit = document.createElement("div");
    hit.className = "col-hit";
    hit.style.left = `calc(16px + (100% - 32px) * ${c} / 7)`;
    hit.style.width = "calc((100% - 32px) / 7)";
    hit.addEventListener("mouseenter", () => {
      if (hoverCol !== c){ hoverCol = c; render(c); }
    });
    hit.addEventListener("mouseleave", () => {
      if (hoverCol === c){ hoverCol = -1; render(); }
    });
    hit.addEventListener("click", () => humanMove(c));
    board.appendChild(hit);
  }
}
function findWin(player){
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++)
    for (const [dr, dc] of [[0,1],[1,0],[1,1],[1,-1]]){
      const cells = [0,1,2,3].map(i => [r + dr*i, c + dc*i]);
      if (cells.every(([rr,cc]) => rr >= 0 && rr < ROWS && cc >= 0 && cc < COLS
                                   && grid[rr][cc] === player)) return cells;
    }
  return null;
}
function confetti(){
  const colours = ["#2ee6a8","#4cc9f0","#ff4d6d","#ffd166","#ffffff"];
  for (let i = 0; i < 90; i++){
    const piece = document.createElement("div");
    piece.className = "confetti";
    piece.style.left = Math.random() * 100 + "vw";
    piece.style.background = colours[i % colours.length];
    piece.style.animationDuration = (1.6 + Math.random() * 1.6) + "s";
    piece.style.animationDelay = (Math.random() * .5) + "s";
    document.body.appendChild(piece);
    setTimeout(() => piece.remove(), 3800);
  }
}
function afterMove(player){
  const win = findWin(player);
  if (win){
    gameOver = true; winCells = win;
    if (player === 1) wins.red++; else wins.yellow++;
    updateScoreboard(); render(-1, true); updateTurnCards();
    setStatus(`🏆 ${player === 1 ? "Red" : "Yellow"} (${choiceLabel(player)}) wins! Press New Game to play again.`, true);
    confetti();
    setTimeout(() => showModal(player), 650);
    return;
  }
  if (grid.every(row => row.every(v => v !== 0))){
    gameOver = true; wins.draws++;
    updateScoreboard(); render(-1, true); updateTurnCards();
    setStatus("Draw — board full. Press New Game.");
    setTimeout(() => showModal(0), 650);
    return;
  }
  toMove = player === 1 ? 2 : 1;
  render(-1, true); updateTurnCards();
  if (choiceFor(toMove) === "human")
    setStatus(`Your turn, ${toMove === 1 ? "Red" : "Yellow"} — click a column to drop your disc.`);
  else setTimeout(agentMove, 380);
}
function play(col){
  const row = landingRow(col);
  if (row < 0) return;
  history.push(col);
  grid[row][col] = toMove;
  lastMove = [row, col];
  afterMove(toMove);
}
function humanMove(col){
  if (busy || gameOver || choiceFor(toMove) !== "human") return;
  if (landingRow(col) >= 0) play(col);
}
async function agentMove(){
  if (gameOver || busy) return;
  const agent = choiceFor(toMove);
  if (agent === "human") return;
  busy = true; updateTurnCards();
  setStatus(`🤔 ${choiceLabel(toMove)} (${toMove === 1 ? "Red" : "Yellow"}) is thinking…`);
  try{
    const res = await fetch("/api/move", {method:"POST",
      headers:{"Content-Type":"application/json"},
      body: JSON.stringify({grid, player: toMove, agent,
                            depth: Number($("depth").value)})});
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "agent error");
    $("stAgent").textContent = choiceLabel(toMove);
    $("stMove").textContent = "column " + data.move;
    $("stScore").textContent = Number(data.score).toLocaleString();
    $("stNodes").textContent = Number(data.nodes).toLocaleString();
    $("stTime").textContent = data.time_ms + " ms";
    busy = false;
    play(data.move);
  } catch (err){
    busy = false;
    setStatus("Agent error: " + err.message);
  }
}
function newGame(){
  grid = Array.from({length: ROWS}, () => Array(COLS).fill(0));
  toMove = 1; gameOver = false; busy = false;
  history = []; lastMove = null; winCells = [];
  for (const id of ["stAgent","stMove","stScore","stNodes","stTime"])
    $(id).textContent = "—";
  render(); updateTurnCards();
  setStatus(choiceFor(1) === "human"
    ? "Your turn, Red — click a column to drop your disc."
    : `${choiceLabel(1)} (Red) starts the game…`);
  if (choiceFor(1) !== "human") setTimeout(agentMove, 450);
}
function undo(){
  if (busy || history.length === 0) return;
  const remove = () => {
    const col = history.pop();
    for (let r = 0; r < ROWS; r++) if (grid[r][col] !== 0){ grid[r][col] = 0; break; }
  };
  remove();
  // also take back the agent reply so the human moves again
  if (history.length && choiceFor(toMove) === "human"
      && choiceFor(toMove === 1 ? 2 : 1) !== "human") remove();
  gameOver = false; winCells = []; lastMove = null;
  const played = grid.flat().filter(v => v !== 0).length;
  toMove = played % 2 === 0 ? 1 : 2;
  render(); updateTurnCards();
  setStatus(`Undone. ${toMove === 1 ? "Red" : "Yellow"} to move.`);
  if (choiceFor(toMove) !== "human") setTimeout(agentMove, 380);
}
async function runTournament(){
  const btn = $("runTour");
  btn.disabled = true;
  $("tourResult").textContent = "Running 20 games…";
  try{
    const res = await fetch("/api/tournament", {method:"POST",
      headers:{"Content-Type":"application/json"}, body:"{}"});
    const d = await res.json();
    if (!res.ok) throw new Error(d.error || "tournament error");
    const total = d.a_wins + d.draws + d.b_wins;
    $("tourResult").innerHTML =
      `<b>Alpha-Beta ${d.a_wins}W – ${d.draws}D – ${d.b_wins}L Greedy</b>` +
      `<div class="bar"><div class="a" style="width:${d.a_wins/total*100}%"></div>` +
      `<div class="d" style="width:${d.draws/total*100}%"></div>` +
      `<div class="b" style="width:${d.b_wins/total*100}%"></div></div>` +
      `Win rate ${Math.round(d.a_win_rate*100)}% vs ${Math.round(d.b_win_rate*100)}% · ` +
      `avg ${d.avg_moves} moves/game<br>` +
      `Alpha-Beta ${Number(d.avg_nodes).toLocaleString()} nodes, ${d.avg_time_ms} ms/move`;
  } catch (err){
    $("tourResult").textContent = "Tournament error: " + err.message;
  } finally {
    btn.disabled = false;
  }
}
buildColumnTargets();
newGame();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
