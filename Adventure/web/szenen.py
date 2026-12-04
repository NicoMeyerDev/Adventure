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


def dev_uebersicht() -> dict:
    """Übersicht für den Entwickler-Szenentest: Szenen nach ID-Präfix gruppiert, plus alle Merkpunkte.

    Merkpunkte stammen aus "setzt" der Szenen und ihrer Optionen; alles ist stabil sortiert.
    """
    gruppen: dict[str, list[dict]] = {}
    flags: set[str] = set()
    for path in sorted(SZENEN_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        flags.update(data.get("setzt", []))
        for option in data.get("optionen", []):
            flags.update(option.get("setzt", []))
        gruppen.setdefault(path.stem.split("_")[0], []).append(
            {"id": path.stem, "titel": data.get("titel", path.stem)})
    return {"gruppen": [{"name": name, "szenen": gruppen[name]} for name in sorted(gruppen)],
            "flags": sorted(flags)}
