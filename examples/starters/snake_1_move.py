"""
Starter: a snake head that moves around a grid (step 1).

Shows: a Grid (the board) and a Chain in "grid" mode with length=1, so it
is just a head. It moves one cell every move_every milliseconds by itself.
Arrow keys or WASD turn it. was_pressed() turns once per key press.
Try: change move_every=150 (smaller = faster), or wrap=True to go off one
side and come back on the other.

Next step: snake_2_tail.py (a tail, apples and game over)
Find out more: PowerPoint "Combat and effects" (Chain),
Student Guide 7 "Chain" and "Snake", full example: examples/snake_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import Grid, Chain, KeyboardInput

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
CELL = 40                     # pixels per cell
COLS, ROWS = 32, 18            # 32 x 18 cells of 40 = 1280 x 720


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, board, snake, keys
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: snake - moving")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    board = Grid(0, 0, cols=COLS, rows=ROWS, cell_size=CELL, show_lines=True)
    snake = Chain(mode="grid", grid=board, head_cell=(5, 7), length=1, move_every=150)

    keys = KeyboardInput()
    keys.bind("up", "up", "w")
    keys.bind("down", "down", "s")
    keys.bind("left", "left", "a")
    keys.bind("right", "right", "d")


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
    # >>> Objects with update(tick) go here
    keys.update(tick)
    for direction in ("up", "down", "left", "right"):
        if keys.was_pressed(direction):
            snake.turn(direction)        # turns are saved up, so quick presses aren't lost
    snake.update(tick)                   # moves one cell when it is time


def draw_game():
    """Draw everything, then show it."""
    screen.fill((40, 70, 40))

    # >>> Objects with draw(screen) go here
    board.draw(screen)
    snake.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
