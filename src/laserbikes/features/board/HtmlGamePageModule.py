from stario import h
from stario.datastar import at
from stario.datastar import data
from stario.markup import svg
from stario.markup.types import HtmlElement

from laserbikes.features.board.HtmlArenaModule import HtmlArena
from laserbikes.features.board.HtmlArenaViewBoxModule import HtmlArenaViewBox
from laserbikes.features.board.HtmlHeadModule import HtmlHead
from laserbikes.features.board.HtmlKeyboardExpressionModule import HtmlKeyboardExpression
from laserbikes.features.board.HtmlLogoModule import HtmlLogo
from laserbikes.features.board.HtmlScoreboardModule import HtmlScoreboard
from laserbikes.features.board.HtmlTurnExpressionModule import HtmlTurnExpression


def HtmlGamePage(snapshot: dict, bike_id: str, name: str, room_id: str) -> HtmlElement:
    up = HtmlTurnExpression("up")
    down = HtmlTurnExpression("down")
    left = HtmlTurnExpression("left")
    right = HtmlTurnExpression("right")
    bike = next(player for player in snapshot["players"] if player["id"] == bike_id)
    trail_enabled = bike["trail_enabled"]

    return h.HtmlDocument(
        HtmlHead(),
        h.Body(
            {"class": "min-h-screen overflow-hidden bg-[#050709] font-sans text-[#e9fbff] antialiased"},
            data.signals({"bike": bike_id, "name": name, "room": room_id, "joined": True}),
            data.on("keydown", HtmlKeyboardExpression(), document=True, prevent=True),
            data.effect("@get('/live')"),
            h.Main(
                {"class": "relative flex h-dvh min-h-screen flex-col overflow-hidden bg-[#050709]"},
                h.Header(
                    {
                        "class": "relative z-30 flex h-16 shrink-0 items-center justify-between border-b border-[rgba(119,206,216,0.16)] bg-[rgba(5,7,9,0.96)] px-[clamp(18px,3vw,44px)] max-[760px]:h-[58px] max-[760px]:px-3"
                    },
                    h.Div(
                        {"class": "flex items-center gap-[11px] tracking-[0.13em]"},
                        h.Span(
                            {"class": "text-cyan-300 drop-shadow-[0_0_10px_#5ee7ff]"},
                            HtmlLogo(),
                        ),
                        h.Div(
                            {"class": "flex flex-col leading-[0.9]"},
                            h.Strong({"class": "text-[19px]"}, "LASER"),
                            h.Span({"class": "mt-[7px] text-[10px] tracking-[0.42em] text-[#899ba0]"}, "BIKES"),
                        ),
                    ),
                    h.Div(
                        {"class": "flex items-center gap-2 text-[10px] tracking-[0.18em] text-[#91a5a8]"},
                        h.Span(
                            {"class": "h-[7px] w-[7px] rounded-full bg-[#70ffb1] shadow-[0_0_12px_#70ffb1]"}
                        ),
                        h.Span({"class": "max-[760px]:hidden"}, "LIVE GRID"),
                        h.B({"id": "round", "class": "ml-3 text-[11px] text-[#e9fbff]"}, f"ROUND {snapshot['round']}"),
                        h.Span(
                            {"class": "ml-2 text-[9px] text-cyan-300/70 max-[760px]:hidden"},
                            f"ROOM {room_id}",
                        ),
                    ),
                    h.A(
                        {
                            "class": "border border-[rgba(119,206,216,0.16)] px-3 py-2 text-[9px] font-extrabold tracking-[0.16em] text-[#91a5a8] no-underline transition hover:border-cyan-300/40 hover:text-cyan-300",
                            "href": "/",
                        },
                        "LOBBY",
                    ),
                ),
                h.Section(
                    {"class": "relative flex min-h-0 flex-1 overflow-hidden max-[760px]:flex-col"},
                    h.Aside(
                        {
                            "class": "relative z-20 flex h-full w-[220px] shrink-0 flex-col overflow-auto border-2 border-cyan-300/60 bg-[rgba(5,8,10,0.92)] p-[14px] shadow-[0_0_24px_rgba(94,231,255,0.18)] backdrop-blur-md max-[760px]:h-[82px] max-[760px]:max-h-[82px] max-[760px]:w-full max-[760px]:flex-row max-[760px]:items-center max-[760px]:p-2"
                        },
                        h.P(
                            {
                                "class": "mb-2.5 text-[9px] font-extrabold tracking-[0.28em] text-[#71878a] max-[760px]:hidden"
                            },
                            "LIVE RANKINGS",
                        ),
                        h.Div(
                            {
                                "id": "scoreboard",
                                "class": "flex flex-col gap-[7px] max-[760px]:min-w-0 max-[760px]:flex-1 max-[760px]:flex-row max-[760px]:gap-1 max-[760px]:overflow-x-auto",
                            },
                            *HtmlScoreboard(snapshot),
                        ),
                        h.Button(
                            {
                                "id": "reset-button",
                                "class": "mt-3 h-[39px] w-full shrink-0 border border-[rgba(119,206,216,0.16)] bg-white/[0.015] text-[9px] font-extrabold tracking-[0.18em] text-[#789196] transition hover:border-cyan-300/40 hover:text-cyan-300 max-[760px]:mt-0 max-[760px]:h-[30px] max-[760px]:w-[70px]",
                                "type": "button",
                            },
                            data.on("click", at.post("/reset"), prevent=True),
                            "RESET GRID",
                        ),
                    ),
                    h.Div(
                        {"class": "relative min-h-0 min-w-0 flex-1 overflow-hidden bg-[#070a0d]"},
                        svg.Svg(
                            {
                                "id": "arena",
                                "class": "block h-full w-full [image-rendering:pixelated]",
                                "viewBox": HtmlArenaViewBox(snapshot),
                                "preserveAspectRatio": "none",
                                "role": "img",
                                "aria-label": "Laserbikes game grid",
                            },
                            *HtmlArena(snapshot),
                        ),
                        h.Div(
                            {
                                "id": "status",
                                "class": "absolute bottom-3 left-[clamp(18px,3.5vw,54px)] z-10 flex items-center gap-2.5 text-[9px] tracking-[0.16em] text-[#53676a] max-[760px]:hidden",
                            },
                            h.Span(
                                {
                                    "class": "border border-[rgba(119,206,216,0.16)] px-[7px] py-[5px] text-[#83999c]"
                                },
                                "WASD / ARROWS",
                            ),
                            h.Span("TURN"),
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
                        ),
                        h.Div(
                            {
                                "class": "absolute bottom-[17px] left-1/2 z-20 hidden -translate-x-1/2 grid-cols-4 gap-1.5 max-[760px]:grid",
                                "aria-label": "Touch controls",
                            },
                            h.Button(
                                {
                                    "class": "h-12 w-12 border border-cyan-300/20 bg-[rgba(10,17,21,0.96)] text-lg text-cyan-300",
                                    "type": "button",
                                    "aria-label": "Turn left",
                                },
                                data.on("click", left),
                                "←",
                            ),
                            h.Button(
                                {
                                    "class": "h-12 w-12 border border-cyan-300/20 bg-[rgba(10,17,21,0.96)] text-lg text-cyan-300",
                                    "type": "button",
                                    "aria-label": "Turn up",
                                },
                                data.on("click", up),
                                "↑",
                            ),
                            h.Button(
                                {
                                    "class": "h-12 w-12 border border-cyan-300/20 bg-[rgba(10,17,21,0.96)] text-lg text-cyan-300",
                                    "type": "button",
                                    "aria-label": "Turn down",
                                },
                                data.on("click", down),
                                "↓",
                            ),
                            h.Button(
                                {
                                    "class": "h-12 w-12 border border-cyan-300/20 bg-[rgba(10,17,21,0.96)] text-lg text-cyan-300",
                                    "type": "button",
                                    "aria-label": "Turn right",
                                },
                                data.on("click", right),
                                "→",
                            ),
                        ),
                    ),
                ),
            ),
        ),
    )
