import random

#Kapitel 2 Aufbruch in ein neues Abenteuer

#def nochmal überarbeiten wie bei frage_dorf
def frage_ja_nein(frage):
    antwort = ""
    while antwort not in ["ja", "nein"]:
        antwort = input(frage).strip().lower()
    return antwort

def frage_richtungen(frage):
    richtungen = ["links", "rechts", "vorne", "zurück", "beenden"]
    antwort = ""
    while antwort not in richtungen :
        antwort = input(frage).strip().lower()
    return antwort


def frage_dorf(frage: str) -> str:
    erlaubte = ["häuser", "kirche", "markt"]
    eingabe = ""
    while eingabe not in erlaubte:
        eingabe = input(frage + " (Häuser/Kirche/Markt): ").strip().lower()
        if eingabe not in erlaubte:
            print("Ungültige Wahl. Bitte wähle: Häuser, Kirche oder Markt.")
    return eingabe

kreuzung = True
#Einleitung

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



#1 ablauf marsch in den wald
#2 erster if/else block (erste kreuzung, kleine Erkundung )
#weg 1: ausgebauter weg, wird begangen und befahren von kutschen, Hinweis 1 gerüchte über einen Berg über Königliche Truppen
#weg3: ein alter Tierpfad dunkel eng dicht, das Ende ist nicht in sicht nur leises knacken und ein undefinierbarer geruch. hinweis 2 geruch führt zum lager
while kreuzung:
    antwort = ""
    antwort = frage_richtungen("Ihr steht vor der Kreuzung, wohin wollt ihr als erstes gehen? links/rechts/vorne")

    #linker Weg führt zur Brücke
    if antwort == "links":
        print(
            "Ihr entscheidet euch für den linken Weg.\n"
            "Die Straße ist gut ausgebaut, breit genug für Kutschen und von vielen Füßen ausgetreten.\n\n"
            "Sie windet sich durch Hügel und zwischen Bäumen, immer weiter vom vertrauten Pfad weg.\n"
            "Nach unzähligen Kurven und einer guten Stunde Marsch beginnt die Umgebung sich zu verändern.\n\n"
            "Plötzlich bleibt einer von euch stehen.\n"
            "„Hört ihr das?“\n\n"
            "Ein leises Plätschern liegt in der Luft.\n"
            "Ihr folgt dem Geräusch, verlasst den Wald – und tretet hinaus an ein Flussbett.\n\n"
            "Vor euch spannt sich eine alte Brücke über das Wasser.\n"
            "Das Holz ist grau, rissig und vom Wetter gezeichnet.\n"
            "Der Wind lässt sie leicht schwanken."
        )
        print(
            "Ihr untersucht die Umgebung.\n"
            "Kein anderer Übergang ist zu sehen.\n\n"
            "Einer von euch fragt leise:\n"
            "„Was machen wir?“"
        )

        bruecke = frage_ja_nein("Möchtet ihr versuchen die Brücke zu überqueren oder einen anderen Weg suchen?")

        if antwort == "ja":
            chance = random.uniform(0, 1)
            if chance < 0.9:
                print(
                    "Der Mutigste von euch tritt langsam auf die Brücke.\n"
                    "Das Holz knarrt unter dem Gewicht.\n"
                    "Die Planken schwingen im Wind.\n\n"
                    "Der erste Schritt hält.\n"
                    "Der zweite auch.\n\n"
                    "Beim dritten gibt das Holz nach.\n\n"
                    "Mit einem lauten Krachen bricht eine Planke weg.\n"
                    "Für einen Moment scheint alles stillzustehen.\n\n"
                    "Adrenalin schießt durch euren Körper.\n"
                    "Ein Schrei hallt über das Wasser.\n\n"
                    "Im letzten Augenblick greifen zwei von euch zu.\n"
                    "Hände packen Arme.\n"
                    "Gemeinsam ziehen sie euch zurück auf festen Boden."
                )

                print(
                    "Ihr braucht einen Moment, um wieder zu Atem zu kommen.\n\n"
                    "Der Schreck sitzt tief.\n"
                    "Euch wird klar:\n"
                    "Auch kleine, unscheinbare Dinge können in diesen Wäldern tödlich sein.\n\n"
                    "Gemeinsam entscheidet ihr euch zur Umkehr.\n"
                    "Noch ist es früh am Tag.\n"
                    "An der Kreuzung warten andere Wege."
                )
                continue

            elif antwort == "nein":
                print(
                    "Nach kurzem Abwägen entscheidet ihr euch dagegen.\n"
                    "Die Brücke ist zu alt. Zu instabil.\n\n"
                    "Ihr sucht nach einem anderen Übergang – vergeblich.\n\n"
                    "Schließlich kehrt ihr zur Kreuzung zurück.\n"
                    "Noch ist Zeit, einen anderen Weg zu wählen."
                )
                continue

            else:
                print(
                    "Schritt für Schritt wagt sich einer nach dem anderen über die Brücke.\n"
                    "Das Holz ächzt unter eurem Gewicht.\n"
                    "Nägel lösen sich, Planken biegen sich, Seile spannen sich knirschend im Wind.\n\n"
                    "Jeder Schritt fühlt sich an wie ein Fehler.\n"
                    "Jeder Atemzug wie eine Entscheidung zu viel.\n\n"
                    "Ein leises Krachen hallt unter euch.\n"
                    "Für einen Moment steht die Zeit still.\n\n"
                    "Doch dann – ihr seid drüben.\n\n"
                    "Kein Jubel.\n"
                    "Kein Lachen.\n"
                    "Nur erleichtertes Atmen.\n\n"
                    "Wie durch ein Wunder ist niemand verletzt.\n"
                    "Aber ihr wisst: Noch einmal hätte diese Brücke euch nicht getragen.\n\n"
                    "Jenseits des Flusses führt ein schmaler Pfad in den Wald.\n"
                    "Die Bäume stehen dichter.\n"
                    "Das Licht wird schwächer.\n"
                    "Die Geräusche verstummen.\n\n"
                    "Dann bemerkt ihr es.\n\n"
                    "Einen Geruch.\n"
                    "Metallisch.\n"
                    "Kalt.\n"
                    "Alt.\n\n"
                    "Ihr folgt ihm, tiefer in den Wald.\n"
                    "Keiner spricht.\n\n"
                    "Und schließlich – zwischen den Stämmen, im fahlen Licht –\n"
                    "seht ihr es.\n\n"
                    "Ein Lager.\n\n"
                    "Ein glimmendes Feuer.\n"
                    "Zelte.\n"
                    "Und das Gefühl, dass ihr nicht die Ersten seid, die diesen Ort erreichen."
                )
                break


    elif antwort == "rechts":
        print(
            "Ihr entscheidet euch für den rechten Weg.\n\n"
            "Der Pfad ist breit und gut ausgebaut.\n"
            "Kutschen rauschen an euch vorbei, das Knarren von Holzrädern liegt in der Luft.\n\n"
            "Ihr begegnet Menschen.\n"
            "Holzfäller mit schweren Äxten auf den Schultern.\n"
            "Kutscher, die Stroh und Balken transportieren.\n"
            "Wanderer, die sich lachend unterhalten.\n\n"
            "Immer wieder hört ihr Gesprächsfetzen.\n\n"
            "„…eine Brücke im Westen…“\n"
            "„…führt über den Fluss, aber ungefährlich ist sie nicht…“\n\n"
            "Andere reden über ihre Arbeit, fluchen über das Wetter oder beklagen sich über lange Tage.\n\n"
            "Zwischen all dem hört ihr auch anderes:\n"
            "leise Stimmen, die von königlichen Truppen sprechen.\n"
            "Von Soldaten, die in den letzten Tagen hier durchgezogen sind.\n"
            "Und von einigen, die nie zurückgekehrt sein sollen.\n\n"
            "Nach einiger Zeit lichtet sich der Weg.\n\n"
            "Vor euch liegt ein kleines Dorf.\n"
            "Eine Handvoll Häuser.\n"
            "Eine Kirche mit verwitterten Mauern und einem hohem Turm.\n"
            "Ein kleiner Markt, auf dem Waren verkauft werden.\n\n"
            "Ihr bleibt stehen und schaut euch um.\n"
            "Der Wald wirkt hier weiter entfernt.\n"
            "Aber nicht weniger präsent."

        )

        dorf_wahl = frage_dorf("Was wollt ihr als erstes anschauen?")

        if dorf_wahl == "markt":
            print(
                "Ihr geht über den kleinen Markt.\n"
                "Es riecht nach Gewürzen, frischen Blumen, altem Fisch und rohem Fleisch.\n\n"
                "Überall wird gehandelt.\n"
                "Münzen klirren.\n"
                "Stimmen überschlagen sich.\n\n"
                "Ein Marktschreier ruft:\n"
                "„Bestes Fleisch! Starkes Leder! Stoffe wie aus Königshäusern!“\n\n"
                "Dann zerreißt ein Schrei die Geräuschkulisse:\n"
                "„Dieb! Haltet ihn auf! Den Dieb!“\n\n"
                "Ein dürrer Mann stößt beinahe mit euch zusammen und rast an euch vorbei.\n"
                "Hinter ihm keucht der Händler, wütend, aber deutlich zu langsam.\n\n"
                "Ein paar Minuten später seht ihr den Händler wieder – außer Atem, rot im Gesicht.\n"
                "Der Dieb ist längst verschwunden.\n\n"
                "Einige Dorfbewohner lachen.\n"
                "Andere schauen weg, als wäre das hier normal."
            )
            continue

        elif dorf_wahl == "kirche":
            print(
                "Ihr geht auf die Kirche zu.\n"
                "Aus der Nähe wirkt sie größer, als sie eben noch aussah.\n"
                "Der Turm ragt wie ein stummer Finger in den Himmel.\n\n"
                "Ihr steigt die steinigen Stufen hinauf.\n"
                "Vor euch stehen große Eisentore.\n\n"
                "Als ihr den Griff umfasst und drückt, gibt das Metall mit einem schweren Knarren nach.\n"
                "Ihr tretet ein.\n\n"
                "Im Inneren ist es kalt.\n"
                "Licht fällt durch bunte Fenster und zerbricht in farbige Streifen auf dem Boden.\n"
                "Es riecht nach Kerzenwachs und Weihrauch.\n\n"
                "Am Ende des Raumes hängt ein großes Holzkreuz.\n"
                "Darunter steht ein steinerner Altar.\n\n"
                "Daneben: eine Gestalt in einer schwarzen Robe.\n"
                "Ein Geistlicher.\n\n"
                "Er hat euch noch nicht bemerkt."
            )

            geistlicher = frage_ja_nein("Wollt ihr den alten Mann ansprechen? (ja/nein): ")

            if geistlicher == "ja":
                print(
                    "Ihr macht ein paar Schritte nach vorn.\n"
                    "Eure Schritte hallen über den Steinboden.\n\n"
                    "Die Gestalt am Altar bewegt sich nicht.\n\n"
                    "Dann – ohne sich umzudrehen – spricht der Geistliche leise:\n"
                    "„Ihr solltet nicht hier sein…“\n\n"
                    "Seine Stimme klingt, als hätte er seit Tagen nicht geschlafen.\n\n"
                    "Langsam dreht er den Kopf.\n"
                    "Nur ein wenig.\n\n"
                    "Der Geistliche wendet sich euch nun ganz zu.\n"
                    "Sein Blick bleibt einen Moment auf jedem von euch liegen.\n\n"
                    "„Ihr sucht Antworten“, sagt er leise.\n"
                    "„Doch das Tal gibt keine Antworten. Es nimmt.“\n\n"
                    "Er fährt sich mit zitternden Fingern über die Stirn.\n\n"
                    "„Die Männer, die ihr gesehen habt… sie haben nicht überlebt.\n"
                    "Nicht wirklich.\n"
                    "Etwas ist mit ihnen zurückgekehrt.“\n\n"
                    "Er senkt die Stimme.\n"
                    "„Etwas, das sich erinnert.\n"
                    "An Schritte.\n"
                    "An Stimmen.\n"
                    "An Schuld.“"
                )
            else:
                print(
                    "Ihr bleibt im Halbdunkel stehen.\n"
                    "Der Geistliche hebt den Blick kaum.\n\n"
                    "„Sie haben hier gerastet. Der Aufklärungstrupp.\n"
                    "Bevor sie weiterzogen.“\n\n"
                    "Er schluckt.\n\n"
                    "„Sie folgten keinem Weg.\n"
                    "Sie folgten einem Geruch.\n"
                    "Kalter Rauch. Altes Eisen.“\n\n"
                    "Langsam sieht er euch an.\n\n"
                    "„Wenn ihr das Lager findet…\n"
                    "achtet darauf, was fehlt.\n"
                    "Nicht nur darauf, was dort liegt.“\n\n"
                    "„Und wenn ihr Stimmen hört, die euch kennen…\n"
                    "antwortet ihnen nicht.“"
                )

            print(
                "Als ihr euch zum Gehen wendet, spricht der Geistliche ein letztes Mal:\n\n"
                "„Der Wald prüft nicht eure Stärke.“\n"
                "„Er prüft, was ihr bereit seid zu verlieren.“\n\n"
                "Die Kirchentüren fallen hinter euch ins Schloss.\n"
                "Der Markt draußen wirkt plötzlich lauter.\n"
                "Aber nicht beruhigend."
            )
            continue

        elif dorf_wahl == "häuser":
            print(
                "Ihr verlasst den Markt und bewegt euch zwischen den Häusern des Dorfes.\n"
                "Einige sind alt und verwittert.\n"
                "Holz ist gesplittert, Fensterläden hängen schief in den Angeln.\n\n"
                "Zwischen zwei Häusern bleibt ihr stehen.\n\n"
                "Dort sitzt jemand im Schatten.\n"
                "Der Mann vom Markt.\n\n"
                "Er kauert auf einer Holzkiste und verschlingt hastig etwas Essbares.\n"
                "Fettige Finger.\n"
                "Krümel im Bart.\n\n"
                "Als er euch bemerkt, hält er inne.\n\n"
                "Langsam hebt er den Blick.\n"
                "Ein schiefes, verschmitztes Grinsen zieht über sein Gesicht.\n\n"
                "„Ihr gehört nicht in dieses Dorf“, sagt er ruhig.\n\n"
                "Seine Augen mustern euch aufmerksam.\n"
                "Zu aufmerksam.\n\n"
                "„Also…“\n"
                "„Was führt euch hierher?“"
            )

            dieb = frage_ja_nein("Wollt ihr euch mit dem Mann unterhalten? (ja/nein): ")

            if dieb == "ja":
                print(
                    "Der Dieb wischt sich mit dem Ärmel über den Mund und lehnt sich zurück.\n"
                    "„Ihr seid keine Händler… und keine Holzfäller.“\n"
                    "Sein Blick wird schmal.\n"
                    "„Wenn ihr Ärger sucht, seid ihr hier richtig. Wenn ihr Antworten sucht… kostet das.“"
                )
                info = frage_ja_nein("Fragt ihr ihn nach Informationen über den Wald und das Tal? (ja/nein): ")

                if info == "ja":
                    chance = random.uniform(0, 1)

                    if chance < 0.4:
                        print(
                            "Der Dieb lehnt sich näher zu euch.\n"
                            "„Der Geruch… kalter Rauch. Altes Eisen.\n"
                            "Folgt ihm, nicht den Wegen.“\n"
                            "Er nennt euch eine Richtung, die euch später Zeit sparen könnte."
                        )

                    elif chance < 0.8:
                        print(
                            "Der Dieb zuckt mit den Schultern.\n"
                            "„Vielleicht hilft es euch. Vielleicht auch nicht.“\n"
                            "Seine Worte sind bruchstückhaft – manches klingt widersprüchlich."
                        )

                    else:
                        print(
                            "Der Dieb lächelt schief.\n"
                            "„Ja, ja… ich weiß etwas.“\n"
                            "Doch irgendetwas an seinen Worten fühlt sich falsch an."
                        )

                else:
                    print(
                        "Der Dieb mustert euch einen Moment lang.\n"
                        "„Besser so“, sagt er leise.\n"
                        "„Manches Wissen frisst sich fest.“"
                    )

                continue

            frage_guide = frage_ja_nein("Möchtest ihr den  Dieb als verpflichten damit er euch den weg zeigt?")

            if frage_guide == "ja":
                chance = random.uniform(0, 1)

                if chance < 0.3:
                    print(
                        "Der Dieb verzieht das Gesicht und stößt ein trockenes Lachen aus.\n"
                        "„Ihr habt sie wohl nicht mehr alle“, sagt er leise.\n"
                        "„Dorthin gehe ich nicht zurück. Nicht für Gold. Für keinen Preis der Welt.“\n\n"
                        "Er steht auf, wischt sich die Hände an der Hose ab.\n"
                        "„Ich stehle lieber Brot und verschwinde im Schatten,\n"
                        "als in diesem Wald zu sterben.“\n\n"
                        "Ohne euch eines weiteren Blickes zu würdigen,\n"
                        "verschwindet er zwischen den Häusern."
                    )

                elif chance < 0.7:
                    print(
                        "Der Dieb kneift die Augen zusammen und mustert euch lange.\n\n"
                        "„Vielleicht…“, murmelt er schließlich.\n"
                        "„Vielleicht kenne ich Wege, die andere nicht kennen“\n\n"
                        "Er lehnt sich näher.\n"
                        "„Aber umsonst gibt hier nichts.“\n\n"
                        "Er fordert einen Teil der Belohnung.\n"
                        "Wie groß dieser Teil ist, sagt er nicht.\n\n"
                        "Ob er euch führen wird – oder euch verrät –\n"
                        "kann im Moment niemand sagen."
                    )
                else:
                    print(
                        "Der Dieb schweigt lange.\n\n"
                        "Dann nickt er langsam.\n"
                        "„Gut“, sagt er.\n"
                        "„Ich bringe euch so weit, wie ich kann.“\n\n"
                        "Er warnt euch vor falschen Pfaden,\n"
                        "vor Geräuschen, die nicht verfolgt werden sollten,\n"
                        "und vor einem Geruch, dem man besser nicht zu lange folgt.\n\n"
                        "„Aber hört zu“, fügt er hinzu.\n"
                        "„Wenn ich sage, dass wir umkehren – dann tut ihr es.“\n\n"
                        "Ihr könnt mir vertrauen.... sagt er .\n"
                        "Doch niemand von euch ist sich sicher,\n"
                        "ob er euch retten wird – oder euch tiefer hineinführt."
                    )

            else:
                print(
                    "Ihr schenkt ihm keinen weiteren Blick.\n"
                    "Als ihr weitergeht, spürt ihr seinen Blick im Rücken –\n"
                    "und das leise Grinsen, das nicht verschwindet."
                )
                continue





    #3 ankunft im lager
    "Nach Stunden im Wald senkt sich die Dämmerung erneut wie ein Gewicht auf eure Schultern.\n"
    "Der Himmel wird dunkler, bevor ihr euch überhaupt daran gewöhnt habt, dass es Tag war.\n\n"
    "Dann seht ihr es.\n\n"
    "Zwischen den Bäumen liegt ein Lager.\n"
    "Kein altes, verfallenes Lager.\n"
    "Ein echtes.\n\n"
    "Ein Feuer glimmt noch.\n"
    "Nicht hell – aber warm genug, dass es erst vor kurzer Zeit verlassen wurde.\n\n"
    "Daneben stehen zwei Zelte.\n"
    "Eines halb eingestürzt.\n"
    "Das andere ordentlich… zu ordentlich.\n\n"
    "Essensreste liegen im Dreck.\n"
    "Ein Becher ist umgekippt.\n"
    "Und im Schlamm sieht man Spuren – viele.\n"
    "Einige sind verwischt.\n"
    "Andere wirken, als wären sie absichtlich zerstört worden.\n\n"
    "Auf einem flachen Stein liegt eine Karte.\n"
    "Daneben: eine Notiz.\n\n"
    "Der Wald ist still.\n"
    "So still, als würde er abwarten, ob ihr euch traut, näher zu treten."

