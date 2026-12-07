# Stimmprofile der Figuren (nicht der Erzähler)

Gemeinsam für alle: Sprache Deutsch (Hochdeutsch), kein Dialekt, nicht theatralisch.
Erzähler bleibt wie bisher: tief, ruhig, dunkel. Alles in Anführungszeichen spricht die Figur.
Die englische Zeile je Figur ist für ElevenLabs "Voice Design" gedacht (wirkt dort meist besser als deutscher Text).
Der Testsatz stammt jeweils aus dem Spiel; mit ihm wird die Stimme vor der Freigabe gehört.

**Bereits festgelegt (nur zur Übersicht):** Gauner (`aufbruch_gauner`), Händler Viktor (`kreuzung_haendler*`), Stadtfiguren (`stadt*`: Marktschreier, Bäcker, Geistlicher, Witwe, Dieb, Vater, Kind, fremde Kindstimme).

---

## 1. Hauptmann der Stadtwache
- Szenen: `aufbruch_tor`, `befragung`, `befragung_reglos`
- Stimme: Mann, 45 bis 55, tief, rau, kontrolliert; spricht knapp und leise, sobald es ernst wird (flüstert in `befragung_reglos`)
- Tempo: ruhig, kurze Sätze, Pausen nach jedem Satz
- EN: *Middle-aged man, gravelly baritone, tired commander, controlled and quiet, speaks in short sentences, dark fantasy.*
- Testsatz: „Die wenigen, die zurückkehrten, konnten nichts Brauchbares berichten.“

## 2. Der Lächelnde (Befragung)
- Szene: `befragung_laechelnd`
- Stimme: Mann, ausgezehrt, freundlich-sanft, "zu ruhig", dann unvermittelt ein Schrei
- Tempo: langsam, liebevoll; der letzte Satz wird laut (eigene Aufnahme, Großbuchstaben)
- EN: *Gaunt man, unsettlingly calm and gentle, almost tender, soft smile in the voice, later breaks into a raw scream.*
- Testsatz: „Ah… endlich. Sie sagten, ihr würdet kommen.“
- Schrei einzeln: „UND WENN IHR ZURÜCKKEHRT, DANN NICHT ALLE!“

## 3. Der Zitternde (Befragung)
- Szene: `befragung_zitternder`
- Stimme: Mann, gebrochen, flüsternd, stockend; Ausbruch (schreit), hysterisches Lachen, das abrupt abbricht
- Tempo: stockend, Atempausen, Wiederholungen ("Nicht… nicht dort")
- EN: *Broken man whispering, trembling, stuttering, on the edge of tears, sudden hysterical shout, cracked voice.*
- Testsatz: „Der Wald hört zu. Die Schatten tragen Gesichter. Und nachts sprechen sie mit deiner Stimme.“

## 4. Der Knappe
- Szenen: `lager_lichtung_gerettet`, `lager_knappe_heim`, `lager_knappe_mit`, `ruine_knappe_bleibt`, `ruine_epilog_knappe`
- Stimme: junger Mann, 17 bis 20, erschöpft, verängstigt, aber anständig; leise, leicht heiser, ohne Pathos
- Tempo: leise, zögernd, bricht Sätze ab
- EN: *Young man around 18, exhausted and frightened but decent, hoarse, quiet, hesitant, German.*
- Testsatz: „Mein Herr ist vor zwei Nächten in den Wald gegangen. Er sagte, im Berg rufe etwas nach ihm.“
- **Variante Geist** (`ruine_hallen_knappe`): dieselbe Stimme, hohl, mit Hall, als käme sie von weit her; Testsatz: „Geht nicht im Dunkeln hinein. Sie rufen mit Stimmen, die ihr kennt.“

## 5. Berthold, der Geistergeneral
- Szenen: `ruine_general` (besessen), `ruine_general_bekehrt`, `ruine_general_halb`, `ruine_general_tot`, `ruine_general_zorn`, `ruine_ruhe_ritter`
- Stimme: Mann, 40 bis 50, edel, tief, müde, kriegsgeprägt; der Bann liegt wie ein zweiter Ton darunter
- Varianten:
  - **Besessen** (`ruine_general`, `ruine_general_zorn`): zwei Stimmen übereinander, eigene Stimme und eine fremde, kalte, tiefere; im Mix leicht verzerrt
  - **Frei** (`ruine_general_bekehrt`, `_halb`, `_tot`, `ruine_ruhe_ritter`): nur seine eigene Stimme, warm, gebrochen, leise
- EN: *Noble knight, deep and weary baritone, battle-worn dignity. Possessed variant: his own voice layered with a cold, deeper second voice.*
- Testsatz: „Ich kann euch schützen. Nicht lange. Er wird mich holen.“
- Hinweis: `ruine_general_tot` ist laut Text "die erste eigene Stimme, die ihr heute hört". Dort ausdrücklich die freie Variante nehmen.

## 6. Der Gefangene (Kerker)
- Szenen: `ruine_kerker`, Epilog (`ruine_epilog`, `_knappe`, `_verloren`)
- Stimme: Mann, heiser, geschwächt, aber aufrecht; im Kerker ein knurrendes, bitteres Lachen (gelbe Augen), im Epilog ruhig und klar
- EN: *Hoarse, weakened man, bitter growling laugh in the dungeon; in the epilogue calm, clear and dignified.*
- Testsatz: „Wenn ihr mich zurück in die Stadt bringt, bringt ihr mehr als einen Mann.“
- Entschieden: Kerker und Epilog sind dieselbe Person, eine Stimme mit zwei Zuständen (Kerker rau, Epilog erholt).

## 7. Aldric, der Lich (Graf)
- Szenen: `ruine_thron`, `ruine_thron_lich`, `ruine_thron_bruch`, `ruine_ruhe`, `ruine_hof_tagebuch` (Tagebuch)
- Stimme: alter Mann, kalt und bitter, flüsternd; hohl durch den Totenschädel
- Varianten:
  - **Lich** (`ruine_thron`, `_lich`): flüsternd, kalt, leicht hallig, mit leisem Zischen
  - **Bruch/Ruhe** (`ruine_thron_bruch`, `ruine_ruhe`): Mensch kommt durch, jünger beziehungsweise müde und sanft; ohne Hall
  - **Junger Aldric** (`ruine_hof_tagebuch_02`): die beiden Tagebuchzeilen, geschrieben und gelesen von ihm, bevor er Lich wurde. Mann um die 30, weich, verliebt, zerrissen, ohne Hall, leise wie ein Gedanke; beim zweiten Satz ("in anderer Tinte, hastiger") schneller und fiebriger, leiser Unterton von Hoffnung, der falsch klingt.
    EN: *Man in his early thirties, soft and sincere, quietly heartbroken, intimate like reading his own diary; the second line faster, feverish, a hopeful tone that sounds wrong.*
    Testsatz: „Sie sagt, sie liebt mich nicht, und ich glaube ihr. Das ist das Schlimmste.“
    Nur die Zeilen in Anführungszeichen spricht Aldric, die Rahmensätze ("Darunter, in anderer Tinte, hastiger:") der Erzähler. `_01` und `_03` bleiben Erzähler.
- EN: *Ancient man, cold bitter whisper with a hollow echo; when the curse breaks, a tired, gentle human voice.*
- Testsatz Lich: „Er sagte, sie würde mich lieben. Er hat gelogen. Er lügt immer.“
- Testsatz Mensch: „Aldric. Mein Name war Aldric.“

## 8. Vael'Zhur, der Dämon
- Szenen: `ruine_thron_daemon`, `ruine_thron_daemon_schwach`, `ruine_thron_daemon_zorn`
- Stimme: vielstimmig, sehr tief, genussvoll, spöttisch; keine Schreie, Grausamkeit liegt in der Ruhe
- Tempo: langsam, dehnt Wörter
- EN: *Demonic layered voice, very deep, amused and cruel, slow, multiple voices stacked, calm rather than shouting.*
- Testsatz: „Ihr kleinen Dinge. Ich habe ihm Liebe versprochen. Ich habe nie gesagt, wessen.“
- Alle drei Szenen haben denselben Satz; eine Aufnahme kann dreimal verwendet werden (`zorn` evtl. lauter).

---

## Gewählte Stimmen (ElevenLabs)
Probedatei: `ElevenLabs_2026-12-05T23_41_55_Franco - Deep, Wise and Calm_pvc_s50_sim75_v4.mp3` (Desktop, 37,8 s, fünf Takes hintereinander). Zuordnung nach Nicos Reihenfolge; Claude hat die Datei nicht gehört, nur gemessen (grobe Zeitangaben, bei Abweichung korrigieren).

| Nr. | Figur | Zeit (grob) | Tonhöhe (Median) |
|---|---|---|---|
| 1 | Knappe (inkl. Geistvariante) | 0:00-0:08 | 130 Hz |
| 2 | Berthold (besessen und frei) | 0:09-0:19 | 108 Hz |
| 3 | Gefangener (Kerker und Epilog) | 0:19-0:27 | 144 Hz |
| 4 | Aldric: jung (Tagebuch), Ruhe/Bruch, Lich (mit Hall und Flüstern) | 0:27-0:33 | 126 Hz |
| 5 | Vael'Zhur | 0:33-0:38 | 128 Hz |

Ohne eigene Stimme (Erzähler spricht mit): Hauptmann, Lächelnder, Zitternder. Noch nicht entschieden, ob sie später eine bekommen.

## Entschieden
- Tagebuch spricht der junge Aldric (nur die Zeilen in Anführungszeichen).
- Gefangener in Kerker und Epilog ist eine Person mit zwei Zuständen.
- Ysolde hat keinen Sprechtext und bekommt deshalb keine Stimme.
- Hauptmann: eine Stimme für `aufbruch_tor`, `befragung`, `befragung_reglos`.

## Folge für die Aufnahmen
- Sätze mit Anführungszeichen werden je Absatz in Erzähler- und Figurenteile getrennt, einzeln erzeugt und zur Ton-ID zusammengesetzt. Der Erzählerteil wird dabei neu erzeugt.
- Es gibt 72 Absätze mit wörtlicher Rede (rund 12.500 Zeichen). 43 davon sind noch nicht aufgenommen und entstehen ohnehin neu.
- Schon vorhanden, aber ohne Figurenstimme (13 Absätze, rund 2.200 Zeichen), müssen neu: `aufbruch_tor_02`, `_05`; `befragung_01` bis `_03`; `befragung_laechelnd_01` bis `_04`; `befragung_reglos_03`; `befragung_zitternder_01` bis `_03`.
- Gauner, Händler und Stadt haben bereits eine zweite Stimme und bleiben, wie sie sind.
