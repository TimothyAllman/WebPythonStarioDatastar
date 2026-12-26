from stario.markup import svg
from stario.markup.types import HtmlElement


def HtmlLogo() -> HtmlElement:
    return svg.Svg(
        {
            "class": "h-8 w-8",
            "viewBox": "0 0 48 48",
            "role": "img",
            "aria-label": "Laserbikes LB logo",
        },
        svg.Path(
            {
                "d": "M15 7 V39 H39",
                "fill": "none",
                "stroke": "currentColor",
                "stroke-width": "3.5",
                "stroke-linecap": "square",
                "stroke-linejoin": "miter",
            }
        ),
        svg.Path(
            {
                "d": "M22 13 V35 M22 13 H29 C36 13 36 23 29 23 H22 M29 23 C37 23 37 35 29 35 H22",
                "fill": "none",
                "stroke": "currentColor",
                "stroke-width": "3",
                "stroke-linecap": "square",
                "stroke-linejoin": "round",
            }
        ),
        svg.Path(
            {
                "d": "M3 25 H14",
                "fill": "none",
                "stroke": "#ff5cff",
                "stroke-width": "2.5",
                "stroke-linecap": "round",
                "filter": "drop-shadow(0 0 3px #ff5cff)",
            }
        ),
        svg.Circle({"cx": "5", "cy": "25", "r": "2.5", "fill": "#ff5cff"}),
    )
