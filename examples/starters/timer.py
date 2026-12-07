"""
Starter: timers - do something later, and count down.

Shows: after() runs a function once after some milliseconds, and a
Countdown counts down 30 seconds. update_timers() in update(tick) makes
them work (a Scene does this for you).
Press R to restart the countdown.
Try: change 30000 to 10000, or use after_repeat(1000, ...) to do something every second.

Find out more: PowerPoint "Bigger games" (timers),
Student Guide 8 "Timers", full example: examples/scenes_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import Label, Countdown, KeyboardInput, after, update_timers

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def say_go():
    message.config(text="Go!")


def time_up():
    message.config(text="Time's up!  (R to restart)")


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, message, time_label, level_timer, keys
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: timers")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    message = Label(WIDTH // 2, 260, "Get ready...", font_size=56, center=True)
    time_label = Label(WIDTH // 2, 370, "", font_size=48, center=True)
    after(3000, say_go)                                  # run say_go in 3 seconds
    level_timer = Countdown(30000, on_finish=time_up)    # 30 seconds, then time_up

    keys = KeyboardInput()
    keys.bind("restart", "r")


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
    update_timers()                      # runs any timers that are due
    keys.update(tick)
    if keys.was_pressed("restart"):
        level_timer.restart()
        message.config(text="Go!")
    time_label.config(text=level_timer.text())     # e.g. "0:29"


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    message.draw(screen)
    time_label.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
