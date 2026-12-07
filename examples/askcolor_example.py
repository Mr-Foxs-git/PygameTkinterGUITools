"""
Colour picker example - let the player choose a colour.

Shows:
  askcolor(title, initialcolor=..., command=...)   opens a colour picker
                     (askcolour and initialcolour also work)
  the answer         ((r, g, b), "#rrggbb"), or (None, None) if cancelled
  picker.result      the same answer, read later
  popups list        the picker is handled FIRST and drawn LAST, so it is on top

Click "Choose a colour" (or press C). Drag the sliders or type a hex colour
like #ff8800, then press OK or Enter. Escape, Cancel or X keeps the old colour.
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import Button, Label, askcolor

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def got_colour(answer):
    """The picker gives its answer here when it closes."""
    global square_colour
    rgb, hex_text = answer
    if rgb:                                  # None means Cancel / X / Escape
        square_colour = rgb
        answer_label.config(text=f"You chose {rgb}  {hex_text}")
    else:
        answer_label.config(text="Cancelled - the colour didn't change")


def open_picker():
    # It opens straight away and the game keeps running (tkinter's would stop)
    picker = askcolor("Choose a colour", initialcolor=square_colour, command=got_colour)
    popups.append(picker)


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, square_colour, popups, choose_button, answer_label, help_label
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Colour picker example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    square_colour = (238, 121, 51)           # the colour of the big square
    popups = []                              # open pickers (and other pop-ups)
    choose_button = Button(20, 20, 260, 55, "Choose a colour", command=open_picker)
    answer_label = Label(20, 520, "Pick a colour for the square", font_size=28)
    help_label = Label(20, 560, "C = choose a colour   Copy the numbers into your code!",
                       font_size=22)


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        # An open picker gets the event FIRST - it uses up every click and key
        open_popups = [popup for popup in popups if popup.visible]
        if open_popups:
            open_popups[-1].handle_event(event)
            continue
        choose_button.handle_event(event)
        if event.type == pg.KEYDOWN and event.key == pg.K_c:
            open_picker()


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here (e.g. Animator, TextBox)
    for popup in popups:
        popup.update(tick)                   # the typing cursor blinks
    # Forget pickers that have closed
    popups[:] = [popup for popup in popups if popup.visible]


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 40))

    # >>> Objects with draw(screen) go here
    pg.draw.rect(screen, square_colour, (300, 110, 300, 300), border_radius=12)
    choose_button.draw(screen)
    answer_label.draw(screen)
    help_label.draw(screen)
    for popup in popups:                     # pop-ups LAST, so they are on top
        popup.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
