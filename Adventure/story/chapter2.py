import random

#Kapitel 2 Aufbruch in ein neues Abenteuer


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

def farge_dorf(frage):
    dorf = ["kirche", "markt", "häuser"]
    antwort = ""
    while antwort not in dorf:
        antwort = input(frage).strip().lower()
    return antwort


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
            else:
                print("")
                #hier muss noch ein else block hin was passiert wenn sie es doch schaffen die brücke zu überqueren

            elif antwort == "nein":
                print(
                    "Nach kurzem Abwägen entscheidet ihr euch dagegen.\n"
                    "Die Brücke ist zu alt. Zu instabil.\n\n"
                    "Ihr sucht nach einem anderen Übergang – vergeblich.\n\n"
                    "Schließlich kehrt ihr zur Kreuzung zurück.\n"
                    "Noch ist Zeit, einen anderen Weg zu wählen."
                )
                continue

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

        kleines_dorf = frage_dorf ("Was wollt ihr als erstes anschauen?Häuser/Kirche/Markt")

        if antwort == "markt":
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

        elif antwort == "kirche"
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

            geistlicher = frage_ja_nein("Wollt ihr den Alten Mann ansprechen?")

            if antwort == "ja":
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
                print(
                    "Als ihr euch zum Gehen wendet, spricht der Geistliche ein letztes Mal:\n\n"
                    "„Der Wald prüft nicht eure Stärke.“\n"
                    "„Er prüft, was ihr bereit seid zu verlieren.“\n\n"
                    "Die Kirchentüren fallen hinter euch ins Schloss.\n"
                    "Der Markt draußen wirkt plötzlich lauter.\n"
                    "Aber nicht beruhigend."
                )
                continue

            elif antwort == "nein":
                print(
                    "Der Geistliche deutet zum Altar.\n\n"
                    "„Sie haben hier gerastet. Der Aufklärungstrupp.\n"
                    "Bevor sie weiterzogen.“\n\n"
                    "Er schluckt.\n\n"
                    "„Sie folgten keinem Weg.\n"
                    "Sie folgten einem Geruch.\n"
                    "Kalter Rauch. Altes Eisen.“\n\n"
                    "Langsam sieht er euch wieder an.\n\n"
                    "„Wenn ihr das Lager findet…\n"
                    "achtet darauf, was fehlt.\n"
                    "Nicht nur darauf, was dort liegt.“\n\n"
                    "Er macht das Zeichen des Schutzes.\n"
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
)
