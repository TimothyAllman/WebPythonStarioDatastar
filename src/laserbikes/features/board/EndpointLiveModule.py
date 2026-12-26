from collections.abc import Awaitable
from collections.abc import Callable

from stario import Context
from stario import Writer
from stario.datastar import SSE
from stario.datastar import read_signals

from laserbikes.features.board.FlushGameSnapshotModule import flush_game_snapshot
from laserbikes.features.board.rooms import CHANGED
from laserbikes.features.board.rooms import RoomManager


def EndpointLive(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the live-event endpoint with its room manager captured."""

    async def handler(c: Context, w: Writer) -> None:
        signals = await read_signals(c.req)
        room_id = str(signals.get("room", "")).strip().upper()
        bike_id = str(signals.get("bike", ""))
        room = rooms.get(room_id)
        if room is None or bike_id not in room.game.players:
            w.text("bike is not in the grid", status=404)
            return

        preserve_room_for_respawn = False
        try:
            async with room.relay.subscribe(CHANGED, latest=True) as events:
                sse = SSE(w)
                snapshot = room.game.snapshot(bike_id)
                if not await flush_game_snapshot(sse, w, snapshot):
                    return
                if not room.game.players[bike_id].alive:
                    sse.navigate(f"/game-over?room={room_id}&bike={bike_id}")
                    preserve_room_for_respawn = True
                    return
                async for _subject, _payload in c.alive(events):
                    snapshot = room.game.snapshot(bike_id)
                    if not await flush_game_snapshot(sse, w, snapshot):
                        return
                    if not room.game.players[bike_id].alive:
                        sse.navigate(f"/game-over?room={room_id}&bike={bike_id}")
                        preserve_room_for_respawn = True
                        return
        finally:
            if not preserve_room_for_respawn:
                rooms.leave(room_id, bike_id)

    return handler
