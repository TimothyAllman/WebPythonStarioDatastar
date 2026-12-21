import asyncio
import sys
from pathlib import Path

# Running this file directly puts app/ rather than the project root on sys.path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stario import App, Relay, Span, serve
from stario.http import same_origin, security_headers

from app.features.board.handlers import LaserbikesPage, tick_forever
from app.features.board.game import Game


async def bootstrap(app: App, span: Span):
    app.use("/", same_origin(), security_headers())

    game = Game()
    relay: Relay[dict] = Relay()

    LaserbikesPage(game, relay).register(app)
    app.create_task(tick_forever(app, game, relay), name="laserbikes.tick")

    span.attrs({"laserbikes.cols": game.cols, "laserbikes.rows": game.rows})
    yield


if __name__ == "__main__":
    asyncio.run(serve(bootstrap))
