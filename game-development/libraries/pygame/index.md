# Pygame (Python Games)

## What Pygame is

**Pygame is a Python library for making 2D games: it opens a window, draws pictures, plays sounds and reads the keyboard, and leaves the rest of the game to you.** It's been around since 2000, and a great many people wrote their first game in it.

## This subject is coming soon

**More is coming.** This subject will build the same two games as [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]], step by step in Python. The lessons aren't written yet; this is the plan.

**Rooftop Runner (2D):**

1. **01 — Your first window**: install with `pip`, open a 640 × 352 window and draw Ada as a box.
2. **02 — The game loop 1**: `pygame.time.Clock` and the time each frame takes.
3. **03 — The game loop 2**: a fixed timestep with an accumulator.
4. **04 — Input and actions**: key events into actions, held and pressed.
5. **05 — Running and gravity**: velocity, acceleration and the jump arc.
6. **06 — The level as a grid**: reading `level1.txt` into tiles.
7. **07 — Collisions 1**: `pygame.Rect` and boxes that overlap.
8. **08 — Collisions 2**: pushing out of the tiles, one axis at a time.
9. **09 — Jumping that feels good**: coyote time, jump buffering, the jump cut.
10. **10 — The camera**: a dead zone and drawing the world offset.
11. **11 — Sprites and animation**: cutting frames from the sprite sheet.
12. **12 — Goats 1 and 2**: patrol, a state machine, chasing and stomping.
13. **13 — Sound**: `pygame.mixer`, channels and volume.
14. **14 — Screens, menus, the HUD and saving**: modes, text, and a JSON save.
15. **15 — Performance and shipping**: profiling with `cProfile`, and packaging the game (pygbag for the web, PyInstaller for desktop).

**Market Maze (3D):** Pygame has no 3D drawing of its own. The plan is a smaller 3D part: a raycaster (the technique behind the first 3D shooters) built in Pygame, or the same game using a Python 3D library such as Ursina. Decided when this part is written.

## About this subject

Status: plan only (2026-12-09). Part of [[game-development/libraries/index|Game Libraries]]. The game's rules and pictures are shared with the other two library subjects.
