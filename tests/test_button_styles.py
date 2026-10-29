"""
Automatic checks for the button styles (classic 3D and modern looks):
relief / overrelief, hover_bg="auto", lift, outline, border_radius="pill",
hover_fg, the ready-made styles, the "classic" theme and Frame relief.
Also checks that buttons made the v1.0 way still look exactly the same.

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
BACK = (10, 20, 30)            # the "screen" colour behind each button


def check(name, condition):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name)


# A pretend mouse, so hover can be checked without a real mouse
mouse = [(790, 590)]
pg.mouse.get_pos = lambda: mouse[0]


def draw(widget, at=None, held=False):
    """Draw a widget on a fresh surface, with the mouse at 'at' (None = far away)."""
    mouse[0] = at if at is not None else (790, 590)
    surface = pg.Surface((400, 300))
    surface.fill(BACK)
    if held:
        widget.pressed = True
    widget.draw(surface)
    widget.pressed = False
    return surface


def same(a, b):
    return pg.image.tobytes(a, "RGB") == pg.image.tobytes(b, "RGB")


style = g.Style()
style.reset()

# ---------- v1.0 buttons look exactly the same ----------
def v1_drawing(bg, text_colour):
    """What a plain v1.0 Button(20, 20, 150, 50, "OK") drew."""
    surface = pg.Surface((400, 300))
    surface.fill(BACK)
    r = pg.Rect(20, 20, 150, 50)
    pg.draw.rect(surface, bg, r)
    words = g.get_font(None, 30).render("OK", True, text_colour)
    surface.blit(words, words.get_rect(center=r.center))
    return surface

plain = g.Button(20, 20, 150, 50, "OK")
check("v1.0 button: same pixels as before", same(draw(plain), v1_drawing((100, 150, 255), g.BLACK)))
check("v1.0 button hovered: same pixels as before",
      same(draw(plain, at=(50, 40)), v1_drawing((150, 200, 255), g.BLACK)))
check("v1.0 button held: same pixels as before",
      same(draw(plain, at=(50, 40), held=True), v1_drawing((150, 200, 255), g.BLACK)))
off = g.Button(20, 20, 150, 50, "OK", relief="flat", lift=False, outline=False)
for theme in ("light", "dark", "retro", "high_contrast"):      # the v1.0 themes
    style.theme_use(theme)
    old_way = g.Button(20, 20, 150, 50, "OK", border_radius=8, shadow=True)
    new_off = g.Button(20, 20, 150, 50, "OK", border_radius=8, shadow=True,
                       relief="flat", lift=False, outline=False)
    if not same(draw(old_way, at=(50, 40)), draw(new_off, at=(50, 40))):
        check(f"new options turned off change nothing ({theme})", False)
check("new options turned off change nothing (v1.0 themes)", True)
style.reset()
check("default relief is flat, no lift, no outline",
      plain.cget("relief") == "flat" and not plain.cget("lift") and not plain.cget("outline"))

# ---------- relief ----------
grey = (192, 192, 192)
raised = g.Button(20, 20, 150, 50, "", relief="raised", bg=grey, hover_bg="auto")
picture = draw(raised)
top_left = picture.get_at((21, 21))[:3]
bottom_right = picture.get_at((168, 68))[:3]
check("raised: light edge top-left", sum(top_left) > sum(grey))
check("raised: dark edge bottom-right", sum(bottom_right) < sum(grey))
check("relief with no border_width still shows (uses 3)",
      sum(picture.get_at((22, 40))[:3]) > sum(grey) and picture.get_at((24, 40))[:3] == grey)
held_picture = draw(raised, at=(50, 40), held=True)
check("held raised button goes sunken (dark top-left)",
      sum(held_picture.get_at((21, 21))[:3]) < sum(grey))
check("relief_now: raised -> sunken while held", raised._relief_now(True, True) == "sunken")
sunken = g.Button(20, 20, 150, 50, "", relief="sunken", bg=grey)
picture = draw(sunken)
check("sunken: dark edge top-left", sum(picture.get_at((21, 21))[:3]) < sum(grey))
for relief in ("groove", "ridge", "solid"):
    button = g.Button(20, 20, 150, 50, "A", relief=relief, bg=grey)
    draw(button)
    draw(g.Button(20, 20, 150, 50, "A", relief=relief, bg=grey, border_radius=10))
check("groove / ridge / solid draw (square and round)", True)
try:
    draw(g.Button(20, 20, 150, 50, "A", relief="bumpy"))
    check("a wrong relief gives a clear error", False)
except ValueError as error:
    check("a wrong relief gives a clear error", "raised" in str(error))
toolbar = g.Button(20, 20, 150, 50, "", relief="flat", overrelief="raised", bg=grey,
                   hover_bg="auto")
check("overrelief: flat until hovered", draw(toolbar).get_at((21, 21))[:3] == grey)
check("overrelief: raised when hovered",
      sum(draw(toolbar, at=(50, 40)).get_at((21, 21))[:3]) > sum(g._lighter(grey, 0.3)))

# ---------- every new look shows a press ----------
red = (200, 0, 0)
check("groove <-> ridge swap while held",
      g.Button(0, 0, 10, 10, relief="groove")._relief_now(True, True) == "ridge"
      and g.Button(0, 0, 10, 10, relief="ridge")._relief_now(True, True) == "groove")
check("solid sinks in while held",
      g.Button(0, 0, 10, 10, relief="solid")._relief_now(True, True) == "sunken")
for name, options in [("pill", dict(border_radius="pill")), ("outline", dict(outline=True)),
                      ("hover_fg", dict(hover_bg=red, hover_fg=(255, 255, 255))),
                      ("lift", dict(hover_bg=red, lift=True)),
                      ("sunken", dict(relief="sunken", hover_bg=red))]:
    button = g.Button(20, 20, 150, 50, "", bg=red, **options)
    up = draw(button, at=(50, 40)).get_at((90, 45))[:3]
    down = draw(button, at=(50, 40), held=True).get_at((90, 45))[:3]
    check(f"{name}: darker while held (no active_bg)", sum(down) < sum(up))
classic_held = g.Button(20, 20, 150, 50, "", style="Classic.Button")
check("raised: sinks in, but doesn't also go darker",
      draw(classic_held, at=(50, 40), held=True).get_at((90, 45))[:3]
      == draw(classic_held, at=(50, 40)).get_at((90, 45))[:3])

# ---------- auto hover / active ----------
red = (200, 0, 0)
auto = g.Button(20, 20, 150, 50, "", bg=red, hover_bg="auto", active_bg="auto")
normal = draw(auto).get_at((90, 45))[:3]
hover = draw(auto, at=(50, 40)).get_at((90, 45))[:3]
held = draw(auto, at=(50, 40), held=True).get_at((90, 45))[:3]
check("hover_bg='auto' is a lighter red (not the theme's blue)",
      hover[0] > normal[0] and hover[1] > 0 and hover[1] < hover[0])
check("active_bg='auto' is a darker red", held[0] < normal[0] and held[2] == 0)
check("_lighter / _darker", g._lighter((0, 0, 0), 1) == (255, 255, 255)
      and g._darker((200, 100, 50), 0.5) == (100, 50, 25))

# ---------- lift ----------
lift = g.Button(20, 20, 150, 50, "", bg=red, hover_bg=red, lift=True)
resting = draw(lift)
check("lift: a soft shadow under the button", resting.get_at((90, 71))[:3] != BACK)
hovering = draw(lift, at=(50, 40))
check("lift: rises 2 pixels on hover",
      hovering.get_at((90, 18))[:3] == red and resting.get_at((90, 18))[:3] != red)
check("lift: the clickable area doesn't move", lift.get_rect() == pg.Rect(20, 20, 150, 50))
disabled_lift = g.Button(20, 20, 150, 50, "", bg=red, lift=True, state="disabled")
check("disabled button never lifts",
      same(draw(disabled_lift, at=(50, 40)), draw(disabled_lift)))

# ---------- outline ----------
ghost = g.Button(20, 20, 150, 50, "", bg=red, outline=True, border_width=2)
picture = draw(ghost)
check("outline: middle is see-through", picture.get_at((90, 45))[:3] == BACK)
check("outline: border in the bg colour", picture.get_at((20, 45))[:3] == red)
check("outline: fills with bg on hover", draw(ghost, at=(50, 40)).get_at((90, 45))[:3] == red)
words = g.Button(20, 20, 150, 50, "WWWW", bg=red, outline=True)
picture = draw(words)
reds = sum(1 for x in range(40, 150) for y in range(30, 60) if picture.get_at((x, y))[:3] == red)
check("outline: text in the bg colour", reds > 20)

# ---------- pill, hover_fg, hover_border_color ----------
pill = g.Button(20, 20, 150, 40, "", bg=red, border_radius="pill")
picture = draw(pill)
check("pill: corners are round (radius = half the height)",
      picture.get_at((21, 21))[:3] == BACK and picture.get_at((40, 21))[:3] == red
      and picture.get_at((20, 40))[:3] == red)
fg_button = g.Button(20, 20, 150, 50, "WWWW", bg=(0, 0, 0), hover_bg=(0, 0, 0),
                     fg=(0, 0, 255), hover_fg=(0, 255, 0))
picture = draw(fg_button, at=(50, 40))
greens = sum(1 for x in range(40, 150) for y in range(30, 60)
             if picture.get_at((x, y))[:3] == (0, 255, 0))
check("hover_fg changes the text colour on hover", greens > 20)
border_button = g.Button(20, 20, 150, 50, "", border_width=3, border_color=(255, 255, 255),
                         hover_border_colour=(255, 0, 255))
check("hover_border_colour (colour spelling) works",
      draw(border_button, at=(50, 40)).get_at((21, 40))[:3] == (255, 0, 255)
      and draw(border_button).get_at((21, 40))[:3] == (255, 255, 255))

# ---------- image buttons ----------
image = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples",
                     "assets", "button.png")
picture_button = g.Button(20, 20, 150, 50, image=image, relief="raised", bg=grey, lift=True)
draw(picture_button)
draw(picture_button, at=(50, 40), held=True)
check("image buttons draw with relief and lift", True)

# ---------- ready-made styles and the classic theme ----------
check("'classic' is a theme", "classic" in style.theme_names())
for theme in style.theme_names():
    style.theme_use(theme)
    looks = {name: g.Button(20, 20, 150, 50, "A", style=name)
             for name in ("Classic.Button", "Modern.Button", "Outline.Button", "Pill.Button")}
    ok = (looks["Classic.Button"].cget("relief") == "raised"
          and looks["Modern.Button"].cget("lift") is True
          and looks["Outline.Button"].cget("outline") is True
          and looks["Pill.Button"].cget("border_radius") == "pill")
    for button in looks.values():
        draw(button)
        draw(button, at=(50, 40), held=True)
    if not ok:
        check(f"ready-made styles in the {theme} theme", False)
check("ready-made styles work in every theme", True)
style.theme_use("light")
red_modern = g.Button(20, 20, 150, 50, "", style="Modern.Button", bg=red)
check("style='Modern.Button', bg=red: hovers light red",
      draw(red_modern, at=(50, 40)).get_at((90, 40))[:3] == g._lighter(red, 0.3))
style.theme_use("classic")
classic_button = g.Button(20, 20, 150, 50, "OK")
check("classic theme: grey raised buttons",
      classic_button.cget("bg") == (192, 192, 192) and classic_button.cget("relief") == "raised")
for widget in (classic_button, g.Frame(0, 0, 200, 100), g.LabelFrame(0, 0, 200, 100, "Hi"),
               g.TextBox(0, 0, placeholder="x"), g.Listbox(0, 0, items=["a"]),
               g.Combobox(0, 0, values=["a"]), g.Progressbar(0, 0), g.Notebook(0, 0),
               g.Table(0, 0), g.ScrolledFrame(0, 0), g.Label(0, 0, "a")):
    widget.draw(screen)
check("every widget draws in the classic theme", True)
root = g.Root(screen)
check("classic theme: Root stays flat", root.cget("relief") == "flat")
style.reset()

# ---------- Frame / LabelFrame relief ----------
frame = g.Frame(20, 20, 200, 100, bg=grey, relief="raised")
picture = draw(frame)
check("Frame relief='raised': light top-left, dark bottom-right",
      sum(picture.get_at((21, 21))[:3]) > sum(grey) and sum(picture.get_at((218, 118))[:3]) < sum(grey))
check("Frame without relief looks the same as v1.0",
      same(draw(g.Frame(20, 20, 200, 100)), draw(g.Frame(20, 20, 200, 100, relief="flat"))))
group = g.LabelFrame(20, 20, 200, 100, "Title", relief="groove")
picture = draw(group)
title_height = group._font().get_height()
gap_y = 20 + title_height // 2
check("LabelFrame relief: a gap in the border for the title",
      picture.get_at((60, gap_y))[:3] != picture.get_at((200, gap_y))[:3])
frame.config(relief="sunken")
check("config(relief=...) works", sum(draw(frame).get_at((21, 21))[:3]) < sum(grey))

print()
print("ALL TESTS PASS" if all(results) else f"{results.count(False)} TEST(S) FAILED")
pg.quit()
