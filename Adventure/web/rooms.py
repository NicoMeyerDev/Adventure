"""Räume für 1 bis 5 Spieler: Modus online/lokal, Wiederverbinden, Speichern, Broadcast."""
import json
import re
import secrets
import time
from dataclasses import dataclass, field
from pathlib import Path

from fastapi import WebSocket

from engine.combat import oeffentlich as kampf_oeffentlich
from web.proben import oeffentlich
from web.szenen import load_scene, visible_options
from web.status import fuer_spieler

MAX_PLAYERS = 5
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
SAVE_DIR = Path(__file__).parent.parent / "saves"
CODE_PATTERN = re.compile(r"^[A-HJ-NP-Z2-9]{5}$")
ROOM_TTL = 600  # Sekunden, nach denen ein Raum ohne Verbindung verfällt
GRACE = 30  # Sekunden, die ein getrennter Spieler in der Lobby seinen Platz behält (Seite neu laden)


@dataclass
class Player:
    """Ein Spieler mit Token (zum Wiederverbinden); socket ist None, wenn offline."""
    id: str
    name: str
    token: str
    ready: bool = False
    klasse: str | None = None
    socket: WebSocket | None = None
    left: float | None = None  # Zeitpunkt der Trennung (monotonic), None solange verbunden
    status: dict | None = None  # Leben, Ressource, Inventar (privat, erst ab Spielstart)
    meldungen: list[str] = field(default_factory=list)  # private Einblendungen, werden mit dem Status gesendet


@dataclass
class Room:
    """Ein Spielraum. Modus "local": Tisch-Ansicht (Laptop/TV) plus Handys als Controller."""
    code: str
    mode: str = "online"
    players: dict[str, Player] = field(default_factory=dict)
    tables: list[WebSocket] = field(default_factory=list)
    host_id: str | None = None
    started: bool = False
    scene: str | None = None  # aktuelle Szene (None = Lobby)
    step: int = 0  # aktueller Absatz der Szene (== Anzahl Absätze: Abstimmung läuft)
    flags: list[str] = field(default_factory=list)  # Merkpunkte aus besuchten Szenen
    gesehen: list[str] = field(default_factory=list)  # Szenen, die diese Gruppe schon betreten hat
    votes: dict[str, str] = field(default_factory=dict)  # Spieler-ID -> gewählte Option
    probe: dict | None = None  # laufende Würfelprobe (wartet auf die Bestätigung durch den Host)
    probe_zaehler: int = 0
    kampf: dict | None = None  # laufender Kampf (nur im Speicher, nach einem Neustart wird neu abgestimmt)
    dev: bool = False  # Entwickler-Szenentest-Raum (Szenen frei wählbar)
    created: float = field(default_factory=time.monotonic)

    def is_full(self) -> bool:
        """True, wenn die maximale Spielerzahl erreicht ist."""
        return len(self.players) >= MAX_PLAYERS

    def add(self, name: str, socket: WebSocket) -> Player:
        """Fügt einen neuen Spieler hinzu; der erste wird Host."""
        player = Player(id=secrets.token_hex(4), name=name,
                        token=secrets.token_urlsafe(16), socket=socket)
        self.players[player.id] = player
        if self.host_id is None:
            self.host_id = player.id
        return player

    def class_taken(self, name: str, except_id: str) -> bool:
        """True, wenn ein anderer Spieler die Klasse schon gewählt hat."""
        return any(p.klasse == name for p in self.players.values() if p.id != except_id)

    def reconnect(self, token: str, socket: WebSocket) -> Player | None:
        """Verbindet einen bekannten Spieler anhand seines Tokens wieder."""
        for player in self.players.values():
            if secrets.compare_digest(player.token.encode(), token.encode()):
                player.socket = socket
                player.left = None
                return player
        return None

    def disconnect(self, player_id: str, socket: WebSocket) -> None:
        """Trennt einen Spieler, aber nur wenn dieser Socket noch seine aktuelle Verbindung ist.

        In der Lobby behält er seinen Platz noch GRACE Sekunden (danach entfernt ihn prune),
        im Spiel bleibt der Platz dauerhaft.
        """
        player = self.players.get(player_id)
        if player is None or player.socket is not socket:
            return
        player.socket = None
        player.left = time.monotonic()

    def prune(self) -> None:
        """Entfernt in der Lobby Spieler, die länger als GRACE Sekunden getrennt sind."""
        if self.started:
            return
        now = time.monotonic()
        for player_id in [p.id for p in self.players.values()
                          if p.socket is None and p.left is not None and now - p.left > GRACE]:
            del self.players[player_id]
            if self.host_id == player_id:
                self.host_id = next(iter(self.players), None)

    def has_connections(self) -> bool:
        """True, wenn noch jemand (Spieler oder Tisch) verbunden ist."""
        return bool(self.tables) or any(p.socket for p in self.players.values())

    def sichtbare_optionen(self) -> list[str]:
        """IDs der Optionen der aktuellen Szene, die für die Gruppe sichtbar sind."""
        data = load_scene(self.scene) if self.scene else None
        if not data:
            return []
        klassen = {p.klasse for p in self.players.values() if p.socket is not None and p.klasse}
        return [o["id"] for o in visible_options(data, self.flags, klassen)]

    def snapshot(self) -> dict:
        """Gibt den Zustand als JSON-fähiges Dict für die Clients zurück (ohne Tokens)."""
        return {
            "type": "state",
            "code": self.code,
            "mode": self.mode,
            "started": self.started,
            "scene": self.scene,
            "step": self.step,
            "flags": self.flags,
            "probe": oeffentlich(self.probe),
            "kampf": kampf_oeffentlich(self.kampf),
            "optionen": self.sichtbare_optionen(),
            "voted": [pid for pid in self.votes if pid in self.players],
            "host": self.host_id,
            "dev": self.dev,
            "max": MAX_PLAYERS,
            "players": [
                {"id": p.id, "name": p.name, "ready": p.ready, "online": p.socket is not None}
                for p in self.players.values()
            ],
        }

    def to_save(self) -> dict:
        """Gibt den Zustand zum Speichern auf der Platte zurück (mit Tokens)."""
        return {
            "code": self.code, "mode": self.mode, "started": self.started, "host": self.host_id,
            "scene": self.scene, "step": self.step, "flags": self.flags, "dev": self.dev,
            "gesehen": self.gesehen,
            "players": [{"id": p.id, "name": p.name, "token": p.token, "ready": p.ready,
                         "klasse": p.klasse, "status": p.status, "meldungen": p.meldungen}
                        for p in self.players.values()],
        }

    @classmethod
    def from_save(cls, data: dict) -> "Room":
        """Baut einen Raum aus gespeicherten Daten wieder auf (alle Spieler offline)."""
        room = cls(code=data["code"], mode=data["mode"], started=data["started"],
                   host_id=data["host"], scene=data.get("scene"), step=data.get("step", 0),
                   flags=list(data.get("flags", [])), dev=bool(data.get("dev", False)),
                   gesehen=list(data.get("gesehen", [])))
        for p in data["players"]:
            room.players[p["id"]] = Player(p["id"], p["name"], p["token"], p["ready"],
                                           p.get("klasse"), status=p.get("status"),
                                           meldungen=list(p.get("meldungen", [])))
        return room

    async def send_status(self) -> None:
        """Schickt jedem verbundenen Spieler nur seine eigenen Werte und privaten Meldungen."""
        for p in self.players.values():
            if p.socket and p.status:
                try:
                    await p.socket.send_json(fuer_spieler(p))
                    while p.meldungen:
                        await p.socket.send_json({"type": "notice", "message": p.meldungen.pop(0)})
                except Exception:
                    pass  # tote Verbindung, wird beim Disconnect aufgeräumt

    async def broadcast(self, message: dict) -> None:
        """Sendet eine Nachricht an alle verbundenen Spieler und Tisch-Ansichten."""
        sockets = [p.socket for p in self.players.values() if p.socket] + list(self.tables)
        for socket in sockets:
            try:
                await socket.send_json(message)
            except Exception:
                pass  # tote Verbindung, wird beim Disconnect aufgeräumt


class RoomManager:
    """Verwaltet offene Räume im Speicher und sichert gestartete Räume als JSON."""

    def __init__(self) -> None:
        self.rooms: dict[str, Room] = {}

    def create(self, mode: str, dev: bool = False) -> Room:
        """Legt einen neuen Raum an (optional als Entwickler-Raum) und verwirft vorher alte, ungenutzte Räume."""
        now = time.monotonic()
        for old in [r for r in self.rooms.values()
                    if not r.has_connections() and not r.started and now - r.created > ROOM_TTL]:
            del self.rooms[old.code]
        while True:
            code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(5))
            if code not in self.rooms and not self._path(code).exists():
                break
        room = Room(code=code, mode=mode, dev=dev)
        self.rooms[code] = room
        return room

    def get(self, code: str) -> Room | None:
        """Sucht einen Raum im Speicher, sonst im Spielstand auf der Platte."""
        code = code.upper()
        if not CODE_PATTERN.match(code):
            return None
        if code in self.rooms:
            self.rooms[code].prune()
            return self.rooms[code]
        path = self._path(code)
        try:
            room = Room.from_save(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, KeyError, TypeError):
            return None
        self.rooms[code] = room
        return room

    def save(self, room: Room) -> None:
        """Speichert einen gestarteten Raum nach jeder Änderung."""
        if room.started:
            SAVE_DIR.mkdir(exist_ok=True)
            path = self._path(room.code)
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(room.to_save()), encoding="utf-8")
            temp.replace(path)  # atomar, keine halbe Datei bei Absturz

    def cleanup(self, room: Room) -> None:
        """Gibt einen gestarteten Raum ohne Verbindung aus dem Speicher frei.

        Nicht gestartete Räume bleiben, damit man nach einem Neuladen zurückkehren kann;
        create() räumt sie nach ROOM_TTL auf.
        """
        if room.has_connections():
            return
        if room.started:
            self.rooms.pop(room.code, None)

    @staticmethod
    def _path(code: str) -> Path:
        """Pfad der Spielstand-Datei zu einem Raumcode."""
        return SAVE_DIR / f"{code}.json"
