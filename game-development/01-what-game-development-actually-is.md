---
id: 04fd4fd1-117e-40a5-9baf-0a21cb13ba83
---

# What Game Development Actually Is

**Game development is software engineering under a hard real-time constraint, in service of a subjective goal. Hard real-time: the game must draw a new picture every 16.67 ms, every time.**

## Before you start
<!-- bite: a74adcb8-4c6a-44ef-b7ae-9521b0b0dffd -->

Nothing: this is the first lesson. Some programming helps ([[programming-fundamentals/index|Programming Fundamentals]]).

After this lesson you will be able to:

- say what the 16.67 ms frame budget is and why it shapes all game code;
- name the main kinds of work on a game team;
- choose between using an engine and writing your own, knowing the trap;
- say which maths you need to start.

## What game development is
<!-- bite: a874f8f6-d813-4c4a-9442-2014789dc330 -->

You've played games all your life. But what is it, really, that the people who make them do all day, and why is game code so different from a website or a bank's software? Subjective goal: the aim isn't to be correct but to be fun. Both halves are unusual, and between them they explain nearly every way game code differs from the rest of this vault.

## The 16-millisecond budget
<!-- bite: 95dcc249-76ab-40c8-9eb5-c14c82c815d0 -->

At 60 frames per second, you have **16.67 ms** to do everything: read input, update the world, run physics, run AI, cull, submit draw calls, and present. At 144 Hz it's **6.9 ms**. In VR you must hold 90 Hz on two eyes or people feel ill.

![One frame at 60 fps is 16.67 ms: an example split of input and game logic 3.5 ms, physics 2.5, AI 1.5 and drawing 6.0 leaves 3.17 ms spare before the next frame is due](images/gd-frame-budget.svg)

**Miss the budget and the user sees it immediately.** A web request that takes 200 ms instead of 100 ms is invisible. A frame that takes 20 ms instead of 16 is a visible stutter, and a stutter every second is a broken game.

This single constraint drives the differences:

| | Most software in this vault | Games |
|---|---|---|
| Latency target | p99, in ms or s | **Every frame, in µs** |
| Worst case | Rare, tolerable | **The worst case is the experience** |
| Memory | Allocate freely, GC handles it | **Allocation in the loop is a bug** |
| Correctness | Must be right | **Must be plausible, at speed** |
| Architecture driver | Maintainability | **Cache locality** |

**"Must be plausible rather than right" is the one that surprises people.** A physics engine is not solving Newtonian mechanics; it's producing something that looks convincing within the budget. Interpenetrating objects are pushed apart by an approximation nobody would defend as physics. Being visibly wrong is a bug; being *actually* wrong is normal → [[game-development/25-game-physics|game physics]].

**And "worst case is the experience" reframes optimisation.** In web work you optimise the average and watch the tail. In games the tail *is* the product — a 99th-percentile frame is one bad frame every 1.6 seconds at 60 Hz.

## What's actually in a game
<!-- bite: a2b75de1-cc13-462e-b4e7-86ee54e5e8a8 -->

The disciplines, and roughly how a team divides:

**Engineering** — gameplay, engine, graphics, physics, AI, networking, tools, audio programming. Tools programmers are the least visible and among the most valuable: everyone else's productivity runs through them.

**Art** — concept, 3D modelling, texturing, rigging, animation, VFX, technical art (the people who sit between art and engineering, and are perpetually scarce).

**Design** — systems design, level design, narrative, balancing, UX.

**Audio** — composition, sound design, implementation.

**Production** — scheduling, scope, shipping.

**Most of a game is not code.** On a large title, engineers are a minority, and much of their work is building the tools and systems that let designers and artists work without them. **That's the structural difference from most software teams, and it's why "content pipeline" is a first-class engineering concern** → [[game-development/30-tools-and-production|tools and production]].

## The two ways in
<!-- bite: 2c05b866-c412-461f-9024-f42d37af4411 -->

**Use an engine.** Unity, Unreal or Godot give you rendering, physics, audio, input, asset pipeline, editor and platform ports. You write gameplay. **This is the correct default**, and the reason is scope: the engine represents thousands of person-years you get for free → [[game-development/02-engines-and-the-game-loop|engines]].

**Write your own.** You learn enormously and ship far less. Legitimate as *education* — and it's the honest framing: a custom engine is a study project unless you have a specific technical need no engine meets.

**The failure mode to name early: building an engine while believing you're building a game.** They are different projects with different outcomes, and conflating them is the most common way an ambitious first game dies.

## The maths you actually need
<!-- bite: f79d10bd-8348-4e96-95cc-3970df7987dd -->

**Less than people fear for gameplay, more than they hope for graphics and physics.**

**Essential, immediately** — vectors (add, dot, cross, normalise), and enough trigonometry to point things at other things. Dot product for angles and projection; cross product for perpendiculars and winding. **If you understand the dot product, you can write gameplay code.**

**Essential for 3D** — matrices and transforms, and quaternions for rotation. Not the theory; the operations and what they mean → [[computer-graphics/28-the-transform-pipeline|transforms]] and [[robotics/05-rigid-body-transforms|rigid body transforms]], which this vault already has because robotics needed exactly the same maths.

**For physics** — Newtonian mechanics, integration, and why Euler integration explodes → [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-1|ODEs]].

**For graphics** — linear algebra properly, plus the rendering equation → [[computer-graphics/index|computer graphics]].

**You don't need most of it to start.** A 2D game needs vectors and nothing else.

## The industry, honestly
<!-- bite: e74a1ed1-dd77-4056-811c-f08f1274deb3 -->

**Since you asked out of genuine interest, this is the part worth knowing before you invest years.**

**Pay is lower than equivalent software roles**, often substantially — because supply exceeds demand. Many people want to make games; comparatively few companies need them. The same skills in fintech or infrastructure pay more.

**"Crunch" is real**, though improving under unionisation pressure and public scrutiny. Studio culture varies enormously; it is worth researching a specific studio rather than the industry.

**Employment is volatile.** Layoffs follow project completion as a structural pattern, not an anomaly, and 2023–25 saw very large ones across the sector.

**Most games don't make money.** The distribution is brutally long-tailed — a small number of titles earn nearly everything.

**The counterweight, which is also real:** it is genuinely creatively satisfying in a way most software isn't, the technical work is among the hardest and most interesting in the industry, and the skills transfer *outward* well — real-time rendering, performance work and simulation are wanted in visualisation, simulation, film, defence, automotive HMI, medical imaging and increasingly robotics.

**The pragmatic route, and the one this vault would recommend given [[learning/04-one-active-course|the one-active-course rule]]:** keep game development as a *side* discipline while earning from general software. It's a legitimate hobby, an outstanding way to learn graphics and performance, and it does not require you to accept the industry's economics to benefit from its skills.

## Check your understanding
<!-- bite: d647da67-b36e-4487-9d4c-e6cb3dc82530 -->

1. <!-- q: exact id="9a1b2c3d" answer="6.94" tolerance="0.01" -->
   What is the frame budget, in milliseconds, at 144 frames per second?

   <details><summary>Answer</summary>

   1000 ÷ 144 = 6.94 ms.

   </details>

2. <!-- q: mcq id="4e5f6a7b" -->
   A game averages 9 ms a frame at 60 fps, but one frame in every hundred takes 30 ms. What does the player experience?

   - [ ] perfectly smooth play
   - [x] a visible stutter roughly every 1.7 seconds
   - [ ] the game running too fast

   <details><summary>Answer</summary>

   At 60 fps, one frame in a hundred is one every 1.67 s, and a 30 ms frame misses the refresh. In games the worst frames are what the player feels.

   </details>

3. <!-- q: open id="8c9d0e1f" -->
   What is "building an engine while believing you're building a game", and why does it kill first projects?

   <details><summary>Answer</summary>

   Spending the project on general machinery (rendering, physics, editors) instead of the game itself. An engine is a far bigger project than a small game, so the game never gets made. Use an engine, or a small library, unless building the engine is the point.

   </details>

4. <!-- q: mcq id="2a3b4c5e" -->
   Which maths is enough to start making a 2D game?

   - [x] vectors (adding, scaling, the dot product)
   - [ ] quaternions
   - [ ] the rendering equation
   - [ ] calculus of variations

   <details><summary>Answer</summary>

   Vectors. Matrices and quaternions come with 3D; the rendering equation with serious graphics.

   </details>

## Before moving on
<!-- bite: 5eebfbc3-ebc2-40e5-be2e-8842497c449f -->

You can explain the 16.67 ms budget and why the worst frame matters, and you know the engine-building trap.

**Next:** [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]. Every one of those 16.67 ms frames runs the same loop; that loop is the next lesson.

## Related
<!-- bite: e156224b-9acb-4550-b5c3-c2e3132c58a1 -->
- [[game-development/02-engines-and-the-game-loop|engines and the game loop]] — the technical starting point
- [[game-development/31-getting-started|getting started]] — what to actually build first
- [[computer-graphics/index|computer graphics]] — the rendering half, already here
- [[programming-fundamentals/index|programming fundamentals]] — if this is where you're starting from

## About this lesson
<!-- bite: 15e248ee-8e5e-4ac4-93ed-0ab1eddef3b0 -->

**Level:** Beginner. **Covers:** The shape of the field, the real-time constraint that drives every technical decision, and an honest account of the industry.

*Source: [reference] — cross-referenced against the [roadmap.sh game developer roadmap](https://roadmap.sh/game-developer).*
