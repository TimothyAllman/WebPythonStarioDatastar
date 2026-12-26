import asyncio

from stario import App
from stario import Span
from stario import serve
from stario.http import same_origin
from stario.http import security_headers

from laserbikes.features.board.game import Game
from laserbikes.features.board.RegisterBoardEndpointsModule import register_board_endpoints
from laserbikes.features.board.rooms import RoomManager
from laserbikes.features.board.TickRoomsModule import tick_rooms_forever


async def bootstrap(app: App, span: Span):
    app.use("/", same_origin(), security_headers())

    rooms = RoomManager()
    register_board_endpoints(app, rooms)

    app.create_task(tick_rooms_forever(app, rooms), name="laserbikes.tick")

    span.attrs(
        {
            "laserbikes.cols": Game.cols,
            "laserbikes.rows": Game.rows,
        }
    )
    yield


if __name__ == "__main__":
    asyncio.run(serve(bootstrap))



