# Kampf: Mechanik-Entwurf (zur Freigabe durch Nico)

Basis: `regeln_kurz.md` Abschnitt 4 (Kampf, bereits freigegeben), `checks.py`, `status.json`, `classes.json`. Dieser Entwurf ergänzt, was zum Bauen fehlt: Szenenformat, Ablauf, Wolfsrudel und Knappe. Zahlen folgen den Formeln, nichts Neues bei Schaden und Trefferwurf.

## a) Ablauf einer Runde (für den Code-Agenten)
1. Alle Spieler wählen gleichzeitig verdeckt ihre Aktion: Autoangriff, Aktive (kostet Ressource), Gegenstand nutzen oder Ultimate. Wer nichts wählt, nutzt den Autoangriff.
2. Der Host löst in Tischreihenfolge auf: W20 + bester Bonus gegen die Schutzstufe (12). Die Anzeige nennt Treffer, Schaden und "X würfelt", keine Klassenerklärung.
3. Danach greifen die Gegner an: je einmal pro Runde, W20 ab 11 trifft, Schaden 2. Das Ziel ist zufällig unter allen Spielern und Schutzbefohlenen.
4. Am Rundenende prüft der Kampf die Bedingungen (siehe c). Rundenlimit 5.
5. Leben fällt nie unter 1 (`_heilen`, Gnade-Regel). Ein Spieler "am Boden" setzt die Runde aus, bis ihm ein Trank oder eine Heilung aufhilft.

## b) Szenenformat (Vorschlag)
Eine Szene mit Kampf ersetzt den Schlüssel `probe` an der Option durch `kampf`:
```json
"kampf": {
  "gegner": "woelfe",
  "schutzbefohlen": {"name": "Knappe", "leben": 6},
  "ziele": {"sieg": "lager_lichtung_gerettet", "flucht": "lager_lichtung_gerettet", "niederlage": "lager_lichtung_verloren"}
}
```
Gegner stehen in `data/gegner.json` (Name, Schutzstufe, Schaden, Trefferwert, Elite ja/nein). Anzahl und Leben leitet der Code aus der Spielerzahl ab. Bis der Kampf steht, bleibt in `lager_lichtung` die Gruppenprobe (Kraft, normal) als Ersatz.

## c) Ausgänge
| Ausgang | Auslöser | Ziel |
|---|---|---|
| `sieg` | alle Gegner besiegt | gerettet |
| `flucht` | Runde 5 erreicht, Knappe lebt: Das Rudel zieht ab | gerettet |
| `niederlage` | Knappe auf 0 Leben, oder alle Spieler am Boden | verloren |

Niemand stirbt. Bei "alle am Boden" gilt die Gnade-Regel: Wer aufwacht, hat 1 Leben und Ressourcen auf 0, der Knappe ist verloren.

## d) Wolfsrudel (Formeln aus Abschnitt 4)
Gegner = `max(1, aufgerundet Spieler/2)`, Gesamtleben = 2 + 5 × Spieler, gleichmäßig verteilt. Wolf: Schutzstufe 12, Treffer ab 11, Schaden 2, keine Elite.

| Spieler | Wölfe | Leben gesamt | je Wolf |
|---|---|---|---|
| 1 | 1 | 7 | 7 |
| 2 | 1 | 12 | 12 |
| 3 | 2 | 17 | 9 / 8 |
| 4 | 2 | 22 | 11 / 11 |
| 5 | 3 | 27 | 9 / 9 / 9 |

Die Story spricht deshalb von einem "Rudel", nicht von drei Wölfen.

## e) Der Knappe als Schutzbefohlener
Er hat 6 Leben und keine Aktion. Er ist ein zusätzliches Ziel im Zufallswurf der Gegner. Erwartung: Er stirbt bei 1 Spieler in rund 10 % der Kämpfe, bei 5 Spielern unter 5 %. Das ist spürbar, aber selten. Spott und Abfangen (Klassen) schützen ihn wie einen Spieler.

## f) Belohnung für die Rettung (Entscheidung der Gruppe)
| Wahl | Wirkung | Begründung |
|---|---|---|
| Mitnehmen (`knappe_begleitet`) | +1 Inventarplatz für alle (5 statt 4), dauerhaft | Er trägt mit. Dauerhaft, aber nur ein Platz, und er ist ein Risiko in der Ruine. |
| Heimschicken (`knappe_heim`) | 1 Heiltrank je Spieler | Einmalig, heilt 4. Er wird im Beutel verbraucht oder weitergereicht. |

Beide Ausgänge sind etwa gleich viel wert. Wer den Knappen verliert, bekommt nichts. Offen: Die Mitnahme sollte in der Ruine eine Folge haben (Knappe als Schutzbefohlener im Finale oder ein Moment, in dem er gefährdet ist). Das legt die Story fest.

## g) Aufgaben für den Code-Agenten
1. `engine/combat.py`: Runde, Treffer, Schaden, Ausgang. Kein Zustand außer dem Kampf selbst.
2. `data/gegner.json` mit dem Wolf.
3. `web`: Aktionsleiste (Auswahl verdeckt), Kampfanzeige (Leben der Gegner und des Knappen), Auflösung in Tischreihenfolge.
4. Neue Wirkung `plaetze` (+1 je Spieler): `WERTE["plaetze"]` ist global, es braucht einen Wert pro Spieler. Die Szene `lager_knappe_mit` trägt den Schlüssel schon.

## Entscheidungen für Nico
1. Knappe 6 Leben, Rudel nach Formel: Passt die Schwierigkeit?
2. Mitnehmen (+1 Platz für alle) gegen Heimschicken (1 Heiltrank je Spieler): Sind beide gleich verlockend?
3. Soll die Probe in `lager_lichtung` bis zum fertigen Kampf bleiben?
