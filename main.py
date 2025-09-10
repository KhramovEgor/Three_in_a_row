import pygame
import random
import sys
import time

pygame.init()
WIDTH, HEIGHT = 800, 800
TILE_SIZE = WIDTH // 10
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("3 в ряд — Меню")

FONT = pygame.font.SysFont("Verdana", 24)
BIG_FONT = pygame.font.SysFont("Verdana", 42)
COLORS = [
    (255, 105, 97), (119, 221, 119), (100, 149, 237),
    (255, 255, 153), (216, 191, 216)
]

ROWS, COLS = 10, 10
MAX_TIME_LIMIT = 15
MIN_TIME_LIMIT = 3
high_score = 0

class Button:
    def __init__(self, rect, text, action):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.action = action

    def draw(self, mouse_pos):
        color = (100, 100, 200) if self.rect.collidepoint(mouse_pos) else (70, 70, 150)
        pygame.draw.rect(SCREEN, color, self.rect, border_radius=10)
        pygame.draw.rect(SCREEN, (255, 255, 255), self.rect, 2, border_radius=10)
        text_surf = FONT.render(self.text, True, (255, 255, 255))
        SCREEN.blit(text_surf, text_surf.get_rect(center=self.rect.center))

    def click(self, mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            self.action()

def main_menu():
    global high_score
    play_button = Button((300, 320, 200, 60), "Играть", start_game)
    quit_button = Button((300, 420, 200, 60), "Выход", sys.exit)
    buttons = [play_button, quit_button]

    while True:
        SCREEN.fill((25, 25, 35))
        title = BIG_FONT.render("3 в ряд", True, (255, 255, 255))
        SCREEN.blit(title, title.get_rect(center=(WIDTH // 2, 150)))

        hs_text = FONT.render(f"Рекорд: {high_score}", True, (255, 255, 255))
        SCREEN.blit(hs_text, hs_text.get_rect(center=(WIDTH // 2, 240)))

        mouse_pos = pygame.mouse.get_pos()
        for button in buttons:
            button.draw(mouse_pos)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for button in buttons:
                    button.click(mouse_pos)

def create_board():
    while True:
        board = [[random.randint(0, 4) for _ in range(COLS)] for _ in range(ROWS)]
        if not any(any(row) for row in find_matches(board)):
            return board

def draw_board(board, score, time_left, selected=None, falling=None):
    SCREEN.fill((30, 30, 40))
    for y in range(ROWS):
        for x in range(COLS):
            color = COLORS[board[y][x]]
            rect_y = y * TILE_SIZE
            if falling and (x, y) in falling:
                rect_y += falling[(x, y)]
            rect = pygame.Rect(x * TILE_SIZE + 5, rect_y + 5, TILE_SIZE - 10, TILE_SIZE - 10)
            shadow = rect.move(4, 4)
            pygame.draw.rect(SCREEN, (20, 20, 25), shadow, border_radius=12)
            gradient_color = tuple(min(255, c + 50) for c in color)
            pygame.draw.rect(SCREEN, gradient_color, rect, border_radius=12)
            inner_rect = rect.inflate(-6, -6)
            pygame.draw.rect(SCREEN, color, inner_rect, border_radius=10)

            if selected == (x, y):
                outline = rect.inflate(6, 6)
                pygame.draw.rect(SCREEN, (255, 255, 255), outline, width=3, border_radius=14)

    score_text = FONT.render(f"Очки: {score}", True, (255, 255, 255))
    SCREEN.blit(score_text, (10, 10))

    time_text = FONT.render(f"{time_left:.1f}с", True, (255, 255, 255))
    SCREEN.blit(time_text, (WIDTH - time_text.get_width() - 10, 10))

    pygame.display.flip()


def find_matches(board):
    matched = [[False] * COLS for _ in range(ROWS)]
    for y in range(ROWS):
        for x in range(COLS - 2):
            if board[y][x] == board[y][x + 1] == board[y][x + 2]:
                matched[y][x] = matched[y][x + 1] = matched[y][x + 2] = True
    for x in range(COLS):
        for y in range(ROWS - 2):
            if board[y][x] == board[y + 1][x] == board[y + 2][x]:
                matched[y][x] = matched[y + 1][x] = matched[y + 2][x] = True
    return matched

def get_match_coords(matched):
    return [(x, y) for y in range(ROWS) for x in range(COLS) if matched[y][x]]

def animate_matches(board, matched_coords):
    for alpha in [255, 180, 100, 50, 0]:
        SCREEN.fill((30, 30, 40))
        for y in range(ROWS):
            for x in range(COLS):
                color = COLORS[board[y][x]]
                rect = pygame.Rect(x * TILE_SIZE + 5, y * TILE_SIZE + 5, TILE_SIZE - 10, TILE_SIZE - 10)
                surface = pygame.Surface((TILE_SIZE - 10, TILE_SIZE - 10), pygame.SRCALPHA)
                surface.set_alpha(alpha if (x, y) in matched_coords else 255)
                surface.fill(color)
                pygame.draw.rect(surface, (0, 0, 0), surface.get_rect(), 1, border_radius=10)
                SCREEN.blit(surface, rect)
        pygame.display.flip()
        pygame.time.delay(50)

def animate_falling(board, fall_map):
    max_offset = max(fall_map.values(), default=0)
    for step in range(0, max_offset * TILE_SIZE + 1, 10):
        falling = {}
        for (x, y), offset in fall_map.items():
            falling[(x, y + offset)] = -step + offset * TILE_SIZE
        draw_board(board, score=0, time_left=0, falling=falling)
        pygame.time.delay(30)

def remove_matches_with_fall(board, matched):
    removed = 0
    fall_map = {}
    for x in range(COLS):
        col = [board[y][x] for y in range(ROWS)]
        new_col = []
        falls = 0
        for y in reversed(range(ROWS)):
            if not matched[y][x]:
                new_col.insert(0, col[y])
            else:
                removed += 1
                falls += 1
        for _ in range(falls):
            new_col.insert(0, random.randint(0, 4))
        for y in range(ROWS):
            if new_col[y] != board[y][x]:
                fall_map[(x, y - falls if y - falls >= 0 else 0)] = falls
            board[y][x] = new_col[y]
    animate_falling(board, fall_map)
    return removed

def are_adjacent(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1

def start_game():
    global high_score
    board = create_board()
    selected = None
    score = 0
    move_count = 0
    time_limit = MAX_TIME_LIMIT
    last_action_time = time.time()

    clock = pygame.time.Clock()
    running = True

    while running:
        current_time = time.time()
        elapsed = current_time - last_action_time
        draw_board(board, score, time_limit - elapsed, selected)

        if elapsed >= time_limit:
            if score > high_score:
                high_score = score
            return

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()
                x //= TILE_SIZE
                y //= TILE_SIZE
                if selected:
                    if are_adjacent(selected, (x, y)):
                        sx, sy = selected
                        board[sy][sx], board[y][x] = board[y][x], board[sy][sx]
                        matched = find_matches(board)
                        if any(any(row) for row in matched):
                            coords = get_match_coords(matched)
                            animate_matches(board, coords)
                            removed = remove_matches_with_fall(board, matched)
                            score += removed * 10
                            move_count += 1
                            if move_count % 20 == 0 and time_limit > MIN_TIME_LIMIT:
                                time_limit -= 1
                            last_action_time = time.time()
                        else:
                            board[sy][sx], board[y][x] = board[y][x], board[sy][sx]
                        selected = None
                    else:
                        selected = (x, y)
                else:
                    selected = (x, y)

        matched = find_matches(board)
        if any(any(row) for row in matched):
            coords = get_match_coords(matched)
            animate_matches(board, coords)
            removed = remove_matches_with_fall(board, matched)
            score += removed * 10
            move_count += 1
            if move_count % 20 == 0 and time_limit > MIN_TIME_LIMIT:
                time_limit -= 1
            last_action_time = time.time()

        clock.tick(60)

if __name__ == "__main__":
    main_menu()

