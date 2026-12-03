# Händler und Gauner: Zahlen (Mechanik-Vorschlag, Entwurf, nicht freigegeben)

Basis: `regeln_kurz.md`, `aufbruch_zahlen.md`, `item.json`. Einzelprobe `willenskraft`, leicht (10): ohne Bonus 55/10/35, mit +2 (Krieger, Priester, Bollwerk) 65/10/25 (Erfolg/Teilerfolg/Fehlschlag in %).

## a) Schweineschwanz
Ein harmloses Kuriosum: kein Wert in der Engine, nur 1 Inventarplatz. Der Platz ist der Preis, also kann man ihn wegwerfen oder an andere reichen (wie jeden Gegenstand). Mini-Nutzen nur über die Story: Merkpunkt `hat_schweineschwanz`, eine spätere Szene darf ihn prüfen (z. B. Wirt oder Tier reagiert, +2 auf eine Überzeugen-Probe). Das ist kein Regelbonus, damit nichts verbucht werden muss.

Eintrag für `item.json` (Nico/Code-Agent):
```json
"schweineschwanz": {"name": "Schweineschwanz", "art": "gegenstand",
                    "text": "Rosa, ringelig und leider echt. Der Händler schwört, er bringe Glück."}
```
`art: "gegenstand"`: nicht benutzbar, kein Effekt, kein Heilwert.

## b) Kosten bei Fehlschlag
Nein, kein Leben-Verlust. Begründung: Die Probe ist optional und leicht, 35 % ohne Bonus würden sonst Leben für eine Nebenszene kosten, und der Trank-Einsatz soll Spaß machen, nicht strafen. Der Preis ist der blockierte Platz (4 Plätze sind knapp) und der Spott, beides genug. Teilerfolg wie Erfolg (Heiltrank, heilt 4). Ohne Probe lehnt der Spieler ab, nichts passiert.

## c) Würfel-Neuwurf (nicht bestätigt, Idee aus `aufbruch_zahlen.md` b)
Nach einer Probe (nicht im Kampf) erscheint am Ergebnis ein Knopf "Würfel des Schicksals". Der Server prüft `hat_wuerfel` und `wuerfel_genutzt`, würfelt neu und nimmt das bessere der beiden Ergebnisse. Danach ist der Knopf für die ganze Gruppe ausgegraut (`wuerfel_genutzt = true`), beim Kapitelwechsel wird er auf `false` zurückgesetzt. Der Neuwurf gilt nur für die zuletzt gewürfelte Probe und wird nur angeboten, solange diese Probe auf dem Bildschirm steht.
