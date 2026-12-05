"""Balance-Simulation der Kampfkette der Ruine (Hallen, General, Rast, Lich, Dämon) mit sinnvoller Strategie.

Start aus dem Ordner Adventure/: python tests/sim_ruine.py. Gibt je Spielerzahl die Anteile aus, wie weit die Gruppe kommt.
"""
import json, random, sys, collections
sys.path.insert(0, ".")
from engine import combat
ITEMS = json.load(open("data/item.json", encoding="utf-8"))
STAT = json.load(open("data/status.json", encoding="utf-8"))
KL = list(STAT["leben"])

def waehle(state, status, pid, rng, boss):
    sp = state["spieler"][pid]; s = status[pid]
    if sp["boden"]: return
    if s["leben"] <= 4 and "heiltrank" in s["inventar"]:
        combat.waehlen(state, s, ITEMS, pid, {"art": "trank", "index": s["inventar"].index("heiltrank"), "ziel": pid}); return
    daten = combat.AKTIONEN[sp["klasse"]]
    if boss and not s.get("ultimate_genutzt") and combat.wahl_pruefen(state, s, ITEMS, pid, {"art": "ultimate"}) is None:
        combat.waehlen(state, s, ITEMS, pid, {"art": "ultimate", "ziel": pid}); return
    for i, a in enumerate(daten["aktive"]):
        if a["typ"] in ("angriff", "nachteil_gegner", "betaeubt") and a["kosten"] <= s["ressource"] and rng.random() < .7:
            if combat.waehlen(state, s, ITEMS, pid, {"art": "aktive", "index": i, "ziel": pid}) is None: return
    combat.waehlen(state, s, ITEMS, pid, {"art": "auto", "ziel": pid})

def kampf(gid, status, spieler, rng, **extra):
    state = combat.neuer_kampf({"gegner": gid, "ziele": {"sieg": "s", "flucht": "f", "niederlage": "n"}, **extra}, spieler, [])
    while not state["ende"]:
        for pid in state["spieler"]: waehle(state, status, pid, rng, combat.GEGNER[gid]["boss"] or gid == "general")
        combat.runde_aufloesen(state, status, ITEMS, rng)
    return state["ende"]

def rast(status):
    for s in status.values():
        s["leben"] = min(s["leben_max"], s["leben"] + max(4, -(-s["leben_max"] // 2)))
        s["ressource"] = 5; s["ultimate_genutzt"] = False

def lauf(n, rng):
    kl = rng.sample(KL, n)
    spieler = {f"p{i}": (f"S{i}", k) for i, k in enumerate(kl)}
    status = {p: {"leben": STAT["leben"][k], "leben_max": STAT["leben"][k], "ressource": 5, "inventar": ["heiltrank", "heiltrank"], "ultimate_genutzt": False} for p, (_, k) in spieler.items()}
    # Viadukt/Tor: je 1 Leben Verlust mit Wahrscheinlichkeit ~0.5 für alle
    for s in status.values(): s["leben"] = max(1, s["leben"] - rng.choice([0, 0, 1, 1]))
    e = kampf("geisterdiener", status, spieler, rng)
    if e == "niederlage": return "hallen"
    e = kampf("general", status, spieler, rng)
    if e == "niederlage": return "general"
    rast(status)
    e = kampf("lich", status, spieler, rng, regeneration=False)
    if e != "sieg": return "lich"
    e = kampf("daemon", status, spieler, rng, geschwaecht=rng.random() < .4)
    return "ok" if e == "sieg" else "daemon"

for n in range(1, 6):
    rng = random.Random(n); c = collections.Counter(lauf(n, rng) for _ in range(500))
    print(n, {k: round(v / 500, 2) for k, v in c.items()})
