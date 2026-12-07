"""
Long text example - making text fit (Label max_width and overflow).

Shows: max_width= with the three overflow choices:
    "shrink" - the font gets smaller until the text fits
    "cut"    - the text ends in "..."
    "wrap"   - words move onto more lines (tkinter's wraplength)
and fade_ms= for a smooth change when the text changes.

Press SPACE (or click the button) to change the song title.
Press F1 to see the max_width boxes.
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import Button, Debug, Label

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
BOX_WIDTH = 500

TITLES = [
    "Short Title",
    "A Really Long Song Title (Extended Club Mix)",
    "An Even Longer Song Title That Just Keeps Going And Going Forever",
]


def next_title():
    """Show the next title in all three labels."""
    global title_number
    title_number = (title_number + 1) % len(TITLES)
    for label in (shrink_label, cut_label, wrap_label):
        label.config(text=TITLES[title_number])


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, names, shrink_label, cut_label, wrap_label, change_button
    global title_number
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Long text example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    title_number = 0
    names = [Label(20, 70, '"shrink"', font_size=28, fg=(150, 200, 255)),
             Label(20, 200, '"cut"', font_size=28, fg=(150, 200, 255)),
             Label(20, 330, '"wrap"', font_size=28, fg=(150, 200, 255))]
    shrink_label = Label(150, 60, TITLES[0], font_size=48, outline=2,
                         max_width=BOX_WIDTH, overflow="shrink", fade_ms=300)
    cut_label = Label(150, 190, TITLES[0], font_size=48, outline=2,
                      max_width=BOX_WIDTH, overflow="cut", fade_ms=300)
    wrap_label = Label(150, 320, TITLES[0], font_size=48, outline=2,
                       max_width=BOX_WIDTH, overflow="wrap", fade_ms=300)
    change_button = Button(20, HEIGHT - 80, 220, 50, "Change title", command=next_title)


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        Debug.handle_event(event)                 # F1 shows the max_width boxes
        change_button.handle_event(event)
        if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
            next_title()


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here (tick = milliseconds since the last frame)
    pass


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    # A line where max_width ends, so you can see the text stops there
    pg.draw.line(screen, (90, 90, 90), (150 + BOX_WIDTH, 40), (150 + BOX_WIDTH, 460))
    for name in names:
        name.draw(screen)
    shrink_label.draw(screen)
    cut_label.draw(screen)
    wrap_label.draw(screen)
    change_button.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
