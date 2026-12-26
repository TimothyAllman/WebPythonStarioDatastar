from laserbikes.features.board.HtmlConstantsModule import CAMERA_BOTTOM_MARGIN
from laserbikes.features.board.HtmlConstantsModule import CAMERA_COLS
from laserbikes.features.board.HtmlConstantsModule import CAMERA_EDGE_MARGIN
from laserbikes.features.board.HtmlConstantsModule import CAMERA_ROWS
from laserbikes.features.board.HtmlConstantsModule import CELL_SIZE


def HtmlArenaViewBox(snapshot: dict) -> str:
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
