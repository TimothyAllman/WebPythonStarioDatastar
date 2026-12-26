from stario import h
from stario.datastar import ModuleScript
from stario.datastar import at
from stario.datastar import data
from stario.datastar import literal
from stario.markup import svg

CELL_SIZE = 10
CAMERA_COLS = 80
CAMERA_ROWS = 50
CAMERA_EDGE_MARGIN = CELL_SIZE * 6


def render_scoreboard(snapshot: dict) -> list:
    rows = []
    for index, player in enumerate(snapshot["players"], start=1):
        classes = "grid min-h-[46px] grid-cols-[25px_8px_1fr_auto] items-center gap-[7px] border border-transparent px-2 py-[7px] text-[11px] text-[#91a2a5]"
        if player["id"] == snapshot["you"]:
            classes += " border-[rgba(94,231,255,0.23)] bg-[rgba(94,231,255,0.055)] text-[#e9fbff]"
        if not player["alive"]:
            classes += " opacity-40"
        rows.append(
            h.Div(
                {"class": classes},
                h.Span({"class": "text-[9px] text-[#53666a]"}, str(index).zfill(2)),
                h.Span({"class": "h-[7px] w-[7px] rounded-full shadow-[0_0_8px_var(--rider)]", "style": f"--rider:{player['color']};background:var(--rider)"}),
                h.Span({"class": "overflow-hidden text-ellipsis whitespace-nowrap tracking-[0.06em]"}, player["name"]),
                h.Strong({"class": "text-xs text-[#e9fbff]"}, str(player["score"])),
            )
        )
    return rows


def arena_view_box(snapshot: dict) -> str:
    cols = snapshot["cols"]
    rows = snapshot["rows"]
    width = min(cols, CAMERA_COLS) * CELL_SIZE
    height = min(rows, CAMERA_ROWS) * CELL_SIZE
    player = next(
        (player for player in snapshot["players"] if player["id"] == snapshot["you"]),
        None,
    )
    x = y = 0
    if player is not None:
        x = player["x"] * CELL_SIZE + CELL_SIZE / 2 - width / 2
        y = player["y"] * CELL_SIZE + CELL_SIZE / 2 - height / 2
    x = max(-CAMERA_EDGE_MARGIN, min(x, cols * CELL_SIZE - width + CAMERA_EDGE_MARGIN))
    y = max(-CAMERA_EDGE_MARGIN, min(y, rows * CELL_SIZE - height + CAMERA_EDGE_MARGIN))
    return f"{x:g} {y:g} {width} {height}"


def render_arena(snapshot: dict) -> list:
    cols = snapshot["cols"]
    rows = snapshot["rows"]
    colors = {player["id"]: player["color"] for player in snapshot["players"]}

    children = [
        svg.Defs(
            svg.Pattern(
                {"id": "grid", "width": "10", "height": "10", "patternUnits": "userSpaceOnUse"},
                svg.Path({"d": "M 10 0 L 0 0 0 10", "fill": "none", "stroke": "rgba(112,222,232,.14)", "stroke-width": "1"}),
            ),
            svg.Filter(
                {"id": "trail-glow", "x": "-100%", "y": "-100%", "width": "300%", "height": "300%"},
                svg.FeGaussianBlur({"stdDeviation": "1.5", "result": "blur"}),
            ),
            svg.Filter(
                {"id": "bike-glow", "x": "-100%", "y": "-100%", "width": "300%", "height": "300%"},
                svg.FeGaussianBlur({"stdDeviation": "2.5", "result": "blur"}),
                svg.FeMerge(svg.FeMergeNode({"in": "blur"}), svg.FeMergeNode({"in": "SourceGraphic"})),
            ),
        ),
        svg.Rect({"width": str(cols * 10), "height": str(rows * 10), "fill": "#070a0d"}),
        svg.Rect({"width": str(cols * 10), "height": str(rows * 10), "fill": "url(#grid)"}),
    ]

    for trail in snapshot["trails"]:
        children.append(
            svg.Rect(
                {
                    "x": str(trail["x"] * 10 + 1),
                    "y": str(trail["y"] * 10 + 1),
                    "width": "8",
                    "height": "8",
                    "fill": colors.get(trail["owner"], "#ffffff"),
                    "filter": "url(#trail-glow)",
                }
            )
        )

    for bike in snapshot["players"]:
        if not bike["alive"]:
            continue
        cx = bike["x"] * 10 + 5
        cy = bike["y"] * 10 + 5
        children.append(
            svg.G(
                {"filter": "url(#bike-glow)"},
                svg.Rect({"x": str(cx - 5), "y": str(cy - 5), "width": "10", "height": "10", "fill": bike["color"]}),
                svg.Circle({"cx": str(cx), "cy": str(cy), "r": "2", "fill": "#ffffff"}),
            )
        )

    children.append(
        svg.Rect(
            {
                "x": "1",
                "y": "1",
                "width": str(cols * CELL_SIZE - 2),
                "height": str(rows * CELL_SIZE - 2),
                "fill": "none",
                "stroke": "#ff405a",
                "stroke-width": "4",
                "filter": "url(#bike-glow)",
            }
        )
    )

    return children


def turn_expression(direction: str) -> str:
    return at.post("/turn", payload=f"{{bike: $bike, dir: {literal(direction)}}}")


def keyboard_expression() -> str:
    up = turn_expression("up")
    down = turn_expression("down")
    left = turn_expression("left")
    right = turn_expression("right")
    return f"(evt.key === 'ArrowUp' || evt.key.toLowerCase() === 'w') ? {up} : (evt.key === 'ArrowDown' || evt.key.toLowerCase() === 's') ? {down} : (evt.key === 'ArrowLeft' || evt.key.toLowerCase() === 'a') ? {left} : (evt.key === 'ArrowRight' || evt.key.toLowerCase() === 'd') ? {right} : null"


def _head() -> h.HtmlElement:
    return h.Head(
        h.Title("Laserbikes — Multiplayer Grid Racing"),
        h.Meta({"charset": "utf-8"}),
        h.Meta({"name": "viewport", "content": "width=device-width, initial-scale=1, viewport-fit=cover"}),
        h.Script({"src": "https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"}),
        ModuleScript(),
    )


def render_lobby() -> h.HtmlElement:
    return h.HtmlDocument(
        _head(),
        h.Body(
            {"class": "min-h-screen bg-[#050709] font-sans text-[#e9fbff] antialiased"},
            h.Main(
                {
                    "class": "relative isolate grid min-h-screen place-items-center overflow-hidden bg-[radial-gradient(ellipse_at_50%_15%,rgba(35,147,168,0.2),transparent_34rem),radial-gradient(ellipse_at_85%_85%,rgba(148,48,125,0.08),transparent_30rem),#050709] px-4 py-8",
                },
                h.Div(
                    {
                        "aria-hidden": "true",
                        "class": "pointer-events-none absolute inset-0 opacity-40 [background-image:linear-gradient(rgba(94,231,255,0.04)_1px,transparent_1px),linear-gradient(90deg,rgba(94,231,255,0.04)_1px,transparent_1px)] [background-size:44px_44px] [mask-image:radial-gradient(ellipse_at_center,#000_10%,transparent_76%)]",
                    }
                ),
                h.Div(
                    {
                        "class": "relative z-10 w-full max-w-[420px] border border-[rgba(94,231,255,0.24)] bg-[linear-gradient(150deg,rgba(12,23,28,0.97),rgba(5,9,12,0.98)_62%)] p-8 text-center shadow-[0_28px_90px_rgba(0,0,0,0.62),0_0_65px_rgba(46,189,208,0.08),inset_0_0_45px_rgba(94,231,255,0.025)] backdrop-blur-xl sm:p-12",
                    },
                    h.Div({"aria-hidden": "true", "class": "absolute inset-x-8 top-0 h-px bg-gradient-to-r from-transparent via-cyan-300/80 to-transparent"}),
                    h.Div(
                        {"class": "mb-10 flex items-center justify-center gap-3 tracking-[0.13em]"},
                        h.Span(
                            {"class": "grid h-12 w-12 place-items-center border border-cyan-300/40 bg-cyan-300/5 text-[26px] text-cyan-300 drop-shadow-[0_0_10px_#5ee7ff]"},
                            "◈",
                        ),
                        h.Div(
                            {"class": "flex flex-col leading-[0.9]"},
                            h.Strong({"class": "text-[19px]"}, "LASER"),
                            h.Span({"class": "mt-[7px] text-[10px] tracking-[0.42em] text-[#899ba0]"}, "BIKES"),
                        ),
                    ),
                    h.P(
                        {"class": "mb-3 flex items-center justify-center gap-2 text-[9px] font-extrabold tracking-[0.28em] text-cyan-300"},
                        h.Span({"class": "h-[5px] w-[5px] rounded-full bg-cyan-300 shadow-[0_0_10px_#5ee7ff]"}),
                        "MULTIPLAYER GRID RACING",
                    ),
                    h.H1({"class": "mb-8 text-[clamp(29px,6vw,42px)] font-black leading-none tracking-[0.09em] text-[#e9fbff] drop-shadow-[0_0_26px_rgba(94,231,255,0.12)]"}, "ENTER THE GRID"),
                    h.Form(
                        {"class": "flex flex-col gap-2.5 text-left", "action": "/play", "method": "get"},
                        h.Label({"for": "callsign", "class": "text-[9px] font-extrabold tracking-[0.24em] text-[#91a5a8]"}, "CALLSIGN"),
                        h.Input(
                            {
                                "id": "callsign",
                                "name": "name",
                                "type": "text",
                                "maxlength": "18",
                                "autocomplete": "nickname",
                                "placeholder": "YOUR NAME",
                                "required": True,
                                "class": "h-[54px] w-full border border-[rgba(135,211,219,0.2)] bg-[rgba(3,8,11,0.86)] px-4 text-[13px] font-extrabold tracking-[0.16em] text-[#e9fbff] outline-none transition focus:border-cyan-300 focus:bg-[#071014] focus:ring-2 focus:ring-cyan-300/20 placeholder:text-[#53676a]",
                            }
                        ),
                        h.Button(
                            {
                                "class": "mt-2 h-[52px] w-full border border-cyan-300 bg-cyan-300 text-xs font-black tracking-[0.24em] text-[#071013] shadow-[0_0_28px_rgba(94,231,255,0.22)] transition hover:-translate-y-0.5 hover:bg-cyan-200 hover:shadow-[0_8px_32px_rgba(94,231,255,0.3)] active:translate-y-0 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-cyan-300",
                                "type": "submit",
                            },
                            "PLAY",
                        ),
                    ),
                    h.P(
                        {"class": "mt-6 border-t border-[rgba(119,206,216,0.12)] pt-4 text-[9px] tracking-[0.19em] text-[#71878a]"},
                        "WASD OR ARROW KEYS TO TURN",
                    ),
                ),
            )
        ),
    )


def render_game_over() -> h.HtmlElement:
    return h.HtmlDocument(
        _head(),
        h.Body(
            {"class": "min-h-screen bg-[#050709] font-sans text-[#e9fbff] antialiased"},
            h.Main(
                {
                    "class": "relative isolate grid min-h-screen place-items-center overflow-hidden bg-[radial-gradient(ellipse_at_50%_18%,rgba(176,44,60,0.22),transparent_34rem),radial-gradient(ellipse_at_15%_85%,rgba(35,110,125,0.08),transparent_28rem),#050709] px-4 py-8",
                },
                h.Div(
                    {
                        "aria-hidden": "true",
                        "class": "pointer-events-none absolute inset-0 opacity-40 [background-image:linear-gradient(rgba(255,107,122,0.04)_1px,transparent_1px),linear-gradient(90deg,rgba(255,107,122,0.04)_1px,transparent_1px)] [background-size:44px_44px] [mask-image:radial-gradient(ellipse_at_center,#000_10%,transparent_76%)]",
                    }
                ),
                h.Div(
                    {
                        "class": "relative z-10 w-full max-w-[420px] border border-[rgba(255,107,122,0.28)] bg-[linear-gradient(150deg,rgba(25,13,17,0.97),rgba(8,7,10,0.98)_62%)] p-8 text-center shadow-[0_28px_90px_rgba(0,0,0,0.64),0_0_70px_rgba(255,70,90,0.1),inset_0_0_45px_rgba(255,107,122,0.025)] backdrop-blur-xl sm:p-12",
                    },
                    h.Div({"aria-hidden": "true", "class": "absolute inset-x-8 top-0 h-px bg-gradient-to-r from-transparent via-rose-400/80 to-transparent"}),
                    h.Div(
                        {"class": "mb-10 flex items-center justify-center gap-3 tracking-[0.13em]"},
                        h.Span(
                            {"class": "grid h-12 w-12 place-items-center border border-rose-400/40 bg-rose-400/5 text-[26px] text-rose-400 drop-shadow-[0_0_10px_#ff6b7a]"},
                            "◈",
                        ),
                        h.Div(
                            {"class": "flex flex-col leading-[0.9]"},
                            h.Strong({"class": "text-[19px]"}, "LASER"),
                            h.Span({"class": "mt-[7px] text-[10px] tracking-[0.42em] text-[#899ba0]"}, "BIKES"),
                        ),
                    ),
                    h.P(
                        {"class": "mb-3 flex items-center justify-center gap-2 text-[9px] font-extrabold tracking-[0.28em] text-rose-400"},
                        h.Span({"class": "h-[5px] w-[5px] rounded-full bg-rose-400 shadow-[0_0_10px_#ff6b7a]"}),
                        "SIGNAL LOST",
                    ),
                    h.H1({"class": "mb-4 text-[clamp(34px,7vw,50px)] font-black leading-none tracking-[0.12em] text-[#e9fbff] drop-shadow-[0_0_30px_rgba(255,107,122,0.2)]"}, "GAME OVER"),
                    h.P({"class": "mb-7 text-[13px] leading-7 text-[#a7b6b9]"}, "The grid took you out. Ready for another run?"),
                    h.A(
                        {
                            "class": "flex h-[52px] w-full items-center justify-center border border-rose-400 bg-rose-400 text-xs font-black tracking-[0.24em] text-[#16090b] shadow-[0_0_28px_rgba(255,107,122,0.22)] transition hover:-translate-y-0.5 hover:bg-rose-300 hover:shadow-[0_8px_32px_rgba(255,107,122,0.3)] active:translate-y-0 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-rose-300",
                            "href": "/",
                        },
                        "BACK TO LOBBY",
                    ),
                ),
            )
        ),
    )


def render_game(snapshot: dict, bike_id: str, name: str) -> h.HtmlElement:
    up = turn_expression("up")
    down = turn_expression("down")
    left = turn_expression("left")
    right = turn_expression("right")

    return h.HtmlDocument(
        _head(),
        h.Body(
            {"class": "min-h-screen overflow-hidden bg-[#050709] font-sans text-[#e9fbff] antialiased"},
            data.signals({"bike": bike_id, "name": name, "joined": True}),
            data.on("keydown", keyboard_expression(), document=True, prevent=True),
            data.effect("@get('/live')"),
            h.Main(
                {"class": "relative h-dvh min-h-screen overflow-hidden bg-[#050709]"},
                h.Header(
                    {"class": "absolute inset-x-0 top-0 z-30 flex h-16 items-center justify-between bg-gradient-to-b from-black/80 to-transparent px-[clamp(18px,3vw,44px)] max-[760px]:h-[58px] max-[760px]:px-3"},
                    h.Div(
                        {"class": "flex items-center gap-[11px] tracking-[0.13em]"},
                        h.Span({"class": "text-[26px] text-cyan-300 drop-shadow-[0_0_10px_#5ee7ff]"}, "◈"),
                        h.Div(
                            {"class": "flex flex-col leading-[0.9]"},
                            h.Strong({"class": "text-[19px]"}, "LASER"),
                            h.Span({"class": "mt-[7px] text-[10px] tracking-[0.42em] text-[#899ba0]"}, "BIKES"),
                        ),
                    ),
                    h.Div(
                        {"class": "flex items-center gap-2 text-[10px] tracking-[0.18em] text-[#91a5a8]"},
                        h.Span({"class": "h-[7px] w-[7px] rounded-full bg-[#70ffb1] shadow-[0_0_12px_#70ffb1]"}),
                        h.Span({"class": "max-[760px]:hidden"}, "LIVE GRID"),
                        h.B({"id": "round", "class": "ml-3 text-[11px] text-[#e9fbff]"}, f"ROUND {snapshot['round']}"),
                    ),
                    h.A(
                        {"class": "border border-[rgba(119,206,216,0.16)] px-3 py-2 text-[9px] font-extrabold tracking-[0.16em] text-[#91a5a8] no-underline transition hover:border-cyan-300/40 hover:text-cyan-300", "href": "/"},
                        "LOBBY",
                    ),
                ),
                h.Section(
                    {"class": "absolute inset-0"},
                    h.Aside(
                        {
                            "class": "absolute left-[clamp(12px,2vw,28px)] top-[82px] z-20 flex max-h-[calc(100%-104px)] w-[220px] flex-col overflow-auto border border-[rgba(119,206,216,0.16)] bg-[rgba(5,8,10,0.76)] p-[14px] backdrop-blur-md max-[760px]:left-2.5 max-[760px]:top-16 max-[760px]:h-[82px] max-[760px]:max-h-[82px] max-[760px]:w-[calc(100%-20px)] max-[760px]:flex-row max-[760px]:items-center max-[760px]:p-2",
                        },
                        h.P({"class": "mb-2.5 text-[9px] font-extrabold tracking-[0.28em] text-[#71878a] max-[760px]:hidden"}, "LIVE RANKINGS"),
                        h.Div(
                            {"id": "scoreboard", "class": "flex flex-col gap-[7px] max-[760px]:flex-row max-[760px]:gap-1 max-[760px]:overflow-x-auto max-[760px]:pr-20"},
                            *render_scoreboard(snapshot),
                        ),
                        h.Button(
                            {
                                "id": "reset-button",
                                "class": "mt-3 h-[39px] w-full border border-[rgba(119,206,216,0.16)] bg-white/[0.015] text-[9px] font-extrabold tracking-[0.18em] text-[#789196] transition hover:border-cyan-300/40 hover:text-cyan-300 max-[760px]:absolute max-[760px]:right-2 max-[760px]:top-2 max-[760px]:mt-0 max-[760px]:h-[30px] max-[760px]:w-[70px]",
                                "type": "button",
                            },
                            data.on("click", at.post("/reset"), prevent=True),
                            "RESET GRID",
                        ),
                    ),
                    h.Div(
                        {"class": "absolute inset-0 overflow-hidden bg-[#070a0d]"},
                        svg.Svg(
                            {
                                "id": "arena",
                                "class": "block h-full w-full [image-rendering:pixelated]",
                                "viewBox": arena_view_box(snapshot),
                                "preserveAspectRatio": "none",
                                "role": "img",
                                "aria-label": "Laserbikes game grid",
                            },
                            *render_arena(snapshot),
                        ),
                        h.Div(
                            {"id": "status", "class": "absolute bottom-3 left-[clamp(18px,3.5vw,54px)] z-10 flex items-center gap-2.5 text-[9px] tracking-[0.16em] text-[#53676a] max-[760px]:hidden"},
                            h.Span({"class": "border border-[rgba(119,206,216,0.16)] px-[7px] py-[5px] text-[#83999c]"}, "WASD / ARROWS"),
                            h.Span("TURN"),
                        ),
                        h.Div(
                            {"class": "absolute bottom-[17px] left-1/2 z-20 hidden -translate-x-1/2 grid-cols-4 gap-1.5 max-[760px]:grid", "aria-label": "Touch controls"},
                            h.Button({"class": "h-12 w-12 border border-cyan-300/20 bg-[rgba(10,17,21,0.96)] text-lg text-cyan-300", "type": "button", "aria-label": "Turn left"}, data.on("click", left), "←"),
                            h.Button({"class": "h-12 w-12 border border-cyan-300/20 bg-[rgba(10,17,21,0.96)] text-lg text-cyan-300", "type": "button", "aria-label": "Turn up"}, data.on("click", up), "↑"),
                            h.Button({"class": "h-12 w-12 border border-cyan-300/20 bg-[rgba(10,17,21,0.96)] text-lg text-cyan-300", "type": "button", "aria-label": "Turn down"}, data.on("click", down), "↓"),
                            h.Button({"class": "h-12 w-12 border border-cyan-300/20 bg-[rgba(10,17,21,0.96)] text-lg text-cyan-300", "type": "button", "aria-label": "Turn right"}, data.on("click", right), "→"),
                        ),
                    ),
                ),
            ),
        ),
    )
