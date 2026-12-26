from dataclasses import dataclass
from uuid import uuid4

from stario import Relay

from laserbikes.features.board.game import GRID_SIZE_OPTIONS
from laserbikes.features.board.game import Game
from laserbikes.features.board.game import MAX_HUMAN_BIKES
from laserbikes.features.board.game import MAX_ROOM_PLAYERS

CHANGED = "laserbikes.changed"


@dataclass(slots=True)
class GameRoom:
    room_id: str
    game: Game
    relay: Relay[dict]
    grid_size_preset: str


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, GameRoom] = {}

    def create(
        self,
        cpu_bike_count: int,
        trail_length_preset: str,
        grid_size_preset: str = "large",
    ) -> GameRoom:
        if grid_size_preset not in GRID_SIZE_OPTIONS:
            raise ValueError("invalid grid size preset")
        room_id = uuid4().hex[:6].upper()
        while room_id in self.rooms:
            room_id = uuid4().hex[:6].upper()

        cols, rows = GRID_SIZE_OPTIONS[grid_size_preset]
        game = Game(cols, rows)
        game.configure(cpu_bike_count, trail_length_preset)
        room = GameRoom(room_id, game, Relay(), grid_size_preset)
        self.rooms[room_id] = room
        return room

    def get(self, room_id: str) -> GameRoom | None:
        return self.rooms.get(room_id)

    def lobby_state(self) -> list[dict]:
        return [
            {
                "id": room.room_id,
                "players": sum(not bike.computer_controlled for bike in room.game.players.values()),
                "cpu_bikes": room.game.cpu_bike_count,
                "trail_length": room.game.trail_length_preset,
                "grid_size": room.grid_size_preset,
                "cols": room.game.cols,
                "rows": room.game.rows,
                "full": (len(room.game.players) >= MAX_ROOM_PLAYERS or sum(not bike.computer_controlled for bike in room.game.players.values()) >= MAX_HUMAN_BIKES),
            }
            for room in self.rooms.values()
        ]

    def tick(self) -> None:
        for room in tuple(self.rooms.values()):
            if room.game.tick():
                room.relay.publish(CHANGED, {})

    def leave(self, room_id: str, bike_id: str) -> None:
        room = self.rooms.get(room_id)
        if room is None:
            return

        room.game.leave(bike_id)
        room.relay.publish(CHANGED, {})
        if not any(not bike.computer_controlled for bike in room.game.players.values()):
            del self.rooms[room_id]
