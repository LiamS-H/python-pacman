import enum
from pac_enums import Direction, Tile, directions

corners = {0: (1, 1), 2: (27, 1), 1: (1, 27), 3: (27, 27)}


class Behavior(enum.Enum):
    CORNER = enum.auto()
    CHASE = enum.auto()
    HIDE = enum.auto()
    JAIL = enum.auto()


class Ghost:
    color: int
    i_x: int
    i_y: int
    f_x: float
    f_y: float
    direction: Direction = Direction.NONE
    behavior: Behavior = Behavior.CORNER
    target: tuple[int, int]
    home: tuple[int, int]
    _last_pick: tuple[int, int] | None

    def __init__(self, color: int, x, y):
        self.color = color
        self.i_x = x
        self.f_x = self.i_x
        self.i_y = y
        self.f_y = self.i_y
        self.target = corners[color]
        self.home = (14, 13)
        self._last_pick = None

    def move(self, dt, game):
        (dx, dy) = Direction.to_delta(self.direction)
        dx *= 0.005 * dt
        dy *= 0.005 * dt

        speed = 0.95

        if self.behavior == Behavior.HIDE:
            speed = 0.7

        if self.behavior == Behavior.JAIL:
            speed = 2

        dx *= speed
        dy *= speed
        self.f_x += dx
        self.f_y += dy
        self.f_x = (self.f_x + 2) % (game.w + 2) - 2
        self.f_y = (self.f_y + 2) % (game.h + 2) - 2
        nearest_grid_x = round(self.f_x)
        nearest_grid_y = round(self.f_y)
        at_x = abs(nearest_grid_x - self.f_x) <= 0.1 and self.direction in (
            Direction.LEFT,
            Direction.RIGHT,
            Direction.NONE,
        )
        at_y = abs(nearest_grid_y - self.f_y) <= 0.1 and self.direction in (
            Direction.DOWN,
            Direction.UP,
            Direction.NONE,
        )
        if at_x:
            self.i_x = nearest_grid_x
        if at_y:
            self.i_y = nearest_grid_y

        if at_x or at_y:
            cell = (self.i_x, self.i_y)
            if cell != self._last_pick:
                self._last_pick = cell
                self._pick_direction(game)

        if dy == 0:
            self.f_y = nearest_grid_y
        if dx == 0:
            self.f_x = nearest_grid_x
        if (self.i_x, self.i_y) == self.target:
            self._on_reach_target()

    def _pick_direction(self, game):
        best_dir = None
        best_dist = None
        (tx, ty) = self.target
        for direction in directions:
            if direction == Direction.opposite(self.direction):
                continue

            (dx, dy) = Direction.to_delta(direction)
            new_x = self.i_x + dx
            new_y = self.i_y + dy
            tile = game.grid[new_y % game.h][new_x % game.w]

            if Tile.is_solid(tile):
                if not (tile == Tile.JAIL_DOOR):
                    continue

            dist = (new_x - tx) ** 2 + (new_y - ty) ** 2
            if best_dist is None:
                best_dir = direction
                best_dist = dist
            elif self.behavior == Behavior.HIDE:
                if dist > best_dist:
                    best_dir = direction
                    best_dist = dist
            else:
                if dist < best_dist:
                    best_dir = direction
                    best_dist = dist

        if best_dir == None:
            return
        self.direction = best_dir

    def _on_reach_target(self):
        match self.behavior:
            case Behavior.CORNER:
                self.behavior = Behavior.CHASE
            case Behavior.JAIL:
                self.behavior = Behavior.CHASE

    def process(self, dt, game) -> bool:  # returns True when game is over
        if self.i_x == game.pac_i_x and self.i_y == game.pac_i_y:
            if self.behavior == Behavior.HIDE:
                self.target = self.home
                self.behavior = Behavior.JAIL
                return False
            return True  # Pac-man eaten

        if self.behavior in (Behavior.CHASE, Behavior.HIDE):
            self.target = (game.pac_i_x, game.pac_i_y)

        self.move(dt, game)
        return False
