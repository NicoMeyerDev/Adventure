"""Tests für engine/combat.py (Rundenablauf, Formeln, Ausgänge). Start: python -m unittest discover -s tests"""
import json
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine import combat  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
ITEMS = json.loads((DATA / "item.json").read_text(encoding="utf-8"))
STATUS = json.loads((DATA / "status.json").read_text(encoding="utf-8"))
KLASSEN = ["Krieger", "Dieb", "Zauberer", "Priester", "Waldläufer"]
ZIELE = {"sieg": "s", "flucht": "f", "niederlage": "n"}


def aufbau(n, gegner="wolf", klassen=None, **extra):
    klassen = klassen or KLASSEN[:n]
    spieler = {f"p{i}": (f"S{i}", k) for i, k in enumerate(klassen)}
    status = {pid: {"leben": STATUS["leben"][k], "leben_max": STATUS["leben"][k], "ressource": 5,
                    "inventar": [], "ultimate_genutzt": False} for pid, (_, k) in spieler.items()}
    state = combat.neuer_kampf({"gegner": gegner, "ziele": ZIELE, **extra}, spieler, [])
    return state, status


class FormelTest(unittest.TestCase):
    def test_wolfsrudel_nach_tabelle(self):
        erwartet = {1: [7], 2: [12], 3: [9, 8], 4: [11, 11], 5: [9, 9, 9]}
        for n, leben in erwartet.items():
            state, _ = aufbau(n)
            self.assertEqual([g["leben"] for g in state["gegner"]], leben, f"{n} Spieler")

    def test_boss_phasen_leben(self):
        erwartet = {1: 6, 2: 9, 3: 13, 4: 17, 5: 21}
        for n, leben in erwartet.items():
            state, _ = aufbau(n, "lich")
            self.assertEqual(state["gegner"][0]["leben"], leben, f"{n} Spieler")

    def test_rundenlimit_boss(self):
        self.assertEqual([combat.rundenlimit(n, True) for n in range(1, 6)], [7, 7, 6, 6, 5])
        self.assertEqual(combat.rundenlimit(3, False), 5)

    def test_geschwaechter_daemon(self):
        normal, _ = aufbau(3, "daemon")
        schwach, _ = aufbau(3, "daemon", geschwaecht=True)
        self.assertEqual(schwach["gegner"][0]["schutz"], normal["gegner"][0]["schutz"] - 2)
        self.assertEqual(schwach["gegner"][0]["leben"], 10)  # 13 * 0,75 aufgerundet


    def test_boss_greift_erst_ab_drei_spielern_zweimal_an(self):
        self.assertEqual([aufbau(n, "lich")[0]["gegner"][0]["angriffe"] for n in range(1, 6)], [1, 1, 2, 2, 2])


class AblaufTest(unittest.TestCase):
    def test_nur_autoangriff_endet_immer(self):
        for n in range(1, 6):
            for seed in range(40):
                state, status = aufbau(n)
                rng = random.Random(seed)
                for _ in range(10):
                    if state["ende"]:
                        break
                    combat.runde_aufloesen(state, status, ITEMS, rng)
                self.assertIn(state["ende"], ("sieg", "flucht", "niederlage"))
                for s in status.values():
                    self.assertGreaterEqual(s["leben"], 1)

    def test_leben_faellt_nie_unter_eins(self):
        state, status = aufbau(1, "general")
        status["p0"]["leben"] = 1
        rng = random.Random(3)
        for _ in range(8):
            if state["ende"]:
                break
            combat.runde_aufloesen(state, status, ITEMS, rng)
        self.assertGreaterEqual(status["p0"]["leben"], 1)

    def test_niederlage_gnade(self):
        state, status = aufbau(1, "general")
        state["spieler"]["p0"]["boden"] = True
        combat._ende_pruefen(state, status)
        self.assertEqual(state["ende"], "niederlage")
        self.assertEqual((status["p0"]["leben"], status["p0"]["ressource"]), (1, 0))

    def test_ungueltige_wahl(self):
        state, status = aufbau(1, klassen=["Zauberer"])
        self.assertIsNotNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "aktive", "index": 2}))  # Mahl
        status["p0"]["ressource"] = 0
        self.assertIsNotNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "aktive", "index": 0}))
        self.assertIsNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "auto"}))

    def test_ultimate_nur_einmal_und_kosten(self):
        state, status = aufbau(1, klassen=["Priester"])
        self.assertIsNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "ultimate"}))
        combat.runde_aufloesen(state, status, ITEMS, random.Random(1))
        self.assertTrue(status["p0"]["ultimate_genutzt"])
        self.assertEqual(status["p0"]["ressource"], 0)  # Letztes Gebet leert den Glauben
        self.assertIsNotNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "ultimate"}))

    def test_trank_heilt_und_hilft_auf(self):
        state, status = aufbau(2)
        state["spieler"]["p1"]["boden"], status["p1"]["leben"] = True, 1
        status["p0"]["inventar"] = ["heiltrank"]
        self.assertIsNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "trank", "index": 0, "ziel": "p1"}))
        combat.runde_aufloesen(state, status, ITEMS, random.Random(5))
        self.assertFalse(state["spieler"]["p1"]["boden"] and state["ende"] is None and status["p1"]["leben"] == 1)
        self.assertEqual(status["p0"]["inventar"], [])

    def test_spott_zieht_alle_angriffe(self):
        state, status = aufbau(3, "geisterdiener", klassen=["Bollwerk", "Zauberer", "Dieb"])
        self.assertIsNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "aktive", "index": 0}))
        vorher = [status[p]["leben"] for p in ("p1", "p2")]
        combat.runde_aufloesen(state, status, ITEMS, random.Random(2))
        self.assertEqual(vorher, [status[p]["leben"] for p in ("p1", "p2")])

    def test_knappe_stirbt_niederlage(self):
        state, status = aufbau(1, schutzbefohlen={"name": "Knappe", "leben": 6})
        state["schutzbefohlen"]["leben"] = 0
        combat._ende_pruefen(state, status)
        self.assertEqual(state["ende"], "niederlage")


class BalanceTest(unittest.TestCase):
    """Nur Autoangriffe gegen das Wolfsrudel: Kämpfe sollen nicht ewig dauern und meist gewonnen werden."""

    def test_siegquote(self):
        for n in range(1, 6):
            siege = runden = 0
            for seed in range(300):
                state, status = aufbau(n)
                rng = random.Random(seed)
                while not state["ende"]:
                    combat.runde_aufloesen(state, status, ITEMS, rng)
                siege += state["ende"] != "niederlage"
                runden += state["runde"] - 1
            self.assertGreater(siege / 300, 0.7, f"{n} Spieler: {siege / 300:.2f}")
            print(f"  n={n}: Erfolg {siege / 300:.2f}, Runden im Schnitt {runden / 300:.1f}")


class AutoangriffKostenTest(unittest.TestCase):
    def test_wuchtiger_schlag_kostet_eine_ausdauer(self):
        state, status = aufbau(1, klassen=["Krieger"])
        self.assertIsNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "auto"}))
        combat.runde_aufloesen(state, status, ITEMS, random.Random(1))
        self.assertEqual(status["p0"]["ressource"], 4)

    def test_ohne_ausdauer_gilt_der_schwaechere_notschlag(self):
        status_krieger = {"ressource": 0}
        fk = combat.aktion_von("Krieger", {"art": "auto"}, status_krieger["ressource"])
        self.assertEqual(fk["name"], "Erschöpfter Schlag")
        self.assertEqual(fk["kosten"], 0)
        state, status = aufbau(1, klassen=["Krieger"])
        status["p0"]["ressource"] = 0
        self.assertIsNone(combat.waehlen(state, status["p0"], ITEMS, "p0", {"art": "auto"}))
        combat.runde_aufloesen(state, status, ITEMS, random.Random(1))
        self.assertEqual(status["p0"]["ressource"], 0)

    def test_andere_klassen_zahlen_nichts(self):
        self.assertEqual(combat.aktion_von("Dieb", {"art": "auto"}, 0)["kosten"], 0)


if __name__ == "__main__":
    unittest.main()
