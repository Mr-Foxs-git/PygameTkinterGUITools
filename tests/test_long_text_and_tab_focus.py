"""
Automatic checks for long text and Tab forms:
"..." for long text (Combobox and Table), the Combobox list width,
Table max_width / autofit / resizable_columns / cell_tooltips,
and FocusGroup keys="tab" with TextBoxes (Tab out, typing starts,
click moves the focus). Also checks the old defaults still work like v1.0.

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

# A pretend clock, so tooltips and double-clicks can be checked without waiting
clock_now = [100000]
pg.time.get_ticks = lambda: clock_now[0]


def wait(ms):
    clock_now[0] += ms


def check(name, condition):
    results.append(bool(condition))
    print(("PASS  " if condition else "FAIL  ") + name)


def key(k, unicode="", mod=0):
    return pg.event.Event(pg.KEYDOWN, key=k, mod=mod, unicode=unicode)


def click(pos, button=1):
    return pg.event.Event(pg.MOUSEBUTTONDOWN, pos=pos, button=button)


def release(pos, button=1):
    return pg.event.Event(pg.MOUSEBUTTONUP, pos=pos, button=button)


def motion(pos):
    return pg.event.Event(pg.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(1, 0, 0))


font = g.get_font(None, 24)
LONG = "A very very long piece of text that will never fit in a small box"

# ---- _fit_text ----
check("_fit_text leaves short text alone", g._fit_text(font, "Hi", 200) == "Hi")
cut = g._fit_text(font, LONG, 120)
check("_fit_text cuts long text and adds ...", cut.endswith("...") and font.size(cut)[0] <= 120)
check("_fit_text gives the same answer again (cached)", g._fit_text(font, LONG, 120) == cut)
check("_fit_text with no room gives nothing", g._fit_text(font, LONG, 2) == "")

# ---- Combobox: the chosen value stays inside the box ----
box = g.Combobox(10, 10, 150, values=["Short", LONG])
box.set(LONG)
screen.fill((0, 0, 0))
pg.draw.rect(screen, (0, 255, 0), (160, 0, 100, 60))     # something beside the box
box.draw(screen)
check("long Combobox value doesn't spill past the box",
      screen.get_at((170, box.get_rect().centery))[:3] == (0, 255, 0))

# ---- Combobox: the open list widens to fit (and stays in the window) ----
r = box.get_rect()
box._open()
check("list_width='fit' (default): list fits the longest choice",
      box._list_rect(r).width >= font.size(LONG)[0] + 16 or box._list_rect(r).width == 800)
check("the list stays inside the window", box._list_rect(r).right <= 800)
short = g.Combobox(10, 10, 150, values=["a", "b"])
check("short choices: list is the box's width, like v1.0",
      short._list_rect(short.get_rect()).width == 150)
same = g.Combobox(10, 10, 150, values=["Short", LONG], list_width="box")
check("list_width='box' keeps the box's width", same._list_rect(same.get_rect()).width == 150)
fixed = g.Combobox(10, 10, 150, values=["Short", LONG], list_width=250)
check("list_width=250 gives 250 pixels", fixed._list_rect(fixed.get_rect()).width == 250)
right = g.Combobox(700, 10, 90, values=["Short", "Quite a long choice here"])
lst = right._list_rect(right.get_rect())
check("a list near the right edge moves left to stay in the window",
      lst.right <= 800 and lst.x < 700)
box.draw(screen)                      # draws the open list without crashing
open_list = box._list_rect(r)
box.handle_event(motion((open_list.right - 5, open_list.y + 5)))
check("hovering past the box, on the wider list, still highlights a choice", box.highlight == 0)
box._close()

# Editable while typing: the end of the words is shown (the cursor stays in view)
ed = g.Combobox(10, 100, 150, values=["One"], editable=True)
ed._open()
ed.typed = LONG
screen.fill((0, 0, 0))
pg.draw.rect(screen, (0, 255, 0), (160, 90, 100, 60))
ed.draw(screen)
check("editable Combobox: long typed words stay inside the box",
      screen.get_at((170, ed.get_rect().centery))[:3] == (0, 255, 0))

# ---- Table: "..." and max_width ----
table = g.Table(0, 0, columns=["Name", "Notes"], rows=4)
table.insert(["Sam", LONG * 2])
check("Table: an auto-sized column still stops at 300 pixels (like v1.0)",
      table._column_widths()[1] == 300)
table.draw(screen)
check("Table draws a cut-off cell (with ...) without crashing", True)
check("Table: the cut-off text is shown with ...",
      g._fit_text(table._font(), LONG * 2, 300 - 12).endswith("..."))
table.column("Notes", max_width=500)
check("column(max_width=500) raises the limit", table._column_widths()[1] == 500)
table.column("Notes", max_width="fit")
check('column(max_width="fit") fits the whole value',
      table._column_widths()[1] == table._content_width("Notes"))
wide = g.Table(0, 0, columns=["Name", "Notes"], max_width="fit")
wide.insert(["Sam", LONG])
check('Table(max_width="fit") fits every column', wide._column_widths()[1] > 300)
wide.column("Notes", max_width=100)
check("a column's own max_width wins over the table's", wide._column_widths()[1] == 100)
check("column widths are remembered between frames",
      wide._column_widths() == wide._column_widths())
wide.set(1, "Notes", "x")
wide.column("Notes", max_width="fit")
check("changing a cell measures the column again", wide._column_widths()[1] < 200)

fit = g.Table(0, 0, columns=["Name", "Notes"])
fit.insert(["Sam", LONG * 2])
fit.autofit()
check("autofit() makes the column fit its contents (no 300 limit)",
      fit._column_widths()[1] > 300)
fit.autofit("Name")
check("autofit('Name') fits one column", fit.settings["Name"]["width"] == fit._content_width("Name"))

# ---- Table: resizable_columns ----
rt = g.Table(0, 0, columns=["Name", "Score"], resizable_columns=True)
rt.insert(["Sam", 10])
rt.draw(screen)
r, widths, xs = rt._table_layout()
edge = (xs[0] + widths[0], r.y + 2 + rt._row_height() // 2)
check("resizable: the resize pointer shows over a column edge",
      rt._cursor_at(edge, (0, 0)) == "resize_lr")
rt.handle_event(click(edge))
rt.handle_event(motion((edge[0] + 40, edge[1])))
rt.handle_event(release((edge[0] + 40, edge[1])))
check("dragging a column edge makes the column wider", rt._column_widths()[0] == widths[0] + 40)
wait(1000)
rt.handle_event(click((edge[0] + 40, edge[1])))
rt.handle_event(release((edge[0] + 40, edge[1])))
wait(100)
rt.handle_event(click((edge[0] + 40, edge[1])))
check("double-clicking a column edge fits the column",
      rt.settings["Name"]["width"] == rt._content_width("Name"))
heading_mid = (xs[1] + widths[1] // 2 + 40, edge[1])
plain = g.Table(0, 0, columns=["Name", "Score"])
plain.insert(["Sam", 10])
plain.draw(screen)
pr, pw, px = plain._table_layout()
plain.handle_event(click((px[0] + pw[0], edge[1])))
check("without resizable_columns a heading-edge click still sorts (like v1.0)",
      plain.sorted_by is not None)

# ---- Table: cell_tooltips ----
tt = g.Table(0, 0, columns=["Notes"], width=150, cell_tooltips=True)
tt.insert([LONG])
r, widths, xs = tt._table_layout()
cell_pos = (xs[0] + 10, r.y + 2 + tt._row_height() + 5)
pg.mouse.get_pos = lambda: cell_pos
tt.draw(screen)
check("cell_tooltips: a cut-off cell under the mouse is noticed",
      tt._tip is not None and tt._tip[1] == LONG)
wait(600)
screen.fill((0, 0, 0))
tt.draw(screen)
tip_y = tt._tip[0].bottom + 5
check("cell_tooltips: the tip box is drawn after a short wait",
      screen.get_at((tt._tip[0].x + 2, tip_y))[:3] == (20, 20, 30))
no_tips = g.Table(0, 0, columns=["Notes"], width=150)
no_tips.insert([LONG])
no_tips.draw(screen)
check("no tooltips unless cell_tooltips=True (like v1.0)", no_tips._tip is None)

# ---- FocusGroup keys="tab" with TextBoxes (a login form) ----
name = g.TextBox(20, 300, max_chars=12, label="Name:")
password = g.TextBox(20, 360, max_chars=12, label="Password:", show="*")
login = g.Button(20, 420, 100, 40, "Log in")
for widget in (name, password, login):
    widget.draw(screen)
form = g.FocusGroup(name, password, login, keys="tab", active=True)
check("tab mode: the first TextBox starts typing when it gets the focus", name.typing)
form.handle_event(key(pg.K_a, "a"))
check("tab mode: letters go into the TextBox", name.get() == "a")
form.handle_event(key(pg.K_TAB))
check("Tab moves out of a TextBox that is being typed in",
      form.focused_widget() is password and not name.typing)
check("Tab onto a TextBox starts typing in it", password.typing)
form.handle_event(key(pg.K_TAB, mod=pg.KMOD_SHIFT))
check("Shift+Tab moves back", form.focused_widget() is name and name.typing
      and not password.typing)
form.handle_event(click(password.box_rect.move(password.get_rect().topleft).center))
password.handle_event(click(password.box_rect.move(password.get_rect().topleft).center))
check("clicking a widget moves the focus to it",
      form.focused_widget() is password and password.typing and not name.typing)
login.handle_event(click(login.get_rect().center))
form.handle_event(click(login.get_rect().center))
check("click order doesn't matter (widget first, then FocusGroup)",
      form.focused_widget() is login and not password.typing)

# Arrows mode is unchanged: a typing TextBox gets every key
box1 = g.TextBox(20, 300, max_chars=12)
box2 = g.TextBox(20, 360, max_chars=12)
arrows = g.FocusGroup(box1, box2, active=True)
check("arrows mode: moving onto a TextBox doesn't start typing", not box1.typing)
arrows.handle_event(key(pg.K_RETURN))
arrows.handle_event(key(pg.K_DOWN))
check("arrows mode: a typing TextBox keeps the arrow keys", arrows.focused_widget() is box1)
wasd = g.FocusGroup(g.TextBox(0, 0), g.TextBox(0, 60), keys="wasd", active=True)
wasd.widgets[0].typing = True
wasd.handle_event(key(pg.K_s, "s"))
check("wasd mode: S is typed, not used to move", wasd.widgets[0].get() == "s")

print()
print("ALL TESTS PASS" if all(results) else f"{results.count(False)} TEST(S) FAILED")
pg.quit()
