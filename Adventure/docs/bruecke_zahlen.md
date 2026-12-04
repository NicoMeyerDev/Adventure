# Brücke: Zahlen (Mechanik-Entwurf, zur Freigabe durch Nico)

Basis: `regeln_kurz.md`, `aufbruch_zahlen.md`. W20 + bester Bonus (max +2), Nat 20 Erfolg, Nat 1 Fehlschlag, Teilerfolg 1 bis 2 unter der Schwierigkeit. Der Pfad kennt nur Gefahr: kein Handel, keine Nebenaufgabe, kein Monster. Jeder Ausgang führt ins Lager, nie eine Sackgasse, niemand fällt aus.

## a) Proben (Erfolg / Teilerfolg / Fehlschlag in %)

| Weg | Probenart | Schw. | ohne Bonus | mit +2 | Bonus-Klasse (verdeckt, nicht erklärt) |
|---|---|---|---|---|---|
| Schnell hinüber | `geschick` | normal 12 | 45/10/45 | 55/10/35 | Dieb |
| Gemeinsam sichern | `standhalten` | normal 12 | 45/10/45 | 55/10/35 | Bollwerk |
| Lage prüfen | `wahrnehmung` | leicht 10 | 55/10/35 | 65/10/25 | Waldläufer |
| Sicherer Weg (nach gutem Prüfen) | `geschick` | leicht 10 | 55/10/35 | 65/10/25 | Dieb |
| Trotzdem (nach schlechtem Prüfen) | `geschick` | normal 12 | 45/10/45 | 55/10/35 | Dieb |

Drei Wege mit gleicher Schwierigkeit, aber verschiedener Probenart: Jede Gruppe hat einen Weg mit Bonus-Chance, ohne dass ihr gesagt wird, warum. Ohne passende Klasse bleibt es spielbar (45 % Erfolg, nie eine Sackgasse).

Das Prüfen kostet Zeit (`zeit_verloren`), bringt aber bei Erfolg die leichte Probe (Gesamtchance auf glatten Erfolg etwa 0,55 x 0,55 + 0,45 x 0,45 = 51 %, also nur wenig besser als direkt, dafür sinkt der Fehlschlag auf etwa 0,55 x 35 + 0,45 x 45 = 40 %; es ist eine Abwägung, kein klarer Gewinn).

## b) Folgen

| Ausgang | Folge |
|---|---|
| Erfolg | Alle kommen sicher hinüber, kein Leben-Verlust. |
| Teilerfolg | Es knackt bedrohlich, der Würfler verliert 1 Leben (Splitter, Sturz aufs Knie). |
| Fehlschlag | Der Würfler bricht durchs Brett und wird von einem anderen gerettet: 2 Leben Verlust (nie unter 1), keine Ausfälle. Merkpunkt `bruecke_gerettet`. |

Alle Ausgänge führen in die Szene `lager`. Rückkehr zur Kreuzung ist jederzeit ohne Strafe möglich (Merkpunkt `bruecke_zurueck`).

## c) Erwarteter Leben-Verlust

Direkt (45/10/45), 1 Verlust-Ziel pro Probe, Verteilung auf den Würfler: Erwartungswert je Probe 0,10 x 1 + 0,45 x 2 = 1,0 Leben in der Gruppe. Bei 3 Spielern etwa 0,33 pro Spieler, bei 1 Spieler 1,0. Mit Bonus oder leichter Probe darunter. Der Verlust liegt klar unter 2 pro Spieler (Maximum im Einzelfall: 2 für den Gestürzten). Gedeckt durch Heiltrank und Rast.

## d) Merkpunkte

`bruecke_gewagt` (Erfolg, Teilerfolg oder Fehlschlag), `bruecke_gerettet` (nur Fehlschlag), `bruecke_lager` (alle Wege ins Lager), `bruecke_geprueft` (Lage geprüft), `bruecke_zurueck` (umgekehrt), `zeit_verloren` (nach dem Prüfen).

## e) Hinweise

- Klassen-Zuordnung steckt nur in `proben.json` (Dieb: Geschick, Bollwerk: Standhalten, Waldläufer: Wahrnehmung), keine eigenen Klassenoptionen, damit die Gruppe keine Synergien erfährt.
- Beschwörer/Priester "spüren etwas am Wasser" ist nicht umgesetzt (bräuchte klassenabhängigen Text, also Code). Vorschlag für später.
- Bei 1 Spieler gibt es keinen Retter; der Text spricht von "einem anderen" und "ihr". Offen, ob ein Solo-Text gewünscht ist.

## Entscheidungen für Nico
1. Drei Wege (schnell/sichern/prüfen) mit normal 12 und Prüfen leicht 10? Vorschlag: ja.
2. Verluste 1 (Teilerfolg) und 2 (Fehlschlag) für den Würfler? Vorschlag: ja.
