"""
Starter: a Tiled map with a camera that follows the player (step 3).

Builds on: tiled_2_player_walls.py. New lines are marked NEW.
Shows: a smaller window than the map, and a Camera that follows the player
so the map scrolls. Arrow keys or WASD to move.
Try: change smooth=0.1 to 1.0 (the camera keeps up instantly).

Next step: the full examples/tiled_example.py (zoom, coins, a goal)
Find out more: PowerPoint "Building levels in Tiled" and "Sprites, levels and cameras",
Student Guide 6 "Tiled levels" and "Camera tricks", full example: examples/tiled_example.py
Needs: pip install pytmx
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import TiledMap, World, SpriteObject, TopDownBody, KeyboardInput, Camera

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 640, 480     # NEW: smaller than the map (960 x 640), so it must scroll
FPS = 60
SPEED = 200                  # pixels per second


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, level, world, player, body, keys, camera
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: Tiled map - camera")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    level = TiledMap(os.path.join(ASSETS, "level1.tmx"))   # load the map

    # NEW: a camera the size of the window, looking at a map this big
    camera = Camera(level.width, level.height, (WIDTH, HEIGHT), smooth=0.1)
    world = World(level, camera)                            # NEW: draws through the camera

    # the player starts where the "player_spawn" object is in Tiled
    x, y = level.spawn_points["player_spawn"]
    player = SpriteObject(x, y, 28, 28, bg=(60, 120, 255))  # a blue box for now
    world.add_sprite(player)                                # World draws it too

    # walls are the rectangles with the Class "collision"
    walls = [obj["rect"] for obj in level.collision_objects]
    body = TopDownBody(player, solids=walls, speed=SPEED)   # moves it, stops at walls

    camera.follow(player)        # NEW: keep the player in the middle of the window
    camera.snap()                # NEW: start there (no slide from the corner)

    # names for the movement keys
    keys = KeyboardInput()
    keys.bind("left", "left", "a")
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

    # is_pressed is True every frame the key is held: -1, 0 or 1
    dx = keys.is_pressed("right") - keys.is_pressed("left")
    dy = keys.is_pressed("down") - keys.is_pressed("up")
    body.move(dx, dy)
    body.update(tick)            # moves the player, stopping at walls

    world.update(tick)           # animates tiles, e.g. the water
    camera.update(tick)          # NEW: slides towards the player


def draw_game():
    """Draw everything, then show it."""
    screen.fill((0, 0, 0))

    # >>> Objects with draw(screen) go here
    world.draw(screen)           # ground, midground, the player, then foreground

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
