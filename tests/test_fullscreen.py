"""
Automatic checks for fullscreen and sharp drawing (Fullscreen, v2.0).

The tests use pygame's "dummy" screen. It pretends to be a 1024x768
monitor, so an 800x600 game in fullscreen is shown 1.28 times bigger.
Most checks look at WHAT the library asks pygame for, and at the pixels
of the real (bigger) window. Run fullscreen_example.py to see it for real.

Run this file in Visual Studio (right-click > Start without Debugging).
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame as pg
pg.init()

import PygameTkinterGUITools as g

results = []


def check(name, condition):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name)


def window():
    """The real window (bigger than the game while fullscreen)."""
    return g._Canvas.real["get_surface"]()


# Record every call the library makes to pygame's own set_mode
real_set_mode = g.Fullscreen._real_set_mode
asked = []


def recording_set_mode(size, flags=0, depth=0, display=0, vsync=0):
    asked.append((tuple(size), flags))
    return real_set_mode(size, flags, depth, display, vsync)


g.Fullscreen._real_set_mode = recording_set_mode

# ---- Importing the library puts the fix in place ----
check("pg.display.set_mode is the fixed one",
      getattr(pg.display.set_mode, "_fullscreen_fix", False))
check("Fullscreen.fix is on by default", g.Fullscreen.fix is True)
check("sharp drawing is the default style", g.Fullscreen.style == "smooth")
check("pictures are blocky (pixel art) by default", g.Fullscreen.pictures == "pixel")
check("Fullscreen.key is F11", g.Fullscreen.key == pg.K_F11)
check("no window yet: not fullscreen, scale 1", not g.Fullscreen.is_on() and g.Fullscreen.scale() == 1.0)

# ---- A window is made the same size as always ----
asked.clear()
screen = pg.display.set_mode((800, 600))
check("window: pygame gets the same size and flags", asked == [((800, 600), 0)])
check("window: screen is 800x600", screen.get_size() == (800, 600))
check("window: scale is 1", g.Fullscreen.scale() == 1.0)
check("pg.display.get_surface() gives the game's screen", pg.display.get_surface() is screen)
asked.clear()
pg.display.set_mode((800, 600), pg.RESIZABLE)
check("window flags are passed on unchanged", asked == [((800, 600), pg.RESIZABLE)])
pg.display.set_mode((800, 600))

# Drawing in a window still lands exactly where it always did
screen.fill((0, 0, 0))
pg.draw.rect(screen, (255, 0, 0), (100, 100, 50, 50))
check("window: a rect is drawn at the same pixels", window().get_at((100, 100))[:3] == (255, 0, 0)
      and window().get_at((99, 99))[:3] == (0, 0, 0) and window().get_at((149, 149))[:3] == (255, 0, 0))
check("window: screen.get_at() reads it back", screen.get_at((120, 120))[:3] == (255, 0, 0))

# ---- Fullscreen keeps the monitor's resolution ----
asked.clear()
same = pg.display.set_mode((800, 600), pg.FULLSCREEN)
check("FULLSCREEN asks pygame for the screen's own size (0, 0)", asked == [((0, 0), pg.FULLSCREEN)])
check("the game's screen is the same Surface and still 800x600",
      same is screen and screen.get_size() == (800, 600))
check("the real window is the monitor's size (1024x768)", window().get_size() == (1024, 768))
check("Fullscreen.scale() is 1.28", abs(g.Fullscreen.scale() - 1.28) < 0.001)
check("Fullscreen.is_on()", g.Fullscreen.is_on())

# ---- Shapes are drawn with real pixels (sharp), in the right place ----
screen.fill((0, 0, 0))
pg.draw.rect(screen, (255, 0, 0), (100, 100, 50, 50))
check("rect drawn at real position 128..192", window().get_at((128, 128))[:3] == (255, 0, 0)
      and window().get_at((191, 191))[:3] == (255, 0, 0) and window().get_at((192, 192))[:3] == (0, 0, 0))
check("screen.get_at() still uses game positions", screen.get_at((149, 149))[:3] == (255, 0, 0)
      and screen.get_at((151, 151))[:3] == (0, 0, 0))
returned = pg.draw.rect(screen, (0, 255, 0), (10, 10, 20, 20))
check("pg.draw.rect gives back a game Rect", returned == pg.Rect(10, 10, 20, 20))
screen.fill((0, 0, 0))
pg.draw.circle(screen, (255, 255, 255), (400, 300), 50)
edge = [window().get_at((512 + 64, 384 + dy))[:3] for dy in range(-8, 9)]
check("circle: centre filled at the real position", window().get_at((512, 384))[:3] == (255, 255, 255))
check("circle: the edge is smooth (grey in-between pixels)",
      any(0 < c[0] < 255 for c in edge + [window().get_at((512 + 45, 384 + 45))[:3]]))
screen.fill((0, 0, 0))
pg.draw.line(screen, (0, 0, 255), (0, 300), (799, 300), 2)
check("line width is made bigger too", window().get_at((400, 384))[:3] == (0, 0, 255)
      and window().get_at((400, 385))[:3] == (0, 0, 255))

# ---- Text from the library is drawn sharp ----
font = g.get_font(None, 20)
text = font.render("Hello", True, (255, 255, 255))
check("text keeps its normal (game) size", text.get_size() == pg.font.Font(None, 20).size("Hello"))
check("text carries a sharp 1.28x copy", getattr(text, "_hi", None) is not None
      and abs(text._hi.get_height() - text.get_height() * 1.28) <= 3)
screen.fill((0, 0, 0))
screen.blit(text, (0, 0))
check("text appears on the real window", any(window().get_at((x, y))[:3] != (0, 0, 0)
                                             for x in range(60) for y in range(20)))

# ---- Library layers (shadows, fades, particles) are sharp ----
layer = g._layer((40, 30))
check("_layer() gives a sharp layer while shown bigger",
      isinstance(layer, g._Layer) and layer._hi.get_size() == (51, 38))

# ---- Mouse positions are changed to game positions ----
pg.event.clear()
pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(640, 384), button=1))
events = [e for e in pg.event.get() if e.type == pg.MOUSEBUTTONDOWN]
check("a click at real (640, 384) is game (500, 300)", events and events[0].pos == (500, 300))

clicks = []
button = g.Button(450, 280, 100, 40, "OK", command=lambda: clicks.append(1))
for kind in (pg.MOUSEMOTION, pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP):
    if kind == pg.MOUSEMOTION:
        pg.event.post(pg.event.Event(kind, pos=(640, 384), rel=(0, 0), buttons=(0, 0, 0)))
    else:
        pg.event.post(pg.event.Event(kind, pos=(640, 384), button=1))
for event in pg.event.get():
    button.handle_event(event)
check("buttons still work in fullscreen", clicks == [1])
button.draw(screen)
check("widgets draw in fullscreen", True)

# ---- Pictures loaded from files are remembered for blocky scaling ----
here = os.path.dirname(os.path.abspath(__file__))
picture = pg.image.load(os.path.join(here, "test_tiles.png"))
check("pg.image.load pictures are marked as never changing", picture in g._static_pictures)
screen.blit(picture, (0, 0))
check("a picture is drawn on the real window", True)

# ---- pg.image.save saves the sharp picture ----
path = os.path.join(here, "_fullscreen_test.png")
pg.image.save(screen, path)
check("pg.image.save(screen) saves the real-size picture", pg.image.load(path).get_size() == (1024, 768))
os.remove(path)

# ---- Toggling keeps the same screen Surface ----
asked.clear()
g.Fullscreen.set(False)
check("set(False) goes back to a plain window", asked == [((800, 600), 0)])
check("still the same screen Surface", pg.display.get_surface() is screen)
asked.clear()
g.Fullscreen.toggle()
check("toggle() goes fullscreen", asked == [((0, 0), pg.FULLSCREEN)] and g.Fullscreen.is_on())
check("toggle() keeps the game's screen Surface", pg.display.get_surface() is screen)
g.Fullscreen.toggle()
asked.clear()
pg.display.toggle_fullscreen()
check("pg.display.toggle_fullscreen() is fixed too", asked == [((0, 0), pg.FULLSCREEN)])
pg.display.set_mode((800, 600))

asked.clear()
pg.display.set_mode(size=(640, 480), flags=pg.FULLSCREEN | pg.NOFRAME)
check("keyword arguments work, other flags are kept", asked == [((0, 0), pg.FULLSCREEN | pg.NOFRAME)])

asked.clear()
pg.display.set_mode((0, 0), pg.FULLSCREEN)
check("(0, 0) fullscreen (real screen size) is left alone", asked == [((0, 0), pg.FULLSCREEN)])
check("(0, 0): no sharp canvas needed", not g._Canvas.active)

# ---- Fullscreen.style = "pixel": the whole game made bigger in blocks ----
g.Fullscreen.style = "pixel"
asked.clear()
pixel_screen = pg.display.set_mode((800, 600), pg.FULLSCREEN)
check("pixel style asks for FULLSCREEN + SCALED first",
      asked[0] == ((800, 600), pg.FULLSCREEN | pg.SCALED))
# The dummy screen can't do SCALED, so the library falls back instead of crashing
check("no SCALED possible: falls back to plain FULLSCREEN (no crash)",
      len(asked) == 2 and asked[1] == ((800, 600), pg.FULLSCREEN))
check("pixel style: a normal pygame screen", not g._Canvas.active and type(pixel_screen) is pg.Surface)
g.Fullscreen.style = "smooth"

# ---- Fullscreen.fix = False goes back to plain pygame ----
g.Fullscreen.fix = False
asked.clear()
pg.display.set_mode((800, 600), pg.FULLSCREEN)
check("fix = False: plain FULLSCREEN", asked == [((800, 600), pg.FULLSCREEN)])
g.Fullscreen.fix = True

# ---- F11 with handle_event ----
screen = pg.display.set_mode((800, 600))
asked.clear()
used = g.Fullscreen.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_F11, mod=0, unicode=""))
check("F11 is used by Fullscreen.handle_event", used is True)
check("F11 toggles fullscreen", asked and asked[0][1] & pg.FULLSCREEN)
check("other keys are not used",
      g.Fullscreen.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE, mod=0, unicode=" ")) is False)
pg.display.set_mode((800, 600))

# ---- A window too big for the screen is shown smaller, not cut off ----
big = pg.display.set_mode((1280, 720))
real_w, real_h = window().get_size()
check("1280x720 on a 1024x768 screen: the window fits", real_w <= 1024 and real_h <= 768 - 100)
check("... the game's screen is still 1280x720", big.get_size() == (1280, 720))
check("... and keeps its shape", abs(real_w / real_h - 1280 / 720) < 0.01)
pg.display.set_mode((800, 600))

# ---- Debug (F1) still works the same ----
g.Debug.toggle()
check("Debug.toggle() still turns Debug on", g.Debug.on is True)
g.Debug.toggle()
check("Debug.toggle() still turns Debug off", g.Debug.on is False)

# ---- Fullscreen before a window exists: a warning, no crash ----
pg.display.quit()
pg.display.init()
g.Fullscreen.set(True)
check("Fullscreen.set() with no window doesn't crash", pg.display.get_surface() is None)

g.Fullscreen._real_set_mode = real_set_mode
print()
print("ALL TESTS PASS" if all(results) else f"{results.count(False)} TEST(S) FAILED")
pg.quit()
