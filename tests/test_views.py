from laserbikes.features.board.game import Game
from laserbikes.features.board.views import (
    arena_view_box,
    keyboard_expression,
    render_game,
    render_game_over,
    render_lobby,
)


def test_lobby_and_game_pages_render():
    game = Game()
    bike = game.join("bike-one", "Nova")

    render_lobby([])
    render_lobby(
        [
            {
                "id": "ABC123",
                "players": 1,
                "cpu_bikes": 2,
                "trail_length": "long",
                "full": False,
            }
        ]
    )
    render_game_over()
    render_game(game.snapshot(bike.bike_id), bike.bike_id, bike.name, "ABC123")


def test_keyboard_directions_are_emitted_as_string_literals():
    expression = keyboard_expression()
    for direction in ("up", "down", "left", "right"):
        assert f"dir: '{direction}'" in expression
    assert "evt.code === 'Space'" in expression
    assert "/trail" in expression


def test_camera_follows_player_and_clamps_to_grid_edges():
    game = Game()
    bike = game.join("bike-one", "Nova")
    bike.x, bike.y = 100, 70
    snapshot = game.snapshot(bike.bike_id)

    assert arena_view_box(snapshot) == "605 455 800 500"

    bike.x, bike.y = game.cols - 1, game.rows - 1
    assert arena_view_box(game.snapshot(bike.bike_id)) == "860 660 800 500"
