# Klassen-Debatte: Klassen-Agent mit Story- und Mechanik-Agent (Vorschlag, zur Freigabe durch Nico)

Grundlage: `classes.json`, `data/kampf_aktionen.json` (Kampfwirkung, Entwurf), Ruine und Finale (`ruine_zahlen.md`) und die Szenen bis zum Ende. Nichts davon ist geändert, jede Änderung unten ist ein Vorschlag.

## 1. Gesamteindruck
Die neun Klassen sind rund: Jede hat Ressource, Passiv, Autoangriff, drei Aktive und eine Ultimate, und jede öffnet in der Ruine mindestens eine Szene. Keine Klasse ist Pflicht. Eine Gruppe ohne Heiler oder ohne Dieb kommt durch (Rast, Tränke, Teilerfolge). Der Krieger bleibt der Maßstab für Umfang und Tiefe.

## 2. Befunde pro Klasse

| Klasse | Stimmig? | Befund | Vorschlag |
|---|---|---|---|
| Krieger | ja | Maßstab. Kraft +2 gilt jetzt als Passiv, `Durchbrechen` ist im Kampf ohne Wirkung. | `Durchbrechen` als "Gegnerschutz −1 für eine Runde" nutzbar machen (Kosten 1), damit er im Kampf nicht tot ist. |
| Dieb | ja | Starker Schadenspfad (`Nierenhieb`), `Dietrich` und `Verstohlenheit` sind Szenen- und Kampfwerkzeug. | keine Änderung |
| Zauberer | ja | `Arkanes Geschoss` trifft immer, das macht ihn zuverlässig, aber nie stark. `Wundersames Mahl` wirkt nur außerhalb des Kampfes. | Mahl bleibt. Keine Änderung. |
| Priester | ja | Einzige echte Heilung, `Heilendes Licht` (4). `Reinigung` hilft im Kampf, wer am Boden liegt, wieder auf. | keine Änderung |
| Waldläufer | Überschneidung | `Ruf der Wildnis` (Gruppenvorteil für eine Runde) ist im Kampf dasselbe wie `Wendepunkt` des Unterstützers. `Tier zähmen` hat im Kampf keine Wirkung. | Ultimate des Waldläufers eigenständig machen: "Salve", drei Schüsse mit +2, Teilerfolg zählt als Treffer. |
| Unterstützer | ja, mit Hinweis | `Heiltrank reichen` (3) liegt nahe an `Heilendes Licht` (4). Die Abgrenzung zum Priester stimmt über den Pool (Vorrat) und den Fokus auf Vorteile. | Heilung bleibt bei 3. Keine Änderung. |
| Hexenjäger | ja, mit Hinweis | In der Ruine sind alle Gegner untot oder dämonisch (Silberklinge +1). Er ist dort besonders stark, gegen Tiere (Wölfe) normal. | Beobachten. Bei Bedarf die Ruine-Gegner nicht verstärken, sondern Hexenjäger-Bonus auf +1 belassen (so schon gesetzt). |
| Beschwörer | ja | `Pforte der Sphären` (3 Schaden pro Runde bis Kampfende) ist eine starke Ultimate, bezahlt mit der leeren Ressource. | keine Änderung |
| Bollwerk | ja | `Spott`, `Abfangen`, `Schildwall` und `Letzte Bastion` sind klar vom Krieger getrennt. | keine Änderung |

**Abgrenzungen:** Tank und Krieger (Bollwerk fängt ab, Krieger teilt aus) und Priester und Unterstützer (Priester heilt, Unterstützer verstärkt) bleiben getrennt. Nur die Ultimate des Waldläufers überschneidet sich und sollte geändert werden.

## 3. Lücke im Spiel: Überzeugen und Reden
Keine Klasse hat einen Bonus auf Überzeugen oder Täuschen. In Stadt, Befragung und Händler-Szenen entscheiden aber oft Gespräche. Der Krieger kann nur einschüchtern. Das ist die einzige echte Lücke der neun Klassen.

## 4. Vorschlag: zehnte Klasse "Barde" (Entwurf)
Der Barde schließt die Lücke und überschneidet sich kaum mit einer anderen Klasse. Er ist Verhandler, Geschichtenerzähler und Stimme der Gruppe.

| | |
|---|---|
| **Ressource** | Inspiration |
| **Passiv** | Silberzunge: +2 auf Überzeugen und Täuschen |
| **Autoangriff** | Spottvers: schwacher Fernangriff, Schaden 2 |
| **Aktive** | Lied des Mutes (Kosten 1): Gruppe +2 gegen Furcht und Ruf. Verhöhnen (Kosten 1): Ein Gegner hat Nachteil auf seinen nächsten Angriff. Zeugenaussage (Kosten 2): Ein Verbündeter wirft eine Probe neu. |
| **Ultimate** | Zugabe: Einmal pro Kapitel darf die Gruppe einen beliebigen Wurf wiederholen (Probe oder Angriff), das Ergebnis des zweiten Wurfs zählt. |
| **Kurzbeschreibung** | "Worte sind Waffen, und er weiß, wie man sie führt." |
| **Leben** | 10 |

**Warum diese Klasse:** Der Neuwurf ist als Mechanik einzigartig. `Schlachtplan` (Vorteil) und `Wendepunkt` (Gruppenvorteil) bleiben beim Unterstützer. Der Barde stärkt Worte und Willen, der Unterstützer Taktik und Gelände.

**Verträglichkeit mit der Story:** Der Barde kann im Ruf (Thronsaal) und beim Bekehren des Generals helfen (Überzeugen) und im Finale beim Bruch (Willen +2 durch das Lied). Das gibt ihm einen starken, aber nicht notwendigen Moment.

**Verworfene Kandidaten:** Alchemist (Überschneidung mit Hexenjäger und Unterstützer), Mönch (Überschneidung mit Krieger), Druide (Überschneidung mit Waldläufer), Paladin (Mischung aus Krieger und Priester).

## 5. Offene Entscheidungen für Nico
1. Soll die Ultimate des Waldläufers eigenständig werden ("Salve")?
2. Soll `Durchbrechen` im Kampf eine Wirkung bekommen?
3. Wird der Barde als zehnte Klasse aufgenommen? Dann braucht er Kartenbild, Klassenkarte (Issue #22) und eine Eintragung in `classes.json`, `status.json` und `proben.json`.
