// Spieler-Client (PC oder Handy): Raum erstellen/beitreten, Lobby, automatisches Wiederverbinden.
const $ = (id) => document.getElementById(id);
let socket = null;
let myId = null;
let isReady = false;
let roomCode = null;

function show(text) { $("message").textContent = text; }

async function createRoom() {
  try {
    const res = await fetch("/api/rooms", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "online" }),
    });
    if (!res.ok) throw new Error();
    connect((await res.json()).code);
  } catch {
    show("Verbindung unterbrochen, bitte erneut versuchen.");
  }
}

async function joinRoom() {
  const code = $("code").value.trim().toUpperCase();
  try {
    const res = await fetch(`/api/rooms/${code}`);
    if (res.status === 404) return show("Raum nicht gefunden.");
    const info = await res.json();
    if (info.full && !localStorage.getItem(`token-${code}`)) return show("Der Raum ist voll.");
    connect(code);
  } catch {
    show("Verbindung unterbrochen, bitte erneut versuchen.");
  }
}

function connect(code) {
  roomCode = code;
  const proto = location.protocol === "https:" ? "wss" : "ws";
  socket = new WebSocket(`${proto}://${location.host}/ws/${code}`);
  socket.onopen = () => socket.send(JSON.stringify({
    type: "join",
    name: $("name").value.trim(),
    token: localStorage.getItem(`token-${code}`),
  }));
  socket.onmessage = (event) => handle(JSON.parse(event.data));
  socket.onclose = () => {
    if (!roomCode) return;
    show("Verbindung unterbrochen, versuche erneut...");
    setTimeout(() => connect(roomCode), 2000);
  };
}

function handle(msg) {
  if (msg.type === "joined") {
    myId = msg.id;
    localStorage.setItem(`token-${roomCode}`, msg.token);
  } else if (msg.type === "error") {
    localStorage.removeItem(`token-${roomCode}`);
    roomCode = null;
    show(msg.message);
  } else if (msg.type === "state") {
    render(msg);
  }
}

function render(state) {
  $("start").hidden = true;
  $("lobby").hidden = false;
  $("room-code").textContent = state.code;
  $("players").innerHTML = "";
  for (const p of state.players) {
    const li = document.createElement("li");
    li.textContent = p.name + (p.id === state.host ? " (Host)" : "") + (p.online ? "" : " – getrennt");
    if (p.ready) li.classList.add("ready");
    $("players").appendChild(li);
  }
  $("begin").hidden = state.host !== myId || state.started;
  show(state.started ? "Das Spiel beginnt..." : `${state.players.length} von ${state.max} Spielern`);
}

$("create").onclick = createRoom;
$("join").onclick = joinRoom;
$("ready").onclick = () => {
  isReady = !isReady;
  socket.send(JSON.stringify({ type: "ready", ready: isReady }));
};
$("begin").onclick = () => socket.send(JSON.stringify({ type: "start" }));

if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
