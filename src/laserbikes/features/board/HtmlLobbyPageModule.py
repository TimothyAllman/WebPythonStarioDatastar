from stario import h
from stario.markup.types import HtmlElement

from laserbikes.features.board.game import COMPUTER_BIKE_OPTIONS
from laserbikes.features.board.game import GRID_SIZE_OPTIONS
from laserbikes.features.board.game import TRAIL_LENGTH_OPTIONS
from laserbikes.features.board.HtmlHeadModule import HtmlHead
from laserbikes.features.board.HtmlLogoModule import HtmlLogo


def HtmlLobbyPage(rooms: list[dict]) -> HtmlElement:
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
    grid_size_options = [
        h.Option(
            {
                "value": preset,
                "selected": preset == "large",
            },
            f"{preset.replace('-', ' ').title()} - {cols} × {rows}",
        )
        for preset, (cols, rows) in GRID_SIZE_OPTIONS.items()
    ]
    room_cards = []
    for room in rooms:
        trail_limit = TRAIL_LENGTH_OPTIONS[room["trail_length"]]
        trail_label = "Infinite" if trail_limit is None else f"{trail_limit} cells"
        grid_size_label = room["grid_size"].replace("-", " ").upper()
        join_label = "ROOM FULL" if room["full"] else "JOIN GAME"
        room_cards.append(
            h.Div(
                {"class": "border border-white/10 bg-[#080d10]/80 p-4 sm:p-5"},
                h.Div(
                    {"class": "mb-4 flex items-start justify-between gap-4"},
                    h.Div(
                        {},
                        h.P(
                            {"class": "text-[9px] font-extrabold tracking-[0.24em] text-cyan-300"},
                            f"ROOM {room['id']}",
                        ),
                        h.P(
                            {"class": "mt-2 text-[10px] tracking-wide text-[#91a5a8]"},
                            f"{room['players']} PLAYERS  /  {room['cpu_bikes']} CPU  /  {grid_size_label} {room['cols']}×{room['rows']}  /  {trail_label.upper()} TRAILS",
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
        HtmlHead(),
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
                        h.Div(
                            {
                                "aria-hidden": "true",
                                "class": "absolute inset-x-8 top-0 h-px bg-gradient-to-r from-transparent via-cyan-300/80 to-transparent",
                            }
                        ),
                        h.Div(
                            {"class": "mb-8 flex items-center gap-3 tracking-[0.13em]"},
                            h.Span(
                                {
                                    "class": "grid h-12 w-12 place-items-center border border-cyan-300/40 bg-cyan-300/5 text-[26px] text-cyan-300 drop-shadow-[0_0_10px_#5ee7ff]"
                                },
                                HtmlLogo(),
                            ),
                            h.Div(
                                {"class": "flex flex-col leading-[0.9]"},
                                h.Strong({"class": "text-[19px]"}, "LASER"),
                                h.Span(
                                    {"class": "mt-[7px] text-[10px] tracking-[0.42em] text-[#899ba0]"},
                                    "BIKES",
                                ),
                            ),
                        ),
                        h.P(
                            {"class": "mb-3 flex items-center gap-2 text-[9px] font-extrabold tracking-[0.28em] text-cyan-300"},
                            h.Span(
                                {"class": "h-[5px] w-[5px] rounded-full bg-cyan-300 shadow-[0_0_10px_#5ee7ff]"}
                            ),
                            "MULTIPLAYER GRID RACING",
                        ),
                        h.H1(
                            {
                                "class": "mb-8 text-[clamp(29px,6vw,42px)] font-black leading-none tracking-[0.09em] text-[#e9fbff] drop-shadow-[0_0_26px_rgba(94,231,255,0.12)]"
                            },
                            "CREATE A ROOM",
                        ),
                        h.Form(
                            {"class": "flex flex-col gap-2.5", "action": "/play", "method": "get"},
                            h.Label(
                                {"for": "callsign", "class": "text-[9px] font-extrabold tracking-[0.24em] text-[#91a5a8]"},
                                "YOUR CALLSIGN",
                            ),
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
                                    h.Label(
                                        {"for": "cpu-count", "class": "text-[9px] font-extrabold tracking-[0.2em] text-[#91a5a8]"},
                                        "CPU BIKES",
                                    ),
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
                                    h.Label(
                                        {"for": "trail-length", "class": "text-[9px] font-extrabold tracking-[0.2em] text-[#91a5a8]"},
                                        "TRAIL LENGTH",
                                    ),
                                    h.Select(
                                        {
                                            "id": "trail-length",
                                            "name": "trail_length",
                                            "class": "h-12 w-full border border-[rgba(135,211,219,0.2)] bg-[#080d10] px-3 text-xs font-bold tracking-wide text-[#e9fbff] outline-none focus:border-cyan-300 focus:ring-2 focus:ring-cyan-300/20",
                                        },
                                        *trail_options,
                                    ),
                                ),
                                h.Div(
                                    {"class": "grid content-start gap-2 sm:col-span-2"},
                                    h.Label(
                                        {"for": "grid-size", "class": "text-[9px] font-extrabold tracking-[0.2em] text-[#91a5a8]"},
                                        "GRID SIZE",
                                    ),
                                    h.Select(
                                        {
                                            "id": "grid-size",
                                            "name": "grid_size",
                                            "class": "h-12 w-full border border-[rgba(135,211,219,0.2)] bg-[#080d10] px-3 text-xs font-bold tracking-wide text-[#e9fbff] outline-none focus:border-cyan-300 focus:ring-2 focus:ring-cyan-300/20",
                                        },
                                        *grid_size_options,
                                    ),
                                ),
                            ),
                            h.P(
                                {"class": "mb-2 mt-1 text-[10px] leading-5 text-[#71878a]"},
                                "Your room will appear in the lobby so others can join.",
                            ),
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
                                h.P(
                                    {"class": "mb-2 text-[9px] font-extrabold tracking-[0.24em] text-[#71878a]"},
                                    "PUBLIC LOBBY",
                                ),
                                h.H2(
                                    {"class": "text-2xl font-black tracking-[0.12em] text-[#e9fbff]"},
                                    "ACTIVE ROOMS",
                                ),
                            ),
                            h.Span(
                                {
                                    "class": "border border-cyan-300/20 bg-cyan-300/5 px-2.5 py-1.5 text-[9px] font-extrabold tracking-[0.14em] text-cyan-200"
                                },
                                f"{len(rooms)} OPEN",
                            ),
                        ),
                        h.Div(
                            {"class": "max-h-[70vh] space-y-3 overflow-y-auto pr-1"},
                            *(
                                room_cards
                                if room_cards
                                else [
                                    h.Div(
                                        {
                                            "class": "grid min-h-48 place-items-center border border-dashed border-white/10 px-6 text-center"
                                        },
                                        h.Div(
                                            {},
                                            h.P(
                                                {
                                                    "class": "mb-2 text-sm font-bold tracking-wide text-[#c5d5d8]"
                                                },
                                                "No active rooms yet",
                                            ),
                                            h.P(
                                                {"class": "text-xs leading-5 text-[#71878a]"},
                                                "Create a game and it will appear here for others to join.",
                                            ),
                                        ),
                                    )
                                ]
                            ),
                        ),
                    ),
                ),
            ),
        ),
    )
