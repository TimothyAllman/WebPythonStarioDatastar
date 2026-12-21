import asyncio

from stario import App, Relay, Span, serve
from stario.http import same_origin, security_headers

from app.features.board.game import Game
from app.features.board.handlers import LaserbikesPage, tick_forever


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
