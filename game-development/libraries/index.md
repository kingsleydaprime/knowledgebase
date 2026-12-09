---
subject_group: true
---

# Game Libraries

## What this group is

**These subjects build games in plain code, with a small library for drawing and sound instead of a full engine.** There's no editor and no scene tree: you write the game loop, the physics and the collisions yourself, so you see every part of a game working. That's why they come before the [[game-development/engines/index|engines]]: once you've written a camera or a jump yourself, the engine's version is easy to read.

All three build the same two games, so you can put any two side by side:

1. **Rooftop Runner**, a 2D platformer. Ada runs and jumps across Lagos rooftops, collects puff-puff, stomps the goats that guard the roofs, and reaches the flag. It covers the game loop, input, gravity, tile collisions, jump feel, the camera, animation, enemies, sound, menus, saving, performance and shipping.
2. **Market Maze**, a 3D game. Find everything on the shopping list in a 3D market before it closes, while the goats get in the way. It covers 3D space, the camera, meshes and lights, a physics engine, pathfinding and the 3D frame budget.

## The subjects

- [[game-development/libraries/canvas-threejs/index|Canvas and Three.js (TypeScript Games)]]: the browser's canvas for 2D and Three.js for 3D. Nothing to install but Node, and the game ships straight to the web. Start here if you don't mind which language.
- [[game-development/libraries/pygame/index|Pygame (Python Games)]]: Python, the easiest language to start in. Excellent for 2D; its 3D part is smaller, because Pygame doesn't draw 3D itself.
- [[game-development/libraries/raylib/index|raylib (C Games)]]: C, close to how engines are built underneath, with real 2D and 3D drawing. You manage your own memory.

## What they share

- **The rules are the same in every language.** Gravity, the jump arc, coyote time, the camera's dead zone and the goat's state machine use the same numbers everywhere, so the pictures in [[game-development/index|Game Development]]'s `images/` folder serve all three subjects.
- **The level and the sprite sheet are shared files**, downloadable from `game-development/data/` (see each subject's first lessons).
- **The theory lives in [[game-development/index|Game Development]].** These subjects link to it rather than repeating it.

## About this group

Set up 2026-12-09. Same model as [[backend/frameworks/index|the backend frameworks]] and [[game-development/engines/index|the engines]]: each subject teaches the same course the way its tool does it.
