# Brücke: Zahlen (Mechanik-Entwurf, zur Freigabe durch Nico)

Basis: `regeln_kurz.md`, `checks.py` (`DC_TABLE`). W20 + bester Bonus (max +2), Nat 20 Erfolg, Nat 1 Fehlschlag, Teilerfolg 1 bis 2 unter der Schwierigkeit. Der Pfad kennt nur Gefahr: kein Handel, keine Nebenaufgabe, kein Monster.

## Aufbau
Szene `bruecke` hat drei Optionen: Umkehren (ohne Strafe), Brücke prüfen, Brücke direkt überqueren. Beide Proben führen bei Erfolg zu `lager`, sonst zur Einbruchsszene `bruecke_fehl` und von dort zurück zur Kreuzung. Nach dem Prüfen (`bruecke_geprueft`) ist "direkt überqueren" ausgeblendet.

## Chancen
Gewünscht waren ca. 10 %. Dafür gibt es die neue Stufe "aussichtslos" (DC 19, 10 % ohne Bonus). Teilerfolg und Fehlschlag führen beide in `bruecke_fehl`.

| Weg | Probenart | Schw. | Erfolg ohne Bonus | Erfolg mit +2 | Bonus-Klasse (verdeckt) |
|---|---|---|---|---|---|
| Prüfen | `wahrnehmung` | aussichtslos 19 | 10 % | 20 % | Waldläufer |
| Direkt | `geschick` | aussichtslos 19 | 10 % | 20 % | Dieb |

Hinweis: Ohne Bonus 10 % (Wurf 19 bis 20), mit +2 (Wurf 17 bis 20) 20 %.

## Folgen
- Erfolg: Gruppe kommt hinüber, Ziel `lager`.
- Fehlschlag (Teilerfolg ebenso): Wer vorangeht, bricht durchs Brett, findet Halt und kommt mit dem Schreck davon. Kein Lebensverlust, kein Ausfall. Die Gruppe kehrt zur Kreuzung zurück. Der Text funktioniert auch solo.
- Leben-Verlust im Pfad: 0.

## Merkpunkte
`bruecke_geprueft` (setzt die Option Prüfen), `bruecke_gewagt` (setzt die Option Direkt), `bruecke_gerettet` (Einbruch), `bruecke_lager` (Erfolg), `bruecke_zurueck` (Umkehren oder zurück nach dem Einbruch).
Bei Rückkehr zur Brücke bleibt "direkt überqueren" nach einem Prüfen ausgeblendet.
