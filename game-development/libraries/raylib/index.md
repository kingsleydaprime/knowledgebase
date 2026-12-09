# raylib (C Games)

## What raylib is

**raylib is a small C library for making games: it opens a window, draws 2D and 3D, plays sound and reads input, with no editor and nothing hidden.** It's written in plain C, so you see exactly what a game does every frame, and it's what many people use to learn how engines work underneath.

## This subject is coming soon

**More is coming.** This subject will build the same two games as [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]], step by step in C. The lessons aren't written yet; this is the plan.

**Rooftop Runner (2D):**

1. **01 — Your first window**: install raylib, compile with `gcc`, draw Ada as a rectangle.
2. **02 — The game loop 1**: `GetFrameTime()` and frame-independent movement.
3. **03 — The game loop 2**: a fixed timestep with an accumulator.
4. **04 — Input and actions**: `IsKeyDown` and `IsKeyPressed` into actions.
5. **05 — Running and gravity**: structs for the player, and the jump arc.
6. **06 — The level as a grid**: reading `level1.txt` into a fixed array.
7. **07 — Collisions 1**: `Rectangle` and `CheckCollisionRecs`.
8. **08 — Collisions 2**: pushing out of the tiles, one axis at a time.
9. **09 — Jumping that feels good**: coyote time, jump buffering, the jump cut.
10. **10 — The camera**: `Camera2D` and a dead zone.
11. **11 — Sprites and animation**: textures and source rectangles.
12. **12 — Goats 1 and 2**: patrol, a state machine, chasing and stomping.
13. **13 — Sound**: `LoadSound`, `PlaySound` and volume.
14. **14 — Screens, menus, the HUD and saving**: modes, text, and a binary save file.
15. **15 — Performance and shipping**: measuring frames, and building for desktop and the web (Emscripten).

**Market Maze (3D):**

16. **16 — Into 3D**: `Camera3D`, drawing cubes and a floor.
17. **17 — Models and lights**: loading glTF models and a simple lighting shader.
18. **18 — A third-person controller**: moving on the ground and a camera that follows.
19. **19 — Collisions in 3D**: boxes, rays and the ground.
20. **20 — Goats that find their way**: A* pathfinding on a grid.
21. **21 — The 3D frame budget and shipping**: draw calls, culling and a release build.

## About this subject

Status: plan only (2026-12-09). Part of [[game-development/libraries/index|Game Libraries]]. The game's rules and pictures are shared with the other two library subjects.
