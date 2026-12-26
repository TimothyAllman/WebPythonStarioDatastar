from collections import deque
import random
import time
from dataclasses import dataclass


COLORS = (
    "#5ee7ff", "#ff5cff", "#faff00", "#67ff7c",
    "#ff7a3d", "#b18cff", "#ffffff", "#25aaff",
    "#ff3b30", "#0a84ff", "#30d158", "#ff9f0a",
    "#bf5af2", "#64d2ff", "#ffd60a", "#ff375f",
    "#32ade6", "#c7f464", "#ff6b4a", "#7c5cff",
    "#41ead4", "#f72585", "#b8f2e6", "#ffbe0b",
    "#ec4899", "#14b8a6", "#a3e635", "#f97316",
    "#8b5cf6", "#eab308", "#06b6d4", "#ef4444",
    "#84cc16", "#d946ef", "#22c55e", "#f59e0b",
    "#3b82f6", "#e11d48", "#10b981", "#a855f7",
)
COMPUTER_TRAIL_MISTAKE_CHANCE = 0.35
TRAIL_LENGTH_OPTIONS = {
    "short": 50,
    "medium": 150,
    "long": 300,
    "infinite": None,
}
MAX_COMPUTER_BIKES = 20
COMPUTER_BIKE_OPTIONS = tuple(range(2, MAX_COMPUTER_BIKES + 1, 2))
MAX_HUMAN_BIKES = 20
MAX_ROOM_PLAYERS = MAX_COMPUTER_BIKES + MAX_HUMAN_BIKES
GRID_SIZE_OPTIONS = {
    "small": (80, 50),
    "medium": (120, 75),
    "large": (160, 100),
    "extra-large": (200, 125),
    "giant": (240, 150),
}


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
    trail_enabled: bool = True
    speed_remainder: int = 0


class Game:
    cols = 160
    rows = 100
    tick_seconds = 1 / 20 # ~30 game frames per second

    def __init__(self, cols: int = cols, rows: int = rows) -> None:
        if cols < 17 or rows < 17:
            raise ValueError("grid dimensions must be at least 17 cells")
        self.cols = cols
        self.rows = rows
        self.players: dict[str, Bike] = {}
        self.trails: dict[tuple[int, int], str] = {}
        self.trail_history: dict[str, deque[tuple[int, int]]] = {}
        self.cpu_bike_count = 2
        self.trail_length_preset = "long"
        self.max_trail_length: int | None = TRAIL_LENGTH_OPTIONS["long"]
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
        self.trail_history[bike_id] = deque()
        return bike

    def configure(self, cpu_bike_count: int, trail_length_preset: str) -> None:
        if any(not bike.computer_controlled for bike in self.players.values()):
            raise RuntimeError("game settings cannot change while players are active")
        if not 0 <= cpu_bike_count <= MAX_COMPUTER_BIKES:
            raise ValueError("invalid CPU bike count")
        if trail_length_preset not in TRAIL_LENGTH_OPTIONS:
            raise ValueError("invalid trail length preset")

        for bike in list(self.players.values()):
            self.leave(bike.bike_id)
        self.trails.clear()
        self.trail_history.clear()
        self.cpu_bike_count = cpu_bike_count
        self.trail_length_preset = trail_length_preset
        self.max_trail_length = TRAIL_LENGTH_OPTIONS[trail_length_preset]
        self.add_computer_bikes(cpu_bike_count)

    def add_computer_bikes(self, count: int = 2) -> None:
        if not 0 <= count <= MAX_COMPUTER_BIKES:
            raise ValueError("invalid CPU bike count")
        for number in range(1, count + 1):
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

    def toggle_trail(self, bike_id: str) -> bool:
        bike = self.players.get(bike_id)
        if not bike or not bike.alive or bike.computer_controlled:
            return False
        bike.trail_enabled = not bike.trail_enabled
        return True

    def respawn_player(self, bike_id: str) -> bool:
        bike = self.players.get(bike_id)
        if not bike or bike.computer_controlled:
            return False

        self._clear_trails(bike_id)
        bike.alive = False
        self._spawn(bike)
        bike.alive = True
        bike.score = 0
        bike.respawn_at = 0.0
        bike.speed_remainder = 0
        return True

    def reset(self) -> None:
        self.round += 1
        self.trails.clear()
        for history in self.trail_history.values():
            history.clear()
        self.started_at = time.monotonic()
        for bike in self.players.values():
            bike.alive = True
            bike.score = 0
            bike.respawn_at = 0.0
            bike.trail_enabled = True
            bike.speed_remainder = 0
            self._spawn(bike)

    def tick(self) -> bool:
        now = time.monotonic()
        changed = False
        remaining_steps: dict[str, int] = {}
        for bike in list(self.players.values()):
            if not bike.alive:
                if now >= bike.respawn_at:
                    self._spawn(bike)
                    bike.alive = True
                    bike.speed_remainder = 0
                    changed = True
                continue

            if bike.computer_controlled:
                self._steer_computer_bike(bike)

            bike.speed_remainder += 6 if not bike.trail_enabled else 5
            remaining_steps[bike.bike_id] = bike.speed_remainder // 5
            bike.speed_remainder %= 5

        while any(steps > 0 for steps in remaining_steps.values()):
            moving_bikes = [
                self.players[bike_id]
                for bike_id, steps in remaining_steps.items()
                if steps > 0 and self.players[bike_id].alive
            ]
            moving_ids = {bike.bike_id for bike in moving_bikes}
            stationary_positions = {
                (bike.x, bike.y)
                for bike in self.players.values()
                if bike.alive and bike.bike_id not in moving_ids
            }

            for bike in moving_bikes:
                if bike.trail_enabled:
                    self._add_trail(bike.bike_id, (bike.x, bike.y))

            destinations: dict[str, tuple[int, int]] = {}
            destination_bikes: dict[tuple[int, int], list[str]] = {}
            collision_owners: dict[str, str] = {}
            crashed: set[str] = set()
            for bike in moving_bikes:
                nx = bike.x + bike.dx
                ny = bike.y + bike.dy

                if nx < 0 or nx >= self.cols or ny < 0 or ny >= self.rows:
                    crashed.add(bike.bike_id)
                    continue

                destination = (nx, ny)
                owner = self.trails.get(destination)
                if owner is not None:
                    if owner != bike.bike_id:
                        collision_owners[bike.bike_id] = owner
                    crashed.add(bike.bike_id)
                    continue
                if destination in stationary_positions:
                    crashed.add(bike.bike_id)
                    continue

                destinations[bike.bike_id] = destination
                destination_bikes.setdefault(destination, []).append(bike.bike_id)

            for bike_ids in destination_bikes.values():
                if len(bike_ids) > 1:
                    crashed.update(bike_ids)

            for bike in moving_bikes:
                bike_id = bike.bike_id
                if bike_id in crashed:
                    bike.alive = False
                    bike.respawn_at = now + 1.25
                    remaining_steps[bike_id] = 0
                    owner_id = collision_owners.get(bike_id)
                    owner_bike = self.players.get(owner_id) if owner_id is not None else None
                    if owner_bike is not None:
                        owner_bike.score += 100
                    self._clear_trails(bike_id)
                else:
                    bike.x, bike.y = destinations[bike_id]
                    remaining_steps[bike_id] -= 1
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

    def _add_trail(self, bike_id: str, point: tuple[int, int]) -> None:
        if point in self.trails:
            return
        self.trails[point] = bike_id
        history = self.trail_history.setdefault(bike_id, deque())
        history.append(point)
        if self.max_trail_length is not None:
            while len(history) > self.max_trail_length:
                expired = history.popleft()
                if self.trails.get(expired) == bike_id:
                    del self.trails[expired]

    def _clear_trails(self, bike_id: str) -> None:
        for point, owner in list(self.trails.items()):
            if owner == bike_id:
                del self.trails[point]
        self.trail_history.pop(bike_id, None)

    def _spawn(self, bike: Bike) -> None:
        xs = tuple(8 + (self.cols - 17) * column // 7 for column in range(8))
        ys = tuple(8 + (self.rows - 17) * row // 4 for row in range(5))
        spots = tuple(
            (x, y, 1 if row % 2 == 0 else -1, 0)
            for row, y in enumerate(ys)
            for x in xs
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
                    "trail_enabled": bike.trail_enabled,
                }
                for bike in ranked
            ],
            "trails": trails,
        }
