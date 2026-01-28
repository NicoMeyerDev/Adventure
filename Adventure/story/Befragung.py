#Kapitel 1 Befragung der Rückkehrer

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

print(
    "Kaum ist der Auftrag ausgesprochen,\n"
    "winkt euch der Hauptmann näher.\n\n"
    "„Ihr habt ein Recht zu wissen, worauf ihr euch einlasst“, sagt er leise.\n\n"
    "Er führt euch fort von den Wachen,\n"
    "fort von neugierigen Blicken.\n\n"
    "Ihr verlasst den offenen Hof und steigt hinab in die unteren Gänge der Festung.\n"
    "Mit jedem Schritt wird die Luft kühler.\n"
    "Der Stein unter euren Füßen ist feucht.\n"
    "Wasser tropft von den Wänden.\n\n"
    "„Die wenigen Männer, die zurückgekehrt sind…“, beginnt er,\n"
    "„sie konnten nichts Brauchbares berichten.“\n\n"
    "Er bleibt stehen.\n\n"
    "Sein Blick wandert zu einer schweren Tür am Ende des Ganges.\n\n"
    "„Wenn ihr verstehen wollt, warum niemand sonst diesen Auftrag wollte“,\n"
    "sagt er leise,\n"
    "„dann tretet ein.“\n\n"
    "Die Tür öffnet sich knarrend.\n\n"
    "Drei Gestalten befinden sich darin –\n"
    "oder das, was von ihnen übrig ist.\n\n"
    "Links sitzt eine Person reglos auf einer Bank.\n"
    "Der Blick leer, die Augen offen, aber ohne Fokus.\n\n"
    "Vorne, auf dem Boden, kauert jemand.\n"
    "Der Körper zittert unaufhörlich,\n"
    "die Hände krallen sich in die Kleidung.\n"
    "Leise, unverständliche Laute dringen aus seinem Mund.\n\n"
    "Rechts, halb im Schatten der Fackel,\n"
    "sitzt die dritte Gestalt.\n"
    "Sie lächelt.\n"
    "Nicht erleichtert.\n"
    "Nicht freundlich.\n"
    "Als hätte sie etwas gesehen,\n"
    "das ihr niemals hättet sehen sollen."
)




antwort = frage_ja_nein("Möchtet ihr die drei Männer befragen?")
befragung_läuft= True

if antwort == "nein":
    print("ihr dreht euch um und geht, eine Befragung hätte bei den drei Gestalten wohl eh keinen Sinn.")
    quit()


while befragung_läuft:
    antwort=""
    antwort = frage_richtungen("Wen von den Männern wollt ihr als erstes befragen links/Rechts/vorne?")

    if antwort == "vorne":
        print(
            "Ihr kniet euch vor die kauernde Gestalt.\n"
            "Als ihr sie ansprecht, zuckt der Mann heftig zusammen.\n\n"
            "Seine Augen sind weit aufgerissen, die Pupillen unruhig.\n"
            "Er presst die Hände gegen die Ohren.\n\n"
            "„Nicht… nicht dort…“ flüstert er.\n\n"
            "Plötzlich hebt er den Kopf und schreit:\n"
            "„Es hat uns gezählt! Jeden Schritt! Jeden Atemzug!“\n\n"
            "Er lacht hysterisch, doch das Lachen bricht abrupt ab.\n\n"
            "„Der Wald… er hört zu.\n"
            "Die Schatten… sie tragen Gesichter.\n"
            "Und nachts… nachts sprechen sie mit deiner Stimme.“\n\n"
            "Der Mann beginnt zu weinen.\n"
            "Weitere Fragen bringen nur unverständliches Stammeln hervor."
        )

        continue

    elif antwort == "rechts":
        print(
            "Ihr tretet näher an die reglose Gestalt heran.\n\n"
            "Der Mann reagiert nicht auf Worte. Nicht auf Berührung.\n"
            "Sein Blick geht durch euch hindurch, als wärt ihr nicht da.\n\n"
            "Als ihr seinen Arm bewegt, bemerkt ihr es:\n"
            "Die Nägel sind blutig abgerissen.\n\n"
            "Langsam öffnet er den Mund.\n"
            "Kein Wort. Nur ein heiseres, kehliges Geräusch.\n\n"
            "Dann hebt er zitternd die Hand und zeichnet mit dem Finger ein Zeichen in die Luft –\n"
            "einen Kreis, durchbrochen von einem Strich. Immer wieder.\n\n"
            "Der Hauptmann hinter euch flüstert:\n"
            "„So sahen sie alle aus… kurz bevor sie verstummten.“"
        )

        continue

    elif antwort == "links":
        print(
            "Die lächelnde Gestalt hebt langsam den Kopf, als ihr euch nähert.\n\n"
            "„Ah… endlich.“\n\n"
            "Seine Stimme ist ruhig. Zu ruhig.\n\n"
            "„Sie sagten, ihr würdet kommen.“\n\n"
            "Er beugt sich vor und flüstert fast liebevoll:\n\n"
            "„Wir hörten Schritte, wo keine Füße waren.\n"
            "Sie rissen sich die Augen aus, um nicht mehr sehen zu müssen.\n"
            "Die Stimmen klangen wie unsere eigenen –\n"
            "und sie flüsterten durch Wurzeln und Stein.“\n\n"
            "Er lacht leise.\n\n"
            "„Kehrt um, solange ihr noch wisst, wer ihr seid.“\n\n"
            "Dann schreit er plötzlich, aus voller Kehle:\n"
            "„UND WENN IHR ZURÜCKKEHRT – DANN NICHT ALLE!“\n\n"
            "Die Wächter ziehen euch hastig zurück.\n"
            "Der Mann lacht noch, als die Tür hinter euch zufällt."
        )
        continue

    elif antwort == "beenden":
        print(
            "Die schwere Tür fällt hinter euch ins Schloss. Der Gang wirkt plötzlich enger als zuvor.\n"
            "Für einen Moment sagt niemand etwas.\n"
            "Nur das entfernte Tropfen von Wasser ist zu hören.\n\n"
            "Einer der Wächter räuspert sich nervös.\n"
            "„Das… das ist alles, was von ihnen übrig ist.“\n\n"
            "Ihr tauscht Blicke aus. Jeder von euch hat etwas anderes gesehen.\n"
            "Etwas anderes gehört.\n\n"
            "Doch eines ist klar:\n"
            "Was immer im Schattenmondtal wartet, ist kein gewöhnlicher Feind.\n\n"
            "Ihr spürt, dass diese Reise euch verändern wird –\n"
            "nicht alle auf dieselbe Weise.\n\n"
            "Noch könnt ihr umkehren.\n\n"
            "Aber keiner von euch bewegt sich."
        )
        break



