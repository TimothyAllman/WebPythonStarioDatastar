from collections.abc import Awaitable
from collections.abc import Callable

from stario import Context
from stario import Writer

from laserbikes.features.board.HtmlLobbyPageModule import HtmlLobbyPage
from laserbikes.features.board.rooms import RoomManager


def EndpointHomePage(
    rooms: RoomManager,
) -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the lobby endpoint with its room manager captured."""

    async def handler(c: Context, w: Writer) -> None:
        w.html(HtmlLobbyPage(rooms.lobby_state()))

    return handler
