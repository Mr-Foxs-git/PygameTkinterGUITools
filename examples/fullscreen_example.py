"""
Fullscreen example - a sharp fullscreen that doesn't stretch.

Shows: pg.display.set_mode(..., pg.FULLSCREEN) and pg.display.toggle_fullscreen()
working properly once the library is imported, Fullscreen.handle_event()
for F11, Fullscreen.toggle() on a Button, and Fullscreen.scale().
Text and shapes are drawn at the screen's real resolution, so the circle
and the words stay smooth however big the game is shown (v2.0).
Press F11 (or click the button) to go fullscreen and back.
Press F1 to see how many times bigger the game is shown.
Click the "Click me" button in fullscreen: clicks still land in the right place.
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import Button, Label, Debug, Fullscreen

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def count_click():
    global clicks
    clicks += 1
    clicks_label.config(text=f"Clicks: {clicks}")


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, title, help_label, scale_label, clicks_label
    global full_button, click_button, clicks
    pg.init()
    # Want the retro look (the whole game made bigger in blocks)? Uncomment:
    #     Fullscreen.style = "pixel"
    # Normal pygame. To START in fullscreen, add pg.FULLSCREEN:
    #     screen = pg.display.set_mode((WIDTH, HEIGHT), pg.FULLSCREEN)
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Fullscreen example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    title = Label(WIDTH // 2, 60, "Fullscreen", font_size=60, center=True)
    help_label = Label(WIDTH // 2, 130, "F11 = fullscreen on / off     F1 = debug",
                       font_size=28, center=True)
    scale_label = Label(WIDTH // 2, 470, "", fg=(255, 220, 0), center=True)
    full_button = Button(WIDTH // 2 - 150, 220, 300, 60, "Fullscreen on / off",
                         command=Fullscreen.toggle)
    click_button = Button(WIDTH // 2 - 100, 310, 200, 60, "Click me", command=count_click)
    clicks_label = Label(WIDTH // 2, 400, "Clicks: 0", center=True)
    clicks = 0


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        Fullscreen.handle_event(event)    # F11: fullscreen on / off
        Debug.handle_event(event)         # F1: debug on / off
        full_button.handle_event(event)
        click_button.handle_event(event)


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here
    if Debug.on:
        scale_label.config(text=f"Shown {Fullscreen.scale():.2f} times bigger "
                                f"(fullscreen: {Fullscreen.is_on()})")
    else:
        scale_label.config(text="")


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    # A border round the game, so you can see the whole game area
    pg.draw.rect(screen, (90, 90, 160), screen.get_rect(), 4)
    title.draw(screen)
    help_label.draw(screen)
    full_button.draw(screen)
    click_button.draw(screen)
    clicks_label.draw(screen)
    scale_label.draw(screen)
    # Shapes stay smooth in fullscreen too
    pg.draw.circle(screen, (255, 200, 0), (WIDTH // 2, 590), 60)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
