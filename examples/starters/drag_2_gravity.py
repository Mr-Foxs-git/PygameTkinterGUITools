"""
Starter: dropped items fall with gravity and stack up (step 2).

Builds on: drag_1_from_menu.py. New lines are marked NEW.
Shows: when you let go of an item it gets a PlatformerBody, which pulls it
down until it lands on the floor or on another item. Pick it up again and
it stops falling while you hold it.
Try: change GRAVITY, or set it to a small number for moon gravity.

Find out more: PowerPoint "Movement and enemies" (bodies and dragging),
Student Guide 6 "Drag and drop inventory" and "Platformer movement",
full examples: examples/drag_grid_example.py and examples/platformer_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import SpriteObject, DragObject, DragGroup, Label, PlatformerBody

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
SHELF = ["item_sword.png", "item_potion.png", "item_gem.png", "item_key.png"]
GRAVITY = 1500                   # NEW: pixels per second, per second


def make_item(slot):
    """Put a new item on the shelf in this slot (0 = the top one)."""
    picture = os.path.join(ASSETS, SHELF[slot])
    item = DragObject(28, 70 + slot * 80, 56, 56, image=picture, stats={"slot": slot})
    items.add(item)              # the DragGroup handles the mouse for it
    shelf.append(item)


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, items, shelf, shelf_back, shelf_title, floor, bodies
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: drag with gravity")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    shelf_back = SpriteObject(0, 0, 112, HEIGHT, bg=(60, 60, 80))   # the menu's background
    shelf_title = Label(56, 30, "Items", font_size=28, center=True)
    items = DragGroup()
    shelf = []                       # the items still sitting on the shelf
    for slot in range(len(SHELF)):
        make_item(slot)

    # NEW: a floor to land on, and a body for each item that has been dropped
    floor = SpriteObject(0, HEIGHT - 40, WIDTH, 40, bg=(90, 160, 70))
    bodies = {}                      # item -> its PlatformerBody


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        items.handle_event(event)


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here
    items.update(tick)

    # Picked one up? Take it off the shelf and put a new one in its place
    for item in shelf[:]:
        if item.dragging:
            shelf.remove(item)
            make_item(item.stats["slot"])

    # NEW: let go of an item off the shelf? Give it a body so gravity pulls it
    for item in items.items:
        if item not in shelf and not item.dragging and item not in bodies:
            bodies[item] = PlatformerBody(item, gravity=GRAVITY)

    # NEW: fall, landing on the floor or on any other item
    for item, body in bodies.items():
        if item.dragging:
            body.velocity.y = 0      # held: start falling again from still
            continue
        body.solids = [floor] + [other for other in bodies if other is not item]
        body.update(tick)


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    floor.draw(screen)               # NEW
    shelf_back.draw(screen)
    shelf_title.draw(screen)
    items.draw(screen)               # the item being dragged is drawn last (on top)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
