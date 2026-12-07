"""
Font example - installed fonts, font files and font styles.

Shows: font_name="Arial" (a font installed on this computer), a font FILE
kept in the game folder (font_name="assets/fonts/PressStart2P.ttf"),
add_font() to give a font file a short name, font_style ("bold",
"italic", "underline"), draw_text() with a font, and Style().configure()
to change the font of every widget at once. Click the button (or press
Space) to switch the whole screen to the pixel font.

A misspelt font name doesn't crash: it uses the default font and prints
a warning in the console (look for it when you run this example).

Press Start 2P is a free font (SIL Open Font License - see
assets/fonts/OFL.txt), so you may share it with your game.
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import (Label, Button, Style, KeyboardInput, add_font,
                                   list_fonts, draw_text)

# ---------- Settings ----------
WIDTH, HEIGHT = 1280, 720
FPS = 60


def toggle_pixel_font():
    """Change the font of EVERY widget that doesn't choose its own font."""
    global pixel_mode
    pixel_mode = not pixel_mode
    if pixel_mode:
        style.configure(".", font_name="pixel", font_size=16)   # pixel fonts are wide
        style.configure("Button", font_size=16)
        switch.config(text="Pixel font: ON")
    else:
        style.configure(".", font_name=None, font_size=24)   # None = the default font
        style.configure("Button", font_size=24)
        switch.config(text="Pixel font: OFF")


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, style, keys, labels, switch, pixel_mode
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Font example")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    # A font file in the game folder works on every computer.
    # The path is from your game's folder, so keep fonts with your game.
    add_font("pixel", "assets/fonts/PressStart2P.ttf")

    style = Style()
    style.configure("Button", font_size=24)
    pixel_mode = False
    keys = KeyboardInput()
    keys.bind("pixel", "space")

    labels = [
        # A font file used directly by its path...
        Label(20, 20, "Fonts", font_name="assets/fonts/PressStart2P.ttf",
              font_size=32, fg=(255, 220, 0)),
        # ...or by the short name given to it with add_font()
        Label(20, 80, "File font (pixel)", font_name="pixel", font_size=16),
        Label(20, 120, "Default font (follows the Style)"),
        Label(20, 160, "Installed font: Arial", font_name="Arial"),
        Label(20, 200, "Bold", font_style="bold"),
        Label(150, 200, "Italic", font_style="italic"),
        Label(280, 200, "Underline", font_style="underline"),
        Label(450, 200, "All three", font_style="bold italic underline"),
        Label(20, 240, "Pixel font, underlined", font_name="pixel", font_size=16,
              font_style="underline"),
        # A spelling mistake: the default font is used and the console says why
        Label(20, 290, "Misspelt font name - check the console", font_name="Arail",
              fg=(255, 140, 140)),
        Label(20, 330, f"This computer has {len(list_fonts())} fonts installed.",
              font_size=20, fg=(180, 180, 180)),
    ]
    switch = Button(20, 400, 300, 50, "Pixel font: OFF", command=toggle_pixel_font)


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        keys.handle_event(event)
        switch.handle_event(event)


def update(tick):
    """Move, animate and check things."""
    # >>> Objects with update(tick) go here
    keys.update(tick)
    if keys.was_pressed("pixel"):          # once per press, not every frame
        toggle_pixel_font()


def draw_game():
    """Draw everything, then show it."""
    screen.fill((30, 30, 30))

    # >>> Objects with draw(screen) go here
    for label in labels:
        label.draw(screen)
    switch.draw(screen)
    # draw_text() takes the same font options
    draw_text(screen, "Space = switch fonts", WIDTH // 2, 540, font_size=28,
              font_style="bold", center=True)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
