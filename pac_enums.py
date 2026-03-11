import enum


class Direction(enum.Enum):
    UP = enum.auto()
    DOWN = enum.auto()
    LEFT = enum.auto()
    RIGHT = enum.auto()
    NONE = enum.auto()

    @staticmethod
    def opposite(dir):
        return {
            Direction.NONE: Direction.NONE,
            Direction.DOWN: Direction.UP,
            Direction.UP: Direction.DOWN,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }[dir]

    @staticmethod
    def to_delta(dir):
        return {
            Direction.UP: (0, -1),
            Direction.DOWN: (0, 1),
            Direction.LEFT: (-1, 0),
            Direction.RIGHT: (1, 0),
            Direction.NONE: (0, 0),
        }[dir]


directions = [Direction.UP, Direction.LEFT, Direction.DOWN, Direction.RIGHT]


class Tile(enum.Enum):
    BLANK = enum.auto()
    SOLID = enum.auto()
    BORDER = enum.auto()
    DOT = enum.auto()
    POWER = enum.auto()
    JAIL_WALL = enum.auto()
    JAIL_DOOR = enum.auto()

    @staticmethod
    def is_solid(tile):
        match tile:
            case Tile.BLANK | Tile.DOT | Tile.POWER:
                return False
        return True
