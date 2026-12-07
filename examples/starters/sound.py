"""
Starter: play a sound when a key is pressed.

Shows: init_audio() (call it before pg.init()) and SoundEffect.
Press Space for a jump sound, C for a coin sound.
No speakers? The game still runs, it just stays quiet.
Try: use your own .wav file, or change volume= (0.0 to 1.0).

Find out more: PowerPoint "Keyboard, mouse and sound",
Student Guide 5 "Sound effects" and "Music", full example: examples/keyboard_sound_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import SoundEffect, KeyboardInput, Label, init_audio

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, keys, jump_sound, coin_sound, info
    init_audio()                 # before pg.init(): sound works (or stays quiet) safely
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: sound")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    jump_sound = SoundEffect(os.path.join(ASSETS, "sounds", "jump.wav"))
    coin_sound = SoundEffect(os.path.join(ASSETS, "sounds", "coin.wav"), volume=0.6)
    info = Label(20, 20, "Space = jump sound,  C = coin sound", font_size=32)

    keys = KeyboardInput()
    keys.bind("jump", "space")
    keys.bind("coin", "c")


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
    # was_pressed: once per press (is_pressed would play it every frame)
    if keys.was_pressed("jump"):
        jump_sound.play()
    if keys.was_pressed("coin"):
        coin_sound.play()


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    info.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
