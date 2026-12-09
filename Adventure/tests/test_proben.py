"""Tests für web/proben.py: Werkzeug-Bonus, Schwierigkeit nach Hinweisen, Probe "alle". Start: python -m unittest discover -s tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from web.proben import probe_vorbereiten, probe_wuerfeln, schwierigkeit_senken  # noqa: E402
from web.rooms import Player, Room  # noqa: E402
from web.status import neuer_status  # noqa: E402

ZIELE = {"success": "a", "partial": "b", "fail": "c"}


def raum(klassen):
    room = Room(code="TEST1")
    for i, klasse in enumerate(klassen):
        p = Player(id=f"p{i}", name=f"S{i}", token="t", klasse=klasse, socket=object())
        p.status = neuer_status(klasse)
        room.players[p.id] = p
    room.host_id = "p0"
    return room


class ProbenTest(unittest.TestCase):
    def test_schwierigkeit_sinkt_je_hinweis_nie_unter_leicht(self):
        self.assertEqual(schwierigkeit_senken("schwer", ["a"], ["a", "b"]), "normal")
        self.assertEqual(schwierigkeit_senken("schwer", ["a", "b"], ["a", "b"]), "leicht")
        self.assertEqual(schwierigkeit_senken("leicht", ["a"], ["a"]), "leicht")
        self.assertEqual(schwierigkeit_senken("schwer", [], ["a"]), "schwer")

    def test_werkzeug_gibt_bonus_und_verbraucht_sich(self):
        room = raum(["Krieger", "Zauberer"])
        room.players["p1"].status["inventar"] = ["seil"]
        probe = probe_vorbereiten(room, {"art": "geschick", "schwierigkeit": "normal", "ziele": ZIELE}, 1)
        self.assertEqual(probe["werkzeug"], "Hanfseil")
        probe_wuerfeln(probe)
        self.assertEqual(room.players["p1"].status["inventar"], [])

    def test_werkzeug_wird_nicht_verbraucht_wenn_klasse_schon_plus_zwei_hat(self):
        room = raum(["Dieb"])
        room.players["p0"].status["inventar"] = ["seil"]
        probe = probe_vorbereiten(room, {"art": "geschick", "schwierigkeit": "normal", "ziele": ZIELE}, 1)
        probe_wuerfeln(probe)
        self.assertEqual(room.players["p0"].status["inventar"], ["seil"])

    def test_lampenoel_greift_nur_bei_feuer_proben(self):
        room = raum(["Krieger"])
        room.players["p0"].status["inventar"] = ["lampenoel"]
        probe = probe_vorbereiten(room, {"art": "wissen", "schwierigkeit": "normal", "ziele": ZIELE}, 1)
        self.assertIsNone(probe["werkzeug"])
        probe_wuerfeln(probe)
        self.assertEqual(room.players["p0"].status["inventar"], ["lampenoel"])
        mit_tag = probe_vorbereiten(room, {"art": "wissen", "schwierigkeit": "normal", "tags": ["feuer"], "ziele": ZIELE}, 2)
        self.assertEqual(mit_tag["werkzeug"], "Lampenöl")

    def test_werkzeug_meldungen_sagen_was_passiert(self):
        room = raum(["Krieger"])
        room.players["p0"].status["inventar"] = ["seil"]
        probe = probe_vorbereiten(room, {"art": "geschick", "schwierigkeit": "normal", "ziele": ZIELE}, 1)
        probe_wuerfeln(probe)
        self.assertTrue(any("Hanfseil eingesetzt" in m for m in room.players["p0"].meldungen))
        room2 = raum(["Dieb"])
        room2.players["p0"].status["inventar"] = ["seil"]
        probe_vorbereiten(room2, {"art": "geschick", "schwierigkeit": "normal", "ziele": ZIELE}, 1)
        self.assertTrue(any("blieb im Beutel" in m for m in room2.players["p0"].meldungen))

    def test_probe_alle_jeder_wuerfelt_einmal(self):
        for n in range(1, 6):
            room = raum(["Krieger", "Dieb", "Zauberer", "Priester", "Bollwerk"][:n])
            probe = probe_vorbereiten(room, {"art": "ruf", "schwierigkeit": "normal", "modus": "alle", "ziele": ZIELE}, 1)
            self.assertEqual(len(probe["wuerfe"]), n)
            for i, spieler in enumerate(room.players.values()):
                self.assertEqual(probe["status"], "wartet")
                probe_wuerfeln(probe, spieler)
                probe_wuerfeln(probe, spieler)  # zweiter Wurf desselben Spielers zählt nicht
            self.assertEqual(probe["status"], "gewuerfelt")
            self.assertEqual(probe["noetig"], -(-n // 2))
            self.assertEqual(probe["ergebnis"] == "success", probe["erfolge"] >= probe["noetig"])
            self.assertIn(probe["ziel"], ("a", "c"))


if __name__ == "__main__":
    unittest.main()
