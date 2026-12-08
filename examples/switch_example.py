"""
Switch example - on / off switches for True / False settings.

Shows:
  Switch(x, y, "Music", variable=music_on)   an on / off switch (it works
                         exactly like a Checkbutton: variable, command, get())
  showtext=True          ON / OFF written inside the switch
  on_color / off_color   your own colours
  image / selected_image a picture on the knob - here the dark mode switch
                         shows the mode you will switch TO (a moon while it is
                         light, a sun while it is dark)
  update(tick)           makes the knob slide across

Hold the mouse down on a switch to see it press in.
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import Switch, Label, BooleanVar, Style

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
LIGHT_BACKGROUND = (225, 230, 240)
DARK_BACKGROUND = (30, 33, 45)
LIGHT_TEXT = (30, 30, 40)
DARK_TEXT = (230, 230, 240)


def change_theme():
    """The dark mode switch runs this: change the theme and the text colour."""
    if dark_on.get():
        style.theme_use("dark")
        style.configure(".", fg=DARK_TEXT)
    else:
        style.theme_use("light")
        style.configure(".", fg=LIGHT_TEXT)


def show_settings():
    """Show what every switch is set to (runs when any switch changes)."""
    words = []
    for name, value in (("Music", music_on), ("Sound", sound_on), ("Hints", hints_on)):
        words.append(name + (" on" if value.get() else " off"))
    status.config(text=",   ".join(words))


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, style, title, status, help_label, switches
    global music_on, sound_on, hints_on, dark_on
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Switch example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    style = Style()
    style.configure(".", fg=LIGHT_TEXT)          # dark words on the light background

    # BooleanVars hold True / False - each switch changes its own one
    music_on = BooleanVar(True)
    sound_on = BooleanVar(True)
    hints_on = BooleanVar(False)
    dark_on = BooleanVar(False)

    title = Label(40, 30, "Settings", font_size=48)
    switches = [
        Switch(40, 120, "Music", variable=music_on, command=show_settings, font_size=30),
        Switch(40, 190, "Sound effects", variable=sound_on, showtext=True,
               command=show_settings, font_size=30),
        Switch(40, 260, "Show hints", variable=hints_on, command=show_settings,
               on_color=(250, 170, 60), font_size=30),
        # Dark mode: the knob picture (and the track colour) show the mode
        # you will switch TO, so it reads as "click me to go dark"
        Switch(40, 330, "Dark mode", variable=dark_on, command=change_theme,
               on_color=(140, 190, 240), off_color=(70, 80, 160),
               image=os.path.join(ASSETS, "moon.png"),
               selected_image=os.path.join(ASSETS, "sun.png"), font_size=30),
        Switch(40, 410, "Online play (coming soon)", state="disabled", font_size=30),
    ]
    status = Label(40, 500, "", font_size=26)
    help_label = Label(40, 640, "Click a switch, or hold the mouse down on one.",
                       font_size=22)
    show_settings()


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        for switch in switches:
            switch.handle_event(event)


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here (e.g. Animator, TextBox)
    for switch in switches:
        switch.update(tick)          # slides the knob across


def draw_game():
    """Draw everything, then show it."""
    if dark_on.get():
        screen.fill(DARK_BACKGROUND)
    else:
        screen.fill(LIGHT_BACKGROUND)

    # >>> Objects with draw(screen) go here
    title.draw(screen)
    for switch in switches:
        switch.draw(screen)
    status.draw(screen)
    help_label.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
