import pygame

from dataclasses import dataclass
from pac_enums import Direction, Tile
from pacman import PacMan

tile_set = pygame.image.load("./assets/tileset.png").convert_alpha()

pacman_set = pygame.image.load("./assets/pacman.png").convert_alpha()

pac_dir_to_rot = {
    Direction.UP: 0,
    Direction.DOWN: 180,
    Direction.LEFT: 90,
    Direction.RIGHT: 270,
    Direction.NONE: 0,
}

_pacman_cache = {}
_pacman_dying_cache = {}
_tile_cache = {}
_ghost_cache = {}


ghost_dir_to_index = {
    Direction.RIGHT: 0,
    Direction.LEFT: 1,
    Direction.UP: 2,
    Direction.DOWN: 3,
    Direction.NONE: 3,
}


def get_ghost_sprite(
    idle: int,
    direction: Direction,
    color: int,
):
    key = (idle, direction, color)
    if key in _ghost_cache:
        return _ghost_cache[key]
    index = ghost_dir_to_index[direction]

    sprite = pacman_set.subsurface(
        pygame.Rect((index * 2 + idle) * 16, (4 + color) * 16, 16, 16)
    )
    sprite = pygame.transform.scale(sprite, (16, 16))
    _ghost_cache[key] = sprite
    return sprite


def get_scared_ghost_sprite(idle: int, direction: Direction, blink: int):
    key = (idle, direction, 0, blink)
    if key in _ghost_cache:
        return _ghost_cache[key]
    rect = None
    if blink == 0 or blink == 1:
        rect = pygame.Rect((8 + blink * 2 + idle) * 16, 4 * 16, 16, 16)
    if blink == 3:
        index = ghost_dir_to_index[direction]
        rect = pygame.Rect((8 + index) * 16, 5 * 16, 16, 16)
    assert rect != None
    sprite = pacman_set.subsurface(rect)
    sprite = pygame.transform.scale(sprite, (16, 16))
    _ghost_cache[key] = sprite
    return sprite


def get_pacman_sprite(mouth: int, direction: Direction):
    key = (mouth, direction)
    if key in _pacman_cache:
        return _pacman_cache[key]

    if mouth == 0:
        rect = pygame.Rect(32, 0, 16, 16)
    elif mouth == 1 or mouth == 3:
        rect = pygame.Rect(16, 32, 16, 16)
    else:
        rect = pygame.Rect(0, 32, 16, 16)
    sprite = pacman_set.subsurface(rect)
    sprite = pygame.transform.rotate(sprite, pac_dir_to_rot[direction])
    sprite = pygame.transform.scale(sprite, (16, 16))
    _pacman_cache[key] = sprite
    return sprite


def get_pacman_dying_sprite(death: int, direction: Direction):
    key = (death, direction)
    if key in _pacman_dying_cache:
        return _pacman_dying_cache[key]

    if death == 0:
        rect = pygame.Rect(32, 0, 16, 16)
    elif death == 1:
        rect = pygame.Rect(16, 32, 16, 16)
    else:
        rect = pygame.Rect((death + 1) * 16, 0, 16, 16)
    sprite = tile_set.subsurface(rect)
    sprite = pygame.transform.rotate(sprite, pac_dir_to_rot[direction])
    sprite = pygame.transform.scale(sprite, (16, 16))
    _pacman_dying_cache[key] = sprite
    return sprite


@dataclass(frozen=True)
class RenderTile:
    rotation: int
    tiles_set_index: int


def get_tile_sprite(tile: RenderTile):
    if tile in _tile_cache:
        return _tile_cache[tile]

    rect = pygame.Rect(0, tile.tiles_set_index * 8, 8, 8)
    sprite = tile_set.subsurface(rect)
    sprite = pygame.transform.rotate(sprite, tile.rotation)
    sprite = pygame.transform.scale(sprite, (16, 16))
    _tile_cache[tile] = sprite
    return sprite


def bake_tiles(game: PacMan) -> list[list[RenderTile | None]]:
    baked = []
    h = game.h
    w = game.w
    for y, row in enumerate(game.grid):
        baked_row: list[RenderTile | None] = []
        for x, tile in enumerate(row):
            if not Tile.is_solid(tile):
                baked_row.append(None)
                continue
            above = game.grid[(y + 1) % h][x]
            right = game.grid[y][(x + 1) % w]
            below = game.grid[(y - 1) % h][x]
            left = game.grid[y][(x - 1) % w]

            above_solid = Tile.is_solid(above)
            right_solid = Tile.is_solid(right)
            below_solid = Tile.is_solid(below)
            left_solid = Tile.is_solid(left)

            neighbors = [above_solid, right_solid, below_solid, left_solid].count(True)

            match tile:
                case Tile.BORDER:
                    index = 0
                case Tile.SOLID:
                    index = 3
                case Tile.JAIL_WALL:
                    index = 6
                case Tile.JAIL_DOOR:
                    index = 10
                case _:
                    baked_row.append(None)
                    continue

            if neighbors == 1:
                baked_row.append(None)
                continue
            if neighbors == 2 or neighbors == 3:
                if right_solid and left_solid:
                    if tile == Tile.JAIL_WALL:
                        if right == Tile.JAIL_DOOR:
                            baked_row.append(RenderTile(0, index + 2))
                            continue
                        if left == Tile.JAIL_DOOR:
                            baked_row.append(RenderTile(180, index + 3))
                            continue
                    baked_row.append(RenderTile(0 if above_solid else 180, index))
                    continue
                if above_solid and below_solid:
                    baked_row.append(RenderTile(90 if right_solid else 270, index))
                    continue
                if right_solid:
                    baked_row.append(RenderTile(90 if below_solid else 0, index + 1))
                    continue
                if left_solid:
                    baked_row.append(RenderTile(180 if below_solid else 270, index + 1))
                    continue
            if neighbors == 4:
                if not Tile.is_solid(game.grid[(y + 1) % h][(x + 1) % w]):
                    baked_row.append(RenderTile(0, index + 2))
                    continue
                if not Tile.is_solid(game.grid[(y - 1) % h][(x + 1) % w]):
                    baked_row.append(RenderTile(90, index + 2))
                    continue
                if not Tile.is_solid(game.grid[(y + 1) % h][(x - 1) % w]):
                    baked_row.append(RenderTile(270, index + 2))
                    continue
                if not Tile.is_solid(game.grid[(y - 1) % h][(x - 1) % w]):
                    baked_row.append(RenderTile(180, index + 2))
                    continue
            baked_row.append(None)
            continue

        baked.append(baked_row)
    return baked
