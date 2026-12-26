from collections.abc import Awaitable
from collections.abc import Callable

from stario import Context
from stario import Writer
from stario.datastar import read_signals

from laserbikes.features.board.rooms import RoomManager


def EndpointTurn(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the direction endpoint with its room manager captured."""

    async def handler(c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        room_id = str(signals.get("room", "")).strip().upper()
        bike_id = str(signals.get("bike", ""))
        direction = str(signals.get("dir", ""))
        room = rooms.get(room_id)
        if room is None or bike_id not in room.game.players:
            w.text("bike is not in the grid", status=404)
            return
        if direction not in ("up", "down", "left", "right"):
            w.text("invalid direction", status=400)
            return
        room.game.turn(bike_id, direction)
        w.empty()

    return handler
