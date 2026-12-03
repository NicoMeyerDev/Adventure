// Spieler-Client (PC oder Handy): Raum erstellen/beitreten, Lobby, automatisches Wiederverbinden.
const $ = (id) => document.getElementById(id);
let socket = null;
let myId = null;
let isReady = false;
let roomCode = null;
let myClass = null;
let changingClass = false;
let classesLoaded = false;
let lastState = null;
let classList = [];
let detailIndex = 0;

function show(text) {
  $("message").textContent = text;
  $("detail-note").textContent = text;
}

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
  localStorage.setItem("room", code);
  localStorage.setItem("name", $("name").value.trim());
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
    myClass = msg.class;
    localStorage.setItem(`token-${roomCode}`, msg.token);
  } else if (msg.type === "error") {
    localStorage.removeItem(`token-${roomCode}`);
    localStorage.removeItem("room");
    roomCode = null;
    showMenu();
    show(msg.message);
  } else if (msg.type === "class") {
    myClass = msg.name;
    changingClass = false;
    if (lastState) render(lastState);
  } else if (msg.type === "notice") {
    show(msg.message);
  } else if (msg.type === "state") {
    lastState = msg;
    render(msg);
  }
}

/** Baut eine Spielerzeile mit Avatar, Name und Status-Badges. */
function playerRow(p, state) {
  const li = document.createElement("li");
  if (!p.online) li.classList.add("offline");
  const avatar = document.createElement("span");
  avatar.className = "avatar";
  avatar.textContent = (p.name || "?").charAt(0);
  const name = document.createElement("span");
  name.className = "name";
  name.textContent = p.name;
  li.append(avatar, name);
  const badges = [];
  if (p.id === state.host) badges.push(["host", "Host"]);
  if (!p.online) badges.push(["", "getrennt"]);
  else if (p.ready) badges.push(["ready", "bereit"]);
  for (const [cls, text] of badges) {
    const badge = document.createElement("span");
    badge.className = `badge ${cls}`.trim();
    badge.textContent = text;
    li.appendChild(badge);
  }
  return li;
}

/** Lädt die Klassen einmalig und baut die Auswahl-Buttons. */
async function loadClasses() {
  if (classesLoaded) return;
  try {
    const res = await fetch("/api/classes");
    if (!res.ok) throw new Error();
    const list = await res.json();
    classList = list;
    $("classes").replaceChildren(...list.map((c, i) => {
      const btn = document.createElement("button");
      btn.className = "icon";
      btn.setAttribute("aria-label", c.name);
      const img = document.createElement("img");
      img.src = c.icon;
      img.alt = c.name;
      btn.appendChild(img);
      btn.onclick = () => openDetail(i);
      return btn;
    }));
    classesLoaded = true;
  } catch {
    show("Verbindung unterbrochen, bitte erneut versuchen.");
  }
}

/** Zeigt die große Klassenkarte (Detailkarte, sonst das Icon) für Index i. */
function openDetail(i) {
  detailIndex = (i + classList.length) % classList.length;
  const c = classList[detailIndex];
  $("detail-img").src = c.karte || c.icon;
  $("detail-img").alt = c.name;
  $("detail-teaser").textContent = c.teaser;
  $("detail-note").textContent = "";
  $("detail").hidden = false;
}

function closeDetail() { $("detail").hidden = true; }

function render(state) {
  $("menu").hidden = true;
  $("back-top").hidden = false;
  $("start").hidden = true;
  const picking = !myClass || changingClass;
  $("klasse").hidden = !picking;
  if (!picking) closeDetail();
  $("lobby").hidden = picking;
  if (picking) {
    show("");
    loadClasses();
    return;
  }
  $("room-code").textContent = state.code;
  $("players").replaceChildren(...state.players.map((p) => playerRow(p, state)));
  $("ready").textContent = isReady ? "Nicht bereit" : "Bereit";
  $("ready").classList.toggle("ready-on", isReady);
  $("begin").hidden = state.host !== myId || state.started;
  show(state.started ? "Das Spiel beginnt..." : `${state.players.length} von ${state.max} Spielern`);
}

/** Zeigt wieder das Startmenü (ohne Raum). */
function showMenu() {
  $("start").hidden = true;
  $("lobby").hidden = true;
  $("klasse").hidden = true;
  $("menu").hidden = false;
  $("back-top").hidden = true;
}

/** Nach dem Neuladen: zurück in den letzten Raum, falls er noch existiert. */
async function restore() {
  const code = localStorage.getItem("room");
  if (!code) return;
  $("menu").hidden = true;
  try {
    const res = await fetch(`/api/rooms/${code}`);
    if (!res.ok) throw new Error();
    $("name").value = localStorage.getItem("name") || "";
    show("Verbinde...");
    connect(code);
  } catch {
    localStorage.removeItem("room");
    showMenu();
  }
}

/** Verlässt den Raum und geht zurück ins Startmenü. */
function leaveRoom() {
  const code = roomCode;
  roomCode = null;
  localStorage.removeItem("room");
  if (code) localStorage.removeItem(`token-${code}`);
  if (socket) socket.close();
  myClass = null;
  isReady = false;
  changingClass = false;
  showMenu();
  show("");
}

/** Der Zurück-Button oben links geht je nach Seite einen Schritt zurück. */
$("back-top").onclick = () => {
  if (!$("start").hidden) { showMenu(); show(""); }
  else if (changingClass) { changingClass = false; render(lastState); }
  else leaveRoom();
};
$("go-online").onclick = () => { $("menu").hidden = true; $("start").hidden = false; $("back-top").hidden = false; $("name").focus(); };
$("create").onclick = createRoom;
$("join").onclick = joinRoom;
$("ready").onclick = () => {
  isReady = !isReady;
  socket.send(JSON.stringify({ type: "ready", ready: isReady }));
  $("ready").textContent = isReady ? "Nicht bereit" : "Bereit";
  $("ready").classList.toggle("ready-on", isReady);
};
$("detail-prev").onclick = () => openDetail(detailIndex - 1);
$("detail-next").onclick = () => openDetail(detailIndex + 1);
$("detail-close").onclick = closeDetail;
$("detail-pick").onclick = () => {
  socket.send(JSON.stringify({ type: "class", name: classList[detailIndex].name }));
};
document.addEventListener("keydown", (e) => {
  if ($("detail").hidden) return;
  if (e.key === "Escape") closeDetail();
  else if (e.key === "ArrowLeft") openDetail(detailIndex - 1);
  else if (e.key === "ArrowRight") openDetail(detailIndex + 1);
});
$("change-class").onclick = () => {
  if (isReady) { isReady = false; socket.send(JSON.stringify({ type: "ready", ready: false })); }
  changingClass = true;
  render(lastState);
};
$("begin").onclick = () => socket.send(JSON.stringify({ type: "start" }));

restore();

if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
