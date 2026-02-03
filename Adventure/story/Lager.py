from os import WCONTINUED

from Adventure.story.Befragung import frage_ja_nein


def frage_lager(frage: str) -> str:
    erlaubte = ["karte", "feuerstelle", "unterkunft", "Spuren", "zurück"]
    eingabe = ""
    while eingabe not in erlaubte:
        eingabe = input(frage + " (Karte/Feuerstelle/Unterkunft/Spuren/zurück): ").strip().lower()
        if eingabe not in erlaubte:
            print("Ungültige Wahl. Bitte wähle: Häuser, Kirche, Markt oder zurück.")
    return eingabe

def frage_ja_nein(frage: str) -> str:
    antwort = ""
    while antwort not in ["ja", "nein"]:
        antwort = input(frage + " (ja/nein): ").strip().lower()
    return antwort


print(
    "Nach Stunden im Wald senkt sich die Dämmerung erneut wie ein Gewicht auf eure Schultern.\n"
    "Der Himmel verdunkelt sich schneller, als es euch lieb ist –\n"
    "kaum habt ihr euch an das Tageslicht gewöhnt, beginnt es bereits zu sterben.\n\n"
    "Dann seht ihr es.\n\n"
    "Zwischen den Bäumen liegt ein Lager.\n"
    "Kein altes, überwuchertes Lager.\n"
    "Keines, das seit Wochen verlassen ist.\n\n"
    "Ein echtes Lager.\n\n"
    "Ein Feuer glimmt noch.\n"
    "Nicht hell – aber warm genug, um zu wissen:\n"
    "Wer hier war, ist erst vor kurzer Zeit gegangen.\n\n"
    "Daneben stehen zwei Zelte.\n"
    "Eines halb eingestürzt, hastig verlassen.\n"
    "Das andere ordentlich.\n"
    "Zu ordentlich.\n\n"
    "Essensreste liegen im Dreck.\n"
    "Ein Becher ist umgekippt, der Inhalt längst im Boden versickert.\n\n"
    "Im Schlamm erkennt ihr Spuren.\n"
    "Viele.\n"
    "Einige verwischt.\n"
    "Andere wirken, als hätte jemand bewusst versucht, sie unkenntlich zu machen.\n\n"
    "Auf einem flachen Stein liegt eine Karte.\n"
    "Daneben: eine zusammengefaltete Notiz.\n\n"
    "Der Wald ist still.\n"
    "Nicht ruhig.\n"
    "Still.\n\n"
    "So, als würde er abwarten,\n"
    "ob ihr den Mut habt,\n"
    "näher zu treten."
)

print("ankunft im lager mit umschauen , man sieht eine kleine Feuerstelle, man sieht zelte manche stehen noch andere sind in sich zusammen gefallen, ihr könnt spuren im schlamm endecken und einen kleinen Tisch mit einer karte und einen Kompass.")
#1 Ankunft im Lager
Lager = True
while Lager:
    antwort = frage_lager("Was wollt ihr euch als erstes anschauen?(Karte/Feuerstelle/Unterkunft/Spuren)")
    if antwort == "Karte":
        print(ihr schaut euch die karte an, sie sieht selbstgezeichnet aus , ihr seht auf dieser Karte das Lager , das Dorf , die Brücke und die Burg wo ihr eure reise gestartet habt. aber auch eine neiúe route die zu einem großen berg führt.)

#feuerstelle
    if antwort == "Feuerstelle":
        print(ihr geht zur Feuerstelle, feuer glimmt noch etwas, neben dem feuer liegt noch etwas Holz das kommt euch ganz rech, euch ist kalt ihr wollt euch etwas wärmen, neben dem feuer liegt ein alter leder beutel aus dem wasser ausgelaufen ist, daneben liegt noch etwas essen im dreck, ihr fragt euch was hier wohl passiert ist.)
#zelte
    if antwort == "Unterkunft":
        print(ihr geht zu den Unterkünkten,manche von den Zelten sind zusammengefallen,manche stehen noch, es sieht aber nach einem schnellen aufbuch aus, hastig zusammengepackt aber dennoch nicht mitgenommen.neben einem zelt liegt noch etwas Ausrüstung, eine leichte rüstung und ein kurz schwert, ihr fragt euch wem diese dinge gehören.)

#3Spuren im Boden
    if antwort == "Spuren"
        print(ihr schaut euch weiter um, und findet in der nähe der zelte spuren im schlamm es sind fußspuren, von wie vielen könnt ihr nicht bestimmen.ihr verfolgt die spuren mit euren augen , sie führen in dem wald)


    spuren = frage_ja_nein("wollt ihr den spuren folgen ?Ja/Nein")
        if antwort == "nein"

            print(ihr entscheidet euch dazu den spuren zu folgen, ihr bildet euch ein etwas zu hören ganz leise. ihr folgt den spuren, einen hang hinunter wieder tiefer in den wald ihr seht in der ferne eine kleine lichtung. auf der lichtung seht ihr jemanden einen mann und er scheint sich gegen jemanden oder etwas zu verteidigen, wollt ihr zur lichtung gehen und euch das näher anschauen?
            )
        lichtung= frage_ja_nein(Wollt ihr zur lichtung laufen und euch die situation näher anschauen?)
            if antwort == "nein":
                print(ihr
                wollt
                nicht
                schon
                wieder in diesen
                düsteren
                Wald
                gehen
                und
                entscheidet
                euch
                dafür
                euch
                weiter
                im
                Lager
                umzuschauen.)
                continue

            else:
                print(ihr fang an zu laufen, schnell in richtug der lichtung, ihr seht den mann ein hagerer mann, dünn und schmal es schein ein knappe zu sein kein kämpfer, er hat einen großen ast in der hand aber als waffe wird das wohl kaum eignen. ihr blick weg von ihm und seht 3 große Wölfen sie haben ihn in die enge getrieben. wollt ihr in seinen schicksal überlassen

            kampf_1 =frage_ja_nein(Wollt ihr dem Mann zur hilfe eulen oder in den Wölfen überlassen?JA/Nein)
                print("besprecht euch ein kampf ist nie ohne Folgen aber viel Zeit habt ihr nicht")
                if antwort == "nein"
                    print("ihr besprecht euch und entscheidet ein kampf wäre jetzt nicht gut ihr seid wegen eines anderen auftrages hier und diesen müsst ihr nachgehen. ein kampf wäre sowieo aussichtslos , das schicksal hat für ihn schon entschieden. ih rkehrt zum lager zurück")
                else:
                print("ihr habt euch entschieden, ihr könnt euch nicht anschauen, das so ein junger mensch von Wölfen zerfleischt wird")

                #hier soll das kampfsystem integriert werden lass uns das gleich besprechen

#4störmoment im Lager
#5Der Knappe/überlebende
#6kampf knappe stirbt