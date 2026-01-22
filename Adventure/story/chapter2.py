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
#weg 2: eine sich windender pfad man hört rauschen und leichtes plätschern, Sackgasse die Brücke ist zu Morsch sie würde einstürtzen beim überwinden
#weg3: ein alter Tierpfad dunkel eng dicht, das Ende ist nicht in sicht nur leises knacken und ein undefinierbarer geruch. hinweis 2 geruch führt zum lager

#3 ankunft im lager
print(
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
