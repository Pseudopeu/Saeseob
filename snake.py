import pygame
import random

pygame.init()
pygame.display.init()
pygame.font.init()

WIDTH = 800
HEIGHT = 600
BLOCK_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cute Snake Game")

icon = pygame.Surface((32, 32), pygame.SRCALPHA)
pygame.draw.circle(icon, (255, 150, 190), (16, 16), 14)
pygame.display.set_icon(icon)

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28, bold=True)

BG_COLOR = (255, 245, 255)
GRID_COLOR = (235, 225, 255)
SNAKE_COLOR = (110, 190, 225)
SNAKE_BODY_COLOR = (180, 235, 255)
APPLE_COLOR = (255, 120, 160)
APPLE_CENTER_COLOR = (255, 200, 220)
TEXT_COLOR = (55, 35, 95)

running = True
paused = False
game_over = False

snake_pos = [100, 100]
direction = [BLOCK_SIZE, 0]
next_direction = direction[:]
body = []
snake_length = 5
score = 0
apple_pos = [0, 0]


def reset_game():
    global snake_pos, direction, next_direction, body, snake_length, score, apple_pos, paused, game_over
    snake_pos = [100, 100]
    direction = [BLOCK_SIZE, 0]
    next_direction = direction[:]
    body = []
    snake_length = 5
    score = 0
    paused = False
    game_over = False
    for i in range(snake_length):
        body.append([snake_pos[0] - i * BLOCK_SIZE, snake_pos[1]])
    apple_pos = spawn_apple(body)


def spawn_apple(snake_body):
    while True:
        pos = [
            random.randrange(0, WIDTH - BLOCK_SIZE, BLOCK_SIZE),
            random.randrange(0, HEIGHT - BLOCK_SIZE, BLOCK_SIZE),
        ]
        if pos not in snake_body:
            return pos


def draw_grid():
    for x in range(0, WIDTH, BLOCK_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, BLOCK_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (WIDTH, y))


def draw_text(text, position, color=TEXT_COLOR):
    surface = font.render(text, True, color)
    screen.blit(surface, position)


def draw_snake():
    for index, segment in enumerate(body):
        rect = pygame.Rect(segment[0], segment[1], BLOCK_SIZE, BLOCK_SIZE)
        color = SNAKE_COLOR if index == 0 else SNAKE_BODY_COLOR
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, (255, 255, 255), rect, 1)

    head = body[0]
    head_center = (head[0] + BLOCK_SIZE // 2, head[1] + BLOCK_SIZE // 2)
    pygame.draw.circle(screen, SNAKE_COLOR, head_center, BLOCK_SIZE // 2)
    pygame.draw.circle(screen, (255, 255, 255), (head_center[0] - 4, head_center[1] - 4), 3)
    pygame.draw.circle(screen, (255, 255, 255), (head_center[0] + 4, head_center[1] - 4), 3)


def draw_apple():
    apple_rect = pygame.Rect(apple_pos[0], apple_pos[1], BLOCK_SIZE, BLOCK_SIZE)
    pygame.draw.circle(screen, APPLE_COLOR, apple_rect.center, BLOCK_SIZE // 2)
    pygame.draw.circle(screen, APPLE_CENTER_COLOR, apple_rect.center, BLOCK_SIZE // 3)
    stem_start = (apple_rect.centerx, apple_rect.top + 4)
    stem_end = (apple_rect.centerx, apple_rect.top - 6)
    pygame.draw.line(screen, (80, 50, 40), stem_start, stem_end, 3)


reset_game()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_p:
                if not game_over:
                    paused = not paused
            elif game_over:
                if event.key == pygame.K_SPACE:
                    reset_game()
            else:
                if event.key == pygame.K_LEFT and direction[0] != BLOCK_SIZE:
                    next_direction = [-BLOCK_SIZE, 0]
                elif event.key == pygame.K_RIGHT and direction[0] != -BLOCK_SIZE:
                    next_direction = [BLOCK_SIZE, 0]
                elif event.key == pygame.K_UP and direction[1] != BLOCK_SIZE:
                    next_direction = [0, -BLOCK_SIZE]
                elif event.key == pygame.K_DOWN and direction[1] != -BLOCK_SIZE:
                    next_direction = [0, BLOCK_SIZE]

    screen.fill(BG_COLOR)
    draw_grid()

    if not paused and not game_over:
        direction = next_direction[:]
        snake_pos[0] += direction[0]
        snake_pos[1] += direction[1]

        new_head = [snake_pos[0], snake_pos[1]]
        body.insert(0, new_head)
        if len(body) > snake_length:
            body.pop()

        if (
            new_head[0] < 0
            or new_head[0] > WIDTH - BLOCK_SIZE
            or new_head[1] < 0
            or new_head[1] > HEIGHT - BLOCK_SIZE
            or new_head in body[1:]
        ):
            game_over = True

        apple_rect = pygame.Rect(apple_pos[0], apple_pos[1], BLOCK_SIZE, BLOCK_SIZE)
        snake_head_rect = pygame.Rect(new_head[0], new_head[1], BLOCK_SIZE, BLOCK_SIZE)

        if snake_head_rect.colliderect(apple_rect):
            snake_length += 1
            score += 10
            apple_pos = spawn_apple(body)

    draw_snake()
    draw_apple()

    draw_text(f"Score: {score}", (10, 10))
    draw_text("Use arrow keys to move!", (10, HEIGHT - 30))
    draw_text("P = pause", (WIDTH - 120, 10))

    if paused:
        draw_text("PAUSED", (WIDTH // 2 - 45, HEIGHT // 2 - 20), (255, 100, 120))
    elif game_over:
        draw_text("GAME OVER", (WIDTH // 2 - 70, HEIGHT // 2 - 20), (255, 100, 120))
        draw_text("Press SPACE to restart", (WIDTH // 2 - 110, HEIGHT // 2 + 20))

    pygame.display.update()
    clock.tick(12)

pygame.quit()    