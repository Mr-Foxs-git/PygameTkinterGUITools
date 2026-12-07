"""
CodeEditor example - a small code editor.

Shows: CodeEditor with on_change=, cursor_position(), edit_modified(),
mark_line(), the Find bar (Ctrl+F) and Replace (Ctrl+H), zoom with
config(font_size=...) and switching to the dark theme.
Click in the code and type. Try Enter after a line ending in ":", Tab,
Shift+Tab, Ctrl+/ and Ctrl+Z.
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import CodeEditor, Button, Label, Style

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60

STARTING_CODE = """# A guessing game
import random

secret = random.randint(1, 10)
guess = int(input("Guess a number from 1 to 10: "))
if guess == secret:
    print("Correct!")
else:
    print("It was", secret)
"""


def code_changed():
    """Runs every time the code changes."""
    editor.clear_marks()


def zoom(step):
    size = editor.cget("font_size") + step
    editor.config(font_size=max(10, min(48, size)))


def toggle_dark():
    style = Style()
    style.theme_use("light" if style.theme_use() == "dark" else "dark")


def mark_line_five():
    editor.mark_line(5)                 # e.g. where an error was found
    editor.goto_line(5)


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, editor, status, buttons
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("CodeEditor example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    editor = CodeEditor(20, 20, 860, 520, text=STARTING_CODE, on_change=code_changed)
    editor.focus_set()                  # start typing without clicking first
    status = Label(20, 600, "", font_size=24)
    buttons = [
        Button(20, 550, 90, 40, "A+", command=lambda: zoom(2), font_size=24),
        Button(120, 550, 90, 40, "A-", command=lambda: zoom(-2), font_size=24),
        Button(220, 550, 160, 40, "Dark mode", command=toggle_dark, font_size=24),
        Button(390, 550, 200, 40, "Mark line 5", command=mark_line_five, font_size=24),
    ]


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        editor.handle_event(event)
        for button in buttons:
            button.handle_event(event)


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here
    editor.update(tick)                 # makes the cursor blink
    line, column = editor.cursor_position()
    changed = " (changed)" if editor.edit_modified() else ""
    status.config(text=f"Line {line}, column {column}{changed}")


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    editor.draw(screen)
    for button in buttons:
        button.draw(screen)
    status.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
