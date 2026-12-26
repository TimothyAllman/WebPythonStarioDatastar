import asyncio

from stario import App

from laserbikes.features.board.game import Game
from laserbikes.features.board.rooms import RoomManager


async def tick_rooms_forever(app: App, rooms: RoomManager) -> None:
    while not app.shutting_down:
        await asyncio.sleep(Game.tick_seconds)
        rooms.tick()
