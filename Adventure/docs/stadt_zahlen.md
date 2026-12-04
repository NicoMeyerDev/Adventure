# Stadt: Zahlen (Mechanik-Entwurf, zur Freigabe durch Nico)

Basis: `regeln_kurz.md`, `checks.py` (`DC_TABLE`), `proben.json`. W20 + bester Bonus (max +2), Nat 20 Erfolg, Nat 1 Fehlschlag, Teilerfolg 1 bis 2 unter der Schwierigkeit. Der Pfad ist der langsame, hinweisreiche Weg: kein Kampf, kein Gold, keine Pflicht. Alles ist ablehnbar, Umkehren zur Kreuzung kostet nichts.

## Aufbau
Hub `stadt` mit drei Orten (Markt, Kirche, Häuser), je einmal besuchbar (`<ort>_besucht` blendet die Option aus). Im Ort sind Nebenaufgabe und Seiten-Optionen frei in jeder Reihenfolge wählbar, danach "weitergehen" zurück zum Hub. Aus dem Hub: Umkehren (Kreuzung) oder Weiterziehen (`stadt_abschied`, dann `lager`).

## a) Proben (Erfolg / Teilerfolg / Fehlschlag in %)
Alle Gruppenproben (Host würfelt, bester Bonus der Gruppe zählt).

| Aufgabe | Probe | Schw. | ohne Bonus | mit +2 bei | Bonus-Klasse |
|---|---|---|---|---|---|
| Brot (Markt): Karren finden | `wahrnehmung` | leicht 10 | 55/10/35 | 65/10/25 | Waldläufer |
| Glocke (Kirche): Turm bei Nacht | `willenskraft` | normal 12 | 45/10/45 | 55/10/35 | Krieger, Priester |
| Kind (Häuser) a): ruhig wegführen | `willenskraft` | normal 12 | 45/10/45 | 55/10/35 | Krieger, Priester |
| Kind (Häuser) b): Brunnen prüfen | `wissen` | normal 12 | 45/10/45 | 55/10/35 | Zauberer, Hexenjäger |
| Dieb-Hinweis (Häuser): Wahres heraushören | `wahrnehmung` | leicht 10 | 55/10/35 | 65/10/25 | Waldläufer |
| Klassenoption Dieb (Markt): Beutel | `geschick` | normal 12 | 45/10/45 | 55/10/35 | Dieb |
| Klassenoption Zauberer (Kirche): Altarrunen | `wissen` | normal 12 | 45/10/45 | 55/10/35 | Zauberer, Hexenjäger |
| Klassenoption Hexenjäger (Häuser) | keine Probe, reiner Hinweis | | | | |

Die drei Klassenoptionen sind nur sichtbar, wenn die Klasse in der Gruppe ist, und kosten bei Misserfolg nichts. Kein Hinweis auf Klassenpassung im Text.

## b) Folgen und Belohnungen
| Aufgabe | Erfolg | Teilerfolg | Fehlschlag |
|---|---|---|---|
| Brot | Heiltrank (Würfler) + `lager_eisen_hinweis` | nur `lager_eisen_hinweis` | nichts |
| Glocke | `stimmen_gewarnt` | `stimmen_gewarnt`, Würfler -1 Leben | Würfler -1 Leben + Makel `grosse_ohren` (3 Szenen), kein Hinweis |
| Kind | `kind_gerettet` + Hinweis im Text (a oder b) | `kind_gerettet`, kein Hinweis | `kind_zurueckgelassen` |
| Dieb-Hinweis | klar: `weg_mitte_offen` | vage: nur Text | falsch: `dieb_hinweis_falsch` (Brücke/Fluss) |
| Dieb (Klasse) | Hinweis `markt_beute` | keine Folge | keine Folge |
| Zauberer (Klasse) | Hinweis `runen_gelesen` | keine Folge | keine Folge |

Keine Gegenstände außer dem einen Heiltrank: In `item.json` gibt es kein Öl und keine Fackel, daher bei der Glocke ein Hinweis statt Item. Der Rätseltrank bleibt der Händler-Entschädigung vorbehalten. Der Trank geht an den Würfler (wie beim Händler).

## c) Leben
Einziger Lebensverlust im Pfad ist die Glocke: höchstens -1, nur beim Würfler, nie unter 1 (`_heilen`). Erwartet beim Würfler der Glocke: ohne Bonus 0,55, mit +2 0,45 Leben. Auf die Gruppe gerechnet deutlich unter 1 pro Spieler, Obergrenze 1 (Soll: unter 2). Alles andere kostet kein Leben.

## d) Merkpunkte
| Merkpunkt | Gesetzt von | Wirkung |
|---|---|---|
| `stadt_besucht` | Szene `stadt` | Ankunft |
| `stadt_zurueck` | Umkehren | Rückkehr zur Kreuzung |
| `markt_besucht`, `kirche_besucht`, `haeuser_besucht` | "weitergehen" im Ort | blendet die Ort-Option im Hub aus |
| `brot_abgelehnt`, `brot_erledigt` | Bäcker | blendet die Aufgabe aus |
| `lager_eisen_hinweis` | Brot (Erfolg/Teilerfolg) | für `lager` |
| `markt_beute`, `markt_beute_versucht` | Dieb am Markt | Hinweis (Eisennägel) |
| `geistlicher_gewarnt` | Geistlicher | Warnung vor Stimmen |
| `runen_gelesen`, `runen_versucht` | Zauberer am Altar | Hinweis |
| `glocke_abgelehnt`, `glocke_erledigt`, `stimmen_gewarnt` | Glocke | Hinweis auf die Stimmen im Tal |
| `dieb_hinweis`, `dieb_hinweis_falsch`, `weg_mitte_offen` | Dieb in den Häusern | Mittelweg freigeschaltet bei klarem Hinweis (wie `kreuzung_mitte_entdeckt`) |
| `haeuser_witterung` | Hexenjäger | Hinweis |
| `kind_gerettet`, `kind_zurueckgelassen` | Kind | Ausgang der Nebenaufgabe |

## Entscheidungen für Nico
1. Die Glocke kostet im Fehlschlag Makel plus 1 Leben, der Hinweis entfällt dann. Passt das?
2. Der Dieb gibt je nach Probe klar/vage/falsch; nur "klar" öffnet den Mittelweg.
3. Heiltrank für den Würfler allein (wie beim Händler) oder für alle?
