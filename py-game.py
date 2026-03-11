import pygame

from pacman import Direction, PacMan, Tile


SCALE = 3

pygame.init()
game = PacMan()
BASE_WIDTH, BASE_HEIGHT = game.w * 16, game.h * 16
SCREEN_WIDTH, SCREEN_HEIGHT = game.w * 8 * SCALE, game.h * 8 * SCALE
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()
running = True
time = 0

from sprites import RenderTile, bake_tiles, get_pacman_sprite, get_tile_sprite

maze_surface = pygame.Surface((BASE_WIDTH, BASE_HEIGHT))
for y, row in enumerate(bake_tiles(game)):
    for x, tile in enumerate(row):
        if tile == None:
            continue
        maze_surface.blit(
            get_tile_sprite(tile),
            (x * 16, y * 16),
        )

render_surface = pygame.Surface((BASE_WIDTH, BASE_HEIGHT))

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            break
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_UP and game.direction != Direction.UP:
                game.direction = Direction.UP
            if event.key == pygame.K_DOWN and game.direction != Direction.DOWN:
                game.direction = Direction.DOWN
            if event.key == pygame.K_LEFT and game.direction != Direction.LEFT:
                game.direction = Direction.LEFT
            if event.key == pygame.K_RIGHT and game.direction != Direction.RIGHT:
                game.direction = Direction.RIGHT
    dt = clock.tick(60)
    time += dt
    game.process(dt)

    render_surface.fill("black")
    render_surface.blit(maze_surface, (0, 0))

    for y, row in enumerate(game.grid):
        for x, tile in enumerate(row):
            if tile == Tile.POWER:
                index = 11
            elif tile == Tile.DOT:
                index = 12
            else:
                continue

            render_surface.blit(
                get_tile_sprite(
                    RenderTile(
                        0,
                        index,
                    )
                ),
                (x * 16, y * 16),
            )

    render_surface.blit(
        get_pacman_sprite((time // 60) % 4, game.direction),
        (game.pac_f_x * 16, game.pac_f_y * 16),
    )

    pygame.transform.scale(render_surface, (SCREEN_WIDTH, SCREEN_HEIGHT), screen)
    pygame.display.flip()

pygame.quit()
