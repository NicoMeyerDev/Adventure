"""Ende-zu-Ende-Test des Kampfes über den WebSocket (Dev-Raum, zwei Spieler). Start: python -m unittest discover -s tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from web.app import app, manager  # noqa: E402

manager.save = lambda room: None  # Der Test schreibt keine Spielstände


def lesen(ws, bis):
    """Liest Nachrichten, bis eine mit type == bis kommt (höchstens 30)."""
    for _ in range(30):
        msg = ws.receive_json()
        if msg["type"] == bis:
            return msg
    raise AssertionError(f"keine Nachricht {bis}")


class KampfServerTest(unittest.TestCase):
    def test_kampf_von_der_wahl_bis_zur_zielszene(self):
        client = TestClient(app)
        code = client.post("/api/rooms", json={"mode": "online", "dev": True}).json()["code"]
        with client.websocket_connect(f"/ws/{code}") as host, client.websocket_connect(f"/ws/{code}") as gast:
            host.send_json({"type": "join", "name": "Anna"})
            host_id = lesen(host, "joined")["id"]
            gast.send_json({"type": "join", "name": "Ben"})
            gast_id = lesen(gast, "joined")["id"]
            gast.send_json({"type": "class", "name": "Priester"})
            host.send_json({"type": "dev_scene", "scene": "ruine_hallen_licht", "flags": []})
            state = lesen(host, "state")
            while state["scene"] != "ruine_hallen_licht":
                state = lesen(host, "state")
            # Alle Absätze durchblättern, dann abstimmen
            for schritt in range(3):
                host.send_json({"type": "advance", "step": schritt})
            for ws in (host, gast):
                ws.send_json({"type": "vote", "option": "kampf"})
            state = lesen(host, "state")
            for _ in range(12):
                if state.get("kampf"):
                    break
                state = lesen(host, "state")
            self.assertIsNotNone(state["kampf"], "Der Kampf startet nach der Abstimmung")
            self.assertEqual(len(state["kampf"]["spieler"]), 2)
            ende = None
            for _ in range(8):
                for ws in (host, gast):
                    ws.send_json({"type": "kampf_wahl", "art": "auto"})
                state = lesen(host, "state")
                while state["kampf"] and not state["kampf"]["ende"] and state["kampf"]["spieler"][0]["gewaehlt"]:
                    state = lesen(host, "state")
                if state["kampf"]["ende"]:
                    ende = state["kampf"]["ende"]
                    break
            self.assertIn(ende, ("sieg", "flucht", "niederlage"))
            host.send_json({"type": "kampf_weiter"})
            state = lesen(host, "state")
            while state.get("kampf"):
                state = lesen(host, "state")
            self.assertEqual(state["scene"], {"sieg": "ruine_general", "flucht": "ruine_general",
                                              "niederlage": "ruine_ende_flucht"}[ende])
            self.assertTrue(host_id and gast_id)


if __name__ == "__main__":
    unittest.main()
