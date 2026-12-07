"""
Starter: collect coins and keep score.

Shows: a list of coin SpriteObjects, collides_with() to see if the player
touches one, and a Label for the score. Arrow keys to move.
Try: add more coins, or give each coin a random position with random.randint.

Find out more: PowerPoint "Sprites, levels and cameras" and "Buttons and widgets" (Label),
Student Guide 6 "Sprites", full example: examples/sprite_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import SpriteObject, KeyboardInput, Label

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
SPEED = 300


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, player, keys, coins, score, score_label
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: collect coins")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    player = SpriteObject(380, 280, 40, 40, bg=(60, 120, 255))
    coin_picture = os.path.join(ASSETS, "coin.png")
    coins = [SpriteObject(100, 100, 32, 32, image=coin_picture),
             SpriteObject(650, 120, 32, 32, image=coin_picture),
             SpriteObject(200, 450, 32, 32, image=coin_picture),
             SpriteObject(600, 480, 32, 32, image=coin_picture)]
    score = 0
    score_label = Label(10, 10, "Coins: 0", font_size=32)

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
    global score
    # >>> Objects with update(tick) go here
    keys.update(tick)
    dx = keys.is_pressed("right") - keys.is_pressed("left")
    dy = keys.is_pressed("down") - keys.is_pressed("up")
    step = SPEED * tick / 1000
    player.move(dx * step, dy * step)

    # Loop over a copy (coins[:]) because we remove coins from the list
    for coin in coins[:]:
        if player.collides_with(coin):
            coins.remove(coin)
            score += 1
            score_label.config(text=f"Coins: {score}")


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    for coin in coins:
        coin.draw(screen)
    player.draw(screen)
    score_label.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
