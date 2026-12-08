"""Würfelproben für Szenen: bereitet die Probe vor und würfelt sie mit engine/checks.py.

Ablauf: Server bereitet die Probe vor (Status "wartet"), der Würfler tippt, der Server würfelt
(Status "gewuerfelt"), alle sehen die Animation, der Host bestätigt.
"""
import json
import random
from pathlib import Path

from engine.checks import DC_TABLE, check
from web.status import ITEMS

PROBEN_PFAD = Path(__file__).resolve().parent.parent / "data" / "proben.json"
_PROBEN = json.loads(PROBEN_PFAD.read_text(encoding="utf-8"))
BONI = _PROBEN["boni"]
WERKZEUG_ARTEN = _PROBEN.get("werkzeug_arten", {})  # Probenart -> Art, auf die Werkzeuge passen
STUFEN = ["trivial", "leicht", "normal", "schwer", "sehr_schwer", "extrem", "aussichtslos"]
DAUER_KURZ = 1500   # ms, normale Probe
DAUER_LANG = 3500   # ms, wichtige Entscheidung (spannender)


def bonus_fuer(art: str, klasse: str | None) -> int:
    """Klassenbonus auf eine Probenart (0, wenn die Klasse keinen hat)."""
    return BONI.get(art, {}).get(klasse or "", 0)


def schwierigkeit_senken(schwierigkeit: str, flags: list[str], senkt_bei: list[str]) -> str:
    """Senkt die Schwierigkeit um eine Stufe je gesetztem Merkpunkt aus senkt_bei (nie unter "leicht")."""
    schritte = sum(1 for f in senkt_bei if f in flags)
    if schritte == 0 or schwierigkeit not in STUFEN:
        return schwierigkeit
    return STUFEN[max(STUFEN.index("leicht"), STUFEN.index(schwierigkeit) - schritte)]


def _nicht_genutzt(spieler, item_id: str) -> None:
    """Sagt dem Besitzer privat, warum sein passendes Werkzeug im Beutel blieb (der Bonus lag schon so hoch)."""
    spieler.meldungen.append(f"{ITEMS[item_id]['name']} blieb im Beutel: Der Bonus liegt schon so hoch, es würde nichts bringen.")


def _eingesetzt(spieler, item_id: str) -> None:
    """Meldet dem Besitzer privat, dass sein Werkzeug eingesetzt wurde und was es brachte."""
    item = ITEMS[item_id]
    spieler.meldungen.append(f"{item['name']} eingesetzt: +{item.get('bonus', 0)} auf die Probe. Es ist jetzt verbraucht.")


def werkzeug_fuer(art: str, spieler: list, tags: list | tuple = ()) -> tuple | None:
    """Sucht das erste passende Werkzeug mit Bonus im Beutel der Spieler: (Spieler, Platz, Item-ID) oder None.

    Hat ein Werkzeug "nur_bei" (z. B. "feuer"), greift es nur bei Proben mit diesem Kennzeichen in "tags".
    """
    ziel = WERKZEUG_ARTEN.get(art, art)
    for p in spieler:
        for platz, item_id in enumerate((p.status or {}).get("inventar", [])):
            item = ITEMS.get(item_id, {})
            if item.get("art") == "werkzeug" and item.get("probe") == ziel and item.get("nur_bei", None) in (None, *tags):
                return p, platz, item_id
    return None


def probe_vorbereiten(room, definition: dict, probe_id: int) -> dict | None:
    """Bereitet eine Probe vor und bestimmt, wer würfelt.

    definition: {"art", "schwierigkeit", "ziele": {...}, "modus": "gruppe"|"einzel", "wichtig": bool}
    - gruppe: der Host würfelt, es zählt der beste Bonus der Gruppe
    - einzel: ein Spieler (zufällig) würfelt selbst mit seinem eigenen Bonus
    - alle: Gefahr für alle, jeder würfelt selbst; bestanden, wenn mindestens die Hälfte (aufgerundet) Erfolg hat
    Schlüssel mit "_" sind geheim und werden nicht an die Clients gesendet.
    """
    kandidaten = [p for p in room.players.values() if p.socket is not None and p.klasse]
    if not kandidaten or definition.get("schwierigkeit") not in DC_TABLE:
        return None
    schwierigkeit = schwierigkeit_senken(definition["schwierigkeit"], room.flags, definition.get("senkt_bei", []))
    art = definition["art"]
    modus = definition.get("modus", "gruppe")
    if modus == "alle":
        return {
            "id": probe_id, "art": art, "modus": "alle", "status": "wartet", "dc": DC_TABLE[schwierigkeit],
            "wer": None, "wer_id": None, "klasse": None, "bonus_von": None, "werkzeug": None,
            "dauer": DAUER_LANG if definition.get("wichtig") else DAUER_KURZ,
            "wuerfe": [{"id": p.id, "name": p.name, "status": "wartet"} for p in kandidaten],
            "_spieler": {p.id: p for p in kandidaten}, "_schwierigkeit": schwierigkeit,
            "_ziele": definition["ziele"], "_tags": definition.get("tags", []),
        }
    if modus == "einzel":
        wer = random.choice(kandidaten)
        bonus, bonus_von = bonus_fuer(art, wer.klasse), None
    else:
        wer = next((p for p in kandidaten if p.id == room.host_id), kandidaten[0])
        beste = max(kandidaten, key=lambda p: bonus_fuer(art, p.klasse))
        bonus = bonus_fuer(art, beste.klasse)
        bonus_von = beste.klasse if bonus else None
    # Werkzeug: Der höchste Bonus zählt (nicht addiert). Es wird nur verbraucht, wenn es wirklich hilft.
    werkzeug = werkzeug_fuer(art, [wer] if modus == "einzel" else kandidaten, definition.get("tags", []))
    werkzeug_name = None
    if werkzeug and ITEMS[werkzeug[2]].get("bonus", 0) > bonus:
        bonus, bonus_von = ITEMS[werkzeug[2]]["bonus"], None
        werkzeug_name = ITEMS[werkzeug[2]]["name"]
    else:
        if werkzeug:
            _nicht_genutzt(werkzeug[0], werkzeug[2])
        werkzeug = None
    return {
        "id": probe_id, "art": art, "modus": modus, "status": "wartet",
        "dc": DC_TABLE[schwierigkeit], "werkzeug": werkzeug_name, "_werkzeug": werkzeug,
        "wer": wer.name, "wer_id": wer.id, "klasse": wer.klasse, "bonus_von": bonus_von,
        "dauer": DAUER_LANG if definition.get("wichtig") else DAUER_KURZ,
        "_schwierigkeit": schwierigkeit, "_bonus": bonus,
        "_ziele": definition["ziele"],
    }


def _wuerfeln_alle(probe: dict, spieler) -> None:
    """Würfelt für einen Spieler einer Probe "alle"; wenn alle gewürfelt haben, steht das Gruppenergebnis fest."""
    eintrag = next((e for e in probe["wuerfe"] if e["id"] == spieler.id and e["status"] == "wartet"), None)
    if eintrag is None:
        return
    bonus = bonus_fuer(probe["art"], spieler.klasse)
    werkzeug = werkzeug_fuer(probe["art"], [spieler], probe.get("_tags", []))
    if werkzeug and ITEMS[werkzeug[2]].get("bonus", 0) > bonus:
        bonus = ITEMS[werkzeug[2]]["bonus"]
        spieler.status["inventar"].pop(werkzeug[1])
        _eingesetzt(spieler, werkzeug[2])
    elif werkzeug:
        _nicht_genutzt(spieler, werkzeug[2])
    ergebnis = check(probe["_schwierigkeit"], bonus=bonus)
    eintrag.update({"status": "gewuerfelt", "wurf": ergebnis.roll.nat, "bonus": ergebnis.bonus,
                    "summe": ergebnis.final_total, "ergebnis": ergebnis.outcome})
    if any(e["status"] == "wartet" for e in probe["wuerfe"]):
        return
    erfolge = sum(1 for e in probe["wuerfe"] if e["ergebnis"] == "success")
    noetig = -(-len(probe["wuerfe"]) // 2)
    urteil = "success" if erfolge >= noetig else "fail"
    probe.update({"status": "gewuerfelt", "ergebnis": urteil, "erfolge": erfolge, "noetig": noetig,
                  "ziel": probe["_ziele"].get(urteil) or probe["_ziele"]["success"]})


def probe_wuerfeln(probe: dict, spieler=None) -> None:
    """Würfelt die vorbereitete Probe und trägt das Ergebnis ein (Status "gewuerfelt").

    Ein genutztes Werkzeug verbraucht sich dabei (einmalig, siehe item.json).
    Bei einer Probe "alle" würfelt nur der übergebene Spieler für sich.
    """
    if probe.get("modus") == "alle":
        _wuerfeln_alle(probe, spieler)
        return
    werkzeug = probe.get("_werkzeug")
    if werkzeug:
        spieler, platz, item_id = werkzeug
        inventar = spieler.status["inventar"]
        if platz < len(inventar) and inventar[platz] == item_id:
            inventar.pop(platz)
            _eingesetzt(spieler, item_id)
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
