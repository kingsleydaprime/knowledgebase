# Pygame (Python Games)

## What Pygame is

**Pygame is a Python library for making 2D games: it opens a window, draws pictures, plays sounds and reads the keyboard, and leaves the rest of the game to you.** It's been around since 2000, and a great many people wrote their first game in it.

## The lessons

This subject builds the same two games as [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]], the Pygame way, in Python. All 27 lessons are written (all 27 written; the run queue was run 2026-12-12 at his call — lessons 02–18 and 20–26 are run and their rows cleared, while 01 (set-up on each system) and 19/27 (play the shipped builds, upload to itch.io) stay listed in `labs/README.md`): set-up, first window, the loop twice, input, gravity, the level as a grid, collisions, jump feel, camera, sprites, goats, sound, screens, saving, performance, and shipping — then Market Maze as a raycaster: casting rays, the market grid, walls in perspective, turning and walking, colliding with stalls, goats that find their way, the shopping list and the clock, and shipping. The ideas behind each step are taught once in [[game-development/index|Game Development]].

### Rooftop Runner (2D)

1. [[game-development/libraries/pygame/01-installing-python-and-pygame|01 — Installing Python and Pygame]]: Installing everything and checking it runs.
2. [[game-development/libraries/pygame/02-your-first-window|02 — Your First Window]]: Opening a 640 × 352 window and drawing the sky and Ada as a box.
3. [[game-development/libraries/pygame/03-the-game-loop-1|03 — The Game Loop 1: Frames and Delta Time]]: Timing each frame and moving in pixels per second, not per frame.
4. [[game-development/libraries/pygame/04-the-game-loop-2|04 — The Game Loop 2: A Fixed Timestep]]: An accumulator, so the game always moves in steps of exactly 1/60 s.
5. [[game-development/libraries/pygame/05-input-and-actions|05 — Input and Actions]]: Turning keys into actions, held and pressed.
6. [[game-development/libraries/pygame/06-running-and-gravity|06 — Running and Gravity]]: Velocity, acceleration, and the jump arc.
7. [[game-development/libraries/pygame/07-the-level-as-a-grid|07 — The Level as a Grid]]: Reading `level1.txt` into tiles, and pixel-to-tile maths.
8. [[game-development/libraries/pygame/08-collisions-1|08 — Collisions 1: Boxes That Overlap]]: The box-overlap test every 2D game uses.
9. [[game-development/libraries/pygame/09-collisions-2|09 — Collisions 2: Pushing Out of the Tiles]]: Moving one axis at a time, and landing.
10. [[game-development/libraries/pygame/10-jumping-that-feels-good|10 — Jumping That Feels Good]]: Coyote time, jump buffering and the jump cut.
11. [[game-development/libraries/pygame/11-the-camera|11 — The Camera]]: Following Ada with a dead zone, and clamping to the level.
12. [[game-development/libraries/pygame/12-sprites-and-animation|12 — Sprites and Animation]]: Cutting frames from Ada's sprite sheet and picking the right one.
13. [[game-development/libraries/pygame/13-goats-1|13 — Goats 1: Patrol]]: An enemy that walks and turns at edges and walls.
14. [[game-development/libraries/pygame/14-goats-2|14 — Goats 2: Chasing and Stomping]]: A state machine, and who wins when Ada and a goat touch.
15. [[game-development/libraries/pygame/15-sound-and-volume|15 — Sound and Volume]]: Sound effects, music, and volume in decibels.
16. [[game-development/libraries/pygame/16-screens-menus-and-the-hud|16 — Screens, Menus and the HUD]]: The game's modes as a state machine, and text on screen.
17. [[game-development/libraries/pygame/17-saving-progress|17 — Saving Progress]]: A versioned save file that survives updates and corruption.
18. [[game-development/libraries/pygame/18-performance|18 — Performance]]: Measuring frames, and drawing only what is on screen.
19. [[game-development/libraries/pygame/19-shipping-rooftop-runner|19 — Shipping Rooftop Runner]]: Packaging the game with pygbag for the web and PyInstaller for desktop, and an itch.io page.

### Market Maze (3D)

Pygame has no 3D drawing of its own, so Market Maze here is a **raycaster**: a first-person 3D view drawn from the flat market map, the technique behind the first 3D shooters. (A Python 3D library such as Ursina is the other way to build this game in Python — the raycaster keeps it in the same flat-grid world as Rooftop Runner.)

20. [[game-development/libraries/pygame/20-into-3d-casting-rays|20 — Into 3D: Casting Rays]]: How a raycaster draws a 3D view from a flat grid, the trick behind the first 3D shooters.
21. [[game-development/libraries/pygame/21-the-market-as-a-grid|21 — The Market as a Grid]]: Reading `market.txt` into a grid of stalls and walkways.
22. [[game-development/libraries/pygame/22-walls-in-perspective|22 — Walls in Perspective]]: One ray per column of the screen, and wall height from distance.
23. [[game-development/libraries/pygame/23-turning-and-walking|23 — Turning and Walking]]: Turning with the arrow keys and walking forward along the view.
24. [[game-development/libraries/pygame/24-colliding-with-stalls|24 — Colliding with Stalls]]: Stopping at stalls and sliding along them.
25. [[game-development/libraries/pygame/25-goats-that-find-their-way|25 — Goats That Find Their Way]]: A* on the market grid, and goats drawn as sprites in the 3D view.
26. [[game-development/libraries/pygame/26-the-shopping-list-and-the-clock|26 — The Shopping List and the Clock]]: The round's rules, the goat's behaviour tree, and the HUD.
27. [[game-development/libraries/pygame/27-shipping-market-maze|27 — Shipping Market Maze]]: Packaging the 3D game and putting it on itch.io.

## About this subject

Status: lessons 01–27 written 2026-12-12 (batch 1: window, loops, input, gravity, level grid; batch 2: collisions, feel, camera, sprites, goats, sound, screens, saving, performance, shipping — the complete Rooftop Runner; batch 3: the raycaster Market Maze, 20–27), not run by him. Part of [[game-development/libraries/index|Game Libraries]]. The game's rules and pictures are shared with the other two library subjects.
