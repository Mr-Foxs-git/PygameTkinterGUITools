"""
Checks for Console, the clipboard functions and the shared text-area code
(v1.3). No window opens (SDL_VIDEODRIVER=dummy).

Run: python tests/test_console.py
"""
import os
import sys
import time

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import pygame as pg
import PygameTkinterGUITools as gui
from PygameTkinterGUITools import Console, Style, THEMES

pg.init()
screen = pg.display.set_mode((800, 600))


# ---- fake events, as if the player typed ----
def type_text(widget, text):
    for char in text:
        widget.handle_event(pg.event.Event(pg.TEXTINPUT, text=char))


def press(widget, key, mod=0):
    return widget.handle_event(pg.event.Event(pg.KEYDOWN, key=key, mod=mod, unicode=""))


def click(widget, pos):
    widget.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))
    widget.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=pos))


def new_console(**options):
    console = Console(10, 10, 400, 200, **options)
    console.draw(screen)
    return console


def test_write_keeps_text_exactly():
    console = new_console()
    console.write("Hello")
    console.write(", world\nNext")
    console.writeln(" line")
    assert console.get_all() == "Hello, world\nNext line\n"


def test_prompt_and_typing_on_the_same_line():
    answers = []
    console = new_console(input_enabled=True, on_enter=lambda: answers.append(console.get()))
    console.write("What is your name? ")
    console.focus_set()
    type_text(console, "Adx")
    press(console, pg.K_BACKSPACE)
    type_text(console, "a")
    # typed text shows after the prompt, on the same line
    assert console._line_text(0) == "What is your name? Ada"
    press(console, pg.K_RETURN)
    assert answers == ["Ada"]
    assert console.get_all() == "What is your name? Ada\n"
    assert console._lines[0][-1] == ["Ada", "input"]       # shown in the input colour


def test_earlier_text_cannot_be_edited():
    console = new_console(input_enabled=True)
    console.write("Age? ")
    console.focus_set()
    for _ in range(10):
        press(console, pg.K_BACKSPACE)                       # nothing typed yet
    press(console, pg.K_HOME)
    type_text(console, "12")
    assert console._line_text(0) == "Age? 12"


def test_cursor_keys_in_the_typed_text():
    console = new_console(input_enabled=True)
    console.focus_set()
    type_text(console, "ac")
    press(console, pg.K_LEFT)
    type_text(console, "b")
    press(console, pg.K_HOME)
    press(console, pg.K_DELETE)
    press(console, pg.K_END)
    type_text(console, "d")
    assert console._typed == "bcd"


def test_output_while_typing_goes_above():
    console = new_console(input_enabled=True)
    console.write("> ")
    console.focus_set()
    type_text(console, "hal")
    console.write("tick\n")
    assert console._line_text(0) == "> tick"
    assert console._line_text(1) == "hal"          # half-typed text moved down
    type_text(console, "f")
    press(console, pg.K_RETURN)
    assert console.get() == "half"


def test_no_typing_unless_enabled():
    console = new_console()
    console.focus_set()
    type_text(console, "x")
    press(console, pg.K_RETURN)
    assert console.get_all() == "" and console.get() == ""


def test_error_and_info_tags():
    console = new_console()
    console.write("ok\n")
    console.write("Oops\n", tag="error")
    console.write("Program finished.\n", tag="info")
    tags = [piece[1] for line in console._lines for piece in line]
    assert tags == ["output", "error", "info"]
    assert console._colour_of("error") == THEMES["light"]["Console"]["error_fg"]
    try:
        console.write("x", tag="red")
        assert False, "a wrong tag should give a clear error"
    except ValueError:
        pass


def test_size_limit():
    console = new_console(max_lines=100)
    for i in range(1000):
        console.writeln(i)
    assert len(console._lines) <= 101
    assert console._line_text(0) == "(earlier output removed)"
    assert console.get_all().rstrip().endswith("999")


def test_endless_output_stays_fast():
    console = new_console()
    start = time.perf_counter()
    for i in range(20000):
        console.write(f"line {i}\n")
        if i % 200 == 0:
            console.draw(screen)
    assert len(console._lines) <= 5001
    assert time.perf_counter() - start < 30, "writing 20,000 lines was too slow"


def test_follows_new_output_unless_scrolled_up():
    console = new_console()
    for i in range(100):
        console.writeln(i)
    assert console.at_bottom()
    console.handle_event(pg.event.Event(pg.MOUSEWHEEL, x=0, y=5, flipped=False))
    pg.mouse.set_pos(100, 100)
    console.scroll_y = 10                        # the player scrolled up to read
    console.writeln("new")
    assert console.scroll_y == 10, "should not jump while the player is reading"
    console.see_end()
    console.writeln("newer")
    assert console.at_bottom()


def test_long_lines_scroll_sideways_or_wrap():
    console = new_console()
    console.writeln("x" * 500)
    assert len(console._rows()) == 2               # the long line + the empty last line
    assert console._most_scroll_x() > 0
    console.draw(screen)                           # very long lines must not crash drawing
    wrapped = new_console(wrap=True)
    wrapped.writeln("x" * 500)
    assert len(wrapped._rows()) > 5
    assert wrapped._most_scroll_x() == 0
    wrapped.draw(screen)
    huge = new_console()
    huge.write("y" * 2_000_000)                    # wider than any surface could be
    huge.draw(screen)


def test_tabs_and_carriage_return():
    console = new_console()
    console.write("a\tb\n")
    assert console._line_text(0) == "a       b"
    console.write("10%\r50%\r100%\n")
    assert console._line_text(1) == "100%"


def test_select_and_copy():
    console = new_console()
    console.write("hello world\nsecond")
    console.anchor, console.insert_pos = (0, 6), (1, 3)
    assert console.get_selection() == "world\nsec"
    console.focus_set()
    press(console, pg.K_c, pg.KMOD_CTRL)
    assert gui.clipboard_get() == "world\nsec"
    press(console, pg.K_a, pg.KMOD_CTRL)
    assert console.get_selection() == "hello world\nsecond"


def test_paste_into_typed_line():
    console = new_console(input_enabled=True)
    console.focus_set()
    gui.clipboard_set("pasted\nsecond line")
    press(console, pg.K_v, pg.KMOD_CTRL)
    assert console._typed == "pasted"              # only the first line


def test_click_and_drag_selects():
    console = new_console()
    console.write("hello world")
    console.draw(screen)
    area = console._text_rect()
    char_w = console._char_size()[0]
    y = area.y + 2
    console.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(area.x + 1, y)))
    console.handle_event(pg.event.Event(pg.MOUSEMOTION, pos=(area.x + 5 * char_w + 1, y),
                                        rel=(0, 0), buttons=(1, 0, 0)))
    console.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=(area.x + 5 * char_w, y)))
    assert console.get_selection() == "hello"


def test_key_repeat_only_while_typing():
    pg.key.set_repeat(0, 0)
    console = new_console(input_enabled=True)
    console.focus_set()
    assert pg.key.get_repeat() == (400, 35)
    press(console, pg.K_ESCAPE)
    assert pg.key.get_repeat() == (0, 0), "the game's own setting must come back"
    click(console, (5, 500))                       # clicking elsewhere also stops typing
    assert not console.typing


def test_clipboard_always_works():
    gui.clipboard_set("abc")
    assert gui.clipboard_get() == "abc"
    gui.clipboard_set("line1\r\nline2")
    assert gui.clipboard_get() == "line1\nline2"


def test_disabled_console():
    console = new_console(input_enabled=True, state="disabled")
    console.focus_set()
    type_text(console, "x")
    assert console._typed == ""
    console.draw(screen)


def test_every_theme_and_zoom():
    for theme in Style().theme_names():
        Style().theme_use(theme)
        console = new_console(input_enabled=True)
        console.write("out\n")
        console.write("err\n", tag="error")
        console.focus_set()
        type_text(console, "typed")
        for size in (14, 20, 40):
            console.config(font_size=size)
            console.draw(screen)
        for option in ("fg", "bg", "error_fg", "input_fg", "info_fg", "select_bg"):
            assert console.cget(option) is not None, (theme, option)
    Style().reset()


def test_in_a_frame_and_hidden():
    frame = gui.Frame(50, 50, 500, 300)
    console = Console(frame, width=300, height=150)
    console.grid(row=0, column=0)
    console.write("inside a frame")
    frame.draw(screen)
    console.hide()
    frame.draw(screen)
    assert not console.handle_event(pg.event.Event(pg.TEXTINPUT, text="x"))


def test_code_font_is_fixed_width():
    console = new_console()
    font = console._font()
    if gui._code_font_name():                      # a fixed-width font is installed
        assert font.size("i")[0] == font.size("M")[0]


def test_selected_typing_is_deleted():
    """Bug found by hand: Backspace / Delete on a selection only removed one letter."""
    console = new_console(input_enabled=True)
    console.write("Name? ")
    console.focus_set()
    type_text(console, "Hello world")
    start = console._typed_start()
    # select "lo wor" with the mouse (as positions on the line)
    console.anchor = (start[0], start[1] + 3)
    console.insert_pos = (start[0], start[1] + 9)
    console._typed_pos = 9
    press(console, pg.K_BACKSPACE)
    assert console._typed == "Helld", console._typed
    # select with Shift + arrows, then Delete
    press(console, pg.K_HOME)
    press(console, pg.K_RIGHT, pg.KMOD_SHIFT)
    press(console, pg.K_RIGHT, pg.KMOD_SHIFT)
    press(console, pg.K_DELETE)
    assert console._typed == "lld", console._typed
    # typing replaces a selection
    press(console, pg.K_END, pg.KMOD_SHIFT)
    console.anchor = (start[0], start[1])
    type_text(console, "X")
    assert console._typed == "X", console._typed
    # a selection that also covers the question only deletes the typed part
    type_text(console, "abc")
    console.anchor = (start[0], 0)
    press(console, pg.K_END, pg.KMOD_SHIFT)
    press(console, pg.K_BACKSPACE)
    assert console._typed == "" and console._line_text(0) == "Name? "
    # Ctrl+X cuts typed text
    type_text(console, "cut me")
    press(console, pg.K_HOME, pg.KMOD_SHIFT)
    press(console, pg.K_x, pg.KMOD_CTRL)
    assert console._typed == "" and gui.clipboard_get() == "cut me"


if __name__ == "__main__":
    tests = [value for name, value in globals().items()
             if name.startswith("test_") and callable(value)]
    failed = 0
    for test in tests:
        try:
            test()
            print("PASS", test.__name__)
        except Exception as error:
            failed += 1
            print("FAIL", test.__name__, "-", repr(error))
    print(f"\n{len(tests) - failed} of {len(tests)} checks passed.")
    sys.exit(1 if failed else 0)
