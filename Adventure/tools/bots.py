"""Bot-Spieler: spielen Schattenmondtal automatisch durch (1 bis 5 Spieler).

Die Bots reden direkt mit dem WebSocket-Handler der App (ohne Netzwerk, ohne Server, ohne neue Pakete)
und senden dieselben Nachrichten wie der Browser. Spielstände werden nicht auf die Platte geschrieben.

Zwei Arten von Bots:
  Zufall   entscheidet zufällig. Schnell, gut für viele Läufe (Sackgassen, Balance).
  Claude   (--claude) jeder Bot ist ein Spieler mit eigenem Namen und Charakter und fragt bei Abstimmungen
           und im Kampf Claude über `claude -p` (dein Abo, kein API-Schlüssel). Er sieht nur, was ein Spieler
           sieht: die Szene, die Optionen, seine eigene Klasse und seine eigenen Werte. Vor jeder Abstimmung
           sagt jeder Bot einen Satz in die Runde ("Absprache"). Das Protokoll hält Gründe und Verwirrendes fest.

Aufruf (im Ordner Adventure):
    python tools/bots.py                                  # 50 Zufallsläufe, 1 bis 5 Spieler
    python tools/bots.py --laeufe 500 --spieler 5 --seed 7
    python tools/bots.py --claude --spieler 3             # ein Spiel mit 3 Claude-Bots
    python tools/bots.py --claude --max-aufrufe 80        # Obergrenze für Claude-Aufrufe (Abo schonen)
"""
import argparse
import asyncio
import collections
import json
import random
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import WebSocketDisconnect  # noqa: E402

import web.app as app_modul  # noqa: E402
from engine import combat  # noqa: E402
from web.klassen import class_list  # noqa: E402
from web.szenen import SZENEN_DIR, load_scene, paragraph_count  # noqa: E402

MAX_AKTIONEN = 4000  # Sicherung gegen Endlosschleifen pro Lauf
SETTLE = 12  # so oft wird dem Server Zeit zum Verarbeiten gegeben (Event-Loop-Runden)
NAMEN = [("Mira", "neugierig und redet gern"), ("Jonas", "vorsichtig, wägt jedes Risiko ab"),
         ("Elif", "mutig, geht lieber vorwärts als zu zögern"), ("Karl", "nüchtern und praktisch"),
         ("Sven", "mitfühlend, denkt zuerst an die Schwächsten")]


class FakeSocket:
    """Ersatz für einen WebSocket: Nachrichten des Bots gehen in eine Queue, Antworten in den Bot-Zustand."""

    def __init__(self, bot: "Bot") -> None:
        self.bot = bot
        self.queue: asyncio.Queue = asyncio.Queue()

    async def accept(self) -> None:
        pass

    async def close(self) -> None:
        self.queue.put_nowait(None)

    async def receive_json(self) -> dict:
        item = await self.queue.get()
        if item is None:
            raise WebSocketDisconnect()
        return item

    async def send_json(self, message: dict) -> None:
        self.bot.empfangen(message)


class Bot:
    """Ein Spieler mit Zufallsentscheidungen; merkt sich die letzte Sicht auf den Raum."""

    def __init__(self, name: str, rng: random.Random, tisch: "Tisch | None" = None) -> None:
        self.name = name
        self.rng = rng
        self.tisch = tisch
        self.socket = FakeSocket(self)
        self.id: str | None = None
        self.klasse: str | None = None
        self.state: dict = {}
        self.status: dict = {}
        self.fehler: str | None = None
        self.task: asyncio.Task | None = None

    def empfangen(self, message: dict) -> None:
        kind = message.get("type")
        if kind == "joined":
            self.id = message["id"]
        elif kind == "state":
            self.state = message
        elif kind == "status":
            self.status = message
        elif kind == "error":
            self.fehler = message.get("message")

    def senden(self, message: dict) -> None:
        self.socket.queue.put_nowait(message)

    @property
    def ist_host(self) -> bool:
        return self.id is not None and self.state.get("host") == self.id

    def abstimmung_offen(self) -> bool:
        """True, wenn dieser Bot jetzt über eine Option abstimmen kann."""
        s = self.state
        if not s.get("started") or not s.get("scene") or s.get("kampf") or s.get("probe"):
            return False
        daten = load_scene(s["scene"]) or {}
        return (s["step"] >= len(daten.get("absaetze", [])) and bool(daten.get("optionen"))
                and bool(s["optionen"]) and self.id not in s["voted"])

    async def entscheiden(self) -> dict | None:
        """Die nächste Nachricht dieses Bots oder None, wenn er gerade nichts tun kann."""
        s = self.state
        if not s.get("started") or not s.get("scene"):
            return None
        kampf, probe = s.get("kampf"), s.get("probe")
        if kampf:
            if kampf["ende"]:
                return {"type": "kampf_weiter"} if self.ist_host else None
            ich = next((p for p in kampf["spieler"] if p["id"] == self.id), None)
            if ich and not ich["boden"] and not ich["gewaehlt"]:
                return {"type": "kampf_wahl", **await self.kampfwahl()}
            return None
        if probe:
            if probe["status"] == "wartet":
                eigener = next((w for w in probe.get("wuerfe") or [] if w["id"] == self.id and w["status"] == "wartet"), None)
                if (probe["modus"] == "alle" and eigener) or (probe["modus"] != "alle" and probe["wer_id"] == self.id):
                    return {"type": "wuerfeln", "id": probe["id"]}
                return None
            if probe["status"] == "gewuerfelt" and self.ist_host:
                return {"type": "probe_weiter", "id": probe["id"]}
            return None
        daten = load_scene(s["scene"]) or {}
        if s["step"] < len(daten.get("absaetze", [])):
            return {"type": "advance", "step": s["step"]} if self.ist_host else None
        if self.abstimmung_offen():
            return {"type": "vote", "option": await self.optionswahl()}
        return None

    async def optionswahl(self) -> str:
        return self.rng.choice(self.state["optionen"])

    async def kampfwahl(self) -> dict:
        """Meist Autoangriff, manchmal eine aktive Fähigkeit oder die Ultimate (ungültige Wahlen lehnt der Server ab)."""
        wurf = self.rng.random()
        if wurf < 0.25:
            return {"art": "aktive", "index": self.rng.randint(0, 1)}
        if wurf < 0.30:
            return {"art": "ultimate"}
        return {"art": "auto"}


# ------------------------------------------------------------------ Claude-Bots

SYSTEM = ("Du bist ein Mitspieler an einem Tisch und spielst das Dark-Fantasy-Textabenteuer Schattenmondtal. "
          "Du spielst nur deine eigene Figur, kennst nur das, was deine Figur sieht, und weisst nichts ueber die Klassen der anderen. "
          "Antworte immer kurz und genau im verlangten Format, ohne weitere Erklaerung.")


class Tisch:
    """Gemeinsame Daten der Claude-Bots: Aufrufzähler, Gruppengespräch, bisheriger Weg, Protokoll."""

    def __init__(self, modell: str, max_aufrufe: int, protokoll: Path) -> None:
        self.modell = modell
        self.max_aufrufe = max_aufrufe
        self.aufrufe = 0
        self.fehlgeschlagen = 0
        self.protokoll = protokoll
        self.chat: dict[str, list[tuple[str, str]]] = {}  # Szene -> [(Name, Satz)]
        self.weg: list[str] = []
        self.unklar: list[str] = []
        self.arbeitsordner = tempfile.mkdtemp(prefix="bots_claude_")  # leer: keine Projektdateien im Kontext
        self.limit = asyncio.Semaphore(5)

    def schluessel(self, szene: str) -> str:
        """Schlüssel für das Gruppengespräch: Szene plus Besuchsnummer (dieselbe Szene kann mehrfach vorkommen)."""
        return f"{szene}#{len(self.weg)}"

    def schreibe(self, text: str) -> None:
        with self.protokoll.open("a", encoding="utf-8") as f:
            f.write(text + "\n")

    async def frage(self, prompt: str) -> str | None:
        """Eine Frage an Claude (claude -p). None bei Fehler, Zeitüberschreitung oder erreichtem Limit."""
        if self.aufrufe >= self.max_aufrufe:
            return None
        self.aufrufe += 1
        exe = shutil.which("claude")
        if not exe:
            raise SystemExit("`claude` wurde nicht gefunden. Claude Code muss installiert und angemeldet sein.")
        async with self.limit:
            try:
                prozess = await asyncio.create_subprocess_exec(
                    exe, "-p", "--model", self.modell, "--tools", "", "--setting-sources", "",
                    "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence",
                    "--system-prompt", SYSTEM, cwd=self.arbeitsordner,
                    stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
                aus, _ = await asyncio.wait_for(prozess.communicate(prompt.encode("utf-8")), timeout=120)
            except (asyncio.TimeoutError, OSError):
                self.fehlgeschlagen += 1
                return None
        if prozess.returncode != 0:
            self.fehlgeschlagen += 1
            return None
        return aus.decode("utf-8", "replace").strip()


def json_aus(text: str | None) -> dict | None:
    """Das erste JSON-Objekt aus einer Antwort (auch wenn Claude Text oder Codezäune drumherum setzt)."""
    if not text:
        return None
    treffer = re.search(r"\{.*?\}", text, re.S)
    if not treffer:
        return None
    try:
        daten = json.loads(treffer.group(0))
    except ValueError:
        return None
    return daten if isinstance(daten, dict) else None


class ClaudeBot(Bot):
    """Ein Bot mit eigenem Charakter, der Abstimmung und Kampf von Claude entscheiden lässt."""

    def __init__(self, name: str, charakter: str, rng: random.Random, tisch: Tisch) -> None:
        super().__init__(name, rng, tisch)
        self.charakter = charakter
        self.teaser = ""

    def _kopf(self) -> str:
        return (f"Du bist {self.name} ({self.charakter}) und spielst die Klasse {self.klasse}. "
                f"Deine Klasse laut Karte: {self.teaser}\n")

    def _szene(self) -> str:
        s = self.state
        daten = load_scene(s["scene"]) or {}
        text = "\n".join(a.get("text", "") for a in daten.get("absaetze", []))
        optionen = {o["id"]: o["text"] for o in daten.get("optionen", [])}
        zeilen = "\n".join(f"- {oid}: {optionen.get(oid, oid)}" for oid in s["optionen"])
        verlauf = " > ".join(self.tisch.weg[-8:])
        hinweis = f"\nHinweis fuer die Gruppe: {daten['gruppenhinweis']}" if daten.get("gruppenhinweis") else ""
        status = ""
        if self.status:
            st = self.status
            status = (f"\nDeine Werte (nur du siehst sie): Leben {st['leben']}/{st['leben_max']}, "
                      f"{st['ressource_name']} {st['ressource']}/{st['ressource_max']}.")
        return (f"Bisheriger Weg (Szenen): {verlauf}\n\nSzene: {daten.get('titel', s['scene'])}\n{text}{hinweis}\n\n"
                f"Optionen:\n{zeilen}{status}")

    async def aeussern(self) -> None:
        """Absprache: ein Satz in die Runde, bevor abgestimmt wird."""
        szene = self.state["scene"]
        key = self.tisch.schluessel(szene)
        bisher = "\n".join(f"{n}: {t}" for n, t in self.tisch.chat.get(key, []))
        prompt = (self._kopf() + self._szene() + (f"\n\nBisher gesagt:\n{bisher}" if bisher else "") +
                  "\n\nSag deiner Gruppe in einem kurzen Satz, was du vorschlaegst und warum. "
                  'Antworte nur mit JSON: {"satz": "..."}')
        antwort = json_aus(await self.tisch.frage(prompt))
        satz = str((antwort or {}).get("satz", "")).strip() or "Ich bin offen fuer beides."
        self.tisch.chat.setdefault(key, []).append((self.name, satz))

    async def optionswahl(self) -> str:
        if len(self.state["optionen"]) == 1:
            return self.state["optionen"][0]  # nur ein Weg: keine Frage an Claude (spart Aufrufe)
        szene = self.state["scene"]
        bisher = "\n".join(f"{n}: {t}" for n, t in self.tisch.chat.get(self.tisch.schluessel(szene), []))
        prompt = (self._kopf() + self._szene() + (f"\n\nDie Gruppe hat gesagt:\n{bisher}" if bisher else "") +
                  "\n\nWaehle eine Option. Falls dir etwas im Text oder bei den Optionen unklar, widerspruechlich oder "
                  "unfair vorkommt, nenne es in \"unklar\", sonst leer lassen. "
                  'Antworte nur mit JSON: {"wahl": "<id>", "grund": "<ein Satz>", "unklar": "<leer oder ein Satz>"}')
        antwort = json_aus(await self.tisch.frage(prompt))
        wahl = (antwort or {}).get("wahl")
        gueltig = wahl in self.state["optionen"]
        if not gueltig:
            wahl = self.rng.choice(self.state["optionen"])
        grund = (antwort or {}).get("grund", "(Zufall: keine brauchbare Antwort)")
        self.tisch.schreibe(f"- **{self.name}** ({self.klasse}) wählt `{wahl}`: {grund}")
        unklar = str((antwort or {}).get("unklar", "")).strip()
        if unklar:
            self.tisch.schreibe(f"  - ⚠ unklar: {unklar}")
            self.tisch.unklar.append(f"{szene}: {unklar}")
        return wahl

    async def kampfwahl(self) -> dict:
        kampf, st = self.state["kampf"], self.status
        daten = combat.AKTIONEN.get(self.klasse, {})
        auswahl: list[tuple[dict, str]] = [({"art": "auto"}, f"auto: {daten['auto']['name']} (Kosten {daten['auto']['kosten']}) {daten['auto'].get('text', '')}")]
        for i, a in enumerate(daten.get("aktive", [])):
            if a.get("typ") != "ausserhalb":
                auswahl.append(({"art": "aktive", "index": i}, f"aktive{i}: {a['name']} (Kosten {a['kosten']}) {a.get('text', '')}"))
        if daten.get("ultimate") and not st.get("ultimate_genutzt"):
            u = daten["ultimate"]
            auswahl.append(({"art": "ultimate"}, f"ultimate: {u['name']} (Kosten {u['kosten']}, nur einmal) {u.get('text', '')}"))
        for i, item in enumerate(st.get("inventar", [])):
            if item.get("art") == "trank":
                auswahl.append(({"art": "trank", "index": i}, f"trank{i}: {item.get('name', item['id'])}"))
        gegner = ", ".join(f"{g['name']} (Leben {g['leben']}/{g['leben_max']})" for g in kampf["gegner"] if g["leben"] > 0)
        log = " | ".join(kampf["log"][-4:])
        prompt = (self._kopf() + f"\nKampf, Runde {kampf['runde']} von {kampf['limit']}. Gegner: {gegner}.\n"
                  f"Deine Werte: Leben {st.get('leben')}/{st.get('leben_max')}, {st.get('ressource_name')} {st.get('ressource')}.\n"
                  f"Zuletzt: {log}\n\nMoegliche Aktionen:\n" + "\n".join(f"- {t}" for _, t in auswahl) +
                  '\n\nWaehle eine Aktion. Antworte nur mit JSON: {"aktion": "<Kennung vor dem Doppelpunkt>", "grund": "<ein Satz>"}')
        antwort = json_aus(await self.tisch.frage(prompt))
        kennung = str((antwort or {}).get("aktion", ""))
        for wahl, text in auswahl:
            if text.split(":")[0] == kennung:
                self.tisch.schreibe(f"- **{self.name}** ({self.klasse}) Kampf `{kennung}`: {(antwort or {}).get('grund', '')}")
                return wahl
        return {"art": "auto"}


async def settle() -> None:
    for _ in range(SETTLE):
        await asyncio.sleep(0)


async def lauf(anzahl: int, rng: random.Random, tisch: Tisch | None = None) -> dict:
    """Spielt ein Spiel mit anzahl Bots und gibt Weg und Ausgang zurück."""
    manager = app_modul.manager
    raum = manager.create("online")
    daten_klassen = class_list()
    klassen = [k["name"] for k in daten_klassen]
    rng.shuffle(klassen)
    if tisch:
        bots = [ClaudeBot(n, c, rng, tisch) for n, c in NAMEN[:anzahl]]
    else:
        bots = [Bot(f"Bot{i + 1}", rng) for i in range(anzahl)]
    for bot in bots:
        bot.task = asyncio.create_task(app_modul.room_socket(bot.socket, raum.code))
    for bot, klasse in zip(bots, klassen):
        bot.klasse = klasse
        if tisch:
            bot.teaser = next(k["teaser"] for k in daten_klassen if k["name"] == klasse)
            tisch.schreibe(f"- {bot.name} spielt **{klasse}** ({bot.charakter})")
        bot.senden({"type": "join", "name": bot.name})
        await settle()
        bot.senden({"type": "class", "name": klasse})
        bot.senden({"type": "ready", "ready": True})
        await settle()
    bots[0].senden({"type": "start"})
    await settle()

    weg: list[str] = []
    aktionen = 0
    ausgang = "endlos"
    detail = ""
    while aktionen < MAX_AKTIONEN:
        s = bots[0].state
        if not s.get("started"):
            ausgang, detail = "nicht gestartet", bots[0].fehler or "Raum wurde nicht gestartet"
            break
        if s.get("scene") and (not weg or weg[-1] != s["scene"]):
            weg.append(s["scene"])
            if tisch:
                tisch.weg = weg
                titel = (load_scene(s["scene"]) or {}).get("titel", s["scene"])
                tisch.schreibe(f"\n### {titel} (`{s['scene']}`)")
        key = tisch.schluessel(s["scene"]) if tisch and s.get("scene") else None
        if key and bots[0].abstimmung_offen() and len(s["optionen"]) > 1 and key not in tisch.chat:  # bei einer Option gibt es nichts abzusprechen
            tisch.chat[key] = []
            for bot in bots:  # der Reihe nach, damit jeder die vorigen hört
                await bot.aeussern()
            for n, t in tisch.chat[key]:
                tisch.schreibe(f"- 💬 **{n}:** {t}")
        ergebnisse = await asyncio.gather(*(b.entscheiden() for b in bots))
        auftraege = [(b, m) for b, m in zip(bots, ergebnisse) if m]
        if not auftraege:
            daten = load_scene(s["scene"]) or {}
            if not daten.get("optionen") and s["step"] >= paragraph_count(s["scene"]) and not s.get("probe") and not s.get("kampf"):
                ausgang, detail = "ende", s["scene"]
            else:
                ausgang, detail = "festgefahren", f"{s['scene']} (Schritt {s['step']}, Optionen {s['optionen']})"
            break
        for bot, nachricht in auftraege:
            bot.senden(nachricht)
            aktionen += 1
        await settle()

    for bot in bots:
        bot.socket.queue.put_nowait(None)
    await settle()
    return {"ausgang": ausgang, "detail": detail, "weg": weg, "aktionen": aktionen,
            "spieler": anzahl, "flags": list(raum.flags)}


def alle_szenen() -> set[str]:
    return {p.stem for p in SZENEN_DIR.glob("*.json")}


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--laeufe", type=int, default=50, help="Anzahl der Spiele (Standard 50, mit --claude 1)")
    parser.add_argument("--spieler", type=int, choices=range(1, 6), help="feste Spielerzahl, sonst zufällig 1 bis 5")
    parser.add_argument("--seed", type=int, default=1, help="Startwert für den Zufall (gleiche Läufe wiederholbar)")
    parser.add_argument("--ausfuehrlich", action="store_true", help="Weg jedes Laufs ausgeben")
    parser.add_argument("--claude", action="store_true", help="Claude-Bots statt Zufall (nutzt dein Claude-Code-Abo)")
    parser.add_argument("--modell", default="haiku", help="Modell der Claude-Bots (Standard: haiku)")
    parser.add_argument("--max-aufrufe", type=int, default=400, help="Obergrenze der Claude-Aufrufe pro Start")
    parser.add_argument("--protokoll", type=Path, help="Datei für das Spielprotokoll (Standard: im Temp-Ordner)")
    args = parser.parse_args()

    app_modul.manager.save = lambda room: None  # keine Spielstände auf die Platte schreiben
    rng = random.Random(args.seed)
    laeufe = 1 if args.claude and "--laeufe" not in sys.argv else args.laeufe
    tisch = None
    if args.claude:
        pfad = args.protokoll or Path(tempfile.gettempdir()) / f"schattenmond_bots_{int(time.time())}.md"
        pfad.write_text(f"# Spielprotokoll der Claude-Bots (Seed {args.seed}, Modell {args.modell})\n\n", encoding="utf-8")
        tisch = Tisch(args.modell, args.max_aufrufe, pfad)

    ergebnisse = []
    for i in range(laeufe):
        anzahl = args.spieler or rng.randint(1, 5)
        if tisch:
            tisch.chat.clear()
        erg = await lauf(anzahl, random.Random(rng.random()), tisch)
        ergebnisse.append(erg)
        if args.ausfuehrlich or tisch:
            print(f"#{i + 1} {anzahl} Spieler: {erg['ausgang']} {erg['detail']} ({erg['aktionen']} Aktionen)")
            print("   " + " > ".join(erg["weg"]))

    ausgaenge = collections.Counter((e["ausgang"], e["detail"]) for e in ergebnisse)
    besucht = set(sz for e in ergebnisse for sz in e["weg"])
    print(f"\n{len(ergebnisse)} Läufe, Seed {args.seed}")
    print("Ausgänge:")
    for (art, detail), n in ausgaenge.most_common():
        print(f"  {n:4d}x {art}: {detail}")
    print(f"Szenen besucht: {len(besucht)} von {len(alle_szenen())}")
    if len(ergebnisse) > 1:
        unbesucht = sorted(alle_szenen() - besucht)
        if unbesucht:
            print("Nie besucht:", ", ".join(unbesucht))
    if tisch:
        print(f"Claude-Aufrufe: {tisch.aufrufe} (davon fehlgeschlagen: {tisch.fehlgeschlagen}, Limit {tisch.max_aufrufe})")
        print(f"Als unklar gemeldet: {len(tisch.unklar)}")
        print(f"Protokoll: {tisch.protokoll}")
        shutil.rmtree(tisch.arbeitsordner, ignore_errors=True)
    return 1 if any(e["ausgang"] != "ende" for e in ergebnisse) else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
