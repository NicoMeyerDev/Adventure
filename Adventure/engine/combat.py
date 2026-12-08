"""Kampf nach docs/regeln_kurz.md Abschnitt 4 und docs/kampf_zahlen.md, ohne Web-Anteil.

Ablauf einer Runde: Alle Spieler wählen verdeckt eine Aktion (Autoangriff, Aktive, Trank oder Ultimate),
runde_aufloesen() löst sie in Tischreihenfolge auf, danach greifen die Gegner an. Der Kampf endet mit
"sieg", "flucht" (Rundenlimit) oder "niederlage". Leben fällt nie unter 1: wer getroffen wird, ohne
dass Leben übrig bleibt, geht zu Boden und setzt aus, bis ihm geholfen wird oder der Kampf endet.

Die Spieler-Werte (leben, ressource, ultimate_genutzt, inventar) stehen in den Status-Dicts der Spieler
und werden direkt verändert. Alles andere steht im Kampf-Zustand (JSON-fähig, ohne Zufallsgenerator).
"""
import json
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
GEGNER = json.loads((DATA / "gegner.json").read_text(encoding="utf-8"))
AKTIONEN = json.loads((DATA / "kampf_aktionen.json").read_text(encoding="utf-8"))
RESSOURCE_MAX = 5
NATUERLICH_TREFFER = 11  # Standard: W20 ab 11 trifft (Gegner)


def rundenlimit(spielerzahl: int, boss: bool) -> int:
    """Rundenlimit: Normale Kämpfe 5, Bosse 7 (1 bis 2 Spieler), 6 (3 bis 4) oder 5 (5 Spieler)."""
    if not boss:
        return 5
    return 7 if spielerzahl <= 2 else 6 if spielerzahl <= 4 else 5


def gegner_aufbauen(gegner_id: str, spielerzahl: int, geschwaecht: bool = False, daemon_flags: tuple = ()) -> list[dict]:
    """Erzeugt die Gegner nach der Formel: Anzahl max(1, aufgerundet Spieler/2), Gesamtleben 2 + 5 x Spieler.

    Bosse mit "angriffe": 2 greifen erst ab 3 Spielern zweimal an, damit Solo und Duo fair bleiben.
    """
    g = GEGNER[gegner_id]
    anzahl = max(1, math.ceil(spielerzahl / 2)) if g["anzahl"] == "rudel" else 1
    gesamt = math.ceil(g["leben_faktor"] * (2 + 5 * spielerzahl))
    if geschwaecht:
        gesamt = math.ceil(gesamt * 0.75)
    basis, rest = divmod(gesamt, anzahl)
    schutz = g["schutz"] - (2 if geschwaecht else 0) - (1 if "general_beistand" in daemon_flags else 0)
    return [{"id": i, "name": g["name"], "schutz": schutz, "treffer": g["treffer"], "schaden": g["schaden"],
             "leben": basis + (1 if i < rest else 0), "leben_max": basis + (1 if i < rest else 0),
             "tags": list(g["tags"]), "angriffe": g.get("angriffe", 1) if spielerzahl >= 3 else 1, "nachteil": 0, "betaeubt": 0, "markiert": False}
            for i in range(anzahl)]


def neuer_kampf(definition: dict, spieler: dict, flags: list[str]) -> dict:
    """Baut den Kampf-Zustand. spieler: {id: (name, klasse)} in Tischreihenfolge."""
    gid = definition["gegner"]
    boss = GEGNER[gid]["boss"]
    n = len(spieler)
    beistand = tuple(f for f in ("general_beistand", "general_beistand_halb") if f in flags and gid == "daemon")
    knappe = definition.get("schutzbefohlen")
    return {
        "gegner_id": gid, "runde": 1, "limit": rundenlimit(n, boss), "ende": None,
        "gegner": gegner_aufbauen(gid, n, bool(definition.get("geschwaecht")), beistand),
        "spieler": {pid: {"name": name, "klasse": klasse, "boden": False, "vorteil": False, "bonus": 0,
                          "schutz": 0, "sicher": False, "wahl": None}
                    for pid, (name, klasse) in spieler.items()},
        "schutzbefohlen": {"name": knappe["name"], "leben": knappe["leben"], "leben_max": knappe["leben"]} if knappe else None,
        "spott": None, "abfangen": {}, "schildwall": {}, "bastion": None, "begleiter": [],
        "gruppe_vorteil": False, "standarte": False, "beistand": beistand[0] if beistand else None,
        "gegner_vorteil": bool(definition.get("gegner_vorteil")),
        "regeneration": definition.get("regeneration", True),
        "ziele": definition["ziele"], "log": [],
    }


def aktion_von(klasse: str, wahl: dict, ressource: int | None = None) -> dict | None:
    """Die Fähigkeit hinter einer Wahl {"art": auto|aktive|ultimate, "index"} oder None.

    Kostet der Autoangriff etwas und die Ressource reicht nicht, gilt "auto_leer" (kostenloser Notschlag).
    """
    daten = AKTIONEN.get(klasse)
    if not daten:
        return None
    if wahl.get("art") == "auto":
        if ressource is not None and daten["auto"]["kosten"] > ressource and "auto_leer" in daten:
            return daten["auto_leer"]
        return daten["auto"]
    if wahl.get("art") == "ultimate":
        return daten["ultimate"]
    if wahl.get("art") == "aktive":
        liste = daten["aktive"]
        index = wahl.get("index")
        return liste[index] if isinstance(index, int) and 0 <= index < len(liste) else None
    return None


def wahl_pruefen(state: dict, status: dict, items: dict, pid: str, wahl: dict) -> str | None:
    """Prüft eine Wahl (status = Status dieses Spielers) und gibt eine Fehlermeldung zurück (None = gültig)."""
    sp = state["spieler"].get(pid)
    if sp is None or state["ende"]:
        return "Das geht gerade nicht."
    if sp["boden"]:
        return "Du liegst am Boden und setzt aus."
    if not isinstance(wahl, dict):
        return "Das geht gerade nicht."
    if wahl.get("art") == "trank":
        inv = status["inventar"]
        platz = wahl.get("index")
        if not isinstance(platz, int) or not 0 <= platz < len(inv) or items.get(inv[platz], {}).get("art") != "trank":
            return "Kein Trank an diesem Platz."
        return None
    fk = aktion_von(sp["klasse"], wahl, status["ressource"])
    if fk is None:
        return "Diese Aktion gibt es nicht."
    if fk["typ"] == "ausserhalb":
        return f"{fk['name']} geht nur außerhalb des Kampfes."
    if wahl["art"] == "ultimate" and status.get("ultimate_genutzt"):
        return "Das hast du schon eingesetzt."
    if fk["kosten"] > status["ressource"]:
        return "Dafür reicht deine Ressource nicht."
    return None


def waehlen(state: dict, status: dict, items: dict, pid: str, wahl: dict) -> str | None:
    """Speichert die verdeckte Wahl eines Spielers. Gibt eine Fehlermeldung oder None zurück."""
    fehler = wahl_pruefen(state, status, items, pid, wahl)
    if fehler is None:
        state["spieler"][pid]["wahl"] = {k: wahl.get(k) for k in ("art", "index", "ziel")}
    return fehler


def alle_gewaehlt(state: dict, online: list[str]) -> bool:
    """True, wenn jeder verbundene Spieler gewählt hat oder am Boden liegt (dann wird er übersprungen)."""
    return all(state["spieler"][pid]["boden"] or state["spieler"][pid]["wahl"] for pid in online if pid in state["spieler"])


# ------------------------------------------------------------------ Hilfen

def _lebende(state: dict) -> list[dict]:
    return [g for g in state["gegner"] if g["leben"] > 0]


def _ziel_gegner(state: dict, wahl: dict) -> dict | None:
    """Der gewählte Gegner, sonst der erste lebende."""
    lebende = _lebende(state)
    if not lebende:
        return None
    ziel = wahl.get("ziel")
    return next((g for g in lebende if g["id"] == ziel), lebende[0])


def _heilen(state: dict, status: dict, pid: str, menge: int) -> None:
    """Heilt (Leben nie über dem Maximum) und hilft einem Spieler am Boden auf."""
    s = status[pid]
    s["leben"] = min(s["leben_max"], s["leben"] + menge)
    sp = state["spieler"][pid]
    if sp["boden"] and menge > 0:
        sp["boden"] = False
        s["leben"] = max(s["leben"], 2)


def _wuerfeln(rng: random.Random, vorteil: bool = False, nachteil: bool = False) -> int:
    """W20 mit Vorteil oder Nachteil (beides hebt sich auf)."""
    a, b = rng.randint(1, 20), rng.randint(1, 20)
    if vorteil == nachteil:
        return a
    return max(a, b) if vorteil else min(a, b)


def _angriff(state, status, rng, pid, fk, wahl, log, extra_vorteil=False, sicher=False) -> None:
    """Ein Angriff eines Spielers (Treffer, Teilerfolg, Schaden) gegen den gewählten Gegner."""
    sp = state["spieler"][pid]
    treffer_zahl = fk.get("treffer", 1)
    for _ in range(treffer_zahl):
        g = _ziel_gegner(state, wahl)
        if g is None:
            return
        bonus = fk.get("bonus", 0) + sp["bonus"] + (1 if state["standarte"] else 0)
        if g["markiert"]:
            bonus += 2
        if fk.get("bonus_gegen") and set(fk["bonus_gegen"]) & set(g["tags"]):
            bonus += 1
        if fk.get("bonus_wenn_geschwaecht") and (g["nachteil"] or g["betaeubt"]):
            bonus += fk["bonus_wenn_geschwaecht"]
        vorteil = sp["vorteil"] or state["gruppe_vorteil"] or extra_vorteil or g["markiert"]
        sp["vorteil"] = False
        dc = g["schutz"] - (1 if state["standarte"] else 0)
        wurf = _wuerfeln(rng, vorteil=vorteil)
        gesamt = wurf + bonus
        name = sp["name"]
        if sicher or fk.get("trifft_immer"):
            schaden, urteil = fk["schaden"], "Treffer"
        elif wurf == 20 or gesamt >= dc:
            schaden, urteil = fk["schaden"], "Treffer"
        elif wurf != 1 and (gesamt >= dc - 2):
            if fk.get("teil_ist_treffer"):
                schaden, urteil = fk["schaden"], "Treffer"
            else:
                schaden, urteil = math.ceil(fk["schaden"] / 2), "Streifschuss"
        else:
            log.append(f"{name} würfelt {wurf}{bonus:+d}: Fehlschlag.")
            continue
        if sicher:
            schaden *= 2
        g["leben"] = max(0, g["leben"] - schaden)
        zusatz = " " + ("besiegt." if g["leben"] == 0 else "")
        log.append(f"{name} würfelt {wurf}{bonus:+d}: {urteil}, {schaden} Schaden.{zusatz}".rstrip())
        if urteil == "Treffer" and g["leben"] > 0:
            if fk.get("taumeln") and (wurf == 20 or gesamt >= dc + 5):
                g["nachteil"] = max(g["nachteil"], 1)
            if fk.get("betaeubt"):
                g["betaeubt"] = max(g["betaeubt"], fk["betaeubt"])
            if fk.get("nachteil"):
                g["nachteil"] = max(g["nachteil"], 1)


def _gegen_spieler(state, status, pid, schaden: int, log: list[str]) -> None:
    """Ein Treffer auf einen Spieler: Schutz mildert, bei 0 Leben geht er zu Boden (Leben bleibt 1)."""
    sp, s = state["spieler"][pid], status[pid]
    schaden = max(0, schaden - sp["schutz"] - state["schildwall"].get(pid, 0))
    sp["schutz"] = 0
    if state["bastion"] == pid:
        s["leben"] = max(1, s["leben"] - schaden)
        log.append(f"{sp['name']} wird getroffen und hält stand.")
    elif s["leben"] - schaden <= 0:
        s["leben"], sp["boden"] = 1, True
        log.append(f"{sp['name']} geht zu Boden.")
    else:
        s["leben"] -= schaden
        log.append(f"{sp['name']} verliert {schaden} Leben." if schaden else f"{sp['name']} wird getroffen, doch nichts dringt durch.")


# ------------------------------------------------------------------ Runde

def _spieler_aktion(state, status, items, rng, pid, log) -> None:
    sp, s = state["spieler"][pid], status[pid]
    wahl = sp["wahl"] or {"art": "auto"}
    if wahl_pruefen(state, s, items, pid, wahl) is not None:
        wahl = {"art": "auto"}  # ungültige oder nicht mehr bezahlbare Wahl: Autoangriff
    if wahl["art"] == "trank":
        item_id = s["inventar"].pop(wahl["index"])
        item = items[item_id]
        ziel = wahl.get("ziel") if wahl.get("ziel") in state["spieler"] else pid
        if item.get("effekt") == "ressource_voll":
            status[ziel]["ressource"] = RESSOURCE_MAX
            log.append(f"{sp['name']} gibt {item['name']}: Die Reserven von {state['spieler'][ziel]['name']} sind voll.")
        else:
            _heilen(state, status, ziel, item.get("heilt", 0))
            log.append(f"{sp['name']} gibt {item['name']} an {state['spieler'][ziel]['name']}.")
        return
    fk = aktion_von(sp["klasse"], wahl, s["ressource"])
    s["ressource"] -= fk["kosten"]
    typ = fk["typ"]
    name = sp["name"]
    ziel_pid = wahl.get("ziel") if wahl.get("ziel") in state["spieler"] else pid
    g = _ziel_gegner(state, wahl)
    if wahl["art"] == "ultimate":
        s["ultimate_genutzt"] = True
        log.append(f"{name} setzt etwas Mächtiges ein: {fk['name']}.")
        if fk.get("leert"):
            s["ressource"] = 0
    if typ == "angriff":
        _angriff(state, status, rng, pid, fk, wahl, log)
    elif typ == "sicherer_treffer":
        _angriff(state, status, rng, pid, {"schaden": 3}, wahl, log, sicher=True)
    elif typ == "nachteil_gegner" and g:
        g["nachteil"] = max(g["nachteil"], fk.get("runden", 1) + (1 if "daemon" in g["tags"] and fk.get("daemon_runden") else 0))
        log.append(f"{name} würfelt: {g['name']} wird zurückgedrängt.")
    elif typ == "nachteil_alle":
        for x in _lebende(state):
            x["nachteil"] = max(x["nachteil"], 1)
        log.append(f"{name} wirkt: Die Gegner taumeln.")
    elif typ == "betaeubt" and g:
        g["betaeubt"] = max(g["betaeubt"], fk.get("runden", 1))
        log.append(f"{name} bindet {g['name']}.")
    elif typ == "alle_betaeubt":
        for x in _lebende(state):
            x["betaeubt"] = max(x["betaeubt"], 1)
    elif typ == "heilen":
        _heilen(state, status, ziel_pid, fk["menge"])
        log.append(f"{name} heilt {state['spieler'][ziel_pid]['name']}.")
    elif typ == "schutz":
        state["spieler"][ziel_pid]["schutz"] = fk["menge"]
        log.append(f"{name} segnet {state['spieler'][ziel_pid]['name']}.")
    elif typ == "aufhelfen":
        gefallen = ziel_pid if state["spieler"][ziel_pid]["boden"] else next(
            (p for p, x in state["spieler"].items() if x["boden"]), None)
        if gefallen:
            _heilen(state, status, gefallen, 1)
            log.append(f"{name} hilft {state['spieler'][gefallen]['name']} auf.")
    elif typ == "vorteil_selbst":
        sp["vorteil"] = True
    elif typ == "vorteil_ziel":
        state["spieler"][ziel_pid]["vorteil"] = True
        log.append(f"{name} gibt {state['spieler'][ziel_pid]['name']} einen Plan.")
    elif typ == "bonus_bis_ende":
        sp["bonus"] = max(sp["bonus"], fk["bonus"])
    elif typ == "spott":
        state["spott"] = {"pid": pid, "runden": fk.get("runden", 2)}
        log.append(f"{name} zieht die Aufmerksamkeit auf sich.")
    elif typ == "abfangen":
        if ziel_pid != pid:
            state["abfangen"][ziel_pid] = pid
            log.append(f"{name} stellt sich vor {state['spieler'][ziel_pid]['name']}.")
        else:
            state["abfangen"] = {p: pid for p in state["spieler"] if p != pid}
            log.append(f"{name} stellt sich vor die Gruppe.")
    elif typ == "schildwall":
        state["schildwall"][pid] = fk["menge"]
        if ziel_pid != pid:
            state["schildwall"][ziel_pid] = fk["menge"]
        log.append(f"{name} hebt den Schild.")
    elif typ == "standarte":
        state["standarte"] = True
    elif typ == "gruppe_vorteil":
        state["gruppe_vorteil"] = True
    elif typ == "markieren" and g:
        g["markiert"] = True
        log.append(f"{g['name']} ist als Beute gezeichnet.")
    elif typ == "begleiter":
        state["begleiter"].append(fk["schaden"])
    elif typ == "bastion":
        state["bastion"] = pid
    elif typ == "letztes_gebet":
        for p, x in state["spieler"].items():
            if x["boden"]:
                x["boden"] = False
                status[p]["leben"] = max(status[p]["leben"], 2)
            status[p]["leben"] = min(status[p]["leben_max"], status[p]["leben"] + 3)


def _gegner_phase(state, status, rng, log) -> None:
    """Jeder lebende Gegner greift einmal an (Ziel zufällig unter allen Aufrechten und dem Schutzbefohlenen)."""
    for g, _angriff_nr in [(g, i) for g in _lebende(state) for i in range(g.get("angriffe", 1))]:
        if g["betaeubt"] > 0:
            if _angriff_nr == 0:
                g["betaeubt"] -= 1
            log.append(f"{g['name']} rührt sich nicht.")
            continue
        aufrecht = [p for p, sp in state["spieler"].items() if not sp["boden"]]
        ziele = [("spieler", p) for p in aufrecht]
        if state["schutzbefohlen"] and state["schutzbefohlen"]["leben"] > 0:
            ziele.append(("knappe", None))
        if not ziele:
            return
        if state["bastion"] and state["bastion"] in aufrecht:
            ziel = ("spieler", state["bastion"])
        elif state["spott"] and state["spott"]["pid"] in aufrecht:
            ziel = ("spieler", state["spott"]["pid"])
        else:
            ziel = rng.choice(ziele)
        if ziel[0] == "spieler" and state["abfangen"].get(ziel[1]) in aufrecht:
            ziel = ("spieler", state["abfangen"][ziel[1]])
        nachteil = g["nachteil"] > 0
        wurf = _wuerfeln(rng, vorteil=state["gegner_vorteil"], nachteil=nachteil)
        if g["nachteil"] > 0:
            g["nachteil"] -= 1
        if wurf == 1 or (wurf != 20 and wurf < g["treffer"]):
            log.append(f"{g['name']} greift an und verfehlt.")
            continue
        if state["beistand"] and not state.get("beistand_genutzt"):
            state["beistand_genutzt"] = True  # Der Ritter fängt je Runde einen Treffer ab
            log.append("Der Ritter fängt den Schlag ab.")
            continue
        if ziel[0] == "knappe":
            k = state["schutzbefohlen"]
            k["leben"] = max(0, k["leben"] - g["schaden"])
            log.append(f"{g['name']} trifft {k['name']}." + (f" {k['name']} fällt." if k["leben"] == 0 else ""))
        else:
            _gegen_spieler(state, status, ziel[1], g["schaden"], log)


def _ende_pruefen(state: dict, status: dict) -> None:
    """Setzt state["ende"] und wendet die Folgen (Aufstehen, Regeneration, Gnade) an."""
    k = state["schutzbefohlen"]
    if not _lebende(state):
        state["ende"] = "sieg"
    elif (k and k["leben"] <= 0) or all(sp["boden"] for sp in state["spieler"].values()):
        state["ende"] = "niederlage"
    elif state["runde"] > state["limit"]:
        state["ende"] = "flucht"
    if not state["ende"]:
        return
    for pid, sp in state["spieler"].items():
        s = status[pid]
        if state["ende"] == "niederlage":
            s["leben"], s["ressource"] = 1, 0  # Gnade: Wer aufwacht, hat 1 Leben und keine Ressource
        else:
            if sp["boden"]:
                s["leben"] = max(s["leben"], 2)
            if state["regeneration"]:
                s["ressource"] = min(RESSOURCE_MAX, s["ressource"] + 1)
        sp["boden"], sp["wahl"] = False, None
    state["log"].append({"sieg": "Der Kampf ist gewonnen.", "flucht": "Die Gegner weichen zurück.",
                         "niederlage": "Es ist vorbei. Ihr kommt später wieder zu euch."}[state["ende"]])


def runde_aufloesen(state: dict, status: dict, items: dict, rng: random.Random | None = None) -> list[str]:
    """Löst eine Runde auf (Spieler in Tischreihenfolge, dann die Gegner) und gibt das Log der Runde zurück."""
    rng = rng or random.Random()
    log: list[str] = []
    state["beistand_genutzt"] = False
    for pid, sp in state["spieler"].items():
        if not sp["boden"] and _lebende(state):
            _spieler_aktion(state, status, items, rng, pid, log)
    for schaden in state["begleiter"]:
        if _lebende(state):
            g = _lebende(state)[0]
            g["leben"] = max(0, g["leben"] - schaden)
            log.append(f"Das gerufene Wesen trifft {g['name']}, {schaden} Schaden." + (" Besiegt." if g["leben"] == 0 else ""))
    if _lebende(state):
        _gegner_phase(state, status, rng, log)
    # Rundenende: Wirkungen laufen ab
    if state["spott"]:
        state["spott"]["runden"] -= 1
        if state["spott"]["runden"] <= 0:
            state["spott"] = None
    state["abfangen"], state["schildwall"] = {}, {}
    state["gruppe_vorteil"], state["gegner_vorteil"] = False, False
    for sp in state["spieler"].values():
        sp["wahl"] = None
    state["runde"] += 1
    state["log"] = log
    _ende_pruefen(state, status)
    return state["log"]


def oeffentlich(state: dict | None) -> dict | None:
    """Der Kampf, wie die Clients ihn sehen dürfen: Gegnerleben, Runde, Log; Spielerleben bleibt privat."""
    if state is None:
        return None
    return {
        "gegner_name": state["gegner"][0]["name"] if state["gegner"] else "",
        "runde": min(state["runde"], state["limit"]), "limit": state["limit"], "ende": state["ende"],
        "gegner": [{"id": g["id"], "name": g["name"], "leben": g["leben"], "leben_max": g["leben_max"],
                    "nachteil": g["nachteil"] > 0, "betaeubt": g["betaeubt"] > 0, "markiert": g["markiert"]}
                   for g in state["gegner"]],
        "spieler": [{"id": pid, "name": sp["name"], "boden": sp["boden"], "gewaehlt": bool(sp["wahl"])}
                    for pid, sp in state["spieler"].items()],
        "schutzbefohlen": state["schutzbefohlen"], "log": state["log"],
    }
