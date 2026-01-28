import random

# Kapitel 2 Aufbruch in ein neues Abenteuer

def frage_ja_nein(frage: str) -> str:
    antwort = ""
    while antwort not in ["ja", "nein"]:
        antwort = input(frage + " (ja/nein): ").strip().lower()
    return antwort

def frage_richtungen(frage: str) -> str:
    erlaubte = ["links", "rechts", "vorne", "zurück", "beenden"]
    antwort = ""
    while antwort not in erlaubte:
        antwort = input(frage + " (links/rechts/vorne/zurück/beenden): ").strip().lower()
    return antwort

def frage_dorf(frage: str) -> str:
    erlaubte = ["häuser", "kirche", "markt", "zurück"]
    eingabe = ""
    while eingabe not in erlaubte:
        eingabe = input(frage + " (Häuser/Kirche/Markt/zurück): ").strip().lower()
        if eingabe not in erlaubte:
            print("Ungültige Wahl. Bitte wähle: Häuser, Kirche, Markt oder zurück.")
    return eingabe


print(
    "Der Morgen kommt langsam.\n"
    "Nicht als heller Sonnenaufgang – eher als fahles Grau, das die Nacht widerwillig ablöst.\n\n"
    "Hinter euch liegen die Mauern der Hauptstadt.\n"
    "Vor euch liegt Wald.\n\n"
    "Die königlichen Wächter geben euch die letzten Anweisungen. Dann schließen sich die Tore.\n"
    "Der Lärm der Stadt verstummt.\n\n"
    "Ihr marschiert los.\n"
    "Die Luft riecht nach feuchter Erde und kaltem Moos.\n"
    "Eure Schritte werden leiser, als würden selbst die Wege nicht gestört werden wollen.\n\n"
    "Trotz allem ist da auch etwas anderes:\n"
    "Ein Funken Zuversicht.\n"
    "Die Vorstellung von Ruhm, von Gold, von einem Artefakt, das den König zufriedenstellt.\n"
    "Und die Hoffnung, dass die Geschichten über das Schattenmondtal… übertrieben sind.\n\n"
    "Doch je tiefer ihr geht, desto mehr ändert sich der Wald.\n"
    "Vögel verstummen.\n"
    "Der Wind klingt fremd.\n"
    "Und manchmal – nur für einen Atemzug – habt ihr das Gefühl, dass zwischen den Bäumen jemand steht.\n\n"
    "Dann erreicht ihr eine Kreuzung.\n"
    "Der Weg teilt sich, und das Gefühl von Sicherheit teilt sich mit ihm.\n"
)

kreuzung = True
while kreuzung:
    antwort = frage_richtungen("Ihr steht vor der Kreuzung, wohin wollt ihr gehen?")

    if antwort == "beenden":
        print("Ihr entscheidet euch, hier zu rasten und den Aufbruch zu verschieben.")
        break

    # LINKER WEG: BRÜCKE
    if antwort == "links":
        print(
            "Ihr entscheidet euch für den linken Weg.\n"
            "Die Straße ist gut ausgebaut, breit genug für Kutschen und von vielen Füßen ausgetreten.\n\n"
            "Sie windet sich durch Hügel und zwischen Bäumen, immer weiter vom vertrauten Pfad weg.\n"
            "Nach einer guten Stunde Marsch beginnt die Umgebung sich zu verändern.\n\n"
            "Plötzlich bleibt einer von euch stehen.\n"
            "„Hört ihr das?“\n\n"
            "Ein leises Plätschern liegt in der Luft.\n"
            "Ihr folgt dem Geräusch, tretet hinaus an ein Flussbett.\n\n"
            "Vor euch spannt sich eine alte Brücke über das Wasser.\n"
            "Das Holz ist grau, rissig und vom Wetter gezeichnet.\n"
            "Der Wind lässt sie leicht schwanken.\n"
        )

        bruecke = frage_ja_nein("Wollt ihr die Brücke überqueren?")
        if bruecke == "nein":
            print(
                "Ihr entscheidet euch dagegen.\n"
                "Die Brücke wirkt zu alt. Zu instabil.\n\n"
                "Ihr sucht nach einem anderen Übergang – vergeblich.\n"
                "Also kehrt ihr zur Kreuzung zurück."
            )
            continue

        # Brücke wird versucht
        chance = random.uniform(0, 1)

        if chance < 0.9:
            print(
                "Der Mutigste von euch tritt langsam auf die Brücke.\n"
                "Das Holz knarrt unter dem Gewicht.\n"
                "Der erste Schritt hält.\n"
                "Der zweite auch.\n\n"
                "Beim dritten gibt das Holz nach.\n"
                "Mit einem lauten Krachen bricht eine Planke weg.\n\n"
                "Im letzten Augenblick greifen zwei von euch zu.\n"
                "Gemeinsam ziehen sie euch zurück auf festen Boden.\n\n"
                "Der Schreck sitzt tief.\n"
                "Ihr kehrt zur Kreuzung zurück."
            )
            continue

        # 10% Erfolg: Lager wird erreicht
        print(
            "Schritt für Schritt wagt sich einer nach dem anderen über die Brücke.\n"
            "Das Holz ächzt unter eurem Gewicht.\n"
            "Planken biegen sich, Nägel lösen sich, irgendwo knackt es bedrohlich.\n\n"
            "Ein leises Krachen hallt unter euch.\n"
            "Für einen Moment steht die Zeit still.\n\n"
            "Doch dann – ihr seid drüben.\n\n"
            "Jenseits des Flusses führt ein schmaler Pfad in den Wald.\n"
            "Die Bäume stehen dichter.\n"
            "Das Licht wird schwächer.\n"
            "Die Geräusche verstummen.\n\n"
            "Dann bemerkt ihr es:\n"
            "Ein metallischer, kalter Geruch – altes Eisen.\n\n"
            "Ihr folgt ihm, tiefer hinein.\n"
            "Und schließlich, zwischen den Stämmen, im fahlen Licht:\n\n"
            "Ein Lager.\n"
            "Ein glimmendes Feuer.\n"
            "Zelte.\n"
            "Und das Gefühl, dass ihr nicht die Ersten seid, die diesen Ort erreichen."
        )
        break  # Ende Kapitel 2 → weiter mit Lager-Kapitel

    # RECHTER WEG: DORF (mehrfach erkundbar)
    elif antwort == "rechts":
        print(
            "Ihr entscheidet euch für den rechten Weg.\n\n"
            "Der Pfad ist breit und gut ausgebaut.\n"
            "Kutschen rauschen an euch vorbei, das Knarren von Holzrädern liegt in der Luft.\n\n"
            "Ihr begegnet Menschen: Holzfäller, Kutscher, Wanderer.\n"
            "Immer wieder hört ihr Gesprächsfetzen:\n"
            "„…eine Brücke im Westen…“, „…ungefährlich ist sie nicht…“\n"
            "Und leise Stimmen, die von königlichen Truppen sprechen.\n\n"
            "Nach einiger Zeit lichtet sich der Weg.\n"
            "Vor euch liegt ein kleines Dorf: Häuser, Kirche, Markt.\n"
        )

        im_dorf = True
        while im_dorf:
            dorf_wahl = frage_dorf("Was wollt ihr im Dorf anschauen?")

            if dorf_wahl == "zurück":
                print("Ihr verlasst das Dorf und kehrt zur Kreuzung zurück.")
                im_dorf = False
                continue

            if dorf_wahl == "markt":
                print(
                    "Ihr geht über den kleinen Markt.\n"
                    "Es riecht nach Gewürzen, Blumen, altem Fisch und rohem Fleisch.\n\n"
                    "Ein Marktschreier ruft:\n"
                    "„Bestes Fleisch! Starkes Leder! Stoffe wie aus Königshäusern!“\n\n"
                    "Dann zerreißt ein Schrei die Geräuschkulisse:\n"
                    "„Dieb! Haltet ihn auf! Den Dieb!“\n\n"
                    "Ein dürrer Mann stößt beinahe mit euch zusammen und rast an euch vorbei.\n"
                    "Hinter ihm keucht der Händler, wütend, aber zu langsam.\n\n"
                    "Ein paar Minuten später seht ihr den Händler wieder – außer Atem.\n"
                    "Der Dieb ist längst verschwunden.\n"
                )
                continue

            if dorf_wahl == "kirche":
                print(
                    "Ihr geht auf die Kirche zu.\n"
                    "Der Turm ragt wie ein stummer Finger in den Himmel.\n\n"
                    "Innen ist es kalt. Licht fällt durch bunte Fenster.\n"
                    "Am Altar steht ein Geistlicher in schwarzer Robe.\n"
                    "Er hat euch noch nicht bemerkt.\n"
                )

                geistlicher = frage_ja_nein("Wollt ihr den alten Mann ansprechen?")
                if geistlicher == "ja":
                    print(
                        "Ohne sich umzudrehen spricht er leise:\n"
                        "„Ihr solltet nicht hier sein…“\n\n"
                        "„Ihr sucht Antworten. Doch das Tal gibt keine. Es nimmt.“\n"
                        "„Wenn ihr Stimmen hört, die euch kennen… antwortet ihnen nicht.“\n"
                    )
                else:
                    print(
                        "Ihr bleibt im Halbdunkel.\n"
                        "Der Geistliche sagt nur:\n"
                        "„Sie folgten einem Geruch. Kalter Rauch. Altes Eisen.“\n"
                    )

                print(
                    "Als ihr geht, sagt er noch:\n"
                    "„Der Wald prüft nicht eure Stärke. Er prüft, was ihr bereit seid zu verlieren.“\n"
                )
                continue

            if dorf_wahl == "häuser":
                print(
                    "Ihr bewegt euch zwischen den Häusern.\n"
                    "Alt, verwittert, Fensterläden schief.\n\n"
                    "Zwischen zwei Häusern sitzt der Mann vom Markt im Schatten.\n"
                    "Er frisst hastig, dann hebt er den Blick.\n\n"
                    "„Ihr gehört nicht in dieses Dorf“, sagt er ruhig.\n"
                    "„Also… was führt euch hierher?“\n"
                )

                dieb = frage_ja_nein("Wollt ihr euch mit dem Mann unterhalten?")
                if dieb == "nein":
                    print(
                        "Ihr lasst ihn sitzen.\n"
                        "Als ihr weitergeht, spürt ihr seinen Blick im Rücken –\n"
                        "und dieses leise Grinsen, das nicht verschwindet."
                    )
                    continue

                # Gespräch + Infos
                print(
                    "Der Dieb wischt sich mit dem Ärmel über den Mund und lehnt sich zurück.\n"
                    "„Ihr seid keine Händler… und keine Holzfäller.“\n"
                    "„Wenn ihr Antworten sucht… kostet das.“\n"
                )

                info = frage_ja_nein("Fragt ihr ihn nach Informationen über den Wald und das Tal?")
                if info == "ja":
                    chance = random.uniform(0, 1)

                    if chance < 0.4:
                        print(
                            "Er flüstert:\n"
                            "„Der Geruch… kalter Rauch. Altes Eisen.\n"
                            "Folgt ihm, nicht den Wegen.“\n"
                        )
                    elif chance < 0.8:
                        print(
                            "Er zuckt mit den Schultern.\n"
                            "„Vielleicht hilft es euch. Vielleicht auch nicht.“\n"
                            "Seine Worte bleiben bruchstückhaft.\n"
                        )
                    else:
                        print(
                            "Er lächelt schief.\n"
                            "„Ja, ja… ich weiß etwas.“\n"
                            "Doch irgendetwas daran fühlt sich falsch an.\n"
                        )
                else:
                    print(
                        "„Besser so“, sagt er leise.\n"
                        "„Manches Wissen frisst sich fest.“\n"
                    )

                # Guide anbieten (innerhalb des Gesprächs!)
                frage_guide = frage_ja_nein("Wollt ihr den Dieb anheuern, damit er euch den Weg zeigt?")
                if frage_guide == "ja":
                    chance = random.uniform(0, 1)

                    if chance < 0.6:
                        print(
                            "Er lacht trocken.\n"
                            "„Dorthin gehe ich nicht zurück. Nicht für Gold. Für keinen Preis.“\n"
                            "Und verschwindet zwischen den Häusern.\n"
                        )

                    else:
                        print(
                            "Er nickt langsam.\n"
                            "„Gut. Ich bringe euch so weit, wie ich kann.“\n"
                            "„Wenn ich sage, dass wir umkehren – dann tut ihr es.“\n"
                            "Der Mann tritt aus dem Schatten zwischen den Häusern hervor.\n"
                            "Für einen Moment wirkt er kleiner, als ihr ihn in Erinnerung hattet.\n"
                            "Dann richtet er sich auf.\n\n"
                            "„Hört zu“, sagt er leise.\n"
                            "„Ich kenne Wege, die keine Karten zeigen. Pfade, die nur bestehen, solange man sie nicht beim Namen nennt.“\n\n"
                            "Sein Blick wandert über jeden von euch.\n"
                            "Nicht prüfend.\n"
                            "Abschätzend.\n\n"
                            "„Aber was wir betreten, will nicht gefunden werden“, fährt er fort.\n"
                            "„Es duldet keinen Lärm. Keine falschen Fragen.\n"
                            "Und keine Umkehr, wenn man zu weit gegangen ist.“\n\n"
                            "Er zieht den Mantel enger um sich.\n\n"
                            "„Ab hier geht ihr nicht mehr allein.“\n\n"
                            "Für einen Moment scheint der Wald näher zu rücken.\n"
                            "Die Geräusche werden leiser.\n\n"
                            "Und ihr wisst:\n"
                            "Diese Entscheidung wird euch schneller ans Ziel führen.\n"
                            "Oder tiefer hinein."

                        )
                else:
                    print(
                        "Ihr lehnt ab.\n"
                        "Der Dieb sagt nichts mehr – aber sein Blick bleibt an euch hängen.\n"
                    )
                continue

    # VORNE: Platzhalter (Tierpfad / Geruch -> Lager)
    elif antwort == "vorne":
        print(
            "weg vom dorf zur Kreuzung zurück"
            "untersuchung der krezung"
            "einen neuen weg gefunden"
            "wichtig in der darstellung des prints das beachtet werden muss das es so geschrieben ist das man sowohl aus dem dorf als"
            "auch von der brücke kommen kann und es sinn macht"
            "Vor euch liegt ein alter Tierpfad.\n"
            "Dunkel, eng, dicht verwachsen.\n"
            "Das Ende ist nicht in Sicht.\n"
            "Nur ein leises Knacken – und ein undefinierbarer Geruch.\n"
            "Der Pfad wirkt, als würde er euch rufen.\n"
        )
        break





