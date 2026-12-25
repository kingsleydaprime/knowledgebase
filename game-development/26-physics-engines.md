---
id: c3ee2e5d-067f-4217-8e9f-3a72232a8879
---

# Physics Engines

**A physics engine is a library that moves bodies for you: you describe each body's shape, mass and material, and every fixed step the engine applies forces, finds which shapes touch, and pushes them apart.**

## Before you start
<!-- bite: 7a901c9b-798a-40f3-9705-249b6a55a90b -->

You've done [[game-development/25-game-physics|Game Physics]] and [[game-development/08-collision-detection|Collision Detection]].

After this lesson you will be able to:

- name the three kinds of body and pick the right one for a stall, a goat and a crate;
- say why engines split collision into a broad phase and a narrow phase, with the pair counts to show it;
- cast a ray to find the ground under a character;
- work out a bounce from restitution.

## What a physics engine is
<!-- bite: 3f7dba6e-f3f4-41ff-8087-60551cbda448 -->

A crate of oranges falls off a stall, hits the floor, bounces, tips over and stops against Ada's leg. You could write that by hand. Now do it for a hundred crates, all hitting each other. What does a physics engine do that makes it possible? Three well-known ones: **Rapier** (Rust, with a JavaScript version, used in the Three.js lessons), **Box2D** (2D) and **PhysX** (inside Unity and Unreal). Godot has its own engine and can also use Jolt.

You give up some control: the engine decides exactly where things end up. That's why [[game-development/25-game-physics|lesson 25]] said to keep the player's movement out of it.

## Think of it like this
<!-- bite: e3dd2eea-e638-4aee-8ae3-6d5de466b743 -->

Think of the area boys who keep order in a busy motor park. They don't watch every pair of buses at once. First they look across the park for buses that are even near each other (that's cheap: just glance). Only for those few do they walk over and look closely. Then they shout and wave until everyone has edged apart, a few times round, until it's good enough. Broad phase, narrow phase, solver.

Where the picture stops working: buses can wait. The engine has to finish in a couple of milliseconds, every step.

## Terms used in this lesson
<!-- bite: 097bff26-ec20-4fbc-9130-68dc4bfb86ea -->

1. **Body**: A body is something the engine moves (or holds still): it has a position, a rotation and, if it moves, a velocity and a mass.
2. **Collider**: A collider is the shape the engine uses for a body's collisions: a box, a sphere, a capsule. It's usually simpler than what you draw.
3. **Broad phase**: The broad phase is the cheap first pass that finds pairs of bodies that might be touching.
4. **Narrow phase**: The narrow phase is the exact test on those pairs, which finds the contact points.
5. **Raycast**: A raycast asks the engine "if I fire a line from here in this direction, what does it hit first, and how far away?"
6. **Restitution**: Restitution is how bouncy a collision is: the share of speed kept after the hit, from 0 (no bounce) to 1 (perfect bounce).

## 1. Three kinds of body
<!-- bite: 92eb5cf3-62b7-4d1a-a26b-76ad0d75c668 -->

![Three kinds of body: static stalls never move, a kinematic goat is moved by code, a dynamic crate of oranges is moved by the engine](images/gd3-body-types.svg)

1. **Static**: never moves. The floor and the stalls. The engine knows it can skip these when checking what moved.
2. **Kinematic**: moved by your code, and pushes dynamic bodies out of its way, but nothing pushes it back. A goat whose path you set.
3. **Dynamic**: moved by the engine: gravity, hits and pushes. A crate of oranges.

Picking wrong shows at once: a stall made dynamic falls over when Ada walks into it; a crate made static hangs in the air.

## 2. One step of the engine
<!-- bite: bf099c66-16c5-4d48-b299-3dba314ae286 -->

![One physics step: 499,500 possible pairs are cut by the broad phase, tested exactly in the narrow phase, and the contacts go to the solver](images/gd3-physics-step.svg)

$n$ bodies have $n(n-1)/2$ possible pairs. In words: each body against every other, halved because A–B is the same pair as B–A.

| Bodies | Pairs to test |
|---|---|
| 10 | 45 |
| 100 | 4,950 |
| 1,000 | 499,500 |

Testing half a million shape pairs every 1/60 s isn't possible. The **broad phase** puts each body's bounding box into a grid or a tree, so it only compares bodies in the same area. **Example:** 1,000 bodies spread over 100 grid cells, 10 a cell, gives $100 \times 45 = 4{,}500$ pairs, 111 times fewer.

## The narrow phase and the solver
<!-- bite: ecb99115-3b6d-42cc-951e-9fe6c0fa2659 -->

The **narrow phase** tests those pairs exactly and reports each contact: where, which direction, how deep. Then the **solver** pushes the bodies apart. It goes round all the contacts a few times (4 to 10 is common), getting closer each time, and stops before it's perfect. That's why tall stacks jitter and heavy things sink a little: more rounds fix it and cost time.

## 3. Raycasts
<!-- bite: 9672f993-889f-435b-8b89-7ac5ab7178b0 -->

Ada needs to know what's under her feet. Fire a ray straight down, $(0, -1, 0)$, from just above her feet:

**Example 1.** From (2, 1.5, 3), the floor is y = 0: the ray hits after **1.5 m**.

**Example 2.** She stands on a stall top at y = 1.5 and the ray starts at y = 2: hit after **0.5 m**.

If the hit is within a few centimetres of her feet, she's grounded and may jump. Raycasts also answer "can the goat see Ada?" (fire from the goat to Ada; did it hit a stall first?) and "what did the bullet hit?" ([[game-development/25-game-physics|lesson 25]]'s tunnelling fix).

## 4. Bounce: restitution
<!-- bite: 57a51d3d-ca70-4d1a-a4c9-79505c163f4d -->

A crate dropped from 2 m hits the floor at $v = \sqrt{2gh} = \sqrt{2 \times 9.81 \times 2} = 6.264$ m/s. With restitution $e = 0.5$ it leaves at $0.5 \times 6.264 = 3.132$ m/s and rises to $\frac{3.132^2}{2 \times 9.81} = 0.5$ m.

In words: the height after a bounce is $e^2$ times the height before, here $0.25 \times 2 = 0.5$ m. Engines usually combine the two bodies' restitution (the average or the larger), and the same for **friction**, which slows sliding. Look up which your engine uses before you tune by eye.

## 5. Colliders are simpler than meshes
<!-- bite: 942c0f42-31b7-49de-b538-8bba4e2cd0cb -->

The engine tests shapes, and simple shapes are fast: sphere against sphere is one distance check. So each body gets a simple collider, not its drawn mesh: a box for a crate, a capsule for a character. A curved, hollow (**concave**) shape like a wheelbarrow is split into several simple **convex** pieces, because the fast tests only work on shapes with no dents. A full triangle-mesh collider is allowed for static scenery only, where it never has to move.

## Common pitfalls
<!-- bite: c6a80317-6969-4fd6-9dd2-575fb3ffabf7 -->

1. **Mesh colliders on moving things.** Slow, and most engines refuse. Use boxes, spheres and capsules.
2. **The wrong body type.** Stalls that fall over, crates that float.
3. **Moving dynamic bodies by setting their position.** You teleport them through other bodies. Apply forces or set velocity, or make the body kinematic.
4. **Engine steps tied to the frame rate.** Step the engine with a fixed $\Delta t$, like everything else.

## Check your understanding
<!-- bite: 9602bdc0-ac99-4014-bbee-fcbea2be0df9 -->

1. <!-- q: mcq id="60414387" -->
   A moving platform follows a path your code sets, and crates on it must ride along. What kind of body is the platform?

   - [ ] static
   - [x] kinematic
   - [ ] dynamic
   - [ ] it doesn't need a body

   <details><summary>Answer</summary>

   Kinematic: your code moves it, and it pushes the dynamic crates, but they can't push it back.

   </details>

2. <!-- q: exact id="70a4cbc5" answer="1225" accept="1,225" -->
   How many possible pairs do 50 bodies have?

   <details><summary>Answer</summary>

   50 × 49 / 2 = 1,225.

   </details>

3. <!-- q: open id="db7b2050" -->
   Why does the solver stop before the contacts are perfectly resolved?

   <details><summary>Answer</summary>

   Solving them all exactly at once is too slow for a game's frame budget. The solver goes round a fixed number of times, getting closer each time, and accepts small errors such as slight sinking or jitter in return for finishing on time.

   </details>

## Check your understanding: worked problems
<!-- bite: a3eb4c5d-d2cc-4327-91b0-0d1de6b84ba6 -->

1. <!-- q: exact id="30d12e61" answer="1.92" tolerance="0.01" -->
   A ball dropped from 3 m has restitution 0.8. How high does it bounce?

   <details><summary>Answer</summary>

   Height × $e^2$ = 3 × 0.64 = 1.92 m.

   </details>

2. <!-- q: exact id="32f29404" answer="1.8" -->
   A ray fired straight down from y = 3 hits a crate whose top is at y = 1.2. How far did the ray travel?

   <details><summary>Answer</summary>

   3 − 1.2 = 1.8 m.

   </details>

3. <!-- q: exact id="494a93a2" answer="190" -->
   A broad phase puts 20 bodies in the same grid cell. How many pairs does the narrow phase test in that cell?

   <details><summary>Answer</summary>

   20 × 19 / 2 = 190.

   </details>

## Before moving on
<!-- bite: 4a3b9ad8-3b82-4656-9e64-3e523fbdfb3e -->

You can pick the body type for each object, explain broad phase, narrow phase and solver with the pair counts, find the ground with a raycast, and work out a bounce.

**Next:** [[game-development/27-game-ai-1-pathfinding|Game AI 1: Pathfinding]]. The goats can be pushed. Now they need to find their way round the stalls to Ada.

## Do it in your tool
<!-- bite: 7e8240ff-53bb-4ed2-9a6c-7501bf6214cd -->

- [[game-development/libraries/canvas-threejs/27-crates-and-a-physics-engine|Canvas and Three.js: Crates and a Physics Engine]]

## About this lesson
<!-- bite: 584f4ae9-6e0c-4510-84d1-722c7412ea47 -->

- **Level:** intermediate. A core lesson of [[game-development/index|Game Development]]. Build one yourself in [[build-your-own-shit/12-your-own-physics-engine|Your Own Physics Engine]].
- **Checked:** the pair counts, the raycast distances and the bounce heights are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09, partly from the August 2026 note "Game Physics".
