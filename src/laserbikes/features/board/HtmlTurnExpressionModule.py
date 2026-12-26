from stario.datastar import at
from stario.datastar import literal


def HtmlTurnExpression(direction: str) -> str:
    return at.post("/turn", payload=f"{{bike: $bike, room: $room, dir: {literal(direction)}}}")
