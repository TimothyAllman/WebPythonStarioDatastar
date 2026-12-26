import asyncio
from dataclasses import dataclass
from uuid import uuid4

from stario import App
from stario import Context
from stario import Writer
from stario import h
from stario.datastar import SSE
from stario.datastar import read_signals
from stario.markup import svg

from laserbikes.features.board.game import COMPUTER_BIKE_OPTIONS
from laserbikes.features.board.game import Game
from laserbikes.features.board.game import MAX_HUMAN_BIKES
from laserbikes.features.board.game import TRAIL_LENGTH_OPTIONS
from laserbikes.features.board.rooms import CHANGED
from laserbikes.features.board.rooms import MAX_ROOM_PLAYERS
from laserbikes.features.board.rooms import RoomManager
from laserbikes.features.board.urls import GAME_OVER
from laserbikes.features.board.urls import HOME
from laserbikes.features.board.urls import JOIN
from laserbikes.features.board.urls import LIVE
from laserbikes.features.board.urls import PLAY
from laserbikes.features.board.urls import RESET
from laserbikes.features.board.urls import TRAIL
from laserbikes.features.board.urls import TURN
from laserbikes.features.board.views import arena_view_box
from laserbikes.features.board.views import render_arena
from laserbikes.features.board.views import render_game
from laserbikes.features.board.views import render_game_over
from laserbikes.features.board.views import render_lobby
from laserbikes.features.board.views import render_scoreboard


async def flush(sse: SSE, w: Writer, snapshot: dict) -> bool:
    sse.patch_elements(
        h.Div({"id": "scoreboard", "class": "scoreboard"}, *render_scoreboard(snapshot)),
        mode="outer",
        selector="#scoreboard",
    )
    player = next(
        (player for player in snapshot["players"] if player["id"] == snapshot["you"]),
        None,
    )
    if player is not None:
        trail_enabled = player["trail_enabled"]
        sse.patch_elements(
            h.Span(
                {
                    "id": "trail-status",
                    "class": "border border-cyan-300/25 px-[7px] py-[5px] text-cyan-200"
                    if trail_enabled
                    else "border border-amber-300/30 px-[7px] py-[5px] text-amber-200",
                },
                "TRAIL ON · SPACE TO TOGGLE"
                if trail_enabled
                else "TRAIL OFF · +20% SPEED",
            ),
            mode="outer",
            selector="#trail-status",
        )
    sse.patch_elements(
        h.B({"id": "round"}, f"ROUND {snapshot['round']}"),
        mode="outer",
        selector="#round",
    )
    sse.patch_elements(
        svg.Svg(
            {"id": "arena", "viewBox": arena_view_box(snapshot), "role": "img", "aria-label": "Laserbikes game grid"},
            *render_arena(snapshot),
        ),
        mode="outer",
        selector="#arena",
        namespace="svg",
    )
    try:
        await asyncio.wait_for(w.drain(), 5.0)
    except TimeoutError, ConnectionError:
        w.abort()
        return False
    return not w.closing


@dataclass(frozen=True, slots=True)
class LaserbikesPage:
    rooms: RoomManager

    def register(self, app: App) -> None:
        app.add(HOME, self.home)
        app.add(PLAY, self.play)
        app.add(JOIN, self.join)
        app.add(GAME_OVER, self.game_over)
        app.add(LIVE, self.live)
        app.add(TURN, self.turn)
        app.add(TRAIL, self.toggle_trail)
        app.add(RESET, self.reset)

    async def home(self, c: Context, w: Writer) -> None:
        w.html(render_lobby(self.rooms.lobby_state()))

    async def play(self, c: Context, w: Writer) -> None:
        name = str(c.req.query.get("name", "")).strip()[:18]
        if not name:
            w.text("name is required", status=400)
            return
        try:
            cpu_bike_count = int(str(c.req.query.get("cpu_count", "2")))
        except ValueError:
            w.text("invalid CPU bike count", status=400)
            return
        if cpu_bike_count not in COMPUTER_BIKE_OPTIONS:
            w.text("invalid CPU bike count", status=400)
            return

        trail_length_preset = str(c.req.query.get("trail_length", "long"))
        if trail_length_preset not in TRAIL_LENGTH_OPTIONS:
            w.text("invalid trail length", status=400)
            return
        room = self.rooms.create(cpu_bike_count, trail_length_preset)
        bike = room.game.join(uuid4().hex, name)
        room.relay.publish(CHANGED, {})
        w.html(render_game(room.game.snapshot(bike.bike_id), bike.bike_id, bike.name, room.room_id))

    async def join(self, c: Context, w: Writer) -> None:
        room_id = str(c.req.query.get("room", "")).strip().upper()
        room = self.rooms.get(room_id)
        if room is None:
            w.text("room not found", status=404)
            return

        name = str(c.req.query.get("name", "")).strip()[:18]
        if not name:
            w.text("name is required", status=400)
            return
        human_count = sum(not bike.computer_controlled for bike in room.game.players.values())
        if human_count >= MAX_HUMAN_BIKES or len(room.game.players) >= MAX_ROOM_PLAYERS:
            w.text("room is full", status=409)
            return

        bike = room.game.join(uuid4().hex, name)
        room.relay.publish(CHANGED, {})
        w.html(render_game(room.game.snapshot(bike.bike_id), bike.bike_id, bike.name, room.room_id))

    async def game_over(self, c: Context, w: Writer) -> None:
        w.html(render_game_over())

    async def turn(self, c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        room_id = str(signals.get("room", "")).strip().upper()
        bike_id = str(signals.get("bike", ""))
        direction = str(signals.get("dir", ""))
        room = self.rooms.get(room_id)
        if room is None or bike_id not in room.game.players:
            w.text("bike is not in the grid", status=404)
            return
        if direction not in ("up", "down", "left", "right"):
            w.text("invalid direction", status=400)
            return
        room.game.turn(bike_id, direction)
        w.empty()

    async def toggle_trail(self, c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        room_id = str(signals.get("room", "")).strip().upper()
        bike_id = str(signals.get("bike", ""))
        room = self.rooms.get(room_id)
        if room is None or bike_id not in room.game.players:
            w.text("bike is not in the grid", status=404)
            return
        if not room.game.toggle_trail(bike_id):
            w.text("bike cannot toggle its trail", status=409)
            return
        room.relay.publish(CHANGED, {})
        w.empty()

    async def reset(self, c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        room_id = str(signals.get("room", "")).strip().upper()
        room = self.rooms.get(room_id)
        if room is None:
            w.text("room not found", status=404)
            return
        room.game.reset()
        room.relay.publish(CHANGED, {})
        w.empty()

    async def live(self, c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        room_id = str(signals.get("room", "")).strip().upper()
        bike_id = str(signals.get("bike", ""))
        room = self.rooms.get(room_id)
        if room is None or bike_id not in room.game.players:
            w.text("bike is not in the grid", status=404)
            return

        try:
            async with room.relay.subscribe(CHANGED, latest=True) as events:
                sse = SSE(w)
                snapshot = room.game.snapshot(bike_id)
                if not await flush(sse, w, snapshot):
                    return
                if not room.game.players[bike_id].alive:
                    sse.navigate("/game-over")
                    return
                async for _subject, _payload in c.alive(events):
                    snapshot = room.game.snapshot(bike_id)
                    if not await flush(sse, w, snapshot):
                        return
                    if not room.game.players[bike_id].alive:
                        sse.navigate("/game-over")
                        return
        finally:
            self.rooms.leave(room_id, bike_id)


async def tick_forever(app: App, rooms: RoomManager) -> None:
    while not app.shutting_down:
        await asyncio.sleep(Game.tick_seconds)
        rooms.tick()
