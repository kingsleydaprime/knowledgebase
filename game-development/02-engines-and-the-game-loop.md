---
id: eb5c15ca-84be-4bdb-8de3-27085459657d
---

# Engines and the Game Loop

**A game engine is ready-made software that handles the hard common parts of a game, and the game loop is the cycle every game repeats many times a second: read the player's input, update the world, draw the picture.**

## Before you start
<!-- bite: e35b42cc-ba59-4055-9c6d-1814d19c974d -->

You've done [[game-development/01-what-game-development-actually-is|What Game Development Actually Is]].

After this lesson you will be able to:

- write the game loop in three lines and say what each does;
- say why games run their physics in fixed steps (the next two lessons go deeper);
- explain the Entity Component System and why games use it;
- choose between Unity, Unreal and Godot, or a library.

## What engines and the game loop are
<!-- bite: a7699dd6-df4b-43d1-aebb-ad32c03b4c4b -->

Every game has 16.67 ms to make each frame. But what does it actually do in that time, over and over? And who writes that part: you, or an engine? Unity and Godot are engines: they handle drawing, sound and physics, so you can focus on the game itself. Every game on your phone, from a puzzle game to FIFA, runs this loop.

![The game loop: read input, update the world, draw the picture, then round again about 60 times a second](images/gd-game-loop.svg)

## The loop
<!-- bite: 47561010-7e71-45af-8a2d-01a4c1f419d9 -->

Every game is this, forever:

```text
while running:
    process_input()
    update(dt)        # advance the simulation
    render()
```

**That's the whole architecture.** Everything else is detail inside `update` and `render`.

It is a fundamentally different shape from most software in this vault. A [[backend/index|backend]] is **reactive** — it sleeps until a request arrives. A game is **proactive** — it runs continuously whether or not anything happened, because the world must be redrawn regardless.

## The timestep problem
<!-- bite: 5ecd05db-1854-43df-bd50-990d0ad6fca7 -->

Naively, `dt` is the time the last frame took. This breaks immediately.

**Variable timestep** — `update(actual_frame_time)`:
- ✓ Smooth, always in sync with real time
- ✗ **Physics becomes non-deterministic.** The same inputs on two machines produce different results
- ✗ Large `dt` after a hitch causes **tunnelling** — an object moves so far in one step it passes through a wall without ever intersecting it

**Fixed timestep** — always `update(1/60)`:
- ✓ Deterministic, stable, reproducible. Essential for replays, networking and debugging
- ✗ Drifts from real time if frames take longer than the step

**The standard solution — accumulate:**

```text
accumulator += frame_time
while accumulator >= FIXED_DT:
    update(FIXED_DT)          # may run 0, 1, or several times
    accumulator -= FIXED_DT
render(accumulator / FIXED_DT)    # interpolate between the last two states
```

Physics runs at a fixed rate; rendering runs as fast as it can and **interpolates** between the two most recent simulation states so motion looks smooth at any refresh rate.

**Two things to know about this:**

**Cap the inner loop.** If a frame takes 2 seconds (a breakpoint, a stall), the accumulator demands 120 physics steps, which takes longer than a frame, which grows the accumulator further. That's the **spiral of death**. Clamp `frame_time` to something like 250 ms and accept a small drift.

**This is the canonical article every game programmer reads** — Glenn Fiedler's *Fix Your Timestep!* Genuinely worth reading in full.

**Determinism matters more than it looks.** It's what makes replays, lockstep multiplayer, and reproducible bug reports possible → [[game-development/29-multiplayer-and-networking|networking]]. Note the tension with floating point: the same code on different CPUs can differ in the last bit, which is why deterministic lockstep games sometimes use fixed-point arithmetic → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|floating point]].

## Entity Component System
<!-- bite: ab3812ce-70c9-40cd-be7f-10c35a98e412 -->

The dominant architecture for games, and it exists because inheritance fails here in a specific, instructive way.

**The naive approach:** `Entity → Character → Player`. Then you need a door that takes damage, a crate that moves, a turret that's a character but doesn't walk. **You get either duplicated code or a base class with everything in it** — the deep-hierarchy failure from [[programming-fundamentals/13-objects-and-classes|objects and classes]], in its purest form.

**ECS instead:**

- **Entity** — just an ID. No data, no behaviour
- **Component** — plain data, no logic. `Position`, `Velocity`, `Health`, `Sprite`
- **System** — logic that runs over every entity having a given set of components

```text
Player = Entity + Position + Velocity + Sprite + Health + PlayerInput
Rock   = Entity + Position + Sprite
Turret = Entity + Position + Sprite + Health + AI

MovementSystem: for all entities with (Position, Velocity) → position += velocity * dt
```

**Composition over inheritance, at architectural scale** — a rock that should now take damage gets a `Health` component. No hierarchy changes.

**And the performance argument is the real reason it won.** Components of one type are stored in contiguous arrays, so a system iterating `Position` walks memory linearly — every cache line fully used, hardware prefetching working. The object-oriented version chases pointers to scattered objects and stalls on cache misses.

**On modern hardware that difference is often 10× or more**, because a cache miss costs hundreds of cycles while the arithmetic costs one → [[computer-architecture/10-caches-in-depth|caches]] and [[computer-architecture/09-the-memory-hierarchy|the memory hierarchy]]. This is **data-oriented design**, and games hit it first because they were the software most limited by memory access patterns.

## Choosing an engine
<!-- bite: 0d1113d4-019b-44d6-9303-be749e166ec0 -->

| | **Unity** | **Unreal** | **Godot** |
|---|---|---|---|
| Language | **C#** | **C++** + Blueprints | **GDScript** (Python-ish), C# |
| Strength | Versatility, 2D, mobile, **huge asset store** | **AAA visuals**, out-of-the-box fidelity | **Lightweight, open source**, excellent 2D |
| Weakness | Fragmented (several render pipelines) | Heavy, steep C++ curve, large builds | Smaller ecosystem, 3D less mature |
| Licence | Per-seat / revenue tiers | 5% royalty above a threshold | **MIT — genuinely free** |
| Best for | Indie, mobile, prototyping, VR | Photorealistic 3D, large teams | 2D, small teams, learning |

**Recommendation, for someone curious rather than committed: Godot.** MIT-licensed with no revenue conditions, small enough to understand, GDScript is close enough to Python to be immediately productive → [[languages/06-python/index|Python]], and the editor is itself a Godot application, so the engine is legible in a way the others aren't. **The concepts transfer** — nodes, scenes, the loop, components — so nothing is wasted if you move to Unity later.

**Unity** if you want the largest job market and asset ecosystem. Note the 2023 runtime-fee episode: it was reversed after significant backlash, but it demonstrated that licence terms on a proprietary engine can change under you. That's a real trade-study input → [[systems-engineering/08-trade-studies|trade studies]].

**Unreal** if the goal is photorealism or AAA employment. Its C++ is a specific dialect with its own macros, reflection and memory conventions — closer to a framework than to the [[languages/05-cpp/index|C++]] in this vault.

**Don't agonise.** The transferable skills are the loop, vectors, state machines, and how to finish something. All three teach those.

## Check your understanding
<!-- bite: 21055fd5-06c8-4f96-9d4f-0bd59b6604d5 -->

1. <!-- q: mcq id="3d4e5f6a" -->
   What are the three things the game loop does every time round, in order?

   - [x] read input, update the world, draw
   - [ ] draw, read input, update the world
   - [ ] update the world, save, draw
   - [ ] wait for an event, handle it, sleep

   <details><summary>Answer</summary>

   Read input, update, draw. The last option is how a backend works: it waits for requests. A game runs whether or not anything happened.

   </details>

2. <!-- q: open id="7b8c9d0e" -->
   In an Entity Component System, a rock that couldn't take damage now needs to. What do you change?

   <details><summary>Answer</summary>

   Give the rock's entity a Health component. The damage system already runs over everything with Health, so the rock now takes damage; no class hierarchy changes.

   </details>

3. <!-- q: mcq id="1f2a3b4c" -->
   Why is ECS often much faster than a tree of game-object classes?

   - [x] components of one type sit side by side in memory, so the CPU's caches are used well
   - [ ] it uses fewer lines of code
   - [ ] it runs on the GPU
   - [ ] it skips the game loop

   <details><summary>Answer</summary>

   Data layout: a system walking a packed array of positions reads memory in order, while scattered objects cause cache misses that cost hundreds of cycles each.

   </details>

## Before moving on
<!-- bite: 9765b63d-7195-42b5-96e4-70941c571fa1 -->

You can write the loop, say why its update runs in fixed steps, and explain ECS in a sentence.

**Next:** [[game-development/03-frame-time-and-delta-time|Frame Time and Delta Time]]. The loop runs as fast as the screen allows, which is different on every computer; that's the first problem to solve.

## Do it in your tool
<!-- bite: 6371f806-6b2f-46c8-8971-ce5fc623eb81 -->

The loop, built by hand: [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]] ([[game-development/01-what-game-development-actually-is|lesson 01]]–[[game-development/03-frame-time-and-delta-time|lesson 03]]). Every engine runs it for you: [[game-development/engines/index|Godot, Unity, Unreal]].

## Related
<!-- bite: 748303ca-0f70-4a7b-b00c-6756918981b5 -->
- [[game-development/23-graphics-for-games-1-the-3d-frame-budget|graphics for games]] — what `render()` does
- [[game-development/25-game-physics|game physics]] — what `update()` does
- [[computer-architecture/10-caches-in-depth|caches]] — why ECS is fast
- [[programming-fundamentals/13-objects-and-classes|objects and classes]] — the inheritance failure ECS answers

## About this lesson
<!-- bite: 4643cb53-1d6f-4956-8165-6448a3f25a15 -->

**Level:** Beginner → Intermediate. **Covers:** The loop at the centre of every game, the fixed-timestep problem, and how to choose an engine.

*Source: [reference] — cross-referenced against [roadmap.sh game-developer](https://roadmap.sh/game-developer); timestep material from Fiedler's *Fix Your Timestep!*.*
