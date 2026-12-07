"""
Try the SHARP DRAWING prototype on any example, without changing the
real library.

Run from Visual Studio or a terminal, e.g.:
    python try_example.py button_example
    python try_example.py tiled_example full      (start fullscreen)

F11 = fullscreen on / off, Escape = quit.
Every 3 seconds the console shows how long each frame takes to draw
(under 16 ms = 60 frames a second).
"""
import os
import sys
import time
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                      # the prototype library comes first
import pygame as pg
import PygameTkinterGUITools as T             # loads the prototype

name = sys.argv[1] if len(sys.argv) > 1 else "button_example"
start_full = len(sys.argv) > 2 and sys.argv[2] == "full"
example = os.path.join(HERE, "..", "examples", name if name.endswith(".py") else name + ".py")

# Start fullscreen if asked
real_set_mode = pg.display.set_mode
first = [True]
def set_mode(size=(0, 0), flags=0, *args):
    if start_full and first[0]:
        flags |= pg.FULLSCREEN
    first[0] = False
    return real_set_mode(size, flags, *args)
pg.display.set_mode = set_mode

# F11 and Escape for every example
real_get = pg.event.get
def get(*args, **kwargs):
    events = real_get(*args, **kwargs)
    for e in events:
        if e.type == pg.KEYDOWN and e.key == pg.K_F11:
            T.Fullscreen.toggle()
        if e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE:
            events.append(pg.event.Event(pg.QUIT))
    return events
pg.event.get = get

# Time how long drawing takes (not counting the wait for 60 FPS)
RealClock = pg.time.Clock
times = {"work": 0.0, "frames": 0, "last": None, "report": time.perf_counter()}
class TimingClock:
    def __init__(self):
        self.clock = RealClock()
    def tick(self, fps=0):
        now = time.perf_counter()
        if times["last"] is not None:
            times["work"] += now - times["last"]
            times["frames"] += 1
        result = self.clock.tick(fps)
        times["last"] = time.perf_counter()
        if times["last"] - times["report"] > 3 and times["frames"]:
            print(f"{times['work'] / times['frames'] * 1000:.1f} ms per frame "
                  f"(scale {T.Fullscreen.scale():.2f})")
            times.update(work=0.0, frames=0, report=times["last"])
        return result
    def __getattr__(self, attr):
        return getattr(self.clock, attr)
pg.time.Clock = TimingClock

os.chdir(os.path.dirname(example))
runpy.run_path(example, run_name="__main__")
