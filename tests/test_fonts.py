"""
Automatic checks for fonts: font files, add_font(), font_style,
list_fonts() and the "font not found" warnings.

Run this file in Visual Studio (right-click > Start without Debugging).
"""
import io
import os
import sys
import tempfile
import contextlib

os.environ["SDL_VIDEODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

import pygame as pg
pg.init()
screen = pg.display.set_mode((400, 300))

import PygameTkinterGUITools as g

results = []
EXAMPLES = os.path.join(HERE, "..", "examples")
PIXEL = os.path.join(EXAMPLES, "assets", "fonts", "PressStart2P.ttf")


def check(name, condition):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name)


def printed(function):
    """Run function() and return (its result, what it printed)."""
    words = io.StringIO()
    with contextlib.redirect_stdout(words):
        result = function()
    return result, words.getvalue()


# ---------- v1.0 calls still work the same ----------
check("v1.0: get_font(None, 30) is reused", g.get_font(None, 30) is g.get_font(None, 30))
check("v1.0: cache key is still (name, size)", (None, 30) in g._font_cache)
check("v1.0: same size as pygame's own SysFont",
      g.get_font(None, 30).size("Hello") == pg.font.SysFont(None, 30).size("Hello"))
check("v1.0: font_style=None is the same font", g.get_font(None, 30, None) is g.get_font(None, 30))
check("v1.0: Label without font_style looks the same",
      g.Label(0, 0, "Hello").width == g.get_font(None, 24).size("Hello")[0])

# ---------- Font files ----------
default_w = g.get_font(None, 24).size("Hello")[0]
pixel = g.get_font(PIXEL, 24)
check("font file loads (full path)", pixel.size("Hello") == pg.font.Font(PIXEL, 24).size("Hello"))
check("font file is different from the default", pixel.size("Hello")[0] != default_w)
check("font file is reused", g.get_font(PIXEL, 24) is pixel)

# A relative path is found from the game's folder, even if the current
# folder is somewhere else (like Visual Studio sometimes does)
old_argv, old_cwd = sys.argv[:], os.getcwd()
sys.argv[0] = os.path.join(EXAMPLES, "font_example.py")
os.chdir(HERE)
try:
    relative = g.get_font("assets/fonts/PressStart2P.ttf", 20)
    check("relative font path found from the game folder",
          relative.size("Hi") == pg.font.Font(PIXEL, 20).size("Hi"))
    check("_find_font_file finds it", g._find_font_file("assets/fonts/PressStart2P.ttf"))
finally:
    sys.argv[:] = old_argv
    os.chdir(old_cwd)

# ---------- Missing or broken files never crash ----------
font, words = printed(lambda: g.get_font("assets/no_such_font.ttf", 24))
check("missing font file doesn't crash", font is not None)
check("missing font file uses the default font", font.size("Hello")[0] == default_w)
check("missing font file prints a warning", "not found" in words)
_, words = printed(lambda: g.get_font("assets/no_such_font.ttf", 40))
check("the warning only shows once", words == "")

broken = os.path.join(tempfile.mkdtemp(), "broken.ttf")
with open(broken, "w") as f:
    f.write("this is not a font")
font, words = printed(lambda: g.get_font(broken, 24))
check("broken font file doesn't crash", font is not None)
check("broken font file prints a warning", "couldn't be opened" in words)

# ---------- Installed fonts ----------
font, words = printed(lambda: g.get_font("NoSuchFontXyz", 24))
check("missing installed font doesn't crash", font is not None)
check("missing installed font prints a warning with a tip",
      "isn't installed" in words and ".ttf" in words)
fonts = g.list_fonts()
check("list_fonts() gives a list of names", isinstance(fonts, list)
      and all(isinstance(name, str) for name in fonts))
check("list_fonts() is sorted", fonts == sorted(fonts))
if fonts:
    _, words = printed(lambda: g.get_font(fonts[0], 24))
    check("an installed font gives no warning", words == "")

# ---------- add_font() ----------
g.add_font("Pixel", PIXEL)
check("add_font name works", g.get_font("pixel", 24).size("Hello") == pixel.size("Hello"))
check("add_font name ignores capitals", g.get_font("PIXEL", 24).size("Hello") == pixel.size("Hello"))
label = g.Label(0, 0, "Hello", font_name="pixel")
check("Label uses an add_font name", label.width == pixel.size("Hello")[0])
_, words = printed(lambda: g.add_font("oops", "assets/missing.ttf"))
check("add_font warns straight away about a missing file", "not found" in words)

style = g.Style()
style.configure(".", font_name="pixel")
check("Style can use a font file for every widget",
      g.Label(0, 0, "Hello").width == pixel.size("Hello")[0])
style.reset()

# ---------- font_style ----------
plain = g.get_font(None, 24)
bold = g.get_font(None, 24, "bold")
check("bold is a different font object", bold is not plain)
def ink(font):
    """How many pixels the words cover (bold letters are thicker)."""
    picture = font.render("Hello world", True, (255, 255, 255))
    return sum(1 for x in range(picture.get_width()) for y in range(picture.get_height())
               if picture.get_at((x, y))[0] > 128)


check("bold text is thicker", ink(g.get_font(None, 48, "bold")) > ink(g.get_font(None, 48)))
check("plain font isn't made bold by mistake", not plain.get_bold())
check("italic", g.get_font(None, 24, "italic").get_italic())
check("underline", g.get_font(None, 24, "underline").get_underline())
check("word order doesn't matter",
      g.get_font(None, 24, "italic bold") is g.get_font(None, 24, "bold italic"))
check("capitals don't matter", g.get_font(None, 24, "BOLD") is bold)
check("'normal' is plain", g.get_font(None, 24, "normal") is plain)
check("bold works on a font file", g.get_font(PIXEL, 24, "bold").get_bold())
_, words = printed(lambda: g.get_font(None, 24, "bald"))
check("a misspelt style prints a warning", "isn't a style" in words)

label = g.Label(0, 0, "Hello world")
label.config(font_style="bold")
check("Label config(font_style='bold') changes its font", label._font().get_bold())
outlined = g.Label(0, 0, "Hello", outline=2)
picture = outlined._text_picture()
outlined.config(font_style="bold")
check("outlined Label redraws with the new style", outlined._text_picture() is not picture)
style.configure(".", font_style="bold")
check("Style can make every widget bold", g.Label(0, 0, "Hello world")._font().get_bold())
style.reset()

# Every widget with a font accepts font_style
made = [
    g.Label(0, 0, "x", font_style="bold"),
    g.Message(0, 0, "x", font_style="bold"),
    g.Button(0, 0, 100, 40, "x", font_style="bold"),
    g.TextBox(0, 0, font_style="bold"),
    g.Checkbutton(0, 0, "x", font_style="bold"),
    g.Radiobutton(0, 0, "x", font_style="bold"),
    g.Scale(0, 0, label="x", font_style="bold"),
    g.Spinbox(0, 0, font_style="bold"),
    g.Listbox(0, 0, items=["x"], font_style="bold"),
    g.Combobox(0, 0, values=["x"], font_style="bold"),
    g.Progressbar(0, 0, font_style="bold"),
    g.Table(0, 0, font_style="bold"),
    g.LabelFrame(0, 0, 100, 100, "x", font_style="bold"),
    g.Notebook(0, 0, font_style="bold"),
    g.Menu(font_style="bold"),
]
check("every widget accepts font_style", all(w.cget("font_style") == "bold" for w in made))
check("their fonts are bold", all(w._font().get_bold() for w in made))
for widget in made:
    if hasattr(widget, "draw") and not isinstance(widget, g.Menu):
        widget.draw(screen)
check("they all draw", True)

popup = g.Popup(10, 10, 200, 150, "Title", title_font_style="bold", visible=True)
popup.draw(screen)
check("Popup title_font_style", popup.cget("title_font_style") == "bold")
check("v1.0: Popup title is plain by default", g.Popup(0, 0).cget("title_font_style") is None)

g.draw_text(screen, "hello", 10, 10, font_style="italic", font_name=PIXEL)
check("draw_text takes font_style", True)
text = g.FloatingText(50, 50, "+10", font_style="bold")
check("FloatingText takes font_style", text.font_style == "bold")
g.Particles.clear()
tip = g.Tooltip(font_style="italic")
check("Tooltip takes font_style", tip.font_style == "italic")

print()
print("ALL TESTS PASS" if all(results) else f"{results.count(False)} TEST(S) FAILED")
