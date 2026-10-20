"""
Automatic checks for AppWindow (see-through, on top, dragging), GlobalKeys
(hotkeys that work while another program is in front) and the new Label
options max_width / overflow / min_font_size / wraplength / fade_ms.
Also checks that v1.0 Label code still works the same.

AppWindow and GlobalKeys talk to Windows. These checks use a pretend
Windows, so they run on any computer (and no window opens).

Run this file in Visual Studio (right-click > Start without Debugging).
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"          # no sound plays while testing
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame as pg
pg.init()
screen = pg.display.set_mode((900, 420))

import PygameTkinterGUITools as g

results = []


def check(name, condition):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name)


def picture(widget):
    """Draw a widget on a blank surface and return its pixels."""
    surface = pg.Surface((900, 420))
    widget.draw(surface)
    return pg.image.tostring(surface, "RGB")


LONG = "A Really Long Song Title (Extended Club Mix) - by Somebody Famous"


# ---------- v1.0 Label is unchanged ----------
old = g.Label(20, 20, "Score: 0", font_size=40)
font = g.get_font(None, 40)
check("v1.0 Label is the same size", (old.width, old.height) == font.size("Score: 0"))
check("v1.0 Label still uses the plain drawing", old._is_plain(old._get_text()))
long_old = g.Label(0, 0, LONG, font_size=48)
check("v1.0 Label has no width limit", long_old.width == g.get_font(None, 48).size(LONG)[0])
surface = pg.Surface((900, 420))
surface.blit(font.render("Score: 0", True, old.cget("fg")), (20, 20))
check("v1.0 Label draws exactly the same", picture(old) == pg.image.tostring(surface, "RGB"))
old.config(text="Score: 10")
check("v1.0 config(text=) changes straight away", old._old_picture is None)

# ---------- max_width + overflow ----------
short = g.Label(0, 0, "Short", font_size=48, max_width=820)
check("short text is not changed", short.width <= 820 and short._fit_lines(["Short"], 820)[1] == ["Short"])

shrink = g.Label(0, 0, LONG, font_size=48, max_width=500)
check("overflow is 'shrink' when left out", shrink._limit() == (500, "shrink"))
check("shrink fits inside max_width", shrink.width <= 500)
full = g.Label(0, 0, "Short", font_size=48, max_width=500)
check("shrunk label stays as tall as the full-size text", shrink.height == full.height)
small_font, lines = shrink._fit_lines([LONG], 500)
check("shrink uses a smaller font", small_font.get_height() < g.get_font(None, 48).get_height())
check("shrink keeps all the words", lines == [LONG])

tiny = g.Label(0, 0, LONG * 3, font_size=48, max_width=200, min_font_size=20)
check("too long even at min_font_size: still fits", tiny.width <= 200)
check("too long even at min_font_size: ends in ...", tiny._fit_lines([LONG * 3], 200)[1][0].endswith("..."))

cut = g.Label(0, 0, LONG, font_size=48, max_width=400, overflow="cut")
check("cut fits inside max_width", cut.width <= 400)
check("cut ends in ...", cut._fit_lines([LONG], 400)[1][0].endswith("..."))
check("cut keeps the font size", cut._fit_lines([LONG], 400)[0] is g.get_font(None, 48))

wrap = g.Label(0, 0, LONG, font_size=48, max_width=400, overflow="wrap")
check("wrap fits inside max_width", wrap.width <= 400)
check("wrap uses more lines", len(wrap._fit_lines([LONG], 400)[1]) > 1)
check("wrap makes the label taller", wrap.height > full.height)

alias = g.Label(0, 0, LONG, font_size=48, wraplength=400)
check("wraplength= is the same as overflow='wrap'", alias._limit() == (400, "wrap")
      and (alias.width, alias.height) == (wrap.width, wrap.height))

outlined = g.Label(0, 0, LONG, font_size=48, outline=4, max_width=500)
check("max_width includes the outline", outlined.width <= 500)

try:
    g.Label(0, 0, LONG, max_width=300, overflow="squash")
    check("a wrong overflow gives an error", False)
except ValueError:
    check("a wrong overflow gives an error", True)

grow = g.Label(0, 0, "Short", font_size=48, max_width=400)
grow.config(text=LONG)
check("config(text=) fits the new text", grow.width <= 400)
grow.config(max_width=None)
check("config(max_width=None) removes the limit", grow.width > 400)

variable = g.StringVar(value="Short")
linked = g.Label(0, 0, textvariable=variable, font_size=48, max_width=400)
variable.set(LONG)
linked.draw(pg.Surface((900, 420)))
check("textvariable text fits too", linked.width <= 400)

centred = g.Label(450, 60, LONG, font_size=48, max_width=500, center=True)
check("center=True stays centred", centred.get_rect().center == (450, 60))

g.Debug.on = True
centred.draw(pg.Surface((900, 420)))          # draws the max_width box
wrap.draw(pg.Surface((900, 420)))
g.Debug.on = False
check("F1 debug view draws without crashing", True)

# ---------- fade_ms ----------
fader = g.Label(0, 0, "Old song", font_size=48, outline=3, fade_ms=400)
check("no fade when the label is made", fader._old_picture is None)
fader.config(text="New song")
check("changing the text starts a fade", fader._old_picture is not None)
fader.draw(pg.Surface((900, 420)))
check("still fading straight after", fader._old_picture is not None)
fader._fade_start -= 500                      # pretend 500 ms have passed
fader.draw(pg.Surface((900, 420)))
check("fade finishes after fade_ms", fader._old_picture is None)
fader.config(fg=(255, 0, 0))
check("changing only the colour doesn't fade", fader._old_picture is None)
plain_fader = g.Label(0, 0, "A", fade_ms=300)
plain_fader.config(text="B")
check("fade works without an outline", plain_fader._old_picture is not None)


# ---------- AppWindow (not on Windows / no window handle) ----------
window = g.AppWindow(transparent_color=(1, 1, 1), topmost=True, draggable=True)
check("AppWindow doesn't crash without Windows", window.get_position() == (0, 0))
check("handle_event does nothing without Windows",
      window.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(5, 5))) is False)
window.config(topmost=False, transparent_colour=(2, 2, 2))
check("config() accepts the colour spelling", window.cget("transparent_color") == (2, 2, 2))
try:
    window.config(see_through=True)
    check("a wrong option gives an error", False)
except ValueError:
    check("a wrong option gives an error", True)


class FakeUser32:
    """Pretends to be Windows: remembers what AppWindow asked for."""
    HWND_TOPMOST, HWND_NOTOPMOST = "top", "not top"

    def __init__(self):
        self.style = 0
        self.colour = None
        self.order = None
        self.window = [100, 200]
        self.mouse = [150, 230]
        self.keys = set()

    def get_style(self, hwnd, index):
        return self.style

    def set_style(self, hwnd, index, value):
        self.style = value
        return 1

    def SetLayeredWindowAttributes(self, hwnd, colorref, alpha, flags):
        self.colour = colorref
        return 1

    def SetWindowPos(self, hwnd, after, x, y, w, h, flags):
        if after is not None:
            self.order = after
        if not flags & 0x2:                   # SWP_NOMOVE not set: it moves
            self.window = [x, y]
        return 1

    class _Box:
        pass

    def make_rect(self):
        return self._Box()

    def make_point(self):
        return self._Box()

    def ref(self, thing):
        return thing

    def GetWindowRect(self, hwnd, rect):
        rect.left, rect.top = self.window
        return 1

    def GetCursorPos(self, point):
        point.x, point.y = self.mouse
        return 1

    def GetAsyncKeyState(self, key):
        return -32768 if key in self.keys else 0     # top bit set = held


fake = FakeUser32()
moved = []
window = g.AppWindow()
window._user32, window._hwnd = fake, 1234
window.config(transparent_color=(1, 2, 3), topmost=True, draggable=True,
              on_moved=lambda: moved.append(window.get_position()))
check("see-through turns on the layered style", fake.style & 0x80000)
check("the colour is sent backwards (0xBBGGRR)", fake.colour == 0x030201)
check("topmost=True puts it on top", fake.order == "top")
window.config(topmost=False)
check("topmost=False takes it off the top", fake.order == "not top")
window.config(transparent_color="#010101")
check("a colour string works too", fake.colour == 0x010101)
window.config(transparent_color=None)
check("transparent_color=None turns see-through off", not fake.style & 0x80000)
window.move(30, 40)
check("move() moves the window", window.get_position() == (30, 40))

fake.window, fake.mouse = [100, 200], [150, 230]
check("pressing starts a drag", window.handle_event(
    pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(50, 30))) and window.dragging)
fake.mouse = [400, 330]
window.handle_event(pg.event.Event(pg.MOUSEMOTION, pos=(50, 30), rel=(0, 0), buttons=(1, 0, 0)))
check("dragging uses the screen-wide mouse", window.get_position() == (350, 300))
check("on_moved waits until you let go", moved == [])
window.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=(50, 30)))
check("letting go runs on_moved once", moved == [(350, 300)] and not window.dragging)
window.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(50, 30)))
window.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=(50, 30)))
check("a click without moving doesn't run on_moved", len(moved) == 1)
window.config(draggable=False)
check("draggable=False ignores the mouse", window.handle_event(
    pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(50, 30))) is False)

try:
    pg.display.quit()
    g.AppWindow()
    check("AppWindow before set_mode() gives a clear error", False)
except RuntimeError as error:
    check("AppWindow before set_mode() gives a clear error", "set_mode" in str(error))
pg.display.init()
screen = pg.display.set_mode((900, 420))


# ---------- GlobalKeys ----------
hotkeys = g.GlobalKeys()
hotkeys.bind("toggle", pg.K_F11)
hotkeys.bind("next", "o", ctrl=True, shift=True)
hotkeys.bind("pad", pg.K_KP5, "left", "f13")
check("keys become Windows key numbers", hotkeys.binds["toggle"][0][0] == 0x7A
      and hotkeys.binds["next"][0][0] == ord("O")
      and [k[0] for k in hotkeys.binds["pad"]] == [0x65, 0x25, 0x7C])
hotkeys.update(16)
check("nothing is pressed without Windows", not hotkeys.is_pressed("toggle"))
check("handle_event never uses events", hotkeys.handle_event(
    pg.event.Event(pg.KEYDOWN, key=pg.K_F11, unicode="", mod=0)) is False)
try:
    hotkeys.was_pressed("jump")
    check("an unbound name gives an error", False)
except ValueError:
    check("an unbound name gives an error", True)
try:
    hotkeys.bind("mouse", pg.K_MENU)
    check("a key Windows can't watch gives an error", False)
except ValueError:
    check("a key Windows can't watch gives an error", True)

hotkeys._user32 = fake                        # pretend Windows from here on
fake.keys = {0x7A}
hotkeys.update(16)
check("was_pressed is True on the first frame", hotkeys.was_pressed("toggle")
      and hotkeys.is_pressed("toggle"))
hotkeys.update(16)
check("was_pressed is False on the next frame", not hotkeys.was_pressed("toggle")
      and hotkeys.held_time("toggle") == 16)
fake.keys = set()
hotkeys.update(16)
check("was_released when let go", hotkeys.was_released("toggle")
      and not hotkeys.is_pressed("toggle"))

fake.keys = {ord("O")}
hotkeys.update(16)
check("O alone doesn't fire Ctrl+Shift+O", not hotkeys.was_pressed("next"))
fake.keys = {ord("O"), 0x11}
hotkeys.update(16)
check("Ctrl+O doesn't fire Ctrl+Shift+O", not hotkeys.was_pressed("next"))
fake.keys = {ord("O"), 0x11, 0x10}
hotkeys.update(16)
check("Ctrl+Shift+O fires once", hotkeys.was_pressed("next") and hotkeys.any_pressed())
hotkeys.update(16)
check("...and only once", not hotkeys.was_pressed("next"))
fake.keys = {0x7A, 0x11}
hotkeys.update(16)
check("F11 with Ctrl held still counts (ctrl not asked for)", hotkeys.was_pressed("toggle"))

# KeyboardInput is unchanged
keys = g.KeyboardInput()
keys.bind("jump", "space")
keys.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE, unicode=" ", mod=0))
keys.update(16)
check("KeyboardInput still works the same", keys.was_pressed("jump"))

print()
print("ALL TESTS PASS" if all(results) else f"{results.count(False)} TEST(S) FAILED")
pg.quit()
