# Canvas and Three.js (TypeScript Games)

## What this subject is

**This subject builds two complete games in TypeScript, from an empty folder to a game anyone can play on itch.io: a 2D platformer drawn on the browser's canvas, then a 3D game drawn with Three.js.** You write the game loop, the physics, the collisions and the enemies yourself, one lesson at a time, so by the end nothing in a game is a mystery.

The browser is a good place to learn games: there's nothing to install but Node, every computer and phone already runs your game, and shipping it is uploading a zip.

## What you'll build

1. **Rooftop Runner** (lessons 01–18), a 2D platformer. Ada runs and jumps across Lagos rooftops, collects puff-puff, stomps the goats that guard the roofs, and reaches the green flag. One level, three lives, a timer, sound, menus, a save file, and a page on itch.io.
2. **Market Maze** (lessons 19 onwards, coming next), a 3D game in Three.js. Find everything on the shopping list in a 3D market before it closes, while goats find their way to you.

By the end you'll be able to:

- write a game loop that runs the same on a 60 Hz laptop and a 144 Hz monitor;
- make a character run, jump and land on tiles without sinking into them or getting stuck on corners;
- tune a jump until it feels fair, with coyote time, jump buffering and a variable jump height;
- give enemies simple behaviour with a state machine;
- add a camera, animation, sound, menus and a save file;
- measure a frame against its 16.67 ms budget, and ship the game to the web.

## Before you start

- **TypeScript or JavaScript basics:** variables, functions, objects, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]].
- **Node 22.18 or later** (it runs `.ts` files directly; the lessons were written against Node 26) and npm.
- **The theory is in [[game-development/index|Game Development]].** Read its notes 01 and 02 first: what game development is, and the game loop. The lessons link to the rest when they need it.

## The lessons

### Rooftop Runner (2D)

1. [[game-development/libraries/canvas-threejs/01-your-first-frame|01 — Your First Frame]]: a Vite project, a 640 × 352 canvas, and Ada as a blue box.
2. [[game-development/libraries/canvas-threejs/02-the-game-loop-1|02 — The Game Loop 1: Frames and Delta Time]]: `requestAnimationFrame`, and moving in pixels per second instead of per frame.
3. [[game-development/libraries/canvas-threejs/03-the-game-loop-2/index|03 — The Game Loop 2: a Fixed Timestep]]: the accumulator, so the game moves in exact 1/60 s steps.
4. [[game-development/libraries/canvas-threejs/04-input-and-actions/index|04 — Input and Actions]]: keys become actions, held and pressed.
5. [[game-development/libraries/canvas-threejs/05-running-and-gravity/index|05 — Running and Gravity]]: velocity, acceleration, and the jump arc.
6. [[game-development/libraries/canvas-threejs/06-the-level-as-a-grid/index|06 — The Level as a Grid]]: the level as text, tiles, and pixel-to-tile maths.
7. [[game-development/libraries/canvas-threejs/07-collisions-1/index|07 — Collisions 1: Boxes That Overlap]]: the overlap test every 2D game uses.
8. [[game-development/libraries/canvas-threejs/08-collisions-2/index|08 — Collisions 2: Pushing Out of the Tiles]]: moving one axis at a time, and landing.
9. [[game-development/libraries/canvas-threejs/09-jumping-that-feels-good/index|09 — Jumping That Feels Good]]: coyote time, jump buffering and the jump cut.
10. [[game-development/libraries/canvas-threejs/10-the-camera/index|10 — The Camera]]: following Ada with a dead zone.
11. [[game-development/libraries/canvas-threejs/11-sprites-and-animation/index|11 — Sprites and Animation]]: a sprite sheet, and picking the frame.
12. [[game-development/libraries/canvas-threejs/12-goats-1/index|12 — Goats 1: Patrol]]: an enemy that walks and turns.
13. [[game-development/libraries/canvas-threejs/13-goats-2/index|13 — Goats 2: Chasing and Stomping]]: a state machine, and who wins a collision.
14. [[game-development/libraries/canvas-threejs/14-sound-and-volume/index|14 — Sound and Volume]]: Web Audio, buses and decibels.
15. [[game-development/libraries/canvas-threejs/15-screens-menus-and-the-hud/index|15 — Screens, Menus and the HUD]]: the game's modes as a state machine.
16. [[game-development/libraries/canvas-threejs/16-saving-progress/index|16 — Saving Progress]]: a versioned save that survives updates and corruption.
17. [[game-development/libraries/canvas-threejs/17-performance/index|17 — Performance]]: measuring frames, and drawing only what's on screen.
18. [[game-development/libraries/canvas-threejs/18-shipping-rooftop-runner|18 — Shipping Rooftop Runner]]: a build, a zip, and a page on itch.io.

### Market Maze (3D)

Coming next: into 3D with Three.js, transforms and the scene graph, meshes and lights, models, a third-person controller, a physics engine, pathfinding goats, the 3D frame budget, and shipping.

## The project's files

Each lesson that adds a module has a **lab**: its TypeScript file and a test, run with Node's test runner. The browser part (`main.ts`) is shown in pieces as it grows, and whole in lesson 18. The level and Ada's sprite sheet are in [`game-development/data/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/data).

## Related

- [[game-development/index|Game Development]]: the theory these lessons put into practice.
- [[game-development/libraries/index|Game Libraries]]: the same games in Pygame and raylib.
- [[game-development/engines/index|Game Engines]]: the same games in Godot, Unity and Unreal.

## About this subject

Written 2026-12-09, lessons 01–18 (Rooftop Runner). The labs and the browser game haven't been run yet; each lesson says so under "About this lesson", and they're listed in `labs/README.md`. Pictures come from `scripts/diagrams/gamedev.py`, which runs the game's rules in Python and asserts every number the lessons print.
