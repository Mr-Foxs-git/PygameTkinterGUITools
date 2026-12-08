"""
Makes the pictures for the student guide.

Run this file in Visual Studio (right-click > Start without Debugging).
No window opens. The pictures are saved in docs/pictures/.
Run it again whenever the library changes, so the guide stays up to date.
"""
import os
import sys
import random
import traceback

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

import pygame as pg
pg.init()
pg.display.set_mode((1000, 800))
import PygameTkinterGUITools as g
# The dummy screen is small (1024 x 768): without this, 1280 x 720 starters
# would be shown smaller to fit it. "pixel" keeps every game its own size.
g.Fullscreen.style = "pixel"

ASSETS = os.path.join(HERE, "..", "examples", "assets")
OUT = os.path.join(HERE, "pictures")
os.makedirs(OUT, exist_ok=True)
GAME_BG = (30, 30, 40)
random.seed(4)
made, failed = [], []

# Pretend the mouse is far away, so nothing looks "hovered" unless we say so
mouse_pos = [(-100, -100)]
pg.mouse.get_pos = lambda: mouse_pos[0]


def asset(name):
    return os.path.join(ASSETS, name)


def text(surface, words, x, y, size=22, colour=(255, 255, 255), center=False, bold=False):
    font = pg.font.SysFont("arial", size, bold=bold)
    picture = font.render(words, True, colour)
    rect = picture.get_rect(center=(x, y)) if center else picture.get_rect(topleft=(x, y))
    surface.blit(picture, rect)
    return rect


def arrow(surface, start, end, colour=(255, 200, 0), width=3):
    start, end = pg.Vector2(start), pg.Vector2(end)
    pg.draw.line(surface, colour, start, end, width)
    d = (end - start).normalize() * 12
    side = pg.Vector2(-d.y, d.x) * 0.6
    pg.draw.polygon(surface, colour, [end, end - d + side, end - d - side])


def shot(name, width, height, bg=GAME_BG):
    """Decorator: run the drawing function on a fresh surface and save it."""
    def wrap(draw):
        try:
            g.Style().reset()
            g.Debug.on = False
            g.Path.show_all = True
            g.Particles.clear()
            g.Menu.close_all()
            mouse_pos[0] = (-100, -100)
            surface = pg.Surface((width, height))
            surface.fill(bg)
            draw(surface)
            pg.image.save(surface, os.path.join(OUT, name + ".png"))
            made.append(name)
        except Exception:
            failed.append(name)
            print("FAILED:", name)
            traceback.print_exc()
        return draw
    return wrap


# ======================================================================
# Diagrams
# ======================================================================
@shot("diagram_game_loop", 900, 420, bg=(255, 255, 255))
def _(s):
    boxes = [("init_pygame()", "Make the window and\nall your objects", (90, 170, 90), (40, 40)),
             ("handle_inputs()", "Keys, mouse, clicks\nobj.handle_event(event)", (70, 130, 220), (40, 230)),
             ("update(tick)", "Move and animate\nobj.update(tick)", (230, 140, 40), (340, 230)),
             ("draw_game()", "Draw everything\nobj.draw(screen)", (150, 90, 200), (640, 230))]
    for title, words, colour, (x, y) in boxes:
        r = pg.Rect(x, y, 230, 140)
        pg.draw.rect(s, colour, r, border_radius=14)
        text(s, title, r.centerx, r.y + 30, 26, center=True, bold=True)
        for i, line in enumerate(words.split("\n")):
            text(s, line, r.centerx, r.y + 72 + i * 26, 19, center=True)
    text(s, "once, at the start", 290, 95, 20, (60, 60, 60))
    arrow(s, (155, 180), (155, 225), (90, 90, 90))
    arrow(s, (270, 300), (335, 300), (90, 90, 90))
    arrow(s, (570, 300), (635, 300), (90, 90, 90))
    pg.draw.lines(s, (90, 90, 90), False, [(755, 370), (755, 400), (155, 400), (155, 375)], 3)
    arrow(s, (155, 400), (155, 374), (90, 90, 90))
    text(s, "repeat about 60 times a second (while True:)", 450, 383, 20, (60, 60, 60), center=True)


@shot("diagram_pressed_held", 900, 330, bg=(255, 255, 255))
def _(s):
    left, frame_w = 170, 60
    frames = 11
    down, up = 2, 8
    text(s, "frame:", 20, 20, 20, (60, 60, 60))
    for f in range(frames):
        text(s, str(f + 1), left + f * frame_w + frame_w // 2, 30, 20, (60, 60, 60), center=True)
    rows = [("Key held down", lambda f: down <= f < up, (90, 90, 90)),
            ("was_pressed", lambda f: f == down, (70, 130, 220)),
            ("is_pressed", lambda f: down <= f < up, (90, 170, 90)),
            ("was_released", lambda f: f == up, (230, 140, 40))]
    for i, (name, on, colour) in enumerate(rows):
        y = 70 + i * 62
        text(s, name, 20, y + 12, 22, (30, 30, 30), bold=True)
        for f in range(frames):
            r = pg.Rect(left + f * frame_w + 3, y, frame_w - 6, 40)
            pg.draw.rect(s, colour if on(f) else (225, 225, 225), r, border_radius=6)
            if on(f) and i > 0:
                text(s, "True", r.centerx, r.centery, 16, center=True)
    text(s, "was_pressed = ONE frame (jump, shoot once, play a sound)      "
            "is_pressed = EVERY frame (walking)", 20, 305, 17, (60, 60, 60))


@shot("diagram_sprite_sheet", 760, 450, bg=(255, 255, 255))
def _(s):
    sheet = pg.image.load(asset("player_sheet.png")).convert_alpha()
    big = pg.transform.scale(sheet, (sheet.get_width() * 4, sheet.get_height() * 4))
    x0, y0 = 140, 40
    s.fill((60, 60, 70), (x0, y0, big.get_width(), big.get_height()))
    s.blit(big, (x0, y0))
    for c in range(5):
        pg.draw.line(s, (255, 200, 0), (x0 + c * 128, y0), (x0 + c * 128, y0 + 384 - 1), 2)
    for r in range(4):
        pg.draw.line(s, (255, 200, 0), (x0, y0 + r * 128 - (1 if r == 3 else 0)),
                     (x0 + 512, y0 + r * 128 - (1 if r == 3 else 0)), 2)
    for c in range(4):
        text(s, f"col {c}", x0 + c * 128 + 64, y0 - 22, 18, (30, 30, 30), center=True)
    names = ["row 0  idle", "row 1  walk", "row 2  jump"]
    for r in range(3):
        text(s, names[r].split("  ")[0], 20, y0 + r * 128 + 45, 20, (30, 30, 30), bold=True)
        text(s, names[r].split("  ")[1], 20, y0 + r * 128 + 70, 18, (90, 90, 90))
    text(s, "(1, 2) = row 1, col 2", x0 + 2 * 128 + 6, y0 + 128 + 4, 15, (255, 255, 255))


def fake_tiled(s, title):
    """A simplified Tiled window to draw steps on."""
    s.fill((235, 235, 240))
    pg.draw.rect(s, (60, 63, 70), (0, 0, s.get_width(), 34))
    text(s, title, 12, 6, 20, (255, 255, 255), bold=True)
    tools = ["Select", "Rectangle (R)", "Point (I)", "Polygon (P)", "Polyline (L)"]
    x = 10
    rects = {}
    for t in tools:
        w = text(s, t, -500, -500, 16).width + 20
        r = pg.Rect(x, 42, w, 30)
        pg.draw.rect(s, (255, 255, 255), r, border_radius=4)
        pg.draw.rect(s, (160, 160, 170), r, 1, border_radius=4)
        text(s, t, r.centerx, r.centery, 16, (40, 40, 40), center=True)
        rects[t] = r
        x += w + 6
    mapr = pg.Rect(10, 82, 560, 330)
    pg.draw.rect(s, (110, 170, 90), mapr)
    for gx in range(mapr.x, mapr.right, 32):
        pg.draw.line(s, (95, 150, 80), (gx, mapr.y), (gx, mapr.bottom))
    for gy in range(mapr.y, mapr.bottom, 32):
        pg.draw.line(s, (95, 150, 80), (mapr.x, gy), (mapr.right, gy))
    panel = pg.Rect(585, 42, s.get_width() - 595, 370)
    pg.draw.rect(s, (255, 255, 255), panel)
    pg.draw.rect(s, (160, 160, 170), panel, 1)
    text(s, "Properties", panel.x + 10, panel.y + 8, 18, (40, 40, 40), bold=True)
    return rects, mapr, panel


def prop_row(s, panel, n, name, value, highlight=False):
    y = panel.y + 40 + n * 30
    r = pg.Rect(panel.x + 6, y, panel.width - 12, 26)
    pg.draw.rect(s, (255, 240, 170) if highlight else (245, 245, 248), r)
    text(s, name, r.x + 6, r.y + 4, 16, (60, 60, 60))
    text(s, value, r.x + 120, r.y + 4, 16, (0, 0, 0), bold=highlight)
    return r


def step_badge(s, n, pos):
    pg.draw.circle(s, (220, 50, 50), pos, 15)
    text(s, str(n), pos[0], pos[1], 18, center=True, bold=True)


@shot("tiled_draw_path", 900, 460)
def _(s):
    rects, mapr, panel = fake_tiled(s, "Tiled - drawing a path")
    pg.draw.rect(s, (255, 220, 120), rects["Polyline (L)"], 3, border_radius=4)
    step_badge(s, 1, (rects["Polyline (L)"].right + 14, rects["Polyline (L)"].centery))
    pts = [(80, 360), (230, 160), (400, 200), (520, 330)]
    pg.draw.lines(s, (250, 250, 250), False, pts, 3)
    for i, p in enumerate(pts):
        pg.draw.circle(s, (255, 255, 255), p, 7)
        pg.draw.circle(s, (40, 40, 40), p, 7, 2)
        label = "double-click" if i == len(pts) - 1 else "click"
        text(s, label, p[0] + 10, p[1] - 26, 16, (20, 20, 20), bold=True)
    step_badge(s, 2, (60, 335))
    prop_row(s, panel, 0, "Name", "guard_route", True)
    prop_row(s, panel, 1, "Class", "")
    prop_row(s, panel, 2, "mode", "ping_pong")
    text(s, "(optional custom property)", panel.x + 10, panel.y + 136, 14, (110, 110, 110))
    step_badge(s, 3, (panel.x - 18, panel.y + 52))
    text(s, "1 Choose Polyline (L) - or Polygon (P) for a loop   2 Click each point, "
            "double-click the last   3 Type its Name", 10, 428, 16, (40, 40, 40))


@shot("tiled_object_class", 900, 460)
def _(s):
    rects, mapr, panel = fake_tiled(s, "Tiled - walls, platforms and ladders")
    pg.draw.rect(s, (255, 220, 120), rects["Rectangle (R)"], 3, border_radius=4)
    step_badge(s, 1, (rects["Rectangle (R)"].right + 14, rects["Rectangle (R)"].centery))
    wall = pg.Rect(60, 330, 460, 50)
    shade = pg.Surface(wall.size, pg.SRCALPHA)
    shade.fill((80, 140, 255, 110))
    s.blit(shade, wall)
    pg.draw.rect(s, (40, 90, 220), wall, 2)
    text(s, "drag a box over the wall", wall.x + 10, wall.y - 26, 16, (20, 20, 20), bold=True)
    step_badge(s, 2, (wall.x - 2, wall.y + 10))
    prop_row(s, panel, 0, "Name", "")
    prop_row(s, panel, 1, "Class", "collision", True)
    step_badge(s, 3, (panel.x - 18, panel.y + 82))
    text(s, "Other Classes: platform  ladder  trigger  enemy", panel.x + 10, panel.y + 120, 14,
         (80, 80, 80))
    text(s, "1 Choose Rectangle (R)   2 Drag a box over the wall   3 Type its Class",
         10, 428, 16, (40, 40, 40))


@shot("tiled_custom_property", 900, 460)
def _(s):
    rects, mapr, panel = fake_tiled(s, "Tiled - linking an enemy to a path")
    pts = [(120, 300), (300, 150), (480, 300)]
    pg.draw.lines(s, (250, 250, 250), False, pts, 3)
    text(s, "guard_route", 280, 120, 16, (20, 20, 20), bold=True)
    enemy = pg.Rect(105, 285, 32, 32)
    pg.draw.rect(s, (230, 80, 80), enemy)
    pg.draw.rect(s, (40, 40, 40), enemy, 2)
    step_badge(s, 1, (enemy.x - 14, enemy.y - 10))
    prop_row(s, panel, 0, "Name", "guard")
    prop_row(s, panel, 1, "Class", "enemy", True)
    text(s, "Custom Properties  ( + button )", panel.x + 10, panel.y + 112, 15, (40, 40, 40), bold=True)
    prop_row(s, panel, 3, "ai", "path", True)
    prop_row(s, panel, 4, "path", "guard_route", True)
    step_badge(s, 2, (panel.x - 18, panel.y + 172))
    text(s, "1 Make the enemy (a Rectangle)   2 Add custom properties with the + button. "
            "In Python: info[\"properties\"][\"path\"]", 10, 428, 16, (40, 40, 40))


# ======================================================================
# Widgets
# ======================================================================
@shot("label", 520, 150)
def _(s):
    g.Label(20, 20, "Score: 0").draw(s)
    g.Label(20, 55, "Big yellow title", fg=(255, 220, 0), font_size=44).draw(s)
    g.Label(20, 105, "With a background", fg=(0, 0, 0), bg=(200, 200, 200)).draw(s)


@shot("button", 560, 110)
def _(s):
    g.Button(20, 25, 150, 55, "Play").draw(s)
    g.Button(195, 25, 160, 55, "Rounded", bg=(250, 200, 60), hover_bg=(255, 230, 120),
             border_radius=15, border_color=(0, 0, 0), border_width=3, shadow=True).draw(s)
    g.Button(385, 25, 150, 55, "Quit", bg=(220, 70, 70), fg=(255, 255, 255)).draw(s)


@shot("button_hover", 400, 110)
def _(s):
    b1 = g.Button(20, 25, 160, 55, "Normal")
    b2 = g.Button(215, 25, 160, 55, "Hovered")
    b1.draw(s)
    mouse_pos[0] = (295, 50)
    b2.draw(s)
    pg.draw.polygon(s, (255, 255, 255), [(300, 55), (300, 80), (306, 74), (312, 86), (316, 84),
                                         (310, 72), (318, 72)])


@shot("textbox", 520, 160)
def _(s):
    box = g.TextBox(20, 25, max_chars=12, label="Name:", text="Sam")
    box.typing = True
    box.draw(s)
    g.TextBox(20, 85, max_chars=6, label="Age (label on top)", label_position="top",
              text="14").draw(s)


@shot("check_radio", 480, 230)
def _(s):
    music = g.BooleanVar(True)
    level = g.StringVar("Normal")
    g.Checkbutton(20, 20, "Music", variable=music).draw(s)
    g.Checkbutton(20, 55, "Show FPS", variable=g.BooleanVar(False)).draw(s)
    g.Label(240, 20, "Difficulty").draw(s)
    for i, name in enumerate(["Easy", "Normal", "Hard"]):
        g.Radiobutton(240, 55 + i * 35, name, variable=level, value=name).draw(s)


@shot("scale_spinbox", 560, 190)
def _(s):
    g.Scale(20, 20, from_=0, to=100, length=300, variable=g.IntVar(65), label="Volume").draw(s)
    g.Spinbox(20, 110, from_=1, to=4, variable=g.IntVar(2)).draw(s)
    g.Spinbox(140, 110, values=["Red", "Green", "Blue"]).draw(s)
    g.Scale(400, 20, from_=1, to=10, length=140, orient="vertical",
            variable=g.IntVar(4), label="Speed").draw(s)


@shot("listbox_combobox", 560, 260)
def _(s):
    lb = g.Listbox(20, 20, 200, rows=6, items=[f"Level {n}" for n in range(1, 10)])
    lb.selection_set(2)
    lb.draw(s)
    cb = g.Combobox(260, 20, 220, values=["Knight", "Wizard", "Archer", "Rogue"])
    cb.is_open = True
    cb.highlight = 1
    cb.draw(s)


@shot("message", 520, 180)
def _(s):
    g.Message(20, 20, "Welcome, traveller! A Message wraps long text onto new lines by "
              "itself - great for dialogue and instructions.", width=470, bg=(20, 20, 60),
              padding=14, font_size=26).draw(s)


@shot("progressbar", 560, 200)
def _(s):
    g.Label(20, 15, "Health").draw(s)
    g.Progressbar(20, 40, 300, thickness=26, value=70, bar_color=(80, 200, 120),
                  show_text=True, border_radius=6).draw(s)
    g.Progressbar(20, 85, 300, thickness=26, value=25, bar_color=(230, 60, 60),
                  border_radius=6).draw(s)
    g.Progressbar(20, 130, 270, thickness=48, maximum=5, value=3,
                  bar_image=asset("hearts_full.png"), trough_image=asset("hearts_empty.png")).draw(s)
    g.Label(400, 15, "Energy").draw(s)
    g.Progressbar(420, 45, 140, thickness=24, orient="vertical", value=60,
                  bar_color=(250, 200, 60)).draw(s)


@shot("frame", 420, 320)
def _(s):
    menu = g.Frame(20, 20, 300, 270, bg=(50, 50, 80), border_color=(200, 200, 255))
    menu.add(g.Label(140, 20, "Main Menu", font_size=40, center=True),
             g.Button(40, 60, 200, 50, "Start"),
             g.Button(40, 125, 200, 50, "Options"),
             g.Button(40, 190, 200, 50, "Quit"))
    menu.draw(s)


@shot("labelframe_notebook", 760, 300)
def _(s):
    lf = g.LabelFrame(20, 20, 220, 170, "Difficulty")
    level = g.StringVar("Normal")
    for i, n in enumerate(["Easy", "Normal", "Hard"]):
        lf.add(g.Radiobutton(0, i * 35, n, variable=level, value=n))
    lf.draw(s)
    nb = g.Notebook(280, 20, 450, 250)
    sound = nb.new_tab("Sound")
    sound.add(g.Scale(10, 10, length=380, variable=g.IntVar(70), label="Volume"),
              g.Checkbutton(10, 90, "Music", variable=g.BooleanVar(True)))
    nb.new_tab("Controls")
    nb.new_tab("Player")
    nb.draw(s)


@shot("popup", 640, 420)
def _(s):
    for i in range(12):
        pg.draw.circle(s, (60 + i * 10, 120, 200), (random.randint(0, 640), random.randint(0, 420)), 30)
    pop = g.Popup(320, 210, 340, 210, "Game Over", center=True, visible=True)
    pop.add(g.Label(160, 30, "You scored 42!", fg=(0, 0, 0), font_size=36, center=True),
            g.Button(85, 80, 160, 50, "Play again"))
    pop.draw(s)


@shot("scrolledframe", 320, 330)
def _(s):
    sf = g.ScrolledFrame(20, 20, width=260, height=290)
    for n in range(1, 16):
        g.Button(sf, text=f"Level {n}", width=190, font_size=24).grid(row=n, column=0, pady=3)
    sf.draw(s)
    sf.scroll_to(y=120)
    sf.draw(s)


def build_form(root, gap=6):
    form = g.LabelFrame(root, text="Your player")
    form.grid(row=0, column=0)
    g.Label(form, text="Name:").grid(row=0, column=0, sticky="e", padx=8 + gap, pady=gap)
    g.TextBox(form, max_chars=10, text="Sam").grid(row=0, column=1, sticky="w", pady=gap)
    g.Label(form, text="Hero:").grid(row=1, column=0, sticky="e", padx=8 + gap, pady=gap)
    g.Combobox(form, width=180, values=["Knight", "Wizard"]).grid(row=1, column=1, sticky="w",
                                                                 pady=gap)
    g.Checkbutton(form, text="Show hints", variable=g.BooleanVar(True)).grid(
        row=2, column=0, columnspan=2, pady=gap)
    return form


@shot("grid_layout", 520, 260)
def _(s):
    root = g.Root(s, padding=40)
    build_form(root)
    root.draw(s)


@shot("grid_debug", 640, 360)
def _(s):
    root = g.Root(s, padding=60)
    form = build_form(root, gap=14)
    g.Label(form, text="Forgot to grid me")
    g.Debug.on = True
    root.draw(s)


@shot("menu_bar", 560, 300)
def _(s):
    root = g.Root(s)
    menubar = g.Menu(root)
    file_menu = g.Menu(menubar)
    file_menu.add_command(label="New game", accelerator="Ctrl+N")
    file_menu.add_command(label="Save", accelerator="Ctrl+S")
    file_menu.add_command(label="Export", state="disabled")
    file_menu.add_separator()
    file_menu.add_checkbutton(label="Music", variable=g.BooleanVar(True))
    file_menu.add_command(label="Quit", accelerator="Ctrl+Q")
    menubar.add_cascade(label="File", menu=file_menu)
    menubar.add_cascade(label="Edit", menu=g.Menu(menubar))
    menubar.add_cascade(label="View", menu=g.Menu(menubar))
    root.config(menu=menubar)
    menubar.bar_width = 560
    menubar._open_bar_item(0)
    menubar._chain[0]["hover"] = 1
    root.draw(s)


@shot("table", 520, 300)
def _(s):
    t = g.Table(20, 20, columns=["Item", "Type", "Damage", "Price"], rows=7, editable=["Price"])
    t.column("Damage", anchor="e")
    t.column("Price", anchor="e")
    for row in [["Iron sword", "weapon", 7, 45], ["Oak shield", "shield", 0, 30],
                ["Fire staff", "weapon", 12, 120], ["Red potion", "potion", 0, 15],
                ["Bow", "weapon", 5, 35], ["Steel helm", "armour", 0, 75]]:
        t.insert(row)
    t.sort_by("Damage", reverse=True)
    t.selection_set(t.get_children()[1])
    t.start_edit(t.get_children()[0], "Price")
    t.editing["text"] = "50"
    t.draw(s)


@shot("table_tree", 420, 300)
def _(s):
    t = g.Table(20, 20, columns=["Level", "Stars"], rows=8, tree=True)
    for w in range(1, 4):
        world = t.insert([f"World {w}", ""], open=(w == 1))
        for n in range(1, 5):
            t.insert([f"Level {w}-{n}", "*" * ((w + n) % 4)], parent=world)
    t.draw(s)


def theme_panel(s, theme):
    g.Style().theme_use(theme)
    s.fill({"light": (30, 30, 40), "dark": (20, 20, 25), "retro": (0, 0, 0),
            "high_contrast": (0, 0, 0), "classic": (192, 192, 192)}[theme])
    f = g.Frame(15, 15, 270, 260)
    f.add(g.Label(0, 0, theme.replace("_", " ").title() + " theme", font_size=30),
          g.Button(0, 40, 200, 45, "Play"),
          g.Checkbutton(0, 100, "Music", variable=g.BooleanVar(True)),
          g.Scale(0, 140, length=230, variable=g.IntVar(60)),
          g.TextBox(0, 195, max_chars=10, text="Sam"))
    f.draw(s)


for _theme in ("light", "dark", "retro", "high_contrast", "classic"):
    shot("theme_" + _theme, 300, 290)(lambda s, t=_theme: theme_panel(s, t))


@shot("tooltip", 460, 220)
def _(s):
    sword = g.DragObject(40, 40, 64, 64, image=asset("item_sword.png"), name="Iron Sword",
                         kind="weapon", stats={"damage": 7, "weight": 3})
    sword.draw(s)
    tips = g.Tooltip(delay=0)
    tips.attach(sword, lambda i: f"{i.name}\nDamage: {i.stats['damage']}\nWeight: {i.stats['weight']}")
    mouse_pos[0] = (80, 80)
    tips.update(10)
    tips.draw(s)


# ======================================================================
# Game objects
# ======================================================================
@shot("sprites", 560, 200)
def _(s):
    anim = g.Animator(asset("player_sheet.png"), from_sheet=True, tile_width=32, tile_height=32,
                      rows=3, cols=4, scale=3)
    for i, (row, col) in enumerate([(0, 0), (1, 0), (1, 2), (2, 2)]):
        frame = anim.frames[row * 4 + col]
        s.blit(frame, (20 + i * 130, 30))
        text(s, f"({row}, {col})", 68 + i * 130, 150, 18, (200, 200, 200), center=True)
    coin = g.SpriteObject(500, 60, image=asset("coin.png"), width=40, height=40)
    coin.draw(s)


def level_view(s, filename, focus, debug=False):
    level = g.TiledMap(asset(filename))
    camera = g.Camera(level.width, level.height, s.get_size(), smooth=1)
    target = g.SpriteObject(focus[0], focus[1], 28, 28, bg=(70, 160, 230))
    camera.follow(target)
    camera.update()
    world = g.World(level, camera)
    return level, camera, world


@shot("tiled_level", 640, 400)
def _(s):
    level, camera, world = level_view(s, "level1.tmx", (300, 330))
    anim = g.Animator(asset("player_sheet.png"), from_sheet=True, tile_width=32, tile_height=32,
                      rows=3, cols=4)
    player = g.SpriteObject(*level.spawn_points["player_spawn"], animator=anim)
    world.add_sprite(player)
    for info in level.custom_objects:
        if info["type"] == "coin":
            world.add_sprite(g.SpriteObject(info["x"], info["y"], image=asset("coin.png")))
    world.draw(s)


@shot("platformer", 700, 420)
def _(s):
    level, camera, world = level_view(s, "platformer.tmx", (700, 420))
    s.fill((120, 180, 230))
    anim = g.Animator(asset("player_sheet.png"), from_sheet=True, tile_width=32, tile_height=32,
                      rows=3, cols=4)
    world.add_sprite(g.SpriteObject(600, 512, animator=anim))
    slime = g.Animator(asset("slime_sheet.png"), from_sheet=True, tile_width=32, tile_height=32,
                       rows=1, cols=2)
    world.add_sprite(g.SpriteObject(17 * 32, 16 * 32, animator=slime))
    world.draw(s)


@shot("platformer_debug", 700, 420)
def _(s):
    level, camera, world = level_view(s, "platformer.tmx", (900, 330))
    s.fill((120, 180, 230))
    world.draw(s)
    for o in level.collision_objects:
        pg.draw.rect(s, (255, 0, 0), camera.apply(o["rect"]), 2)
    for r in level.rects_of_type("platform"):
        pg.draw.rect(s, (255, 200, 0), camera.apply(r), 2)
    for r in level.rects_of_type("ladder"):
        pg.draw.rect(s, (0, 255, 255), camera.apply(r), 2)
    for p in level.paths:
        g.Path.from_tiled(p).draw(s, camera)


@shot("topdown_ai", 700, 420)
def _(s):
    level, camera, world = level_view(s, "level1.tmx", (650, 300))
    walls = [o["rect"] for o in level.collision_objects]
    player = g.SpriteObject(560, 330, 28, 28, bg=(70, 160, 230))
    ghost = g.SpriteObject(700, 330, 28, 28, bg=(230, 230, 250))
    world.add_sprite(player, ghost)
    world.draw(s)
    brain = g.Chaser(ghost, player, detect_range=220, solids=walls)
    brain.update(16)
    brain.draw_debug(s, camera)
    level.get_path("guard_route").draw(s, camera)


@shot("inventory", 680, 360)
def _(s):
    bag = g.Grid(20, 50, cols=5, rows=3, cell_size=72, bg=(50, 45, 40))
    gear = g.Grid(440, 50, cols=2, rows=2, cell_size=72, bg=(40, 50, 70))
    for (c, r), (kind, label) in {(0, 0): ("weapon", "Weapon"), (1, 0): ("shield", "Shield"),
                                  (0, 1): ("potion", "Potion"), (1, 1): ("trinket", "Trinket")}.items():
        gear.set_slot(c, r, accepts=kind, label=label)
    items = []
    for i, name in enumerate(["sword", "shield", "potion", "gem", "key"]):
        item = g.DragObject(0, 0, 56, 56, image=asset(f"item_{name}.png"), grid=[bag, gear],
                            kind={"sword": "weapon", "gem": "trinket", "key": "trinket"}.get(name, name))
        bag.place(item, i, 0)
        items.append(item)
    bag.remove(items[1])
    gear.place(items[1], 1, 0)
    text(s, "Backpack", 20, 15, 24)
    text(s, "Equipment", 440, 15, 24)
    sword = items[0]
    gear.hover_cell, gear.hover_item = (0, 0), sword
    bag.draw(s)
    gear.draw(s)
    for item in items:
        item.draw(s)
    sword.rect.center = (476, 86)
    sword.dragging = True
    sword.draw(s)


@shot("particles", 840, 300, bg=(15, 15, 30))
def _(s):
    presets = [("explosion", lambda p: g.Particles.explosion(p, scale=1.3), 5),
               ("sparks", lambda p: g.Particles.sparks(p, count=40), 4),
               ("smoke", lambda p: g.Particles.smoke(pos=(p[0], p[1] + 70), rate=25), 90),
               ("fire", lambda p: g.Particles.fire(pos=(p[0], p[1] + 60), size=1.4), 40),
               ("magic", lambda p: g.Particles.magic(pos=p, rate=80), 40),
               ("confetti", lambda p: g.Particles.confetti((p[0], p[1] + 70)), 18)]
    for i, (name, make, frames) in enumerate(presets):
        g.Particles.clear()
        make((70 + i * 140, 130))
        for _ in range(frames):
            g.Particles.update(16)
        g.Particles.draw(s)
        text(s, name, 70 + i * 140, 270, 20, center=True)


@shot("chain", 700, 300)
def _(s):
    import math
    head = g.SpriteObject(0, 0, 34, 34, bg=(230, 130, 90))
    worm = g.Chain(head, count=16, spacing=22, size=32, color=(200, 110, 70), shrink=True)
    for t in range(200):
        head.rect.center = (40 + t * 3.1, 150 + math.sin(t / 14) * 70)
        worm.update(16)
    worm.draw(s)
    head.draw(s)
    text(s, "Chain: the links follow the head along its path", 20, 268, 20)


@shot("snake", 480, 330)
def _(s):
    board = g.Grid(0, 0, cols=15, rows=10, cell_size=32, show_lines=False)
    grass = pg.image.load(asset("snake_grass.png")).convert_alpha()
    for c, r in board.all_cells():
        s.blit(grass, board.cell_rect(c, r), area=pg.Rect(((c + r) % 2) * 32, 0, 32, 32))
    snake = g.Chain(mode="grid", grid=board, head_cell=(6, 5), length=6,
                    images=asset("snake_sheet.png"))
    for d in ("up", "up", "right", "right", "right", "down"):
        snake.turn(d)
        snake.step()
    snake.draw(s)
    apple = pg.transform.scale(pg.image.load(asset("apple.png")).convert_alpha(), (32, 32))
    s.blit(apple, board.cell_rect(12, 7))


@shot("shooter", 640, 360)
def _(s):
    player = g.SpriteObject(120, 160, 32, 32, bg=(70, 160, 230))
    enemy = g.SpriteObject(470, 150, 34, 34, bg=(220, 70, 70))
    bullets = g.ProjectileGroup()
    gun = g.Shooter(bullets, cooldown=0, speed=600)
    for i in range(5):
        gun.fire(player.rect.center, target=enemy.rect.center)
        bullets.update(90 - i * 15)
    g.flash(enemy, 10000)
    player.draw(s)
    enemy.draw(s)
    bullets.draw(s)
    g.Particles.sparks(enemy.rect.midleft, count=20)
    for _ in range(6):
        g.Particles.update(16)
    g.Particles.draw(s)
    bar = g.Progressbar(20, 20, 220, thickness=20, bar_color=(80, 200, 120), show_text=True)
    hp = g.Health(100, bar=bar)
    hp.damage(35)
    bar.draw(s)
    text(s, "Health bar, bullets, hit flash and sparks", 20, 320, 20)


# ---------------------------------------------------------------- v1.1
@shot("messagebox", 560, 300)
def _(s):
    for i in range(8):                                  # something "game-like" behind
        pg.draw.circle(s, (70, 90, 160), (40 + i * 70, 60 + (i % 3) * 90), 24)
    box = g.MessageBox("Quit?", "Save the game before you quit?",
                       buttons=("Yes", "No", "Cancel"), x=280, y=150, width=400)
    box.show()
    box.draw(s)


@shot("table_spreadsheet", 520, 260)
def _(s):
    t = g.Table(20, 20, columns=["Item", "Price", "Qty"], rows=6, width=360,
                editable=["Price", "Qty"], edit_mode="spreadsheet", border_color=(255, 200, 0))
    t.column("Price", type=int, anchor="e")
    t.column("Qty", type=int, anchor="e")
    for row in [["Iron sword", 45, 1], ["Bow", 35, 2], ["Oak shield", 30, 1],
                ["Red potion", 15, 5], ["Steel helm", 75, 1]]:
        t.insert(row)
    rows = t.get_children()
    t._pick_cell(rows[2], "Price")
    t.draw(s)
    text(s, "Click a cell, then just type", 400, 40, 18)
    text(s, "Enter = down   Tab = right", 400, 70, 18)
    text(s, "Arrows move around", 400, 100, 18)


@shot("fps_debug", 640, 400)
def _(s):
    level, camera, world = level_view(s, "level1.tmx", (300, 330))
    g.Debug.on = True
    now = pg.time.get_ticks()
    world._frame_times = [now - i * 16 for i in range(59, 0, -1)]   # pretend 60 frames ran
    world.draw(s)
    g.Debug.on = False


@shot("typewriter", 560, 200)
def _(s):
    talk = g.Message(20, 60, "Hello there! Welcome to the world of pygame!", width=520,
                     bg=(250, 250, 250), fg=(30, 30, 30), padding=18, font_size=28,
                     type_speed=20)
    talk.update(1100)                                   # part-way through typing
    talk.draw(s)
    text(s, "The letters appear one at a time...", 20, 20, 20)
    text(s, "Click or press SPACE to see the rest straight away", 20, 135, 18,
         colour=(255, 200, 0))


@shot("hearts", 560, 200)
def _(s):
    health = g.Health(10)
    health.damage(3)                                    # 7 HP left = 3.5 hearts
    text(s, "Drawn hearts (no pictures needed)", 20, 12, 16)
    g.HeartsBar(20, 40, health=health, hearts=5, heart_size=40, gap=6).draw(s)
    text(s, "Your own pictures", 290, 12, 16)
    g.HeartsBar(290, 40, health=health, hearts=5, heart_size=(45, 40), gap=6,
                full_image=asset("heart_full.png"), half_image=asset("heart_half.png"),
                empty_image=asset("heart_empty.png")).draw(s)
    arrow(s, (175, 120), (160, 88))
    text(s, "half a heart = 1 HP", 150, 122, 18, colour=(255, 200, 0))
    text(s, "One heart per HP, per_row=5", 20, 150, 18)
    g.HeartsBar(290, 140, health=health, heart_size=20, per_row=5).draw(s)

@shot("floating_text", 560, 240)
def _(s):
    text(s, "Damage numbers", 20, 12, 18)
    dummy = g.SpriteObject(50, 90, 90, 100, bg=(150, 110, 70))
    dummy.draw(s)
    g.FloatingText(80, 72, 12, color="red", font_size=32).draw(s)
    g.FloatingText(125, 50, "18!", color="yellow", font_size=44).draw(s)
    coin = pg.transform.scale(pg.image.load(asset("coin.png")).convert_alpha(), (40, 40))
    s.blit(coin, (330, 150))
    for age in (0, 650, 850):                           # the same "+10" at 3 moments
        pop = g.FloatingText(350, 135, "+10", color="gold", font_size=32, speed=110)
        pop.update(age)
        pop.draw(s)
    arrow(s, (420, 140), (420, 40))
    text(s, "floats up...", 430, 100, 18, colour=(255, 200, 0))
    text(s, "...then fades out", 430, 32, 18, colour=(255, 200, 0))
    text(s, "A text particle: it needs Particles.update(tick) and Particles.draw(screen)",
         20, 210, 16)

# ======================================================================
# Newer widget options (v1.1)
# ======================================================================
# Fades, slides and animated bars use the clock. This pretend clock lets a
# picture freeze them half way.
real_get_ticks = pg.time.get_ticks
fake_clock = [0]


def use_fake_clock(on=True):
    pg.time.get_ticks = (lambda: fake_clock[0]) if on else real_get_ticks


def stripes(s, colour=(230, 230, 180), bg=(40, 90, 60)):
    """A busy background, so outlines and shadows have something to beat."""
    s.fill(bg)
    for x in range(0, s.get_width(), 60):
        pg.draw.rect(s, colour, (x, 0, 30, s.get_height()))


@shot("label_outline", 560, 220)
def _(s):
    stripes(s)
    g.Label(20, 15, "Plain: hard to read", font_size=30).draw(s)
    g.Label(20, 60, "outline=2", font_size=30, outline=2).draw(s)
    g.Label(300, 60, "shadow=True", font_size=30, fg=(255, 220, 0), shadow=True,
            shadow_offset=(3, 3)).draw(s)
    g.Label(280, 165, "Arrows move   Space jumps\nEscape = pause", font_size=24,
            outline=2, justify="center", center=True).draw(s)
    g.Label(20, 110, '"\\n" starts a new line, justify="center":', font_size=20,
            outline=2).draw(s)


@shot("textbox_extras", 560, 200)
def _(s):
    g.TextBox(20, 20, max_chars=12, label="Name:", placeholder="Your hero").draw(s)
    g.TextBox(20, 75, max_chars=12, label="Password:", show="*", text="dragon").draw(s)
    g.TextBox(20, 130, max_chars=3, label="Lucky number:", allowed="digits", text="42").draw(s)
    text(s, 'placeholder="Your hero"', 330, 28, 18, colour=(255, 200, 0))
    text(s, 'show="*"', 330, 83, 18, colour=(255, 200, 0))
    text(s, 'allowed="digits"', 330, 138, 18, colour=(255, 200, 0))


@shot("list_extras", 560, 250)
def _(s):
    text(s, 'selectmode="multiple"', 20, 10, 18, colour=(255, 200, 0))
    skills = g.Listbox(20, 40, 200, rows=6, selectmode="multiple",
                       items=["Climbing", "Cooking", "Fishing", "Magic", "Sneaking", "Swimming"])
    for i in (1, 3, 4):
        skills.selection_set(i)
    skills.draw(s)
    text(s, "editable=True (typed: wi)", 270, 10, 18, colour=(255, 200, 0))
    hero = g.Combobox(270, 40, 220, editable=True,
                      values=["Archer", "Knight", "Rogue", "Wizard", "Witch"])
    hero._open()
    for letter in "wi":
        hero._type_key(pg.event.Event(pg.KEYDOWN, key=ord(letter), unicode=letter, mod=0))
    hero.draw(s)
    hero.draw_overlay(s)


@shot("askstring", 640, 360)
def _(s):
    for i in range(12):
        pg.draw.circle(s, (60 + i * 10, 120, 200), (random.randint(0, 640), random.randint(0, 360)), 30)
    box = g.askstring("High score!", "Type your name:", initialvalue="Sam", x=320, y=180)
    box.draw(s)


@shot("progressbar_extras", 560, 190)
def _(s):
    use_fake_clock()
    try:
        g.Label(20, 10, 'low_color: red when nearly empty').draw(s)
        g.Progressbar(20, 40, 300, thickness=26, value=20, show_text=True,
                      low_color=(230, 50, 50), low_at=0.25).draw(s)
        g.Label(20, 95, 'animate=True: the lost part fades away').draw(s)
        bar = g.Progressbar(20, 125, 300, thickness=26, value=80, animate=True)
        fake_clock[0] = 1000
        bar.draw(s)
        bar.config(value=45)                         # ouch!
        fake_clock[0] = 1100
        bar.draw(s)
        arrow(s, (420, 165), (275, 140))
        text(s, '"ghost" of the', 425, 140, 18, colour=(255, 200, 0))
        text(s, "health you lost", 425, 160, 18, colour=(255, 200, 0))
    finally:
        use_fake_clock(False)


@shot("fade_slide", 600, 300)
def _(s):
    use_fake_clock()
    try:
        stripes(s, colour=(60, 120, 80))
        fake_clock[0] = 0
        title = g.Label(-300, 20, "Level 1", font_size=56, outline=3, fg=(255, 220, 0))
        title.slide_to(330, 20, ms=900)
        menu = g.Frame(150, 100, 300, 170, bg=(50, 50, 80), border_color=(200, 200, 255),
                       visible=False)
        menu.add(g.Label(150, 20, "Paused", font_size=40, center=True),
                 g.Button(50, 60, 200, 50, "Resume"))
        fake_clock[0] = 300
        menu.show(fade_ms=400)
        fake_clock[0] = 500            # the fade is half way, the slide is part way
        title.draw(s)
        arrow(s, (10, 50), (title.x - 10, 50))
        menu.draw(s)
        text(s, "slide_to(330, 20, ms=900)", 20, 80, 18, colour=(255, 255, 255), bold=True)
        text(s, "show(fade_ms=400): half way", 160, 275, 18, colour=(255, 255, 255), bold=True)
    finally:
        use_fake_clock(False)


@shot("enemy_bars", 560, 230)
def _(s):
    use_fake_clock()
    try:
        s.fill((60, 100, 60))
        fake_clock[0] = 1000
        enemies = []
        for i, hp in enumerate((30, 18, 6)):
            enemy = g.SpriteObject(60 + i * 170, 110, 60, 60, bg=(220, 70, 70))
            enemy.health = g.Health(30)
            enemy.health.draw_bar(s.copy(), enemy, low_color=(230, 50, 50), animate=True)
            enemy.health.damage(30 - hp)
            enemies.append(enemy)
        fake_clock[0] = 1100
        for enemy in enemies:
            enemy.draw(s)
            enemy.health.draw_bar(s, enemy, low_color=(230, 50, 50), animate=True)
        text(s, "health.draw_bar(screen, enemy, camera)", 20, 15, 20, bold=True)
        text(s, "full", 75, 185, 18)
        text(s, "hurt (the ghost fades)", 190, 185, 18)
        text(s, "nearly dead: red", 400, 185, 18)
    finally:
        use_fake_clock(False)



# ======================================================================
# Sprite and animation extras (v1.1)
# ======================================================================
def sheet_frame(row, col, scale=2):
    anim = g.Animator(asset("player_sheet.png"), from_sheet=True, tile_width=32, tile_height=32,
                      rows=3, cols=4, scale=scale)
    return anim.frames[row * 4 + col]


@shot("anim_events", 760, 330)
def _(s):
    text(s, 'play_once("jump", then="idle")', 20, 12, 20, colour=(255, 200, 0), bold=True)
    for col in range(4):
        s.blit(sheet_frame(2, col), (20 + col * 100, 45))
        text(s, f"jump {col}", 52 + col * 100, 120, 16, (200, 200, 200), center=True)
    arrow(s, (410, 77), (520, 77))
    text(s, "by itself", 430, 50, 16, colour=(255, 200, 0))
    s.blit(sheet_frame(0, 0), (540, 45))
    text(s, "idle", 572, 120, 16, (200, 200, 200), center=True)

    text(s, 'on_frame("walk", 1, step.play)   and   on_frame("walk", 3, step.play)', 20, 165,
         20, colour=(255, 200, 0), bold=True)
    for col in range(4):
        s.blit(sheet_frame(1, col), (20 + col * 100, 200))
        text(s, f"walk {col}", 52 + col * 100, 275, 16, (200, 200, 200), center=True)
        if col in (1, 3):
            text(s, "step!", 52 + col * 100, 300, 18, colour=(120, 220, 255), center=True,
                 bold=True)
    text(s, "Frame numbers count", 470, 215, 18)
    text(s, "inside the animation,", 470, 240, 18)
    text(s, "starting at 0", 470, 265, 18)


def turret_picture(size=56):
    picture = pg.Surface((size, size), pg.SRCALPHA)
    middle = size // 2
    pg.draw.circle(picture, (150, 150, 170), (middle, middle), size // 3)
    pg.draw.rect(picture, (60, 60, 80), (middle - 5, 0, 10, middle))
    return picture


@shot("turning", 680, 300)
def _(s):
    # A compass: the four main angles
    centre = pg.Vector2(150, 160)
    text(s, "angle (like a compass)", 40, 12, 20, colour=(255, 200, 0), bold=True)
    pg.draw.circle(s, (70, 70, 90), centre, 6)
    for angle, label, label_pos in ((0, "0 = up", (150, 52)), (90, "90 = right", (285, 160)),
                                    (180, "180 = down", (150, 270)), (270, "270 = left", (40, 160))):
        pointer = g.SpriteObject(0, 0, image=turret_picture(40), image_faces="up")
        pointer.rect.center = centre + pg.Vector2(0, -62).rotate(angle)
        pointer.angle = angle
        pointer.draw(s)
        text(s, label, label_pos[0], label_pos[1], 16, center=True)
    arrow(s, (205, 85), (232, 118), colour=(120, 220, 255))
    text(s, "clockwise", 212, 62, 16, colour=(120, 220, 255))

    # Three turrets aiming at one target
    text(s, "turret.point_at(target)", 380, 12, 20, colour=(255, 200, 0), bold=True)
    target = (560, 200)
    pg.draw.circle(s, (230, 60, 60), target, 14, 3)
    pg.draw.line(s, (230, 60, 60), (target[0] - 20, target[1]), (target[0] + 20, target[1]), 2)
    pg.draw.line(s, (230, 60, 60), (target[0], target[1] - 20), (target[0], target[1] + 20), 2)
    for x, y in ((380, 70), (620, 70), (420, 250)):
        turret = g.SpriteObject(x - 28, y - 28, image=turret_picture(), image_faces="up")
        turret.point_at(target)
        turret.draw(s)
        pg.draw.rect(s, (255, 255, 0), turret.rect, 1)
    text(s, "yellow = the hitbox (it never turns)", 380, 275, 16, colour=(255, 255, 0))


@shot("pixel_hits", 720, 280)
def _(s):
    def coin(x, y):
        picture = pg.Surface((70, 70), pg.SRCALPHA)
        pg.draw.circle(picture, (240, 190, 40), (35, 35), 35)
        pg.draw.circle(picture, (200, 140, 20), (35, 35), 26, 4)
        return g.SpriteObject(x, y, image=picture)

    a, b = coin(40, 60), coin(100, 120)
    a.draw(s)
    b.draw(s)
    pg.draw.rect(s, (255, 255, 0), a.rect, 1)
    pg.draw.rect(s, (255, 255, 0), b.rect, 1)
    text(s, f"a.collides_with(b)  =  {a.collides_with(b)}", 20, 210, 18)
    text(s, f"a.collides_with(b, pixel=True)  =  {a.collides_with(b, pixel=True)}", 20, 235, 18,
         colour=(255, 200, 0), bold=True)
    text(s, "Only the corners of the rects touch", 20, 15, 18)

    slime = g.SpriteObject(400, 60, animator=g.Animator(asset("slime_sheet.png"), from_sheet=True,
                           tile_width=32, tile_height=32, rows=1, cols=2, scale=2))
    player = g.SpriteObject(610, 120, image=sheet_frame(0, 0))
    slime.draw(s)
    player.draw(s)
    pg.draw.line(s, (200, 200, 200), slime.rect.center, player.rect.center, 1)
    step = slime.direction_to(player) * 70
    arrow(s, slime.rect.center, pg.Vector2(slime.rect.center) + step, colour=(120, 220, 255))
    text(s, f"slime.distance_to(player) = {round(slime.distance_to(player))}", 370, 210, 18)
    text(s, "slime.direction_to(player) = blue arrow", 370, 235, 18,
         colour=(120, 220, 255))

# ======================================================================
# Camera, Tiled and World extras (v1.1)
# ======================================================================
def player_frame():
    return g.SpriteObject(0, 0, image=sheet_frame(0, 0, scale=1))


def note(s, words, x, y, size=18, colour=(255, 255, 255), back=(20, 20, 30)):
    """Text on a dark (or light) box, so it can be read over a game picture."""
    width = text(s, words, -900, -900, size, bold=True).width
    box = pg.Rect(x - 6, y - 3, width + 12, size + 8)
    pg.draw.rect(s, back, box, border_radius=4)
    text(s, words, x, y, size, colour=colour, bold=True)


@shot("camera_deadzone", 700, 400)
def _(s):
    level = g.TiledMap(asset("level1.tmx"))
    camera = g.Camera(level.width, level.height, s.get_size(), smooth=1,
                      deadzone=(200, 120), lookahead=90)
    player = player_frame()
    player.rect.topleft = (300, 330)
    camera.follow(player)
    camera.snap()
    for _ in range(90):                     # walk right, so the camera looks ahead
        player.rect.x += 2
        camera.update(16)
    world = g.World(level, camera)
    world.add_sprite(player)
    world.draw(s)
    camera.draw_debug(s)                    # what F1 shows
    box = pg.Rect(0, 0, 200, 120)
    box.center = (350, 200)
    note(s, "deadzone: walk freely in this box", box.x, box.y - 30, colour=(255, 140, 255))
    here = camera.apply_pos(player.rect.center)
    note(s, "lookahead: the camera looks", here[0] - 20, box.bottom + 12, colour=(255, 140, 255))
    note(s, "the way you are walking", here[0] - 20, box.bottom + 40, colour=(255, 140, 255))


def ground_strip(height):
    sheet = pg.image.load(asset("platform_tiles.png"))
    strip = pg.Surface((32, height))
    strip.blit(sheet, (0, 0), (0, 0, 32, 32))
    for y in range(32, height, 32):
        strip.blit(sheet, (0, y), (32, 0, 32, 32))
    return strip


@shot("parallax", 720, 430, bg=(140, 200, 240))
def _(s):
    camera = g.Camera(5000, 360, s.get_size())
    camera.offset.x = 600
    layers = [(g.Background(asset("clouds.png"), parallax=0.1, y=10), "clouds:  parallax=0.1", 20),
              (g.Background(asset("hills.png"), parallax=0.3, y=130), "hills:  parallax=0.3", 175),
              (g.Background(ground_strip(60), parallax=1, y=300), "ground:  parallax=1", 304)]
    for background, label, y in layers:
        background.draw(s, camera)
    pg.draw.rect(s, (255, 255, 255), (0, 360, 720, 70))
    text(s, "When the camera moves 200 pixels, each layer moves the red arrow.", 14, 368, 18,
         colour=(30, 30, 30), bold=True)
    text(s, "Far away = a small number = it moves less. 0 = stuck to the screen (the sky).", 14,
         396, 17, colour=(30, 30, 30))
    for background, label, y in layers:
        note(s, label, 470, y, colour=(30, 30, 30), back=(255, 255, 255))
        length = max(200 * background.parallax, 16)
        arrow(s, (690, y + 38), (690 - length, y + 38), colour=(210, 30, 30), width=5)


@shot("tiled_tile_property", 900, 460)
def _(s):
    rects, mapr, panel = fake_tiled(s, "Tiled - properties on a tile")
    tiles = pg.image.load(asset("tiles.png"))
    # The map: a pond in the grass
    for col in range(mapr.width // 32):
        for row in range(mapr.height // 32):
            water = 4 <= col <= 11 and 1 <= row <= 4
            s.blit(tiles, (mapr.x + col * 32, mapr.y + row * 32), ((96 if water else 0), 0, 32, 32))
    # The Tilesets panel along the bottom of the map
    tileset = pg.Rect(mapr.x, mapr.bottom - 120, mapr.width, 120)
    pg.draw.rect(s, (255, 255, 255), tileset)
    pg.draw.rect(s, (160, 160, 170), tileset, 1)
    text(s, "Tilesets: tiles", tileset.x + 8, tileset.y + 6, 16, (40, 40, 40), bold=True)
    big = pg.transform.scale(tiles, (7 * 64, 64))
    s.blit(big, (tileset.x + 10, tileset.y + 36))
    water_tile = pg.Rect(tileset.x + 10 + 3 * 64, tileset.y + 36, 64, 64)
    pg.draw.rect(s, (255, 200, 0), water_tile, 4)
    step_badge(s, 1, (water_tile.right + 4, water_tile.y + 2))
    prop_row(s, panel, 0, "ID", "3")
    text(s, "Custom Properties  ( + button )", panel.x + 10, panel.y + 82, 15, (40, 40, 40), bold=True)
    prop_row(s, panel, 2, "water", "true  (bool)", True)
    prop_row(s, panel, 3, "speed", "0.5  (float)", True)
    step_badge(s, 2, (panel.x - 18, panel.y + 112))
    text(s, "1 Click the tile in the Tilesets panel (not on the map)   2 Add custom properties. "
            "Every water tile gets them", 10, 428, 16, (40, 40, 40))


@shot("depth_layers", 800, 410)
def _(s):
    # A Tiled Layers panel
    panel = pg.Rect(20, 20, 340, 336)
    pg.draw.rect(s, (235, 235, 240), panel)
    pg.draw.rect(s, (60, 63, 70), (panel.x, panel.y, panel.width, 32))
    text(s, "Tiled - Layers (top = in front)", panel.x + 10, panel.y + 6, 17, (255, 255, 255), bold=True)
    rows = [("Objects", "player_spawn, walls, coins", (90, 90, 90)),
            ("Foreground", "always in front", (40, 120, 200)),
            ("Midground", "in front OR behind", (200, 80, 40)),
            ("Ground details", "grass at the sign's foot: behind", (60, 140, 60)),
            ("Ground", "always behind", (60, 140, 60))]
    for i, (name, note, colour) in enumerate(rows):
        r = pg.Rect(panel.x + 8, panel.y + 42 + i * 58, panel.width - 16, 52)
        pg.draw.rect(s, (255, 255, 255), r, border_radius=4)
        pg.draw.rect(s, colour, r, 2, border_radius=4)
        text(s, name, r.x + 10, r.y + 6, 19, (30, 30, 30), bold=True)
        text(s, note, r.x + 10, r.y + 28, 15, colour, bold=True)
    text(s, 'World(level, camera, y_sort=True)', 20, 370, 19, colour=(255, 200, 0), bold=True)

    # Two views of the same signpost
    level = g.TiledMap(asset("level1.tmx"))
    for i, (top, caption) in enumerate(((246, "above it: behind"), (298, "below it: in front"))):
        view = pg.Surface((136, 136))
        camera = g.Camera(level.width, level.height, view.get_size())
        camera.offset.update(172, 222)
        world = g.World(level, camera, y_sort=True)
        player = player_frame()
        player.rect.topleft = (226, top)
        world.add_sprite(player)
        world.draw(view)
        x = 390 + i * 210
        s.blit(pg.transform.scale(view, (204, 204)), (x, 40))
        pg.draw.rect(s, (200, 200, 200), (x, 40, 204, 204), 1)
        text(s, caption, x + 102, 262, 18, center=True, bold=True)
    text(s, "lower on the screen = drawn in front", 390, 300, 18, colour=(255, 200, 0))
    text(s, "(sorted by the bottom of each rect)", 390, 326, 16, colour=(200, 200, 200))


@shot("feet_hitbox", 800, 330)
def _(s):
    level = g.TiledMap(asset("level1.tmx"))
    walls = [o["rect"] for o in level.collision_objects]
    sign_base = pg.Rect(236, 312, 8, 8)
    captions = (("came from below: in front", 360, -1), ("came from above: behind", 240, 1))
    for i, (caption, start_y, direction) in enumerate(captions):
        player = player_frame()
        player.rect.size = (28, 28)
        player.rect.topleft = (226, start_y)
        body = g.TopDownBody(player, solids=walls, speed=200, hitbox=10)
        for _ in range(60):                 # walk into the sign until the feet stop
            body.move(0, direction)
            body.update(16)
        view = pg.Surface((120, 120))
        camera = g.Camera(level.width, level.height, view.get_size())
        camera.offset.update(180, 236)
        world = g.World(level, camera, y_sort=True)
        world.add_sprite(player)
        world.draw(view)
        pg.draw.rect(view, (255, 60, 60), camera.apply(sign_base), 1)     # the wall
        body.draw_debug(view, camera)                                     # the feet
        x = 20 + i * 260
        s.blit(pg.transform.scale(view, (240, 240)), (x, 20))
        pg.draw.rect(s, (200, 200, 200), (x, 20, 240, 240), 1)
        text(s, caption, x + 120, 272, 18, center=True, bold=True)
    text(s, "TopDownBody(player,", 560, 30, 18, colour=(255, 200, 0), bold=True)
    text(s, "    solids=walls, hitbox=10)", 560, 54, 18, colour=(255, 200, 0), bold=True)
    text(s, "light blue = the feet hitbox", 560, 100, 18, colour=(0, 255, 255))
    text(s, "red = the sign's collision", 560, 130, 18, colour=(255, 90, 90))
    text(s, "box (its base only)", 560, 154, 18, colour=(255, 90, 90))
    text(s, "The feet can't go into the base,", 560, 196, 16)
    text(s, "so the player is always clearly", 560, 218, 16)
    text(s, "in front of it or behind it.", 560, 240, 16)
    text(s, "World(level, camera, y_sort=True) does the drawing order.", 20, 300, 17,
         colour=(200, 200, 200))


# ======================================================================
# Spawner and Waves
# ======================================================================
@shot("spawner", 640, 480)
def _(s):
    random.seed(7)
    pg.draw.rect(s, (40, 70, 50), (0, 0, 640, 384))
    arena = pg.Rect(70, 70, 500, 270)
    pg.draw.rect(s, (60, 95, 70), arena)
    player = g.SpriteObject(300, 190, image=sheet_frame(0, 0, scale=1))

    def make_slime(x, y):
        animator = g.Animator(asset("slime_sheet.png"), from_sheet=True,
                              tile_width=32, tile_height=32, rows=1, cols=2)
        slime = g.SpriteObject(x, y, animator=animator)
        slime.brain = g.Chaser(slime, player, speed=70, detect_range=2000)
        return slime

    def make_coin(x, y):
        spin = g.Animator(asset("coin_sheet.png"), from_sheet=True, tile_width=16,
                          tile_height=16, rows=1, cols=4, scale=2)
        return g.SpriteObject(x, y, animator=spin)

    corners = [(20, 20), (588, 20), (20, 348), (588, 348)]
    slimes = g.Spawner(make_slime, points=corners, every=700, max_alive=6)
    waves = g.Waves(slimes, [6, 8], break_ms=0)
    coins = g.Spawner(make_coin, points=arena, every=400, max_alive=3,
                      avoid=player, min_distance=90)
    for _ in range(200):                  # let the game run for a moment
        waves.update(16)
        coins.update(16)
        for slime in slimes:
            slime.brain.update(16)
    g.Debug.on = True                     # F1: show the spawn places
    coins.draw(s)
    slimes.draw(s)
    player.draw(s)
    g.Debug.on = False
    g.Label(320, 18, waves.text(), font_size=28, center=True).draw(s)
    note(s, "yellow + = spawn points (the 4 corners)", 20, 398, 16, colour=(255, 220, 0))
    note(s, "yellow box = coin area (a Rect)", 20, 424, 16, colour=(255, 220, 0))
    note(s, "red ring = min_distance: no coins next to the player", 20, 450, 16,
         colour=(255, 120, 120))
    note(s, "F1 (Debug) shows all of this", 400, 398, 16)



# ======================================================================
# Dialogue
# ======================================================================
@shot("dialogue", 680, 340)
def _(s):
    pg.draw.rect(s, (70, 140, 80), (0, 0, 680, 340))
    script = {"start": [{"speaker": "Wizard", "text": "Ah, a traveller! Will you "
                         "take this sword?",
                         "choices": [["Yes please", "take"], ["No thanks", "end"]]}],
              "take": ["Use it wisely!"]}
    talk = g.Dialogue(20, 180, 640, 140, script=script,
                      speakers={"Wizard": {"portrait": asset("portrait_wizard.png")}})
    talk.start()
    talk.next()                          # finish typing, so the choices show
    talk.draw(s)
    note(s, "name (speaker)", 200, 150, 16, colour=(255, 220, 0))
    arrow(s, (240, 172), (222, 194))
    note(s, "portrait (speakers=)", 20, 150, 16, colour=(255, 220, 0))
    note(s, "choices jump to other parts", 240, 40, 16, colour=(255, 220, 0))
    arrow(s, (470, 52), (536, 84))
    note(s, "click / SPACE: finish the line, then the next line", 20, 14, 16)


# ======================================================================
# Cursor (the mouse pointer)
# ======================================================================
def draw_pointer(s, name, pos, show_hotspot=False):
    """Draw a Cursor picture at pos, as Cursor.draw() does in drawn mode."""
    mouse_pos[0] = pos
    g.Cursor.set(name)
    g.Cursor.pictures[name]["drawn"] = True      # draw it, so it shows in the picture
    g.Cursor.draw(s)
    if show_hotspot:
        pg.draw.circle(s, (255, 0, 255), pos, 3)


@shot("cursor", 660, 250, bg=(30, 60, 40))
def _(s):
    g.Cursor.reset()
    g.Cursor.add("aim", asset("crosshair.png"), hotspot="center", size=48)
    g.Cursor.add("aim_red", asset("crosshair_red.png"), hotspot="center", size=48)
    g.Cursor.add("pointing_hand", asset("hand.png"), hotspot=(11, 1), size=32)

    note(s, 'Cursor.set("aim")', 20, 14, 16)
    draw_pointer(s, "aim", (110, 120), show_hotspot=True)
    note(s, "hotspot = the pixel that clicks", 20, 200, 15, colour=(255, 220, 0))
    arrow(s, (110, 196), (110, 142))

    note(s, 'Cursor.attach(box, "aim_red")', 235, 14, 16)
    pg.draw.rect(s, (230, 160, 40), (300, 90, 60, 60))
    draw_pointer(s, "aim_red", (330, 120))
    note(s, "red while over the target", 250, 200, 15, colour=(255, 220, 0))

    pg.draw.rect(s, (45, 45, 60), (480, 0, 180, 250))
    note(s, 'cursor="hand"', 500, 14, 16)
    mouse_pos[0] = (600, 122)
    g.Button(500, 95, 140, 44, "Play", cursor="pointing_hand").draw(s)
    draw_pointer(s, "pointing_hand", (600, 122))
    note(s, "any widget", 520, 200, 15, colour=(255, 220, 0))
    g.Cursor.reset()


@shot("long_text", 640, 330)
def _(s):
    # Combobox: a long value ends in "...", and the open list fits its longest choice
    note(s, "Combobox: long text ends in ...", 20, 10, 16)
    cb = g.Combobox(20, 40, 200, values=["Knight", "Sir Reginald the Unbelievably Brave",
                                         "Wizard"])
    cb.current(1)
    cb.draw(s)
    open_cb = g.Combobox(20, 120, 200, values=["Knight", "Sir Reginald the Unbelievably Brave",
                                               "Wizard"])
    open_cb.is_open = True
    open_cb.highlight = 1
    open_cb.draw(s)
    note(s, 'list_width="fit": the list fits', 20, 270, 15, colour=(255, 220, 0))

    # Table: cut-off cells end in "...", and cell_tooltips shows all of the text
    note(s, "Table: cell_tooltips=True", 330, 10, 16)
    t = g.Table(330, 40, columns=["Item", "Price"], rows=4, cell_tooltips=True)
    t.column("Item", max_width=170)
    t.column("Price", anchor="e")
    for row in [["Iron sword", 45], ["Legendary flaming sword of the north", 500],
                ["Red potion", 15]]:
        t.insert(row)
    r, widths, xs = t._table_layout()
    mouse_pos[0] = (xs[0] + 60, r.y + 2 + t._row_height() * 2 + 10)
    t.draw(s)
    t._tip = (t._tip[0], t._tip[1], -10000)       # pretend the mouse rested there
    t.draw(s)
    mouse_pos[0] = (-100, -100)
    note(s, "rest the mouse on ... to read it all", 330, 270, 15, colour=(255, 220, 0))


@shot("tab_form", 460, 260)
def _(s):
    name = g.TextBox(20, 20, max_chars=12, label="Name:", text="Sam")
    password = g.TextBox(20, 80, max_chars=12, label="Password:", show="*", text="dragon")
    login = g.Button(20, 150, 140, 44, "Log in")
    for widget in (name, password, login):
        widget.draw(s)
    focus = g.FocusGroup(name, password, login, keys="tab", active=True)
    focus.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_TAB, mod=0, unicode="\t"))
    for widget in (name, password, login):
        widget.draw(s)
    note(s, "Tab / Shift+Tab", 300, 60, 16)
    arrow(s, (300, 90), (260, 100))
    note(s, 'FocusGroup(..., keys="tab")', 20, 220, 15, colour=(255, 220, 0))


@shot("fonts", 660, 330)
def _(s):
    g.add_font("pixel", asset("fonts/PressStart2P.ttf"))
    note(s, 'font_name="pixel"  (a .ttf file in the game folder)', 20, 14, 15)
    g.Label(20, 44, "GAME OVER", font_name="pixel", font_size=32, fg=(255, 220, 0),
            outline=2).draw(s)
    note(s, "font_name=None  (pygame's default)", 20, 104, 15)
    g.Label(20, 132, "Score: 120").draw(s)
    note(s, 'font_name="Arial"  (installed)', 330, 104, 15)
    g.Label(330, 132, "Score: 120", font_name="Arial").draw(s)
    note(s, "font_style=", 20, 184, 15)
    x = 20
    for style in ("bold", "italic", "underline", "bold italic"):
        label = g.Label(x, 212, style, font_name="Arial", font_size=28, font_style=style)
        label.draw(s)
        x += label.width + 30
    note(s, 'font_name="pixel", font_style="underline"', 20, 262, 15)
    g.Label(20, 290, "Press Space", font_name="pixel", font_size=16,
            font_style="underline").draw(s)


# ======================================================================
# Long text, AppWindow and GlobalKeys (overlays like a DJ "now playing")
# ======================================================================
SONG = "A Really Long Song Title (Extended Club Mix)"


@shot("label_overflow", 640, 420)
def _(s):
    edge = 150 + 420
    pg.draw.line(s, (90, 90, 90), (edge, 10), (edge, 340))
    note(s, "max_width=420", edge - 115, 345, 15, colour=(150, 200, 255))
    rows = [("shrink", 20), ("cut", 105), ("wrap", 190)]
    for mode, y in rows:
        note(s, f'overflow="{mode}"', 10, y + 12, 15, colour=(255, 220, 0))
        g.Label(150, y, SONG, font_size=40, outline=2, max_width=420,
                overflow=mode).draw(s)
    # fade_ms, frozen half way
    use_fake_clock()
    try:
        fake_clock[0] = 0
        fader = g.Label(230, 365, "Old Song", font_size=36, outline=2, fade_ms=400)
        fader.config(text="New Song")
        fake_clock[0] = 200
        fader.draw(s)
    finally:
        use_fake_clock(False)
    note(s, "fade_ms=400 (half way)", 10, 375, 15, colour=(255, 220, 0))


@shot("overlay_window", 760, 400, bg=(40, 60, 90))
def _(s):
    # A pretend DJ program behind the overlay
    pg.draw.rect(s, (25, 25, 30), (30, 30, 700, 340), border_radius=8)
    pg.draw.rect(s, (60, 60, 70), (30, 30, 700, 34), border_top_left_radius=8,
                 border_top_right_radius=8)
    text(s, "DJ program", 44, 36, 18)
    for deck_x, colour in ((60, (0, 160, 255)), (400, (255, 90, 60))):
        pg.draw.circle(s, (50, 50, 60), (deck_x + 130, 230), 95)
        pg.draw.circle(s, colour, (deck_x + 130, 230), 95, 4)
        for i in range(0, 300, 6):
            h = 10 + (i * 37) % 30
            pg.draw.line(s, colour, (deck_x + i // 2 + 55, 100 - h // 2),
                         (deck_x + i // 2 + 55, 100 + h // 2))
    # The overlay: drawn on (1, 1, 1), then that colour is made see-through
    # (this is what transparent_color does to the real window)
    overlay = pg.Surface((700, 160))
    overlay.fill((1, 1, 1))
    g.Label(350, 60, SONG, font_size=56, outline=4, center=True,
            max_width=660).draw(overlay)
    g.Label(350, 120, "Somebody Famous", font_size=36, fg=(255, 210, 0), outline=3,
            center=True).draw(overlay)
    overlay.set_colorkey((1, 1, 1))
    s.blit(overlay, (30, 150))
    pg.draw.rect(s, (255, 220, 0), (30, 150, 700, 160), 1)
    note(s, "AppWindow(transparent_color=(1, 1, 1), topmost=True, draggable=True)",
          40, 330, 15, colour=(255, 220, 0))
    note(s, "the yellow box is the window - only the text shows", 40, 355, 15)


@shot("diagram_global_keys", 760, 260, bg=(245, 245, 245))
def _(s):
    dark, blue, green = (40, 40, 40), (40, 110, 200), (40, 150, 70)

    def box(x, y, w, h, words, colour, sub=None):
        pg.draw.rect(s, colour, (x, y, w, h), border_radius=10)
        text(s, words, x + w // 2, y + (h // 2 if sub is None else h // 2 - 12), 20,
             (255, 255, 255), center=True, bold=True)
        if sub:
            text(s, sub, x + w // 2, y + h // 2 + 14, 15, (255, 255, 255), center=True)

    box(20, 90, 150, 80, "Keyboard", (90, 90, 90), "Ctrl+Shift+O")
    box(270, 90, 160, 80, "Windows", blue)
    box(560, 20, 180, 80, "DJ program", (120, 120, 130), "(in front)")
    box(560, 160, 180, 80, "Your program", green, "GlobalKeys")
    arrow(s, (170, 130), (268, 130), dark)
    arrow(s, (430, 115), (558, 65), dark)
    arrow(s, (430, 145), (558, 195), dark)
    text(s, "still gets the key", 430, 40, 15, dark)
    text(s, "hotkeys.update(tick) asks Windows:", 270, 205, 15, dark)
    text(s, '"is Ctrl+Shift+O held?"', 270, 225, 15, dark)
    text(s, "KeyboardInput only hears keys when", 20, 20, 15, (180, 40, 40))
    text(s, "YOUR window is in front.", 20, 40, 15, (180, 40, 40))


@shot("button_styles", 780, 330)
def _(s):
    grey = (192, 192, 192)
    # Left: classic 3D buttons on a grey panel
    pg.draw.rect(s, grey, (0, 0, 390, 330))
    text(s, "Classic", 20, 10, 22, (0, 0, 0), bold=True)
    classic = [("Raised", dict(relief="raised"), 20, 50),
               ("Sunken", dict(relief="sunken"), 205, 50),
               ("Groove", dict(relief="groove"), 20, 125),
               ("Ridge", dict(relief="ridge"), 205, 125)]
    for words, options, x, y in classic:
        g.Button(x, y, 165, 50, words, bg=grey, font_size=26, **options).draw(s)
        text(s, f'relief="{options["relief"]}"', x, y + 53, 15, (60, 60, 60))
    held = g.Button(20, 200, 165, 50, "Pressed", relief="raised", bg=grey,
                    hover_bg="auto", font_size=26)
    held.pressed = True
    mouse_pos[0] = (100, 225)
    held.draw(s)
    mouse_pos[0] = (-100, -100)
    text(s, "raised, held down", 20, 253, 15, (60, 60, 60))
    toolbar = g.Button(205, 200, 165, 50, "Toolbar", relief="flat", overrelief="raised",
                       bg=grey, hover_bg="auto", font_size=26)
    mouse_pos[0] = (290, 225)
    toolbar.draw(s)
    mouse_pos[0] = (-100, -100)
    text(s, 'overrelief="raised"', 205, 253, 15, (60, 60, 60))
    g.Button(20, 280, 350, 40, 'style="Classic.Button"', style="Classic.Button",
             font_size=22).draw(s)

    # Right: modern buttons on a dark game background
    text(s, "Modern", 410, 10, 22, (255, 255, 255), bold=True)
    lift = g.Button(410, 50, 165, 50, "Lift", bg=(60, 160, 110), hover_bg="auto",
                    lift=True, border_radius=12, font_size=26)
    mouse_pos[0] = (490, 75)
    lift.draw(s)
    mouse_pos[0] = (-100, -100)
    text(s, "lift=True (mouse over)", 410, 103, 15, (200, 200, 210))
    auto = g.Button(595, 50, 165, 50, "Auto hover", bg=(220, 70, 70), hover_bg="auto",
                    border_radius=12, font_size=24)
    mouse_pos[0] = (680, 75)
    auto.draw(s)
    mouse_pos[0] = (-100, -100)
    text(s, 'hover_bg="auto"', 595, 103, 15, (200, 200, 210))
    g.Button(410, 125, 165, 50, "Outline", outline=True, bg=(120, 180, 255),
             border_width=2, border_radius=10, font_size=26).draw(s)
    text(s, "outline=True", 410, 178, 15, (200, 200, 210))
    g.Button(595, 125, 165, 50, "Pill", bg=(250, 170, 60), border_radius="pill",
             font_size=26).draw(s)
    text(s, 'border_radius="pill"', 595, 178, 15, (200, 200, 210))
    fg = g.Button(410, 200, 350, 50, "hover_fg: white text", bg=(250, 230, 120),
                  hover_bg=(40, 40, 40), hover_fg=(255, 255, 255), border_radius=8,
                  font_size=24)
    mouse_pos[0] = (580, 225)
    fg.draw(s)
    mouse_pos[0] = (-100, -100)
    text(s, "hover_bg + hover_fg (mouse over)", 410, 253, 15, (200, 200, 210))
    g.Button(410, 280, 350, 40, 'style="Modern.Button"', style="Modern.Button",
             font_size=22).draw(s)



# ======================================================================
# Starter examples (examples/starters)
# These RUN each starter for a moment, pressing keys and moving the mouse
# like a student would, and save what is on the screen. Keep this part
# LAST: each starter closes pygame when it finishes.
# ======================================================================
import runpy

STARTERS = os.path.join(HERE, "..", "examples", "starters")


def key_event(kind, name):
    """A pretend key press (kind = pg.KEYDOWN or pg.KEYUP) for a key name like "right"."""
    code = pg.key.key_code(name)
    return pg.event.Event(kind, key=code, unicode=name if len(name) == 1 else "", mod=0, scancode=0)


def hold(name, start, stop):
    """Script: hold a key down from frame start until frame stop."""
    def events(frame):
        if frame == start:
            return [key_event(pg.KEYDOWN, name)]
        if frame == stop:
            return [key_event(pg.KEYUP, name)]
        return []
    return events


def tap(name, frame_number):
    """Script: press and let go of a key on one frame."""
    def events(frame):
        if frame == frame_number:
            return [key_event(pg.KEYDOWN, name)]
        if frame == frame_number + 1:
            return [key_event(pg.KEYUP, name)]
        return []
    return events


def drag(start, end, down_frame, up_frame):
    """Script: press the mouse at start, move it to end, let go."""
    def events(frame):
        if frame < down_frame or frame > up_frame:
            return []
        t = (frame - down_frame) / max(1, up_frame - down_frame)
        pos = (int(start[0] + (end[0] - start[0]) * t), int(start[1] + (end[1] - start[1]) * t))
        mouse_pos[0] = pos
        if frame == down_frame:
            return [pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos)]
        if frame == up_frame:
            return [pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=pos)]
        return [pg.event.Event(pg.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(1, 0, 0))]
    return events


def starter_shot(name, filename, frames, *scripts):
    """Run a starter for this many frames with the scripts, then save the screen."""
    real_get, real_flip = pg.event.get, pg.display.flip
    count = [0]

    def fake_get(*args, **kwargs):
        count[0] += 1
        real_get(*args, **kwargs)                    # keep the dummy window happy
        if count[0] > frames:
            return [pg.event.Event(pg.QUIT)]
        events = []
        for script in scripts:
            events += script(count[0])
        return events

    def fake_flip():
        if count[0] == frames:
            pg.image.save(pg.display.get_surface(), os.path.join(OUT, name + ".png"))
        real_flip()

    pg.event.get, pg.display.flip = fake_get, fake_flip
    old_argv = sys.argv[:]
    sys.argv = [os.path.join(STARTERS, filename)]    # save files go next to the starter
    try:
        mouse_pos[0] = (-100, -100)
        g._font_cache.clear()
        g._image_cache.clear()
        g.Style().reset()
        g.Debug.on = False
        runpy.run_path(os.path.join(STARTERS, filename), run_name="__main__")
    except SystemExit:
        made.append(name)
    except Exception:
        failed.append(name)
        print("FAILED:", name)
        traceback.print_exc()
    finally:
        pg.event.get, pg.display.flip = real_get, real_flip
        sys.argv = old_argv


starter_shot("starter_tiled_map", "tiled_1_map.py", 20)
starter_shot("starter_tiled_player", "tiled_2_player_walls.py", 70, hold("right", 5, 60))
starter_shot("starter_tiled_camera", "tiled_3_camera.py", 90, hold("right", 5, 80), hold("down", 40, 60))
starter_shot("starter_move_sprite", "move_sprite.py", 40, hold("right", 5, 30), hold("up", 5, 25))
starter_shot("starter_animation", "animation.py", 40, hold("right", 5, 41))
starter_shot("starter_platformer", "platformer_1_gravity.py", 62, hold("right", 5, 63), tap("space", 50))
starter_shot("starter_coins", "collect_coins.py", 70, hold("left", 5, 60), hold("up", 5, 40))
starter_shot("starter_sound", "sound.py", 10)
starter_shot("starter_drag", "drag_1_from_menu.py", 70,
             drag((56, 98), (400, 250), 5, 30), drag((56, 258), (550, 380), 35, 60))
starter_shot("starter_drag_gravity", "drag_2_gravity.py", 160,
             drag((56, 98), (400, 200), 5, 25), drag((56, 178), (410, 150), 60, 80),
             drag((56, 258), (600, 300), 110, 125))
starter_shot("starter_timer", "timer.py", 20)
starter_shot("starter_health", "health.py", 30, tap("h", 5))
starter_shot("starter_high_scores", "save_high_score.py", 30,
             tap("space", 3), tap("space", 6), tap("space", 9), tap("return", 12), tap("space", 20))
starter_shot("starter_snake", "snake_1_move.py", 100, tap("down", 40))
starter_shot("starter_snake_tail", "snake_2_tail.py", 150, tap("down", 40), tap("right", 70))


# One picture with six of the starters, for the "Starter examples" page
pg.init()
try:
    overview = pg.Surface((960, 520))
    overview.fill((255, 255, 255))
    picks = [("starter_tiled_player", "tiled_2_player_walls.py"),
             ("starter_platformer", "platformer_1_gravity.py"),
             ("starter_coins", "collect_coins.py"),
             ("starter_drag_gravity", "drag_2_gravity.py"),
             ("starter_health", "health.py"),
             ("starter_snake_tail", "snake_2_tail.py")]
    for n, (picture, label) in enumerate(picks):
        x, y = 10 + (n % 3) * 315, 10 + (n // 3) * 255
        small = pg.image.load(os.path.join(OUT, picture + ".png"))
        small = pg.transform.smoothscale(small, (300, int(300 * small.get_height() / small.get_width())))
        small = small.subsurface((0, 0, 300, min(small.get_height(), 215)))
        overview.blit(small, (x, y))
        pg.draw.rect(overview, (120, 120, 120), (x, y, 300, small.get_height()), 1)
        text(overview, label, x + 150, y + small.get_height() + 14, 18, (40, 40, 40), center=True)
    pg.image.save(overview, os.path.join(OUT, "starters_overview.png"))
    made.append("starters_overview")
except Exception:
    failed.append("starters_overview")
    traceback.print_exc()


@shot("askcolor", 560, 380)
def _(s):
    picker = g.askcolor("Choose a colour", initialcolor="#ee7933", x=280, y=190, dim=False)
    picker.draw(s)


# ======================================================================
# Fullscreen: plain pygame (stretched, blurry) vs the library (sharp, bars)
# ======================================================================
@shot("fullscreen", 900, 400, bg=(255, 255, 255))
def _(s):
    # A tiny "game" (4:3, like 800 x 600) drawn k times bigger
    def make_game(k):
        game = pg.Surface((round(200 * k), round(150 * k)))
        game.fill(GAME_BG)
        pg.draw.rect(game, (90, 90, 160), game.get_rect(), max(1, round(2 * k)))
        g.Label(round(100 * k), round(30 * k), "My game", font_size=round(26 * k),
                center=True).draw(game)
        g.Button(round(50 * k), round(60 * k), round(100 * k), round(34 * k), "Play",
                 font_size=round(20 * k)).draw(game)
        pg.draw.circle(game, (240, 200, 40), (round(100 * k), round(122 * k)), round(14 * k))
        return game

    monitor = (400, 225)                       # a 16:9 monitor

    def draw_monitor(x, picture, title, notes, good):
        screen_rect = pg.Rect(x, 60, *monitor)
        pg.draw.rect(s, (40, 40, 40), screen_rect.inflate(16, 16), border_radius=8)
        pg.draw.rect(s, (0, 0, 0), screen_rect)
        s.blit(picture, picture.get_rect(center=screen_rect.center))
        pg.draw.rect(s, (40, 40, 40), (screen_rect.centerx - 30, screen_rect.bottom + 8, 60, 14))
        colour = (30, 130, 50) if good else (190, 40, 40)
        text(s, title, screen_rect.centerx, 26, 22, colour, center=True, bold=True)
        for i, line in enumerate(notes):
            text(s, line, x, 318 + i * 24, 18, (40, 40, 40))

    # Plain pygame: the monitor changes to the game's size, then gets
    # stretched back to fill the screen - wrong shape and blurry
    small = pg.transform.smoothscale(make_game(0.5), (100, 75))
    stretched = pg.transform.smoothscale(small, monitor)
    draw_monitor(30, stretched, "Plain pygame FULLSCREEN",
                 ["Stretched to the wrong shape", "Blurry",
                  "Other windows get squashed"], good=False)
    # With the library: same shape, black bars, drawn at the real resolution
    draw_monitor(470, make_game(1.5), "With PygameTkinterGUITools",
                 ["Same shape (black bars at the sides)", "Sharp text and smooth shapes",
                  "Other windows left alone"], good=True)


# Sharp drawing: the same game made 3x bigger two ways (close-up)
@shot("sharp_drawing", 900, 360, bg=(255, 255, 255))
def _(s):
    def make_game(k):
        game = pg.Surface((round(130 * k), round(70 * k)))
        game.fill(GAME_BG)
        g.Label(round(8 * k), round(8 * k), "Score: 10", font_size=round(22 * k)).draw(game)
        pg.draw.circle(game, (240, 200, 40), (round(100 * k), round(42 * k)), round(18 * k))
        pg.draw.line(game, (120, 200, 255), (round(8 * k), round(60 * k)),
                     (round(70 * k), round(36 * k)), max(1, round(2 * k)))
        return game

    blocky = pg.transform.scale(make_game(1), (390, 210))
    sharp = make_game(3)
    for x, picture, title, note, colour in (
            (40, blocky, 'Fullscreen.style = "pixel"', "Made bigger in blocks (retro look, v1.3)",
             (120, 120, 120)),
            (470, sharp, "Sharp drawing (v2.0, the normal look)",
             "Drawn at the screen's real resolution", (30, 130, 50))):
        text(s, title, x + 195, 22, 22, colour, center=True, bold=True)
        s.blit(picture, (x, 55))
        pg.draw.rect(s, (40, 40, 40), (x, 55, 390, 210), 2)
        text(s, note, x + 195, 290, 18, (40, 40, 40), center=True)
    text(s, "Same game, same code - shown 3 times bigger", 450, 325, 18, (90, 90, 90), center=True)

# ======================================================================
# v2.1: game button looks, Switch, Menubutton and rounded menu bars
# ======================================================================

def drawn(widget, s, at=None, held=False):
    """Draw a widget with the pretend mouse at 'at' (and held down if asked)."""
    mouse_pos[0] = at if at is not None else (-100, -100)
    widget.pressed = held
    widget.draw(s)
    widget.pressed = False
    mouse_pos[0] = (-100, -100)


@shot("button_looks", 860, 490, bg=(44, 48, 60))
def _(s):
    white = (255, 255, 255)
    for i, words in enumerate(("normal", "mouse over", "held down")):
        text(s, words, 330 + i * 190, 12, 18, (200, 200, 210), center=True)
    rows = [("Game.Button", 'depth=8', dict(bg=(80, 190, 90), fg=white), "Play"),
            ("Gradient.Button", 'gradient="auto"', dict(bg=(255, 170, 60), fg=white), "Shop"),
            ("Neon.Button", 'glow=True', {}, "Start"),
            ("SciFi.Button", 'corners="cut", detail=True', {}, "DEPLOY"),
            ("Pixel.Button", 'corners="pixel"', dict(bg=(200, 70, 70), fg=white), "LOAD"),
            ("Text.Button", 'bg="", marker=True', {}, "New Game")]
    for row, (style_name, option, colours, words) in enumerate(rows):
        y = 40 + row * 62
        text(s, f'"{style_name}"', 15, y + 6, 18, white, bold=True)
        text(s, option, 15, y + 28, 15, (160, 200, 255))
        for col in range(3):
            x = 245 + col * 190
            b = g.Button(x, y, 170, 46, words, style=style_name, font_size=26, **colours)
            drawn(b, s, at=(x + 85, y + 23) if col else None, held=(col == 2))
    y = 40 + 6 * 62
    text(s, '"Icon.Button"', 15, y + 6, 18, white, bold=True)
    text(s, 'border_radius="circle"', 15, y + 28, 15, (160, 200, 255))
    for col, (sign, colour) in enumerate(((">", (150, 90, 220)), ("||", (150, 90, 220)),
                                          ("X", (220, 70, 70)))):
        x = 300 + col * 190
        b = g.Button(x, y - 2, 50, 50, sign, style="Icon.Button", bg=colour, fg=white,
                     font_size=26)
        drawn(b, s, at=(x + 25, y + 23) if col else None, held=(col == 2))


@shot("switch", 760, 300, bg=(235, 238, 245))
def _(s):
    if pg.display.get_surface() is None:      # an earlier picture closed the window
        pg.display.set_mode((1000, 800))
    dark_text = (30, 30, 40)
    pg.draw.rect(s, (30, 33, 45), (380, 0, 380, 300))
    for col, (fg, dark) in enumerate(((dark_text, False), ((230, 230, 240), True))):
        x = 20 + col * 380
        if dark:
            g.Style().theme_use("dark")
        text(s, "Dark theme" if dark else "Light theme", x, 12, 20, fg, bold=True)
        g.Switch(x, 50, "Off", variable=g.BooleanVar(False), fg=fg, font_size=26).draw(s)
        g.Switch(x + 170, 50, "On", variable=g.BooleanVar(True), fg=fg, font_size=26).draw(s)
        g.Switch(x, 105, "Sound", variable=g.BooleanVar(True), showtext=True, fg=fg,
                 font_size=26).draw(s)
        held = g.Switch(x + 170, 105, "Held", variable=g.BooleanVar(True), fg=fg, font_size=26)
        drawn(held, s, at=(x + 185, 120), held=True)
        g.Switch(x, 165, "Dark mode", variable=g.BooleanVar(dark), fg=fg, font_size=30,
                 on_color=(140, 190, 240), off_color=(70, 80, 160),
                 image=asset("moon.png"), selected_image=asset("sun.png")).draw(s)
        hint = "a moon: click to go dark" if not dark else "a sun: click to go light"
        text(s, "The knob shows the mode you switch TO -", x, 220, 16, fg)
        text(s, hint, x, 242, 16, fg)
        g.Style().reset()


@shot("menubutton", 860, 230, bg=(44, 48, 60))
def _(s):
    # Left: a rounded menu bar, File open
    bar_area = s.subsurface((0, 0, 430, 230))
    root = g.Root(bar_area)
    menubar = g.Menu(root, highlight="pill", arrows=True)
    file_menu = g.Menu(menubar)
    file_menu.add_command(label="New game", accelerator="Ctrl+N")
    file_menu.add_command(label="Save", accelerator="Ctrl+S")
    file_menu.add_separator()
    file_menu.add_command(label="Quit")
    menubar.add_cascade(label="File", menu=file_menu)
    menubar.add_cascade(label="Settings", menu=g.Menu(menubar))
    menubar.add_cascade(label="Help", menu=g.Menu(menubar))
    root.config(menu=menubar)
    menubar.bar_width = 430
    menubar._open_bar_item(0)
    menubar._chain[0]["hover"] = 0
    root.draw(bar_area)
    menubar.close()
    text(s, 'Menu(root, highlight="pill", arrows=True)', 20, 200, 16, (160, 200, 255))
    # Right: a Menubutton with its menu open
    level = g.StringVar("Normal")
    levels = g.Menu(border_radius=8)
    for name in ("Easy", "Normal", "Hard"):
        levels.add_radiobutton(label=name, variable=level, value=name)
    choose = g.Menubutton(480, 40, text="Difficulty", menu=levels, style="Modern.Button",
                          bg=(60, 160, 110), font_size=28)
    choose.open(offset=(0, 0))
    levels._chain[0]["hover"] = 2
    choose.draw(s)
    levels.close()
    g.Menubutton(690, 40, text="Hero", menu=g.Menu(), outline=True, bg=(160, 200, 255),
                 border_width=2, border_radius=8, font_size=28).draw(s)
    text(s, "Menubutton(..., menu=levels)", 480, 200, 16, (160, 200, 255))


print()
print(f"Made {len(made)} pictures in {OUT}")
if failed:
    print(f"{len(failed)} FAILED: {', '.join(failed)}  (send these errors to Claude)")
pg.quit()
