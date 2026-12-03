"""Würfelproben für Szenen: wählt den Würfler, würfelt mit engine/checks.py und liefert das Ergebnis."""
import json
import random
from pathlib import Path

from engine.checks import DC_TABLE, check

PROBEN_PFAD = Path(__file__).resolve().parent.parent / "data" / "proben.json"
BONI = json.loads(PROBEN_PFAD.read_text(encoding="utf-8"))["boni"]


def bonus_fuer(art: str, klasse: str | None) -> int:
    """Klassenbonus auf eine Probenart (0, wenn die Klasse keinen hat)."""
    return BONI.get(art, {}).get(klasse or "", 0)


def probe_wuerfeln(room, definition: dict, probe_id: int) -> dict | None:
    """Würfelt eine Probe für den passendsten verbundenen Spieler.

    definition: {"art", "schwierigkeit", "ziele": {"success", "partial", "fail"}}
    Wer würfelt: der Spieler mit dem höchsten Bonus auf die Art (bei Gleichstand Zufall).
    """
    kandidaten = [p for p in room.players.values() if p.socket is not None and p.klasse]
    if not kandidaten or definition.get("schwierigkeit") not in DC_TABLE:
        return None
    art = definition["art"]
    beste = max(bonus_fuer(art, p.klasse) for p in kandidaten)
    spieler = random.choice([p for p in kandidaten if bonus_fuer(art, p.klasse) == beste])
    ergebnis = check(definition["schwierigkeit"], bonus=beste)
    ziele = definition["ziele"]
    return {
        "id": probe_id,
        "art": art,
        "wer": spieler.name,
        "klasse": spieler.klasse,
        "dc": ergebnis.dc,
        "wurf": ergebnis.roll.nat,
        "bonus": ergebnis.bonus,
        "summe": ergebnis.final_total,
        "ergebnis": ergebnis.outcome,
        "kritisch": "erfolg" if ergebnis.roll.is_crit_success else "patzer" if ergebnis.roll.is_crit_fail else None,
        "ziel": ziele.get(ergebnis.outcome) or ziele["success"],
    }
