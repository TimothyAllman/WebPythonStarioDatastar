from collections.abc import Awaitable
from collections.abc import Callable

from stario import Context
from stario import Writer

from laserbikes.features.board.HtmlGameOverPageModule import HtmlGameOverPage


def EndpointGameOverPage() -> Callable[[Context, Writer], Awaitable[None]]:
    """Create the game-over page endpoint."""

    async def handler(c: Context, w: Writer) -> None:
        room_id = str(c.req.query.get("room", "")).strip().upper()
        bike_id = str(c.req.query.get("bike", "")).strip()
        w.html(HtmlGameOverPage(room_id, bike_id))

    return handler
