from stario import h
from stario.datastar import ModuleScript


def HtmlHead() -> h.HtmlElement:
    return h.Head(
        h.Title("Laserbikes — Multiplayer Grid Racing"),
        h.Meta({"charset": "utf-8"}),
        h.Meta({"name": "viewport", "content": "width=device-width, initial-scale=1, viewport-fit=cover"}),
        h.Script({"src": "https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"}),
        ModuleScript(),
    )
