import random
import time
from dataclasses import dataclass


COLORS = (
    "#5ee7ff", "#ff5cff", "#faff00", "#67ff7c",
    "#ff7a3d", "#b18cff", "#ffffff", "#25aaff",
)
COMPUTER_TRAIL_MISTAKE_CHANCE = 0.35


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
    computer_controlled: bool = False


class Game:
    cols = 160
    rows = 100
    tick_seconds = 0.09

    def __init__(self) -> None:
        self.players: dict[str, Bike] = {}
        self.trails: dict[tuple[int, int], str] = {}
        self.round = 1
        self.started_at = time.monotonic()

    def join(self, bike_id: str, name: str, *, computer_controlled: bool = False) -> Bike:
        bike_id = bike_id.strip()[:32]
        name = name.strip()[:18] or "ROOKIE"
        existing = self.players.get(bike_id)
        if existing:
            existing.name = name.upper()
            return existing

        color = COLORS[len(self.players) % len(COLORS)]
        bike = Bike(
            bike_id,
            name.upper(),
            color,
            0,
            0,
            1,
            0,
            computer_controlled=computer_controlled,
        )
        self._spawn(bike)
        self.players[bike_id] = bike
        return bike

    def add_computer_bikes(self) -> None:
        for number in range(1, 3):
            self.join(f"computer-{number}", f"CPU-{number}", computer_controlled=True)

    def leave(self, bike_id: str) -> None:
        self.players.pop(bike_id, None)
        self._clear_trails(bike_id)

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

            if bike.computer_controlled:
                self._steer_computer_bike(bike)

            point = (bike.x, bike.y)
            self.trails.setdefault(point, bike.bike_id)

            nx = bike.x + bike.dx
            ny = bike.y + bike.dy

            if nx < 0 or nx >= self.cols or ny < 0 or ny >= self.rows:
                bike.alive = False
                bike.respawn_at = now + 1.25
                self._clear_trails(bike.bike_id)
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
                self._clear_trails(bike.bike_id)
                changed = True
                continue

            bike.x, bike.y = nx, ny
            changed = True

        return changed

    def _steer_computer_bike(self, bike: Bike) -> None:
        directions = ((1, 0, "right"), (0, 1, "down"), (-1, 0, "left"), (0, -1, "up"))
        heading = next(index for index, (dx, dy, _name) in enumerate(directions) if (dx, dy) == (bike.dx, bike.dy))
        forward = directions[heading]
        next_position = (bike.x + forward[0], bike.y + forward[1])
        if self._is_open(*next_position):
            return

        trail_owner = self.trails.get(next_position)
        owner_bike = self.players.get(trail_owner)
        if (
            owner_bike is not None
            and not owner_bike.computer_controlled
            and random.random() < COMPUTER_TRAIL_MISTAKE_CHANCE
        ):
            return

        choices = []
        for offset in (-1, 1):
            dx, dy, direction = directions[(heading + offset) % len(directions)]
            x = bike.x + dx
            y = bike.y + dy
            if not self._is_open(x, y):
                continue
            open_cells = sum(
                self._is_open(x + next_dx, y + next_dy)
                and (x + next_dx, y + next_dy) != (bike.x, bike.y)
                for next_dx, next_dy, _name in directions
            )
            choices.append((open_cells, direction))

        if choices:
            best_score = max(score for score, _direction in choices)
            best_directions = [direction for score, direction in choices if score == best_score]
            self.turn(bike.bike_id, random.choice(best_directions))

    def _is_open(self, x: int, y: int) -> bool:
        return 0 <= x < self.cols and 0 <= y < self.rows and (x, y) not in self.trails

    def _clear_trails(self, bike_id: str) -> None:
        for point, owner in list(self.trails.items()):
            if owner == bike_id:
                del self.trails[point]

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
        occupied = {
            (player.x, player.y)
            for player in self.players.values()
            if player.alive and player.bike_id != bike.bike_id
        }
        open_spots = [
            spot
            for spot in spots
            if (spot[0], spot[1]) not in self.trails and (spot[0], spot[1]) not in occupied
        ]
        x, y, dx, dy = random.choice(open_spots or spots)
        bike.x, bike.y = x, y
        bike.dx, bike.dy = dx, dy

    def snapshot(self, bike_id: str = "") -> dict:
        ranked = sorted(self.players.values(), key=lambda bike: (-bike.score, bike.name))
        trails = [{"x": x, "y": y, "owner": owner} for (x, y), owner in self.trails.items()]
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
