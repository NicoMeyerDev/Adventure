"""Klassenliste für die Klassenwahl: Namen aus data/classes.json plus kurze Teaser."""
import json
from pathlib import Path

CLASSES_FILE = Path(__file__).parent.parent / "data" / "classes.json"

# Kurze Teaser aus der README; verraten bewusst nichts über Zusammenspiel der Klassen.
TEASER = {
    "Krieger": "Schmerz, Standhaftigkeit, Schutz der Gruppe",
    "Schurke": "Heimlichkeit, Täuschung, gezielte Angriffe",
    "Magier": "Magie, Kontrolle, arkane Macht",
    "Priester": "Schutz, Heilung, geistige Stärke",
    "Waldläufer": "Instinkt, Wahrnehmung, Fallen & Distanz",
}


def class_list() -> list[dict]:
    """Gibt alle wählbaren Klassen als Liste aus Name und Teaser zurück."""
    with CLASSES_FILE.open(encoding="utf-8") as f:
        names = json.load(f)
    return [{"name": name, "teaser": TEASER.get(name, "")} for name in names]


def is_valid_class(name: object) -> bool:
    """True, wenn name eine bekannte Klasse ist."""
    return isinstance(name, str) and any(c["name"] == name for c in class_list())
