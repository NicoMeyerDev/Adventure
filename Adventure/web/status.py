"""Spielerstatus: Leben, Ressource und Inventar je Spieler (privat, nur der Besitzer sieht sie)."""
import json
import random
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
WERTE = json.loads((DATA / "status.json").read_text(encoding="utf-8"))
ITEMS = json.loads((DATA / "item.json").read_text(encoding="utf-8"))
KLASSEN = json.loads((DATA / "classes.json").read_text(encoding="utf-8"))


def neuer_status(klasse: str | None) -> dict:
    """Startwerte einer Klasse: volles Leben, volle Ressource, leeres Inventar."""
    leben = WERTE["leben"].get(klasse, 10)
    return {"leben": leben, "leben_max": leben, "ressource": WERTE["ressource_max"],
            "inventar": []}


def fuer_spieler(player) -> dict:
    """Persönliche Nachricht mit den Werten eines Spielers (wird nur an ihn gesendet)."""
    s = player.status or neuer_status(player.klasse)
    name = KLASSEN.get(player.klasse, {}).get("resource", "Ressource")
    items = [{**ITEMS[i], "id": i} for i in s["inventar"] if i in ITEMS]
    return {"type": "status", "leben": s["leben"], "leben_max": s["leben_max"],
            "ressource_name": name, "ressource": s["ressource"],
            "ressource_max": WERTE["ressource_max"], "plaetze": WERTE["plaetze"],
            "inventar": items}


def _heilen(s: dict, menge: int) -> None:
    """Ändert das Leben um menge (negativ = Schaden, nie unter 1: kein Ausfall im Kapitel)."""
    s["leben"] = max(1, min(s["leben_max"], s["leben"] + menge))


def wirkung_anwenden(room, wirkung: dict, wuerfler_id: str | None = None) -> None:
    """Wendet die "wirkung" einer Szene an.

    Felder: leben (+/-), ressource (+/-), item (ID), rast (true), wer: alle | wuerfler | zufall.
    """
    spieler = [p for p in room.players.values() if p.status]
    wer = wirkung.get("wer", "alle")
    if wer == "wuerfler" and wuerfler_id in room.players:
        spieler = [room.players[wuerfler_id]]
    elif wer == "zufall" and spieler:
        spieler = [random.choice(spieler)]
    for p in spieler:
        s = p.status
        if "leben" in wirkung:
            _heilen(s, wirkung["leben"])
        if "ressource" in wirkung:
            s["ressource"] = max(0, min(WERTE["ressource_max"], s["ressource"] + wirkung["ressource"]))
        item = wirkung.get("item")
        if item in ITEMS and len(s["inventar"]) < WERTE["plaetze"]:
            s["inventar"].append(item)
        if wirkung.get("rast"):
            # Rast: +50 % des Maximums (mind. 4), verdeckter Bonus je Klasse, Ressource voll
            plus = max(4, -(-s["leben_max"] // 2)) + WERTE["rast_bonus"].get(p.klasse, 0)
            _heilen(s, plus)
            s["ressource"] = WERTE["ressource_max"]
