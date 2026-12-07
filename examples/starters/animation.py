"""
Starter: an animated sprite from a sprite sheet.

Shows: an Animator cuts player_sheet.png into frames (3 rows x 4 columns of
32 x 32 pixels) and plays "walk" or "idle". A SpriteObject shows it.
Hold the arrow keys to walk, let go to stand still.
Try: change frame_rate, or add an animation from row 2: [(2, 0), (2, 1), (2, 2), (2, 3)]

Find out more: PowerPoint "Sprites, levels and cameras",
Student Guide 6 "Sprite sheets", full example: examples/animator_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import SpriteObject, Animator, KeyboardInput

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
SPEED = 200


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, player, keys
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: animation")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    # The sheet is a grid of pictures: (row, column) picks one frame
    walk = Animator(os.path.join(ASSETS, "player_sheet.png"), from_sheet=True,
                    tile_width=32, tile_height=32, rows=3, cols=4, frame_rate=8)
    walk.add_animation("idle", [(0, 0), (0, 1), (0, 2), (0, 3)])   # row 0
    walk.add_animation("walk", [(1, 0), (1, 1), (1, 2), (1, 3)])   # row 1
    player = SpriteObject(368, 268, 64, 64, animator=walk)          # drawn 2x bigger

    keys = KeyboardInput()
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
    dx = keys.is_pressed("right") - keys.is_pressed("left")
    player.move(dx * SPEED * tick / 1000, 0)

    # play() only restarts when the animation changes, so call it every frame
    player.animator.play("walk" if dx else "idle")
    player.update(tick)                  # moves the animation on to the next frame


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    player.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
