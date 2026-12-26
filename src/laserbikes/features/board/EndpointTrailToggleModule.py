from collections.abc import Awaitable
from collections.abc import Callable

from stario import Context
from stario import Writer
from stario.datastar import read_signals

from laserbikes.features.board.rooms import CHANGED
from laserbikes.features.board.rooms import RoomManager


def EndpointTrailToggle(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the trail-toggle endpoint with its room manager captured."""

    async def handler(c: Context, w: Writer) -> None:

        signals = await read_signals(c.req)

        room_id = str(signals.get("room", "")).strip().upper()
        bike_id = str(signals.get("bike", ""))
        room = rooms.get(room_id)
        
        if room is None or bike_id not in room.game.players:
            w.text("bike is not in the grid", status=404)
            return

        if not room.game.toggle_trail(bike_id):
            w.text("bike cannot toggle its trail", status=409)
            return
            
        room.relay.publish(CHANGED, {})
        w.empty()

    return handler
