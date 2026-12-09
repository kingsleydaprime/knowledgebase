# Game Development

## What game development is

**Game development is making video games: designing how they play, then writing the software that draws the world, moves things, runs the characters and responds to the player, dozens of times every second.**

What makes games special as software is the clock. To look smooth, a game must draw a new picture about 60 times a second, which gives it roughly **16 milliseconds** per frame to read the controls, move everything, work out collisions, decide what the enemies do and draw the scene. Every frame, without exception. One slow frame is a visible stutter, so in games the *worst* case is what the player feels. Most of game programming is techniques for fitting a world into that budget: faking things that look right instead of calculating them exactly, skipping anything off screen, and laying out data so the computer can process it fast.

Games pull together almost every other subject in this vault, from graphics and physics to AI, networking and maths. That's also why the skills carry over into simulation, robotics and film.

## What you'll be able to do

By the end you will be able to:
- write a game loop that runs the same on fast and slow computers, with a fixed timestep;
- make a character move, jump and land on tiles, and tune the jump until it feels fair;
- give enemies behaviour with state machines, and decide what happens when characters touch;
- add a camera, animation, sound, menus and saving;
- find out what's slowing a game down, and fix it;
- build a 3D game with a follow camera, a physics engine and enemies that find their way;
- explain how online multiplayer hides the delay between players;
- ship a game, and plan one you can actually finish.

## How this subject works

**This subject teaches every idea once, without any engine,** with pictures and worked numbers. Then you build real games in the tool you choose, and each of those subjects covers every idea here its own way, linking back for the why. It's the same model as [[backend/index|Backend]] and its frameworks.

Every build subject makes the same two games, so you can compare tools: **Rooftop Runner**, a 2D platformer (Ada over Lagos rooftops, puff-puff, goats), and **Market Maze**, a 3D game.

- **Libraries**, where you write the loop yourself: [[game-development/libraries/canvas-threejs/index|Canvas and Three.js (TypeScript)]], [[game-development/libraries/pygame/index|Pygame (Python)]], [[game-development/libraries/raylib/index|raylib (C)]]. See [[game-development/libraries/index|Game Libraries]].
- **Engines**, with an editor and everything built in: [[game-development/engines/godot/index|Godot]], [[game-development/engines/unity/index|Unity]], [[game-development/engines/unreal/index|Unreal]]. See [[game-development/engines/index|Game Engines]].

## Where to start

**Before you start:** basic programming ([[programming-fundamentals/index|Programming Fundamentals]]) and some [[mathematics/04-linear-algebra/index|vectors]]. Read in order: each lesson uses only what came before.

### Foundations

1. [[game-development/01-what-game-development-actually-is|01 — What Game Development Actually Is]]: the 16 ms budget, the jobs in game making, the maths you need, and an honest picture of the industry.
2. [[game-development/02-engines-and-the-game-loop|02 — Engines and the Game Loop]]: the loop every game runs, Entity Component System, and choosing an engine.
3. [[game-development/03-frame-time-and-delta-time|03 — Frame Time and Delta Time]]: moving in units per second, so speed doesn't depend on the screen.
4. [[game-development/04-the-fixed-timestep|04 — The Fixed Timestep]]: the accumulator, the spiral of death, and interpolation.

### A 2D game, idea by idea

5. [[game-development/05-input-and-actions|05 — Input and Actions]]: keys into actions; held, pressed and released.
6. [[game-development/06-movement-and-gravity|06 — Movement and Gravity]]: velocity, acceleration, and the jump arc by formula and by step.
7. [[game-development/07-tile-maps|07 — Tile Maps]]: a level as a grid, and pixel-to-tile maths.
8. [[game-development/08-collision-detection|08 — Collision Detection]]: the box-overlap test.
9. [[game-development/09-collision-response|09 — Collision Response]]: pushing out one axis at a time, landing, and tunnelling.
10. [[game-development/10-game-feel|10 — Game Feel]]: coyote time, jump buffering and the jump cut.
11. [[game-development/11-cameras|11 — Cameras]]: following with a dead zone, and clamping.
12. [[game-development/12-sprites-and-animation|12 — Sprites and Animation]]: sprite sheets and picking the frame.
13. [[game-development/13-enemy-state-machines|13 — Enemy State Machines]]: patrol, chase, and hysteresis.
14. [[game-development/14-character-collisions|14 — Character Collisions]]: stomp or hurt, collectables and goals.
15. [[game-development/15-game-audio|15 — Game Audio]]: buses, decibels and the autoplay rule.
16. [[game-development/16-game-states-and-menus|16 — Game States and Menus]]: the game's screens as a state machine, and the HUD.
17. [[game-development/17-saving-progress|17 — Saving Progress]]: versioned saves that survive updates and corruption.
18. [[game-development/18-performance-and-the-frame-budget|18 — Performance and the Frame Budget]]: measuring frames, culling and garbage.
19. [[game-development/19-shipping-a-game|19 — Shipping a Game]]: release builds, itch.io and a pre-release check.

### A 3D game, idea by idea

20. [[game-development/20-space-and-transforms|20 — Space and Transforms]]: three numbers and a turn; vectors, rotating about y, and parent and child objects.
21. [[game-development/21-the-3d-rendering-pipeline|21 — The 3D Rendering Pipeline]]: from a corner in the world to a pixel on the screen, and Lambert lighting.
22. [[game-development/22-3d-cameras-and-character-controllers|22 — 3D Cameras and Character Controllers]]: a follow camera with damping, and moving relative to the camera.
23. [[game-development/23-graphics-for-games-1-the-3d-frame-budget|23 — Graphics for Games 1: The 3D Frame Budget]]: CPU or GPU, draw calls, culling and level of detail.
24. [[game-development/24-graphics-for-games-2-shaders-and-tricks|24 — Graphics for Games 2: Shaders and Tricks]]: shaders, shadow maps, and the fakes that make a scene look lit.
25. [[game-development/25-game-physics|25 — Game Physics]]: stable integration, push-out, and fast objects passing through walls.
26. [[game-development/26-physics-engines|26 — Physics Engines]]: bodies and colliders, the physics step, and when to use an engine.
27. [[game-development/27-game-ai-1-pathfinding|27 — Game AI 1: Pathfinding]]: breadth-first search and A* on a grid.
28. [[game-development/28-game-ai-2-behaviour-trees-and-utility|28 — Game AI 2: Behaviour Trees and Utility]]: deciding what to do, and why a perfect opponent isn't fun.

### Beyond one player

29. [[game-development/29-multiplayer-and-networking|29 — Multiplayer and Networking]]: hiding the delay between players by predicting, smoothing and correcting.
30. [[game-development/30-tools-and-production|30 — Tools and Production]]: getting art and levels into the game, fast iteration, and keeping scope small.
31. [[game-development/31-getting-started|31 — Getting Started]]: the ladder from Pong upward, game jams, and what to skip.

## Engines

- [[game-development/engines/from-scratch|From scratch]]: building your own engine, layer by layer, and an honest look at whether that's really what you want to do.

## Practice

- **Do a game jam:** make one finished game in 48 hours. It tests keeping things small, finishing, and whether you enjoy it, all for the price of a weekend.
- [[game-development/projects|Projects]]: graded tasks, from Pong upward.
- [[game-development/interview/index|Game development interview prep]].

## Key ideas to remember

1. **The slowest frame is what players feel.** → [[game-development/01-what-game-development-actually-is|01]]
2. **Believable at full speed beats correct.** Game physics fakes reality rather than simulating it. → [[game-development/25-game-physics|25]]
3. **Building an engine while believing you're building a game** is the most common way an ambitious first project dies. → [[game-development/01-what-game-development-actually-is|01]]
4. **Run the game's logic in fixed time steps,** separately from drawing, so it behaves the same on every computer. → [[game-development/02-engines-and-the-game-loop|02]]
5. **Find out whether the processor or the graphics card is the bottleneck before optimising.** Guessing wrong wastes days. → [[game-development/23-graphics-for-games-1-the-3d-frame-budget|23]]
6. **Don't use realistic physics for the player character.** Good controls are designed, not simulated. → [[game-development/25-game-physics|25]]
7. **Never trust the player's computer in multiplayer.** The server decides; each player's game predicts. → [[game-development/29-multiplayer-and-networking|29]]
8. **Estimate your game, then cut it to a third.** A finished Pong online beats an unfinished RPG on your laptop. → [[game-development/31-getting-started|31]]

## Related

These courses go deeper into what games use:

- [[computer-graphics/index|Computer Graphics]]: drawing 3D worlds, including [[computer-graphics/28-the-transform-pipeline|transforms]].
- [[gpu-and-parallel-computing/index|GPU and Parallel Computing]]: shaders and graphics cards.
- [[computer-architecture/index|Computer Architecture]]: why data layout makes games fast.
- [[networking/index|Networking]]: the internet underneath multiplayer.
- [[dsa/index|Data Structures and Algorithms]]: pathfinding and the trees used to find collisions quickly.
- [[robotics/05-rigid-body-transforms|Rigid Body Transforms]]: rotations in 3D.

---

## About this course

- **Shape (2026-12-09):** the engine-free core of the game-development subjects, like [[backend/index|Backend]] for its frameworks. Lessons 03–19 were written on 2026-12-09 alongside Rooftop Runner and 20–31 alongside Market Maze; 01–02 were brought to the lesson standard the same day. The August 2026 notes (graphics, physics, AI, multiplayer, production, getting started) were rewritten into 23–25 and 28–31.
- **Pictures:** `scripts/diagrams/gamedev.py` (2D) and `scripts/diagrams/gamedev3d.py` (3D) run the game's rules (the loop, the jump, tiles, coyote time, the camera, the goat, the market, A*) and assert every number the lessons and quizzes print before drawing.
- **Where it came from:** the August notes are from reference sources, checked against the [roadmap.sh game developer roadmap](https://roadmap.sh/game-developer) and Glenn Fiedler's *Fix Your Timestep!*. The author hasn't shipped a commercial game, so treat the industry section in note 01 as reported, not lived.
