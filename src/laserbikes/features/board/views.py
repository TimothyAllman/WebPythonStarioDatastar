from stario import h
from stario.datastar import ModuleScript
from stario.datastar import at
from stario.datastar import data
from stario.datastar import debug_inspector
from stario.markup import svg


def render_scoreboard(snapshot: dict) -> list:
    rows = []
    for index, player in enumerate(snapshot["players"], start=1):
        classes = "rider"
        if player["id"] == snapshot["you"]:
            classes += " is-you"
        if not player["alive"]:
            classes += " is-crashed"
        rows.append(
            h.Div(
                {"class": classes},
                h.Span({"class": "rank"}, str(index).zfill(2)),
                h.Span({"class": "rider-dot", "style": f"--rider:{player['color']}"}),
                h.Span({"class": "rider-name"}, player["name"]),
                h.Strong(str(player["score"])),
            )
        )
    return rows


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

    return children


def keyboard_expression() -> str:
    up = at.post("/turn", payload={"bike": "$bike", "dir": "up"})
    down = at.post("/turn", payload={"bike": "$bike", "dir": "down"})
    left = at.post("/turn", payload={"bike": "$bike", "dir": "left"})
    right = at.post("/turn", payload={"bike": "$bike", "dir": "right"})
    return f"(evt.key === 'ArrowUp' || evt.key.toLowerCase() === 'w') ? {up} : (evt.key === 'ArrowDown' || evt.key.toLowerCase() === 's') ? {down} : (evt.key === 'ArrowLeft' || evt.key.toLowerCase() === 'a') ? {left} : (evt.key === 'ArrowRight' || evt.key.toLowerCase() === 'd') ? {right} : null"


def render(snapshot: dict) -> h.HtmlElement:
    join = at.post("/join", payload={"bike": "$bike", "name": "$name"})

    return h.HtmlDocument(
        h.Head(
            h.Title("Laserbikes — Multiplayer Grid Racing"),
            h.Meta({"charset": "utf-8"}),
            h.Meta({"name": "viewport", "content": "width=device-width, initial-scale=1, viewport-fit=cover"}),
            h.Link({"rel": "stylesheet", "href": "/static/css/style.css"}),
            h.Script({"src": "https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"}),
            ModuleScript(),
        ),
        h.Body(
            data.signals({"bike": "", "name": "ROOKIE", "joined": False}),
            data.init("$bike = crypto.randomUUID().replaceAll('-', '')"),
            data.on("keydown", keyboard_expression(), document=True, prevent=True),
            data.effect("$joined ? @get('/live') : null"),
            debug_inspector(),
            h.Main(
                {"class": "game-shell"},
                h.Header(
                    {"class": "topbar"},
                    h.Div({"class": "brand"}, h.Span({"class": "brand-mark"}, "◈"), h.Div(h.Strong("LASER"), h.Span("BIKES"))),
                    h.Div({"class": "round-status"}, h.Span({"class": "live-dot"}), h.Span("LIVE GRID"), h.B({"id": "round"}, f"ROUND {snapshot['round']}")),
                ),
                h.Section(
                    {"class": "arena-layout"},
                    h.Aside(
                        {"class": "score-panel"},
                        h.P({"class": "eyebrow"}, "LIVE RANKINGS"),
                        h.Div({"id": "scoreboard", "class": "scoreboard"}, *render_scoreboard(snapshot)),
                        h.Button(
                            {"id": "reset-button", "class": "reset-button", "type": "button"},
                            data.on("click", at.post("/reset"), prevent=True),
                            "RESET GRID",
                        ),
                    ),
                    h.Div(
                        {"class": "arena-wrap"},
                        svg.Svg(
                            {"id": "arena", "viewBox": f"0 0 {snapshot['cols'] * 10} {snapshot['rows'] * 10}", "role": "img", "aria-label": "Laserbikes game grid"},
                            *render_arena(snapshot),
                        ),
                        h.Div(
                            {"id": "join-overlay", "class": "join-overlay"},
                            data.class_("hidden", "$joined"),
                            h.Div(
                                {"class": "join-card"},
                                h.P({"class": "eyebrow"}, "SIGNAL DETECTED"),
                                h.H1("ENTER THE GRID"),
                                h.Input({"id": "callsign", "type": "text", "maxlength": "18", "placeholder": "CALLSIGN", "autocomplete": "off"}, data.bind("name")),
                                h.Button(
                                    {"id": "join-button", "class": "join-button", "type": "button"},
                                    data.on("click", join, "$joined = true", prevent=True),
                                    "JACK IN",
                                ),
                            ),
                        ),
                        h.Div({"id": "status", "class": "status"}, h.Span({"class": "status-key"}, "WASD / ARROWS"), h.Span("TURN")),
                        h.Div(
                            {"class": "touch-controls", "aria-label": "Touch controls"},
                            h.Button({"type": "button", "aria-label": "Turn left"}, data.on("click", left), "←"),
                            h.Button({"type": "button", "aria-label": "Turn up"}, data.on("click", up), "↑"),
                            h.Button({"type": "button", "aria-label": "Turn down"}, data.on("click", down), "↓"),
                            h.Button({"type": "button", "aria-label": "Turn right"}, data.on("click", right), "→"),
                        ),
                    ),
                ),
            ),
        ),
    )
