"""Web-based GUI for Snake and Ladder game — opens in the browser."""

import http.server
import json
import threading
import urllib.parse
import webbrowser
from typing import Optional

from .game import Game

# ── Global game state (single-user local server) ────────────────────────────
_game: Optional[Game] = None


def _new_game(names):
    global _game
    _game = Game(names)


def _game_state() -> dict:
    """Return JSON-serialisable state."""
    if _game is None:
        return {"started": False}
    players = [
        {"name": p.name, "position": p.position, "won": p == _game.winner}
        for p in _game.players
    ]
    return {
        "started": True,
        "players": players,
        "currentIndex": _game.current_player_index,
        "isOver": _game.is_over,
        "winner": _game.winner.name if _game.winner else None,
        "turnCount": _game.turn_count,
        "snakes": _game.board.snakes,
        "ladders": _game.board.ladders,
    }


# ── HTML page ────────────────────────────────────────────────────────────────
HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Snake &amp; Ladder Game</title>
<style>
  :root{--bg:#1a1a2e;--panel:#16213e;--cell-light:#e8e0d4;--cell-dark:#d4c5a9;
  --text:#2c3e50;--accent:#f39c12;--btn:#3498db;--btn-hover:#2980b9;
  --green:#2ecc71;--red:#e74c3c;--light:#ecf0f1}
  *{margin:0;padding:0;box-sizing:border-box}
  body{background:var(--bg);color:var(--light);font-family:'Segoe UI',Helvetica,Arial,sans-serif;
  display:flex;justify-content:center;align-items:flex-start;min-height:100vh;padding:20px}
  #app{display:flex;gap:20px;flex-wrap:wrap;justify-content:center}

  /* ── Board ─────────────────────────────────────── */
  #board-container{position:relative}
  canvas#board{border-radius:10px;box-shadow:0 4px 24px rgba(0,0,0,.5)}

  /* ── Panel ─────────────────────────────────────── */
  #panel{background:var(--panel);border-radius:12px;padding:24px 20px;
  width:300px;box-shadow:0 4px 24px rgba(0,0,0,.4);display:flex;
  flex-direction:column;gap:12px;max-height:680px;overflow-y:auto}
  #panel h1{color:var(--accent);text-align:center;font-size:1.5rem;margin-bottom:4px}

  /* Setup */
  #setup label{display:block;margin:6px 0 2px;font-size:.9rem}
  #setup input{width:100%;padding:8px 10px;border:none;border-radius:6px;
  font-size:1rem;background:#0f3460;color:var(--light)}
  #setup select{width:100%;padding:8px;border:none;border-radius:6px;
  font-size:1rem;background:#0f3460;color:var(--light)}
  .btn{padding:10px 22px;border:none;border-radius:8px;font-size:1rem;
  font-weight:700;cursor:pointer;transition:background .2s,transform .1s}
  .btn:active{transform:scale(.96)}
  .btn-primary{background:var(--btn);color:#fff}
  .btn-primary:hover{background:var(--btn-hover)}
  .btn-green{background:var(--green);color:#fff}
  .btn-green:hover{background:#27ae60}
  .btn-block{width:100%}

  /* Dice */
  #dice-area{text-align:center}
  #dice-svg{filter:drop-shadow(0 2px 6px rgba(0,0,0,.3))}

  /* Turn */
  #turn-text{font-size:1.15rem;font-weight:700;text-align:center}
  #event-text{font-size:.95rem;color:var(--accent);text-align:center;min-height:1.3em}

  /* Scoreboard */
  .score-row{display:flex;align-items:center;gap:8px;padding:4px 0;font-size:1rem}
  .score-dot{width:14px;height:14px;border-radius:50%;flex-shrink:0}
  .score-name{flex:1}

  /* Log */
  #log{background:#0f3460;border-radius:8px;padding:10px;font-family:'Courier New',monospace;
  font-size:.8rem;max-height:180px;overflow-y:auto;white-space:pre-wrap;line-height:1.4}

  @media(max-width:780px){#app{flex-direction:column;align-items:center}
  #panel{width:90vw;max-width:500px}}
</style>
</head>
<body>
<div id="app">
  <div id="board-container"><canvas id="board" width="620" height="620"></canvas></div>
  <div id="panel">
    <h1>&#x1f40d; Snake &amp; Ladder</h1>

    <!-- Setup -->
    <div id="setup">
      <label>Number of Players</label>
      <select id="numPlayers" onchange="refreshSetupInputs()">
        <option value="2" selected>2</option><option value="3">3</option><option value="4">4</option>
      </select>
      <div id="nameInputs"></div>
      <br>
      <button class="btn btn-primary btn-block" onclick="startGame()">Start Game</button>
    </div>

    <!-- Game controls (hidden initially) -->
    <div id="controls" style="display:none">
      <div id="dice-area">
        <svg id="dice-svg" width="72" height="72" viewBox="0 0 72 72"></svg>
      </div>
      <div id="turn-text"></div>
      <div id="event-text"></div>
      <button id="rollBtn" class="btn btn-primary btn-block" onclick="rollDice()">&#x1f3b2; Roll Dice</button>
      <h3 style="margin-top:8px">Players</h3>
      <div id="scoreboard"></div>
      <h3 style="margin-top:8px">Game Log</h3>
      <div id="log"></div>
      <button class="btn btn-green btn-block" style="margin-top:8px" onclick="newGame()">New Game</button>
    </div>
  </div>
</div>

<script>
const COLS=10,ROWS=10,CELL=58,PAD=30,COLORS=["#e74c3c","#3498db","#2ecc71","#f1c40f"];
let state=null, animating=false;

/* ── API helpers ───────────────────────────────── */
async function api(path,body){
  const r=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  return r.json();
}

/* ── Setup ─────────────────────────────────────── */
function refreshSetupInputs(){
  const n=+document.getElementById("numPlayers").value, c=document.getElementById("nameInputs");
  c.innerHTML="";
  for(let i=0;i<n;i++){
    const lbl=document.createElement("label"); lbl.textContent=`Player ${i+1}`;
    lbl.style.color=COLORS[i]; c.appendChild(lbl);
    const inp=document.createElement("input"); inp.id="pname"+i; inp.value=`Player ${i+1}`;
    c.appendChild(inp);
  }
}
refreshSetupInputs();

async function startGame(){
  const n=+document.getElementById("numPlayers").value;
  const names=[];
  for(let i=0;i<n;i++){const v=document.getElementById("pname"+i).value.trim();if(!v){alert("Fill all names");return}names.push(v)}
  if(new Set(names).size!==names.length){alert("Names must be unique");return}
  state=await api("/api/new",{names});
  document.getElementById("setup").style.display="none";
  document.getElementById("controls").style.display="flex";
  document.getElementById("controls").style.flexDirection="column";
  document.getElementById("controls").style.gap="10px";
  document.getElementById("log").textContent="";
  render();
}

function newGame(){
  document.getElementById("setup").style.display="block";
  document.getElementById("controls").style.display="none";
  state=null; drawBoard(null);
}

/* ── Roll ──────────────────────────────────────── */
async function rollDice(){
  if(!state||state.isOver||animating)return;
  animating=true; document.getElementById("rollBtn").disabled=true;
  // animate
  for(let i=0;i<8;i++){drawDie(Math.ceil(Math.random()*6));await sleep(60)}
  const res=await api("/api/roll",{});
  state=res.state;
  drawDie(res.roll);
  appendLog(res.log);
  render();
  if(state.isOver) document.getElementById("event-text").textContent=`🏆 ${state.winner} wins!`;
  animating=false;
  if(!state.isOver) document.getElementById("rollBtn").disabled=false;
}
function sleep(ms){return new Promise(r=>setTimeout(r,ms))}

/* ── Render ────────────────────────────────────── */
function render(){
  if(!state||!state.started)return;
  drawBoard(state);
  // turn
  const ci=state.currentIndex, p=state.players[ci];
  document.getElementById("turn-text").innerHTML=state.isOver
    ?`<span style="color:${COLORS[state.players.findIndex(x=>x.won)]}">🏆 ${state.winner} wins!</span>`
    :`<span style="color:${COLORS[ci]}">${p.name}'s turn</span>`;
  if(!state.isOver) document.getElementById("event-text").textContent="Click Roll Dice!";
  // scoreboard
  const sb=document.getElementById("scoreboard"); sb.innerHTML="";
  state.players.forEach((p,i)=>{
    const row=document.createElement("div"); row.className="score-row";
    row.innerHTML=`<span class="score-dot" style="background:${COLORS[i]}"></span>
      <span class="score-name" style="color:${COLORS[i]}">${p.name}</span>
      <span>${p.position}${p.won?" 🏆":""}</span>`;
    sb.appendChild(row);
  });
}

function appendLog(text){
  const el=document.getElementById("log");
  el.textContent+=text+"\n";
  el.scrollTop=el.scrollHeight;
}

/* ── Board Canvas ──────────────────────────────── */
function cellXY(sq){
  const idx=sq-1,rowB=Math.floor(idx/COLS);
  let col=idx%COLS; if(rowB%2===1)col=COLS-1-col;
  const row=ROWS-1-rowB;
  return [PAD+col*CELL+CELL/2, PAD+row*CELL+CELL/2];
}

function drawBoard(st){
  const c=document.getElementById("board"),ctx=c.getContext("2d");
  ctx.clearRect(0,0,c.width,c.height);
  // cells
  for(let sq=1;sq<=100;sq++){
    const [x,y]=cellXY(sq), h=CELL/2-1;
    const idx=sq-1,rowB=Math.floor(idx/COLS);
    let col=idx%COLS; if(rowB%2===1)col=COLS-1-col;
    ctx.fillStyle=(rowB+col)%2===0?"#e8e0d4":"#d4c5a9";
    ctx.fillRect(x-h,y-h,h*2,h*2);
    ctx.strokeStyle="#b0a48c"; ctx.strokeRect(x-h,y-h,h*2,h*2);
    ctx.fillStyle="#2c3e50"; ctx.font="bold 10px sans-serif"; ctx.textAlign="center";
    ctx.fillText(sq,x,y-h+13);
  }
  if(!st)return;

  // ── Draw Ladders (two 3D rails + rungs) ───────
  Object.entries(st.ladders).forEach(([b,t])=>{
    const [x1,y1]=cellXY(+b),[x2,y2]=cellXY(+t);
    const dx=x2-x1, dy=y2-y1;
    const len=Math.sqrt(dx*dx+dy*dy);
    // perpendicular unit vector for rail spacing
    const px=-dy/len*10, py=dx/len*10;
    // left rail
    const lx1=x1+px, ly1=y1+py, lx2=x2+px, ly2=y2+py;
    // right rail
    const rx1=x1-px, ry1=y1-py, rx2=x2-px, ry2=y2-py;
    // Rail shadow
    ctx.strokeStyle="#1a7a42"; ctx.lineWidth=5; ctx.lineCap="round";
    ctx.beginPath();ctx.moveTo(lx1+1,ly1+2);ctx.lineTo(lx2+1,ly2+2);ctx.stroke();
    ctx.beginPath();ctx.moveTo(rx1+1,ry1+2);ctx.lineTo(rx2+1,ry2+2);ctx.stroke();
    // Rails
    ctx.strokeStyle="#2ecc71"; ctx.lineWidth=4; ctx.lineCap="round";
    ctx.beginPath();ctx.moveTo(lx1,ly1);ctx.lineTo(lx2,ly2);ctx.stroke();
    ctx.strokeStyle="#27ae60"; ctx.lineWidth=4;
    ctx.beginPath();ctx.moveTo(rx1,ry1);ctx.lineTo(rx2,ry2);ctx.stroke();
    // Rail highlight (inner edge)
    ctx.strokeStyle="rgba(255,255,255,0.25)"; ctx.lineWidth=1.5;
    ctx.beginPath();ctx.moveTo(lx1-px*0.15,ly1-py*0.15);ctx.lineTo(lx2-px*0.15,ly2-py*0.15);ctx.stroke();
    // Rungs
    const rungCount=Math.max(Math.round(len/28),3);
    for(let j=1;j<rungCount;j++){
      const f=j/rungCount;
      const cx=x1+dx*f, cy=y1+dy*f;
      // rung shadow
      ctx.strokeStyle="#1a7a42"; ctx.lineWidth=3.5; ctx.lineCap="butt";
      ctx.beginPath();ctx.moveTo(cx+px+0.5,cy+py+1.5);ctx.lineTo(cx-px+0.5,cy-py+1.5);ctx.stroke();
      // rung
      ctx.strokeStyle="#f5d76e"; ctx.lineWidth=3; ctx.lineCap="butt";
      ctx.beginPath();ctx.moveTo(cx+px,cy+py);ctx.lineTo(cx-px,cy-py);ctx.stroke();
      // rung highlight
      ctx.strokeStyle="rgba(255,255,255,0.3)"; ctx.lineWidth=1;
      ctx.beginPath();ctx.moveTo(cx+px,cy+py);ctx.lineTo(cx-px,cy-py);ctx.stroke();
    }
  });

  // ── Draw Snakes (sinusoidal body + head with eyes & tongue) ──
  Object.entries(st.snakes).forEach(([h,t])=>{
    const [hx,hy]=cellXY(+h),[tx,ty]=cellXY(+t);
    const dx=tx-hx, dy=ty-hy;
    const len=Math.sqrt(dx*dx+dy*dy);
    // perpendicular
    const px=-dy/len, py=dx/len;
    // Build sinusoidal path points
    const segments=60;
    const amplitude=Math.min(len*0.18, 28);
    const waves=Math.max(Math.round(len/80),2);
    const pts=[];
    for(let i=0;i<=segments;i++){
      const f=i/segments;
      const bx=hx+dx*f, by=hy+dy*f;
      const wave=Math.sin(f*waves*Math.PI*2)*amplitude*(1-0.3*Math.abs(f-0.5));
      pts.push([bx+px*wave, by+py*wave]);
    }
    // Body shadow
    ctx.beginPath();ctx.moveTo(pts[0][0]+1,pts[0][1]+2);
    for(let i=1;i<pts.length;i++) ctx.lineTo(pts[i][0]+1,pts[i][1]+2);
    ctx.strokeStyle="rgba(0,0,0,0.25)";ctx.lineWidth=9;ctx.lineCap="round";ctx.lineJoin="round";ctx.stroke();
    // Body gradient (thick)
    const grad=ctx.createLinearGradient(hx,hy,tx,ty);
    grad.addColorStop(0,"#e74c3c"); grad.addColorStop(0.3,"#c0392b");
    grad.addColorStop(0.6,"#e74c3c"); grad.addColorStop(1,"#a93226");
    ctx.beginPath();ctx.moveTo(pts[0][0],pts[0][1]);
    for(let i=1;i<pts.length;i++) ctx.lineTo(pts[i][0],pts[i][1]);
    ctx.strokeStyle=grad;ctx.lineWidth=7;ctx.lineCap="round";ctx.lineJoin="round";ctx.stroke();
    // Belly (lighter inner line)
    ctx.beginPath();ctx.moveTo(pts[0][0],pts[0][1]);
    for(let i=1;i<pts.length;i++) ctx.lineTo(pts[i][0],pts[i][1]);
    ctx.strokeStyle="rgba(255,180,150,0.45)";ctx.lineWidth=3;ctx.lineCap="round";ctx.stroke();
    // Scales pattern (dots along body)
    ctx.fillStyle="rgba(0,0,0,0.12)";
    for(let i=4;i<pts.length-4;i+=3){
      ctx.beginPath();ctx.arc(pts[i][0],pts[i][1],2.2,0,Math.PI*2);ctx.fill();
    }
    // ── Snake head ──
    const headDir=Math.atan2(pts[1][1]-pts[0][1],pts[1][0]-pts[0][0]);
    ctx.save();ctx.translate(hx,hy);ctx.rotate(headDir);
    // head shape (oval)
    ctx.beginPath();ctx.ellipse(0,0,10,7,0,0,Math.PI*2);
    ctx.fillStyle="#e74c3c";ctx.fill();ctx.strokeStyle="#a93226";ctx.lineWidth=1.5;ctx.stroke();
    // Eyes
    ctx.fillStyle="#fff";
    ctx.beginPath();ctx.arc(-3,-4,3,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(-3,4,3,0,Math.PI*2);ctx.fill();
    ctx.fillStyle="#111";
    ctx.beginPath();ctx.arc(-2,-4,1.5,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(-2,4,1.5,0,Math.PI*2);ctx.fill();
    // Tongue (forked)
    ctx.strokeStyle="#ff6b6b";ctx.lineWidth=1.5;ctx.lineCap="round";
    ctx.beginPath();ctx.moveTo(9,0);ctx.lineTo(16,0);ctx.stroke();
    ctx.beginPath();ctx.moveTo(16,0);ctx.lineTo(20,-3);ctx.stroke();
    ctx.beginPath();ctx.moveTo(16,0);ctx.lineTo(20,3);ctx.stroke();
    ctx.restore();
    // ── Tail tip ──
    const tl=pts.length-1;
    ctx.beginPath();ctx.arc(pts[tl][0],pts[tl][1],3,0,Math.PI*2);
    ctx.fillStyle="#a93226";ctx.fill();
  });
  // tokens
  const groups={};
  st.players.forEach((p,i)=>{if(p.position>0){(groups[p.position]=groups[p.position]||[]).push(i)}});
  const offsets=[[-8,8],[8,8],[-8,-4],[8,-4]];
  Object.entries(groups).forEach(([pos,indices])=>{
    const [cx,cy]=cellXY(+pos);
    indices.forEach((pi,k)=>{
      const [ox,oy]=indices.length===1?[0,6]:offsets[k];
      ctx.beginPath();ctx.arc(cx+ox,cy+oy,9,0,Math.PI*2);
      ctx.fillStyle=COLORS[pi];ctx.fill();
      ctx.strokeStyle="#fff";ctx.lineWidth=2;ctx.stroke();
    });
  });
}

function drawLine(ctx,x1,y1,x2,y2,color,w){
  ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.strokeStyle=color;ctx.lineWidth=w;ctx.stroke();
}
function drawArrowLine(ctx,x1,y1,x2,y2,color,w){
  drawLine(ctx,x1,y1,x2,y2,color,w);
  const a=Math.atan2(y2-y1,x2-x1),sz=10;
  ctx.beginPath();ctx.moveTo(x2,y2);
  ctx.lineTo(x2-sz*Math.cos(a-0.4),y2-sz*Math.sin(a-0.4));
  ctx.lineTo(x2-sz*Math.cos(a+0.4),y2-sz*Math.sin(a+0.4));
  ctx.closePath();ctx.fillStyle=color;ctx.fill();
}

/* ── Dice SVG ──────────────────────────────────── */
const DOT_POS={
  1:[[36,36]],2:[[22,22],[50,50]],3:[[22,22],[36,36],[50,50]],
  4:[[22,22],[50,22],[22,50],[50,50]],5:[[22,22],[50,22],[36,36],[22,50],[50,50]],
  6:[[22,18],[50,18],[22,36],[50,36],[22,54],[50,54]]
};
function drawDie(v){
  const svg=document.getElementById("dice-svg");
  svg.innerHTML=`<rect x="4" y="4" width="64" height="64" rx="10" fill="#fff" stroke="#bdc3c7" stroke-width="2"/>`;
  (DOT_POS[v]||[]).forEach(([cx,cy])=>{svg.innerHTML+=`<circle cx="${cx}" cy="${cy}" r="5" fill="#2c3e50"/>`});
}
drawDie(1);
</script>
</body>
</html>"""


class GameHandler(http.server.BaseHTTPRequestHandler):
    """HTTP handler for the game API and HTML page."""

    def log_message(self, format, *args):
        pass  # suppress console logging

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length)) if length else {}

        if self.path == "/api/new":
            names = body.get("names", ["Player 1", "Player 2"])
            _new_game(names)
            self._json_response(_game_state())

        elif self.path == "/api/roll":
            if _game and not _game.is_over:
                log = _game.play_turn()
                roll_val = int(log.split("rolled a ")[1].split("\n")[0])
                self._json_response({"state": _game_state(), "roll": roll_val, "log": log})
            else:
                self._json_response({"error": "No active game"})

        elif self.path == "/api/state":
            self._json_response(_game_state())

        else:
            self.send_error(404)

    def _json_response(self, data: dict) -> None:
        payload = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def launch_gui(port: int = 8065) -> None:
    """Start a local web server and open the game in the browser."""
    server = http.server.HTTPServer(("127.0.0.1", port), GameHandler)
    url = f"http://127.0.0.1:{port}"
    print(f"Snake & Ladder game running at {url}")
    print("Press Ctrl+C to stop.\n")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


if __name__ == "__main__":
    launch_gui()
