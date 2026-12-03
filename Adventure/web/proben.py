"""Würfelproben für Szenen: bereitet die Probe vor und würfelt sie mit engine/checks.py.

Ablauf: Server bereitet die Probe vor (Status "wartet"), der Würfler tippt, der Server würfelt
(Status "gewuerfelt"), alle sehen die Animation, der Host bestätigt.
"""
import json
import random
from pathlib import Path

from engine.checks import DC_TABLE, check

PROBEN_PFAD = Path(__file__).resolve().parent.parent / "data" / "proben.json"
BONI = json.loads(PROBEN_PFAD.read_text(encoding="utf-8"))["boni"]
DAUER_KURZ = 1500   # ms, normale Probe
DAUER_LANG = 3500   # ms, wichtige Entscheidung (spannender)


def bonus_fuer(art: str, klasse: str | None) -> int:
    """Klassenbonus auf eine Probenart (0, wenn die Klasse keinen hat)."""
    return BONI.get(art, {}).get(klasse or "", 0)


def probe_vorbereiten(room, definition: dict, probe_id: int) -> dict | None:
    """Bereitet eine Probe vor und bestimmt, wer würfelt.

    definition: {"art", "schwierigkeit", "ziele": {...}, "modus": "gruppe"|"einzel", "wichtig": bool}
    - gruppe: der Host würfelt, es zählt der beste Bonus der Gruppe
    - einzel: ein Spieler (zufällig) würfelt selbst mit seinem eigenen Bonus
    Schlüssel mit "_" sind geheim und werden nicht an die Clients gesendet.
    """
    kandidaten = [p for p in room.players.values() if p.socket is not None and p.klasse]
    if not kandidaten or definition.get("schwierigkeit") not in DC_TABLE:
        return None
    art = definition["art"]
    modus = definition.get("modus", "gruppe")
    if modus == "einzel":
        wer = random.choice(kandidaten)
        bonus, bonus_von = bonus_fuer(art, wer.klasse), None
    else:
        wer = next((p for p in kandidaten if p.id == room.host_id), kandidaten[0])
        beste = max(kandidaten, key=lambda p: bonus_fuer(art, p.klasse))
        bonus = bonus_fuer(art, beste.klasse)
        bonus_von = beste.klasse if bonus else None
    return {
        "id": probe_id, "art": art, "modus": modus, "status": "wartet",
        "dc": DC_TABLE[definition["schwierigkeit"]],
        "wer": wer.name, "wer_id": wer.id, "klasse": wer.klasse, "bonus_von": bonus_von,
        "dauer": DAUER_LANG if definition.get("wichtig") else DAUER_KURZ,
        "_schwierigkeit": definition["schwierigkeit"], "_bonus": bonus,
        "_ziele": definition["ziele"],
    }


def probe_wuerfeln(probe: dict) -> None:
    """Würfelt die vorbereitete Probe und trägt das Ergebnis ein (Status "gewuerfelt")."""
    ergebnis = check(probe["_schwierigkeit"], bonus=probe["_bonus"])
    ziele = probe["_ziele"]
    probe.update({
        "status": "gewuerfelt",
        "wurf": ergebnis.roll.nat,
        "bonus": ergebnis.bonus,
        "summe": ergebnis.final_total,
        "ergebnis": ergebnis.outcome,
        "kritisch": "erfolg" if ergebnis.roll.is_crit_success
                    else "patzer" if ergebnis.roll.is_crit_fail else None,
        "ziel": ziele.get(ergebnis.outcome) or ziele["success"],
    })


def oeffentlich(probe: dict | None) -> dict | None:
    """Die Probe ohne geheime Felder, so wie die Clients sie sehen dürfen."""
    if probe is None:
        return None
    return {k: v for k, v in probe.items() if not k.startswith("_") and k != "ziel"}
