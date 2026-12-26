import asyncio

from stario import App
from stario import Span
from stario import serve
from stario.http import same_origin
from stario.http import security_headers

from laserbikes.features.board.game import Game
from laserbikes.features.board.handlers import LaserbikesPage
from laserbikes.features.board.handlers import tick_forever
from laserbikes.features.board.rooms import RoomManager


async def bootstrap(app: App, span: Span):
    app.use("/", same_origin(), security_headers())

    rooms = RoomManager()
    LaserbikesPage(rooms).register(app)
    app.create_task(tick_forever(app, rooms), name="laserbikes.tick")

    span.attrs(
        {
            "laserbikes.cols": Game.cols,
            "laserbikes.rows": Game.rows,
        }
    )
    yield


if __name__ == "__main__":
    asyncio.run(serve(bootstrap))
