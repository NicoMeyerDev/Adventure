import random

def frage_ja_nein(frage):
    antwort = ""
    while antwort not in ["ja", "nein"]:
        antwort = input(frage).strip().lower()
    return antwort

def frage_richtungen(frage):
    richtungen = ["links", "rechts", "vorne", "zurück"]
    antwort = ""
    while antwort not in richtungen :
        antwort = input(frage).strip().lower()
    return antwort


print("Du befindest dich auf dem Boden einer Lichtung, dein Kopf schmerzt und du weißt nicht, wie du dorthin gelangt bist...")

name = input("Wie lautet dein Name? ").strip()
print(f"Sei gegrüßt, {name}. Bist du bereit für eine Reise?")
print("Du reibst dir den Kopf und schaust dich um, um dich herum ist dunkler Wald.")

antwort = frage_ja_nein("Möchtest du aufstehen?")

if antwort == "nein":
    print("Du bleibst weiter liegen und ruhst dich weiter aus.")
    quit()

print("Du stehst auf und siehst dich genauer um...")


# ZENTRALER SPIEL-LOOP
while spiel_laeuft:
    antwort = ""

    # Richtungswahl an der Lichtung
    print("Links von dir erkennst du einen Weg, dieser führt wohl tiefer in den Wald.")
    print("Rechts von dir siehst du einen Weg mit einem Schild, auf dem etwas steht. Von hier kannst du es aber nicht entziffern.")
    print("Vor dir in der Ferne siehst du einen Bach mit einer kleinen Brücke. Ob diese noch stabil genug zum Überqueren ist?")
    print("Hinter dir hörst du leise flüsternde Stimmen. Wer könnte das nur sein?")
    antwort = frage_richtungen("In welche Richtung möchtest du gehen? ")

    if antwort == "links":
        print(
            "Du gehst nach links. Der Weg führt tiefer in den Wald hinein. "
            "Es wird stiller und stiller, bis du auf ein Wildschwein triffst... "
            "Noch hat es dich nicht entdeckt."
        )

        wildschwein = frage_ja_nein("Möchtest du das Wildschwein bekämpfen?\n")

        if wildschwein == "ja":
            chance = random.uniform(0,1)
            if chance < 0.6: #chance liegt bei 60 prozent das du getötet wirst
                print("Das Wildschwein wird wütend, stürmt auf dich zu und tötet dich!")
                break
            else:
                print("Du besiegst das Wildschwein")
                continue

        elif wildschwein == "nein":
                print("Du fließt erfolgreich und bist wieder bei der Lichtung")
                continue

    elif antwort == "rechts":
        print(
        "Du gehst nach rechts und näherst dich dem Schild, um es besser lesen zu können. "
        "Die Schrift ist verblasst und von Moos überwachsen."
        )

        schild = frage_ja_nein("Möchtest du das Schild untersuchen, um die Schrift zu entziffern? (ja/nein): ")

        if schild == "ja":
            chance = random.uniform(0, 1)

            if chance <= 0.5:
                print(
                    "Du schaffst es, die Schrift zu entziffern. Dort steht geschrieben: "
                    "'Auf diesem Weg lauern Gefahren, die nur die tapfersten Helden bestehen können.'"
                )
            else:
                print(
                    "Du versuchst, die Schrift zu entziffern, aber das Moos und die verblasste Tinte "
                    "lassen sich nicht klar erkennen."
                )
            continue  # zurück zur Lichtung

        elif schild == "nein":
            print("Du ignorierst das Schild und gehst den Weg einfach weiter.")
            break


    elif antwort == "vorne":
        print(
            "Du gehst nach vorne, näher an den Bach und die Brücke. Du hörst den Bach plätschern und sprudeln. "
            "Doch du merkst schnell, dass er zu tief und zu breit zum Durchqueren ist. "
            "Dir bleibt also nur noch die Brücke."
        )

        bruecke = frage_ja_nein("Möchtest du die Brücke überqueren? (ja/nein): ")

        if bruecke == "ja":
            print("Die Brücke ist aus Stein gebaut. Sie wirkt stabil und wird dich tragen.")
            continue  # zurück zur Lichtung (oder später: weiter in eine neue Szene)

        elif bruecke == "nein":
            print("Du traust dieser Brücke nicht. Du suchst dir einen anderen Weg.")
            continue


    elif antwort == "zurück":
        print(f"Du zögerst. Noch bist du nicht bereit, {name}."
              "Willst du dich umdrehen und den Stimmen folgen oder weiter hier stehen und nichts tun?"
        )

        stimme = frage_ja_nein("Möchtest du den Stimmen folgen? (ja/nein):")

        if stimme == "ja":
            print("Du folgst den Stimmen, sie werden lauter und lauter...."
                  "Du siehst deine Freunde dich die frage:'Wo bist du denn so lange gewesen?'"
            )
            spiel_laeuft = False

        elif stimme == "nein":
            print("Du hörst die Stimmen immer näher kommen,du hörst knackende Äste und Zweige und zwei dunkle Schatten"
                  "Sie treten ins Licht und du erkennst deine Freunde die sagen:'Was machst du denn hier ganz allein'"
            )
            spiel_laeuft = False

print("Du hast es geschafft zu endkommen und lebst dein leben weiter wie zuvor")





