import asyncio

from stario import Writer
from stario import h
from stario.datastar import SSE
from stario.markup import svg

from laserbikes.features.board.HtmlArenaModule import HtmlArena
from laserbikes.features.board.HtmlArenaViewBoxModule import HtmlArenaViewBox
from laserbikes.features.board.HtmlScoreboardModule import HtmlScoreboard


async def flush_game_snapshot(sse: SSE, writer: Writer, snapshot: dict) -> bool:
    sse.patch_elements(
        h.Div({"id": "scoreboard", "class": "scoreboard"}, *HtmlScoreboard(snapshot)),
        mode="outer",
        selector="#scoreboard",
    )
    player = next(
        (player for player in snapshot["players"] if player["id"] == snapshot["you"]),
        None,
    )
    if player is not None:
        trail_enabled = player["trail_enabled"]
        sse.patch_elements(
            h.Span(
                {
                    "id": "trail-status",
                    "class": "border border-cyan-300/25 px-[7px] py-[5px] text-cyan-200"
                    if trail_enabled
                    else "border border-amber-300/30 px-[7px] py-[5px] text-amber-200",
                },
                "TRAIL ON · SPACE TO TOGGLE"
                if trail_enabled
                else "TRAIL OFF · +20% SPEED",
            ),
            mode="outer",
            selector="#trail-status",
        )
    sse.patch_elements(
        h.B({"id": "round"}, f"ROUND {snapshot['round']}"),
        mode="outer",
        selector="#round",
    )
    sse.patch_elements(
        svg.Svg(
            {
                "id": "arena",
                "viewBox": HtmlArenaViewBox(snapshot),
                "role": "img",
                "aria-label": "Laserbikes game grid",
            },
            *HtmlArena(snapshot),
        ),
        mode="outer",
        selector="#arena",
        namespace="svg",
    )
    try:
        await asyncio.wait_for(writer.drain(), 5.0)
    except TimeoutError, ConnectionError:
        writer.abort()
        return False
    return not writer.closing
