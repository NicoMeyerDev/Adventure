# Stadt: Zahlen (Mechanik-Entwurf, zur Freigabe durch Nico)

Basis: `regeln_kurz.md`, `checks.py` (`DC_TABLE`), `proben.json`. W20 + bester Bonus (max +2), Nat 20 Erfolg, Nat 1 Fehlschlag, Teilerfolg 1 bis 2 unter der Schwierigkeit. Der Pfad ist der langsame, hinweisreiche Weg: kein Kampf, kein Gold, keine Pflicht. Umkehren zur Kreuzung kostet nichts.

## Aufbau
Hub `stadt` mit drei Orten (Markt, Kirche, Gasthaus), je einmal besuchbar (`<ort>_besucht` blendet die Option aus). Im Ort sind die Optionen frei in jeder Reihenfolge wählbar, danach "verlassen" zurück zum Hub. Aus dem Hub: Umkehren (Kreuzung) oder Weiterziehen (`stadt_abschied`, dann `lager`).

## a) Proben (Gruppenproben, Erfolg / Teilerfolg / Fehlschlag in %)
| Ort | Probe | Schw. | ohne Bonus | mit +2 | Bonus-Klasse (verdeckt) |
|---|---|---|---|---|---|
| Markt: Dieb verfolgen (Option 1) | `geschick` | normal 12 | 45/10/45 | 55/10/35 | Dieb |
| Markt: Dieb verfolgen (Option 2) | `wahrnehmung` | normal 12 | 45/10/45 | 55/10/35 | Waldläufer |
| Kirche: standhaft bleiben | `willenskraft` | leicht 10 | 55/10/35 | 65/10/25 | Krieger, Priester |
| Kirche: schweigend zuhören | `wahrnehmung` | leicht 10 | 55/10/35 | 65/10/25 | Waldläufer |
| Kirche: Altarrunen (Klassenoption) | `wissen` | normal 12 | 45/10/45 | 55/10/35 | Zauberer, Hexenjäger |
| Gasthaus: Holzfäller | `wahrnehmung` | leicht 10 | 55/10/35 | 65/10/25 | Waldläufer |
| Gasthaus: Kutscher | `wahrnehmung` | leicht 10 | 55/10/35 | 65/10/25 | Waldläufer |
| Gasthaus: Dorfwache und Gastwirtin | `wahrnehmung` | normal 12 | 45/10/45 | 55/10/35 | Waldläufer |
| Gasthaus: Raum überblicken (Hexenjäger) | keine Probe | | | | |

Der Markt erlaubt nur einen Verfolgungsversuch (beide Optionen verschwinden danach). Die Gasthaus-Tische sind unabhängige Versuche, jeder einmal. Die Gruppe sieht nie, welche Klasse welchen Vorteil hat.

## b) Folgen und Belohnungen
| Aufgabe | Erfolg | Teilerfolg | Fehlschlag |
|---|---|---|---|
| Dieb verfolgen | direkter Hinweis ("dritter Pfad an der Kreuzung"): `dieb_hinweis`, `weg_mitte_offen` | kryptischer Hinweis ("zweimal hinschauen"): `dieb_hinweis`, `weg_mitte_offen` | er entkommt, kein Hinweis |
| Pastor (beide Optionen) | Segen: `pastor_segen`, alle +2 Leben (gedeckelt am Maximum), +1 Ressource | wie Erfolg | Blut: `pastor_blut`, düster, kein Verlust |
| Holzfäller | Stimmen, Rüstungsklappern im Wald, Eisengeruch: `lager_eisen_hinweis` | unbrauchbar, verworren | wie Teilerfolg |
| Kutscher | Brücke gefährlich, Truppen kamen nicht zurück, Steuern: `gasthaus_geruechte_bruecke` | unbrauchbar, widersprüchlich | wie Teilerfolg |
| Dorfwache und Gastwirtin | Stimmen wie von Nachbarn, Kindern, der toten Frau: `stimmen_gewarnt` | unbrauchbar, Fassgespräch | wie Teilerfolg |

`gasthaus_gelauscht` wird nur bei einem guten Ergebnis gesetzt. Misserfolge am Tisch setzen außer dem Tisch-Merkpunkt nichts. Der Pastor-Dialog setzt unabhängig vom Ausgang `geistlicher_gewarnt`, `stimmen_gewarnt`, `pastor_gehoert`. Der Segen nutzt nur die vorhandene Wirkung (`leben`, `ressource`, `wer: alle`). Er ist klein: Die Rast heilt ohnehin, der Segen ist vor allem ein Merkpunkt für `lager`.

## c) Leben
Es gibt keinen Lebensverlust im Pfad (0 pro Spieler, Soll: unter 2). Der Segen heilt höchstens und überschreitet das Maximum nicht. Keine Makel, keine Gegenstände.

## d) Merkpunkte
| Merkpunkt | Gesetzt von | Wirkung |
|---|---|---|
| `stadt_besucht` | Szene `stadt` | Ankunft |
| `stadt_zurueck` | Umkehren | Rückkehr zur Kreuzung |
| `markt_besucht`, `kirche_besucht`, `gasthaus_besucht` | Ort verlassen | blendet die Ort-Option im Hub aus |
| `dieb_verfolgt` | Dieb verfolgen | blendet beide Verfolgungs-Optionen aus |
| `dieb_hinweis`, `weg_mitte_offen` | Gasse (Erfolg und Teilerfolg) | Mittelweg freigeschaltet |
| `markt_zugehoert` | Marktbesitzer | Hinweis auf die Truppen |
| `pastor_gehoert`, `geistlicher_gewarnt`, `stimmen_gewarnt` | Pastor-Dialog (`stimmen_gewarnt` auch bei der Dorfwache) | Warnung vor den Stimmen |
| `pastor_segen` / `pastor_blut` | Pastor, Ausgang | Merkpunkt für `lager` (kleiner Segen bzw. Vorzeichen) |
| `runen_versucht`, `runen_gelesen` | Zauberer am Altar | Hinweis |
| `tisch_holz`, `tisch_kutscher`, `tisch_wache` | Gasthaus-Optionen | Tisch ist abgehört |
| `gasthaus_gelauscht` | jeder erfolgreiche Tisch | Gerüchte gehört |
| `lager_eisen_hinweis` | Holzfäller (Erfolg) | für `lager` |
| `gasthaus_geruechte_bruecke` | Kutscher (Erfolg) | Brücke gefährlich |
| `gasthaus_witterung` | Hexenjäger | Hinweis |

## Entscheidungen für Nico
1. Segen: +2 Leben und +1 Ressource für alle. Zu stark oder zu schwach? Er ist bewusst klein.
2. Der Pastor-Teilerfolg zählt als Segen; Blut nur bei Fehlschlag (35 % bzw. 25 % mit Bonus).
3. Der Mittelweg öffnet bei Erfolg und Teilerfolg an der Gasse. Der Erfolg ist direkt, der Teilerfolg kryptisch.
