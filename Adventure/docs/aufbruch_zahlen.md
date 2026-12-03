# Aufbruch: Zahlen (Mechanik-Vorschlag, Entwurf, nicht freigegeben)

Basis: `regeln_kurz.md` (Branch `docs/kurzregeln`), `checks.py`, `proben.json`. W20 + bester Bonus (max +2), Nat 20 immer Erfolg, Nat 1 immer Fehlschlag, Teilerfolg 1 bis 2 unter der Schwierigkeit.

## a) Proben (Erfolg / Teilerfolg / Fehlschlag in %)

Gruppenprobe, einer würfelt. "Bonus da" = Wahrscheinlichkeit, dass mindestens eine Bonus-Klasse in der Gruppe ist (9 Klassen, keine Doppelungen angenommen). Werte gerundet.

| Szene | Probe (Schlüssel in proben.json) | Schw. | 1 Spieler | 3 Spieler | 5 Spieler | Bonus-Klassen (Bonus da 1/3/5) |
|---|---|---|---|---|---|---|
| 2 Händler | Übungswurf, folgenlos (`wissen`/frei) | trivial 8 | 65/10/25 | 65/10/25 | 65/10/25 | keine |
| 3 Waldweg | `geschick` (Stamm überklettern/umgehen) | leicht 10 | 56/10/34 | 58/10/32 | 61/10/29 | Dieb (11/33/56 %) |
| 4 Eber (Platzhalter) | `willenskraft` (Stand halten) | leicht 10 | 58/10/32 | 63/10/27 | 65/10/25 | Krieger, Priester, Bollwerk (33/76/95 %) |
| 6 Kreuzung | `wahrnehmung`, optional | normal 12 | 46/10/44 | 48/10/42 | 51/10/39 | Waldläufer (11/33/56 %) |

Begründung: Kapitel 2 ist Einstieg, daher leicht (10); ohne Bonus 55/10/35, mit +2 65/10/25. Kreuzung ist optional und ohne Strafe, darum normal. Die Kreuzung darf jeder versuchen (nicht nur der Waldläufer), sonst sind 5 von 6 Gruppen ausgesperrt; Waldläufer würfelt, wenn vorhanden.

| Probe | Teilerfolg | Fehlschlag |
|---|---|---|
| Händler | keine Folge | keine Folge (Händler grinst, Würfel gibt es trotzdem) |
| Waldweg | Zeitverlust: `zeit_verloren` +1 | `zeit_verloren` +1 und der Würfler -2 Leben (Ast schlägt zurück) |
| Eber | Eber flieht, ein zufälliger Spieler -2 Leben | Eber walzt durch: jeder -2 Leben (min. 1 Leben, kein Ausfall) |
| Kreuzung | Mittlerer Weg gefunden, aber `zeit_verloren` +1 | Nur Hauptweg, keine Strafe |

`zeit_verloren` ist nur Erzählwert (Dämmerung, Kreuzung bei Schummerlicht), kostet keine Leben. Erwarteter Leben-Verlust im Kapitel: unter 3 pro Spieler, gedeckt durch Trank (4) und Rast.

## b) Magische Würfel
**"Würfel des Schicksals": einmal pro Kapitel darf die Gruppe nach einer Probe (nicht im Kampf) neu würfeln, das bessere Ergebnis zählt.** Antippen ist freiwillig, der Würfel verfällt sonst nicht (nur der Kapitel-Einsatz). Passt zur Story (Würfel beeinflussen die Welt), ersetzt keinen Klassenbonus (Bonus gilt weiter), wertet niemanden ab. Wirkung ca. +15 Punkte Erfolgschance auf eine Probe. Merkpunkt: `wuerfel_genutzt` (pro Kapitel zurücksetzen).

## c) Heiltrank
Heilt 4 Leben, einmalig, 1 Inventarplatz, außerhalb des Kampfes frei, im Kampf kostet er die Aktion, auch an andere gebbar, holt "Am Boden" zurück (2 Leben wie Kurzregeln, Trank heilt dann 4). Er ersetzt keine Ressource (Mana, Glaube usw. bleiben getrennt). Abweichung: Kurzregeln sehen 2 Gruppentränke vor, hier bekommt jeder einen (n Tränke).

## d) Rast (Szene 5)
Leben +50 % des Maximums (aufgerundet, min. 4; z. B. Zauberer 9: +5, Bollwerk 16: +8), Ressourcen voll, Priester/Zauberer verdeckt +2 Leben. Zeitlich: verbraucht den späten Nachmittag, Lager bei Dämmerung; `zeit_verloren` ändert nur den Erzähltext, nicht die Heilung. Tränke bleiben erhalten. Eine Rast im Kapitel.

## e) Eber
| Wert | 1 Spieler | 3 Spieler | 5 Spieler |
|---|---|---|---|
| Leben (2 + 5 x Spieler) | 7 | 17 | 27 |
| Schaden/Runde | 3 (Elite) | 3 | 3 |
Trefferwurf ab 11, ein Angriff pro Runde auf ein zufälliges Ziel. Flucht in Runde 4 (Rundenlimit sonst 5). Solange der Kampf fehlt: Gruppenprobe oben. Kein Spielerausfall, Leben fällt höchstens auf 1; ab Kampfsystem Gnade-Regel. Für 3 und 5 Spieler ist ein Eber mit 17/27 Leben zäh, Story könnte Frischlinge ergänzen (Formel verteilt auf 2 bzw. 3 Gegner).

## f) Merkpunkte
`hat_wuerfel` (bool), `wuerfel_genutzt` (bool, Kapitelreset), `hat_heiltrank` (pro Spieler, bool), `trank_anzahl` (int), `zeit_verloren` (0 bis 3), `eber_besiegt` (bool), `eber_schaden_erlitten` (bool), `rast_genutzt` (bool), `weg_mitte_offen` (bool).

## Entscheidungen für Nico
1. Würfel des Schicksals als "einmal pro Kapitel Probe wiederholen, besseres zählt"? Vorschlag: ja.
2. Jeder bekommt einen Heiltrank statt 2 Gruppentränke? Vorschlag: ja.
3. Kreuzung für alle offen, Waldläufer gibt +2? Vorschlag: ja.
4. Eber-Platzhalter leicht (10) mit -2 Leben bei Fehlschlag? Vorschlag: ja.
5. Eber mit 17/27 Leben bei 3/5 Spielern als ein Tier lassen oder Frischlinge? Vorschlag: Frischlinge (Story-Entscheidung).
