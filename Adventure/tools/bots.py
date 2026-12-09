"""Bot-Spieler: spielen Schattenmondtal automatisch durch (1 bis 5 Spieler, zufällige Entscheidungen).

Die Bots reden direkt mit dem WebSocket-Handler der App (ohne Netzwerk, ohne Server, ohne neue Pakete)
und senden dieselben Nachrichten wie der Browser. Spielstände werden nicht auf die Platte geschrieben.

Aufruf (im Ordner Adventure):
    python tools/bots.py                      # 50 Läufe, 1 bis 5 Spieler zufällig
    python tools/bots.py --laeufe 500 --spieler 5 --seed 7
    python tools/bots.py --ausfuehrlich       # zeigt den Weg jedes Laufs
"""
import argparse
import asyncio
import collections
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import WebSocketDisconnect  # noqa: E402

import web.app as app_modul  # noqa: E402
from web.klassen import class_list  # noqa: E402
from web.szenen import SZENEN_DIR, load_scene, paragraph_count  # noqa: E402

MAX_AKTIONEN = 4000  # Sicherung gegen Endlosschleifen pro Lauf
SETTLE = 12  # so oft wird dem Server Zeit zum Verarbeiten gegeben (Event-Loop-Runden)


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
    """Ein Spieler: merkt sich die letzte Sicht auf den Raum und entscheidet danach."""

    def __init__(self, name: str, rng: random.Random) -> None:
        self.name = name
        self.rng = rng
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

    def entscheiden(self) -> dict | None:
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
                return {"type": "kampf_wahl", **self._kampfwahl()}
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
        anzahl = len(daten.get("absaetze", []))
        if s["step"] < anzahl:
            return {"type": "advance", "step": s["step"]} if self.ist_host else None
        if daten.get("optionen") and s["optionen"] and self.id not in s["voted"]:
            return {"type": "vote", "option": self.rng.choice(s["optionen"])}
        return None

    def _kampfwahl(self) -> dict:
        """Meist Autoangriff, manchmal eine aktive Fähigkeit oder die Ultimate (ungültige Wahlen lehnt der Server ab)."""
        wurf = self.rng.random()
        if wurf < 0.25:
            return {"art": "aktive", "index": self.rng.randint(0, 1)}
        if wurf < 0.30:
            return {"art": "ultimate"}
        return {"art": "auto"}



async def settle() -> None:
    for _ in range(SETTLE):
        await asyncio.sleep(0)


async def lauf(anzahl: int, rng: random.Random) -> dict:
    """Spielt ein Spiel mit anzahl Bots und gibt Weg und Ausgang zurück."""
    manager = app_modul.manager
    raum = manager.create("online")
    klassen = [k["name"] for k in class_list()]
    rng.shuffle(klassen)
    bots = [Bot(f"Bot{i + 1}", rng) for i in range(anzahl)]
    for bot in bots:
        bot.task = asyncio.create_task(app_modul.room_socket(bot.socket, raum.code))
    for bot, klasse in zip(bots, klassen):
        bot.klasse = klasse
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
        auftraege = [(b, b.entscheiden()) for b in bots]
        auftraege = [(b, m) for b, m in auftraege if m]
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
            "spieler": anzahl, "flags": list(raum.flags), "kampf_siege": None}


def alle_szenen() -> set[str]:
    return {p.stem for p in SZENEN_DIR.glob("*.json")}


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--laeufe", type=int, default=50, help="Anzahl der Spiele (Standard 50)")
    parser.add_argument("--spieler", type=int, choices=range(1, 6), help="feste Spielerzahl, sonst zufällig 1 bis 5")
    parser.add_argument("--seed", type=int, default=1, help="Startwert für den Zufall (gleiche Läufe wiederholbar)")
    parser.add_argument("--ausfuehrlich", action="store_true", help="Weg jedes Laufs ausgeben")
    args = parser.parse_args()

    app_modul.manager.save = lambda room: None  # keine Spielstände auf die Platte schreiben
    rng = random.Random(args.seed)
    ergebnisse = []
    for i in range(args.laeufe):
        anzahl = args.spieler or rng.randint(1, 5)
        erg = await lauf(anzahl, random.Random(rng.random()))
        ergebnisse.append(erg)
        if args.ausfuehrlich:
            print(f"#{i + 1} {anzahl} Spieler: {erg['ausgang']} {erg['detail']} ({erg['aktionen']} Aktionen)")
            print("   " + " > ".join(erg["weg"]))

    ausgaenge = collections.Counter((e["ausgang"], e["detail"]) for e in ergebnisse)
    besucht = set(sz for e in ergebnisse for sz in e["weg"])
    print(f"\n{len(ergebnisse)} Läufe, Seed {args.seed}")
    print("Ausgänge:")
    for (art, detail), n in ausgaenge.most_common():
        print(f"  {n:4d}x {art}: {detail}")
    print(f"Szenen besucht: {len(besucht)} von {len(alle_szenen())}")
    unbesucht = sorted(alle_szenen() - besucht)
    if unbesucht:
        print("Nie besucht:", ", ".join(unbesucht))
    schlecht = [e for e in ergebnisse if e["ausgang"] != "ende"]
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
