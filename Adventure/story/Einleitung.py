# Einführung in die Welt/Wahl anzahl Spieler/Klasse

erlaubte_klassen = ["krieger", "schurke", "magier", "priester", "waldläufer"]


def frage_spieleranzahl() -> int:
    while True:
        eingabe = input("Seid gegrüßt, Abenteurer! Wie viele seid ihr? (2–5): ").strip()

        if not eingabe.isdigit():
            print("Gib eine Zahl ein.")
            continue

        anzahl = int(eingabe)

        if 2 <= anzahl <= 5:
            return anzahl
        else:
            print("Es müssen zwischen 2 und 5 Abenteurer sein.")


def intro_text():
    print(
        "Vor den mächtigen Mauern der königlichen Hauptstadt sammelt sich eine kleine Gruppe Abenteurer. "
        "Fackeln werfen tanzende Schatten auf grauen Stein, während das Tor langsam hinter euch geschlossen wird. "
        "Der Lärm der Stadt verklingt – vor euch liegt die Wildnis.\n\n"
        "Ihr seid gekommen auf der Suche nach Ruhm, Gold und Antworten. "
        "Nach Monstern, vergessenen Rätseln, verborgenen Schätzen – und nach dem Gefühl, Teil von etwas Größerem zu sein. "
        "Die Versprechen des Abenteurerlebens haben euch hierhergeführt, so wie schon viele vor euch.\n\n"
        "Königliche Wächter empfangen euch. Ihre Rüstungen tragen das Wappen der Krone, doch ihre Gesichter sind ernst. "
        "Sie berichten vom Schattenmondtal – einem abgelegenen Landstrich jenseits der bekannten Wege. "
        "Ein Erkundungstrupp wurde entsandt. Nur wenige kehrten zurück.\n"
        "Und jene, die zurückkamen, waren nicht mehr dieselben.\n\n"
        "Die Aufgabe ist klar:\n"
        "Dringt in das Schattenmondtal vor. Findet das Artefakt, von dem die alten Berichte sprechen, und bringt es dem König. "
        "Was es ist, weiß niemand genau. Nur, dass es von Bedeutung ist – und dass es besser in den Händen der Krone liegt als dort draußen.\n\n"
        "Mit diesem Auftrag beginnt eure Reise.\n"
        "Was euch erwartet, liegt im Dunkeln."
    )


def frage_spieler() -> list[dict]:
    spieler = []

    for i in range(spieleranzahl):
        print(f"\nAbenteurer {i + 1} tritt hervor.")

        # Name abfragen
        name = ""
        while not name:
            name = input("Wie lautet dein Name, Abenteurer? ").strip()
            if not name:
                print("Der Name darf nicht leer sein.")

        # Klasse abfragen
        klasse = ""
        while klasse not in erlaubte_klassen:
            print("Erlaubte Klassen:", ", ".join(k.title() for k in erlaubte_klassen))
            klasse = input("Welche Klasse wählst du? ").strip().lower()
            if klasse not in erlaubte_klassen:
                print("Ungültige Klasse. Bitte wähle erneut.")

        spieler.append({"name": name, "klasse": klasse})
        print(f"{name} der {klasse.title()} ist bereit.")

    return spieler


# --- Start ---
spieleranzahl = frage_spieleranzahl()
print(f"\nSo soll es sein: {spieleranzahl} Abenteurer brechen auf!\n")

intro_text()

print("\n--- Hotseat: Stellt euch vor ---")
gruppe = frage_spieler()

print("\n--- Die Gruppe steht bereit ---")
for idx, s in enumerate(gruppe, start=1):
    print(f"{idx}. {s['name']} – {s['klasse'].title()}")


