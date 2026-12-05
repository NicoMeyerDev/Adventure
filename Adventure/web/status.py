"""Spielerstatus: Leben, Ressource, Inventar und Makel je Spieler (privat, nur der Besitzer sieht sie)."""
import json
import random
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
WERTE = json.loads((DATA / "status.json").read_text(encoding="utf-8"))
ITEMS = json.loads((DATA / "item.json").read_text(encoding="utf-8"))
KLASSEN = json.loads((DATA / "classes.json").read_text(encoding="utf-8"))
MAKEL = json.loads((DATA / "makel.json").read_text(encoding="utf-8"))


def neuer_status(klasse: str | None) -> dict:
    """Startwerte einer Klasse: volles Leben, volle Ressource, leeres Inventar, kein Makel."""
    leben = WERTE["leben"].get(klasse, 10)
    return {"leben": leben, "leben_max": leben, "ressource": WERTE["ressource_max"],
            "inventar": [], "makel": None, "plaetze": WERTE["plaetze"], "ultimate_genutzt": False}


def plaetze_von(s: dict) -> int:
    """Inventarplätze eines Spielers (ältere Spielstände kennen das Feld nicht, dann gilt der Standard)."""
    return s.get("plaetze", WERTE["plaetze"])


def fuer_spieler(player) -> dict:
    """Persönliche Nachricht mit den Werten eines Spielers (wird nur an ihn gesendet)."""
    s = player.status or neuer_status(player.klasse)
    name = KLASSEN.get(player.klasse, {}).get("resource", "Ressource")
    items = [{**ITEMS[i], "id": i} for i in s["inventar"] if i in ITEMS]
    m = s.get("makel")  # ältere Spielstände kennen das Feld nicht
    makel = None
    if m and m.get("id") in MAKEL:
        makel = {"name": MAKEL[m["id"]]["name"], "text": MAKEL[m["id"]]["text"],
                 "stufe": "klein" if m["rest"] <= 1 else "voll"}
    return {"type": "status", "leben": s["leben"], "leben_max": s["leben_max"],
            "ressource_name": name, "ressource": s["ressource"],
            "ressource_max": WERTE["ressource_max"], "plaetze": plaetze_von(s),
            "inventar": items, "makel": makel,
            "ultimate_genutzt": bool(s.get("ultimate_genutzt"))}


def _heilen(s: dict, menge: int) -> None:
    """Ändert das Leben um menge (negativ = Schaden, nie unter 1: kein Ausfall im Kapitel)."""
    s["leben"] = max(1, min(s["leben_max"], s["leben"] + menge))


def _item_geben(room, p, item: str, wer: str) -> None:
    """Legt item in den Beutel von p. Bei vollem Beutel und Einzelziel (wer != "alle") geht es privat
    an den nächsten Mitspieler mit freiem Platz (Reihenfolge im Raum, ohne p), sonst verfällt es."""
    kandidaten = [p]
    if wer != "alle":
        kandidaten += [q for q in room.players.values() if q.status and q is not p]
    for q in kandidaten:
        if len(q.status["inventar"]) < plaetze_von(q.status):
            q.status["inventar"].append(item)
            if q is not p:
                q.meldungen.append(f"Für dich war noch Platz im Beutel: {ITEMS[item]['name']}.")
            return


def wirkung_anwenden(room, wirkung: dict, wuerfler_id: str | None = None) -> None:
    """Wendet die "wirkung" einer Szene an.

    Felder: leben (+/-), ressource (+/-), plaetze (+n Inventarplätze, dauerhaft), item (ID; bei vollem Beutel siehe _item_geben),
    makel (ID, ersetzt den alten), rast (true), wer: alle | wuerfler | zufall.
    """
    spieler = [p for p in room.players.values() if p.status]
    wer = wirkung.get("wer", "alle")
    if wer == "wuerfler" and wuerfler_id in room.players:
        spieler = [room.players[wuerfler_id]]
    elif wer == "zufall" and spieler:
        spieler = [random.choice(spieler)]
    for p in spieler:
        s = p.status
        if "leben" in wirkung:
            _heilen(s, wirkung["leben"])
        if "ressource" in wirkung:
            s["ressource"] = max(0, min(WERTE["ressource_max"], s["ressource"] + wirkung["ressource"]))
        if "plaetze" in wirkung:
            s["plaetze"] = plaetze_von(s) + wirkung["plaetze"]
        item = wirkung.get("item")
        if item in ITEMS:
            _item_geben(room, p, item, wer)
        if wirkung.get("makel") in MAKEL:
            s["makel"] = {"id": wirkung["makel"], "rest": MAKEL[wirkung["makel"]]["dauer"]}
        if wirkung.get("rast"):
            # Rast: +50 % des Maximums (mind. 4), verdeckter Bonus je Klasse, Ressource voll
            plus = max(4, -(-s["leben_max"] // 2)) + WERTE["rast_bonus"].get(p.klasse, 0)
            _heilen(s, plus)
            s["ressource"] = WERTE["ressource_max"]
            s["ultimate_genutzt"] = False  # die Rast setzt die Ultimates zurück


def makel_weiter(room) -> None:
    """Szenenwechsel: lässt den Makel jedes Spielers um 1 schrumpfen.

    Bei rest 1 kommt privat "meldung_klein", bei rest 0 "meldung_weg" und der Makel verschwindet.
    Die Meldungen landen in player.meldungen und gehen mit dem nächsten Status raus.
    """
    for p in room.players.values():
        m = (p.status or {}).get("makel")
        if not m or m.get("id") not in MAKEL:
            if m:
                p.status["makel"] = None
            continue
        m["rest"] -= 1
        if m["rest"] <= 0:
            p.status["makel"] = None
            p.meldungen.append(MAKEL[m["id"]]["meldung_weg"])
        elif m["rest"] == 1:
            p.meldungen.append(MAKEL[m["id"]]["meldung_klein"])


def _ressource_fuellen(ziel, geber, inv: list, platz: int, item: dict) -> tuple[str, str | None]:
    """Trank mit effekt "ressource_voll": setzt die Ressource des Ziels aufs Maximum.

    Ist sie schon voll, bleibt der Trank erhalten ("Du spürst gerade nichts.").
    """
    if ziel.status["ressource"] >= WERTE["ressource_max"]:
        return "Du spürst gerade nichts.", None
    ziel.status["ressource"] = WERTE["ressource_max"]
    inv.pop(platz)
    text = "Eine fremde Kraft durchströmt dich. Deine Reserven sind wieder voll."
    if ziel is geber:
        return text, None
    return f"{item['name']} an {ziel.name} verabreicht.", f"{geber.name} hat dir {item['name']} gegeben. {text}"


def item_bewegen(room, geber, platz, ziel_id: str, reichen: bool) -> tuple[str, str | None]:
    """Benutzt ein Item aus dem Inventar des Gebers an einem Ziel oder reicht es weiter.

    Gibt (Meldung für den Geber, Meldung für das Ziel oder None) zurück.
    """
    ziel = room.players.get(ziel_id)
    inv = geber.status["inventar"] if geber.status else []
    if ziel is None or not ziel.status or not isinstance(platz, int) or not 0 <= platz < len(inv):
        return "Das geht gerade nicht.", None
    item = ITEMS[inv[platz]]
    selbst = ziel is geber
    if reichen:
        if selbst:
            return "Du hast es schon.", None
        if len(ziel.status["inventar"]) >= plaetze_von(ziel.status):
            return f"{ziel.name} hat keinen Platz im Beutel.", None
        ziel.status["inventar"].append(inv.pop(platz))
        return f"{item['name']} an {ziel.name} gereicht.", f"{geber.name} hat dir {item['name']} gegeben."
    if item["art"] != "trank":
        return "Das lässt sich nicht benutzen.", None
    if item.get("effekt") == "ressource_voll":
        return _ressource_fuellen(ziel, geber, inv, platz, item)
    vorher = ziel.status["leben"]
    if vorher >= ziel.status["leben_max"]:
        return ("Dein Leben ist schon voll." if selbst else f"{ziel.name} ist unverletzt."), None
    _heilen(ziel.status, item["heilt"])
    inv.pop(platz)
    plus = ziel.status["leben"] - vorher
    if selbst:
        return f"{item['name']} getrunken: +{plus} Leben.", None
    return (f"{item['name']} an {ziel.name} verabreicht.",
            f"{geber.name} hat dir {item['name']} gegeben: +{plus} Leben.")
