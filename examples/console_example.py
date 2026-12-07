"""
Console example - a number guessing game played in a Console.

Shows: Console with write() (no newline, so the question and the answer
share a line), writeln(), tag="error" / "info" colours, on_enter= and get().
Type a guess and press Enter. Drag over text and press Ctrl+C to copy it.
"""
import os
import sys
import random
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import Console, Button, Label

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def new_game():
    """Pick a new secret number and ask the first question."""
    global secret, guesses
    secret = random.randint(1, 100)
    guesses = 0
    console.writeln("I'm thinking of a number from 1 to 100.", tag="info")
    console.write("Your guess: ")          # no newline: the player types after it
    console.focus_set()                    # start typing without clicking first


def check_guess():
    """Runs when Enter is pressed. console.get() is what was typed."""
    global guesses
    typed = console.get()
    if not typed.strip().isdigit():
        console.writeln(f"'{typed}' isn't a whole number. Try again.", tag="error")
        console.write("Your guess: ")
        return
    guess = int(typed)
    guesses += 1
    if guess < secret:
        console.writeln("Too low!")
    elif guess > secret:
        console.writeln("Too high!")
    else:
        console.writeln(f"Correct! You took {guesses} guesses.", tag="info")
        console.writeln()
        new_game()
        return
    console.write("Your guess: ")


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, title, console, clear_button
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Console example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    title = Label(20, 15, "Guess the number", font_size=40)
    console = Console(20, 70, 760, 440, on_enter=check_guess, input_enabled=True)
    clear_button = Button(20, 525, 160, 50, "Clear", command=console.clear)
    new_game()


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        console.handle_event(event)
        clear_button.handle_event(event)


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here
    console.update(tick)                   # makes the cursor blink


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    title.draw(screen)
    console.draw(screen)
    clear_button.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
