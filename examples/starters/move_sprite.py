"""
Starter: move a sprite with the arrow keys.

Shows: a SpriteObject (a coloured box) and KeyboardInput.
is_pressed() is True every frame a key is held, so it is good for moving.
tick makes the speed the same on fast and slow computers.
Try: change SPEED, or give the box a picture: image=os.path.join(ASSETS, "coin.png")

Next: animation.py (make it walk), then platformer_1_gravity.py
Find out more: PowerPoint "Keyboard, mouse and sound" and "Sprites, levels and cameras",
Student Guide 5 "Pressed or held?" and 6 "Sprites", full example: examples/sprite_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import SpriteObject, KeyboardInput

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
SPEED = 300          # pixels per second


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, player, keys
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: move a sprite")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    player = SpriteObject(380, 280, 40, 40, bg=(60, 120, 255))   # x, y, width, height

    keys = KeyboardInput()
    keys.bind("left", "left", "a")       # a name, then the keys for it
    keys.bind("right", "right", "d")
    keys.bind("up", "up", "w")
    keys.bind("down", "down", "s")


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

    # True - False = 1, False - True = -1, so dx is -1 (left), 0 or 1 (right)
    dx = keys.is_pressed("right") - keys.is_pressed("left")
    dy = keys.is_pressed("down") - keys.is_pressed("up")
    step = SPEED * tick / 1000           # pixels to move this frame
    player.move(dx * step, dy * step)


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
