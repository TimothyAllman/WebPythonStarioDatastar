import asyncio
from types import SimpleNamespace

from stario import Relay

from laserbikes.features.board.game import Game
from laserbikes.features.board.handlers import LaserbikesPage


class FakeWriter:
    def __init__(self):
        self.html_content = None
        self.text_response = None

    def html(self, content):
        self.html_content = content

    def text(self, content, status=200):
        self.text_response = (content, status)


def test_play_joins_name_and_renders_game_page():
    game = Game()
    page = LaserbikesPage(game, Relay())
    writer = FakeWriter()
    context = SimpleNamespace(
        req=SimpleNamespace(
            query=SimpleNamespace(get=lambda key, default=None: "Nova" if key == "name" else default)
        )
    )

    asyncio.run(page.play(context, writer))

    assert len(game.players) == 1
    assert next(iter(game.players.values())).name == "NOVA"
    assert writer.html_content is not None
    assert writer.text_response is None


def test_play_rejects_an_empty_name():
    game = Game()
    page = LaserbikesPage(game, Relay())
    writer = FakeWriter()
    context = SimpleNamespace(
        req=SimpleNamespace(
            query=SimpleNamespace(get=lambda key, default=None: "   " if key == "name" else default)
        )
    )

    asyncio.run(page.play(context, writer))

    assert not game.players
    assert writer.text_response == ("name is required", 400)
