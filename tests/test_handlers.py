import asyncio
from types import SimpleNamespace

from laserbikes.features.board.EndpointGameOverPageModule import EndpointGameOverPage
from laserbikes.features.board.EndpointJoinRoomPageModule import EndpointJoinRoomPage
from laserbikes.features.board.EndpointLeaveRoomModule import EndpointLeaveRoom
from laserbikes.features.board.EndpointPlayPageModule import EndpointPlayPage
from laserbikes.features.board.EndpointRespawnModule import EndpointRespawn
from laserbikes.features.board.rooms import RoomManager


class FakeWriter:
    def __init__(self):
        self.html_content = None
        self.text_response = None

    def html(self, content):
        self.html_content = content

    def text(self, content, status=200):
        self.text_response = (content, status)


def make_context(params):
    return SimpleNamespace(
        req=SimpleNamespace(
            query=SimpleNamespace(get=lambda key, default=None: params.get(key, default))
        )
    )


def test_game_over_endpoint_factory_returns_an_async_handler():
    writer = FakeWriter()
    handler = EndpointGameOverPage()

    asyncio.run(handler(make_context({}), writer))

    assert writer.html_content is not None
    assert writer.text_response is None


def test_play_creates_configured_public_room_and_renders_game_page():
    rooms = RoomManager()
    handler = EndpointPlayPage(rooms)
    writer = FakeWriter()

    asyncio.run(
        handler(
            make_context({"name": "Nova", "cpu_count": "4", "trail_length": "short", "grid_size": "medium"}),
            writer,
        )
    )

    assert len(rooms.rooms) == 1
    room = next(iter(rooms.rooms.values()))
    assert room.game.cpu_bike_count == 4
    assert room.game.trail_length_preset == "short"
    assert (room.game.cols, room.game.rows) == (120, 75)
    assert rooms.lobby_state()[0]["grid_size"] == "medium"
    assert sum(not bike.computer_controlled for bike in room.game.players.values()) == 1
    assert writer.html_content is not None
    assert writer.text_response is None


def test_join_adds_player_to_selected_room_without_changing_settings():
    rooms = RoomManager()
    room = rooms.create(2, "medium")
    handler = EndpointJoinRoomPage(rooms)
    writer = FakeWriter()

    asyncio.run(handler(make_context({"room": room.room_id, "name": "Nova"}), writer))

    assert sum(not bike.computer_controlled for bike in room.game.players.values()) == 1
    assert room.game.cpu_bike_count == 2
    assert room.game.trail_length_preset == "medium"
    assert writer.html_content is not None
    assert writer.text_response is None


def test_rooms_are_independent():
    rooms = RoomManager()
    first = rooms.create(0, "short")
    second = rooms.create(3, "infinite", "giant")

    assert first.room_id != second.room_id
    assert first.game is not second.game
    assert first.relay is not second.relay
    assert [room["trail_length"] for room in rooms.lobby_state()] == ["short", "infinite"]
    assert (first.game.cols, first.game.rows) == (160, 100)
    assert (second.game.cols, second.game.rows) == (240, 150)


def test_join_returns_not_found_for_missing_room():
    handler = EndpointJoinRoomPage(RoomManager())
    writer = FakeWriter()

    asyncio.run(handler(make_context({"room": "MISSING", "name": "Nova"}), writer))

    assert writer.text_response == ("room not found", 404)


def test_respawn_reuses_room_and_resets_only_your_score():
    rooms = RoomManager()
    room = rooms.create(2, "long")
    bike = room.game.join("player", "Nova")
    opponent = room.game.players["computer-1"]
    bike.alive = False
    bike.score = 350
    opponent.score = 200
    writer = FakeWriter()
    handler = EndpointRespawn(rooms)

    asyncio.run(
        handler(
            make_context({"room": room.room_id, "bike": bike.bike_id}),
            writer,
        )
    )

    assert rooms.get(room.room_id) is room
    assert bike.alive
    assert bike.score == 0
    assert opponent.score == 200
    assert writer.html_content is not None
    assert writer.text_response is None


def test_leaving_game_over_room_releases_the_player():
    rooms = RoomManager()
    room = rooms.create(2, "long")
    bike = room.game.join("player", "Nova")
    handler = EndpointLeaveRoom(rooms)
    writer = FakeWriter()

    asyncio.run(
        handler(
            make_context({"room": room.room_id, "bike": bike.bike_id}),
            writer,
        )
    )

    assert rooms.get(room.room_id) is None
    assert writer.html_content is not None


def test_play_supports_twenty_cpu_bikes_with_distinct_spawns():
    rooms = RoomManager()
    handler = EndpointPlayPage(rooms)
    writer = FakeWriter()

    asyncio.run(
        handler(
            make_context({"name": "Nova", "cpu_count": "20", "trail_length": "long"}),
            writer,
        )
    )

    room = next(iter(rooms.rooms.values()))
    positions = {(bike.x, bike.y) for bike in room.game.players.values()}
    assert room.game.cpu_bike_count == 20
    assert len(room.game.players) == 21
    assert len(positions) == 21
    assert not rooms.lobby_state()[0]["full"]


def test_join_rejects_full_room():
    rooms = RoomManager()
    room = rooms.create(20, "long")
    for number in range(20):
        room.game.join(f"human-{number}", f"Human-{number}")
    assert len(room.game.players) == 40
    assert len({(bike.x, bike.y) for bike in room.game.players.values()}) == 40
    handler = EndpointJoinRoomPage(rooms)
    writer = FakeWriter()

    asyncio.run(handler(make_context({"room": room.room_id, "name": "Third"}), writer))

    assert writer.text_response == ("room is full", 409)


def test_room_limits_humans_to_twenty_even_when_total_capacity_remains():
    rooms = RoomManager()
    room = rooms.create(2, "long")
    for number in range(20):
        room.game.join(f"human-{number}", f"Human-{number}")
    handler = EndpointJoinRoomPage(rooms)
    writer = FakeWriter()

    asyncio.run(handler(make_context({"room": room.room_id, "name": "Twenty-first"}), writer))

    assert len(room.game.players) == 22
    assert rooms.lobby_state()[0]["full"]
    assert writer.text_response == ("room is full", 409)


def test_play_rejects_empty_name_and_invalid_settings():
    rooms = RoomManager()
    handler = EndpointPlayPage(rooms)

    empty_name_writer = FakeWriter()
    asyncio.run(handler(make_context({"name": "   "}), empty_name_writer))
    assert empty_name_writer.text_response == ("name is required", 400)
    assert not rooms.rooms

    invalid_settings_writer = FakeWriter()
    asyncio.run(
        handler(
            make_context({"name": "Nova", "cpu_count": "7", "trail_length": "long"}),
            invalid_settings_writer,
        )
    )
    assert invalid_settings_writer.text_response == ("invalid CPU bike count", 400)
    assert not rooms.rooms

    invalid_trail_writer = FakeWriter()
    asyncio.run(
        handler(
            make_context({"name": "Nova", "cpu_count": "2", "trail_length": "huge"}),
            invalid_trail_writer,
        )
    )
    assert invalid_trail_writer.text_response == ("invalid trail length", 400)
    assert not rooms.rooms

    invalid_grid_writer = FakeWriter()
    asyncio.run(
        handler(
            make_context({"name": "Nova", "cpu_count": "2", "trail_length": "long", "grid_size": "huge"}),
            invalid_grid_writer,
        )
    )
    assert invalid_grid_writer.text_response == ("invalid grid size", 400)
    assert not rooms.rooms
