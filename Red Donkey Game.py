import pygame, sys

pygame.init()

# Constants
WIDTH, HEIGHT = 400, 500
FPS = 30
BG_COLOR = (245, 222, 179)
BLOCK_COLOR = (139, 69, 19)
RED_DONKEY_COLOR = (255, 0, 0)
TEXT_COLOR = (0, 0, 0)
FONT = pygame.font.Font(None, 24)

ROWS, COLS = 5, 4
CELL_SIZE = WIDTH // COLS

class Block:
    def __init__(self, r, c, h, w, color, name):
        self.r, self.c, self.h, self.w = r, c, h, w
        self.color, self.name = color, name
        self.rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE,
                                w * CELL_SIZE, h * CELL_SIZE)

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, (0,0,0), self.rect, 2)
        text = FONT.render(self.name, True, TEXT_COLOR)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)

    def move(self, dr, dc, board):
        new_r, new_c = self.r + dr, self.c + dc
        if new_r < 0 or new_c < 0 or new_r + self.h > ROWS or new_c + self.w > COLS:
            return False
        for other in board.blocks:
            if other == self: 
                continue
            if (new_r < other.r + other.h and new_r + self.h > other.r and
                new_c < other.c + other.w and new_c + self.w > other.c):
                return False
        self.r, self.c = new_r, new_c
        self.rect.topleft = (self.c * CELL_SIZE, self.r * CELL_SIZE)
        return True

class Board:
    def __init__(self):
        self.blocks = []
        self.init_blocks()

    def init_blocks(self):
        # Red Donkey (2x2)
        self.blocks.append(Block(0, 1, 2, 2, RED_DONKEY_COLOR, "R"))
        # Guan Yu (2x1 vertical)
        self.blocks.append(Block(2, 0, 2, 1, BLOCK_COLOR, "G"))
        # Huang Zhong (1x2 horizontal)
        self.blocks.append(Block(2, 2, 1, 2, BLOCK_COLOR, "H"))
        # Cao Cao (1x2 horizontal)
        self.blocks.append(Block(3, 2, 1, 2, BLOCK_COLOR, "C"))
        # Small blocks
        self.blocks.append(Block(3, 0, 1, 1, BLOCK_COLOR, "S1"))
        self.blocks.append(Block(4, 1, 1, 1, BLOCK_COLOR, "S2"))
        self.blocks.append(Block(4, 2, 1, 1, BLOCK_COLOR, "S3"))

    def draw(self, surface):
        for r in range(ROWS):
            for c in range(COLS):
                rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(surface, (210, 180, 140), rect, 1)
        for block in self.blocks:
            block.draw(surface)

    def get_block_at(self, pos):
        for block in self.blocks:
            if block.rect.collidepoint(pos):
                return block
        return None

    def is_solved(self):
        for block in self.blocks:
            if block.name == "R":
                return block.r == 3 and block.c == 1
        return False

def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Red Donkey Puzzle")
    clock = pygame.time.Clock()

    board = Board()
    selected_block = None
    dragging = False
    offset_x = offset_y = 0

    instructions = [
        "Click and drag blocks to move.",
        "Goal: Move the Red Donkey (R) to bottom center.",
        "Press ESC to quit."
    ]

    # Counters
    move_count = 0
    start_ticks = pygame.time.get_ticks()  # start time
    solved_time = None  # freeze time when solved

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                block = board.get_block_at(pos)
                if block:
                    selected_block = block
                    dragging = True
                    offset_x = pos[0] - block.rect.x
                    offset_y = pos[1] - block.rect.y
            elif event.type == pygame.MOUSEBUTTONUP:
                if dragging and selected_block:
                    new_c = round(selected_block.rect.x / CELL_SIZE)
                    new_r = round(selected_block.rect.y / CELL_SIZE)
                    dr = new_r - selected_block.r
                    dc = new_c - selected_block.c
                    moved_this_action = False

                    if dr != 0 and dc != 0:
                        # invalid diagonal; snap back
                        selected_block.rect.topleft = (selected_block.c * CELL_SIZE,
                                                       selected_block.r * CELL_SIZE)
                    else:
                        if dr != 0:
                            step = 1 if dr > 0 else -1
                            for _ in range(abs(dr)):
                                if selected_block.move(step, 0, board):
                                    moved_this_action = True
                                else:
                                    break
                        elif dc != 0:
                            step = 1 if dc > 0 else -1
                            for _ in range(abs(dc)):
                                if selected_block.move(0, step, board):
                                    moved_this_action = True
                                else:
                                    break
                        selected_block.rect.topleft = (selected_block.c * CELL_SIZE,
                                                       selected_block.r * CELL_SIZE)

                    if moved_this_action:
                        move_count += 1

                    selected_block = None
                    dragging = False
            elif event.type == pygame.MOUSEMOTION:
                if dragging and selected_block:
                    mouse_x, mouse_y = event.pos
                    dx = mouse_x - offset_x
                    dy = mouse_y - offset_y
                    delta_x = dx - selected_block.rect.x
                    delta_y = dy - selected_block.rect.y
                    if abs(delta_x) > abs(delta_y):
                        delta_y = 0
                        if abs(delta_x) > CELL_SIZE:
                            delta_x = CELL_SIZE if delta_x > 0 else -CELL_SIZE
                    else:
                        delta_x = 0
                        if abs(delta_y) > CELL_SIZE:
                            delta_y = CELL_SIZE if delta_y > 0 else -CELL_SIZE
                    selected_block.rect.x += delta_x
                    selected_block.rect.y += delta_y

        screen.fill(BG_COLOR)
        board.draw(screen)

        # Instructions (same placement as original)
        for i, line in enumerate(instructions):
            text = FONT.render(line, True, TEXT_COLOR)
            screen.blit(text, (10, HEIGHT - 90 + i*25))

        # Timer: freeze when solved
        if solved_time is None:
            elapsed_seconds = (pygame.time.get_ticks() - start_ticks) // 1000
        else:
            elapsed_seconds = solved_time

        # Counters display
        move_text = FONT.render(f"Moves: {move_count}", True, TEXT_COLOR)
        time_text = FONT.render(f"Time: {elapsed_seconds}s", True, TEXT_COLOR)
        screen.blit(move_text, (10, HEIGHT - 30))
        screen.blit(time_text, (WIDTH - 140, HEIGHT - 30))

        # Win text and time freeze
        if board.is_solved():
            if solved_time is None:
                solved_time = (pygame.time.get_ticks() - start_ticks) // 1000
            win_text = FONT.render("You solved it!", True, (0, 128, 0))
            win_rect = win_text.get_rect(center=(WIDTH//2, HEIGHT-30))
            screen.blit(win_text, win_rect)

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()