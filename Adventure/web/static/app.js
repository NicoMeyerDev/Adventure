// Spieler-Client (PC oder Handy): Raum erstellen/beitreten, Lobby, automatisches Wiederverbinden.
// Entwickler-Szenentest: auf false setzen, um den Button und die Szenenliste auszublenden
// (der Server hat dafür ein eigenes DEV_SZENEN in web/app.py).
const DEV_SZENEN = true;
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
let scene = null;       // geladene Szene (Absätze, Bild-ID, Ton-IDs)
let shownKey = null;    // "szene:schritt", damit ein Absatz nur einmal startet
let soundOn = localStorage.getItem("sound") !== "aus";
let stepTimer = null;
let animatedProbe = 0;   // ID der Probe, deren Würfel schon gerollt ist
let shownProbe = 0;      // ID der zuletzt angezeigten Würfelprobe
let diceTimer = null;
let myVote = null;     // meine gewählte Option in der aktuellen Abstimmung

function show(text) {
  $("message").textContent = text;
  $("detail-note").textContent = text;
}

/** Legt einen Online-Raum an und tritt bei; dev=true erzeugt einen Raum für den Szenentest. */
async function createRoom(dev = false) {
  try {
    const res = await fetch("/api/rooms", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "online", dev }),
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

let lastStatus = null;
let toastTimer = null;

/** Kurze Einblendung im Spiel (die normale Meldung ist dort verdeckt). */
function toast(text) {
  const t = $("toast");
  t.textContent = text;
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.hidden = true; }, 3500);
}

/** Zeigt die eigene Leiste (Leben, Ressource); Änderungen blinken kurz als +n / −n. */
function renderStatus(s) {
  const bar = (fill, text, delta, value, max, label, before) => {
    $(fill).style.width = `${Math.round((value / max) * 100)}%`;
    $(text).textContent = `${label} ${value}/${max}`;
    if (before !== undefined && before !== value) {
      const d = $(delta);
      d.textContent = (value > before ? "+" : "−") + Math.abs(value - before);
      d.className = value > before ? "plus" : "minus";
      d.style.animation = "none"; void d.offsetWidth; d.style.animation = "";
    }
  };
  bar("st-leben-fill", "st-leben", "st-leben-delta", s.leben, s.leben_max, "Leben",
      lastStatus ? lastStatus.leben : undefined);
  bar("st-res-fill", "st-res", "st-res-delta", s.ressource, s.ressource_max, s.ressource_name,
      lastStatus ? lastStatus.ressource : undefined);
  lastStatus = s;
  $("status").hidden = false;
  if (panelArt) renderPanel();
}

/** Inventar (I) und Charakter (C): immer nur ein Fenster; dasselbe Kürzel schließt es wieder. */
let panelArt = null;
function closePanel() { panelArt = null; $("panel").hidden = true; }
function openPanel(art) {
  if (!lastStatus || !lastState || !lastState.scene) return;
  if (panelArt === art) { closePanel(); return; }
  panelArt = art;
  renderPanel();
}
function renderPanel() {
  const s = lastStatus;
  const box = $("panel-content");
  box.replaceChildren();
  $("panel-title").textContent = panelArt === "inv" ? `Inventar ${s.inventar.length}/${s.plaetze}` : (myClass || "Charakter");
  if (panelArt === "char") {
    const c = classList.find((k) => k.name === myClass);
    if (c) { const img = document.createElement("img"); img.src = c.karte || c.icon; img.alt = c.name; img.className = "panel-karte"; box.append(img); }
    const p = document.createElement("p");
    p.textContent = `Leben ${s.leben}/${s.leben_max} · ${s.ressource_name} ${s.ressource}/${s.ressource_max}`;
    box.append(p);
    if (s.makel) {
      const m = document.createElement("p");
      m.textContent = `Makel: ${s.makel.name} – ${s.makel.text}`;
      box.append(m);
    }
  } else {
    for (let i = 0; i < s.plaetze; i++) {
      const item = s.inventar[i];
      const row = document.createElement("div");
      row.className = "slot";
      if (!item) { row.textContent = "– leer –"; row.classList.add("leer"); box.append(row); continue; }
      const t = document.createElement("span");
      t.textContent = `${item.name} – ${item.text}`;
      row.append(t);
      const sel = document.createElement("select");
      sel.setAttribute("aria-label", "Wer");
      for (const pl of lastState.players) {
        const o = document.createElement("option");
        o.value = pl.id; o.textContent = pl.id === myId ? "mich" : pl.name;
        sel.append(o);
      }
      sel.value = myId;
      row.append(sel);
      const act = (kind, label) => {
        const b = document.createElement("button");
        b.textContent = label;
        b.onclick = () => socket.send(JSON.stringify({ type: kind, platz: i, ziel: sel.value }));
        row.append(b);
      };
      if (item.art === "trank") act("benutzen", "Benutzen");
      act("reichen", "Reichen");
      box.append(row);
    }
  }
  $("panel").hidden = false;
}
$("open-inv").onclick = () => openPanel("inv");
$("open-char").onclick = () => openPanel("char");
$("panel-close").onclick = closePanel;
document.addEventListener("keydown", (e) => {
  const tippt = ["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName);
  if (e.key === "Escape") { closePanel(); return; }
  if (tippt || e.ctrlKey || e.metaKey || e.altKey || !$("detail").hidden || !$("dice").hidden) return;
  const k = e.key.toLowerCase();
  if (k === "i") openPanel("inv");
  else if (k === "c") openPanel("char");
});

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
    toast(msg.message);
  } else if (msg.type === "status") {
    renderStatus(msg);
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

/** Lädt eine Szene einmal vom Server. */
async function loadScene(id) {
  if (scene && scene.id === id) return scene;
  try {
    const res = await fetch(`/api/scenes/${id}`);
    if (res.status === 404) return { id, fehlt: true };
    if (!res.ok) throw new Error();
    scene = await res.json();
    return scene;
  } catch {
    show("Verbindung unterbrochen, bitte erneut versuchen.");
    return null;
  }
}

/** Stoppt Sprecher und Timer des aktuellen Absatzes. */
function stopNarration() {
  clearTimeout(stepTimer);
  if ("speechSynthesis" in window) speechSynthesis.cancel();
}

/** Wählt die beste deutsche Stimme des Geräts (natürliche/online-Stimmen zuerst, männliche bevorzugt). */
function bestVoice() {
  const de = speechSynthesis.getVoices().filter((v) => v.lang.toLowerCase().startsWith("de"));
  const score = (v) => (/natural|online/i.test(v.name) ? 4 : 0) + (/google/i.test(v.name) ? 2 : 0)
    + (/conrad|killian|florian|stefan|markus|male|hans|jonas/i.test(v.name) ? 3 : 0);
  return de.sort((a, b) => score(b) - score(a))[0] || null;
}
if ("speechSynthesis" in window) speechSynthesis.getVoices();

/** Erzähler: erst fertige Sprachdatei (Ton-ID), sonst Browser-Stimme. Ruft done() am Ende. */
function narrate(para, done) {
  const audio = new Audio(`/static/audio/${para.ton}.mp3`);
  let finished = false;
  const finish = () => { if (!finished) { finished = true; done(); } };
  const fallback = () => {
    if (!("speechSynthesis" in window)) return finish();
    const u = new SpeechSynthesisUtterance(para.sprechtext || para.text);
    u.lang = "de-DE";
    u.voice = bestVoice();
    u.rate = 0.55;   // sehr langsam und bedächtig
    u.pitch = 0.1;    // so tief wie möglich
    u.onend = finish;
    u.onerror = finish;
    speechSynthesis.speak(u);
  };
  audio.onended = finish;
  audio.onerror = fallback;
  audio.play().catch((err) => { if (err.name === "NotAllowedError") finish(); else fallback(); });
}

const PROBEN_NAMEN = {
  wahrnehmung: "Wahrnehmung", geschick: "Geschick", wissen: "Wissen", willenskraft: "Willenskraft",
  taktik: "Taktik", sphaeren: "Sphären", standhalten: "Standhalten",
};
const URTEILE = { success: "Erfolg", partial: "Teilerfolg", fail: "Fehlschlag" };

// --- W20 als echter 3D-Körper (CSS 3D, Ikosaeder aus 20 Dreiecks-Flächen) ---
const dice3d = { gebaut: false, flaechen: [], raf: 0, korper: null, flug: null, schatten: null, zahlen: null };
const LICHT = [-0.45, -0.6, 0.66].map((x, _, v) => x / Math.hypot(...v));
const vecSub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const vecDot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const vecCross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const vecNorm = (a) => { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; };

/** Multipliziert zwei 3x3-Matrizen (zeilenweise als Array mit 9 Werten). */
function matMul(a, b) {
  const r = [];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r.push(a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]);
  return r;
}

/** Drehmatrix um die Achse 0 (X), 1 (Y) oder 2 (Z) mit dem Winkel w (Bogenmaß). */
function matRot(achse, w) {
  const c = Math.cos(w), s = Math.sin(w);
  if (achse === 0) return [1, 0, 0, 0, c, -s, 0, s, c];
  if (achse === 1) return [c, 0, s, 0, 1, 0, -s, 0, c];
  return [c, -s, 0, s, c, 0, 0, 0, 1];
}

/** Wandelt eine 3x3-Drehmatrix in einen CSS-matrix3d-Wert um. */
function matCss(m) {
  return `matrix3d(${m[0]},${m[3]},${m[6]},0,${m[1]},${m[4]},${m[7]},0,${m[2]},${m[5]},${m[8]},0,0,0,0,1)`;
}

/** Baut die 20 Flächen des Ikosaeders (Lage per Matrix, gegenüberliegende Zahlen ergeben 21) einmalig auf. */
function buildDice3d() {
  if (dice3d.gebaut) return;
  const phi = (1 + Math.sqrt(5)) / 2;
  const ecken = [];
  for (const a of [-1, 1]) for (const b of [-phi, phi]) ecken.push([0, a, b], [a, b, 0], [b, 0, a]);
  const flaechen = [];
  for (let i = 0; i < 12; i++) for (let j = i + 1; j < 12; j++) for (let k = j + 1; k < 12; k++) {
    const nah = (p, q) => Math.abs(vecDot(vecSub(ecken[p], ecken[q]), vecSub(ecken[p], ecken[q])) - 4) < 1e-6;
    if (!nah(i, j) || !nah(j, k) || !nah(i, k)) continue;
    const mitte = [0, 1, 2].map((d) => (ecken[i][d] + ecken[j][d] + ecken[k][d]) / 3);
    const n = vecNorm(mitte);
    const v = vecNorm(vecSub(mitte, ecken[i])); // zeigt von der Spitze zur Grundkante (CSS-unten)
    flaechen.push({ n, v, u: vecCross(v, n) });
  }
  // Zahlen so verteilen, dass gegenüberliegende Flächen zusammen 21 ergeben
  let naechste = 1;
  flaechen.forEach((f, i) => {
    if (f.zahl) return;
    const gegen = flaechen.findIndex((g) => vecDot(g.n, f.n) < -0.99);
    f.zahl = naechste;
    flaechen[gegen].zahl = 21 - naechste;
    naechste++;
  });
  dice3d.korper = document.querySelector(".d20-koerper");
  dice3d.flug = document.querySelector(".d20-flug");
  dice3d.schatten = document.querySelector(".d20-schatten");
  for (const f of flaechen) {
    const el = document.createElement("div");
    el.className = "d20-flaeche";
    el.style.transform = `${matCss([f.u[0], f.v[0], f.n[0], f.u[1], f.v[1], f.n[1], f.u[2], f.v[2], f.n[2]])} translateZ(var(--r))`;
    f.f = document.createElement("div");
    f.f.className = "f";
    f.zahlEl = document.createElement("span");
    f.zahlEl.className = "d20-zahl" + (f.zahl === 6 || f.zahl === 9 ? " unterstrichen" : "");
    f.zahlEl.textContent = f.zahl;
    f.f.appendChild(f.zahlEl);
    el.appendChild(f.f);
    f.el = el;
    // Ruhelage: diese Fläche zeigt aufrecht zur Kamera, leicht von oben gesehen
    f.ruhe = matMul(matRot(0, 0.2), [f.u[0], f.u[1], f.u[2], f.v[0], f.v[1], f.v[2], f.n[0], f.n[1], f.n[2]]);
    dice3d.korper.appendChild(el);
  }
  dice3d.flaechen = flaechen;
  dice3d.gebaut = true;
}

/** Setzt Drehung, Position und Schatten des Würfels; die Helligkeit jeder Fläche folgt ihrer Normalen zum Licht. */
function setDicePose(r, x, y, z, sichtbar) {
  dice3d.korper.style.transform = matCss(r);
  dice3d.flug.style.transform = `translate3d(${x}px,${-y}px,${z}px)`;
  dice3d.flug.style.opacity = sichtbar;
  const h = dice3d.flug.offsetHeight || 1;
  const k = (1 / (1 + (y / h) * 1.2)) * (800 / (800 - Math.min(z, 0)));
  dice3d.schatten.style.transform = `translateX(${x}px) scale(${k})`;
  dice3d.schatten.style.opacity = Math.min(1, 0.85 * k * k) * sichtbar;
  for (const f of dice3d.flaechen) {
    const nz = r[6] * f.n[0] + r[7] * f.n[1] + r[8] * f.n[2];
    if (nz < 0.02) continue;
    const w = [0, 1, 2].map((i) => r[i * 3] * f.n[0] + r[i * 3 + 1] * f.n[1] + r[i * 3 + 2] * f.n[2]);
    const lam = Math.max(0, vecDot(w, LICHT));
    const glanz = lam ** 6 * 40;
    f.f.style.backgroundColor =
      `rgb(${Math.round(18 + 70 * lam + glanz)},${Math.round(14 + 64 * lam + glanz)},${Math.round(26 + 88 * lam + glanz)})`;
  }
}

/** Zeigt den ruhenden Würfel mit der Zahl vorne; steht text, erscheint er statt der Zahl (z. B. "?"). */
function restDice3d(zahl, text) {
  buildDice3d();
  const ziel = dice3d.flaechen.find((f) => f.zahl === zahl) || dice3d.flaechen[0];
  for (const f of dice3d.flaechen) {
    f.el.classList.remove("ziel");
    f.zahlEl.textContent = f.zahl;
  }
  ziel.el.classList.add("ziel");
  if (text) ziel.zahlEl.textContent = text;
  setDicePose(ziel.ruhe, 0, 0, 0, 1);
  return ziel;
}

/** Würfel-Wurf: fällt, rollt um wechselnde Achsen, bremst ab, hüpft zweimal und endet mit der Zahl vorne. */
function rollDice3d(zahl, dauer, ruhig, fertig) {
  const ziel = restDice3d(zahl);
  ziel.el.classList.remove("ziel");
  const stop = () => { cancelAnimationFrame(dice3d.raf); dice3d.raf = 0; };
  stop();
  const ende = () => { stop(); setDicePose(ziel.ruhe, 0, 0, 0, 1); ziel.el.classList.add("ziel"); fertig(); };
  if (ruhig) { ende(); return; }
  const vorz = () => (Math.random() < 0.5 ? -1 : 1);
  const w = [0, 1, 2].map((i) => (2.6 + Math.random() * 1.6 - i * 0.4) * 2 * Math.PI * vorz());
  const h = dice3d.flug.offsetHeight || 1;
  const start = performance.now();
  const hoch = (u, max) => max * 4 * u * (1 - u);
  const bild = (jetzt) => {
    const t = Math.min(1, (jetzt - start) / dauer);
    const s = (1 - t) ** 2.2;
    const r = matMul(matMul(matMul(matRot(2, w[2] * s), matRot(1, w[1] * s)), matRot(0, w[0] * s)), ziel.ruhe);
    let y = 0, z = 0;
    if (t < 0.42) { const u = t / 0.42; y = 1.3 * h * (1 - u * u); z = -350 * (1 - u * u); }
    else if (t < 0.72) y = hoch((t - 0.42) / 0.3, 0.32 * h);
    else if (t < 0.88) y = hoch((t - 0.72) / 0.16, 0.08 * h);
    const x = -0.7 * h * (1 - Math.min(1, t / 0.88)) ** 2;
    setDicePose(r, x, y, z, Math.min(1, t / 0.08));
    if (t < 1) dice3d.raf = requestAnimationFrame(bild);
  };
  dice3d.raf = requestAnimationFrame(bild);
  diceTimer = setTimeout(ende, dauer);
}
// --- Ende W20 3D ---

/** Zeigt die Würfelprobe: erst wartet sie auf den Würfler (Tippen), dann rollt der W20 und bremst ab. */
function showDice(probe) {
  const isHost = lastState && lastState.host === myId;
  const mine = probe.wer_id === myId;
  const box = $("dice");
  const d20 = $("dice-d20");
  if (shownProbe !== probe.id) {
    shownProbe = probe.id;
    stopNarration();
    clearInterval(diceTimer);
    clearTimeout(diceTimer);
    clearTimeout(stepTimer);
    box.hidden = false;
    $("dice-weiter").hidden = true;
    $("dice-rechnung").textContent = "";
    $("dice-urteil").textContent = "";
    $("dice-urteil").className = "";
    d20.className = "d20";
    d20.setAttribute("aria-label", "W20");
    cancelAnimationFrame(dice3d.raf);
    restDice3d(20, "?");
    const bonus = probe.bonus_von ? ` · Bonus durch den ${probe.bonus_von}` : "";
    $("dice-kopf").textContent =
      `${probe.wer} würfelt auf ${PROBEN_NAMEN[probe.art] || probe.art} – Ziel ${probe.dc}${bonus}`;
  }
  $("dice-wurf").hidden = !(probe.status === "wartet" && mine);
  $("dice-wartet").hidden = !(probe.status === "wartet" && !mine);
  $("dice-wartet").textContent = `${probe.wer} würfelt gleich...`;
  if (probe.status !== "gewuerfelt" || animatedProbe === probe.id) return;
  animatedProbe = probe.id;
  $("dice-wurf").hidden = true;
  $("dice-wartet").hidden = true;
  void d20.offsetWidth;
  d20.classList.add("rollt");
  const ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  rollDice3d(probe.wurf, ruhig ? 0 : probe.dauer, ruhig, () => {
    d20.classList.remove("rollt");
    d20.classList.add(`ergebnis-${probe.ergebnis}`);
    if (probe.kritisch === "erfolg") d20.classList.add("erfolg-krit");
    if (probe.kritisch === "patzer") d20.classList.add("patzer");
    d20.setAttribute("aria-label", `W20: ${probe.wurf}`);
    const bonus = probe.bonus ? ` ${probe.bonus > 0 ? "+" : "−"} ${Math.abs(probe.bonus)}` : "";
    $("dice-rechnung").textContent = `${probe.wurf}${bonus} = ${probe.summe}`;
    $("dice-urteil").textContent = URTEILE[probe.ergebnis];
    $("dice-urteil").className = probe.ergebnis;
    $("dice-weiter").hidden = !isHost;
    if (isHost) stepTimer = setTimeout(() => confirmProbe(probe.id), 3500);
  });
}

/** Der Host bestätigt die Probe, danach wechselt die Szene für alle. */
function confirmProbe(id) {
  clearTimeout(stepTimer);
  socket.send(JSON.stringify({ type: "probe_weiter", id }));
}

/** Baut die Abstimmungs-Buttons; ohne eigene Wahl sieht niemand die Stimmen der anderen. */
/** Versteckt die Optionen und leert sie, damit nie Buttons einer früheren Szene stehen bleiben. */
function hideOptions() {
  const box = $("scene-options");
  box.replaceChildren();
  box.hidden = true;
}

/** Baut die Abstimmungs-Buttons; ohne eigene Wahl sieht niemand die Stimmen der anderen. */
function renderOptions(state, data, key) {
  const box = $("scene-options");
  // Welche Optionen sichtbar sind, entscheidet der Server (Merkpunkte und Klassen der Gruppe)
  const options = (data.optionen || []).filter((o) => state.optionen.includes(o.id));
  if (!options.length) { hideOptions(); return; }
  if (myVote && myVote.key !== key) myVote = null;
  const voted = state.voted.includes(myId) || (myVote && myVote.key === key);
  const waiting = state.players.filter((p) => p.online && p.id !== myId && !state.voted.includes(p.id)).length;
  const info = document.createElement("p");
  info.className = "wartet";
  if (voted) {
    // Wahl getroffen: Buttons verschwinden, nur der Wartehinweis bleibt
    const gewaehlt = options.find((o) => myVote && o.id === myVote.id);
    info.textContent = (gewaehlt ? `Deine Wahl: ${gewaehlt.text}. ` : "Deine Wahl steht. ")
      + (waiting > 0 ? `Warte auf ${waiting} weitere Stimme(n)...` : "");
    box.replaceChildren(info);
    box.hidden = false;
    return;
  }
  const buttons = options.map((o) => {
    const btn = document.createElement("button");
    btn.textContent = o.text;
    if (o.folge) {
      const small = document.createElement("small");
      small.textContent = o.folge;
      btn.appendChild(small);
    }
    btn.onclick = () => {
      myVote = { key, id: o.id };
      socket.send(JSON.stringify({ type: "vote", option: o.id }));
      renderOptions(lastState, data, key);
    };
    return btn;
  });
  info.textContent = "Sprecht euch ab und wählt.";
  box.replaceChildren(...buttons, info);
  box.hidden = false;
}

/** Zeigt die Szene; nur der Host blättert, der Erzähler schaltet automatisch weiter. */
async function renderScene(state) {
  const data = await loadScene(state.scene);
  if (!data) return;
  const el = $("scene");
  el.hidden = false;
  if (data.fehlt) {
    // Szene noch nicht geschrieben: Ende der Geschichte (vorerst)
    stopNarration();
    $("scene-title").textContent = "";
    $("scene-text").textContent = "Fortsetzung folgt...";
    $("scene-options").hidden = true;
    $("scene-next").hidden = true;
    return;
  }
  const total = data.absaetze.length;
  const isHost = state.host === myId;
  const hasOptions = (data.optionen || []).length > 0;
  $("scene-title").textContent = data.titel;
  $("sound").textContent = soundOn ? "Ton an" : "Ton aus";
  const key = `${state.scene}:${state.step}`;
  const voting = state.step >= total && hasOptions;
  if (voting) renderOptions(state, data, key); else hideOptions();
  if (key === shownKey) return;
  shownKey = key;
  stopNarration();
  const text = $("scene-text");
  const atEnd = state.step >= total;
  const para = data.absaetze[Math.min(state.step, total - 1)];
  // Bild pro Absatz möglich ("bild" im Absatz); fehlt es, gilt das Szenenbild, sonst das Tor-Bild
  const bild = para.bild || data.bild;
  el.style.backgroundImage = `url("/static/img/szenen/${bild}.jpg"), url("/static/img/szenen/einleitung.jpg")`;
  const shown = voting ? (data.gruppenhinweis || para.text) : atEnd ? "Fortsetzung folgt..." : para.text;
  text.classList.add("aus");
  setTimeout(() => {
    text.textContent = shown;
    text.classList.remove("aus");
  }, 250);
  const last = state.step === total - 1;
  const advance = !atEnd && (!last || hasOptions);
  $("scene-next").textContent = "Weiter";
  $("scene-next").hidden = !isHost || !advance;
  if (atEnd) return;
  const next = () => {
    if (isHost && advance) socket.send(JSON.stringify({ type: "advance", step: state.step }));
  };
  if (soundOn) narrate(para, next);
  else if (isHost && advance) stepTimer = setTimeout(next, Math.max(6000, para.text.length * 70));
}

let devData = null;     // Szenenliste und Merkpunkte vom Server (nur Dev)

/** Baut Szenenliste (nach Kapitel gruppiert) und Merkpunkt-Checkboxen einmalig auf. */
function buildDevBox(data) {
  const box = $("dev-scenes");
  box.replaceChildren();
  for (const g of data.gruppen) {
    const h = document.createElement("h3");
    h.textContent = g.name;
    const grid = document.createElement("div");
    grid.className = "dev-scenes-grid";
    for (const s of g.szenen) {
      const btn = document.createElement("button");
      btn.className = "dev-scene";
      btn.textContent = `${s.nr}. ${s.titel}`;
      const id = document.createElement("small");
      id.textContent = s.id;
      btn.appendChild(id);
      btn.onclick = () => {
        const flags = [...document.querySelectorAll("#dev-flag-list input:checked")].map((i) => i.value);
        socket.send(JSON.stringify({ type: "dev_scene", scene: s.id, flags }));
      };
      grid.append(btn);
    }
    box.append(h, grid);
  }
  $("dev-flag-list").replaceChildren(...data.flags.map((f) => {
    const label = document.createElement("label");
    label.className = "dev-flag";
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.value = f;
    label.append(cb, document.createTextNode(f));
    return label;
  }));
}

/** Lädt die Dev-Daten einmal und baut die Szenenliste. */
async function loadDevData() {
  if (devData) return;
  try {
    const res = await fetch("/api/dev/szenen");
    if (!res.ok) throw new Error();
    devData = await res.json();
    buildDevBox(devData);
  } catch {
    show("Verbindung unterbrochen, bitte erneut versuchen.");
  }
}

/** Zeigt den Button "Szenen testen" im Menü, wenn der Server den Szenentest erlaubt. */
async function initDevButton() {
  if (!DEV_SZENEN) return;
  try {
    const res = await fetch("/api/dev/szenen");
    if (!res.ok) return;
    devData = await res.json();
    buildDevBox(devData);
    $("go-dev").hidden = false;
  } catch {
    // ohne Server-Freigabe bleibt der Button einfach weg
  }
}

function render(state) {
  if (state.probe) showDice(state.probe);
  else { $("dice").hidden = true; clearTimeout(diceTimer); cancelAnimationFrame(dice3d.raf); }
  const devHost = DEV_SZENEN && state.dev && state.host === myId;
  $("dev-list").hidden = !devHost;
  $("dev-box").hidden = !(devHost && !state.scene);
  if (devHost) loadDevData();
  if (state.scene) {
    $("menu").hidden = $("start").hidden = $("klasse").hidden = $("lobby").hidden = true;
    $("back-top").hidden = false;
    $("message").textContent = "";
    renderScene(state);
    return;
  }
  $("scene").hidden = true;
  shownKey = null;
  $("menu").hidden = true;
  $("back-top").hidden = false;
  $("start").hidden = true;
  const picking = !myClass || changingClass;
  $("klasse").hidden = !picking;
  if (!picking) closeDetail();
  $("dev-box").hidden = !devHost || picking;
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
  $("begin").hidden = state.host !== myId || state.started || (DEV_SZENEN && state.dev);
  show(DEV_SZENEN && state.dev ? `Szenentest · ${state.players.length} von ${state.max} Spielern` : state.started ? "Das Spiel beginnt..." : `${state.players.length} von ${state.max} Spielern`);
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
$("create").onclick = () => createRoom();
$("go-dev").onclick = () => { $("name").value = "Entwickler"; createRoom(true); };
$("dev-list").onclick = () => socket.send(JSON.stringify({ type: "dev_liste" }));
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
$("scene-next").onclick = () => {
  stopNarration();
  socket.send(JSON.stringify({ type: "advance", step: lastState.step }));
};
$("sound").onclick = () => {
  soundOn = !soundOn;
  localStorage.setItem("sound", soundOn ? "an" : "aus");
  if (!soundOn) stopNarration();
  shownKey = null;
  if (lastState) renderScene(lastState);
};
$("dice-wurf").onclick = () => socket.send(JSON.stringify({ type: "wuerfeln", id: shownProbe }));
$("dice-d20").onclick = () => { if (!$("dice-wurf").hidden) $("dice-wurf").click(); };
$("dice-weiter").onclick = () => confirmProbe(shownProbe);
$("begin").onclick = () => socket.send(JSON.stringify({ type: "start" }));

restore();
initDevButton();

if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
