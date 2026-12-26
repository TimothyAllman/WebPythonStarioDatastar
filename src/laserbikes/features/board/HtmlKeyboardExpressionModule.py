from stario.datastar import at

from laserbikes.features.board.HtmlTurnExpressionModule import HtmlTurnExpression


def HtmlKeyboardExpression() -> str:
    up = HtmlTurnExpression("up")
    down = HtmlTurnExpression("down")
    left = HtmlTurnExpression("left")
    right = HtmlTurnExpression("right")
    toggle_trail = at.post("/trail")
    directions = f"(evt.key === 'ArrowUp' || evt.key.toLowerCase() === 'w') ? {up} : (evt.key === 'ArrowDown' || evt.key.toLowerCase() === 's') ? {down} : (evt.key === 'ArrowLeft' || evt.key.toLowerCase() === 'a') ? {left} : (evt.key === 'ArrowRight' || evt.key.toLowerCase() === 'd') ? {right} : null"
    return f"(evt.code === 'Space' && !evt.repeat) ? {toggle_trail} : {directions}"
