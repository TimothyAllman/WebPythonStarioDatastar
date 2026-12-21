import asyncio
import json
from dataclasses import dataclass

from stario import App, Context, Relay, Writer
from stario.datastar import SSE

from app.features.board.game import Game
from app.features.board.urls import HOME, LIVE, JOIN, TURN, RESET
from app.features.board.views import render


CHANGED = "laserbikes.changed"


async def flush(sse: SSE, w: Writer, payload: dict) -> bool:
    code = "app.laserbikes.update(" + json.dumps(payload, separators=(",", ":")) + ");"
    sse.execute_script(code)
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
        w.html(render())

    async def join(self, c: Context, w: Writer) -> None:
        bike_id = c.req.query.get("bike", "")
        name = c.req.query.get("name", "")
        if not bike_id or len(bike_id) > 32 or not bike_id.replace("-", "").isalnum():
            w.text("invalid bike id", status=400)
            return
        self.game.join(bike_id, name)
        self.relay.publish(CHANGED, {})
        w.empty()

    async def turn(self, c: Context, w: Writer) -> None:
        bike_id = c.req.query.get("bike", "")
        direction = c.req.query.get("dir", "")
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
        bike_id = c.req.query.get("bike", "")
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
