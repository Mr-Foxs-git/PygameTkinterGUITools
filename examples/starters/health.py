"""
Starter: health shown as hearts.

Shows: a Health object (the numbers) and a HeartsBar that draws it.
Press H to get hurt, G to heal. After a hit you can't be hurt again for
1 second (invincible_ms), and the hearts blink.
Try: change hearts=5 to 10, or Health(10) to Health(6).

Find out more: PowerPoint "Combat and effects" and "Talking, HUD and waves",
Student Guide 7 "Health and shooting" and "Hearts", full example: examples/hearts_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import Health, HeartsBar, Label, KeyboardInput

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def game_over():
    info.config(text="Game over!  G to heal")


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, player_health, hearts, info, keys
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: health")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    player_health = Health(10, invincible_ms=1000, on_death=game_over)
    hearts = HeartsBar(20, 20, health=player_health, hearts=5)   # 2 health per heart
    info = Label(20, 80, "H = hurt,  G = heal", font_size=30)

    keys = KeyboardInput()
    keys.bind("hurt", "h")
    keys.bind("heal", "g")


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
    if keys.was_pressed("hurt"):
        player_health.damage(1)
    if keys.was_pressed("heal"):
        player_health.heal(1)
    hearts.update(tick)              # makes the hearts blink after a hit


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    hearts.draw(screen)
    info.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
