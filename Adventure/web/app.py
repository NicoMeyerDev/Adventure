"""FastAPI-App: Raum-API, WebSocket für Live-Sync und statisches Frontend (PWA)."""
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from web.klassen import class_list, is_valid_class
from web.rooms import RoomManager
import os

from engine import combat
from web.proben import probe_vorbereiten, probe_wuerfeln
from web.status import ITEMS, item_bewegen, makel_weiter, neuer_status, wirkung_anwenden
from web.szenen import dev_uebersicht, load_scene, paragraph_count

# Entwickler-Szenentest: SCHATTENMOND_DEV=0 schaltet die Dev-Endpunkte und -Aktionen ab (Standard: an)
DEV_SZENEN = os.environ.get("SCHATTENMOND_DEV", "1") != "0"
DEFAULT_KLASSE = "Bollwerk"

# Zum Testen einzelner Szenen: SCHATTENMOND_START=<szenen-id> beim Start des Servers setzen
START_SZENE = os.environ.get("SCHATTENMOND_START", "einleitung")

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Schattenmondtal")
manager = RoomManager()


class RoomRequest(BaseModel):
    """Wunsch beim Erstellen: online (jeder am eigenen Gerät) oder lokal (Tisch + Handys)."""
    mode: Literal["online", "local"] = "online"
    dev: bool = False  # Entwickler-Raum (nur wenn DEV_SZENEN an ist)


@app.post("/api/rooms")
def create_room(request: RoomRequest) -> dict:
    """Erstellt einen neuen Raum und gibt den Raumcode zurück (dev nur bei DEV_SZENEN)."""
    if request.dev and not DEV_SZENEN:
        raise HTTPException(status_code=403, detail="Szenentest ist abgeschaltet")
    return {"code": manager.create(request.mode, request.dev).code}


@app.get("/api/config")
def konfiguration() -> dict:
    """Gibt dem Frontend bekannt, ob der Entwickler-Szenentest auf diesem Server erlaubt ist."""
    return {"dev": DEV_SZENEN}


@app.get("/api/dev/szenen")
def dev_szenen() -> dict:
    """Entwickler-Szenentest: Szenenliste (nach Kapitel gruppiert) und alle Merkpunkte."""
    if not DEV_SZENEN:
        raise HTTPException(status_code=404, detail="Nicht gefunden")
    return dev_uebersicht()


@app.get("/api/classes")
def classes() -> list[dict]:
    """Gibt alle wählbaren Klassen mit kurzem Teaser zurück."""
    return class_list()


@app.get("/api/scenes/{scene_id}")
def scene(scene_id: str) -> dict:
    """Gibt eine Szene (Absätze, Bild-ID, Ton-IDs) zurück."""
    data = load_scene(scene_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Szene nicht gefunden")
    return data


@app.get("/api/rooms/{code}")
def room_info(code: str) -> dict:
    """Prüft, ob ein Raum existiert und noch Platz hat."""
    room = manager.get(code)
    if room is None:
        raise HTTPException(status_code=404, detail="Raum nicht gefunden")
    return {"code": room.code, "mode": room.mode, "players": len(room.players),
            "full": room.is_full()}


def enter_scene(room, scene_id: str, wuerfler_id: str | None = None) -> None:
    """Wechselt in eine Szene: Absatz 0 (bei bekannter Szene mit Optionen sofort die Wahl), Stimmen leeren,
    Merkpunkte und Wirkung der Szene setzen (zählt Makel herunter)."""
    if room.scene is not None:
        makel_weiter(room)  # vor der Wirkung: die Szene, die einen Makel vergibt, zählt nicht mit
    room.scene, room.step, room.votes, room.kampf = scene_id, 0, {}, None
    data = load_scene(scene_id)
    if scene_id in room.gesehen and not room.dev and (data or {}).get("optionen"):
        room.step = paragraph_count(scene_id)  # schon gelesen: direkt zur Wahl
    if scene_id not in room.gesehen:
        room.gesehen.append(scene_id)
    if (data or {}).get("wirkung"):
        wirkung_anwenden(room, data["wirkung"], wuerfler_id)
    for flag in (data or {}).get("setzt", []):
        if flag not in room.flags:
            room.flags.append(flag)


def dev_szene_starten(room, scene_id: str, flags: list) -> bool:
    """Entwickler-Szenentest: startet den Raum direkt in einer Szene mit gewünschten Merkpunkten.

    Spieler ohne Klasse werden Bollwerk, fehlende Status werden angelegt. Gibt False zurück,
    wenn die Szene unbekannt ist (dann bleibt alles unverändert).
    """
    if not isinstance(scene_id, str) or load_scene(scene_id) is None:
        return False
    bekannt = set(dev_uebersicht()["flags"])
    room.started = True
    room.probe, room.votes, room.kampf = None, {}, None
    for p in room.players.values():
        p.klasse = p.klasse or DEFAULT_KLASSE
        p.status = p.status or neuer_status(p.klasse)
    room.flags = [f for f in dict.fromkeys(flags if isinstance(flags, list) else []) if f in bekannt]
    enter_scene(room, scene_id)
    return True


def resolve_votes(room) -> None:
    """Wertet die Abstimmung aus, sobald alle verbundenen Spieler gewählt haben.

    Mehrheit gewinnt; bei Gleichstand entscheidet die Wahl des Hosts.
    """
    data = load_scene(room.scene) if room.scene else None
    if room.probe is not None or room.kampf is not None or not data or room.step < len(data["absaetze"]):
        return
    online = [p.id for p in room.players.values() if p.socket is not None]
    if not online or any(pid not in room.votes for pid in online):
        return
    counts: dict[str, int] = {}
    for pid in online:
        counts[room.votes[pid]] = counts.get(room.votes[pid], 0) + 1
    top = max(counts.values())
    tied = [opt for opt, n in counts.items() if n == top]
    host_vote = room.votes.get(room.host_id)
    winner = host_vote if host_vote in tied else tied[0]
    option = next(o for o in data["optionen"] if o["id"] == winner)
    for flag in option.get("setzt", []):
        # Merkpunkte, die schon die Wahl der Option setzt (z.B. Händler: bezahlt/Gefallen)
        if flag not in room.flags:
            room.flags.append(flag)
    if option.get("kampf"):
        kampf_starten(room, option["kampf"])
        return
    if option.get("probe"):
        # Probe: erst würfeln und zeigen, die Szene wechselt nach der Bestätigung des Hosts
        room.probe_zaehler += 1
        probe = probe_vorbereiten(room, option["probe"], room.probe_zaehler)
        if probe is not None:
            probe["_ziel_schritt"] = option.get("ziel_schritt")
            room.probe = probe
            return
        enter_scene(room, option["probe"]["ziele"]["success"])
        return
    enter_scene(room, option["ziel"])
    if option.get("ziel_schritt") == "optionen":
        # direkt zur Auswahl der Zielszene, ohne die Absätze erneut zu erzählen
        room.step = paragraph_count(room.scene)


def kampf_starten(room, definition: dict) -> None:
    """Startet einen Kampf mit allen verbundenen Spielern (in Raumreihenfolge, das ist die Tischreihenfolge)."""
    teilnehmer = {p.id: (p.name, p.klasse) for p in room.players.values() if p.status and p.klasse}
    if not teilnehmer:
        enter_scene(room, definition["ziele"]["sieg"])
        return
    room.kampf = combat.neuer_kampf(definition, teilnehmer, room.flags)


def kampf_aufloesen(room, erzwingen: bool = False) -> None:
    """Löst die Runde auf, sobald alle verbundenen Spieler gewählt haben (oder der Host es erzwingt)."""
    if room.kampf is None or room.kampf["ende"]:
        return
    online = [p.id for p in room.players.values() if p.socket is not None]
    if not erzwingen and not combat.alle_gewaehlt(room.kampf, online):
        return
    stati = {pid: room.players[pid].status for pid in room.kampf["spieler"]}
    combat.runde_aufloesen(room.kampf, stati, ITEMS)


@app.get("/api/kampf/aktionen")
def kampf_aktionen() -> dict:
    """Die Kampfaktionen aller Klassen (Namen, Kosten, Kurztext) für die Aktionsleiste."""
    return {k: v for k, v in combat.AKTIONEN.items() if not k.startswith("_")}


@app.websocket("/ws/{code}")
async def room_socket(socket: WebSocket, code: str) -> None:
    """Live-Verbindung: "table" (nur lokal), "join" (mit Token wiederverbinden), ready, start."""
    room = manager.get(code)
    await socket.accept()
    if room is None:
        await socket.send_json({"type": "error", "message": "Raum nicht gefunden"})
        await socket.close()
        return

    player = None
    is_table = False
    try:
        while True:
            try:
                message = await socket.receive_json()
            except ValueError:
                continue  # ungültiges JSON wird ignoriert
            if not isinstance(message, dict):
                continue
            kind = message.get("type")
            room.prune()

            if kind == "table" and room.mode == "local" and not is_table and player is None:
                is_table = True
                room.tables.append(socket)
            elif kind == "join" and player is None and not is_table:
                token = str(message.get("token") or "")
                player = room.reconnect(token, socket) if token else None
                if player is None:
                    if room.is_full() or room.started:
                        await socket.send_json({"type": "error", "message": "Raum nicht verfügbar"})
                        await socket.close()
                        return
                    name = str(message.get("name", "")).strip()[:20] or "Spieler"
                    player = room.add(name, socket)
                    if room.dev and DEV_SZENEN and player.id == room.host_id:
                        player.klasse = DEFAULT_KLASSE  # Standardklasse im Dev-Raum, bleibt änderbar
                await socket.send_json({"type": "joined", "id": player.id, "token": player.token,
                                        "class": player.klasse})
            elif player is not None and kind == "class" and not room.started and not player.ready:
                name = message.get("name")
                if not is_valid_class(name):
                    continue
                if room.class_taken(name, player.id):
                    await socket.send_json({
                        "type": "notice",
                        "message": "Diese Klasse ist schon vergeben – sprecht euch in der Gruppe ab."})
                    continue
                player.klasse = name
                await socket.send_json({"type": "class", "name": name})
            elif player is not None and kind == "ready" and not room.started:
                player.ready = bool(message.get("ready")) and player.klasse is not None
            elif player is not None and kind == "start" and player.id == room.host_id:
                room.started = all(p.ready for p in room.players.values()) and bool(room.players)
                if room.started:
                    for p in room.players.values():
                        p.status = p.status or neuer_status(p.klasse)
                if room.started and room.scene is None and load_scene(START_SZENE):
                    enter_scene(room, START_SZENE)
            elif (DEV_SZENEN and room.dev and player is not None and player.id == room.host_id
                  and kind == "dev_scene"):
                # Szenentest: direkt in eine beliebige Szene springen (nur Host, nur Dev-Raum)
                if not dev_szene_starten(room, message.get("scene"), message.get("flags")):
                    await socket.send_json({"type": "notice", "message": "Szene nicht gefunden."})
            elif (DEV_SZENEN and room.dev and player is not None and player.id == room.host_id
                  and kind == "dev_liste"):
                # Szenentest: zurück zur Szenenliste (Lobby), Spielstand und Status bleiben
                room.scene, room.step, room.votes, room.probe, room.kampf = None, 0, {}, None, None
            elif (player is not None and kind == "advance" and player.id == room.host_id
                  and room.scene and message.get("step") == room.step):
                # Nur der Host blättert; die Schrittnummer verhindert doppeltes Weiterschalten.
                room.step = min(room.step + 1, paragraph_count(room.scene))
            elif (player is not None and kind == "skip" and player.id == room.host_id
                  and room.scene and room.probe is None and room.kampf is None
                  and message.get("step") == room.step and room.step < paragraph_count(room.scene)
                  and (load_scene(room.scene) or {}).get("optionen")):
                # Überspringen: nur der Host, nur in Szenen mit Wahl; springt direkt zur Abstimmung
                room.step = paragraph_count(room.scene)
            elif (player is not None and kind == "wuerfeln" and room.probe
                  and room.probe["status"] == "wartet" and message.get("id") == room.probe["id"]
                  and (player.id == room.probe["wer_id"] or room.probe["modus"] == "alle")):
                # Nur der bestimmte Würfler (Host bei Gruppenproben, sonst der Spieler selbst); bei "alle" jeder für sich
                probe_wuerfeln(room.probe, player)
            elif (player is not None and kind == "probe_weiter" and room.probe
                  and room.probe["status"] == "gewuerfelt"
                  and player.id == room.host_id and message.get("id") == room.probe["id"]):
                # Der Host bestätigt: nach der Würfelanimation geht es in die Folge-Szene
                ziel = room.probe["ziel"]
                schritt = room.probe.get("_ziel_schritt")
                wuerfler = room.probe["wer_id"]
                room.probe = None
                enter_scene(room, ziel, wuerfler)
                if schritt == "optionen":
                    room.step = paragraph_count(room.scene)
            elif (player is not None and kind == "kampf_wahl" and room.kampf and not room.kampf["ende"]
                  and player.status and player.id in room.kampf["spieler"]):
                # Verdeckte Wahl für die Runde; wenn alle gewählt haben, wird aufgelöst
                fehler = combat.waehlen(room.kampf, player.status, ITEMS, player.id, message)
                if fehler:
                    await socket.send_json({"type": "notice", "message": fehler})
                else:
                    kampf_aufloesen(room)
            elif (player is not None and kind == "kampf_runde" and player.id == room.host_id
                  and room.kampf and not room.kampf["ende"]):
                kampf_aufloesen(room, erzwingen=True)  # der Host schließt die Runde ab, offene Wahlen gelten als Autoangriff
            elif (player is not None and kind == "kampf_weiter" and player.id == room.host_id
                  and room.kampf and room.kampf["ende"]):
                # Der Host bestätigt das Kampfende: weiter zur Szene des Ausgangs
                ziel = room.kampf["ziele"][room.kampf["ende"]]
                enter_scene(room, ziel)
            elif (player is not None and kind in ("benutzen", "reichen") and room.started
                  and room.probe is None and player.status):
                # Inventar: Item auf sich oder andere anwenden bzw. weiterreichen
                eigene, fremde = item_bewegen(room, player, message.get("platz"),
                                              str(message.get("ziel")), kind == "reichen")
                await socket.send_json({"type": "notice", "message": eigene})
                ziel = room.players.get(str(message.get("ziel")))
                if fremde and ziel and ziel.socket:
                    await ziel.socket.send_json({"type": "notice", "message": fremde})
            elif (player is not None and kind == "vote" and room.scene and room.probe is None
                  and room.kampf is None and player.id in room.players):
                data = load_scene(room.scene)
                allowed = set(room.sichtbare_optionen()) if data else set()
                if (data and room.step >= len(data["absaetze"]) and isinstance(message.get("option"), str)
                        and message["option"] in allowed):
                    room.votes[player.id] = message["option"]
                    resolve_votes(room)

            if is_table or player is not None:
                manager.save(room)
                await room.broadcast(room.snapshot())
                await room.send_status()
    except WebSocketDisconnect:
        pass
    finally:
        if is_table and socket in room.tables:
            room.tables.remove(socket)
        if player is not None:
            room.disconnect(player.id, socket)
            resolve_votes(room)
            kampf_aufloesen(room)
        await room.broadcast(room.snapshot())
        manager.cleanup(room)


@app.get("/")
def index() -> FileResponse:
    """Liefert die Startseite für Spieler (Handy oder PC)."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/table")
def table() -> FileResponse:
    """Liefert die Tisch-Ansicht für Laptop und TV."""
    return FileResponse(STATIC_DIR / "table.html")


@app.get("/sw.js")
def service_worker() -> FileResponse:
    """Service Worker muss im Root liegen, damit er die ganze App abdeckt."""
    return FileResponse(STATIC_DIR / "sw.js", media_type="application/javascript")


class RevalidatingStaticFiles(StaticFiles):
    """StaticFiles mit Cache-Control: no-cache, damit der Browser per ETag immer neu prüft."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-cache"
        return response


app.mount("/static", RevalidatingStaticFiles(directory=STATIC_DIR), name="static")
