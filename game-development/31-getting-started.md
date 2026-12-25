---
id: 929dc59e-6d1a-4159-b981-6db2231ac4e4
---

# Getting Started

**Getting started in game development means picking a game far smaller than you want to make, building it in an existing engine or library, and finishing it: menus, sound and a build someone else can play.**

## Before you start
<!-- bite: 8eb55d41-84ed-49d6-8481-2b3442fcb35e -->

You've read the rest of [[game-development/index|Game Development]], or at least [[game-development/01-what-game-development-actually-is|lesson 01]]–[[game-development/19-shipping-a-game|lesson 19]] and built Rooftop Runner in one of the tools.

After this lesson you will be able to:

- name the three ways beginners lose years, and avoid them;
- pick your next project from a ladder where each step adds one new thing;
- use a game jam to test whether you like making games;
- say what to learn now, later, and probably never.

## What getting started means here
<!-- bite: 40616a76-a517-41fa-9ace-2cef2b22d80a -->

You've built two games idea by idea. Now you're on your own. What should your next game be, and how do you make sure you finish it? The skill you're really training is finishing. Most people who want to make games never do, and it's rarely for lack of talent.

## Think of it like this
<!-- bite: 89036961-1028-4c36-8deb-10a62882ab09 -->

Think of learning to cook. You don't start by catering a wedding. You fry eggs, then make jollof for four, then for a family party. Each time you finish a meal someone eats. Somebody who has cooked fifty small meals can cater the wedding; somebody who spent two years designing the wedding menu can't fry an egg.

Where the picture stops working: food gets eaten whether it's good or not. A game nobody can download never gets played at all.

## Terms used in this lesson
<!-- bite: 0b80b749-b804-4796-863c-0fa177686bc1 -->

1. **Scope**: Scope is how much a project includes: features, levels, content.
2. **Game jam**: A game jam is an event where you make a whole game, usually on a set theme, in a short fixed time such as 48 hours.
3. **Tutorial hell**: Tutorial hell is following tutorial after tutorial without ever building something on your own.

## 1. The three failure modes
<!-- bite: 7cd33548-f3f0-4940-adec-82402e8f631a -->

1. **Building an engine instead of a game.** You'll learn a lot and ship nothing. If understanding is the goal, fine: say so ([[game-development/engines/from-scratch|From Scratch]]). If a game is the goal, use an engine or a library.
2. **Scope.** The classic first project is an open-world online role-playing game. It will not be finished. Make something tiny and finish it.
3. **Endless tutorials.** Following a tutorial teaches you to follow tutorials ([[programming-fundamentals/12-choosing-what-to-build-next|Choosing What to Build Next]]). Do one, then make something different without one.

## 2. The ladder
<!-- bite: 9673ae23-ed5d-4fd2-88e9-2923ca4d7bc1 -->

Each step adds exactly one big new thing:

1. **Pong**: input, movement, collision, a score, a winner. A weekend.
2. **Breakout**: many objects, level layouts, and *juice* (screen shake, hit pauses, sounds), the difference between a game that works and one that feels good.
3. **A one-level platformer**: character feel, tile maps, a camera. You built this: Rooftop Runner.
4. **A top-down game with enemies**: state machines, pathfinding, spawning, maybe random levels.
5. **A small 3D game**: transforms, cameras, lighting. You built this too: Market Maze.
6. **Then pick a direction**: graphics, gameplay, tools, engines or networking.

## Seeing the ladder
<!-- bite: ae307ac0-60f1-4659-a1fa-964653bb8e0f -->

![The ladder of first games: Pong, Breakout, a one-level platformer, a top-down game with AI, a small 3D game, then a direction](images/gd3-ladder.svg)

Ship each one on itch.io. A finished Pong online beats an unfinished epic on your laptop.

## 3. Game jams
<!-- bite: b2a24d59-f62c-4647-bae0-73a88a9bda04 -->

The single most useful thing on this page. Ludum Dare, the GMTK Game Jam, or any of the hundreds listed on itch.io: a theme, 48 hours or so, ship something.

They work because they force the two things you'll otherwise avoid: **cutting scope** hard, and **an actual finish line**. You come away with a finished game, feedback from strangers, and an honest answer to "do I enjoy this?". Do one before deciding whether game development is for you; it costs one weekend.

## 4. What to learn, and when
<!-- bite: de27c499-cf67-461f-bc74-f9273a698f65 -->

**Now:** vectors, the game loop, state machines, one engine or library you stick with.
**Soon:** transforms, a simple shader, culling, profiling.
**When a project needs it:** advanced rendering, physics engine internals, networking.
**Probably never**, unless you specialise: most of the graphics research on the [roadmap.sh game developer roadmap](https://roadmap.sh/game-developer). Read that roadmap as a map of the field, not a course; working through it in order before making a game is two years and nothing shipped.

## 5. What else in this vault helps
<!-- bite: 76969ceb-c628-4eb9-8017-aab2a90ef0a4 -->

Game development pulls from many fields, and a lot of them are already written here:

1. Vectors, matrices and transforms: [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] and [[robotics/05-rigid-body-transforms|Rigid Body Transforms]].
2. Rendering, lighting and ray tracing: [[computer-graphics/index|Computer Graphics]].
3. Shaders and the graphics card: [[gpu-and-parallel-computing/index|GPU and Parallel Computing]].
4. Stepping physics: [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical Methods]].
5. Trees for culling, graphs for pathfinding: [[dsa/index|Data Structures and Algorithms]].
6. Memory and fast data layout: [[computer-architecture/index|Computer Architecture]].
7. Latency and UDP: [[networking/index|Networking]].

The same maths runs robots, simulations and films, which is why time spent on games is never wasted, even if you never ship a commercial one.

## Common pitfalls
<!-- bite: b79c141b-4923-4e7e-8bb1-3c606c5b73f2 -->

1. **Starting with the dream game.** Save it for game number six.
2. **Stopping at 80%.** Menus, sound, settings and the build feel like chores; they're where you learn to finish.
3. **Switching engines every month.** Each switch resets you to the start. Pick one and make three games in it.
4. **Not showing anyone.** Strangers' feedback is the only test that counts.

## Check your understanding
<!-- bite: e29be80c-6993-4ef0-b6b7-4cee7d4a8a37 -->

1. <!-- q: mcq id="7362b346" -->
   Which is the best first project for someone who has never finished a game?

   - [ ] an online role-playing game with crafting
   - [ ] their own 3D engine
   - [x] Pong, with a menu, sound and a playable build
   - [ ] a copy of their favourite open-world game

   <details><summary>Answer</summary>

   Pong is small enough to finish, and finishing it properly (menu, sound, build) trains the skill that matters most.

   </details>

2. <!-- q: open id="cd95a55b" -->
   Why is a game jam a good test of whether you'll enjoy game development?

   <details><summary>Answer</summary>

   It's the real job in miniature: an idea, hard scope cuts, a deadline, and a finished game people play and comment on. One weekend tells you whether you like that, without months of commitment.

   </details>

3. <!-- q: open id="92237644" -->
   Each step of the ladder adds one big new thing. Why not two or three at once?

   <details><summary>Answer</summary>

   One new thing at a time keeps the project small enough to finish, and when something goes wrong you know which new thing caused it.

   </details>

## Before moving on
<!-- bite: 162823b7-7c43-49ed-b28f-ecb398356530 -->

You know the three ways beginners stall, the ladder from Pong to a small 3D game, why a jam is the best test, and what to learn now.

**Next:** pick your tool and build both games in it, or try another tool on the same games and compare: [[game-development/libraries/index|Game Libraries]] or [[game-development/engines/index|Game Engines]]. Then enter a jam.

## About this lesson
<!-- bite: d4b53b60-325a-4cc2-b269-01c7f2c187db -->

- **Level:** beginner. The last core lesson of [[game-development/index|Game Development]].
- **Rewritten:** 2026-12-09, from the August 2026 note (note 08, then 30).
- **Resources:** the Godot docs; Glenn Fiedler, *Fix Your Timestep!*; Robert Nystrom, *Game Programming Patterns* (free online); Akenine-Möller and others, *Real-Time Rendering*; Jason Gregory, *Game Engine Architecture*.
