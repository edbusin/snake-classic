"""
🐍 SNAKE CLASSIC — Python + Pygame
"""

import pygame
import random
import sys

# ─── Config ───────────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 600, 600
CELL_SIZE = 30
COLS = WIDTH // CELL_SIZE
ROWS = HEIGHT // CELL_SIZE
FPS = 10

# Cores
BLACK   = (10, 10, 10)
GREEN   = (0, 220, 80)
DARK_GREEN = (0, 160, 50)
RED     = (240, 40, 40)
WHITE   = (240, 240, 240)
GRAY    = (40, 40, 40)
YELLOW  = (255, 220, 0)

# Direções
UP    = (0, -1)
DOWN  = (0, 1)
LEFT  = (-1, 0)
RIGHT = (1, 0)

# ─── Classes ──────────────────────────────────────────────────────────────────

class Snake:
    def __init__(self):
        start_x = COLS // 2
        start_y = ROWS // 2
        self.body = [(start_x, start_y)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.grow_flag = False

    def set_direction(self, dir):
        # Não permite virar 180 graus
        if (dir[0] != -self.direction[0] or dir[1] != -self.direction[1]):
            self.next_direction = dir

    def move(self):
        self.direction = self.next_direction
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])

        # Colisão com borda — game over
        if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
            return False

        # Colisão com o próprio corpo
        if new_head in self.body:
            return False

        self.body.insert(0, new_head)
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False
        return True

    def grow(self):
        self.grow_flag = True

    def head(self):
        return self.body[0]

    def draw(self, surface):
        for i, (x, y) in enumerate(self.body):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = GREEN if i == 0 else DARK_GREEN
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 2)

        # Olhos na cabeça
        hx, hy = self.body[0]
        cx, cy = hx * CELL_SIZE + CELL_SIZE // 2, hy * CELL_SIZE + CELL_SIZE // 2
        dx, dy = self.direction
        for ox, oy in [(-4, -4), (4, -4)]:
            if dx != 0:
                ox, oy = (dx * 5 + ox, oy)
            else:
                ox, oy = (ox, dy * 5 + oy)
            pygame.draw.circle(surface, WHITE, (cx + ox, cy + oy), 4)
            pygame.draw.circle(surface, BLACK, (cx + ox, cy + oy), 2)


class Food:
    def __init__(self, snake_body):
        self.position = self._random_pos(snake_body)

    def _random_pos(self, snake_body):
        while True:
            pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
            if pos not in snake_body:
                return pos

    def draw(self, surface):
        x, y = self.position
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(surface, RED, rect)
        pygame.draw.rect(surface, (200, 0, 0), rect, 2)
        # Brilho
        inner = pygame.Rect(x * CELL_SIZE + 5, y * CELL_SIZE + 5, 8, 8)
        pygame.draw.rect(surface, (255, 100, 100), inner)


class SpecialFood:
    def __init__(self, snake_body):
        self.position = self._random_pos(snake_body)
        self.timer = 80  # frames até desaparecer

    def _random_pos(self, snake_body):
        while True:
            pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
            if pos not in snake_body:
                return pos

    def draw(self, surface):
        x, y = self.position
        cx, cy = x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2
        # Estrela dourada
        points = []
        for i in range(5):
            angle = -90 + i * 72
            points.append((
                cx + 12 * pygame.math.Vector2(1, 0).rotate(angle).x,
                cy + 12 * pygame.math.Vector2(1, 0).rotate(angle).y,
            ))
            angle2 = -90 + i * 72 + 36
            points.append((
                cx + 6 * pygame.math.Vector2(1, 0).rotate(angle2).x,
                cy + 6 * pygame.math.Vector2(1, 0).rotate(angle2).y,
            ))
        pygame.draw.polygon(surface, YELLOW, points)
        pygame.draw.polygon(surface, (200, 170, 0), points, 2)


# ─── Funções ──────────────────────────────────────────────────────────────────

def draw_grid(surface):
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(surface, GRAY, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(surface, GRAY, (0, y), (WIDTH, y))


def show_score(surface, score, high_score):
    font = pygame.font.SysFont("monospace", 28, bold=True)
    score_text = font.render(f"SCORE: {score}", True, WHITE)
    high_text = font.render(f"HIGH: {high_score}", True, (150, 150, 150))
    surface.blit(score_text, (15, 10))
    surface.blit(high_text, (WIDTH - high_text.get_width() - 15, 10))


def game_over_screen(surface, score, high_score):
    font_big = pygame.font.SysFont("monospace", 52, bold=True)
    font_small = pygame.font.SysFont("monospace", 24)

    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(200)
    overlay.fill(BLACK)
    surface.blit(overlay, (0, 0))

    game_over = font_big.render("GAME OVER", True, RED)
    score_text = font_small.render(f"Score: {score}", True, WHITE)
    high_text = font_small.render(f"High Score: {high_score}", True, YELLOW if score >= high_score else (150, 150, 150))
    restart_text = font_small.render("Pressione R para reiniciar ou ESC para sair", True, (180, 180, 180))

    surface.blit(game_over, (WIDTH // 2 - game_over.get_width() // 2, HEIGHT // 2 - 80))
    surface.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2))
    surface.blit(high_text, (WIDTH // 2 - high_text.get_width() // 2, HEIGHT // 2 + 40))
    surface.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 100))

    pygame.display.flip()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("🐍 Snake Classic")
    clock = pygame.time.Clock()

    high_score = 0
    running = True

    while running:
        # ─── Inicializar jogo ────────────────────────────────────────────
        snake = Snake()
        food = Food(snake.body)
        special = None
        special_counter = 0
        score = 0
        game_over = False
        paused = False

        # ─── Loop principal ──────────────────────────────────────────────
        while not game_over:
            dt = clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if game_over:
                        if event.key == pygame.K_r:
                            game_over = True  # sai do loop, reinicia
                            break
                        elif event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()
                    else:
                        if event.key == pygame.K_UP or event.key == pygame.K_w:
                            snake.set_direction(UP)
                        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                            snake.set_direction(DOWN)
                        elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                            snake.set_direction(LEFT)
                        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                            snake.set_direction(RIGHT)
                        elif event.key == pygame.K_p:
                            paused = not paused
                        elif event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()

            if paused:
                font = pygame.font.SysFont("monospace", 48, bold=True)
                pause_text = font.render("PAUSADO", True, YELLOW)
                screen.blit(pause_text, (WIDTH // 2 - pause_text.get_width() // 2, HEIGHT // 2 - 30))
                pygame.display.flip()
                continue

            # ─── Spawn de comida especial ─────────────────────────────────
            special_counter += 1
            if special is None and special_counter > 30 and random.random() < 0.02:
                special = SpecialFood(snake.body)
                special_counter = 0

            # ─── Movimento ────────────────────────────────────────────────
            alive = snake.move()
            if not alive:
                game_over = True
                break

            # ─── Comer comida normal ──────────────────────────────────────
            if snake.head() == food.position:
                snake.grow()
                score += 1
                food = Food(snake.body)

            # ─── Comer comida especial ────────────────────────────────────
            if special and snake.head() == special.position:
                snake.grow()
                score += 3
                special = None
                special_counter = 0

            # ─── Timer da comida especial ─────────────────────────────────
            if special:
                special.timer -= 1
                if special.timer <= 0:
                    special = None

            # ─── Desenhar ─────────────────────────────────────────────────
            screen.fill(BLACK)
            draw_grid(screen)
            snake.draw(screen)
            food.draw(screen)
            if special:
                special.draw(screen)
            show_score(screen, score, high_score)
            pygame.display.flip()

        # ─── Tela de Game Over ────────────────────────────────────────────
        if score > high_score:
            high_score = score
        game_over_screen(screen, score, high_score)

        # Esperar input do jogador
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        waiting = False
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            clock.tick(10)


if __name__ == "__main__":
    main()
