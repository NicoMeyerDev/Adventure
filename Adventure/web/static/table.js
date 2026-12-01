// Tisch-Ansicht (Laptop/TV): erstellt einen lokalen Raum und zeigt den Zustand groß an.
const $ = (id) => document.getElementById(id);
$("url").textContent = location.origin;

function show(text) { $("message").textContent = text; }

function render(state) {
  $("room-code").textContent = state.code;
  $("players").innerHTML = "";
  for (const p of state.players) {
    const li = document.createElement("li");
    li.textContent = p.name + (p.id === state.host ? " (Host)" : "") + (p.online ? "" : " – getrennt");
    if (p.ready) li.classList.add("ready");
    $("players").appendChild(li);
  }
  show(state.started ? "Das Spiel beginnt..." : `${state.players.length} von ${state.max} Spielern`);
}

let stopped = false;

function connect(code) {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const socket = new WebSocket(`${proto}://${location.host}/ws/${code}`);
  socket.onopen = () => socket.send(JSON.stringify({ type: "table" }));
  socket.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.type === "state") render(msg);
    else if (msg.type === "error") {
      stopped = true;
      sessionStorage.removeItem("tableCode");
      show("Raum nicht mehr verfügbar, bitte Seite neu laden.");
    }
  };
  socket.onclose = () => {
    if (stopped) return;
    show("Verbindung unterbrochen, versuche erneut...");
    setTimeout(() => connect(code), 2000);
  };
}

async function start() {
  const saved = sessionStorage.getItem("tableCode");
  if (saved) return connect(saved);
  try {
    const res = await fetch("/api/rooms", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "local" }),
    });
    if (!res.ok) throw new Error();
    const { code } = await res.json();
    sessionStorage.setItem("tableCode", code);
    connect(code);
  } catch {
    show("Verbindung unterbrochen, bitte Seite neu laden.");
  }
}

start();
