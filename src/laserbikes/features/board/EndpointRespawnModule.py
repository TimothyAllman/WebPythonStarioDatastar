from collections.abc import Awaitable
from collections.abc import Callable

from stario import Context
from stario import Writer

from laserbikes.features.board.HtmlGamePageModule import HtmlGamePage
from laserbikes.features.board.rooms import CHANGED
from laserbikes.features.board.rooms import RoomManager


def EndpointRespawn(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the same-room respawn endpoint with its room manager captured."""

    async def handler(c: Context, w: Writer) -> None:
        room_id = str(c.req.query.get("room", "")).strip().upper()
        bike_id = str(c.req.query.get("bike", "")).strip()
        room = rooms.get(room_id)
        if room is None:
            w.text("room not found", status=404)
            return
        bike = room.game.players.get(bike_id)
        if bike is None or bike.computer_controlled:
            w.text("bike is not in the grid", status=404)
            return
        if not room.game.respawn_player(bike_id):
            w.text("bike cannot respawn", status=409)
            return

        room.relay.publish(CHANGED, {})
        w.html(HtmlGamePage(room.game.snapshot(bike_id), bike.bike_id, bike.name, room.room_id))

    return handler
