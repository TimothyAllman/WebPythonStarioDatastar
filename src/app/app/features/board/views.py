from stario import h


def render() -> h.HtmlElement:
    return h.HtmlDocument(
        h.Head(
            h.Title("Laserbikes — Multiplayer Grid Racing"),
            h.Meta({"charset": "utf-8"}),
            h.Meta({"name": "viewport", "content": "width=device-width, initial-scale=1, viewport-fit=cover"}),
            h.Link({"rel": "stylesheet", "href": "/static/css/style.css"}),
            h.Script({"src": "/static/js/laserbikes.js", "defer": True}),
        ),
        h.Body(
            h.Main(
                {"class": "game-shell"},
                h.Header(
                    {"class": "topbar"},
                    h.Div(
                        {"class": "brand"},
                        h.Span({"class": "brand-mark"}, "◈"),
                        h.Div(h.Strong("LASER"), h.Span("BIKES")),
                    ),
                    h.Div(
                        {"class": "round-status"},
                        h.Span({"class": "live-dot"}),
                        h.Span("LIVE GRID"),
                        h.B({"id": "round"}, "ROUND 1"),
                    ),
                ),
                h.Section(
                    {"class": "arena-layout"},
                    h.Aside(
                        {"class": "score-panel"},
                        h.P({"class": "eyebrow"}, "LIVE RANKINGS"),
                        h.Div({"id": "scoreboard", "class": "scoreboard"}),
                        h.Button(
                            {"id": "reset-button", "class": "reset-button", "type": "button"},
                            "RESET GRID",
                        ),
                    ),
                    h.Div(
                        {"class": "arena-wrap"},
                        h.Canvas({"id": "game", "width": "960", "height": "600", "aria-label": "Laserbikes game grid"}),
                        h.Div(
                            {"id": "join-overlay", "class": "join-overlay"},
                            h.Div(
                                {"class": "join-card"},
                                h.P({"class": "eyebrow"}, "SIGNAL DETECTED"),
                                h.H1("ENTER THE GRID"),
                                h.Input({"id": "callsign", "type": "text", "maxlength": "18", "placeholder": "CALLSIGN", "autocomplete": "off"}),
                                h.Button({"id": "join-button", "class": "join-button", "type": "button"}, "JACK IN"),
                            ),
                        ),
                        h.Div(
                            {"id": "status", "class": "status"},
                            h.Span({"class": "status-key"}, "WASD / ARROWS"),
                            h.Span("TURN"),
                        ),
                        h.Div(
                            {"class": "touch-controls", "aria-label": "Touch controls"},
                            h.Button({"type": "button", "data-direction": "left", "aria-label": "Turn left"}, "←"),
                            h.Button({"type": "button", "data-direction": "up", "aria-label": "Turn up"}, "↑"),
                            h.Button({"type": "button", "data-direction": "down", "aria-label": "Turn down"}, "↓"),
                            h.Button({"type": "button", "data-direction": "right", "aria-label": "Turn right"}, "→"),
                        ),
                    ),
                ),
            ),
        ),
    )
