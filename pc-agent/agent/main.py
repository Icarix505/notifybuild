from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import List, Optional
import time

app = FastAPI(title="notifybuild agent (local)")

class BuildEvent(BaseModel):
    source: str = "cli"
    project: Optional[str] = None
    cmd: str
    status: str                 # success | fail
    exit_code: int
    duration_ms: int
    timestamp: int = int(time.time())
    log_tail: Optional[str] = None

clients: List[WebSocket] = []
last_events: List[BuildEvent] = []

async def broadcast(event: BuildEvent):
    dead = []
    payload = event.model_dump()
    for ws in clients:
        try:
            await ws.send_json(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        try:
            clients.remove(ws)
        except ValueError:
            pass

@app.get("/")
def root():
    # Mini UI web pour iPhone (Safari)
    return """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>notifybuild</title>
  <style>
    body{font-family:system-ui; margin:16px;}
    .card{padding:12px;border:1px solid #ddd;border-radius:12px;margin:10px 0;}
    .ok{border-color:#3aa655;}
    .bad{border-color:#d64545;}
    .small{opacity:.7;font-size:12px}
    button{padding:10px 12px;border-radius:10px;border:1px solid #ccc;background:#fff}
  </style>
</head>
<body>
  <h2>notifybuild (live)</h2>
  <p class="small">Appuie sur “Enable alerts” pour autoriser popups/sons.</p>
  <button id="enable">Enable alerts</button>
  <div id="status" class="small"></div>
  <div id="list"></div>

<script>
let enabled = false;
document.getElementById("enable").onclick = async () => {
  enabled = true;
  alert("OK. Tu recevras une alerte à chaque fin de build.");
};

const statusEl = document.getElementById("status");
const listEl = document.getElementById("list");
function addEvent(e){
  const div = document.createElement("div");
  div.className = "card " + (e.status === "success" ? "ok" : "bad");
  const durS = Math.round(e.duration_ms/1000);
  div.innerHTML = `
    <b>${e.status === "success" ? "✅" : "❌"} ${e.project || "build"}</b><br/>
    <span class="small">${e.cmd}</span><br/>
    <span class="small">exit=${e.exit_code} · ${durS}s · ${new Date(e.timestamp*1000).toLocaleString()}</span>
    ${e.log_tail ? `<pre class="small">${e.log_tail}</pre>` : ``}
  `;
  listEl.prepend(div);

  if(enabled){
    alert((e.status === "success" ? "✅ Terminé" : "❌ Erreur") + " : " + (e.project || "build"));
  }
}

const wsProto = location.protocol === "https:" ? "wss" : "ws";
const ws = new WebSocket(wsProto + "://" + location.host + "/ws");

ws.onopen = () => statusEl.textContent = "WebSocket: connected";
ws.onclose = () => statusEl.textContent = "WebSocket: disconnected";
ws.onerror = () => statusEl.textContent = "WebSocket: error";
ws.onmessage = (msg) => {
  try { addEvent(JSON.parse(msg.data)); } catch(e){}
};
</script>
</body>
</html>
"""

@app.post("/event")
async def post_event(event: BuildEvent):
    last_events.append(event)
    if len(last_events) > 50:
        last_events.pop(0)
    await broadcast(event)
    return {"ok": True}

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    clients.append(ws)
    try:
        for e in last_events[-10:]:
            await ws.send_json(e.model_dump())
        while True:
            # keepalive/read (client may send nothing; Safari keeps socket anyway)
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        try:
            clients.remove(ws)
        except ValueError:
            pass
