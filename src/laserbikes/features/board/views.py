from stario import h
from stario.datastar import ModuleScript
from stario.datastar import at
from stario.datastar import data
from stario.datastar import literal
from stario.markup import svg

from laserbikes.features.board.game import COMPUTER_BIKE_OPTIONS
from laserbikes.features.board.game import TRAIL_LENGTH_OPTIONS

CELL_SIZE = 10
CAMERA_COLS = 80
CAMERA_ROWS = 50
CAMERA_EDGE_MARGIN = CELL_SIZE * 6
CAMERA_BOTTOM_MARGIN = CELL_SIZE * 16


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
    y = max(-CAMERA_EDGE_MARGIN, min(y, rows * CELL_SIZE - height + CAMERA_BOTTOM_MARGIN))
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
    return at.post("/turn", payload=f"{{bike: $bike, room: $room, dir: {literal(direction)}}}")


def keyboard_expression() -> str:
    up = turn_expression("up")
    down = turn_expression("down")
    left = turn_expression("left")
    right = turn_expression("right")
    toggle_trail = at.post("/trail")
    directions = f"(evt.key === 'ArrowUp' || evt.key.toLowerCase() === 'w') ? {up} : (evt.key === 'ArrowDown' || evt.key.toLowerCase() === 's') ? {down} : (evt.key === 'ArrowLeft' || evt.key.toLowerCase() === 'a') ? {left} : (evt.key === 'ArrowRight' || evt.key.toLowerCase() === 'd') ? {right} : null"
    return f"(evt.code === 'Space' && !evt.repeat) ? {toggle_trail} : {directions}"


def _head() -> h.HtmlElement:
    return h.Head(
        h.Title("Laserbikes — Multiplayer Grid Racing"),
        h.Meta({"charset": "utf-8"}),
        h.Meta({"name": "viewport", "content": "width=device-width, initial-scale=1, viewport-fit=cover"}),
        h.Script({"src": "https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"}),
        ModuleScript(),
    )


def render_lobby(rooms: list[dict]) -> h.HtmlElement:
    cpu_options = [
        h.Option(
            {"value": str(count), "selected": count == 2},
            f"{count} CPU bike" if count == 1 else f"{count} CPU bikes",
        )
        for count in COMPUTER_BIKE_OPTIONS
    ]
    trail_options = [
        h.Option(
            {"value": preset, "selected": preset == "long"},
            "Infinite" if limit is None else f"{preset.title()} - {limit} cells",
        )
        for preset, limit in TRAIL_LENGTH_OPTIONS.items()
    ]
    room_cards = []
    for room in rooms:
        trail_limit = TRAIL_LENGTH_OPTIONS[room["trail_length"]]
        trail_label = "Infinite" if trail_limit is None else f"{trail_limit} cells"
        join_label = "ROOM FULL" if room["full"] else "JOIN GAME"
        room_cards.append(
            h.Div(
                {"class": "border border-white/10 bg-[#080d10]/80 p-4 sm:p-5"},
                h.Div(
                    {"class": "mb-4 flex items-start justify-between gap-4"},
                    h.Div(
                        {},
                        h.P({"class": "text-[9px] font-extrabold tracking-[0.24em] text-cyan-300"}, f"ROOM {room['id']}"),
                        h.P(
                            {"class": "mt-2 text-[10px] tracking-wide text-[#91a5a8]"},
                            f"{room['players']} PLAYERS  /  {room['cpu_bikes']} CPU  /  {trail_label.upper()} TRAILS",
                        ),
                    ),
                    h.Span(
                        {
                            "class": "shrink-0 border border-[rgba(112,255,177,0.2)] bg-[rgba(112,255,177,0.05)] px-2 py-1 text-[8px] font-extrabold tracking-[0.16em] text-[#70ffb1]"
                            if not room["full"]
                            else "shrink-0 border border-rose-400/20 bg-rose-400/5 px-2 py-1 text-[8px] font-extrabold tracking-[0.16em] text-rose-300"
                        },
                        "IN PROGRESS" if not room["full"] else "FULL",
                    ),
                ),
                h.Form(
                    {"class": "grid grid-cols-[minmax(0,1fr)_auto] gap-2", "action": "/join", "method": "get"},
                    h.Input({"type": "hidden", "name": "room", "value": room["id"]}),
                    h.Input(
                        {
                            "type": "text",
                            "name": "name",
                            "maxlength": "18",
                            "autocomplete": "nickname",
                            "placeholder": "YOUR CALLSIGN",
                            "required": True,
                            "disabled": room["full"],
                            "class": "h-11 min-w-0 border border-[rgba(135,211,219,0.18)] bg-black/40 px-3 text-xs font-bold tracking-wide text-[#e9fbff] outline-none focus:border-cyan-300 disabled:opacity-50",
                        }
                    ),
                    h.Button(
                        {
                            "type": "submit",
                            "disabled": room["full"],
                            "class": "h-11 border border-cyan-300/30 bg-cyan-300/10 px-4 text-[9px] font-black tracking-[0.16em] text-cyan-200 transition hover:bg-cyan-300 hover:text-[#071013] disabled:cursor-not-allowed disabled:opacity-40",
                        },
                        join_label,
                    ),
                ),
            )
        )

    return h.HtmlDocument(
        _head(),
        h.Body(
            {"class": "min-h-screen bg-[#050709] font-sans text-[#e9fbff] antialiased"},
            h.Main(
                {
                    "class": "relative isolate min-h-screen overflow-hidden bg-[radial-gradient(ellipse_at_50%_15%,rgba(35,147,168,0.2),transparent_34rem),radial-gradient(ellipse_at_85%_85%,rgba(148,48,125,0.08),transparent_30rem),#050709] px-4 py-10 sm:px-6",
                },
                h.Div(
                    {
                        "aria-hidden": "true",
                        "class": "pointer-events-none absolute inset-0 opacity-40 [background-image:linear-gradient(rgba(94,231,255,0.04)_1px,transparent_1px),linear-gradient(90deg,rgba(94,231,255,0.04)_1px,transparent_1px)] [background-size:44px_44px] [mask-image:radial-gradient(ellipse_at_center,#000_10%,transparent_76%)]",
                    }
                ),
                h.Div(
                    {
                        "class": "relative z-10 mx-auto grid w-full max-w-6xl gap-6 lg:grid-cols-[minmax(360px,0.85fr)_minmax(0,1.15fr)]",
                    },
                    h.Section(
                        {"class": "relative border border-[rgba(94,231,255,0.24)] bg-[linear-gradient(150deg,rgba(12,23,28,0.97),rgba(5,9,12,0.98)_62%)] p-6 shadow-[0_28px_90px_rgba(0,0,0,0.62),0_0_65px_rgba(46,189,208,0.08),inset_0_0_45px_rgba(94,231,255,0.025)] backdrop-blur-xl sm:p-9"},
                        h.Div({"aria-hidden": "true", "class": "absolute inset-x-8 top-0 h-px bg-gradient-to-r from-transparent via-cyan-300/80 to-transparent"}),
                        h.Div(
                            {"class": "mb-8 flex items-center gap-3 tracking-[0.13em]"},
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
                            {"class": "mb-3 flex items-center gap-2 text-[9px] font-extrabold tracking-[0.28em] text-cyan-300"},
                            h.Span({"class": "h-[5px] w-[5px] rounded-full bg-cyan-300 shadow-[0_0_10px_#5ee7ff]"}),
                            "MULTIPLAYER GRID RACING",
                        ),
                        h.H1({"class": "mb-8 text-[clamp(29px,6vw,42px)] font-black leading-none tracking-[0.09em] text-[#e9fbff] drop-shadow-[0_0_26px_rgba(94,231,255,0.12)]"}, "CREATE A ROOM"),
                        h.Form(
                            {"class": "flex flex-col gap-2.5", "action": "/play", "method": "get"},
                            h.Label({"for": "callsign", "class": "text-[9px] font-extrabold tracking-[0.24em] text-[#91a5a8]"}, "YOUR CALLSIGN"),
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
                            h.Div(
                                {"class": "mt-3 grid grid-cols-1 gap-4 sm:grid-cols-2"},
                                h.Div(
                                    {"class": "grid content-start gap-2"},
                                    h.Label({"for": "cpu-count", "class": "text-[9px] font-extrabold tracking-[0.2em] text-[#91a5a8]"}, "CPU BIKES"),
                                    h.Select(
                                        {
                                            "id": "cpu-count",
                                            "name": "cpu_count",
                                            "class": "h-12 w-full border border-[rgba(135,211,219,0.2)] bg-[#080d10] px-3 text-xs font-bold tracking-wide text-[#e9fbff] outline-none focus:border-cyan-300 focus:ring-2 focus:ring-cyan-300/20",
                                        },
                                        *cpu_options,
                                    ),
                                ),
                                h.Div(
                                    {"class": "grid content-start gap-2"},
                                    h.Label({"for": "trail-length", "class": "text-[9px] font-extrabold tracking-[0.2em] text-[#91a5a8]"}, "TRAIL LENGTH"),
                                    h.Select(
                                        {
                                            "id": "trail-length",
                                            "name": "trail_length",
                                            "class": "h-12 w-full border border-[rgba(135,211,219,0.2)] bg-[#080d10] px-3 text-xs font-bold tracking-wide text-[#e9fbff] outline-none focus:border-cyan-300 focus:ring-2 focus:ring-cyan-300/20",
                                        },
                                        *trail_options,
                                    ),
                                ),
                            ),
                            h.P({"class": "mb-2 mt-1 text-[10px] leading-5 text-[#71878a]"}, "Your room will appear in the lobby so others can join."),
                            h.Button(
                                {
                                    "class": "h-[52px] w-full border border-cyan-300 bg-cyan-300 text-xs font-black tracking-[0.24em] text-[#071013] shadow-[0_0_28px_rgba(94,231,255,0.22)] transition hover:-translate-y-0.5 hover:bg-cyan-200 hover:shadow-[0_8px_32px_rgba(94,231,255,0.3)] active:translate-y-0 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-cyan-300",
                                    "type": "submit",
                                },
                                "CREATE GAME",
                            ),
                        ),
                    ),
                    h.Section(
                        {"class": "border border-[rgba(119,206,216,0.16)] bg-[rgba(7,12,15,0.88)] p-6 shadow-[0_24px_70px_rgba(0,0,0,0.42)] backdrop-blur-xl sm:p-9"},
                        h.Div(
                            {"class": "mb-6 flex items-end justify-between gap-4 border-b border-white/10 pb-4"},
                            h.Div(
                                {},
                                h.P({"class": "mb-2 text-[9px] font-extrabold tracking-[0.24em] text-[#71878a]"}, "PUBLIC LOBBY"),
                                h.H2({"class": "text-2xl font-black tracking-[0.12em] text-[#e9fbff]"}, "ACTIVE ROOMS"),
                            ),
                            h.Span(
                                {"class": "border border-cyan-300/20 bg-cyan-300/5 px-2.5 py-1.5 text-[9px] font-extrabold tracking-[0.14em] text-cyan-200"},
                                f"{len(rooms)} OPEN",
                            ),
                        ),
                        h.Div(
                            {"class": "max-h-[70vh] space-y-3 overflow-y-auto pr-1"},
                            *(room_cards if room_cards else [
                                h.Div(
                                    {"class": "grid min-h-48 place-items-center border border-dashed border-white/10 px-6 text-center"},
                                    h.Div(
                                        {},
                                        h.P({"class": "mb-2 text-sm font-bold tracking-wide text-[#c5d5d8]"}, "No active rooms yet"),
                                        h.P({"class": "text-xs leading-5 text-[#71878a]"}, "Create a game and it will appear here for others to join."),
                                    ),
                                )
                            ]),
                        ),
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


def render_game(snapshot: dict, bike_id: str, name: str, room_id: str) -> h.HtmlElement:
    up = turn_expression("up")
    down = turn_expression("down")
    left = turn_expression("left")
    right = turn_expression("right")
    bike = next(player for player in snapshot["players"] if player["id"] == bike_id)
    trail_enabled = bike["trail_enabled"]

    return h.HtmlDocument(
        _head(),
        h.Body(
            {"class": "min-h-screen overflow-hidden bg-[#050709] font-sans text-[#e9fbff] antialiased"},
            data.signals({"bike": bike_id, "name": name, "room": room_id, "joined": True}),
            data.on("keydown", keyboard_expression(), document=True, prevent=True),
            data.effect("@get('/live')"),
            h.Main(
                {"class": "relative flex h-dvh min-h-screen flex-col overflow-hidden bg-[#050709]"},
                h.Header(
                    {"class": "relative z-30 flex h-16 shrink-0 items-center justify-between border-b border-[rgba(119,206,216,0.16)] bg-[rgba(5,7,9,0.96)] px-[clamp(18px,3vw,44px)] max-[760px]:h-[58px] max-[760px]:px-3"},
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
                        h.Span({"class": "ml-2 text-[9px] text-cyan-300/70 max-[760px]:hidden"}, f"ROOM {room_id}"),
                    ),
                    h.A(
                        {"class": "border border-[rgba(119,206,216,0.16)] px-3 py-2 text-[9px] font-extrabold tracking-[0.16em] text-[#91a5a8] no-underline transition hover:border-cyan-300/40 hover:text-cyan-300", "href": "/"},
                        "LOBBY",
                    ),
                ),
                h.Section(
                    {"class": "relative flex min-h-0 flex-1 overflow-hidden max-[760px]:flex-col"},
                    h.Aside(
                        {
                            "class": "relative z-20 flex h-full w-[220px] shrink-0 flex-col overflow-auto border-2 border-cyan-300/60 bg-[rgba(5,8,10,0.92)] p-[14px] shadow-[0_0_24px_rgba(94,231,255,0.18)] backdrop-blur-md max-[760px]:h-[82px] max-[760px]:max-h-[82px] max-[760px]:w-full max-[760px]:flex-row max-[760px]:items-center max-[760px]:p-2",
                        },
                        h.P({"class": "mb-2.5 text-[9px] font-extrabold tracking-[0.28em] text-[#71878a] max-[760px]:hidden"}, "LIVE RANKINGS"),
                        h.Div(
                            {"id": "scoreboard", "class": "flex flex-col gap-[7px] max-[760px]:min-w-0 max-[760px]:flex-1 max-[760px]:flex-row max-[760px]:gap-1 max-[760px]:overflow-x-auto"},
                            *render_scoreboard(snapshot),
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
