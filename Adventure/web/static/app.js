// Spieler-Client (PC oder Handy): Raum erstellen/beitreten, Lobby, automatisches Wiederverbinden.
// Entwickler-Szenentest: ob Button und Szenenliste erscheinen, bestimmt der Server (SCHATTENMOND_DEV in web/app.py).
let DEV_SZENEN = false; // kommt vom Server (/api/config), nicht mehr fest im Code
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
let ergebnisProbe = 0;   // ID der Probe, deren Ergebnis gerade auf "Weiter" wartet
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
function closePanel() { panelArt = null; gewaehlterSlot = null; $("panel").hidden = true; }
function openPanel(art) {
  if (!lastStatus || !lastState || !lastState.scene) return;
  if (panelArt === art) { closePanel(); return; }
  panelArt = art;
  renderPanel();
}
let gewaehlterSlot = null; // Platz des angetippten Items im Inventar
/** Symbol je Item-Art (Slot-Kachel). */
const ITEM_SYMBOL = { trank: "🧪", werkzeug: "🔧" };
/** Baut einen Balken (Leben oder Ressource) für das Charakterfenster. */
function charBalken(klasse, label, wert, max) {
  const bar = document.createElement("div");
  bar.className = `bar char-bar ${klasse}`;
  const fill = document.createElement("span");
  fill.style.width = `${max ? Math.max(0, Math.min(100, (wert / max) * 100)) : 0}%`;
  const txt = document.createElement("b");
  txt.textContent = `${label} ${wert}/${max}`;
  bar.append(fill, txt);
  return bar;
}
/** Zeichnet das Charakterfenster: Klassenkarte links, Leben, Ressource und Statuseffekte rechts. */
function renderCharakter(box, s) {
  const wrap = document.createElement("div");
  wrap.className = "char-layout";
  const c = classList.find((k) => k.name === myClass);
  if (c) {
    const img = document.createElement("img");
    img.src = c.karte || c.icon; img.alt = c.name; img.className = "panel-karte";
    wrap.append(img);
  }
  const werte = document.createElement("div");
  werte.className = "char-werte";
  werte.append(charBalken("leben", "Leben", s.leben, s.leben_max),
               charBalken("res", s.ressource_name, s.ressource, s.ressource_max));
  const kopf = document.createElement("h3");
  kopf.textContent = "Statuseffekte";
  werte.append(kopf);
  if (s.makel) {
    const m = document.createElement("div");
    m.className = `effekt ${s.makel.stufe}`;
    const n = document.createElement("strong");
    n.textContent = s.makel.name;
    const t = document.createElement("span");
    t.textContent = s.makel.text;
    m.append(n, t);
    werte.append(m);
  } else {
    const leer = document.createElement("p");
    leer.className = "effekt-leer";
    leer.textContent = "Keine Effekte";
    werte.append(leer);
  }
  wrap.append(werte);
  box.append(wrap);
}
/** Zeichnet das Inventar: feste Slots als Kacheln, unter dem angetippten Item Beschreibung und Aktionen. */
function renderInventar(box, s) {
  if (gewaehlterSlot !== null && !s.inventar[gewaehlterSlot]) gewaehlterSlot = null;
  const raster = document.createElement("div");
  raster.className = "slots";
  for (let i = 0; i < s.plaetze; i++) {
    const item = s.inventar[i];
    const kachel = document.createElement("button");
    kachel.className = "slot-kachel" + (item ? "" : " leer") + (i === gewaehlterSlot ? " gewaehlt" : "");
    if (!item) {
      kachel.disabled = true;
      kachel.setAttribute("aria-label", "Leerer Platz");
    } else {
      const sym = document.createElement("span");
      sym.className = "slot-symbol";
      sym.textContent = ITEM_SYMBOL[item.art] || "📦";
      const name = document.createElement("span");
      name.className = "slot-name";
      name.textContent = item.name;
      kachel.append(sym, name);
      kachel.onclick = () => { gewaehlterSlot = gewaehlterSlot === i ? null : i; renderPanel(); };
    }
    raster.append(kachel);
  }
  box.append(raster);
  const item = gewaehlterSlot !== null ? s.inventar[gewaehlterSlot] : null;
  const info = document.createElement("div");
  info.className = "slot-info";
  if (!item) {
    info.textContent = s.inventar.length ? "Tippe auf einen Gegenstand." : "Dein Beutel ist leer.";
    box.append(info);
    return;
  }
  const t = document.createElement("p");
  t.textContent = item.text;
  info.append(t);
  const sel = document.createElement("select");
  sel.setAttribute("aria-label", "Wer");
  for (const pl of lastState.players) {
    const o = document.createElement("option");
    o.value = pl.id; o.textContent = pl.id === myId ? "mich" : pl.name;
    sel.append(o);
  }
  sel.value = myId;
  info.append(sel);
  const act = (kind, label) => {
    const b = document.createElement("button");
    b.textContent = label;
    b.onclick = () => { socket.send(JSON.stringify({ type: kind, platz: gewaehlterSlot, ziel: sel.value })); };
    info.append(b);
  };
  if (item.art === "trank") act("benutzen", "Benutzen");
  act("reichen", "Reichen");
  box.append(info);
}
function renderPanel() {
  const s = lastStatus;
  const box = $("panel-content");
  box.replaceChildren();
  $("panel-title").textContent = panelArt === "inv" ? `Inventar ${s.inventar.length}/${s.plaetze}` : (myClass || "Charakter");
  $("panel-body").classList.toggle("breit", panelArt === "char");
  if (panelArt === "char") renderCharakter(box, s);
  else renderInventar(box, s);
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
  kraft: "Kraft", bekehren: "Überzeugen", ruf: "Willenskraft",
};
const URTEILE = { success: "Erfolg", partial: "Teilerfolg", fail: "Fehlschlag" };

// --- W20 mit Three.js (Modul dice3d.js, wird erst beim ersten Wurf geladen) ---
const dice3d = { api: null, laden: null, ausfall: false };

/** Lädt dice3d.js und legt den Würfel an; liefert die Steuerung oder null, wenn WebGL/Laden scheitert. */
function holeDice() {
  if (dice3d.api) return Promise.resolve(dice3d.api);
  if (dice3d.ausfall) return Promise.resolve(null);
  if (!dice3d.laden) {
    dice3d.laden = import("/static/dice3d.js")
      .then((m) => { dice3d.api = m.createDice($("dice-canvas"), $("dice-d20")); return dice3d.api; })
      .catch(() => { dice3d.ausfall = true; return null; });
  }
  return dice3d.laden;
}

/** Wartet höchstens ms auf den 3D-Würfel; danach null, damit die Probe nie blockiert. */
function holeDiceSchnell(ms) {
  return Promise.race([holeDice(), new Promise((r) => setTimeout(() => r(null), ms))]);
}

/** Zeigt den ruhenden Würfel mit "?" (3D, sobald geladen; sonst als einfache Zahl-Anzeige). */
function diceRuhe() {
  const d20 = $("dice-d20");
  const zeige = (api) => {
    d20.classList.toggle("ohne-3d", !api);
    $("dice-canvas").hidden = !api;
    if (api) api.rest(20, "?"); else d20.querySelector(".d20-zahl").textContent = "?";
  };
  zeige(dice3d.api);
  if (!dice3d.api && !dice3d.ausfall) holeDice().then((api) => { if (api && !$("dice").hidden && animatedProbe !== shownProbe) zeige(api); });
}

/** Schließt die Würfel-Animation (Schleife stoppen). */
function diceStop() {
  if (dice3d.api) dice3d.api.stop();
}
// --- Ende W20 ---

/** Zeigt die Würfelprobe: erst wartet sie auf den Würfler (Tippen), dann rollt der W20 und bremst ab. */
function showDice(probe) {
  if (probe.modus === "alle") { showDiceAlle(probe); return; }
  const isHost = lastState && lastState.host === myId;
  const mine = probe.wer_id === myId;
  const box = $("dice");
  const d20 = $("dice-d20");
  $("dice-alle").hidden = true;
  d20.hidden = false;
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
    diceStop();
    diceRuhe();
    const bonus = probe.bonus_von ? ` · Bonus durch den ${probe.bonus_von}`
      : probe.werkzeug ? ` · Bonus durch ${probe.werkzeug}` : "";
    $("dice-kopf").textContent =
      `${probe.wer} würfelt auf ${PROBEN_NAMEN[probe.art] || probe.art} – Ziel ${probe.dc}${bonus}`;
  }
  $("dice-wurf").hidden = !(probe.status === "wartet" && mine);
  $("dice-wartet").hidden = !(probe.status === "wartet" && !mine);
  $("dice-wartet").textContent = `${probe.wer} würfelt gleich...`;
  if (ergebnisProbe === probe.id) weiterHinweis(isHost, probe.id);
  if (probe.status !== "gewuerfelt" || animatedProbe === probe.id) return;
  animatedProbe = probe.id;
  $("dice-wurf").hidden = true;
  $("dice-wartet").hidden = true;
  d20.classList.add("rollt");
  const ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const id = probe.id;
  holeDiceSchnell(2500).then((api) => {
    if (shownProbe !== id) return;
    const fertig = () => {
      clearTimeout(diceTimer);
      d20.classList.remove("rollt");
      d20.classList.add(`ergebnis-${probe.ergebnis}`);
      if (probe.kritisch === "erfolg") d20.classList.add("erfolg-krit");
      if (probe.kritisch === "patzer") d20.classList.add("patzer");
      d20.setAttribute("aria-label", `W20: ${probe.wurf}`);
      if (api) api.glow(probe.kritisch === "erfolg" ? "krit" : probe.kritisch === "patzer" ? "patzer" : probe.ergebnis, ruhig);
      const bonus = probe.bonus ? ` ${probe.bonus > 0 ? "+" : "−"} ${Math.abs(probe.bonus)}` : "";
      $("dice-rechnung").textContent = `${probe.wurf}${bonus} = ${probe.summe}`;
      $("dice-urteil").textContent = URTEILE[probe.ergebnis];
      $("dice-urteil").className = probe.ergebnis;
      $("dice-weiter").hidden = !isHost;
      weiterHinweis(isHost, probe.id);
    };
    d20.classList.toggle("ohne-3d", !api);
    $("dice-canvas").hidden = !api;
    if (api) {
      api.roll(probe.wurf, ruhig ? 0 : probe.dauer, ruhig, fertig);
      diceTimer = setTimeout(() => api.finish(), probe.dauer + 400);
    } else {
      d20.querySelector(".d20-zahl").textContent = probe.wurf;
      diceTimer = setTimeout(fertig, ruhig ? 0 : Math.min(probe.dauer, 900));
    }
  });
}

/** Probe "Gefahr für alle": jeder würfelt selbst, bestanden ist sie, wenn mindestens die Hälfte Erfolg hat. */
function showDiceAlle(probe) {
  const isHost = lastState && lastState.host === myId;
  const box = $("dice");
  if (shownProbe !== probe.id) {
    shownProbe = probe.id;
    stopNarration();
    clearTimeout(diceTimer);
    clearTimeout(stepTimer);
    diceStop();
    box.hidden = false;
    $("dice-d20").hidden = true;
    $("dice-canvas").hidden = true;
    $("dice-rechnung").textContent = "";
    $("dice-urteil").textContent = "";
    $("dice-urteil").className = "";
    $("dice-weiter").hidden = true;
  }
  $("dice-kopf").textContent = `Alle würfeln auf ${PROBEN_NAMEN[probe.art] || probe.art} – Ziel ${probe.dc}`;
  const liste = $("dice-alle");
  liste.hidden = false;
  liste.replaceChildren(...probe.wuerfe.map((e) => {
    const li = document.createElement("li");
    li.className = e.status === "gewuerfelt" ? e.ergebnis : "";
    const name = document.createElement("span");
    name.textContent = e.name;
    const wert = document.createElement("span");
    if (e.status === "gewuerfelt") {
      const bonus = e.bonus ? ` ${e.bonus > 0 ? "+" : "−"} ${Math.abs(e.bonus)}` : "";
      wert.textContent = `${e.wurf}${bonus} = ${e.summe} · ${URTEILE[e.ergebnis]}`;
    } else {
      wert.textContent = "würfelt gleich...";
    }
    li.append(name, wert);
    return li;
  }));
  const ichOffen = probe.wuerfe.some((e) => e.id === myId && e.status === "wartet");
  $("dice-wurf").hidden = !(probe.status === "wartet" && ichOffen);
  $("dice-wartet").hidden = !(probe.status === "wartet" && !ichOffen);
  $("dice-wartet").textContent = "Warte auf die anderen...";
  if (ergebnisProbe === probe.id) weiterHinweis(isHost, probe.id);
  if (probe.status !== "gewuerfelt" || animatedProbe === probe.id) return;
  animatedProbe = probe.id;
  $("dice-wurf").hidden = true;
  $("dice-wartet").hidden = true;
  $("dice-rechnung").textContent = `${probe.erfolge} von ${probe.wuerfe.length} bestanden, nötig sind ${probe.noetig}`;
  $("dice-urteil").textContent = URTEILE[probe.ergebnis];
  $("dice-urteil").className = probe.ergebnis;
  $("dice-weiter").hidden = !isHost;
  weiterHinweis(isHost, probe.id);
}

/** Nach dem Ergebnis bleibt das Fenster stehen, bis der Host auf "Weiter" tippt; die anderen sehen einen Hinweis. */
function weiterHinweis(isHost, id) {
  ergebnisProbe = id;
  const hinweis = $("dice-wartet");
  hinweis.hidden = isHost;
  if (!isHost) hinweis.textContent = "Der Host geht gleich weiter...";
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

const PROBEN_STUFEN = ["trivial", "leicht", "normal", "schwer", "sehr_schwer", "extrem", "aussichtslos"];

/** True, wenn die Probe hinter der Option (nach Absenken durch Merkpunkte) sehr schwer oder schlimmer ist. */
function istRiskant(option, flags) {
  const probe = option.probe;
  if (!probe || !PROBEN_STUFEN.includes(probe.schwierigkeit)) return false;
  const schritte = (probe.senkt_bei || []).filter((f) => flags.includes(f)).length;
  const stufe = Math.max(PROBEN_STUFEN.indexOf("leicht"), PROBEN_STUFEN.indexOf(probe.schwierigkeit) - schritte);
  return stufe >= PROBEN_STUFEN.indexOf("sehr_schwer");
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
    if (istRiskant(o, state.flags || [])) {
      const label = document.createElement("span");
      label.className = "riskant";
      label.textContent = "Riskant";
      btn.prepend(label);
    }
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
    $("scene-skip").hidden = true;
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
  // Überspringen: nur der Host, nur in Szenen mit Wahl und solange noch mehr als der letzte Absatz vor uns liegt
  $("scene-skip").hidden = !isHost || !hasOptions || state.step >= total - 1;
  if (atEnd) { $("scene-skip").hidden = true; return; }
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
  try {
    const cfg = await fetch("/api/config");
    DEV_SZENEN = cfg.ok && (await cfg.json()).dev === true;
    if (!DEV_SZENEN) return;
    const res = await fetch("/api/dev/szenen");
    if (!res.ok) return;
    devData = await res.json();
    buildDevBox(devData);
    $("go-dev").hidden = false;
  } catch {
    // ohne Server-Freigabe bleibt der Button einfach weg
  }
}


// --- Kampf: verdeckte Wahl je Runde, der Server löst auf, wenn alle gewählt haben ---
let kampfAktionen = null;   // Fähigkeiten aller Klassen (vom Server)
let kampfZiel = null;       // gewählter Gegner (ID)
let kampfFreund = null;     // gewählter Verbündeter (Spieler-ID)
let kampfGewaehlt = "";     // Runde, in der ich schon gewählt habe
const ZIEL_VERBUENDETER = new Set(["heilen", "schutz", "aufhelfen", "vorteil_ziel", "abfangen", "schildwall"]);

/** Lädt die Kampffähigkeiten einmalig. */
async function ladeKampfAktionen() {
  if (kampfAktionen) return;
  try {
    const res = await fetch("/api/kampf/aktionen");
    kampfAktionen = res.ok ? await res.json() : {};
  } catch {
    kampfAktionen = null;
    toast("Verbindung unterbrochen, bitte erneut versuchen");
  }
}

/** Schickt meine Wahl für die Runde. */
function sendeKampfWahl(wahl, k) {
  kampfGewaehlt = `${k.runde}`;
  socket.send(JSON.stringify({ type: "kampf_wahl", ...wahl }));
  renderKampf(k);
}

/** Baut eine Karte (Gegner oder Gruppe) mit Lebensbalken und Hinweisen. */
function kampfKarte(name, zusatz, leben, max, klasse, gewaehlt, onClick) {
  const karte = document.createElement("div");
  karte.className = `kampf-karte ${klasse}${gewaehlt ? " gewaehlt" : ""}`;
  karte.textContent = name;
  if (zusatz) { const sm = document.createElement("small"); sm.textContent = zusatz; karte.append(sm); }
  if (max) {
    const balken = document.createElement("div");
    balken.className = "kampf-balken";
    const fuell = document.createElement("span");
    fuell.style.width = `${Math.round((leben / max) * 100)}%`;
    balken.append(fuell);
    const sm = document.createElement("small");
    sm.textContent = `${leben}/${max}`;
    karte.append(balken, sm);
  }
  if (onClick) { karte.onclick = onClick; karte.tabIndex = 0; }
  return karte;
}

/** Zeigt den Kampf: Gegner, Gruppe, Protokoll der letzten Runde und die Aktionsleiste. */
function renderKampf(k) {
  $("kampf").hidden = false;
  if (!kampfAktionen) { ladeKampfAktionen().then(() => lastState && lastState.kampf && renderKampf(lastState.kampf)); }
  const lebende = k.gegner.filter((g) => g.leben > 0);
  if (!lebende.some((g) => g.id === kampfZiel)) kampfZiel = lebende.length ? lebende[0].id : null;
  const ich = k.spieler.find((p) => p.id === myId);
  if (!k.spieler.some((p) => p.id === kampfFreund)) kampfFreund = myId;
  $("kampf-kopf").textContent = k.ende ? k.gegner_name : `${k.gegner_name} · Runde ${k.runde} von ${k.limit}`;
  $("kampf-gegner").replaceChildren(...k.gegner.map((g) => kampfKarte(
    g.name, [g.leben <= 0 ? "besiegt" : "", g.nachteil ? "unsicher" : "", g.betaeubt ? "gebunden" : "", g.markiert ? "Beute" : ""].filter(Boolean).join(" · "),
    g.leben, g.leben_max, "gegner", g.id === kampfZiel && g.leben > 0, g.leben > 0 ? () => { kampfZiel = g.id; renderKampf(k); } : null)));
  const gruppe = k.spieler.map((p) => kampfKarte(
    p.name, p.boden ? "am Boden" : (!k.ende && p.gewaehlt ? "bereit" : ""), 0, 0,
    p.boden ? "boden" : "", p.id === kampfFreund, () => { kampfFreund = p.id; renderKampf(k); }));
  if (k.schutzbefohlen) {
    const s = k.schutzbefohlen;
    gruppe.push(kampfKarte(s.name, s.leben <= 0 ? "gefallen" : "", s.leben, s.leben_max, "", false, null));
  }
  $("kampf-gruppe").replaceChildren(...gruppe);
  $("kampf-log").replaceChildren(...k.log.map((zeile) => { const p = document.createElement("p"); p.textContent = zeile; return p; }));
  $("kampf-log").scrollTop = $("kampf-log").scrollHeight;
  // Aktionsleiste
  const box = $("kampf-aktionen");
  const info = $("kampf-info");
  const istHost = lastState && lastState.host === myId;
  const gewaehlt = kampfGewaehlt === `${k.runde}` && ich && ich.gewaehlt;
  if (k.ende) {
    box.replaceChildren();
    info.textContent = istHost ? "Der Kampf ist vorbei." : "Der Kampf ist vorbei. Der Host führt euch weiter.";
  } else if (ich && ich.boden) {
    box.replaceChildren();
    info.textContent = "Du liegst am Boden. Ein Trank oder eine Heilung bringt dich zurück.";
  } else if (gewaehlt) {
    box.replaceChildren();
    const offen = k.spieler.filter((p) => !p.gewaehlt && !p.boden).length;
    info.textContent = offen > 0 ? `Gewählt. Warte auf ${offen} weitere...` : "Gewählt.";
  } else if (kampfAktionen && lastStatus) {
    const daten = kampfAktionen[myClass];
    info.textContent = "Wähle deine Aktion.";
    const knopf = (titel, kosten, text, aus, wahl) => {
      const b = document.createElement("button");
      b.textContent = kosten ? `${titel} (${kosten})` : titel;
      if (text) { const sm = document.createElement("small"); sm.textContent = text; b.append(sm); }
      b.disabled = aus;
      b.onclick = () => sendeKampfWahl(wahl, k);
      return b;
    };
    const zielFuer = (typ) => (ZIEL_VERBUENDETER.has(typ) ? kampfFreund : kampfZiel);
    const knoepfe = [];
    if (daten) {
      // Kostet der Autoangriff etwas und die Ressource reicht nicht, zeigt der Server den kostenlosen Notschlag
      const auto = daten.auto_leer && daten.auto.kosten > lastStatus.ressource ? daten.auto_leer : daten.auto;
      knoepfe.push(knopf(auto.name, auto.kosten, auto.kosten ? auto.text : (auto.text || "Kostenlos"), false, { art: "auto", ziel: zielFuer(auto.typ) }));
      daten.aktive.forEach((a, i) => knoepfe.push(knopf(
        a.name, a.kosten, a.text, a.typ === "ausserhalb" || a.kosten > lastStatus.ressource,
        { art: "aktive", index: i, ziel: zielFuer(a.typ) })));
      knoepfe.push(knopf(daten.ultimate.name, 0, daten.ultimate.text, !!lastStatus.ultimate_genutzt,
        { art: "ultimate", ziel: zielFuer(daten.ultimate.typ) }));
    }
    lastStatus.inventar.forEach((item, platz) => {
      if (item.art === "trank") knoepfe.push(knopf(item.name, 0, "Tippe vorher eine Person an", false, { art: "trank", index: platz, ziel: kampfFreund }));
    });
    box.replaceChildren(...knoepfe);
  }
  $("kampf-runde").hidden = !(istHost && !k.ende && k.spieler.some((p) => !p.gewaehlt && !p.boden) && k.spieler.some((p) => p.gewaehlt));
  $("kampf-weiter").hidden = !(istHost && k.ende);
}

$("kampf-runde").onclick = () => socket.send(JSON.stringify({ type: "kampf_runde" }));
$("kampf-weiter").onclick = () => socket.send(JSON.stringify({ type: "kampf_weiter" }));

function render(state) {
  if (state.kampf) renderKampf(state.kampf);
  else $("kampf").hidden = true;
  if (state.probe) showDice(state.probe);
  else { $("dice").hidden = true; clearTimeout(diceTimer); diceStop(); }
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
$("scene-skip").onclick = () => {
  stopNarration();
  socket.send(JSON.stringify({ type: "skip", step: lastState.step }));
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
