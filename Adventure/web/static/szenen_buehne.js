// Szenenbühne mit Three.js: Tiefen-Parallax (2,5D), Überblendung, langsamer Zoom, Nebel, Vignette,
// Glühen heller Stellen, Lichtstrahlen, Blitze, Herzschlag, Flackern bei Geister-Momenten und Partikel (Funken, Laub, Lichtstaub, Geisterschleier).
// Ohne Tiefenkarte (img/tiefe/<bild>.jpg) bleiben alle Effekte außer dem Parallax aktiv.
import * as THREE from "/static/vendor/three.module.min.js";

const VERT = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

const FRAG = `
precision highp float;
varying vec2 vUv;
uniform sampler2D uA, uB, uDA, uDB;
uniform float uMix, uTime, uZoom, uFlicker, uNebel, uWind, uFeuer, uHell, uTag, uVig, uGlimmen, uDunkel, uStrahlen, uBlitz, uPuls;
uniform vec2 uMaus;
uniform vec2 uRes;

float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float rausch(vec2 p){
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 4; i++){ s += a * rausch(p); p *= 2.0; a *= 0.5; } return s; }

vec4 szene(sampler2D bild, sampler2D tiefe, vec2 uv, out float h){
  h = texture2D(tiefe, uv).r;
  vec2 wind = vec2(sin(uTime * 0.9 + uv.y * 6.0) + 0.5 * sin(uTime * 1.7 + uv.x * 9.0), 0.4 * sin(uTime * 1.3 + uv.x * 7.0)) * 0.0 * uWind * (0.3 + h);
  vec2 versatz = uMaus * (h - 0.4) * 0.0 + wind;
  vec2 q = uv + versatz;
  h = texture2D(tiefe, q).r;
  return texture2D(bild, q);
}

void main(){
  vec2 uv = (vUv - 0.5) / uZoom + 0.5;
  float ha, hb;
  vec4 a = szene(uA, uDA, uv, ha);
  vec4 b = szene(uB, uDB, uv, hb);
  vec4 farbe = mix(a, b, uMix);
  float h = mix(ha, hb, uMix);

  // Nebel: wandernde Schwaden, vor allem im Hintergrund
  float n = fbm(uv * 3.0 + vec2(uTime * 0.05, uTime * 0.02)) * fbm(uv * 5.0 - vec2(uTime * 0.035, 0.0)) * 1.6;
  float nebel = n * (1.15 - h) * uNebel;
  farbe.rgb = mix(farbe.rgb, vec3(0.42, 0.46, 0.58), clamp(nebel, 0.0, 0.78));

  // Tageslicht: kühler, weniger Abendorange, heller; Helligkeit für Morgenszenen
  float grau = dot(farbe.rgb, vec3(0.299, 0.587, 0.114));
  vec3 tagfarbe = vec3(grau) * vec3(1.0, 1.0, 1.06) * 1.35 + 0.06;
  farbe.rgb = mix(farbe.rgb, tagfarbe, uTag);
  farbe.rgb = pow(farbe.rgb, vec3(1.0 / pow(uHell, 1.2))) * (1.0 + (uHell - 1.0) * 0.3);

  // Glühen heller Stellen (einfaches Bloom)
  float hell = dot(farbe.rgb, vec3(0.299, 0.587, 0.114));
  farbe.rgb += farbe.rgb * pow(max(hell - 0.55, 0.0), 2.0) * 0.9;

  float rund = 0.0;
  for (int i = 0; i < 4; i++){
    vec2 o = vec2(i == 0 ? 0.014 : i == 1 ? -0.014 : 0.0, i == 2 ? 0.025 : i == 3 ? -0.025 : 0.0);
    rund += dot(texture2D(uA, uv + o).rgb, vec3(0.299, 0.587, 0.114)) * (1.0 - uMix) + dot(texture2D(uB, uv + o).rgb, vec3(0.299, 0.587, 0.114)) * uMix;
  }
  float punkt = smoothstep(0.16, 0.32, hell - rund * 0.25);
  float warm = max(farbe.r - farbe.b, 0.0) * smoothstep(0.35, 0.8, hell) * punkt;
  farbe.rgb += vec3(1.0, 0.55, 0.2) * warm * uFeuer * (0.18 * sin(uTime * 11.0) + 0.14 * sin(uTime * 17.3 + 1.0) + 0.1 * sin(uTime * 5.1));

  float violett = max(farbe.b - farbe.g, 0.0) * smoothstep(0.25, 0.6, hell);
  farbe.rgb += vec3(0.55, 0.15, 0.9) * violett * uGlimmen * (0.5 + 0.5 * sin(uTime * 1.3 + uv.x * 4.0));

  // Lichtstrahlen: helle Schäfte im Bild schimmern langsam, als zöge Staub oder Nebel hindurch
  vec2 sr = vec2(uv.x + uv.y * 0.55, uv.y);
  float schaft = smoothstep(0.38, 0.8, fbm(vec2(sr.x * 6.0 + uTime * 0.04, uTime * 0.06 + sr.y * 0.5)));
  farbe.rgb += farbe.rgb * schaft * smoothstep(0.22, 0.6, hell) * uStrahlen * (0.45 + 0.2 * sin(uTime * 0.5 + uv.x * 3.0));

  // Blitze: bläuliche Magie im Bild zuckt in kurzen Stößen (nur an bereits blauen Stellen)
  float blau = max(farbe.b - farbe.r, 0.0) * smoothstep(0.3, 0.65, hell);
  float stoss = pow(hash(vec2(floor(uTime * 8.0), 7.0)), 5.0) + 0.2 * pow(0.5 + 0.5 * sin(uTime * 2.3), 3.0);
  farbe.rgb += vec3(0.3, 0.6, 1.0) * blau * uBlitz * stoss * 1.3;

  // Geister-Flackern: kurze Helligkeitseinbrüche, Farbversatz und Rauschen
  float f = uFlicker * step(0.55, hash(vec2(floor(uTime * 24.0), 3.0)));
  farbe.rgb *= 1.0 - f * 0.55;
  farbe.r += f * 0.05 * hash(uv * 40.0 + uTime);
  farbe.b += f * 0.08;

  // Vignette
  float v = smoothstep(1.1, 0.3, distance(vUv, vec2(0.5)));
  // Herzschlag: Ränder ziehen sich im Doppelschlag kurz zu (Spannung)
  float schlag = pow(0.5 + 0.5 * sin(uTime * 2.6), 8.0) + 0.6 * pow(0.5 + 0.5 * sin(uTime * 2.6 - 0.9), 8.0);
  farbe.rgb *= mix(uVig - uDunkel * 0.2 - uPuls * schlag * 0.28, 1.0, v);
  // Abend und Nacht: dunkler, mehr Kontrast
  farbe.rgb = pow(max(farbe.rgb, 0.0), vec3(1.0 + uDunkel * 0.5)) * (1.0 - uDunkel * 0.12);
  gl_FragColor = vec4(farbe.rgb, 1.0);
}`;

const PVERT = `
uniform float uTime, uGroesse, uRichtung, uSchwung, uTempo;
uniform vec2 uMaus;
attribute vec4 aWert; // x, y: Start, z: Tempo, w: Phase
varying float vAlpha;
void main(){
  float t = uTime * aWert.z + aWert.w * 20.0;
  vec2 p = vec2(aWert.x + sin(t * 0.7 + aWert.w * 6.0) * uSchwung, mod(aWert.y + t * 0.03 * uRichtung * uTempo, 1.2) - 0.1);
  p += uMaus * (0.3 + aWert.z) * 0.02;
  vAlpha = (0.4 + 0.6 * sin(t * 2.0 + aWert.w * 30.0)) * smoothstep(0.0, 0.15, p.y) * smoothstep(1.1, 0.8, p.y);
  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
  gl_PointSize = uGroesse * (0.5 + aWert.z);
}`;
const PFRAG = `
precision mediump float;
uniform vec3 uFarbe;
varying float vAlpha;
void main(){
  float d = distance(gl_PointCoord, vec2(0.5));
  float a = smoothstep(0.5, 0.0, d) * vAlpha;
  gl_FragColor = vec4(uFarbe * a, a);
}`;

// Partikelarten: Anzahl, Größe, Farbe, Richtung (1 steigt, -1 fällt), Schwung seitlich, Tempo, additiv leuchtend
const PARTIKEL = {
  glut:  { n: 90, groesse: 14, farbe: 0xffa24a, richtung: 1, schwung: 0.04, tempo: 1, additiv: true },    // Funken und Glut am Feuer
  nebel: { n: 40, groesse: 90, farbe: 0x55607a, richtung: 1, schwung: 0.04, tempo: 1, additiv: true },    // Nebelschwaden
  staub: { n: 60, groesse: 7, farbe: 0xb9b2c8, richtung: 1, schwung: 0.04, tempo: 1, additiv: true },     // Staub in kühlem Licht
  licht: { n: 55, groesse: 7, farbe: 0xffd88a, richtung: 1, schwung: 0.03, tempo: 0.5, additiv: true },   // Goldene Staubkörner im Lichtschein
  laub:  { n: 26, groesse: 15, farbe: 0xa8602a, richtung: -1, schwung: 0.07, tempo: 1.4, additiv: false }, // Fallendes Herbstlaub
  geist: { n: 34, groesse: 46, farbe: 0x6a3aa0, richtung: 1, schwung: 0.06, tempo: 0.6, additiv: true },  // Violette Geisterschleier
};

/** Eine Bühne auf einem Canvas. Optionen: partikel ("glut" | "nebel" | "keine"), nebel (0 bis 1). */
export class SzenenBuehne {
  constructor(canvas, optionen = {}) {
    this.canvas = canvas;
    this.ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.loader = new THREE.TextureLoader();
    this.flach = this._flacheTiefe();
    this.leer = this._farbe();
    this.maus = new THREE.Vector2(0, 0);
    this.zielMaus = new THREE.Vector2(0, 0);
    this.mix = 0;          // 0 = Bild A, 1 = Bild B
    this.ziel = 0;
    this.dauer = 1.2;      // Sekunden für die Überblendung
    this.flackern = 0;
    this.flackernBis = 0;
    this.start = performance.now();
    this.szene = new THREE.Scene();
    this.kamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.mat = new THREE.ShaderMaterial({
      vertexShader: VERT, fragmentShader: FRAG, depthTest: false,
      uniforms: {
        uA: { value: this.leer }, uB: { value: this.leer }, uDA: { value: this.flach }, uDB: { value: this.flach },
        uMix: { value: 0 }, uTime: { value: 0 }, uZoom: { value: 1.06 }, uFlicker: { value: 0 },
        uNebel: { value: optionen.nebel ?? 0.6 }, uWind: { value: 1 }, uFeuer: { value: 0 }, uHell: { value: 1 }, uTag: { value: 0 }, uVig: { value: 0.7 }, uGlimmen: { value: 0 }, uDunkel: { value: 0 }, uStrahlen: { value: 0 }, uBlitz: { value: 0 }, uPuls: { value: 0 }, uMaus: { value: this.maus }, uRes: { value: new THREE.Vector2(1, 1) },
      },
    });
    this.szene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat));
    this._partikel(optionen.partikel ?? "keine");
    this._events();
    this.groesse();
    this._schleife = this._schleife.bind(this);
    requestAnimationFrame(this._schleife);
  }

  _farbe() { const t = new THREE.DataTexture(new Uint8Array([8, 6, 14, 255]), 1, 1); t.needsUpdate = true; return t; }
  _flacheTiefe() { const t = new THREE.DataTexture(new Uint8Array([100, 100, 100, 255]), 1, 1); t.needsUpdate = true; return t; }

  _partikel(art) {
    if (this.punkte) { this.szene.remove(this.punkte); this.punkte.geometry.dispose(); this.punkte = null; this.pmat = null; }
    if (art === "keine") return;
    const cfg = PARTIKEL[art];
    if (!cfg) return;
    const n = cfg.n;
    const werte = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) werte.set([Math.random(), Math.random() * 1.2, 0.3 + Math.random() * 0.9, Math.random()], i * 4);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    geo.setAttribute("aWert", new THREE.BufferAttribute(werte, 4));
    this.pmat = new THREE.ShaderMaterial({
      vertexShader: PVERT, fragmentShader: PFRAG, transparent: true, depthTest: false,
      blending: cfg.additiv ? THREE.AdditiveBlending : THREE.NormalBlending,
      uniforms: {
        uTime: { value: 0 }, uMaus: { value: this.maus }, uGroesse: { value: cfg.groesse },
        uRichtung: { value: cfg.richtung }, uSchwung: { value: cfg.schwung }, uTempo: { value: cfg.tempo },
        uFarbe: { value: new THREE.Color(cfg.farbe) },
      },
    });
    this.punkte = new THREE.Points(geo, this.pmat);
    this.punkte.frustumCulled = false;
    this.szene.add(this.punkte);
  }

  _events() {
    window.addEventListener("pointermove", (e) => {
      const r = this.canvas.getBoundingClientRect();
      this.zielMaus.set(((e.clientX - r.left) / r.width - 0.5) * 2, -((e.clientY - r.top) / r.height - 0.5) * 2);
      this.zuletztBewegt = performance.now();
    });
    window.addEventListener("resize", () => this.groesse());
  }

  groesse() {
    const w = this.canvas.clientWidth || 1280, h = this.canvas.clientHeight || 720;
    this.renderer.setSize(w, h, false);
    this.mat.uniforms.uRes.value.set(w * this.renderer.getPixelRatio(), h * this.renderer.getPixelRatio());
  }

  // Texturen als Rohwerte (NoColorSpace) laden: ohne Umrechnung nach linear wären die Bilder zu dunkel
  async _laden(id) {
    const holen = (pfad) => new Promise((ok) => this.loader.load(pfad, (t) => { t.colorSpace = THREE.NoColorSpace; ok(t); }, undefined, () => ok(null)));
    const [bild, tiefe] = await Promise.all([holen(`/static/img/szenen/${id}.jpg`), holen(`/static/img/tiefe/${id}.jpg`)]);
    if (tiefe) tiefe.colorSpace = THREE.NoColorSpace;
    return { bild: bild || this.leer, tiefe: tiefe || this.flach };
  }

  /** Wechselt zum Bild der Szene und blendet über. Das erste Bild erscheint sofort. */
  async zeige(id, sofort = false, profil = {}) {
    const { bild, tiefe } = await this._laden(id);
    const u = this.mat.uniforms;
    // Profil je Szene: partikel ("glut" | "nebel" | "staub" | "licht" | "laub" | "geist" | "keine"),
    // nebel, feuer, glimmen, strahlen (Lichtschäfte), blitz (blaue Magie), puls (Herzschlag) je 0 bis 1
    this._partikel(profil.partikel ?? "keine");
    u.uNebel.value = profil.nebel ?? 0.6;
    u.uWind.value = profil.wind ?? 1;
    u.uFeuer.value = profil.feuer ?? 0;
    u.uHell.value = profil.hell ?? 1;
    u.uTag.value = profil.tag ?? 0;
    u.uVig.value = profil.vignette ?? 0.7;
    u.uGlimmen.value = profil.glimmen ?? 0;
    u.uDunkel.value = profil.dunkel ?? 0;
    u.uStrahlen.value = profil.strahlen ?? 0;
    u.uBlitz.value = profil.blitz ?? 0;
    u.uPuls.value = profil.puls ?? 0;
    if (sofort || (this.mix === 0 && u.uA.value === this.leer)) {
      u.uA.value = bild; u.uDA.value = tiefe; this.mix = this.ziel = 0;
      return;
    }
    // Das aktuell sichtbare Bild wandert nach A, das neue kommt nach B
    if (this.mix >= 0.5) { u.uA.value = u.uB.value; u.uDA.value = u.uDB.value; }
    u.uB.value = bild; u.uDB.value = tiefe;
    this.mix = this.ruhig ? 1 : 0;
    this.ziel = 1;
    if (this.ruhig) { u.uA.value = bild; u.uDA.value = tiefe; this.mix = this.ziel = 0; }
  }

  /** Kurzes Geister-Flackern (Sekunden). */
  geisterFlackern(sekunden = 1.6) {
    if (this.ruhig) return;
    this.flackernBis = performance.now() + sekunden * 1000;
  }

  _schleife(jetzt) {
    const t = (jetzt - this.start) / 1000;
    const u = this.mat.uniforms;
    const still = !this.zuletztBewegt || jetzt - this.zuletztBewegt > 2500;
    
    this.maus.lerp(this.zielMaus, 0.04);
    if (this.mix !== this.ziel) {
      this.mix += Math.sign(this.ziel - this.mix) * Math.min(Math.abs(this.ziel - this.mix), 1 / (this.dauer * 60));
      if (this.mix === this.ziel && this.ziel === 1) { u.uA.value = u.uB.value; u.uDA.value = u.uDB.value; this.mix = this.ziel = 0; }
    }
    u.uMix.value = this.mix;
    u.uTime.value = this.ruhig ? 0 : t;
    u.uZoom.value = 1.0; // Bild bleibt ruhig, nur Nebel, Partikel und Licht bewegen sich
    u.uFlicker.value = jetzt < this.flackernBis ? 1 : 0;
    if (this.pmat) this.pmat.uniforms.uTime.value = this.ruhig ? 0 : t;
    this.renderer.render(this.szene, this.kamera);
    requestAnimationFrame(this._schleife);
  }
}

/** Schreibmaschineneffekt: gibt den Text Zeichen für Zeichen aus (Standard 28 ms pro Zeichen, unter 300 ms für Satzzeichen-Pausen). */
export function schreibmaschine(element, text, tempo = 28) {
  const ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  clearInterval(element._schreib);
  if (ruhig) { element.textContent = text; return Promise.resolve(); }
  element.textContent = "";
  let i = 0;
  return new Promise((fertig) => {
    element._schreib = setInterval(() => {
      element.textContent = text.slice(0, ++i);
      if (i >= text.length) { clearInterval(element._schreib); fertig(); }
    }, tempo);
  });
}
