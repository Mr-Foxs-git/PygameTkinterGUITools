"""
Automatic checks for the starter examples change:
World(level) with no camera draws the map without scrolling,
and World(level, camera) still works exactly like before.

Run this file in Visual Studio (right-click > Start without Debugging).
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame as pg
pg.init()
screen = pg.display.set_mode((800, 600))

import PygameTkinterGUITools as g

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "assets")
results = []


def check(name, condition):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name)


level = g.TiledMap(os.path.join(ASSETS, "level1.tmx"))

# ---------------- World with no camera ----------------
still = g.World(level)
player = g.SpriteObject(100, 120, 20, 20, bg=(255, 0, 255))
still.add_sprite(player)
still.update(16)
canvas = pg.Surface((800, 600))
canvas.fill((1, 2, 3))
still.draw(canvas)
check("World(level) draws with no camera", still.tiles_drawn > 0)
check("World(level): sprites are drawn where they are", canvas.get_at((110, 130))[:3] == (255, 0, 255))
first = next(iter(level.background))
check("World(level): tiles are drawn where they are in Tiled",
      canvas.get_at(first.rect.topleft) == first.image.get_at((0, 0)) or first.image.get_at((0, 0))[3] < 255)
g.Debug.on = True
still.draw(canvas)                  # F1 view must not crash without a camera
g.Debug.on = False
check("World(level) with Debug on does not crash", True)
y_sorted = g.World(level, y_sort=True)
y_sorted.add_sprite(player)
y_sorted.draw(canvas)
check("World(level, y_sort=True) works with no camera", y_sorted.tiles_drawn > 0)

# ---------------- a camera can be added later ----------------
camera = g.Camera(level.width, level.height, (800, 600))
camera.offset = pg.Vector2(200, 0)
still.camera = camera
canvas.fill((1, 2, 3))
still.draw(canvas)
check("world.camera = camera makes it scroll", canvas.get_at((110, 130))[:3] != (255, 0, 255))

# ---------------- v1.0 way unchanged ----------------
old = g.World(level, camera)
check("World(level, camera) keeps the camera", old.camera is camera)
moved = g.World(level, camera, True, False)
check("World(level, camera, chunks, y_sort) positional order unchanged",
      moved.chunks is True and moved.y_sort is False)
canvas.fill((1, 2, 3))
mover = g.SpriteObject(300, 120, 20, 20, bg=(255, 0, 255))
old.add_sprite(mover)
old.draw(canvas)
check("World(level, camera) still draws through the camera", canvas.get_at((110, 130))[:3] == (255, 0, 255))

print()
print("ALL TESTS PASS" if all(results) else f"{results.count(False)} TEST(S) FAILED")
pg.quit()
