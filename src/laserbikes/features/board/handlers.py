import asyncio
from dataclasses import dataclass

from stario import App, Context, Relay, Writer, h
from stario.datastar import SSE, read_signals
from stario.markup import svg

from laserbikes.features.board.game import Game
from laserbikes.features.board.urls import HOME, LIVE, JOIN, TURN, RESET
from laserbikes.features.board.views import render, render_arena, render_scoreboard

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
            {"id": "arena", "viewBox": f"0 0 {snapshot['cols'] * 10} {snapshot['rows'] * 10}", "role": "img", "aria-label": "Laserbikes game grid"},
            *render_arena(snapshot),
        ),
        mode="outer",
        selector="#arena",
        namespace="svg",
    )
    try:
        await asyncio.wait_for(w.drain(), 5.0)
    except (TimeoutError, ConnectionError):
        w.abort()
        return False
    return not w.closing


@dataclass(frozen=True, slots=True)
class LaserbikesPage:
    game: Game
    relay: Relay[dict]

    def register(self, app: App) -> None:
        app.add(HOME, self.home)
        app.add(LIVE, self.live)
        app.add(JOIN, self.join)
        app.add(TURN, self.turn)
        app.add(RESET, self.reset)

    async def home(self, c: Context, w: Writer) -> None:
        w.html(render(self.game.snapshot()))

    async def join(self, c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        bike_id = str(signals.get("bike", ""))
        name = str(signals.get("name", ""))
        if not bike_id or len(bike_id) > 32 or not bike_id.replace("-", "").isalnum():
            w.text("invalid bike id", status=400)
            return
        self.game.join(bike_id, name)
        self.relay.publish(CHANGED, {})
        w.empty()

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
                if not await flush(sse, w, self.game.snapshot(bike_id)):
                    return
                async for _subject, _payload in c.alive(events):
                    if not await flush(sse, w, self.game.snapshot(bike_id)):
                        return
        finally:
            self.game.leave(bike_id)
            self.relay.publish(CHANGED, {})


async def tick_forever(app: App, game: Game, relay: Relay[dict]) -> None:
    while not app.shutting_down:
        await asyncio.sleep(game.tick_seconds)
        if game.tick():
            relay.publish(CHANGED, {})
