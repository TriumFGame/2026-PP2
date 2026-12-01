import random
import sys
import pygame

pygame.init()

CELL_SIZE = 25
GRID_COLS = 24
GRID_ROWS = 20
HUD_HEIGHT = 48
WIDTH = GRID_COLS * CELL_SIZE
HEIGHT = GRID_ROWS * CELL_SIZE + HUD_HEIGHT

FOOD_LIFETIME_MS = 6000
BASE_FPS = 8
MAX_FPS = 22
SCORE_PER_LEVEL = 50

FOOD_VARIANTS = [
    (10, (255, 193, 7)),
    (20, (255, 112, 67)),
    (30, (171, 71, 188)),
]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Practice 11 - Snake")
clock = pygame.time.Clock()
hud_font = pygame.font.SysFont("Arial", 18, bold=True)
over_font = pygame.font.SysFont("Arial", 36, bold=True)

BG_COLOR = (24, 28, 34)
GRID_COLOR = (34, 39, 48)
HUD_COLOR = (16, 19, 24)
WALL_COLOR = (200, 55, 65)
SNAKE_HEAD_COLOR = (76, 217, 100)
SNAKE_BODY_COLOR = (46, 160, 67)
TEXT_COLOR = (240, 244, 248)


def build_border_walls():
    walls = set()
    for col in range(GRID_COLS):
        walls.add((col, 0))
        walls.add((col, GRID_ROWS - 1))
    for row in range(GRID_ROWS):
        walls.add((0, row))
        walls.add((GRID_COLS - 1, row))
    return walls


def spawn_food(snake, walls, now_ms):
    occupied = set(snake) | set(walls)
    free_cells = [
        (col, row)
        for col in range(1, GRID_COLS - 1)
        for row in range(1, GRID_ROWS - 1)
        if (col, row) not in occupied
    ]
    if not free_cells:
        return None
    cell = random.choice(free_cells)
    weight, color = random.choice(FOOD_VARIANTS)
    return {
        "cell": cell,
        "weight": weight,
        "color": color,
        "spawn_time": now_ms,
    }


def cell_to_rect(cell):
    col, row = cell
    return pygame.Rect(col * CELL_SIZE, HUD_HEIGHT + row * CELL_SIZE, CELL_SIZE, CELL_SIZE)


def main():
    walls = build_border_walls()
    center_col, center_row = GRID_COLS // 2, GRID_ROWS // 2
    snake = [(center_col, center_row), (center_col - 1, center_row), (center_col - 2, center_row)]
    direction = (1, 0)
    next_direction = (1, 0)

    score = 0
    level = 1
    fps = BASE_FPS
    food = spawn_food(snake, walls, pygame.time.get_ticks())
    game_over = False

    while True:
        clock.tick(fps)
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_r:
                    main()
                    return
                if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                    next_direction = (0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                    next_direction = (0, 1)
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                    next_direction = (-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                    next_direction = (1, 0)

        if not game_over:
            if food is not None and (now_ms - food["spawn_time"]) >= FOOD_LIFETIME_MS:
                food = spawn_food(snake, walls, now_ms)

            direction = next_direction
            head_col, head_row = snake[0]
            new_head = (head_col + direction[0], head_row + direction[1])

            out_of_bounds = not (0 <= new_head[0] < GRID_COLS and 0 <= new_head[1] < GRID_ROWS)
            hit_wall = new_head in walls
            hit_self = new_head in snake[:-1]

            if out_of_bounds or hit_wall or hit_self:
                game_over = True
            else:
                snake.insert(0, new_head)

                if food is not None and new_head == food["cell"]:
                    score += food["weight"]
                    new_level = (score // SCORE_PER_LEVEL) + 1
                    if new_level > level:
                        level = new_level
                        fps = min(MAX_FPS, BASE_FPS + (level - 1) * 2)
                    food = spawn_food(snake, walls, now_ms)
                else:
                    snake.pop()

        screen.fill(BG_COLOR)
        pygame.draw.rect(screen, HUD_COLOR, (0, 0, WIDTH, HUD_HEIGHT))

        remaining_sec = 0.0
        if food is not None:
            remaining_sec = max(0.0, (FOOD_LIFETIME_MS - (now_ms - food["spawn_time"])) / 1000.0)

        score_surf = hud_font.render(f"Score: {score} | Lvl: {level}", True, TEXT_COLOR)
        timer_surf = hud_font.render(f"Food timer: {remaining_sec:.1f}s", True, (255, 202, 40))
        screen.blit(score_surf, (14, 13))
        screen.blit(timer_surf, (WIDTH - timer_surf.get_width() - 14, 13))

        for c in range(GRID_COLS):
            for r in range(GRID_ROWS):
                pygame.draw.rect(screen, GRID_COLOR, cell_to_rect((c, r)), 1)

        for w_cell in walls:
            pygame.draw.rect(screen, WALL_COLOR, cell_to_rect(w_cell))

        if food is not None:
            f_rect = cell_to_rect(food["cell"])
            pygame.draw.circle(screen, food["color"], f_rect.center, CELL_SIZE // 2 - 2)
            val_surf = hud_font.render(str(food["weight"]), True, BG_COLOR)
            screen.blit(val_surf, val_surf.get_rect(center=f_rect.center))

        for idx, segment in enumerate(snake):
            color = SNAKE_HEAD_COLOR if idx == 0 else SNAKE_BODY_COLOR
            pygame.draw.rect(screen, color, cell_to_rect(segment).inflate(-2, -2), border_radius=4)

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT - HUD_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, HUD_HEIGHT))

            go_surf = over_font.render("GAME OVER", True, WALL_COLOR)
            info_surf = hud_font.render(
                f"Score: {score} | Level: {level} | Press R to Restart", True, TEXT_COLOR
            )
            center_y = HUD_HEIGHT + (HEIGHT - HUD_HEIGHT) // 2
            screen.blit(go_surf, go_surf.get_rect(center=(WIDTH // 2, center_y - 22)))
            screen.blit(info_surf, info_surf.get_rect(center=(WIDTH // 2, center_y + 20)))

        pygame.display.flip()


if __name__ == "__main__":
    main()
