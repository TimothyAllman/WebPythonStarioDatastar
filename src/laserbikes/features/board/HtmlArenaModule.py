from stario.markup import svg

from laserbikes.features.board.HtmlConstantsModule import CELL_SIZE


def HtmlArena(snapshot: dict) -> list:
    cols = snapshot["cols"]
    rows = snapshot["rows"]
    colors = {player["id"]: player["color"] for player in snapshot["players"]}

    children = [
        svg.Defs(
            svg.Pattern(
                {
                    "id": "grid",
                    "width": str(CELL_SIZE),
                    "height": str(CELL_SIZE),
                    "patternUnits": "userSpaceOnUse",
                },
                svg.Path(
                    {
                        "d": f"M {CELL_SIZE} 0 L 0 0 0 {CELL_SIZE}",
                        "fill": "none",
                        "stroke": "rgba(112,222,232,.14)",
                        "stroke-width": "1",
                    }
                ),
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
        svg.Rect({"width": str(cols * CELL_SIZE), "height": str(rows * CELL_SIZE), "fill": "#070a0d"}),
        svg.Rect(
            {
                "width": str(cols * CELL_SIZE),
                "height": str(rows * CELL_SIZE),
                "fill": "url(#grid)",
            }
        ),
    ]

    for trail in snapshot["trails"]:
        children.append(
            svg.Rect(
                {
                    "x": str(trail["x"] * CELL_SIZE + 1),
                    "y": str(trail["y"] * CELL_SIZE + 1),
                    "width": str(CELL_SIZE - 2),
                    "height": str(CELL_SIZE - 2),
                    "fill": colors.get(trail["owner"], "#ffffff"),
                    "filter": "url(#trail-glow)",
                }
            )
        )

    for bike in snapshot["players"]:
        if not bike["alive"]:
            continue
        center_x = bike["x"] * CELL_SIZE + CELL_SIZE // 2
        center_y = bike["y"] * CELL_SIZE + CELL_SIZE // 2
        children.append(
            svg.G(
                {"filter": "url(#bike-glow)"},
                svg.Rect(
                    {
                        "x": str(center_x - CELL_SIZE / 2),
                        "y": str(center_y - CELL_SIZE / 2),
                        "width": str(CELL_SIZE),
                        "height": str(CELL_SIZE),
                        "fill": bike["color"],
                    }
                ),
                svg.Circle({"cx": str(center_x), "cy": str(center_y), "r": "2", "fill": "#ffffff"}),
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
