"""
Starter: save high scores.

Shows: HighScores keeps the best scores in a file next to your game
(starter_scores.json), so they are still there next time.
Press Space to score points, Enter to finish the round and save.
Try: change keep=5 to 3, or use lower_is_better=True for race times.

Find out more: PowerPoint "Bigger games" (saving and high scores),
Student Guide 8 "Saving and high scores", full example: examples/snake_example.py
"""
import os
import sys
import pygame as pg

# This file is in examples/starters, so the library is two folders up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PygameTkinterGUITools import HighScores, Label, KeyboardInput

# Folder with the pictures, maps and sounds for the examples
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def show_table():
    """Show the saved scores, one per line."""
    lines = scores.table()               # ["1. You  12", "2. You  7", ...]
    table_label.config(text="High scores:\n" + "\n".join(lines))


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, scores, score, score_label, table_label, keys
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Starter: high scores")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init and set_mode)
    scores = HighScores("starter_scores.json", keep=5)   # loads the saved scores
    score = 0
    score_label = Label(20, 20, "Score: 0   (Space = +1, Enter = save)", font_size=32)
    table_label = Label(20, 100, "", font_size=32)
    show_table()

    keys = KeyboardInput()
    keys.bind("point", "space")
    keys.bind("save", "return")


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
    if keys.was_pressed("point"):
        score += 1
    if keys.was_pressed("save"):
        scores.add("You", score)         # saved to the file straight away
        score = 0
        show_table()
    score_label.config(text=f"Score: {score}   (Space = +1, Enter = save)")


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    score_label.draw(screen)
    table_label.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
