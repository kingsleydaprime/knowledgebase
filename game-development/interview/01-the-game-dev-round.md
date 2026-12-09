---
id: 86ca44c8-cd78-4cfd-89f9-c9f6ffa86323
kind: interview-bank
---

# Game Development Interview Questions: The Round

Game interviews are unusually technical and unusually concrete. Expect maths on a whiteboard, reasoning about frame time, and a portfolio conversation that goes deeper than in most software jobs, because in games "show me the thing you shipped" is the main signal.

## Maths and the loop

### The dot product and its uses
<!-- q: interview id="a0fd3696" level="beginner" hot="2" -->

What's the dot product, and what do you use it for in a game?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- $\mathbf{a}\cdot\mathbf{b} = |\mathbf{a}||\mathbf{b}|\cos\theta$, so for unit vectors it is just $\cos\theta$: an angle test for three multiplies and two adds.
- "Is the enemy in front of me?" is `dot(forward, toTarget) > 0`.
- A field-of-view check is `dot(forward, normalize(toTarget)) > cos(fov / 2)`.
- Back-face culling tests `dot(normal, viewDir) < 0`, and diffuse lighting is `max(0, dot(normal, lightDir))`.
- It also projects one vector onto another.

**Follow-up:** Why compare against `cos(fov / 2)` instead of working out the angle with `acos`?

**Detail worth adding:** `acos` is a slow trig call and you don't need the angle itself, only whether it's inside the cone. Work out `cos(fov / 2)` once, then every check is a dot product and one comparison. Saying this shows you've written the check, not just read about it. For contrast, the cross product gives a perpendicular: surface normals, and "is the target to my left or right" from its sign.

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]], [[computer-graphics/30-shading-and-lighting|Shading and Lighting]].

</details>

### Update and FixedUpdate
<!-- q: interview id="982d5fa0" level="intermediate" hot="2" -->

Why do engines separate `Update` from `FixedUpdate`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Rendering runs as fast as it can, but physics must step at a fixed rate to be deterministic: with a varying step, the same inputs give different results on different machines.
- A long frame with a varying step causes tunnelling: an object moves further in one step than a wall is thick, so the collision is never tested.
- The standard loop adds each frame's time to an accumulator, runs fixed physics steps while the accumulator holds at least one step, and renders by interpolating between the last two physics states.
- Interpolating matters, or motion judders when the refresh rate doesn't divide the physics rate.
- Determinism is what makes replays and lockstep multiplayer possible.

**Follow-up:** What is the "spiral of death", and how do you stop it?

**Detail worth adding:** If one frame is slow, the accumulator demands more physics steps, which make the next frame slower, which demands more steps still, until the game locks up. Cap the number of steps per frame and drop the leftover time. And the classic bug is putting `Rigidbody` code in `Update`, which makes gameplay depend on frame rate, so the game plays differently on a better machine.

**Revise:** [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]].

</details>

## Performance

### A game stuck at 30 fps
<!-- q: interview id="796f8ad1" level="intermediate" hot="2" -->

The game runs at 30 fps. Walk me through diagnosing it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- First ask: CPU-bound or GPU-bound? The cheap test is to lower the render resolution; if the frame rate doesn't change it's the CPU, if it rises it's the GPU.
- CPU-bound: profile for too many draw calls, per-object `Update` on thousands of objects, garbage-collection spikes, or too many active physics bodies.
- GPU-bound: look at overdraw, expensive fragment shaders, shadow-map resolution and the post-processing chain.
- Fixes to name: batching and instancing, object pooling, level of detail and culling, fewer shadow cascades, a simpler shader.
- Fix one thing, then measure again.

**Follow-up:** The average is 60 fps, but players still say it feels bad. What are you missing?

**Detail worth adding:** Hitches. A 60 fps average with a 200 ms spike every two seconds is a broken game, and the average hides it. The worst frame is the experience, so read the frame-time graph, not the fps counter, and hunt the spikes: usually garbage collection, asset loading on the main thread, or shader compilation.

**Revise:** [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games]], [[game-development/01-what-game-development-actually-is|What Game Development Actually Is]].

</details>

### Object pooling
<!-- q: interview id="7eed63bd" level="intermediate" hot="1" -->

Why is object pooling worth the extra complexity?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Allocating in the game loop creates garbage, and a garbage-collection pause is a visible stutter inside a 16 ms frame.
- A pool creates objects up front, then switches them off and reuses them instead of destroying and recreating them.
- It pays off for anything spawned often: bullets, particles, enemies, UI elements, audio sources.
- In C# (Unity) the worry is the managed heap and GC spikes; in C++ it's fragmentation and allocator cost, usually solved with an arena or pool allocator.
- The cost: every object must be fully reset when reused.

**Follow-up:** What bug does pooling introduce, and what deeper idea is it part of?

**Detail worth adding:** Stale state: a pooled enemy comes back remembering its old health or target, because the reset missed a field. The deeper idea is the data-oriented one: contiguous, reused memory beats scattered allocation, as much for cache locality as for avoiding the collector.

**Revise:** [[os/05-memory-allocation|Memory Allocation]], [[computer-architecture/10-caches-in-depth|Caches in Depth]].

</details>

### Why ECS is fast
<!-- q: interview id="2c8aefc7" level="intermediate" hot="1" -->

Why is an entity-component system (ECS) faster than a hierarchy of objects?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The speed comes from cache locality, not a better algorithm.
- In an object hierarchy, objects are scattered on the heap, so iterating them chases pointers and stalls on cache misses.
- In ECS each component type sits in a contiguous array, so a system updating `Position` walks memory in a straight line, using every cache line fully and letting the prefetcher work.
- A cache miss costs hundreds of cycles while the arithmetic costs one, so the gain is often 10× or more.
- The other benefit is composition over inheritance: a rock that should now take damage just gets a `Health` component.

**Follow-up:** When would you *not* use ECS?

**Detail worth adding:** When the game is small. ECS is harder to debug and harder to reason about for one entity, and its speed only matters with many thousands of entities. "We used plain GameObjects because we had 200 entities, not 200,000" is a strong answer.

**Revise:** [[computer-architecture/09-the-memory-hierarchy|The Memory Hierarchy]], [[programming-fundamentals/13-objects-and-classes|Objects and Classes]].

</details>

## Physics and multiplayer

### Efficient collision detection
<!-- q: interview id="2a0e1dac" level="intermediate" hot="2" -->

How do you detect collisions efficiently?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Split it into two phases.
- Broad phase: cheaply rule out pairs that can't touch by testing bounding boxes with a spatial structure (a uniform grid, a bounding-volume tree, or sweep-and-prune), turning about $n^2$ tests into roughly $n \log n$.
- Narrow phase: exact tests on the pairs that survive; sphere against sphere is trivial, convex shapes use SAT, or GJK for overlap plus EPA for how deep.
- Concave shapes are split into convex pieces, because the fast algorithms assume convexity.
- Detecting a collision and responding to it are separate problems.

**Follow-up:** Why does the broad phase exist at all? Put a number on it.

**Detail worth adding:** Testing every pair of $n$ objects is $n(n-1)/2$ tests: 1,000 objects is about half a million tests every frame, far too many for 16 ms. The broad phase cuts that to the handful of pairs that are actually near each other. Fast objects also need continuous collision detection or a ray cast along their path, or they tunnel.

**Revise:** [[game-development/25-game-physics|Game Physics]].

</details>

### Dying behind cover online
<!-- q: interview id="7b83aaaa" level="advanced" hot="2" -->

Why do I sometimes die after I've already reached cover in an online shooter?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Lag compensation, and it's a deliberate choice, not a bug.
- You always see other players slightly in the past, because your client renders them about 100 ms behind by interpolating between snapshots.
- When someone fires, the server rewinds everyone to where the *shooter's* screen showed them, and tests the hit there.
- On the shooter's screen you were still exposed; on yours you'd reached cover; the server sided with the shooter.
- Client prediction makes your own movement feel instant, and server corrections to it are the "rubber-banding" you feel.

**Follow-up:** Why not favour the victim instead?

**Detail worth adding:** Then shooting feels unresponsive: you aim straight at someone and miss, which players report as worse. Someone has to experience the inconsistency, and the design decision is who. Stating it as a choice rather than a defect is the answer. And never trust the client to report its own hits, or you've built an aimbot's API.

**Revise:** [[game-development/29-multiplayer-and-networking|Multiplayer and Networking]].

</details>

## You and your work

### Something you shipped
<!-- q: interview id="f8f84837" level="beginner" hot="2" -->

Talk me through a game you shipped.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- That you finished it: scope discipline is the most valued trait in this industry.
- One specific hard problem and how you diagnosed it, such as "the jump felt wrong, so I added coyote time and jump buffering", not "I made a platformer".
- What you'd do differently, because uncritical enthusiasm about your own work reads as inexperience.
- Why something feels good or bad to play, since games are judged on feel.
- Evidence that people played it: a game jam entry with twenty ratings beats a polished game nobody played.

**Follow-up:** You haven't shipped anything yet. What's the fastest way to fix that before interviewing?

**Detail worth adding:** Enter a game jam. A weekend produces a finished, playable game, public feedback and a real scope story ("we cut the second level on Saturday night"). It's the strongest single preparation for this question.

**Revise:** [[game-development/30-tools-and-production|Tools and Production]], [[game-development/31-getting-started|Getting Started]].

</details>

## Related
<!-- bite: 1f1fdaab-da5f-4ad1-8e52-bb897a1c26c0 -->
- [[game-development/index|The course]] · [[game-development/engines/index|Engines]]
- [[computer-graphics/35-practice-exercises|Graphics exercises]]: the practice behind the maths questions
- [[project-ideas|Project ideas]]: the game-development tier
- [[INTERVIEW|Interview Prep Index]]
