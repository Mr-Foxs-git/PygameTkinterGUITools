"""
Starter: a platformer with gravity and jumping.

Shows: PlatformerBody pulls the player down (gravity), stops it on the
floor and platforms (solids), and jumps. Left / right (or A / D) to walk,
Space (or W / Up) to jump.
was_pressed() is True for ONE frame, so holding Space jumps only once.
Try: change gravity= or jump_speed=, add max_jumps=2 for a double jump,
or add another platform to the list.

Next: the full examples/platformer_example.py (Tiled level, ladders, one-way platforms)
Find out more: PowerPoint "Movement and enemies",
Student Guide 6 "Platformer movement", full example: examples/platformer_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import SpriteObject, PlatformerBody, KeyboardInput

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, player, body, keys, solids
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: platformer with gravity")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    player = SpriteObject(100, 420, 32, 48, bg=(60, 120, 255))

    # Floors and platforms: plain boxes the player can stand on
    solids = [SpriteObject(0, HEIGHT - 40, WIDTH, 40, bg=(90, 160, 70)),       # the ground
              SpriteObject(250, 560, 160, 20, bg=(150, 110, 70)),
              SpriteObject(480, 450, 160, 20, bg=(150, 110, 70))]

    body = PlatformerBody(player, solids=solids, move_speed=250,
                          gravity=1800, jump_speed=700)

    keys = KeyboardInput()
    keys.bind("left", "left", "a")
    keys.bind("right", "right", "d")
    keys.bind("jump", "space", "up", "w")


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
    body.move(keys.is_pressed("right") - keys.is_pressed("left"))   # -1, 0 or 1
    if keys.was_pressed("jump"):
        body.jump()                      # only works when standing on something
    body.update(tick)                    # gravity, moving and landing


def draw_game():
    """Draw everything, then show it."""
    screen.fill((120, 180, 230))

    # >>> Objects with draw(screen) go here
    for solid in solids:
        solid.draw(screen)
    player.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
