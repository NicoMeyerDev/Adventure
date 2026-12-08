# Schattenmondtal: Regelvorschlag "Aufbruch" (freigegeben von Nico am 03.12.2026)

Grundlage: `classes.json`, `engine/checks.py`, `engine/dice.py`. `resources.py`, `states.py`, `item.py`, `item.json`, `states.json` sind noch leer, hier gibt es keinen Bestand, an den man sich halten müsste.

## 1. Leben

| Klasse | Leben | Klasse | Leben | Klasse | Leben |
|---|---|---|---|---|---|
| Bollwerk | 16 | Hexenjäger | 12 | Dieb | 10 |
| Krieger | 14 | Waldläufer | 11 | Beschwörer | 10 |
| Priester | 11 | Unterstützer | 11 | Zauberer | 9 |

Warum: Die Spanne ist klein (9 bis 16), damit sich keine Klasse zerbrechlich anfühlt. Kämpfe dauern nur 3 bis 5 Runden, ein Treffer kostet 2 bis 3 Leben.
- **Bei 0: "Am Boden", nie tot.** Der Spieler setzt aus, bis ihm jemand aufhilft (Trank, Heilung, Rettungsprobe leicht) oder der Kampf endet. Dann steht er mit 2 Leben wieder auf.
- **Alle am Boden: Gnade.** Der Kampf endet mit einer Story-Folge (Fliehen, Gefangennahme, Verlust eines Gegenstands). Wer aufwacht, hat 1 Leben, Ressourcen auf 0, kein Game Over. In den ersten Kapiteln gibt es keinen permanenten Tod.
- **Rast** (nur an Story-Rastplätzen, ca. 1 pro Kapitel): Leben +50 % des Maximums (mind. 4), Ressourcen voll. Gruppen ohne Heiler kommen so aus. Zusätzlich gibt es Tränke (Abschnitt 5). Priester (Trost) und Zauberer (Wundersames Mahl) bringen auf der Rast +2 Leben mehr, das wird nicht erklärt.

## 2. Ressourcen

- Jede Klasse hat einen Pool (Feld `resource`), **Maximum 5, Start voll.**
- Autoangriffe kosten nichts. Aktive kosten 1 bis 3 (wie in `classes.json`). Ultimates kosten nichts und sind begrenzt (einmal pro Kapitel bzw. Kampf).
- **Regeneration:** +1 nach jedem Kampf, voll bei Rast. Nicht im Kampf, damit niemand Aktive spammt.
- Der Pool ist nur eine Fähigkeitsleiste, kein Gegenstand.

**Überschneidungen und Lösung:**
1. *Hexenjäger "Elixiere"* und *Unterstützer "Vorrat"* klingen wie Inventar. Lösung: Beide sind reine Klassenpools und belegen keine Inventarplätze. Der Schwarze Trank kostet nur Elixiere.
2. *Heiltrank reichen* ("Verbrauchsgut") stünde neben den Gruppentränken. Lösung: Es kostet 1 Vorrat und heilt 3, verbraucht aber keinen Inventartrank. Das weicht vom Text in `classes.json` ab.
3. *Letztes Gebet* und *Pforte der Sphären* setzen Glaube/Seelenkraft bis zur Rast auf 0. Das gilt als Preis der Ultimate, bleibt so.
4. *Ultimate-Takt:* Krieger und Bollwerk "einmal pro Kampf", alle anderen "einmal pro Kapitel". Das ist inkonsequent, siehe offene Entscheidungen.

## 3. Würfel und Proben

**W20 + Bonus gegen Schwierigkeit** (so in `checks.py`): trivial 8, leicht 10, normal 12, schwer 15, sehr_schwer 17, extrem 18, aussichtslos 19 (nur 10 % ohne Bonus).
- **Nat 20** ist immer Erfolg, **Nat 1** immer Fehlschlag.
- **Teilerfolg:** 1 bis 2 Punkte unter der Schwierigkeit. Es gelingt mit Preis (Zeit, Leben, Lärm, Ressource).
- **Vorteil/Nachteil:** zwei Würfel, besserer bzw. schlechterer zählt. Beides zusammen hebt sich auf.
- **Boni:** Es zählt nur der höchste Bonus (max. +2, Klasse oder Gegenstand oder Aktive, nicht addiert). Vorteil ist ein eigener Weg, höher zu kommen. Die Klammer ±4 in `checks.py` bleibt als Sicherung.
- Faustwerte bei normal (12) ohne Bonus: 45 % Erfolg, 10 % Teilerfolg. Mit +2: 55 % / 10 %.

**Probenarten und Zuordnung der Passiven:**

| Probenart | +2 durch |
|---|---|
| Wahrnehmung | Waldläufer (Wachsamer Blick), Hexenjäger-Aktive Schwarzer Trank |
| Geschick (Schlösser, Schleichen, Fallen) | Dieb (Fingerfertigkeit; Dietrich nur gegen Aufpreis 1) |
| Kraft | Krieger-Aktive Durchbrechen (Kosten 1) |
| Wissen (Runen, Monster, Gelände, Sphären) | Zauberer (Runen, Logik), Hexenjäger (Monster, Gifte), Unterstützer (Taktik, Gelände, Reise), Beschwörer (Geister, Siegel) |
| Überzeugen / Einschüchtern | Krieger-Aktive Kampfschrei (nur Einschüchtern) |
| Willen (Furcht, Schmerz, Fluch, Bann) | Krieger (Schmerz, Furcht, Betäubung), Priester (Furcht, Zweifel, Fluch), Hexenjäger (Bannung, Besessenheit) |

Lücken: Bollwerk (Eiserne Haut ist nur ein Kampf-Passiv) und freies Überzeugen haben keinen Dauerbonus, siehe offene Entscheidungen. Eine ungewöhnliche Gruppe ohne den passenden Spezialisten würfelt ohne Bonus und bleibt spielbar: Fast alle Proben sind leicht oder normal, ein Scheitern gibt Teilerfolg-Optionen, nie eine Sackgasse.

**Wer würfelt:**
- **Gruppenprobe (Standard):** Der Host löst aus, der Spieler mit dem höchsten passenden Bonus würfelt automatisch (bei Gleichstand wählt die Gruppe). Die Anzeige nennt nur "X würfelt", keine Klassenerklärung.
- **Einzelprobe:** Nur wenn die Szene einen einzelnen Spieler betrifft (Taschendiebstahl, Falle am Arm).
- **Gefahr für alle** (Kälte, Furcht): jeder würfelt Willen, die Hälfte oder mehr (aufgerundet) Erfolge heißt Gruppe besteht. Solo ist das einfach der eigene Wurf.

## 4. Kampf (einfach, 3 bis 5 Runden)

- **Keine Initiative.** Jede Runde: Alle Spieler wählen ihre Aktion (Abstimmung nicht nötig, jeder gleichzeitig), der Host löst sie in Tischreihenfolge auf, danach handeln die Gegner.
- **Eine Aktion pro Spieler:** Autoangriff (kostenlos), Aktive (Ressource), Trank/Gegenstand nutzen oder Ultimate. Ein Angriff würfelt W20+Bonus gegen die Schutzstufe des Gegners (Standard 12).
- **Schaden:** Treffer 3, schwache Autoangriffe (Geschoss, Funke, Schleuderwurf, Seelenpfeil, Schildstoß) 2, Angriffs-Aktive 4. Teilerfolg halber Schaden (aufgerundet). Effekt-Aktive (Bann, Spott) wirken ohne Schaden wie in `classes.json` beschrieben.
- **Gegnerleben (gesamt) = 2 + 5 × Spielerzahl**, verteilt auf `max(1, aufgerundet Spieler/2)` Gegner. So dauert ein Kampf mit 1 bis 5 Spielern etwa gleich lang.
- **Gegner greifen** pro Runde einmal an, W20 ab 11 trifft (Nachteil/Vorteil gelten), Schaden 2, Elite 3. Ziel zufällig, außer Spott/Abfangen.
- **Rundenlimit:** In Runde 5 fliehen die Gegner oder ergeben sich, damit zieht sich nichts. Boss-Kämpfe haben 2 Phasen mit dem 1,5-fachen Leben.

## 5. Inventar light

- **4 Plätze pro Spieler.** Schlüssel und Story-Gegenstände (Karten, Briefe) belegen keinen Platz.
- **Arten:** *Trank* (heilt 4, einmalig), *Werkzeug* (Seil, Fackel, Öl, Keil: +2 auf die passende Probe, verbraucht sich bei Nutzung; es greift automatisch, aber nur wenn es mehr bringt als der Klassenbonus. Werkzeuge mit Einschränkung wie das Lampenöl greifen nur bei Proben mit dem passenden Kennzeichen, z. B. `"tags": ["feuer"]` an der Probe), *Schlüssel/Fundstück* (kein Platz, wird von der Story geprüft).
- **Benutzen:** Außerhalb des Kampfes frei, im Kampf kostet es die Aktion. Man darf einem anderen Spieler etwas geben.
- **Rätseltrank:** Der "Unbekannte Trank" (Geschenk des Händlers) füllt beim Trinken die Ressource des Trinkers auf das Maximum, heilt aber kein Leben. Ist die Ressource schon voll, wird er nicht verbraucht ("Du spürst gerade nichts."). Er belegt einen Platz und lässt sich reichen. Hat der Empfänger keinen Platz, geht er privat an den nächsten Mitspieler mit freiem Platz, sonst verfällt er.
- **Start:** Gruppe hat 2 Tränke. Wer im Kapitel keinen Priester hat, findet unauffällig einen dritten.
- **Kein Gold.** Es gibt keine Läden in 60 bis 90 Minuten, Gold wäre toter Ballast. Belohnungen sind Gegenstände und Story-Folgen.

## 6. Übungen im Kapitel "Aufbruch"

| Mechanik | Szenenidee |
|---|---|
| Leben | Beim Verlassen des Dorfes bricht der Steg oder der Hang rutscht: jeder verliert 1 bis 2 Leben, kein Risiko. Der Erzähler zeigt, wie Leben und Rast funktionieren. |
| Ressource | Eine Wurzelsperre oder ein Tor am Weg lässt sich mit Aktiven öffnen. Die Gruppe sieht, dass eine Fähigkeit eine Leiste leert, ein Rastplatz sie füllt. |
| Probe | Spuren am Waldrand (Wahrnehmung leicht): der Host löst aus, einer würfelt. Ein Teilerfolg findet die Spur, aber das Lager ist schon gewarnt. |
| Kampf | Zwei Schattenwölfe oder ein Nachtgeist, Gegnerleben nach Formel, bricht in Runde 3 die Flucht an. Niedriger Einsatz, Gnade-Regel greift. |
| Inventar | Packen vor der Abreise: Die Gruppe verteilt ihre 4 Plätze auf Kisten (Seil, Fackel, Trank, Öl). Später gibt ein Werkzeug +2 auf eine Probe. |

## Entscheidungen (alle 9 Vorschläge von Nico am 03.12.2026 freigegeben, spätere Änderungen sind möglich)

1. **Lebenswerte (Abschnitt 1)**: Vorschlag wie in der Tabelle (9 bis 16).
2. **Ultimate-Takt**: Krieger/Bollwerk "einmal pro Kampf" angleichen auf "einmal pro Kapitel"? Vorschlag: auf Kapitel vereinheitlichen, außer es gibt je Kapitel nur einen Kampf, dann ist es gleich.
3. **Unterstützer "Heiltrank reichen"** als Pool-Aktion (heilt 3), `classes.json` Text anpassen. Vorschlag: ja.
4. **Bollwerk ohne Dauerbonus**: Vorschlag +2 auf Willen "Standhalten gegen Druck/Schub" (Türen halten), nur Willen, damit er nicht zum Allrounder wird.
5. **Überzeugen** hat nur Krieger-Einschüchtern. Vorschlag: so lassen, Überzeugen bleibt eine ehrliche Probe ohne Bonus.
6. **Bonus-Regel "höchster Bonus zählt"** statt Addition. Vorschlag: ja, Klammer ±4 im Code bleibt.
7. **Kein Gold.** Vorschlag: ja.
8. **Gnade-Regel / Rast pro Kapitel** (Abschnitte 1, 2). Vorschlag wie beschrieben.
9. **Ressourcen-Regeneration** +1 pro Kampf. Vorschlag: ja, damit die Gruppe nicht ausgelaugt in den Boss geht.

## Makel (freigegeben von Nico)

Ein Makel ist ein temporärer, rein kosmetischer, lustiger Nachteil (z. B. Ringelschwanz, lange Nase, große Ohren). Pro Spieler gibt es genau einen, ein neuer ersetzt den alten. Er belegt keinen Inventarplatz, lässt sich nicht weitergeben und hat keinen Spielwert. Er ist privat: nur der Betroffene sieht ihn (im Charakterfenster). Er hält 3 Szenenwechsel: Die Szene, die ihn vergibt, zählt nicht mit. Nach der 2. Szene meldet er sich schrumpfend, nach der 3. verschwindet er. Definition in `data/makel.json`, Vergabe über `"makel": "<id>"` in der Szenen-Wirkung.
