"""
Overlay window example - a "now playing" display that floats on top of
other programs (like a DJ program). Windows only: on other computers it
still runs, but in a normal black window.

Shows: AppWindow (see-through, always on top, drag to move),
GlobalKeys (hotkeys that work while ANOTHER program is in front),
Label max_width / overflow="shrink" for long titles, and fade_ms.

    Drag any text with the mouse to move the window (it remembers where).
    Ctrl + Shift + O  show / hide the display (works from any program)
    Ctrl + Shift + N  next song (pretend - a real app would ask the DJ program)
    Escape            quit (there is no title bar, so no X button)
"""
import os
import sys
import pygame as pg

# Lets this example find the library one folder up.
# In your own game, just put PygameTkinterGUITools.py next to your game file.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PygameTkinterGUITools import (AppWindow, GlobalKeys, Label, save_data, load_data)

# ---------- Settings ----------
WIDTH, HEIGHT = 900, 260
FPS = 30
SEE_THROUGH = (1, 1, 1)      # every pixel this colour becomes see-through (not black!)
SAVE_FILE = "overlay_position.json"

SONGS = [
    ("Short Song", "DJ Example"),
    ("A Really Long Song Title (Extended Club Mix Featuring Everybody)", "Somebody Famous"),
    ("Midnight", "The Night Owls and Their Very Long Band Name Orchestra"),
]


def save_position():
    """Runs after the window is dragged: remember where it is."""
    x, y = window.get_position()
    save_data(SAVE_FILE, x=x, y=y)


def init_pygame():
    """Set up pygame, the window, the clock and all game objects."""
    global screen, clock, window, hotkeys, title, artist, song_number, showing
    pg.init()
    # pg.NOFRAME = no title bar (tkinter: root.overrideredirect(True))
    screen = pg.display.set_mode((WIDTH, HEIGHT), pg.NOFRAME)
    pg.display.set_caption("Now playing")
    clock = pg.time.Clock()

    # >>> Create objects here (after pg.init)
    # AppWindow must come AFTER set_mode
    window = AppWindow(transparent_color=SEE_THROUGH, topmost=True,
                       draggable=True, on_moved=save_position)
    place = load_data(SAVE_FILE, default={"x": 100, "y": 100})
    window.move(place["x"], place["y"])

    hotkeys = GlobalKeys()
    hotkeys.bind("show_hide", "o", ctrl=True, shift=True)
    hotkeys.bind("next_song", "n", ctrl=True, shift=True)

    # outline (not shadow) - see-through is all-or-nothing for each pixel
    title = Label(WIDTH // 2, 80, SONGS[0][0], font_size=72, fg=(255, 255, 255),
                  outline=4, center=True, max_width=860, overflow="shrink", fade_ms=400)
    artist = Label(WIDTH // 2, 170, SONGS[0][1], font_size=44, fg=(255, 210, 0),
                   outline=3, center=True, max_width=700, overflow="cut", fade_ms=400)
    song_number = 0
    showing = True


def handle_inputs():
    """Check every event: quitting, keys, mouse, controllers."""
    for event in pg.event.get():
        if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
            pg.quit()
            sys.exit()

        # >>> Objects that react to events go here
        window.handle_event(event)       # drag the window with the mouse
        hotkeys.handle_event(event)      # (does nothing - GlobalKeys asks Windows)


def update(tick):
    """Move, animate and check things."""
    global song_number, showing
    # >>> Objects with update(tick) go here
    hotkeys.update(tick)                 # tick = milliseconds since the last frame

    if hotkeys.was_pressed("show_hide"):
        showing = not showing
    if hotkeys.was_pressed("next_song"):
        song_number = (song_number + 1) % len(SONGS)
        name, band = SONGS[song_number]
        title.config(text=name)          # fades, because of fade_ms=400
        artist.config(text=band)


def draw_game():
    """Draw everything, then show it."""
    screen.fill(SEE_THROUGH)             # the background is see-through

    # >>> Objects with draw(screen) go here
    if showing:
        title.draw(screen)
        artist.draw(screen)

    pg.display.flip()


# ---------- Main program ----------
init_pygame()
while True:
    tick = clock.tick(FPS)   # tick = milliseconds since the last frame (used for animation)
    handle_inputs()
    update(tick)
    draw_game()
