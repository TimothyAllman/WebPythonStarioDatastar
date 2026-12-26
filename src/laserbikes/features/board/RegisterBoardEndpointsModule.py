from stario import App

from laserbikes.features.board.EndpointGameOverPageModule import EndpointGameOverPage
from laserbikes.features.board.EndpointHomePageModule import EndpointHomePage
from laserbikes.features.board.EndpointJoinRoomPageModule import EndpointJoinRoomPage
from laserbikes.features.board.EndpointLeaveRoomModule import EndpointLeaveRoom
from laserbikes.features.board.EndpointLiveModule import EndpointLive
from laserbikes.features.board.EndpointPlayPageModule import EndpointPlayPage
from laserbikes.features.board.EndpointResetModule import EndpointReset
from laserbikes.features.board.EndpointRespawnModule import EndpointRespawn
from laserbikes.features.board.EndpointTrailToggleModule import EndpointTrailToggle
from laserbikes.features.board.EndpointTurnModule import EndpointTurn
from laserbikes.features.board.rooms import RoomManager
from laserbikes.features.board.urls import GAME_OVER_URL
from laserbikes.features.board.urls import HOME_URL
from laserbikes.features.board.urls import JOIN_URL
from laserbikes.features.board.urls import LEAVE_ROOM_URL
from laserbikes.features.board.urls import LIVE_URL
from laserbikes.features.board.urls import PLAY_URL
from laserbikes.features.board.urls import RESET_URL
from laserbikes.features.board.urls import RESPAWN_URL
from laserbikes.features.board.urls import TRAIL_URL
from laserbikes.features.board.urls import TURN_URL


def register_board_endpoints(app: App, rooms: RoomManager) -> None:
    app.add(HOME_URL, EndpointHomePage(rooms))
    app.add(PLAY_URL, EndpointPlayPage(rooms))
    app.add(JOIN_URL, EndpointJoinRoomPage(rooms))
    app.add(GAME_OVER_URL, EndpointGameOverPage())
    app.add(RESPAWN_URL, EndpointRespawn(rooms))
    app.add(LEAVE_ROOM_URL, EndpointLeaveRoom(rooms))
    app.add(LIVE_URL, EndpointLive(rooms))
    app.add(TURN_URL, EndpointTurn(rooms))
    app.add(TRAIL_URL, EndpointTrailToggle(rooms))
    app.add(RESET_URL, EndpointReset(rooms))
