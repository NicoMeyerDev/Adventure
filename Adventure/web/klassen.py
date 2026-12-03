"""Klassenliste für die Klassenwahl: Namen und Kurzbeschreibungen aus data/classes.json."""
import json
from pathlib import Path

CLASSES_FILE = Path(__file__).parent.parent / "data" / "classes.json"

IMG_DIR = Path(__file__).parent / "static" / "img" / "klassen"
IMG_URL = "/static/img/klassen"
SLUG = {"Waldläufer": "waldlaeufer"}

# Klassen, die schon wählbar sind, aber noch nicht in data/classes.json stehen.
ZUSATZ = {"Bollwerk": "Ein eiserner Schild, der Hiebe auffängt."}


def _slug(name: str) -> str:
    """Gibt den Dateinamen-Teil einer Klasse zurück (ohne Umlaute, klein)."""
    return SLUG.get(name, name.lower())


def class_list() -> list[dict]:
    """Gibt alle wählbaren Klassen mit Teaser, Icon und optionaler Detailkarte zurück."""
    with CLASSES_FILE.open(encoding="utf-8") as f:
        data = json.load(f)
    names = list(data) + [name for name in ZUSATZ if name not in data]
    result = []
    for name in names:
        slug = _slug(name)
        karte = IMG_DIR / f"{slug}-karte.jpg"
        result.append({
            "name": name,
            "teaser": data.get(name, {}).get("kurzbeschreibung") or ZUSATZ.get(name, ""),
            "icon": f"{IMG_URL}/{slug}.jpg",
            "karte": f"{IMG_URL}/{slug}-karte.jpg" if karte.exists() else None,
        })
    return result


def is_valid_class(name: object) -> bool:
    """True, wenn name eine bekannte Klasse ist."""
    return isinstance(name, str) and any(c["name"] == name for c in class_list())
