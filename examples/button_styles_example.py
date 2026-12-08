"""
Button styles example - classic 3D buttons and modern buttons.

Shows:
  relief="raised" / "sunken" / "groove" / "ridge" / "solid"
                         3D borders like tkinter. While you hold one down,
                         raised / solid sink in and groove / ridge swap over.
  Every button with one of these looks shows when it is pressed: if nothing
  else changes, it goes a little darker while held (unless you set active_bg).
  overrelief="raised"    a flat button that pops up when the mouse is over it
  hover_bg="auto"        hover makes the button's own colour lighter
  lift=True              a soft shadow; the button rises on hover
  outline=True           a "ghost" button that fills in on hover
  border_radius="pill"   fully round ends
  hover_fg=              a different text colour on hover
  style="Classic.Button" / "Modern.Button" / "Outline.Button" / "Pill.Button"
                         ready-made looks
  Frame / LabelFrame relief="groove"   3D borders on boxes too

Game looks (v2.1):
  depth=8                a chunky button with a thick edge under it
  gradient="auto"        a colour fade from top to bottom
  glow=True              a neon glow when the mouse is over it
  corners="cut" / "pixel" sci-fi or retro corners (detail=True adds extras)
  border_radius="circle" round icon buttons
  bg="", marker=True     text only, with an arrow on hover (menus)
  style="Game.Button" / "Gradient.Button" / "Neon.Button" / "SciFi.Button" /
        "Pixel.Button" / "Icon.Button" / "Text.Button"   ready-made looks

Press T to switch to the "classic" theme (grey, Windows 95 style) and back.
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import Button, Label, LabelFrame, Style

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
BACKGROUND = (70, 80, 95)
CLASSIC_BACKGROUND = (192, 192, 192)     # the classic theme looks best on grey
GREY = (192, 192, 192)
# hover_bg="auto" below: the hover colour is a lighter grey, made from bg
# (without it you get the theme's blue hover colour)


def clicked(name):
    """Make a function for a button that shows which button was clicked."""
    def show():
        message.config(text=f"You clicked: {name}")
    return show


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, style, message, help_label, classic, modern, game, buttons
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Button styles example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    style = Style()

    # ---- Classic: 3D borders, like tkinter's relief ----
    # (x, y of a Button in a Frame are measured from the Frame's inside corner)
    classic = LabelFrame(20, 20, 370, 470, "Classic", relief="groove", font_size=28)
    classic.add(
        Button(10, 10, 160, 50, "Raised", relief="raised", bg=GREY, hover_bg="auto",
               command=clicked("Raised")),
        Button(185, 10, 160, 50, "Sunken", relief="sunken", bg=GREY, hover_bg="auto",
               command=clicked("Sunken")),
        Button(10, 75, 160, 50, "Groove", relief="groove", bg=GREY, hover_bg="auto",
               command=clicked("Groove")),
        Button(185, 75, 160, 50, "Ridge", relief="ridge", bg=GREY, hover_bg="auto",
               command=clicked("Ridge")),
        # Coloured: the light and dark edges are made from bg
        Button(10, 140, 160, 50, "Red", relief="raised", bg=(200, 60, 60),
               fg=(255, 255, 255), hover_bg="auto", command=clicked("Red")),
        Button(185, 140, 160, 50, "Solid", relief="solid", bg=(240, 220, 120),
               command=clicked("Solid")),
        # A toolbar button: flat until the mouse is over it
        Button(10, 205, 335, 50, "Toolbar (point at me)", relief="flat",
               overrelief="raised", bg=GREY, hover_bg="auto", command=clicked("Toolbar")),
        # The ready-made classic look
        Button(10, 270, 335, 50, 'style="Classic.Button"', style="Classic.Button",
               font_size=26, command=clicked("Classic.Button")),
        Button(10, 335, 335, 50, "Disabled", relief="raised", bg=GREY,
               state="disabled"),
    )

    # ---- Modern: colour highlights, soft shadows, round shapes ----
    modern = LabelFrame(410, 20, 370, 470, "Modern", font_size=28)
    modern.add(
        Button(10, 10, 160, 50, "Lift", bg=(60, 160, 110), hover_bg="auto",
               lift=True, border_radius=12, command=clicked("Lift")),
        Button(185, 10, 160, 50, "Auto hover", bg=(220, 70, 70), hover_bg="auto",
               active_bg="auto", border_radius=12, font_size=26,
               command=clicked("Auto hover")),
        Button(10, 75, 160, 50, "Outline", outline=True, bg=(120, 180, 255),
               border_width=2, border_radius=10, command=clicked("Outline")),
        Button(185, 75, 160, 50, "Pill", border_radius="pill", bg=(250, 170, 60),
               hover_bg="auto", command=clicked("Pill")),
        Button(10, 140, 335, 50, "hover_fg (text turns white)", bg=(250, 230, 120),
               hover_bg=(40, 40, 40), hover_fg=(255, 255, 255), border_radius=8,
               font_size=26, command=clicked("hover_fg")),
        # The ready-made modern looks
        Button(10, 205, 335, 50, 'style="Modern.Button"', style="Modern.Button",
               font_size=26, command=clicked("Modern.Button")),
        Button(10, 270, 160, 50, "Outline.Button", style="Outline.Button",
               font_size=26, command=clicked("Outline.Button")),
        Button(185, 270, 160, 50, "Pill.Button", style="Pill.Button",
               font_size=26, command=clicked("Pill.Button")),
        Button(10, 335, 335, 50, "Disabled", style="Modern.Button", state="disabled"),
    )

    # ---- Game: v2.1 looks for menus in games ----
    game = LabelFrame(800, 20, 460, 470, "Game", font_size=28)
    white = (255, 255, 255)
    game.add(
        Button(10, 10, 200, 56, "Play", style="Game.Button", bg=(80, 190, 90), fg=white,
               command=clicked("Game.Button")),
        Button(230, 14, 200, 52, "Shop", style="Gradient.Button", bg=(255, 170, 60),
               fg=white, command=clicked("Gradient.Button")),
        Button(10, 85, 200, 52, "Start", style="Neon.Button",
               command=clicked("Neon.Button")),
        Button(235, 85, 190, 52, "DEPLOY", style="SciFi.Button",
               command=clicked("SciFi.Button")),
        Button(10, 160, 200, 52, "LOAD", style="Pixel.Button", bg=(200, 70, 70), fg=white,
               command=clicked("Pixel.Button")),
        # Round icon buttons (only clicks inside the circle count)
        Button(240, 158, 56, 56, ">", style="Icon.Button", bg=(150, 90, 220), fg=white,
               command=clicked("Play icon")),
        Button(305, 158, 56, 56, "||", style="Icon.Button", bg=(150, 90, 220), fg=white,
               command=clicked("Pause icon")),
        Button(370, 158, 56, 56, "X", style="Icon.Button", bg=(220, 70, 70), fg=white,
               command=clicked("Close icon")),
        # Text only, with an arrow when the mouse is over it (game menus)
        Button(10, 235, 200, 44, "New Game", style="Text.Button",
               command=clicked("New Game")),
        Button(10, 280, 200, 44, "Options", style="Text.Button",
               command=clicked("Options")),
        # Mix your own: a chunky gradient button
        Button(230, 235, 200, 60, "Mix your own", depth=6, gradient=(40, 90, 200),
               bg=(90, 160, 255), fg=white, hover_bg="auto", border_radius=14,
               font_size=26, command=clicked("depth + gradient")),
        Button(10, 345, 420, 52, "Disabled", style="Game.Button", state="disabled"),
    )

    buttons = [classic, modern, game]
    message = Label(20, 505, "Click a button", font_size=30)
    help_label = Label(20, 560, "Hold a button down to see it press in.   "
                       "T = classic theme", font_size=24)


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        for frame in buttons:
            frame.handle_event(event)

        # T: switch between the normal theme and the grey "classic" theme
        if event.type == pg.KEYDOWN and event.key == pg.K_t:
            if style.theme_use() == "classic":
                style.theme_use("light")
            else:
                style.theme_use("classic")


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here (e.g. Animator, TextBox)
    for frame in buttons:
        frame.update(tick)


def draw_game():
    """Draw everything, then show it."""
    if style.theme_use() == "classic":
        screen.fill(CLASSIC_BACKGROUND)
    else:
        screen.fill(BACKGROUND)

    # >>> Objects with draw(screen) go here
    for frame in buttons:
        frame.draw(screen)
    message.draw(screen)
    help_label.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
