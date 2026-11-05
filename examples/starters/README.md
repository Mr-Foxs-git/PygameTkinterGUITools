# Starter examples

Each file shows **one** game feature in as few lines as possible. They all
use the same game loop as [`../_template.py`](../_template.py), and the
pictures, maps and sounds in [`../assets/`](../assets/).

Run one, read the lines under `# >>>`, then try the "Try:" idea in its top
comment. Files with a number are steps: each step adds a few lines (marked
`NEW`) to the one before.

| Starter | Shows | Find out more (PowerPoint / Student Guide / full example) |
|---|---|---|
| `tiled_1_map.py` | Load a Tiled map and draw it (no camera) | "Building levels in Tiled" / 6 "Tiled levels" / `tiled_example.py` |
| `tiled_2_player_walls.py` | + a player at `player_spawn`, walls from `collision` objects | "Building levels in Tiled" / 6 "Tiled levels" / `tiled_example.py` |
| `tiled_3_camera.py` | + a camera that follows the player | "Sprites, levels and cameras" / 6 "Camera tricks" / `tiled_example.py` |
| `move_sprite.py` | Move a sprite with the arrow keys | "Keyboard, mouse and sound" / 5 "Pressed or held?" / `sprite_example.py` |
| `animation.py` | Walk / idle animation from a sprite sheet | "Sprites, levels and cameras" / 6 "Sprite sheets" / `animator_example.py` |
| `platformer_1_gravity.py` | Gravity, floors and jumping | "Movement and enemies" / 6 "Platformer movement" / `platformer_example.py` |
| `collect_coins.py` | Touch coins to collect them, a score | "Sprites, levels and cameras" / 6 "Sprites" / `sprite_example.py` |
| `sound.py` | Play a sound on a key press | "Keyboard, mouse and sound" / 5 "Sound effects" / `keyboard_sound_example.py` |
| `drag_1_from_menu.py` | Drag items out of a menu, drop them anywhere | "Movement and enemies" / 6 "Drag and drop inventory" / `drag_grid_example.py` |
| `drag_2_gravity.py` | + dropped items fall and stack | "Movement and enemies" / 6 "Platformer movement" / `drag_grid_example.py` |
| `timer.py` | Do something later, a countdown | "Bigger games" / 8 "Timers" / `scenes_example.py` |
| `health.py` | Health shown as hearts | "Combat and effects" / 7 "Hearts" / `hearts_example.py` |
| `save_high_score.py` | Save a high-score table | "Bigger games" / 8 "Saving and high scores" / `snake_example.py` |
| `snake_1_move.py` | A snake head moving on a grid | "Combat and effects" / 7 "Snake" / `snake_example.py` |
| `snake_2_tail.py` | + a tail, apples and game over | "Combat and effects" / 7 "Snake" / `snake_example.py` |

In your own game, put `PygameTkinterGUITools.py` next to your game file and
delete the `sys.path.insert(...)` line - it is only there because these files
are two folders away from the library.
