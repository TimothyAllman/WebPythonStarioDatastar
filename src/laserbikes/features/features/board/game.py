import random
import time
from dataclasses import dataclass


COLORS = (
    "#5ee7ff", "#ff5cff", "#faff00", "#67ff7c",
    "#ff7a3d", "#b18cff", "#ffffff", "#25aaff",
)


@dataclass(slots=True)
class Bike:
    bike_id: str
    name: str
    color: str
    x: int
    y: int
    dx: int
    dy: int
    alive: bool = True
    score: int = 0
    respawn_at: float = 0.0


class Game:
    cols = 80
    rows = 50
    tick_seconds = 0.09

    def __init__(self) -> None:
        self.players: dict[str, Bike] = {}
        self.trails: dict[tuple[int, int], str] = {}
        self.round = 1
        self.started_at = time.monotonic()

    def join(self, bike_id: str, name: str) -> Bike:
        bike_id = bike_id.strip()[:32]
        name = name.strip()[:18] or "ROOKIE"
        existing = self.players.get(bike_id)
        if existing:
            existing.name = name.upper()
            return existing

        color = COLORS[len(self.players) % len(COLORS)]
        bike = Bike(bike_id, name.upper(), color, 0, 0, 1, 0)
        self._spawn(bike)
        self.players[bike_id] = bike
        return bike

    def leave(self, bike_id: str) -> None:
        bike = self.players.pop(bike_id, None)
        if bike:
            for point, owner in list(self.trails.items()):
                if owner == bike_id:
                    del self.trails[point]

    def turn(self, bike_id: str, direction: str) -> bool:
        bike = self.players.get(bike_id)
        if not bike or not bike.alive:
            return False
        vectors = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
        dx, dy = vectors.get(direction, (bike.dx, bike.dy))
        if dx == -bike.dx and dy == -bike.dy:
            return False
        bike.dx, bike.dy = dx, dy
        return True

    def reset(self) -> None:
        self.round += 1
        self.trails.clear()
        self.started_at = time.monotonic()
        for bike in self.players.values():
            bike.alive = True
            bike.score = 0
            bike.respawn_at = 0.0
            self._spawn(bike)

    def tick(self) -> bool:
        now = time.monotonic()
        changed = False

        for bike in list(self.players.values()):
            if not bike.alive:
                if now >= bike.respawn_at:
                    self._spawn(bike)
                    bike.alive = True
                    changed = True
                continue

            point = (bike.x, bike.y)
            self.trails.setdefault(point, bike.bike_id)

            nx = bike.x + bike.dx
            ny = bike.y + bike.dy

            if nx < 0 or nx >= self.cols or ny < 0 or ny >= self.rows:
                bike.alive = False
                bike.respawn_at = now + 1.25
                changed = True
                continue

            owner = self.trails.get((nx, ny))
            if owner is not None:
                bike.alive = False
                bike.respawn_at = now + 1.25
                if owner != bike.bike_id:
                    owner_bike = self.players.get(owner)
                    if owner_bike:
                        owner_bike.score += 100
                changed = True
                continue

            bike.x, bike.y = nx, ny
            changed = True

        return changed

    def _spawn(self, bike: Bike) -> None:
        spots = (
            (8, 8, 1, 0),
            (self.cols - 9, self.rows - 9, -1, 0),
            (8, self.rows - 9, 1, 0),
            (self.cols - 9, 8, -1, 0),
            (self.cols // 2, 8, 0, 1),
            (self.cols // 2, self.rows - 9, 0, -1),
            (8, self.rows // 2, 1, 0),
            (self.cols - 9, self.rows // 2, -1, 0),
        )
        open_spots = [spot for spot in spots if (spot[0], spot[1]) not in self.trails]
        x, y, dx, dy = random.choice(open_spots or spots)
        bike.x, bike.y = x, y
        bike.dx, bike.dy = dx, dy

    def snapshot(self, bike_id: str = "") -> dict:
        ranked = sorted(self.players.values(), key=lambda bike: (-bike.score, bike.name))
        trails = [
            {"x": x, "y": y, "owner": owner}
            for (x, y), owner in self.trails.items()
        ]
        return {
            "cols": self.cols,
            "rows": self.rows,
            "round": self.round,
            "you": bike_id,
            "players": [
                {
                    "id": bike.bike_id,
                    "name": bike.name,
                    "color": bike.color,
                    "x": bike.x,
                    "y": bike.y,
                    "dx": bike.dx,
                    "dy": bike.dy,
                    "alive": bike.alive,
                    "score": bike.score,
                }
                for bike in ranked
            ],
            "trails": trails,
        }
