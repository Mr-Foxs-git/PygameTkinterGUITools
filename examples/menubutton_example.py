"""
Menubutton and menu bar looks example.

Shows:
  Menu(root, highlight="pill", arrows=True)   a rounded menu bar: the open
                         item becomes a tab joined to its drop-down menu
  highlight="underline"  a coloured line under the item instead
  highlight="box"        the normal look (what you get if you leave it out)
  Menubutton(x, y, text="Difficulty", menu=levels)
                         a button anywhere on the screen that opens a menu
  direction="above"      open the menu above the button (also "left", "right")

Press 1, 2 or 3 to try the three menu bar looks.
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import Root, Menu, Menubutton, Label, StringVar

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60
BACKGROUND = (44, 48, 60)


def new_game():
    message.config(text="New game started!")


def about():
    message.config(text="Made with PygameTkinterGUITools")


def show_choices():
    """Show what has been chosen in the menus."""
    message.config(text=f"Difficulty: {level.get()}     Character: {hero.get()}")


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, root, menubar, message, help_label, level, hero
    global difficulty_button, hero_button
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Menubutton example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    level = StringVar("Normal")
    hero = StringVar("Knight")

    # ---- A menu bar across the top, with the rounded look ----
    root = Root(screen)
    menubar = Menu(root, highlight="pill", arrows=True)
    file_menu = Menu(menubar)
    file_menu.add_command(label="New game", command=new_game, accelerator="Ctrl+N")
    settings_menu = Menu(menubar)
    settings_menu.add_radiobutton(label="Easy", variable=level, value="Easy",
                                  command=show_choices)
    settings_menu.add_radiobutton(label="Normal", variable=level, value="Normal",
                                  command=show_choices)
    settings_menu.add_radiobutton(label="Hard", variable=level, value="Hard",
                                  command=show_choices)
    help_menu = Menu(menubar)
    help_menu.add_command(label="About", command=about)
    menubar.add_cascade(label="File", menu=file_menu)
    menubar.add_cascade(label="Settings", menu=settings_menu)
    menubar.add_cascade(label="Help", menu=help_menu)
    root.config(menu=menubar)               # shows it across the top

    # ---- Menubuttons: a button anywhere that opens a menu ----
    levels = Menu()
    for name in ("Easy", "Normal", "Hard"):
        levels.add_radiobutton(label=name, variable=level, value=name, command=show_choices)
    difficulty_button = Menubutton(60, 120, text="Difficulty", menu=levels,
                                   style="Modern.Button", bg=(60, 160, 110))

    heroes = Menu(border_radius=8)          # a menu with round corners
    for name in ("Knight", "Wizard", "Archer"):
        heroes.add_radiobutton(label=name, variable=hero, value=name, command=show_choices)
    hero_button = Menubutton(60, 560, text="Character", menu=heroes, direction="above",
                             style="Outline.Button", bg=(160, 200, 255))

    message = Label(400, 130, "", font_size=30)
    help_label = Label(400, 600, "Press 1, 2 or 3 to change the menu bar look",
                       font_size=24)
    show_choices()


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        # (an open menu takes the click first, so the game never gets it)
        if difficulty_button.handle_event(event) or hero_button.handle_event(event):
            continue
        if root.handle_event(event):         # the menu bar is part of root
            continue

        # 1, 2, 3: try the three menu bar looks
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_1:
                menubar.highlight = "box"
                menubar.arrows = False
            elif event.key == pg.K_2:
                menubar.highlight = "pill"
                menubar.arrows = True
            elif event.key == pg.K_3:
                menubar.highlight = "underline"
                menubar.arrows = True


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here (e.g. Animator, TextBox)
    root.update(tick)


def draw_game():
    """Draw everything, then show it."""
    screen.fill(BACKGROUND)

    # >>> Objects with draw(screen) go here
    message.draw(screen)
    help_label.draw(screen)
    root.draw(screen)                     # draws the menu bar
    difficulty_button.draw(screen)        # Menubuttons last, so their menus are on top
    hero_button.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
