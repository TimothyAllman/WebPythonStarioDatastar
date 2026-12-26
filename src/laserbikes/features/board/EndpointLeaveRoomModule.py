from collections.abc import Awaitable
from collections.abc import Callable

from stario import Context
from stario import Writer

from laserbikes.features.board.HtmlLobbyPageModule import HtmlLobbyPage
from laserbikes.features.board.rooms import RoomManager


def EndpointLeaveRoom(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the lobby endpoint that releases a player from their room."""

    async def handler(c: Context, w: Writer) -> None:
        room_id = str(c.req.query.get("room", "")).strip().upper()
        bike_id = str(c.req.query.get("bike", "")).strip()
        room = rooms.get(room_id)
        if room is not None:
            bike = room.game.players.get(bike_id)
            if bike is not None and not bike.computer_controlled:
                rooms.leave(room_id, bike_id)
        w.html(HtmlLobbyPage(rooms.lobby_state()))

    return handler
