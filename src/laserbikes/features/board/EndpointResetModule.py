from collections.abc import Awaitable
from collections.abc import Callable

from stario import Context
from stario import Writer
from stario.datastar import read_signals

from laserbikes.features.board.rooms import CHANGED
from laserbikes.features.board.rooms import RoomManager


def EndpointReset(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the reset endpoint with its room manager captured."""

    async def handler(c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        room_id = str(signals.get("room", "")).strip().upper()
        room = rooms.get(room_id)
        if room is None:
            w.text("room not found", status=404)
            return
        room.game.reset()
        room.relay.publish(CHANGED, {})
        w.empty()

    return handler
