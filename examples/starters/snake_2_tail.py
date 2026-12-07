"""
Starter: a snake with a tail that grows when it eats apples (step 2).

Builds on: snake_1_move.py. New lines are marked NEW.
Shows: length=3 gives the snake a tail. An apple sits on a random empty
cell; eat it and grow() adds a piece. Hit the wall or your own tail and
it is game over. Press Enter to play again.
Try: make it faster each time it eats (snake.move_every -= 5), or wrap=True.

Find out more: PowerPoint "Combat and effects" (Chain) and "Bigger games",
Student Guide 7 "Chain" and "Snake", full example: examples/snake_example.py
"""
import os
import sys
import random
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import Grid, Chain, KeyboardInput, Label, load_image

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
CELL = 40                     # pixels per cell
COLS, ROWS = 32, 18            # 32 x 18 cells of 40 = 1280 x 720


def new_game():
    """NEW: start (or restart) with a short snake and a new apple."""
    global snake, apple, game_over
    snake = Chain(mode="grid", grid=board, head_cell=(5, 7), length=3, move_every=150)
    apple = random.choice(snake.free_cells())     # any cell the snake isn't on
    game_over = False
    score_label.config(text="Length: 3")


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, board, snake, keys, apple, apple_picture, score_label, game_over
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: snake - tail")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    board = Grid(0, 0, cols=COLS, rows=ROWS, cell_size=CELL, show_lines=True)

    keys = KeyboardInput()
    keys.bind("up", "up", "w")
    keys.bind("down", "down", "s")
    keys.bind("left", "left", "a")
    keys.bind("right", "right", "d")
    keys.bind("restart", "return")   # NEW

    # NEW: an apple picture the size of one cell, a score and a game over flag
    apple_picture = load_image(os.path.join(ASSETS, "apple.png"), (CELL, CELL))
    score_label = Label(10, 10, "Length: 3", font_size=30)
    new_game()


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        keys.handle_event(event)


def update(tick):
    """Move, animate and check things."""
    global apple, game_over

    # >>> Objects with update(tick) go here
    keys.update(tick)
    for direction in ("up", "down", "left", "right"):
        if keys.was_pressed(direction):
            snake.turn(direction)        # turns are saved up, so quick presses aren't lost

    # NEW: after game over, wait for Enter
    if game_over:
        if keys.was_pressed("restart"):
            new_game()
        return

    snake.update(tick)                   # moves one cell when it is time
    if not snake.moved:                  # NEW: only check things after a move
        return
    if snake.hits_wall() or snake.hits_self():
        game_over = True
        score_label.config(text=f"Game over! Length {len(snake.cells)}. Enter to play again")
    elif snake.head_cell == apple:       # NEW: eat the apple
        snake.grow()
        apple = random.choice(snake.free_cells())
        score_label.config(text=f"Length: {len(snake.cells)}")


def draw_game():
    """Draw everything, then show it."""
    screen.fill((40, 70, 40))

    # >>> Objects with draw(screen) go here
    board.draw(screen)
    screen.blit(apple_picture, board.cell_rect(*apple))   # NEW: the apple in its cell
    snake.draw(screen)
    score_label.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
