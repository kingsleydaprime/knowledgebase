# raylib (C Games)

## What raylib is

**raylib is a small C library for making games: it opens a window, draws 2D and 3D, plays sound and reads input, with no editor and nothing hidden.** It's written in plain C, so you see exactly what a game does every frame, and it's what many people use to learn how engines work underneath.

## The lessons

This subject builds the same two games as [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]], the raylib way, in C. Lessons 01–19 are written (set-up, first window, delta time, fixed timestep, input actions, running and gravity, the level as a grid, collisions, jumping that feels good, camera, sprites, goats, sound, screens, saving, performance and shipping — the complete Rooftop Runner); lessons 20–31 are written (into 3D, transforms with raymath, the market as a grid, models/materials/lights, third-person camera, camera-relative movement, colliding with stalls, crates with your own physics, goats that find their way, the shopping list and the clock, the 3D frame budget and shipping — the complete Market Maze). The ideas behind each step are taught once in [[game-development/index|Game Development]].

### Rooftop Runner (2D)

1. [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|01 — Installing a C Compiler and raylib]]: Installing everything and checking it runs.
2. [[game-development/libraries/raylib/02-your-first-window|02 — Your First Window]]: Opening a 640 × 352 window and drawing the sky and Ada as a box.
3. [[game-development/libraries/raylib/03-the-game-loop-1|03 — The Game Loop 1: Frames and Delta Time]]: Timing each frame and moving in pixels per second, not per frame.
4. [[game-development/libraries/raylib/04-the-game-loop-2|04 — The Game Loop 2: A Fixed Timestep]]: An accumulator, so the game always moves in steps of exactly 1/60 s.
5. [[game-development/libraries/raylib/05-input-and-actions|05 — Input and Actions]]: Turning keys into actions, held and pressed.
6. [[game-development/libraries/raylib/06-running-and-gravity|06 — Running and Gravity]]: Velocity, acceleration, and the jump arc.
7. [[game-development/libraries/raylib/07-the-level-as-a-grid|07 — The Level as a Grid]]: Reading `level1.txt` into tiles, and pixel-to-tile maths.
8. [[game-development/libraries/raylib/08-collisions-1|08 — Collisions 1: Boxes That Overlap]]: The box-overlap test every 2D game uses.
9. [[game-development/libraries/raylib/09-collisions-2|09 — Collisions 2: Pushing Out of the Tiles]]: Moving one axis at a time, and landing.
10. [[game-development/libraries/raylib/10-jumping-that-feels-good|10 — Jumping That Feels Good]]: Coyote time, jump buffering and the jump cut.
11. [[game-development/libraries/raylib/11-the-camera|11 — The Camera]]: Following Ada with a dead zone, and clamping to the level.
12. [[game-development/libraries/raylib/12-sprites-and-animation|12 — Sprites and Animation]]: Cutting frames from Ada's sprite sheet and picking the right one.
13. [[game-development/libraries/raylib/13-goats-1|13 — Goats 1: Patrol]]: An enemy that walks and turns at edges and walls.
14. [[game-development/libraries/raylib/14-goats-2|14 — Goats 2: Chasing and Stomping]]: A state machine, and who wins when Ada and a goat touch.
15. [[game-development/libraries/raylib/15-sound-and-volume|15 — Sound and Volume]]: Sound effects, music, and volume in decibels.
16. [[game-development/libraries/raylib/16-screens-menus-and-the-hud|16 — Screens, Menus and the HUD]]: The game's modes as a state machine, and text on screen.
17. [[game-development/libraries/raylib/17-saving-progress|17 — Saving Progress]]: A versioned save file that survives updates and corruption.
18. [[game-development/libraries/raylib/18-performance|18 — Performance]]: Measuring frames, and drawing only what is on screen.
19. [[game-development/libraries/raylib/19-shipping-rooftop-runner|19 — Shipping Rooftop Runner]]: A release build for desktop, a web build with Emscripten, and an itch.io page.

### Market Maze (3D)

20. [[game-development/libraries/raylib/20-into-3d|20 — Into 3D: Camera3D]]: A 3D camera, a box drawn in 3D, and the fixed loop.
21. [[game-development/libraries/raylib/21-transforms-with-raymath|21 — Transforms with raymath]]: Vectors, turning about y, and parent transforms with raymath.
22. [[game-development/libraries/raylib/22-the-market-as-a-grid|22 — The Market as a Grid]]: Building the market from `market.txt`.
23. [[game-development/libraries/raylib/23-models-materials-and-lights|23 — Models, Materials and Lights]]: Meshes, a lighting shader, and shadows.
24. [[game-development/libraries/raylib/24-a-third-person-camera|24 — A Third-Person Camera]]: A follow camera eased into place, the same at any frame rate.
25. [[game-development/libraries/raylib/25-moving-relative-to-the-camera|25 — Moving Relative to the Camera]]: WASD relative to the camera, and facing the way you walk.
26. [[game-development/libraries/raylib/26-colliding-with-stalls|26 — Colliding with Stalls]]: A circle pushed out of boxes, and sliding round corners.
27. [[game-development/libraries/raylib/27-crates-with-your-own-physics|27 — Crates with Your Own Physics]]: Simple falling, bouncing crates, since raylib has no physics engine.
28. [[game-development/libraries/raylib/28-goats-that-find-their-way|28 — Goats That Find Their Way]]: A* on the market grid, re-planned twice a second.
29. [[game-development/libraries/raylib/29-the-shopping-list-and-the-clock|29 — The Shopping List and the Clock]]: The round's rules, the goat's behaviour tree, and the HUD.
30. [[game-development/libraries/raylib/30-the-3d-frame-budget|30 — The 3D Frame Budget]]: Measuring frames, and drawing 63 stalls with instancing.
31. [[game-development/libraries/raylib/31-shipping-market-maze|31 — Shipping Market Maze]]: Desktop and web builds, and an itch.io page.

## About this subject

Status: lessons 01–31 written 2026-12-12 (batch 1: first window, delta time, fixed timestep, input, running and gravity, level as a grid; batch 2: collisions, feel, camera, sprites, goats, sound, screens, saving, performance, shipping — the complete Rooftop Runner; batch 3: into 3D, transforms, the market grid, models/lights, follow camera, camera-relative movement, stall collision, crates, A* goats, the round, instancing, shipping — the complete Market Maze), not run by him. Part of [[game-development/libraries/index|Game Libraries]]. The game's rules and pictures are shared with the other two library subjects.
