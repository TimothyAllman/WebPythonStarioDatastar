import asyncio

from stario import App
from stario import Relay
from stario import Span
from stario import serve
from stario.http import same_origin
from stario.http import security_headers

from laserbikes.features.board.game import Game
from laserbikes.features.board.handlers import LaserbikesPage
from laserbikes.features.board.handlers import tick_forever


async def bootstrap(app: App, span: Span):
    app.use("/", same_origin(), security_headers())

    game = Game()
    game.add_computer_bikes()
    relay: Relay[dict] = Relay()

    LaserbikesPage(game, relay).register(app)
    app.create_task(tick_forever(app, game, relay), name="laserbikes.tick")

    span.attrs(
        {
            "laserbikes.cols": game.cols,
            "laserbikes.rows": game.rows,
        }
    )
    yield


if __name__ == "__main__":
    asyncio.run(serve(bootstrap))
