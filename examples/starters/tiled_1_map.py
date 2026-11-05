"""
Starter: show a Tiled map - the smallest Tiled program.

Shows: TiledMap loads the .tmx file, World draws it.
No camera and no zoom: the window is the same size as the map.
Try: open ../assets/level1.tmx in Tiled, paint some tiles, save, run again.

Next step: tiled_2_player_walls.py (add a player and walls)
Find out more: PowerPoint "Building levels in Tiled" and "Sprites, levels and cameras",
Student Guide 6 "Tiled levels", full example: examples/tiled_example.py
Needs: pip install pytmx
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import TiledMap, World

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 960, 640     # the size of level1.tmx (30 x 20 tiles of 32 pixels)
FPS = 60


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, level, world
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: Tiled map")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    level = TiledMap(os.path.join(ASSETS, "level1.tmx"))   # load the map
    world = World(level)                                    # draws it (no camera needed)


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here
    world.update(tick)           # animates tiles, e.g. the water


def draw_game():
    """Draw everything, then show it."""
    screen.fill((0, 0, 0))

    # >>> Objects with draw(screen) go here
    world.draw(screen)           # ground, then midground, then foreground

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
