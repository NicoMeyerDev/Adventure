"""Tests für den Szenenwechsel (web/app.py enter_scene): bekannte Szenen mit Wahl springen direkt zur Abstimmung. Start: python -m unittest discover -s tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from web.app import enter_scene  # noqa: E402
from web.rooms import Room  # noqa: E402
from web.szenen import paragraph_count  # noqa: E402


class SzenenflussTest(unittest.TestCase):
    def test_erste_runde_beginnt_bei_absatz_null(self):
        room = Room(code="T1")
        enter_scene(room, "kreuzung")
        self.assertEqual(room.step, 0)
        self.assertIn("kreuzung", room.gesehen)

    def test_rueckkehr_springt_zur_wahl(self):
        room = Room(code="T2")
        enter_scene(room, "kreuzung")
        enter_scene(room, "bruecke")
        enter_scene(room, "kreuzung")
        self.assertEqual(room.step, paragraph_count("kreuzung"))

    def test_dev_raum_zeigt_immer_alle_absaetze(self):
        room = Room(code="T3", dev=True)
        enter_scene(room, "kreuzung")
        enter_scene(room, "kreuzung")
        self.assertEqual(room.step, 0)

    def test_gesehen_wird_gespeichert(self):
        room = Room(code="T4")
        enter_scene(room, "kreuzung")
        zurueck = Room.from_save({**room.to_save(), "players": []})
        self.assertEqual(zurueck.gesehen, ["kreuzung"])


if __name__ == "__main__":
    unittest.main()
