from collections.abc import Awaitable
from collections.abc import Callable
from uuid import uuid4

from stario import Context
from stario import Writer

from laserbikes.features.board.game import COMPUTER_BIKE_OPTIONS
from laserbikes.features.board.game import GRID_SIZE_OPTIONS
from laserbikes.features.board.game import TRAIL_LENGTH_OPTIONS
from laserbikes.features.board.rooms import CHANGED
from laserbikes.features.board.rooms import RoomManager
from laserbikes.features.board.HtmlGamePageModule import HtmlGamePage


def EndpointPlayPage(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the new-room endpoint with its room manager captured."""

    async def handler(c: Context, w: Writer) -> None:
        name = str(c.req.query.get("name", "")).strip()[:18]
        if not name:
            w.text("name is required", status=400)
            return
        try:
            cpu_bike_count = int(str(c.req.query.get("cpu_count", "2")))
        except ValueError:
            w.text("invalid CPU bike count", status=400)
            return
        if cpu_bike_count not in COMPUTER_BIKE_OPTIONS:
            w.text("invalid CPU bike count", status=400)
            return

        trail_length_preset = str(c.req.query.get("trail_length", "long"))
        if trail_length_preset not in TRAIL_LENGTH_OPTIONS:
            w.text("invalid trail length", status=400)
            return
        grid_size_preset = str(c.req.query.get("grid_size", "large"))
        if grid_size_preset not in GRID_SIZE_OPTIONS:
            w.text("invalid grid size", status=400)
            return
        room = rooms.create(cpu_bike_count, trail_length_preset, grid_size_preset)
        bike = room.game.join(uuid4().hex, name)
        room.relay.publish(CHANGED, {})
        w.html(HtmlGamePage(room.game.snapshot(bike.bike_id), bike.bike_id, bike.name, room.room_id))

    return handler
