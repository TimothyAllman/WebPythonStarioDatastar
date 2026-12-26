from laserbikes.features.board.game import Game
from laserbikes.features.board.HtmlArenaViewBoxModule import HtmlArenaViewBox
from laserbikes.features.board.HtmlGameOverPageModule import HtmlGameOverPage
from laserbikes.features.board.HtmlGamePageModule import HtmlGamePage
from laserbikes.features.board.HtmlKeyboardExpressionModule import HtmlKeyboardExpression
from laserbikes.features.board.HtmlLobbyPageModule import HtmlLobbyPage


def test_lobby_and_game_pages_render():
    game = Game()
    bike = game.join("bike-one", "Nova")

    HtmlLobbyPage([])
    HtmlLobbyPage(
        [
            {
                "id": "ABC123",
                "players": 1,
                "cpu_bikes": 2,
                "trail_length": "long",
                "grid_size": "large",
                "cols": 160,
                "rows": 100,
                "full": False,
            }
        ]
    )
    HtmlGameOverPage()
    HtmlGameOverPage("ABC123", "bike-one")
    HtmlGamePage(game.snapshot(bike.bike_id), bike.bike_id, bike.name, "ABC123")


def test_keyboard_directions_are_emitted_as_string_literals():
    expression = HtmlKeyboardExpression()
    for direction in ("up", "down", "left", "right"):
        assert f"dir: '{direction}'" in expression
    assert "evt.code === 'Space'" in expression
    assert "/trail" in expression


def test_camera_follows_player_and_clamps_to_grid_edges():
    game = Game()
    bike = game.join("bike-one", "Nova")
    bike.x, bike.y = 100, 70
    snapshot = game.snapshot(bike.bike_id)

    assert HtmlArenaViewBox(snapshot) == "605 455 800 500"

    bike.x, bike.y = game.cols - 1, game.rows - 1
    assert HtmlArenaViewBox(game.snapshot(bike.bike_id)) == "860 660 800 500"
