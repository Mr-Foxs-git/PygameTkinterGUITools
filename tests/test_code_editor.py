"""
Checks for CodeEditor (v1.3): typing, keys, selection, undo, indenting,
comments, find and replace, matching brackets, syntax colours and drawing.
No window opens (SDL_VIDEODRIVER=dummy).

Run: python tests/test_code_editor.py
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
from PygameTkinterGUITools import CodeEditor, Style, FocusGroup

pg.init()
screen = pg.display.set_mode((900, 700))
SHIFT, CTRL = pg.KMOD_SHIFT, pg.KMOD_CTRL


def type_text(widget, text):
    """Type like a person: letters as TEXTINPUT, Enter as a key."""
    for char in text:
        if char == "\n":
            press(widget, pg.K_RETURN)
        else:
            widget.handle_event(pg.event.Event(pg.TEXTINPUT, text=char))


def press(widget, key, mod=0):
    return widget.handle_event(pg.event.Event(pg.KEYDOWN, key=key, mod=mod, unicode=""))


def new_editor(text="", **options):
    editor = CodeEditor(10, 10, 600, 400, text=text, **options)
    editor.focus_set()
    editor.draw(screen)
    return editor


def test_typing_and_get():
    editor = new_editor()
    type_text(editor, "print('hi')")
    assert editor.get() == "print('hi')"
    assert editor.cursor_position() == (1, 12)


def test_get_has_no_extra_newline():
    editor = new_editor("a\nb")
    assert editor.get() == "a\nb"            # tkinter's get("1.0", END) would add "\n"


def test_auto_indent():
    editor = new_editor()
    type_text(editor, "for i in range(3):\nprint(i)\n")
    assert editor.get() == "for i in range(3):\n    print(i)\n    ", repr(editor.get())
    type_text(editor, "if i:  # comment\nx")
    assert editor.get().endswith("    if i:  # comment\n        x")


def test_tab_inserts_spaces_and_backspace_removes_an_indent():
    editor = new_editor()
    press(editor, pg.K_TAB)
    assert editor.get() == "    "
    type_text(editor, "ab")
    press(editor, pg.K_TAB)                  # next tab stop after column 6 is 8
    assert editor.get() == "    ab  "
    editor.set_text("        x")
    editor.insert_pos = (0, 8)
    press(editor, pg.K_BACKSPACE)
    assert editor.get() == "    x"


def test_indent_and_unindent_selected_lines():
    editor = new_editor("a\nb\n\nc")
    editor.anchor, editor.insert_pos = (0, 0), (3, 1)
    press(editor, pg.K_TAB)
    assert editor.get() == "    a\n    b\n\n    c"    # empty lines stay empty
    press(editor, pg.K_TAB, SHIFT)
    assert editor.get() == "a\nb\n\nc"
    assert editor.get_selection() != ""         # the lines stay selected


def test_toggle_comment():
    editor = new_editor("if x:\n    y = 1\n    z = 2")
    editor.anchor, editor.insert_pos = (1, 0), (2, 5)
    press(editor, pg.K_SLASH, CTRL)
    assert editor.get() == "if x:\n    # y = 1\n    # z = 2"
    press(editor, pg.K_SLASH, CTRL)
    assert editor.get() == "if x:\n    y = 1\n    z = 2"


def test_cursor_keys():
    editor = new_editor("    hello world\nab")
    editor.insert_pos = (0, 15)
    press(editor, pg.K_HOME)
    assert editor.insert_pos == (0, 4)            # first non-space
    press(editor, pg.K_HOME)
    assert editor.insert_pos == (0, 0)            # pressed again: very start
    press(editor, pg.K_END)
    press(editor, pg.K_DOWN)
    assert editor.insert_pos == (1, 2)            # line 2 is shorter
    press(editor, pg.K_UP)
    assert editor.insert_pos == (0, 15)           # Up remembers the column
    press(editor, pg.K_LEFT, CTRL)
    assert editor.insert_pos == (0, 10)           # start of "world"
    press(editor, pg.K_LEFT, CTRL)
    assert editor.insert_pos == (0, 4)
    press(editor, pg.K_RIGHT, CTRL)
    assert editor.insert_pos == (0, 10)
    press(editor, pg.K_END, CTRL)
    assert editor.insert_pos == (1, 2)
    press(editor, pg.K_HOME, CTRL)
    assert editor.insert_pos == (0, 0)


def test_shift_selects_and_typing_replaces():
    editor = new_editor("hello world")
    press(editor, pg.K_RIGHT, CTRL | SHIFT)
    assert editor.get_selection() == "hello "
    type_text(editor, "X")
    assert editor.get() == "Xworld"
    press(editor, pg.K_END, SHIFT)
    press(editor, pg.K_BACKSPACE)
    assert editor.get() == "X"


def test_cut_copy_paste():
    editor = new_editor("one\ntwo")
    press(editor, pg.K_a, CTRL)
    press(editor, pg.K_c, CTRL)
    assert gui.clipboard_get() == "one\ntwo"
    press(editor, pg.K_END, CTRL)
    press(editor, pg.K_RETURN)
    press(editor, pg.K_v, CTRL)
    assert editor.get() == "one\ntwo\none\ntwo"
    editor.anchor, editor.insert_pos = (0, 0), (1, 0)
    press(editor, pg.K_x, CTRL)
    assert editor.get() == "two\none\ntwo" and gui.clipboard_get() == "one\n"


def test_paste_with_tabs_and_windows_newlines():
    editor = new_editor()
    gui.clipboard_set("if x:\r\n\ty = 1")
    press(editor, pg.K_v, CTRL)
    assert editor.get() == "if x:\n    y = 1"


def test_delete_and_join_lines():
    editor = new_editor("ab\ncd")
    editor.insert_pos = (0, 2)
    press(editor, pg.K_DELETE)
    assert editor.get() == "abcd"
    press(editor, pg.K_BACKSPACE)
    assert editor.get() == "acd"
    editor.insert_pos = (0, 0)
    press(editor, pg.K_BACKSPACE)                 # nothing before the start
    assert editor.get() == "acd"


def test_undo_groups_words():
    editor = new_editor()
    type_text(editor, "hello world")
    press(editor, pg.K_z, CTRL)
    assert editor.get() == "hello ", repr(editor.get())
    press(editor, pg.K_z, CTRL)
    assert editor.get() == "hello"
    press(editor, pg.K_z, CTRL)
    assert editor.get() == ""
    press(editor, pg.K_y, CTRL)
    assert editor.get() == "hello"
    press(editor, pg.K_z, CTRL | SHIFT)          # Ctrl+Shift+Z also redoes
    assert editor.get() == "hello "
    editor.edit_undo()                            # tkinter names work too
    assert editor.get() == "hello"


def test_undo_after_set_text_starts_fresh():
    editor = new_editor("old")
    editor.set_text("opened file")
    editor.undo()
    assert editor.get() == "opened file"


def test_undo_off():
    editor = new_editor(undo=False)
    type_text(editor, "abc")
    editor.undo()
    assert editor.get() == "abc"


def test_on_change_and_edit_modified():
    changes = []
    editor = new_editor("start", on_change=lambda: changes.append(1))
    assert not editor.edit_modified() and changes == []
    type_text(editor, "x")
    assert editor.edit_modified() and len(changes) == 1
    editor.edit_modified(False)                   # e.g. after saving
    assert not editor.edit_modified()


def test_read_only():
    editor = new_editor("fixed", state="disabled")
    type_text(editor, "x")
    press(editor, pg.K_BACKSPACE)
    press(editor, pg.K_v, CTRL)
    assert editor.get() == "fixed"
    editor.draw(screen)


def test_goto_and_mark_line():
    editor = new_editor("\n".join(f"line {i}" for i in range(1, 201)))
    editor.goto_line(150)
    assert editor.cursor_position() == (150, 1)
    assert editor.scroll_y <= 149 < editor.scroll_y + editor._visible_rows()
    editor.mark_line(150)
    editor.draw(screen)
    assert 149 in editor.marks
    editor.clear_marks()
    assert not editor.marks


def test_find_next_previous_and_wrap():
    editor = new_editor("cat dog\nCat cat")
    assert editor.find("cat")
    assert editor.insert_pos == (0, 3) and editor.get_selection() == "cat"
    editor.find("cat")
    assert editor.anchor == (1, 0)                # not case sensitive by default
    editor.find("cat")
    editor.find("cat")
    assert editor.anchor == (0, 0)                # wrapped round to the start
    editor.find("cat", backwards=True)
    assert editor.anchor == (1, 4)
    assert editor.find("cat", match_case=True)
    assert not editor.find("bird")


def test_find_bar_keys():
    editor = new_editor("apple banana apple")
    press(editor, pg.K_f, CTRL)
    assert editor._find.is_open
    type_text(editor, "apple")                    # typing goes into the Find box
    assert editor.get() == "apple banana apple"
    assert editor.get_selection() == "apple" and editor.anchor == (0, 0)
    assert editor._find.count_text() == "1 of 2"
    press(editor, pg.K_RETURN)
    assert editor.anchor == (0, 13)
    press(editor, pg.K_RETURN, SHIFT)
    assert editor.anchor == (0, 0)
    editor.draw(screen)
    press(editor, pg.K_ESCAPE)
    assert not editor._find.is_open


def test_replace_and_replace_all():
    editor = new_editor("x = 1\ny = x + x")
    press(editor, pg.K_h, CTRL)
    type_text(editor, "x")
    press(editor, pg.K_TAB)                       # to the Replace box
    type_text(editor, "total")
    editor.draw(screen)
    press(editor, pg.K_RETURN)                    # replace this one, find the next
    assert editor.get() == "total = 1\ny = x + x"
    count = editor.replace_all("x", "n")
    assert count == 2 and editor.get() == "total = 1\ny = n + n"
    editor.undo()                                 # Replace all is one undo step
    assert editor.get() == "total = 1\ny = x + x"


def test_matching_brackets():
    editor = new_editor("print((1 + 2) * 3)\ns = '(' # (\nx = [1,\n     2]")
    editor.insert_pos = (0, 5)                    # just before the first "("
    assert editor._brackets_at_cursor() == [(0, 5), (0, 17)]
    editor.insert_pos = (0, 13)                   # just after the inner ")"
    assert editor._brackets_at_cursor() == [(0, 12), (0, 6)]
    editor.insert_pos = (3, 7)                    # brackets over two lines
    assert editor._brackets_at_cursor() == [(3, 6), (2, 4)]
    partners, unmatched = editor._bracket_info()
    assert not unmatched, "brackets in strings and comments are ignored"
    editor.set_text("print(1))\nx = [")
    assert editor._bracket_info()[1] == {(0, 8), (1, 4)}
    editor.draw(screen)


def test_triple_quoted_strings_hide_brackets():
    editor = new_editor('"""\n(\n"""\nf(1)')
    partners, unmatched = editor._bracket_info()
    assert not unmatched and (3, 1) in partners


def test_mouse_click_and_double_click():
    editor = new_editor("hello world")
    area = editor._text_rect()
    char_w = editor._char_size()[0]
    pos = (area.x + 7 * char_w + 1, area.y + 2)
    editor.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))
    editor.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=pos))
    assert editor.insert_pos == (0, 7)
    editor.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))
    editor.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=pos))
    assert editor.get_selection() == "world"


def test_scrolling_and_long_lines():
    editor = new_editor("\n".join("x" * 300 for _ in range(500)))
    editor.handle_event(pg.event.Event(pg.MOUSEWHEEL, x=0, y=-5, flipped=False))
    editor.insert_pos = (0, 299)
    editor.see(editor.insert_pos)
    assert editor.scroll_x > 0
    editor.draw(screen)


def test_big_file_draws_fast():
    code = "\n".join(f"def function_{i}(a, b):\n    return (a + b) * {i}" for i in range(1000))
    editor = new_editor(code)
    start = time.perf_counter()
    for frame in range(60):
        editor.insert_pos = (frame * 30, 0)
        editor.see(editor.insert_pos)
        editor.draw(screen)
    per_frame = (time.perf_counter() - start) / 60
    assert per_frame < 0.03, f"{per_frame * 1000:.1f} ms a frame on 2,000 lines"
    start = time.perf_counter()
    type_text(editor, "x")
    editor.draw(screen)                           # typing re-checks brackets
    assert time.perf_counter() - start < 0.2


def test_focus_group_gives_keys_to_the_editor():
    editor = new_editor("ab")
    other = gui.Button(700, 10, 100, 40, "OK")
    focus = FocusGroup(editor, other, keys="tab", active=True)
    editor.focus_set()
    editor.insert_pos = (0, 2)
    event = pg.event.Event(pg.KEYDOWN, key=pg.K_LEFT, mod=0, unicode="")
    assert focus.handle_event(event)
    assert editor.insert_pos == (0, 1), "arrow keys must move in the code"
    focus.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_TAB, mod=0, unicode=""))
    assert editor.get() == "a   b", "Tab indents while typing in a CodeEditor"


def test_every_theme_zoom_and_frame():
    for theme in Style().theme_names():
        Style().theme_use(theme)
        editor = new_editor("def f():\n    return [1, 2]")
        editor.mark_line(1)
        editor._find.open(replace=True)
        for size in (12, 20, 36):
            editor.config(font_size=size)
            editor.draw(screen)
        for option in ("fg", "bg", "line_number_fg", "line_number_bg", "current_line_bg",
                       "error_line_bg", "match_bg", "bracket_color", "select_bg",
                       "keyword_fg", "builtin_fg", "string_fg", "comment_fg",
                       "number_fg", "definition_fg", "constant_fg"):
            assert editor.cget(option) is not None, (theme, option)
    Style().reset()
    frame = gui.Frame(20, 20, 700, 500)
    editor = CodeEditor(frame, width=500, height=300, text="x = 1")
    editor.grid(row=0, column=0)
    frame.draw(screen)


def kinds_on(editor, line):
    """The coloured words on a line, e.g. [("def", "keyword"), ...]."""
    text = editor._lines[line]
    return [(text[a:b], kind) for a, b, kind in sorted(editor._colours.get(line, []))]


def test_syntax_colours():
    editor = new_editor(
        "def area(w, h=2):\n"
        "    # work it out\n"
        "    return w * h\n"
        "print(area(3), True, 'done')\n"
        "x = \"\"\"two\n"
        "lines\"\"\"")
    editor._update_colours(now=True)
    assert kinds_on(editor, 0) == [("def", "keyword"), ("area", "definition"), ("2", "number")]
    assert kinds_on(editor, 1) == [("# work it out", "comment")]
    assert kinds_on(editor, 2) == [("return", "keyword")]
    assert kinds_on(editor, 3) == [("print", "builtin"), ("3", "number"),
                                   ("True", "constant"), ("'done'", "string")]
    assert kinds_on(editor, 4)[-1] == ('"""two', "string")      # a string over two lines
    assert kinds_on(editor, 5) == [('lines"""', "string")]
    editor.draw(screen)


def test_half_typed_code_still_colours():
    editor = new_editor('name = "unclosed\nprint(len(x)\nif x:\n    pass')
    editor._update_colours(now=True)                 # must not crash
    assert ("print", "builtin") in kinds_on(editor, 1)
    assert ("if", "keyword") in kinds_on(editor, 2)
    editor.draw(screen)


def test_colouring_waits_for_a_pause_in_typing():
    editor = new_editor("x = 1")
    editor._update_colours(now=True)
    type_text(editor, "\nprint(x)")
    editor.draw(screen)                              # straight after typing: not yet
    assert editor._colours_version != editor._version
    editor._last_change_time -= 1000                 # pretend the player paused
    editor.draw(screen)
    assert ("print", "builtin") in kinds_on(editor, 1)


def test_syntax_off():
    editor = new_editor("def f(): pass", syntax=None)
    editor.draw(screen)
    assert editor._colours == {}


def test_colouring_a_big_file_is_quick():
    code = "\n".join(f"def f{i}(a):\n    return 'x' + str(a)  # note" for i in range(1000))
    start = time.perf_counter()
    gui._python_colours(code.split("\n"))
    assert time.perf_counter() - start < 1.0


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
