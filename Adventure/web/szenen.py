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


def visible_options(scene: dict, flags: list[str]) -> list[dict]:
    """Optionen der Szene, die wegen gesetzter Merkpunkte nicht verborgen sind."""
    return [o for o in scene.get("optionen", [])
            if o.get("verborgen_wenn") not in flags
            and all(f in flags for f in o.get("sichtbar_wenn", []))]


def paragraph_count(scene_id: str) -> int:
    """Anzahl der Absätze einer Szene (0, wenn sie fehlt)."""
    scene = load_scene(scene_id)
    return len(scene["absaetze"]) if scene else 0
