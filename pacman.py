from pac_enums import Direction, Tile
from ghost import Behavior, Ghost


def get_layout():
    # fmt: off
    half_layout = [
    [Tile.BORDER] * 14,
    [Tile.BORDER, *([Tile.DOT] * 12), Tile.BORDER],
    [Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 4), Tile.DOT, *([Tile.SOLID] * 5), Tile.DOT, Tile.BORDER],
    [Tile.BORDER, Tile.POWER, *([Tile.SOLID] * 4), Tile.DOT, *([Tile.SOLID] * 5), Tile.DOT, Tile.BORDER],
    [Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 4), Tile.DOT, *([Tile.SOLID] * 5), Tile.DOT, Tile.BORDER],
    [Tile.BORDER, *([Tile.DOT] * 13)],
    [Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 4), Tile.DOT, *([Tile.SOLID] * 2), Tile.DOT, *([Tile.SOLID] * 4)],
    [Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 4), Tile.DOT, *([Tile.SOLID] * 2), Tile.DOT, *([Tile.SOLID] * 4)],
    [Tile.BORDER, *([Tile.DOT] * 6), *([Tile.SOLID] * 2), *([Tile.DOT] * 4), Tile.SOLID],
    [*([Tile.BORDER] * 6), Tile.DOT, *([Tile.SOLID] * 5), Tile.BLANK, Tile.SOLID],
    [*([None] * 5), Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 5), Tile.BLANK, Tile.SOLID],
    [*([None] * 5), Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 2), *([Tile.BLANK] * 5)],
    [*([None] * 5), Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 2), Tile.BLANK, *([Tile.JAIL_WALL] * 3), Tile.JAIL_DOOR],
    [*([Tile.BORDER] * 6), Tile.DOT, *([Tile.SOLID] * 2), Tile.BLANK, Tile.JAIL_WALL,*([Tile.BLANK] * 3)],
    [*([Tile.BLANK] * 6), Tile.DOT, *([Tile.BLANK] * 3),Tile.JAIL_WALL, *([Tile.BLANK] * 3)],
    [*([Tile.BORDER] * 6), Tile.DOT, *([Tile.SOLID] * 2), Tile.BLANK, Tile.JAIL_WALL,*([Tile.BLANK] * 3)],
    [*([None] * 5), Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 2), Tile.BLANK, *([Tile.JAIL_WALL] * 4)],
    [*([None] * 5), Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 2), *([Tile.BLANK] * 5)],
    [*([None] * 5), Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 2), Tile.BLANK, *([Tile.SOLID] * 4)],
    [*([Tile.BORDER] * 6), Tile.DOT, *([Tile.SOLID] * 2), Tile.BLANK, *([Tile.SOLID] * 4)],
    [Tile.BORDER, *([Tile.DOT] * 12), Tile.SOLID],
    [Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 4), Tile.DOT, *([Tile.SOLID] * 5), Tile.DOT, Tile.SOLID],
    [Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 4), Tile.DOT, *([Tile.SOLID] * 5), Tile.DOT, Tile.SOLID],
    [Tile.BORDER, Tile.POWER, *([Tile.DOT] * 2), *([Tile.SOLID] * 2), *([Tile.DOT] * 7), Tile.BLANK],
    [*([Tile.BORDER] * 3), Tile.DOT, *([Tile.SOLID] * 2), Tile.DOT, *([Tile.SOLID] * 2), Tile.DOT, *([Tile.SOLID] * 4)],
    [*([Tile.BORDER] * 3), Tile.DOT, *([Tile.SOLID] * 2), Tile.DOT, *([Tile.SOLID] * 2), Tile.DOT, *([Tile.SOLID] * 4)],
    [Tile.BORDER, *([Tile.DOT] * 6), *([Tile.SOLID] * 2), *([Tile.DOT] * 4), Tile.SOLID],
    [Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 10), Tile.DOT, Tile.SOLID],
    [Tile.BORDER, Tile.DOT, *([Tile.SOLID] * 10), Tile.DOT, Tile.SOLID],
    [Tile.BORDER, *([Tile.DOT] * 13)],
    [Tile.BORDER] * 14,
    ]
    # fmt: on

    layout = []
    for row in half_layout:
        layout.append([*row, *reversed(row)])
    return layout


class PacMan:
    grid: list[list[Tile | None]] = get_layout()
    h = len(grid)
    w = len(grid[0])
    pac_f_x = 14.0
    pac_f_y = 23.0
    pac_i_x = int(pac_f_x)
    pac_i_y = int(pac_f_y)
    direction: Direction = Direction.NONE
    powered_up = 0
    # ghosts = [Ghost(0, 14, 11), Ghost(1, 13, 13), Ghost(2, 14, 13), Ghost(3, 15, 13)]
    ghosts = [Ghost(0, 14, 11)]

    def can_move(self):
        if self.direction == Direction.NONE:
            return False
        (x, y) = Direction.to_delta(self.direction)
        tile = self.grid[(self.pac_i_y + y) % self.h][(self.pac_i_x + x) % self.w]
        return True if tile == None else not Tile.is_solid(tile)

    def process(self, dt: int):
        self.move(dt)
        self.collect()
        if self.powered_up > 0:
            self.powered_up -= dt
        else:
            for ghost in self.ghosts:
                if ghost.behavior == Behavior.HIDE:
                    ghost.behavior = Behavior.CHASE

        for ghost in self.ghosts:
            ghost.process(dt, self)

    def move(self, dt: int):
        if self.direction == Direction.NONE:
            return
        if not self.can_move():
            return
        (dx, dy) = Direction.to_delta(self.direction)
        dx *= 0.005 * dt
        dy *= 0.005 * dt
        self.pac_f_x += dx
        self.pac_f_y += dy
        self.pac_f_x = (self.pac_f_x + 2) % (self.w + 2) - 2
        self.pac_f_y = (self.pac_f_y + 2) % (self.h + 2) - 2
        nearest_grid_x = round(self.pac_f_x)
        nearest_grid_y = round(self.pac_f_y)
        if abs(nearest_grid_x - self.pac_f_x) <= 0.1:
            self.pac_i_x = nearest_grid_x
        if abs(nearest_grid_y - self.pac_f_y) <= 0.1:
            self.pac_i_y = nearest_grid_y

        if dy == 0:
            self.pac_f_y = nearest_grid_y
        if dx == 0:
            self.pac_f_x = nearest_grid_x

    def collect(self) -> None | Tile:
        try:
            tile = self.grid[self.pac_i_y][self.pac_i_x]
        except:
            return
        collected = None
        if tile == Tile.DOT:
            collected = Tile.DOT
        if tile == Tile.POWER:
            self.powered_up = 10 * 1000
            collected = Tile.POWER
            for ghost in self.ghosts:
                ghost.behavior = Behavior.HIDE
        if collected == None:
            return None
        self.grid[self.pac_i_y][self.pac_i_x] = Tile.BLANK
        return collected
