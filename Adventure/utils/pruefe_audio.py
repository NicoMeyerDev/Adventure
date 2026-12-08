"""Prüft, ob alle Ton-IDs aus den Szenen eine Datei in web/static/audio haben (und umgekehrt).

Start: python utils/pruefe_audio.py [--streng]
Ohne --streng endet das Skript immer mit Code 0 und listet nur auf; mit --streng ist
jede fehlende Datei ein Fehler (Code 1), z. B. für einen Check vor dem Release.
"""
import json
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
SZENEN = WURZEL / "data" / "szenen"
AUDIO = WURZEL / "web" / "static" / "audio"


def referenzierte_toene():
    """Liefert alle Ton-IDs aus den Absätzen der Szenen-JSONs mit der Szenendatei, in der sie stehen."""
    ergebnis = {}
    for datei in sorted(SZENEN.glob("*.json")):
        daten = json.loads(datei.read_text(encoding="utf-8"))
        for absatz in daten.get("absaetze", []):
            if absatz.get("ton"):
                ergebnis[absatz["ton"]] = datei.stem
    return ergebnis


def pruefen():
    """Gibt (fehlende Ton-IDs mit Szene, nicht referenzierte Audiodateien) zurück."""
    referenziert = referenzierte_toene()
    vorhanden = {p.stem for p in AUDIO.glob("*.mp3")}
    fehlend = {t: s for t, s in referenziert.items() if t not in vorhanden}
    verwaist = sorted(vorhanden - set(referenziert))
    return fehlend, verwaist


def main():
    """Gibt das Prüfergebnis aus und liefert den Exit-Code."""
    fehlend, verwaist = pruefen()
    print(f"Fehlende Audiodateien: {len(fehlend)}")
    for ton, szene in fehlend.items():
        print(f"  {ton}  (Szene {szene})")
    print(f"Nicht referenzierte Audiodateien: {len(verwaist)}")
    for ton in verwaist:
        print(f"  {ton}")
    return 1 if fehlend and "--streng" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
