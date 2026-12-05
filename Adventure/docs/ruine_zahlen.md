# Ruine und Finale: Mechanik-Entwurf (zur Freigabe durch Nico)

Basis: `regeln_kurz.md` (freigegeben), `kampf_zahlen.md` (Entwurf), `item.json`, `status.json`, `classes.json`. Szenenliste: `ruine_*` (13 Szenen). Dieser Entwurf legt nur Zahlen und Regeln fest, keine Texte und keinen Code.

## 1. Grundsätze
- Niemand stirbt (Gnade-Regel bleibt). Scheitern führt zu `ruine_ende_flucht`, nie zu Game Over.
- Jede Probe ist ohne Spezialisten lösbar (Teilerfolg-Optionen, keine Sackgasse).
- Es zählt der höchste Bonus (max. +2, nicht addiert). Vorteil ist ein eigener Weg.
- Klassenmomente öffnen eine Szene, benennen die Klasse aber nie im Text.
- Spannungsbogen: Aufstieg (Proben) → Hof (Pause) → Hallen (Kampf) → General (Entscheidung) → Rast → Thronsaal (Boss).

## 2. Proben je Szene

| Szene | Probe | Schwierigkeit | Werkzeug (+2) | Teilerfolg | Fehlschlag |
|---|---|---|---|---|---|
| `ruine_viadukt` | Geschick (Gruppe) | normal (12) | Seil | Aufstieg gelingt, 1 Leben Verlust für den Würfler | alle verlieren 1 Leben, zweiter Versuch leicht (10) |
| `ruine_tor` | Kraft (Gruppe) | normal (12) | Keil oder Hammer | Tor offen, Lärm: Hallen-Kampf ohne Überraschung | Umweg über die Mauer, 1 Leben Verlust für alle |
| `ruine_hof` | keine | | | | Verschnaufpause, keine Mechanik |
| `ruine_hof_bildnis` | Wissen (Gruppe) | leicht (10) | Lampenöl nicht passend | Hinweis zur Hälfte (nur Tagebuch) | nur Tagebuch, Bildnis bleibt stumm |
| `ruine_hallen` | Wahrnehmung in der Dunkelheit (Gruppe) | normal (12) | Feuerstein | Kampf beginnt, aber ohne Nachteil | Kampf beginnt mit Gegnervorteil in Runde 1 |
| `ruine_general` | siehe Abschnitt 4 | | | | |
| `ruine_thron` | Gefahr für alle (Willen) | normal (12) | Silbersalz | siehe Abschnitt 5 | siehe Abschnitt 5 |

Das Tagebuch ist ein Fundstück ohne Inventarplatz, das Bildnis ebenfalls. Beides zählt später als Hinweis (Abschnitt 5).

## 3. Kampf in den Hallen
- **Gegner:** Geisterdiener (frühere Menschen), Schutzstufe 11, Schaden 2, keine Elite.
- **Zahl und Leben:** Formel aus `regeln_kurz.md` (Gegner = `max(1, aufgerundet Spieler/2)`, Gesamtleben = 2 + 5 × Spieler). Wie beim Wolfsrudel sagt die Story "Gefolge", nicht eine feste Zahl.
- **Ausgänge:** `sieg` (alle besiegt) oder `flucht` (Runde 5, sie lösen sich auf), beides führt zu `ruine_general`. `niederlage` (alle am Boden) → Gnade-Regel, `ruine_ende_flucht`.
- **Lampenöl** (+2 Wissen gegen Feuerscheue) und **Silbersalz** (+2 Willen) dürfen hier genutzt werden. Der Kampf selbst bleibt ohne Werkzeugbonus auf Angriffe, wie im Kampfentwurf.

## 4. Der Geistergeneral (Entscheidung)
Beide Wege sind etwa gleich viel wert. Die Gruppe wählt in `ruine_general`.

| Weg | Ablauf | Wirkung im Finale |
|---|---|---|
| **Bekehren** | Gruppenprobe Willen, schwer (15), mit **Wappenring** (Fundstück vom Knappen, siehe Abschnitt 6) normal (12). Teilerfolg: General kämpft nur eine Phase mit (Phase 3). Fehlschlag: Kampf beginnt (wie Töten), ohne Beute. | **Beistand:** In Phase 3 lenkt er jede Runde einen Treffer des Dämons auf sich (nicht auf einen Spieler), Schutzstufe des Dämons −1. |
| **Töten** | Kampf: ein General, Elite, Schutzstufe 13, Schaden 3, Leben = 2 + 5 × Spieler. Runde 5: Er weicht zurück (kein Sieg, kein Beistand, keine Beute). | **Beute:** 1 Heiltrank je Spieler (heilt 4, belegt Platz, lässt sich reichen). |

Klassenhilfen (ohne Namensnennung, höchster Bonus zählt): Priester (Reinigung), Beschwörer (Fesselndes Siegel) und Hexenjäger (Wesenkunde) geben +2 aufs Bekehren, Bollwerk (Spott) hält ihn im Kampf auf sich.

## 5. Der Thronsaal (Phasenkampf)

**Einstieg: der Ruf.** Alle würfeln Willen (normal, 12). Mindestens die Hälfte Erfolge (aufgerundet): bestanden. Sonst verliert jeder 1 Leben. Silbersalz +2. Bollwerk hat wie bei Druck/Schub +2.

| Phase | Gegner | Leben | Besonderheit |
|---|---|---|---|
| 1. Der Lich | 1 Boss, Schutzstufe 12, Schaden 3 (Elite) | `aufgerundet(0,75 × (2 + 5 × Spieler))` | Er spricht mit der Stimme des Grafen. Keine Sonderregel. |
| 2. Der Bruch | keine Gegner | | Gruppenprobe Willen. Schwierigkeit hängt von den Hinweisen ab: 0 Hinweise schwer (15), 1 normal (12), 2 leicht (10). |
| 3. Der Dämon | 1 Boss, Schutzstufe 13, Schaden 3 (Elite) | `aufgerundet(0,75 × (2 + 5 × Spieler))` | Folgen des Bruchs, siehe unten. |
| 4. Die Ruhe | keine | | Story. Fällt der Dämon, stirbt der Graf. |

Gesamtleben beider Phasen = 1,5 × die Normalformel, wie bei den Boss-Regeln.

| Spieler | Phase 1 | Phase 3 |
|---|---|---|
| 1 | 6 | 6 |
| 2 | 9 | 9 |
| 3 | 13 | 13 |
| 4 | 17 | 17 |
| 5 | 21 | 21 |

**Folgen des Bruchs (Phase 2):**
- **Erfolg:** Der Dämon startet geschwächt: Schutzstufe 11, Leben −25 % (aufgerundet).
- **Teilerfolg:** Keine Folge.
- **Fehlschlag:** Der Dämon schlägt in Runde 1 mit Vorteil zu.

**Rundenlimit:** Phase 1 und 3 haben je 5 Runden, dann endet der Kampf nicht wie bei normalen Gegnern, sondern es greift die Flucht (`ruine_ende_flucht`). Ein Boss gibt nicht auf.
**Ultimates und Ressourcen:** Siehe Abschnitt 7. Ein Trank im Kampf kostet die Aktion.
**Der General als Beistand** gilt nur in Phase 3 (Abschnitt 4).

## 6. Der Knappe
- Er bleibt am Burgtor (`ruine_tor`) und ist im Finale nicht dabei.
- Hat die Gruppe ihn **mitgenommen** (`knappe_begleitet`), bleibt `plaetze: +1` bis zum Ende. Am Tor gibt er der Gruppe den **Wappenring** seines Herrn (Fundstück, kein Platz). Wer ihn **heimgeschickt** hat, bekommt keinen Ring, aber hatte schon 1 Heiltrank je Spieler. Das ist der Ausgleich.
- **Der Ruf am Tor:** Mit dem Knappen würfelt die Gruppe Willen leicht (10) für ihn. Erfolg oder Teilerfolg: Er bleibt und gibt den Ring. Fehlschlag: Er geht dem Ruf nach und ist weg, der Ring fehlt. Das ist das Risiko der Mitnahme und das Ende der Knappen-Folge, nicht ein Tod.

## 7. Ressourcen, Rast und Ultimates
- Es gibt **eine Rast** nach dem General, vor dem Thronsaal: Leben +50 % des Maximums (mind. 4), Ressourcen voll, **Ultimates zurückgesetzt**. Priester und Zauberer bringen +2 Leben mehr, ohne Erklärung.
- Vor der Rast gilt: ein Ultimate pro Spieler (Hallen oder General). Nach der Rast gilt: ein Ultimate pro Spieler für den Thronsaal (Phase 1 oder 3, nicht beide).
- Regeneration +1 pro Kampf wie bisher. Phase 1 und Phase 3 zählen als ein Kampf. In Phase 2 gibt es keine Regeneration.

## 8. Klassenmomente
Jede Klasse öffnet mindestens eine Szene. Ohne sie bleibt die Szene lösbar, nur ohne Vorteil.

| Klasse | Szene | Wirkung |
|---|---|---|
| Krieger | `ruine_tor` | Durchbrechen (+2 Kraft), Tor ohne Lärm |
| Dieb | `ruine_hof` | Seitentür (Geschick, Dietrich): zweiter Fundort, Tagebuch ohne Probe |
| Zauberer | `ruine_hof_bildnis` | Runen am Bildnis lesen (+2 Wissen) |
| Priester | `ruine_general`, Phase 2 | Reinigung +2 aufs Bekehren, Trost: Bruch +2 |
| Waldläufer | `ruine_viadukt` | Wachsamer Blick: sicherer Weg, kein Leben-Verlust bei Teilerfolg |
| Unterstützer | `ruine_viadukt` | Taktik (Wissen +2 Gelände): Wegwahl, Vorteil bei Fehlschlag |
| Hexenjäger | `ruine_hallen`, `ruine_general` | Wesenkunde: erkennt die Geisterdiener, +2 aufs Bekehren |
| Beschwörer | `ruine_general`, Epilog | Fesselndes Siegel, liest das Siegel des Dämons |
| Bollwerk | `ruine_thron` | Standhalten: +2 auf den Ruf |

## 9. Aufgaben für den Code-Agenten
1. `engine/combat.py` (laut `kampf_zahlen.md`) und `data/gegner.json` mit Wolf, Geisterdiener, Geistergeneral, Lich, Dämon.
2. **Phasenkampf:** Der Kampf besteht aus Schritten (Kampf, Probe, Kampf). Schlüssel `phasen` in der Szene statt `kampf`. Leben pro Phase nach Formel.
3. **Hinweis-Zähler:** Fundstücke ohne Platz (Tagebuch, Bildnis, Wappenring) als Flags, damit der Bruch die Schwierigkeit berechnet.
4. **Beistand:** Gegnerwirkung "lenkt einen Treffer pro Runde um" (General) und "Schutzstufe −1".
5. `plaetze: +1` pro Spieler (aus dem Kampfentwurf) und der Werkzeug-Bonus beim Würfeln.
6. **Rast-Szene** mit Reset der Ultimates.

## Offene Entscheidungen für Nico
1. **Eine Rast** nach dem General (Vorschlag) oder zusätzlich im Hof?
2. **Der Ruf am Tor:** Darf der Knappe weggehen (Risiko der Mitnahme), oder soll er immer bleiben?
3. **Beistand des Generals** (lenkt Treffer um, Dämon −1) gegen **1 Heiltrank je Spieler**: Sind beide gleich viel wert?
4. **Boss ohne Flucht:** Phase 1 und 3 enden nach 5 Runden mit `ruine_ende_flucht`. Ist das zu hart für Gruppen mit 1 bis 2 Spielern?
