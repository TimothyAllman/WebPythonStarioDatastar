from collections.abc import Awaitable
from collections.abc import Callable
from uuid import uuid4

from stario import Context
from stario import Writer

from laserbikes.features.board.game import MAX_HUMAN_BIKES
from laserbikes.features.board.rooms import CHANGED
from laserbikes.features.board.rooms import MAX_ROOM_PLAYERS
from laserbikes.features.board.rooms import RoomManager
from laserbikes.features.board.HtmlGamePageModule import HtmlGamePage


def EndpointJoinRoomPage(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the room-join endpoint with its room manager captured."""

    async def handler(c: Context, w: Writer) -> None:
        room_id = str(c.req.query.get("room", "")).strip().upper()
        room = rooms.get(room_id)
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
        w.html(HtmlGamePage(room.game.snapshot(bike.bike_id), bike.bike_id, bike.name, room.room_id))

    return handler
