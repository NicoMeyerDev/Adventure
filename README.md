# 🕯️ Schattenmondtal

Schattenmondtal ist ein Dark-Fantasy-Text-Adventure im Stil von DnD, gespielt allein oder mit bis zu 5 Spielern. Eine Partie dauert 60 bis 90 Minuten. Die Gruppe erkundet im Auftrag der Krone ein mysteriöses Tal, trifft Entscheidungen mit Folgen und stellt sich am Ende dem, was auf dem Berg wartet.

Das Spiel läuft als Web-App (PWA) im Browser, mit Bild, Erzählerstimme und einem 3D-Würfel. Der Fokus liegt auf Atmosphäre, Spannung und der Bedeutung von Entscheidungen, nicht auf Loot.

## 🧩 Spielprinzip

- **Gemeinsam am Tisch oder online:** Im Modus "online" spielt jeder am eigenen Gerät. Im Modus "lokal" zeigt ein Laptop oder TV die Szene (`/table`) und die Handys sind die Controller.
- **Abstimmen:** Vor jeder Entscheidung spricht sich die Gruppe ab, dann wählt jeder verdeckt. Die Mehrheit gewinnt, bei Gleichstand zählt die Wahl des Hosts.
- **Würfeln:** Proben laufen mit W20 + bestem Bonus der Gruppe gegen eine Schwierigkeit. Ein Teilerfolg gelingt mit Preis. Werkzeuge im Beutel geben +2 und verbrauchen sich.
- **Kämpfe:** Jeder wählt pro Runde verdeckt eine Aktion (Autoangriff, Aktive, Trank oder Ultimate). Wer am Boden liegt, setzt aus. Niemand stirbt, wer verliert, kommt später wieder zu sich.
- **Privater Status:** Leben, Ressource und Inventar sieht nur der Spieler selbst.
- **Rast:** An bestimmten Stellen kann die Gruppe rasten und Leben, Ressourcen und Ultimates auffüllen.

## 🧙 Klassen

Jede Klasse darf nur einmal pro Gruppe vorkommen. Welche Klassen gut zusammenpassen, sollen die Spieler selbst herausfinden.

| Klasse | Kurzbeschreibung |
|---|---|
| Krieger | Kämpfer, der austeilt und Schmerz aushält |
| Dieb | Schatten, flinke Finger und der Stich im Rücken |
| Zauberer | Bannt Gegner, liest Runen und zaubert Brot aus dem Nichts |
| Priester | Heilung, Schutz und geistige Stärke |
| Waldläufer | Instinkt, Wahrnehmung, Fallen und Distanz |
| Unterstützer | Taktik, Verstärkung und Hilfsmittel |
| Hexenjäger | Düsterer Jäger von Wesen, die nicht sterben wollen |
| Beschwörer | Ruft Wesen von der Schwelle |
| Bollwerk | Hält Gegner auf sich und schützt die Gruppe |

Die genauen Fähigkeiten stehen in `data/classes.json`, die Wirkung im Kampf in `data/kampf_aktionen.json`.

## 🗺️ Aufbau der Geschichte

1. Einleitung vor den Toren der Hauptstadt
2. Befragung der Rückkehrer
3. Aufbruch, Kreuzung, Händler, Dorf, Brücke und Mittelweg
4. Das verlassene Lager mit der Lichtung und dem Knappen
5. Die Ruine auf dem Berg: Aufstieg, Burghof, Hallen, Geistergeneral, Thronsaal und Kerker
6. Epilog

Die Szenen liegen als Daten (JSON) in `data/szenen/`, nicht im Code. Jede Szene hat Text, Optionen, Folgen, Bild-ID und Ton-ID.

## 🚀 Installieren und starten

Voraussetzung: Python 3.10 oder neuer.

```bash
cd Adventure
pip install -r requirements.txt
uvicorn web.app:app --reload
```

Danach im Browser `http://localhost:8000` öffnen. Für den lokalen Modus öffnet der Laptop oder TV `http://localhost:8000/table`.

**Entwickler-Szenentest:** Standardmäßig gibt es einen Button zum Testen einzelner Szenen mit frei wählbaren Merkpunkten. Der Server entscheidet per Umgebungsvariable: `SCHATTENMOND_DEV=0` beim Start schaltet den Szenentest komplett ab (Endpunkt `/api/dev/szenen` liefert dann 404, der Button erscheint nicht). Vor einem Spielabend oder Release so starten.

**Tests:**

```bash
cd Adventure
python -m unittest discover -s tests
python tests/sim_ruine.py   # Balance-Simulation der Ruine
python tools/bots.py --laeufe 100   # Bot-Spieler spielen das ganze Spiel durch (1 bis 5 Spieler)
```

## 📁 Ordnerstruktur

```
Adventure/
├── engine/    Spiellogik: Würfel, Proben, Kampf
├── story/     frühere Erzählung (Terminal-Version), Stilleitfaden
├── data/      Klassen, Items, Gegner, Szenen (JSON)
├── web/       Server (FastAPI), Räume, Status, Proben und Frontend (web/static)
├── utils/     Hilfsfunktionen
├── docs/      Regeln und Zahlen je Kapitel (Mechanik)
├── assets/    Bild- und Tonprompts für Szenen und Erzähler
├── tests/     automatische Tests und Balance-Simulation
├── tools/     Bot-Spieler zum automatischen Durchspielen
└── agents/    Rollen-Dateien der Agenten
```

Die Regeln stehen in `docs/regeln_kurz.md`, die Zahlen je Kapitel in den übrigen Dateien in `docs/`.

## 🤝 Zusammenarbeit

Das Projekt entsteht mit mehreren Rollen (Agenten): Code, Reviewer, Story, Git, Klassen, Mechanik und Todo. Jede hält sich an ihre Grenzen, die Regeln stehen in `CLAUDE.md` und `agents/`. Gemergt wird ausschließlich von Nico, jede Aufgabe hat einen eigenen Branch.

## 🔭 Ausblick

- Bilder und Erzählerton für die neuen Szenen
- Klassenkarten im einheitlichen Stil
- Schwierigkeitsgrade
- Tisch-Ansicht für den Kampf
- Fortsetzung der Geschichte nach der Ruine
