# CLAUDE.md (gemeinsame Projektregeln)

**Projekt:** Schattenmondtal ist ein Dark-Fantasy-Text-Adventure im Stil von DnD, geschrieben in Python. Es soll als Web-App (PWA) mit Bild und Ton laufen. Gespielt wird allein oder mit bis zu 5 Spielern, die Spielzeit liegt bei 60 bis 90 Minuten. Das Ziel ist eine packende Geschichte mit Entscheidungen, Folgen und Konsequenzen, die Lust auf mehr macht und erweiterbar bleibt.

**Ordnerstruktur:**

- `engine/` Spiellogik (Würfel, Proben, Zustand)
- `story/` Erzählung und Szenen
- `data/` Klassen, Items, Szenendaten (JSON)
- `web/` Web-Schicht und Frontend
- `utils/` Hilfsfunktionen
- `assets/prompts/bild/` Bildprompts, `assets/prompts/ton/` Tonprompts (Erzähler), später auch die Bilder
- `agents/` die Rollen-Dateien

**Agenten:** Code, Reviewer, Story, Git, Klassen, Mechanik, Todo. Jeder Agent hält sich an seine Grenzen und fasst nur seinen Bereich an.

**Gemeinsame Regeln:**

- Nico gibt Aufgaben vor und entscheidet. Gemergt wird ausschließlich von Nico, manuell.
- Niemand arbeitet direkt auf `main`. Jede Aufgabe bekommt einen eigenen Branch.
- Auffälligkeiten, die nicht zur aktuellen Aufgabe gehören, werden nicht selbst behoben, sondern als GitHub-Issue mit dem Label `agent-fund` gemeldet: kurzer Titel, Beschreibung mit Fundort, Lösungsvorschlag.
- Antworten an Nico sind kurz und klar. Bei unklaren Aufgaben wird einmal gezielt nachgefragt.
- Story-Inhalte liegen als Daten (JSON) im Szenenformat mit Text, Optionen, Folgen, Bild-ID und Ton-ID, nicht fest im Code.
- Die Gruppe darf nie erfahren, welche Klassen gut zusammenpassen. Das sollen die Spieler selbst herausfinden.
