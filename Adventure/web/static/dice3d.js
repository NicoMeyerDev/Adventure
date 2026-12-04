// W20 mit Three.js: Obsidian-Ikosaeder mit Zahlen-Atlas, Wurf-Animation per Endquaternion und Ergebnis-Leuchten.
import * as THREE from "/static/vendor/three.module.min.js";

const RIN = 0.7947; // Inkugel-Radius des Ikosaeders bei Umkugel-Radius 1
const ZELLE = 256; // Kantenlänge einer Atlas-Zelle in Pixeln
const SPALTEN = 5;
const ZEILEN = 4;
// Gleichseitiges Dreieck in einer Zelle (Spitze oben); Zahl sitzt im Schwerpunkt
const TRI = { ax: 128, ay: 22, lx: 12, rx: 244, by: 223, zy: 158 };
const FARBEN = {
  success: { farbe: 0x6ee7a8, stark: 1 },
  partial: { farbe: 0xd4af6a, stark: 0.85 },
  fail: { farbe: 0xc8322d, stark: 0.45 },
  krit: { farbe: 0xe8b84a, stark: 1.2 },
  patzer: { farbe: 0xc8322d, stark: 0.4 },
};

/** Zeichnet eine Dreiecksfläche (Pfad) in eine Zelle mit Versatz ox/oy. */
function dreieck(ctx, ox, oy, innen = 0) {
  ctx.beginPath();
  ctx.moveTo(ox + TRI.ax, oy + TRI.ay + innen * 2);
  ctx.lineTo(ox + TRI.lx + innen * 1.732, oy + TRI.by - innen);
  ctx.lineTo(ox + TRI.rx - innen * 1.732, oy + TRI.by - innen);
  ctx.closePath();
}

/** Schreibt eine Zahl (oder Text) in Gold-Silber in die Mitte einer Zelle; 6 und 9 werden unterstrichen. */
function zahlZeichnen(ctx, ox, oy, text, hell = 1, halo = 0) {
  const groesse = String(text).length > 1 ? 88 : 104;
  ctx.font = `bold ${groesse}px Georgia, "Times New Roman", serif`;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  const y = oy + TRI.zy;
  const g = ctx.createLinearGradient(0, y - groesse / 2, 0, y + groesse / 2);
  g.addColorStop(0, hell === 1 ? "#fff3cf" : "#ffffff");
  g.addColorStop(1, hell === 1 ? "#d3b06a" : "#ffffff");
  if (halo) { ctx.shadowColor = "rgba(255, 190, 100, .9)"; ctx.shadowBlur = halo; }
  ctx.fillStyle = g;
  ctx.fillText(String(text), ox + 128, y);
  ctx.shadowBlur = 0;
  if (text === 6 || text === 9) ctx.fillRect(ox + 128 - groesse * 0.3, y + groesse * 0.42, groesse * 0.6, 7);
}

/** Baut den Zahlen-Atlas: Farbtextur (Obsidian) und Emissiv-Textur (leuchtende Zahlen), je 20 Zellen. */
function atlasBauen(zahlen) {
  const farbe = document.createElement("canvas");
  const leucht = document.createElement("canvas");
  farbe.width = leucht.width = ZELLE * SPALTEN;
  farbe.height = leucht.height = ZELLE * ZEILEN;
  const c = farbe.getContext("2d");
  const e = leucht.getContext("2d");
  e.fillStyle = "#000";
  e.fillRect(0, 0, farbe.width, farbe.height);
  for (let i = 0; i < 20; i++) {
    const ox = (i % SPALTEN) * ZELLE;
    const oy = Math.floor(i / SPALTEN) * ZELLE;
    const g = c.createRadialGradient(ox + 128, oy + 150, 10, ox + 128, oy + 150, 150);
    g.addColorStop(0, "#3a3052");
    g.addColorStop(1, "#1a1428");
    c.fillStyle = g;
    c.fillRect(ox, oy, ZELLE, ZELLE);
    for (let n = 0; n < 160; n++) { // feine Körnung wie polierter Stein
      c.fillStyle = `rgba(${150 + Math.random() * 80},${140 + Math.random() * 80},255,${Math.random() * 0.07})`;
      c.fillRect(ox + Math.random() * ZELLE, oy + Math.random() * ZELLE, 2, 2);
    }
    dreieck(c, ox, oy, 12); // feine Gravurlinie entlang der Kante
    c.strokeStyle = "rgba(190, 180, 230, .22)";
    c.lineWidth = 3;
    c.stroke();
    zahlZeichnen(c, ox, oy, zahlen[i], 1);
    zahlZeichnen(e, ox, oy, zahlen[i], 1, 14);
  }
  const mk = (cv) => {
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    return t;
  };
  return { map: mk(farbe), emissiveMap: mk(leucht) };
}

/** Legt einen kleinen Umgebungsraum (dunkel, warme und kalte Leuchtflächen) als Reflexions-Quelle an. */
function umgebung(renderer) {
  const szene = new THREE.Scene();
  szene.add(new THREE.Mesh(new THREE.SphereGeometry(20, 24, 12), new THREE.MeshBasicMaterial({ color: 0x0a0814, side: THREE.BackSide })));
  const flaeche = (r, g, b, x, y, z, w, h) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
    m.material.color.setRGB(r, g, b);
    m.position.set(x, y, z);
    m.lookAt(0, 0, 0);
    szene.add(m);
  };
  flaeche(7, 3.2, 1.2, -9, 7, 4, 8, 5);
  flaeche(0.7, 1.4, 4, 9, 3, 6, 7, 4);
  flaeche(2.4, 2.2, 3, 0, 12, 0, 10, 10);
  flaeche(1.2, 0.7, 3, 0, 4, -10, 10, 4);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const tex = pmrem.fromScene(szene, 0.03).texture;
  pmrem.dispose();
  return tex;
}

/** Legt den Würfel an (Renderer, Szene, Licht, Körper) und gibt die Steuerung zurück; wirft bei fehlendem WebGL. */
export function createDice(canvas, platz) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
  renderer.setClearColor(0x000000, 0);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const szene = new THREE.Scene();
  const kamera = new THREE.PerspectiveCamera(30, 1, 0.1, 80);
  const blick = new THREE.Vector3(0, 0.35, 0);
  const richtung = new THREE.Vector3(0, 1.7, 1).normalize();

  // Geometrie: 20 Flächen, nicht indiziert; Normalen/Zahlen/UVs je Fläche
  const roh = new THREE.IcosahedronGeometry(1, 0);
  const geo = roh.index ? roh.toNonIndexed() : roh;
  const pos = geo.attributes.position;
  const flaechen = [];
  for (let i = 0; i < 20; i++) {
    const v = [0, 1, 2].map((k) => new THREE.Vector3().fromBufferAttribute(pos, i * 3 + k));
    const mitte = v[0].clone().add(v[1]).add(v[2]).divideScalar(3);
    const n = new THREE.Vector3().subVectors(v[1], v[0]).cross(new THREE.Vector3().subVectors(v[2], v[0]));
    if (n.dot(mitte) < 0) { // Windung nach außen erzwingen
      const t = v[1]; v[1] = v[2]; v[2] = t;
      v.forEach((p, k) => pos.setXYZ(i * 3 + k, p.x, p.y, p.z));
      n.negate();
    }
    flaechen.push({ i, v, mitte, n: n.normalize(), zahl: 0 });
  }
  let naechste = 1;
  for (const f of flaechen) {
    if (f.zahl) continue;
    const gegen = flaechen.find((g) => g.n.dot(f.n) < -0.99);
    f.zahl = naechste;
    gegen.zahl = 21 - naechste;
    naechste++;
  }
  const zahlen = flaechen.map((f) => f.zahl);
  const uv = new Float32Array(60 * 2);
  const BW = ZELLE * SPALTEN;
  const BH = ZELLE * ZEILEN;
  flaechen.forEach((f) => {
    const ox = (f.i % SPALTEN) * ZELLE;
    const oy = Math.floor(f.i / SPALTEN) * ZELLE;
    [[TRI.ax, TRI.ay], [TRI.lx, TRI.by], [TRI.rx, TRI.by]].forEach(([x, y], k) => {
      uv[(f.i * 3 + k) * 2] = (ox + x) / BW;
      uv[(f.i * 3 + k) * 2 + 1] = 1 - (oy + y) / BH;
    });
    // Ruhelage: Fläche oben, Zahl aufrecht zur Kamera (Spitze zeigt von der Kamera weg)
    const hoch = f.v[0].clone().sub(f.mitte).normalize();
    const rechts = new THREE.Vector3().crossVectors(hoch, f.n);
    const lokal = new THREE.Matrix4().makeBasis(rechts, hoch, f.n);
    const welt = new THREE.Matrix4().makeBasis(new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 0, -1), new THREE.Vector3(0, 1, 0));
    f.ruhe = new THREE.Quaternion().setFromRotationMatrix(welt.multiply(lokal.transpose()));
  });
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  geo.computeVertexNormals();

  const atlas = atlasBauen(zahlen);
  const material = new THREE.MeshStandardMaterial({
    map: atlas.map, emissiveMap: atlas.emissiveMap, emissive: 0xffffff, emissiveIntensity: 0.95,
    metalness: 0.5, roughness: 0.34, flatShading: true, envMap: umgebung(renderer), envMapIntensity: 0.9,
    polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
  });
  const koerper = new THREE.Mesh(geo, material);
  koerper.castShadow = true;
  const kanten = new THREE.LineSegments(new THREE.EdgesGeometry(roh, 5), new THREE.LineBasicMaterial({ color: 0xd2d6ea }));
  const wuerfel = new THREE.Group();
  wuerfel.add(koerper, kanten);
  szene.add(wuerfel);

  // Overlay für "?" vor dem Wurf und Ergebnis-Leuchten der Zielfläche
  const labelCv = document.createElement("canvas");
  labelCv.width = labelCv.height = ZELLE;
  const labelTex = new THREE.CanvasTexture(labelCv);
  labelTex.colorSpace = THREE.SRGBColorSpace;
  const overlayGeo = new THREE.BufferGeometry();
  overlayGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(9), 3));
  overlayGeo.setAttribute("uv", new THREE.BufferAttribute(new Float32Array([
    TRI.ax / ZELLE, 1 - TRI.ay / ZELLE, TRI.lx / ZELLE, 1 - TRI.by / ZELLE, TRI.rx / ZELLE, 1 - TRI.by / ZELLE]), 2));
  const overlay = new THREE.Mesh(overlayGeo, new THREE.MeshBasicMaterial({ map: labelTex, transparent: true, depthWrite: false, toneMapped: false }));
  overlay.visible = false;
  wuerfel.add(overlay);

  // Boden nur für den Schatten, Lichter
  const boden = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: 0.55 }));
  boden.rotation.x = -Math.PI / 2;
  boden.receiveShadow = true;
  szene.add(boden);
  szene.add(new THREE.HemisphereLight(0x8a96d8, 0x1d1530, 1.1));
  const warm = new THREE.DirectionalLight(0xff9650, 4.2);
  warm.position.set(-4.5, 6.5, 2.5);
  warm.castShadow = true;
  warm.shadow.mapSize.set(2048, 2048);
  Object.assign(warm.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 });
  warm.shadow.radius = 8;
  warm.shadow.bias = -0.0004;
  szene.add(warm);
  const kalt = new THREE.DirectionalLight(0x5d8cff, 2.2);
  kalt.position.set(5, 3, 4);
  szene.add(kalt);
  const rim = new THREE.DirectionalLight(0x9b7bff, 1.2);
  rim.position.set(1, 2.5, -6);
  szene.add(rim);
  const glut = new THREE.PointLight(0xffffff, 0, 6, 2);
  szene.add(glut);

  const ecken = [];
  { const s = new Set(); for (let k = 0; k < 60; k++) { const p = new THREE.Vector3().fromBufferAttribute(pos, k); const id = p.toArray().map((x) => x.toFixed(3)).join(); if (!s.has(id)) { s.add(id); ecken.push(p); } } }

  const st = { raf: 0, ziel: flaechen[0], q: new THREE.Quaternion(), pos: new THREE.Vector3(), skala: 1, glow: null, fertig: null, w: 0, h: 0 };
  const tmp = new THREE.Vector3();

  /** Passt Canvas, Kamera und Bildausschnitt an Overlay und Platzhalter an (Würfel steht über dem Platzhalter). */
  function layout() {
    const box = canvas.getBoundingClientRect();
    const pb = platz.getBoundingClientRect();
    const W = Math.max(1, Math.round(box.width));
    const H = Math.max(1, Math.round(box.height));
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(W, H, false);
    const WUERFEL_GROESSE = 0.7; // Anteil der Platzhaltergröße, kleiner = kleinerer Würfel
    const pixelProEinheit = Math.max(40, Math.min(pb.height * 0.82, pb.width * 0.5) * WUERFEL_GROESSE) / 2.1;
    const sichtH = H / pixelProEinheit;
    const dist = sichtH / (2 * Math.tan((kamera.fov * Math.PI) / 360));
    kamera.aspect = W / H;
    kamera.position.copy(blick).addScaledVector(richtung, dist);
    kamera.lookAt(blick);
    const cx = pb.left - box.left + pb.width / 2;
    const cy = pb.top - box.top + pb.height / 2;
    kamera.setViewOffset(W, H, W / 2 - cx, H / 2 - cy, W, H);
    kamera.updateProjectionMatrix();
    st.w = W; st.h = H;
  }

  /** Setzt Würfellage; die tiefste Ecke berührt höchstens den Boden (Höhe h über dem Boden). */
  function pose(q, x, h, z, skala = 1) {
    wuerfel.quaternion.copy(q);
    let minY = Infinity;
    for (const e of ecken) minY = Math.min(minY, tmp.copy(e).applyQuaternion(q).y);
    wuerfel.scale.setScalar(skala);
    wuerfel.position.set(x, h - minY * skala, z);
  }

  /** Zeichnet die Overlay-Fläche der Zielzahl: "frage" (Fragezeichen vor dem Wurf) oder "gluehen" (additive Ergebnisfarbe). */
  function overlayEin(f, modus, text, farbe) {
    const c = labelCv.getContext("2d");
    c.clearRect(0, 0, ZELLE, ZELLE);
    if (modus === "frage") {
      c.fillStyle = "#17121f";
      c.fillRect(0, 0, ZELLE, ZELLE);
      zahlZeichnen(c, 0, 0, text, 1, 16);
      overlay.material.blending = THREE.NormalBlending;
      overlay.material.color.setRGB(1, 1, 1);
      overlay.material.opacity = 1;
    } else {
      dreieck(c, 0, 0, 0);
      c.fillStyle = "rgba(255,255,255,.22)";
      c.fill();
      zahlZeichnen(c, 0, 0, text, 2, 26);
      zahlZeichnen(c, 0, 0, text, 2, 0);
      overlay.material.blending = THREE.AdditiveBlending;
      overlay.material.color.setHex(farbe);
      overlay.material.opacity = 0;
    }
    labelTex.needsUpdate = true;
    const p = overlayGeo.attributes.position;
    f.v.forEach((v, k) => p.setXYZ(k, v.x + f.n.x * 0.006, v.y + f.n.y * 0.006, v.z + f.n.z * 0.006));
    p.needsUpdate = true;
    overlayGeo.computeBoundingSphere();
    overlay.visible = true;
  }

  const zeichne = () => renderer.render(szene, kamera);
  const stop = () => { cancelAnimationFrame(st.raf); st.raf = 0; };

  /** Zeigt den ruhenden Würfel mit der Zahl oben; mit text erscheint er (z. B. "?") statt der Zahl. */
  function rest(zahl, text) {
    stop();
    layout();
    glut.intensity = 0;
    boden.material.opacity = 0.55;
    const f = flaechen.find((x) => x.zahl === zahl) || flaechen[0];
    st.ziel = f;
    st.q.copy(f.ruhe);
    pose(st.q, 0, 0);
    if (text) overlayEin(f, "frage", text); else overlay.visible = false;
    zeichne();
  }

  /** Wurf: fällt von oben, rollt mit abnehmender Drehung, hüpft zweimal und bleibt mit der Zahl oben liegen. */
  function roll(zahl, dauer, ruhig, fertig) {
    stop();
    layout();
    const f = flaechen.find((x) => x.zahl === zahl) || flaechen[0];
    st.ziel = f;
    overlay.visible = false;
    glut.intensity = 0;
    boden.material.opacity = 0;
    let fertigGemeldet = false;
    const ende = () => {
      if (fertigGemeldet) return;
      fertigGemeldet = true;
      stop();
      boden.material.opacity = 0.55;
      pose(f.ruhe, 0, 0);
      zeichne();
      fertig();
    };
    st.fertig = ende;
    if (ruhig) { ende(); return; }
    const vorz = () => (Math.random() < 0.5 ? -1 : 1);
    const w = [0, 1, 2].map((i) => (2.7 + Math.random() * 1.5 - i * 0.45) * 2 * Math.PI * vorz());
    const e = new THREE.Euler();
    const qs = new THREE.Quaternion();
    const hoch = (u, m) => m * 4 * u * (1 - u);
    const x0 = -(3 + Math.random() * 0.8);
    const start = performance.now();
    const bild = (jetzt) => {
      const t = Math.min(1, (jetzt - start) / dauer);
      const s = (1 - t) ** 2.2;
      e.set(w[0] * s, w[1] * s, w[2] * s, "XYZ");
      qs.setFromEuler(e).multiply(f.ruhe);
      let h = 0;
      if (t < 0.4) { const u = t / 0.4; h = 6 * (1 - u * u); }
      else if (t < 0.72) h = hoch((t - 0.4) / 0.32, 1.15);
      else if (t < 0.89) h = hoch((t - 0.72) / 0.17, 0.3);
      else if (t < 0.96) h = hoch((t - 0.89) / 0.07, 0.07);
      const p = Math.min(1, t / 0.92);
      pose(qs, x0 * (1 - p) ** 2.2, h, -1.6 * (1 - p) ** 2);
      boden.material.opacity = 0.55 * Math.max(0, 1 - h / 4.5); // Schatten blendet bei großer Höhe aus
      zeichne();
      if (t < 1) st.raf = requestAnimationFrame(bild); else ende();
    };
    st.raf = requestAnimationFrame(bild);
  }

  /** Springt zur Endlage und meldet "fertig", falls der Wurf noch läuft (z. B. nach Tab-Wechsel). */
  function finish() { if (st.fertig) st.fertig(); }

  /** Ergebnis-Leuchten: Zielfläche und Zahl glühen in der Ergebnisfarbe; Nat 20 stärker mit Puls, Nat 1 gedämpft mit Wackeln. */
  function glow(art, ruhig) {
    stop();
    const cfg = FARBEN[art] || FARBEN.partial;
    overlayEin(st.ziel, "gluehen", st.ziel.zahl, cfg.farbe);
    glut.color.setHex(cfg.farbe);
    const nw = st.ziel.n.clone().applyQuaternion(st.ziel.ruhe).multiplyScalar(1.6);
    glut.position.copy(nw).add(wuerfel.position);
    const dauer = art === "krit" || art === "patzer" ? 1300 : 900;
    const start = performance.now();
    const bild = (jetzt) => {
      const u = ruhig ? 1 : Math.min(1, (jetzt - start) / dauer);
      const an = Math.min(1, u * 3);
      const puls = art === "krit" ? 1 + 0.25 * Math.sin(u * Math.PI * 3) * (1 - u) : 1;
      overlay.material.opacity = an * Math.min(1, cfg.stark) * (art === "krit" ? puls : 1);
      glut.intensity = 10 * cfg.stark * an * puls;
      let skala = 1;
      let dx = 0;
      if (!ruhig && art === "krit") skala = 1 + 0.13 * Math.sin(Math.min(1, u * 1.6) * Math.PI);
      if (!ruhig && art === "patzer") dx = Math.sin(u * 28) * 0.12 * (1 - u);
      pose(st.ziel.ruhe, dx, 0, 0, skala);
      zeichne();
      if (u < 1) st.raf = requestAnimationFrame(bild); else st.raf = 0;
    };
    st.raf = requestAnimationFrame(bild);
  }

  window.addEventListener("resize", () => { if (!canvas.hidden && canvas.offsetParent) { layout(); zeichne(); } });
  return { rest, roll, glow, finish, stop, zahlen };
}
