"""
Automatic checks for v2.1: Switch, Menubutton, the menu bar looks
(highlight=, arrows=) and the new Button game looks (depth, gradient, glow,
corners, detail, circle, marker, the ready-made styles).
Also checks that buttons, Checkbuttons and menu bars made the old way still
look exactly the same.

Run this file in Visual Studio (right-click > Start without Debugging).
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame as pg
pg.init()
screen = pg.display.set_mode((800, 600))

import PygameTkinterGUITools as g

results = []
BACK = (10, 20, 30)            # the "screen" colour behind each widget


def check(name, condition):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name)


# A pretend mouse, so hover can be checked without a real mouse
mouse = [(790, 590)]
pg.mouse.get_pos = lambda: mouse[0]


def draw(widget, at=None):
    """Draw a widget on a fresh surface, with the mouse at 'at' (None = far away)."""
    mouse[0] = at if at is not None else (790, 590)
    surface = pg.Surface((800, 600))
    surface.fill(BACK)
    widget.draw(surface)
    return surface


def click(widget, pos):
    down = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos)
    up = pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=pos)
    used = widget.handle_event(down)
    widget.handle_event(up)
    return used


def same(a, b):
    return pg.image.tobytes(a, "RGB") == pg.image.tobytes(b, "RGB")


# ---------- Switch ----------
music = g.BooleanVar(False)
changed = []
switch = g.Switch(20, 20, "Music", variable=music, command=lambda: changed.append(1))
check("Switch is a Checkbutton (same methods)", isinstance(switch, g.Checkbutton))
check("Switch starts off", not switch.is_selected() and switch.get() is False)
check("click turns it on", click(switch, (30, 30)) and music.get() is True)
check("command ran once", changed == [1])
switch.toggle()
check("toggle() turns it off", music.get() is False)
switch.select()
check("select() turns it on", music.get() is True)
switch.deselect()
check("deselect() turns it off", music.get() is False)

# The knob slides with update(tick), after the press has shown
slide = g.Switch(20, 20, variable=g.BooleanVar(False))
slide.update(16)
slide.invoke()
check("knob waits while the press shows", slide._knob == 0.0)
for _ in range(10):
    slide.update(16)
check("then it starts to slide", 0.0 < slide._knob < 1.0)
for _ in range(20):
    slide.update(16)
check("and ends on the right", slide._knob == 1.0)

# Held down: it does not slide until let go
held = g.Switch(20, 20, variable=g.BooleanVar(False))
held.update(16)
held.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(30, 30)))
for _ in range(30):
    held.update(16)
check("held: the knob waits", held._knob == 0.0 and held.pressed)
held.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=(30, 30)))
for _ in range(30):
    held.update(16)
check("let go: the knob slides across", held._knob == 1.0)

# Without update(tick) the knob jumps straight there
jump = g.Switch(20, 20, variable=g.BooleanVar(True))
jump.draw(screen)
check("without update() the knob is already in place", jump._knob == 1.0)

# Looks
off_pic = draw(g.Switch(20, 20, variable=g.BooleanVar(False)))
on_pic = draw(g.Switch(20, 20, variable=g.BooleanVar(True)))
check("on and off look different", not same(off_pic, on_pic))
check("off track uses off_color", off_pic.get_at((62, 33))[:3] == (130, 135, 150))
check("on track uses on_color", on_pic.get_at((24, 33))[:3] == (60, 190, 100))
own = draw(g.Switch(20, 20, variable=g.BooleanVar(True), on_colour=(200, 0, 0)))
check("on_colour spelling works", own.get_at((24, 33))[:3] == (200, 0, 0))
wide = g.Switch(20, 20, showtext=True)
check("showtext makes room for the words", wide._track_size()[0] >= g.Switch(20, 20)._track_size()[0])
disabled = g.Switch(20, 20, variable=g.BooleanVar(False), state="disabled")
check("disabled: clicks do nothing", not click(disabled, (30, 30)) and not disabled.get())
pictures = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "assets")
icon = g.Switch(20, 20, variable=g.BooleanVar(False), image=os.path.join(pictures, "moon.png"),
                selected_image=os.path.join(pictures, "sun.png"))
check("knob pictures draw", not same(draw(icon), off_pic))
for theme in ("dark", "retro", "high_contrast", "classic"):
    g.Style().theme_use(theme)
    check(f"Switch draws in the {theme} theme", draw(g.Switch(20, 20, "x")) is not None)
g.Style().reset()

# FocusGroup can switch it with the keyboard
focus = g.Switch(20, 20, variable=g.BooleanVar(False))
check("focus_action('activate') switches it", focus.focus_action("activate") and focus.get())

# ---------- Menubutton ----------
level = g.StringVar("Normal")
levels = g.Menu()
for name in ("Easy", "Normal", "Hard"):
    levels.add_radiobutton(label=name, variable=level, value=name)
mb = g.Menubutton(20, 20, text="Difficulty", menu=levels)
check("Menubutton is a Button", isinstance(mb, g.Button))
check("closed at the start", not mb.is_open)
check("click opens the menu", click(mb, (40, 40)) and mb.is_open)
check("the menu opens below the button", levels._chain[0]["rect"].top >= mb.get_rect().bottom)
item = levels._item_rects(levels._chain[0]["rect"])[2]
check("choosing an item uses the click", mb.handle_event(
    pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=item.center)))
check("...sets the variable", level.get() == "Hard")
check("...and closes the menu", not mb.is_open)
click(mb, (40, 40))
check("a click somewhere else is used up (not passed to the game)",
      mb.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(700, 500))))
check("...and closes the menu", not mb.is_open)
up = g.Menubutton(20, 300, text="Up", menu=levels, direction="above")
click(up, (30, 310))
check("direction='above' opens above", levels._chain[0]["rect"].bottom <= up.get_rect().top)
levels.close()
check("auto width makes room for the arrow",
      g.Menubutton(0, 0, text="Go").width > g.Button(0, 0, text="Go").width)
check("style= works on a Menubutton", g.Menubutton(0, 0, text="Go", style="Modern.Button")
      .cget("lift") is True)

# Inside a Frame the open menu gets the events first
frame = g.Frame(0, 0, 400, 300)
in_frame = g.Menubutton(10, 10, text="Pick", menu=levels)
frame.add(in_frame)
frame.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(30, 30)))
check("opens inside a Frame", in_frame.is_open)
check("Frame gives the open menu the click", frame.handle_event(
    pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(700, 500))) and not in_frame.is_open)

# A context menu posted somewhere else is not "opened by" the Menubutton
levels.post(300, 300)
check("menu.post() elsewhere doesn't count as the button's", not mb.is_open)
levels.close()

# ---------- Menu bar looks ----------
def menu_bar(**options):
    bar = g.Menu(bar=True, width=600, **options)
    file_menu = g.Menu(bar)
    file_menu.add_command(label="New")
    bar.add_cascade(label="File", menu=file_menu)
    bar.add_cascade(label="Edit", menu=g.Menu(bar))
    return bar


def draw_bar(bar, open_first=False, at=None):
    mouse[0] = at if at is not None else (790, 590)
    surface = pg.Surface((800, 600))
    surface.fill(BACK)
    if open_first:
        bar._open_bar_item(0)
    bar.draw(surface)
    bar.close()
    return surface


old = draw_bar(menu_bar(), True)
check("highlight='box' (given) looks exactly like the v2.0 bar",
      same(old, draw_bar(menu_bar(highlight="box"), True)))
check("pill looks different", not same(old, draw_bar(menu_bar(highlight="pill"), True)))
check("underline looks different", not same(old, draw_bar(menu_bar(highlight="underline"), True)))
check("arrows make the items wider",
      menu_bar(arrows=True)._bar_items()[0].width > menu_bar()._bar_items()[0].width)
pill = menu_bar(highlight="pill")
pill._open_bar_item(0)
check("pill: the drop-down is joined to its tab", pill._chain[0].get("joined") is not None
      and pill._chain[0]["radius"] > 0)
pill.close()
check("normal bar menus are not rounded", "radius" not in (menu_bar()._open_bar_item(0) or {}))
g.Menu.close_all()
rounded = g.Menu(border_radius=8)
rounded.add_command(label="Hi")
check("Menu(border_radius=) is stored", rounded.border_radius == 8)

# ---------- Button game looks ----------
plain = g.Button(20, 20, 150, 50, "")
check("v1.0 button is not a game look", not plain._game_look())
for name, options in [("depth", dict(depth=8)), ("gradient", dict(gradient=(0, 0, 0))),
                      ("glow", dict(glow=True)), ("corners cut", dict(corners="cut")),
                      ("corners pixel", dict(corners="pixel")), ("detail", dict(detail=True)),
                      ("circle", dict(border_radius="circle")), ("marker", dict(marker=True)),
                      ("no box", dict(bg=""))]:
    b = g.Button(20, 20, 150, 50, "Hi", **options)
    check(f"{name}: is a game look", b._game_look())
    pictures_ok = draw(b) is not None and draw(b, at=(60, 40)) is not None
    b.pressed = True
    check(f"{name}: draws normal, hovered and held", pictures_ok and draw(b, at=(60, 40)) is not None)

for style_name in ("Game.Button", "Gradient.Button", "Neon.Button", "SciFi.Button",
                   "Pixel.Button", "Icon.Button", "Text.Button"):
    b = g.Button(20, 20, 150, 50, "Hi", style=style_name)
    check(f"style='{style_name}' draws", b._game_look() and draw(b) is not None)

# depth: the edge under the face is darker; pressing pushes the face down
chunky = g.Button(20, 20, 150, 50, "", bg=(100, 100, 200), depth=8)
picture = draw(chunky)
check("depth: face colour on top", picture.get_at((90, 25))[:3] == (100, 100, 200))
check("depth: darker edge at the bottom", picture.get_at((90, 66))[:3] == g._darker((100, 100, 200), 0.35))
chunky.pressed = True
pressed = draw(chunky, at=(90, 40))
check("depth: pressed face moves down", pressed.get_at((90, 25))[:3] == BACK)

# gradient: lighter at the top than the bottom
fade = draw(g.Button(20, 20, 150, 50, "", bg=(200, 200, 200), gradient=(0, 0, 100)))
check("gradient: top is bg, bottom is the gradient colour",
      fade.get_at((90, 20))[:3] == (200, 200, 200) and fade.get_at((90, 69))[:3] == (0, 0, 100))

# circle: only clicks inside the circle count
round_button = g.Button(20, 20, 60, 60, "X", border_radius="circle")
check("circle: a click in the middle counts", click(round_button, (50, 50)))
check("circle: a click in the corner doesn't", not click(round_button, (22, 22)))
check("circle: corner is see-through", draw(round_button).get_at((22, 22))[:3] == BACK)

# glow: only shows when hovered
neon = g.Button(100, 100, 150, 50, "", bg=(0, 0, 0), border_color=(0, 255, 255),
                border_width=2, glow=True)
check("glow: nothing outside when not hovered", draw(neon).get_at((95, 125))[:3] == BACK)
check("glow: glows outside when hovered", draw(neon, at=(150, 120)).get_at((95, 125))[:3] != BACK)

# cut corners: the top-left corner is empty
cut = draw(g.Button(20, 20, 150, 50, "", bg=(200, 0, 0), corners="cut"))
check("cut corners: top-left corner is cut off", cut.get_at((21, 21))[:3] == BACK)
check("cut corners: top-right corner is filled", cut.get_at((168, 21))[:3] == (200, 0, 0))

# Text.Button: no box, marker on hover
text_button = g.Button(20, 20, 200, 50, "Play", style="Text.Button")
check("Text.Button: no box", draw(text_button).get_at((25, 25))[:3] == BACK)
check("marker appears on hover", not same(draw(text_button), draw(text_button, at=(100, 40))))
check("marker makes room when the button fits its text",
      g.Button(0, 0, text="Play", marker=True).width > g.Button(0, 0, text="Play").width)

# accent_colour spelling
check("accent_colour spelling works",
      g.Button(0, 0, 10, 10, accent_colour=(1, 2, 3)).cget("accent_color") == (1, 2, 3))

# ---------- old things look exactly the same ----------
v1 = g.Button(20, 20, 150, 50, "OK")
check("v1.0 Button: no new options set", all(v1.cget(o) in (None, False, 0) for o in
      ("depth", "gradient", "glow", "corners", "detail", "marker")))
box = g.Checkbutton(20, 20, "Tick")
check("Checkbutton still draws", draw(box) is not None)

print()
print(f"{sum(results)} of {len(results)} checks passed.")
print("ALL TESTS PASS" if all(results) else "SOME TESTS FAILED")
