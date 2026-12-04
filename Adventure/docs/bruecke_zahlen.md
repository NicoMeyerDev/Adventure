# Brücke: Zahlen (Mechanik-Entwurf, zur Freigabe durch Nico)

Basis: `regeln_kurz.md`, `checks.py` (`DC_TABLE`). W20 + bester Bonus (max +2), Nat 20 Erfolg, Nat 1 Fehlschlag, Teilerfolg 1 bis 2 unter der Schwierigkeit. Der Pfad kennt nur Gefahr: kein Handel, keine Nebenaufgabe, kein Monster.

## Aufbau
Szene `bruecke` hat drei Optionen: Umkehren (ohne Strafe), Brücke prüfen, Brücke direkt überqueren. Beide Proben führen bei Erfolg zu `lager`, sonst zur Einbruchsszene `bruecke_fehl` und von dort zurück zur Kreuzung. Nach dem Prüfen (`bruecke_geprueft`) ist "direkt überqueren" ausgeblendet.

## Chancen
Gewünscht waren ca. 10 %. Die Tabelle kennt nur 17 (20 %) und 18 (15 %), darum gilt "extrem" (DC 18), die nächste Stufe. Teilerfolg und Fehlschlag führen beide in `bruecke_fehl`.

| Weg | Probenart | Schw. | Erfolg ohne Bonus | Erfolg mit +2 | Bonus-Klasse (verdeckt) |
|---|---|---|---|---|---|
| Prüfen | `wahrnehmung` | extrem 18 | 15 % | 25 % | Waldläufer |
| Direkt | `geschick` | extrem 18 | 15 % | 25 % | Dieb |

Hinweis: Ohne Bonus 15 % (Nat 20, 18, 19). Mit +2 (Wurf 16 bis 20) sind es 25 %, also deutlich über dem Wunsch. Soll der Bonus hier nicht wirken, bräuchte es einen Code-Eingriff (z. B. DC 19). Teilerfolg (nur Wurf 16, 17 ohne Bonus) zählt wie Fehlschlag.

## Folgen
- Erfolg: Gruppe kommt hinüber, Ziel `lager`.
- Fehlschlag (Teilerfolg ebenso): Wer vorangeht, bricht durchs Brett, findet Halt und kommt mit dem Schreck davon. Kein Lebensverlust, kein Ausfall. Die Gruppe kehrt zur Kreuzung zurück. Der Text funktioniert auch solo.
- Leben-Verlust im Pfad: 0.

## Merkpunkte
`bruecke_geprueft` (setzt die Option Prüfen), `bruecke_gewagt` (setzt die Option Direkt), `bruecke_gerettet` (Einbruch), `bruecke_lager` (Erfolg), `bruecke_zurueck` (Umkehren oder zurück nach dem Einbruch).
Bei Rückkehr zur Brücke bleibt "direkt überqueren" nach einem Prüfen ausgeblendet.
