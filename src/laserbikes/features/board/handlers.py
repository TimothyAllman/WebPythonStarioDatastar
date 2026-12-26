import asyncio
from dataclasses import dataclass
from uuid import uuid4

from stario import App
from stario import Context
from stario import Relay
from stario import Writer
from stario import h
from stario.datastar import SSE
from stario.datastar import read_signals
from stario.markup import svg

from laserbikes.features.board.game import Game
from laserbikes.features.board.urls import GAME_OVER
from laserbikes.features.board.urls import HOME
from laserbikes.features.board.urls import LIVE
from laserbikes.features.board.urls import PLAY
from laserbikes.features.board.urls import RESET
from laserbikes.features.board.urls import TURN
from laserbikes.features.board.views import arena_view_box
from laserbikes.features.board.views import render_arena
from laserbikes.features.board.views import render_game
from laserbikes.features.board.views import render_game_over
from laserbikes.features.board.views import render_lobby
from laserbikes.features.board.views import render_scoreboard

CHANGED = "laserbikes.changed"


async def flush(sse: SSE, w: Writer, snapshot: dict) -> bool:
    sse.patch_elements(
        h.Div({"id": "scoreboard", "class": "scoreboard"}, *render_scoreboard(snapshot)),
        mode="outer",
        selector="#scoreboard",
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
    game: Game
    relay: Relay[dict]

    def register(self, app: App) -> None:
        app.add(HOME, self.home)
        app.add(PLAY, self.play)
        app.add(GAME_OVER, self.game_over)
        app.add(LIVE, self.live)
        app.add(TURN, self.turn)
        app.add(RESET, self.reset)

    async def home(self, c: Context, w: Writer) -> None:
        w.html(render_lobby())

    async def play(self, c: Context, w: Writer) -> None:
        name = str(c.req.query.get("name", "")).strip()[:18]
        if not name:
            w.text("name is required", status=400)
            return
        bike = self.game.join(uuid4().hex, name)
        self.relay.publish(CHANGED, {})
        w.html(render_game(self.game.snapshot(bike.bike_id), bike.bike_id, bike.name))

    async def game_over(self, c: Context, w: Writer) -> None:
        w.html(render_game_over())

    async def turn(self, c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        bike_id = str(signals.get("bike", ""))
        direction = str(signals.get("dir", ""))
        if bike_id not in self.game.players:
            w.text("bike is not in the grid", status=404)
            return
        if direction not in ("up", "down", "left", "right"):
            w.text("invalid direction", status=400)
            return
        self.game.turn(bike_id, direction)
        w.empty()

    async def reset(self, c: Context, w: Writer) -> None:
        self.game.reset()
        self.relay.publish(CHANGED, {})
        w.empty()

    async def live(self, c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        bike_id = str(signals.get("bike", ""))
        if bike_id not in self.game.players:
            w.text("bike is not in the grid", status=404)
            return

        try:
            async with self.relay.subscribe(CHANGED, latest=True) as events:
                sse = SSE(w)
                snapshot = self.game.snapshot(bike_id)
                if not await flush(sse, w, snapshot):
                    return
                if not self.game.players[bike_id].alive:
                    sse.navigate("/game-over")
                    return
                async for _subject, _payload in c.alive(events):
                    snapshot = self.game.snapshot(bike_id)
                    if not await flush(sse, w, snapshot):
                        return
                    if not self.game.players[bike_id].alive:
                        sse.navigate("/game-over")
                        return
        finally:
            self.game.leave(bike_id)
            self.relay.publish(CHANGED, {})


async def tick_forever(app: App, game: Game, relay: Relay[dict]) -> None:
    while not app.shutting_down:
        await asyncio.sleep(game.tick_seconds)
        if game.tick():
            relay.publish(CHANGED, {})
