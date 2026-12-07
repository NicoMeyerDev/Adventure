"""Lädt Szenen aus data/szenen/<id>.json (Text, Absätze, Bild-ID, Ton-ID)."""
import json
import re
from pathlib import Path

SZENEN_DIR = Path(__file__).resolve().parent.parent / "data" / "szenen"
ID_MUSTER = re.compile(r"^[a-z0-9_]{1,40}$")


def load_scene(scene_id: str) -> dict | None:
    """Gibt die Szene als Dict zurück oder None, wenn es sie nicht gibt."""
    if not ID_MUSTER.match(scene_id):
        return None
    path = SZENEN_DIR / f"{scene_id}.json"
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def visible_options(scene: dict, flags: list[str], klassen: set[str] | None = None) -> list[dict]:
    """Optionen der Szene, die laut Merkpunkten und Klassen der Gruppe sichtbar sind.

    - verborgen_wenn: ein Merkpunkt (Text oder Liste) blendet die Option aus
    - verborgen_wenn_eines_von: eine Liste von Merkpunkten, einer genügt zum Ausblenden
    - sichtbar_wenn: Liste von Merkpunkten, alle müssen gesetzt sein
    - nur_klasse: nur sichtbar, wenn ein verbundener Spieler diese Klasse hat
    - nicht_klasse: nur sichtbar, wenn kein verbundener Spieler diese Klasse hat
    """
    sichtbar = []
    for o in scene.get("optionen", []):
        einzeln = o.get("verborgen_wenn") or []
        versteckt = [einzeln] if isinstance(einzeln, str) else list(einzeln)
        versteckt += o.get("verborgen_wenn_eines_von", [])
        if any(f in flags for f in versteckt):
            continue
        if not all(f in flags for f in o.get("sichtbar_wenn", [])):
            continue
        if o.get("nur_klasse") and o["nur_klasse"] not in (klassen or set()):
            continue
        if o.get("nicht_klasse") and o["nicht_klasse"] in (klassen or set()):
            continue
        sichtbar.append(o)
    return sichtbar


def paragraph_count(scene_id: str) -> int:
    """Anzahl der Absätze einer Szene (0, wenn sie fehlt)."""
    scene = load_scene(scene_id)
    return len(scene["absaetze"]) if scene else 0


# Szenen, die in der Dev-Liste VOR einer Anker-Szene stehen sollen (Anker -> Szenen-IDs in Reihenfolge)
VOR_ANKER = {
    "kreuzung": ["kreuzung_haendler", "kreuzung_haendler_gut", "kreuzung_haendler_schlecht"],
}


def _ziele(data: dict) -> list[str]:
    """Alle Zielszenen einer Szene in der Reihenfolge ihres Auftretens (Optionen "ziel", Proben und Kämpfe "ziele")."""
    ziele: list[str] = []
    for option in data.get("optionen", []):
        if option.get("ziel"):
            ziele.append(option["ziel"])
        ziele.extend((option.get("probe") or {}).get("ziele", {}).values())
        ziele.extend((option.get("kampf") or {}).get("ziele", {}).values())
    return ziele


def _spielreihenfolge(daten: dict[str, dict]) -> list[str]:
    """Szenen-IDs in Spielreihenfolge: ab START_SZENE dem Graphen folgen.

    Eine Szene wird direkt gefolgt von ihren noch unbekannten Zielen (Folge-Szenen wie _erfolg/_teil/_fehl),
    danach wird jedes dieser Ziele weiterverfolgt. Nicht erreichbare Szenen kommen alphabetisch ans Ende.
    Ausnahme: Szenen aus VOR_ANKER werden direkt vor ihre Anker-Szene gesetzt.
    """
    from web.app import START_SZENE  # Import hier, um einen Zirkelbezug zu vermeiden

    reihenfolge: list[str] = []

    def besuche(szene_id: str) -> None:
        kinder = []
        for ziel in _ziele(daten[szene_id]):
            if ziel in daten and ziel not in reihenfolge and ziel not in kinder:
                kinder.append(ziel)
        reihenfolge.extend(kinder)
        for kind in kinder:
            besuche(kind)

    for start in [START_SZENE, *sorted(daten)]:
        if start in daten and start not in reihenfolge:
            reihenfolge.append(start)
            besuche(start)
    for anker, vorgezogen in VOR_ANKER.items():  # feste Ausnahme: diese Szenen vor ihren Anker setzen
        vorgezogen = [i for i in vorgezogen if i in reihenfolge]
        if anker in reihenfolge:
            reihenfolge = [i for i in reihenfolge if i not in vorgezogen]
            pos = reihenfolge.index(anker)
            reihenfolge[pos:pos] = vorgezogen
    return reihenfolge


def dev_uebersicht() -> dict:
    """Übersicht für den Entwickler-Szenentest: Szenen nach ID-Präfix gruppiert, plus alle Merkpunkte.

    Gruppen und Szenen stehen in Spielreihenfolge (laufende Nummer "nr"); Merkpunkte stammen aus
    "setzt" der Szenen und ihrer Optionen und sind alphabetisch sortiert.
    """
    daten = {path.stem: json.loads(path.read_text(encoding="utf-8"))
             for path in sorted(SZENEN_DIR.glob("*.json"))}
    flags: set[str] = set()
    for data in daten.values():
        flags.update(data.get("setzt", []))
        for option in data.get("optionen", []):
            flags.update(option.get("setzt", []))
    gruppen: dict[str, list[dict]] = {}
    for szene_id in _spielreihenfolge(daten):
        gruppen.setdefault(szene_id.split("_")[0], []).append(
            {"id": szene_id, "titel": daten[szene_id].get("titel", szene_id)})
    nr = 0
    for szenen in gruppen.values():  # laufende Nummer in der angezeigten Reihenfolge
        for szene in szenen:
            nr += 1
            szene["nr"] = nr
    return {"gruppen": [{"name": name, "szenen": szenen} for name, szenen in gruppen.items()],
            "flags": sorted(flags)}
