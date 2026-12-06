"""
Automatic checks for the colour picker: askcolor / askcolour and ColorChooser.
Hex box <-> sliders, OK / Cancel / X / Escape / Enter answers, starting
colours, clicks and keys used up while open, and every theme.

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


def check(name, condition):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name)


def key(k, letter=""):
    return pg.event.Event(pg.KEYDOWN, key=k, unicode=letter, mod=0)


def type_text(picker, words):
    for letter in words:
        picker.handle_event(key(ord(letter.lower()), letter))


def click(picker, widget):
    """Click the middle of a widget inside the picker (draw first so it has a place)."""
    picker.draw(screen)
    where = widget.get_rect(widget._last_offset).center
    picker.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=where))
    picker.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=where))


def clear_box(picker):
    for _ in range(8):
        picker.handle_event(key(pg.K_BACKSPACE))


check("version number", g.__version__ == "1.3")

# ---------- starting colours ----------
check("start from a string", g.askcolor(initialcolor="#ee7933").get() == (238, 121, 51))
check("start from a tuple", g.askcolor(initialcolor=(10, 20, 30)).get_hex() == "#0a141e")
check("start: initialcolour spelling", g.askcolor(initialcolour="#ff0000").get() == (255, 0, 0))
check("start: no colour = mid grey", g.askcolor().get() == (128, 128, 128))
check("start: bad colour = mid grey",
      g.askcolor(initialcolor="orange-ish").get() == (128, 128, 128)
      and g.askcolor(initialcolor=(300, 0, 0)).get() == (128, 128, 128))
check("the hex box starts with the colour", g.askcolor(initialcolor=(255, 136, 0)).hex_box.get() == "#ff8800")

# ---------- sliders -> hex ----------
picker = g.askcolor(initialcolor="#000000")
picker.sliders[0].set(255)                  # what dragging the Red slider does
check("sliders -> hex", picker.hex_box.get() == "#ff0000")
picker.sliders[2].set(16)
check("sliders -> hex (blue 16)", picker.hex_box.get() == "#ff0010")

# ---------- hex -> sliders ----------
picker = g.askcolor(initialcolor="#000000")
clear_box(picker)
type_text(picker, "#3366cc")
check("hex -> sliders", picker.get() == (51, 102, 204) and picker.red.get() == 51)
clear_box(picker)
type_text(picker, "00ff80")
check("hex without # -> sliders", picker.get() == (0, 255, 128))
clear_box(picker)
type_text(picker, "#12")
check("half-typed hex is left alone", picker.get() == (0, 255, 128)
      and picker.hex_box.get() == "#12")
type_text(picker, "zz")
check("only hex letters can be typed", picker.hex_box.get() == "#12")
check("_parse_hex ignores invalid text",
      g._parse_hex("#12345") is None and g._parse_hex("#1234567") is None
      and g._parse_hex("#ggggggg"[:7]) is None and g._parse_hex(None) is None
      and g._parse_hex(" #ABCDEF ") == (171, 205, 239))

# ---------- answers ----------
answers = []
picker = g.askcolor(initialcolor="#ee7933", command=answers.append)
click(picker, picker.ok_button)
check("OK result", answers == [((238, 121, 51), "#ee7933")])
check("OK: picker.result and closed",
      picker.result == ((238, 121, 51), "#ee7933") and not picker.visible)
check("OK gives whole numbers", all(isinstance(v, int) for v in picker.result[0]))

answers.clear()
picker = g.askcolor(initialcolor="#ee7933", command=answers.append)
click(picker, picker.cancel_button)
check("Cancel result", answers == [(None, None)] and picker.result == (None, None))

answers.clear()
picker = g.askcolor(command=answers.append)
picker.draw(screen)
corner = picker.get_rect().topleft
x_button = picker.close_button.get_rect(corner).center
picker.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=x_button))
check("X result", answers == [(None, None)] and not picker.visible)

answers.clear()
picker = g.askcolor(command=answers.append)
picker.handle_event(key(pg.K_ESCAPE))
check("Escape result", answers == [(None, None)])

answers.clear()
picker = g.askcolor(initialcolor="#102030", command=answers.append)
picker.handle_event(key(pg.K_RETURN))
check("Enter means OK", answers == [((16, 32, 48), "#102030")])

answers.clear()
picker = g.askcolor(initialcolor="#102030", command=answers.append)
clear_box(picker)
type_text(picker, "#ab")
picker.handle_event(key(pg.K_RETURN))
check("OK with half-typed hex uses the slider colour", answers == [((16, 32, 48), "#102030")])

said = []
picker = g.askcolor(command=lambda: said.append("closed"))
picker.ok()
check("a command with no argument works", said == ["closed"] and picker.result[1] == "#808080")

# ---------- uses up events while open ----------
picker = g.askcolor()
picker.draw(screen)
check("uses up clicks outside it",
      picker.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(5, 5))))
check("uses up keys", picker.handle_event(key(pg.K_SPACE, " ")))
picker.cancel()
check("closed: lets events through",
      not picker.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(5, 5))))

# ---------- names, reopening, drawing ----------
check("askcolour is askcolor", g.askcolour is g.askcolor)
check("ColourChooser is ColorChooser", g.ColourChooser is g.ColorChooser)
keep = g.ColorChooser("Paint", initialcolor=(1, 2, 3))
check("ColorChooser starts hidden", not keep.visible)
keep.show()
keep.set("#ffffff")
check("set() moves the sliders and hex box", keep.get() == (255, 255, 255)
      and keep.hex_box.get() == "#ffffff")
keep.ok()
keep.show()
check("show() again: result cleared, colour kept",
      keep.result == (None, None) and keep.get_hex() == "#ffffff")
keep.draw(screen)
check("centred on the screen", keep.get_rect().center == (400, 300))
picker = g.askcolor(initialcolor=(200, 0, 0), bg=(20, 20, 20), fg=(255, 255, 0),
                    title_font_size=30)
picker.draw(screen)
centre = picker.sample.get_rect(picker.sample._last_offset).center
check("the preview square shows the colour", screen.get_at(centre)[:3] == (200, 0, 0))
check("**options go to the Popup", picker.cget("bg") == (20, 20, 20)
      and picker.cget("title_font_size") == 30)
check("labels use the Popup's text colour", picker._words[0].fg == (255, 255, 0))
style = g.Style()
for theme in style.theme_names():
    style.theme_use(theme)
    picker = g.askcolor(initialcolor="#ee7933")
    picker.update(16)
    picker.draw(screen)
style.reset()
check("draws in every theme", True)

print()
print("ALL TESTS PASS" if all(results) else f"{results.count(False)} TEST(S) FAILED")
pg.quit()
