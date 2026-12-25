---
id: 669bff0d-14ea-4a3b-964a-c7444a63704d
---

# Introduction to Godot

**Godot is a free, open-source game engine in which everything is a node — a small piece that does one job — combined into scenes and given behaviour with GDScript scripts.**

## Before you start
<!-- bite: f80ada6c-6636-4a2c-848f-e7541d61f56e -->

You need basic programming first: variables, functions, conditionals and loops → [[programming-fundamentals/index|Programming Fundamentals]]. Godot's language, GDScript, reads a lot like [[languages/06-python/index|Python]]. You should also have read the core lesson [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]], because this subject teaches the same course ideas the Godot way rather than re-teaching them here.

By the end of this lesson you can:

- say what Godot is for, in your own words;
- name the route through this subject, from first scene to two shipped games;
- say what you will build: Rooftop Runner in 2D, then Market Maze in 3D;
- know what to ready before [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]]: the programming and core reading above, and the Godot 4 standard build that lesson is planned around.

## What Godot is
<!-- bite: 3fc96e68-972a-4541-a51f-8e98f490b0ee -->

Godot sits on the game-development core, as one engine's way of doing what the core course explains once. [[game-development/engines/godot/01-installing-and-setting-up-godot|Lesson 01]] states its terms plainly: free and open-source under the MIT licence — no fee and no share of your sales, ever — in one download of around 100 megabytes. There are two builds; these lessons use the standard GDScript build, not the .NET build that adds C#.

It exists at the small, legible end of the engines. Each engine decides more for you than a library does, and Godot decides plenty — but it is small enough to read, and the editor is itself a Godot application. Its defining idea is that everything is a node: a scene *is* the reusable unit, with no separate prefab concept. Signals point upward from child to parent, keeping children ignorant of their context.

When is it chosen? The answer: for learning, for 2D, or when you want to read the engine you are using. Honest costs: 3D behind Unity and Unreal, a smaller ecosystem, console export not first-party, fewer jobs. For 2D, arguably the best option available; for 3D, a real trade.

## Think of it like this
<!-- bite: 2dfdbb29-806a-41f0-9b98-42d04e62aaad -->

Think of a stage troupe built from nesting figures. Each figure does one thing: one carries the costume, one holds the lantern, one makes the noise. A whole scene on stage is a row of these figures, and a finished group of figures can be lifted bodily into a bigger group, unchanged.

That is the Godot picture: a node does one job, a scene is a tree of nodes, and reusing a finished scene inside another is how Godot handles what other engines call a prefab. When a small figure needs attention, it rings a bell upward to whoever set up the stage — a signal — rather than shouting instructions across the theatre.

**Where the analogy stops working.** Nesting figures do not move, collide or animate themselves; Godot's nodes are pieces of engine behaviour with scripts attached, and the signals pattern is a real communication design, not theatre etiquette. The idiom "call down, signal up" is worth keeping precisely because real nodes are code.

## The key ideas, before you start
<!-- bite: d8be970a-d22c-4dfd-a873-33fadd7da1b4 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Everything is a node.** A node does one small job, such as showing a picture, detecting a bump or holding a camera, and you build a game by stacking them ([[game-development/engines/godot/02-your-first-scene|lesson 02]] and [[game-development/engines/godot/03-nodes-scenes-and-the-game-loop|lesson 03]]).
2. **A scene is a group of nodes you can reuse.** Ada is one scene and a goat is another, and the level places as many copies of each as it needs ([[game-development/engines/godot/03-nodes-scenes-and-the-game-loop|lesson 03]] and [[game-development/engines/godot/09-goats|lesson 09]]).
3. **Scripts run in two kinds of step.** One runs every frame for things you see, the other runs at a fixed pace for movement and physics, so jumps behave the same on every computer ([[game-development/engines/godot/03-nodes-scenes-and-the-game-loop|lesson 03]]).
4. **Nodes talk through signals.** A node announces that something happened, such as Ada touching a goat, and any node listening reacts, without the two knowing each other's insides ([[game-development/engines/godot/09-goats|lesson 09]]).
5. **The engine does the heavy lifting.** Physics, tile maps, cameras and exporting are built in, so you set them up more than you write them ([[game-development/engines/godot/06-the-level-as-a-tilemap|lesson 06]], [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]] and [[game-development/engines/godot/16-crates-and-physics|lesson 16]]).

## What you'll learn in this subject
<!-- bite: d07ec2af-2ed5-4d61-bfcd-23ac182edbfd -->

This subject builds the same two games as the library subjects, the Godot way, in GDScript, and ships both to itch.io in the lessons. The ideas behind each step are taught once in [[game-development/index|Game Development]].

The lessons, in order:

- **Rooftop Runner (2D):** setting up; first scene from nodes; nodes, scenes and the game loop, per-frame against fixed-step hooks; input and running; jumping that feels good; tile-map level; camera; sprites and animation; goats; sound; menus and saving; shipping.
- **Market Maze (3D):** into 3D; market from a map; third-person character and camera; crates and physics; goats that find their way; shopping list and clock; performance and shipping.

All 19 lessons on that route are written, but written, not run — each carries that warning until it has been built and run in the editor.

## Check your understanding
<!-- bite: ab634004-da2b-4aa6-b849-7ae64f00ef1a -->

Try each one before you open the answer.

1. <!-- q: mcq id="ae13dade" -->
   In one engine, a finished character with its sprite, collision and camera parts is placed whole inside a level scene, and the same whole can be placed again elsewhere. What is that placed whole?

   - [x] An instanced scene, doing the job other engines give to a prefab
   - [ ] A single node doing every job by itself
   - [ ] A script with no place in any scene

   <details><summary>Answer</summary>

   An instanced scene. In Godot a scene is a tree of nodes, and a scene can be instanced inside another scene — there is no separate prefab concept.

   </details>

2. <!-- q: open id="7eb839ca" -->
   In your own words, what will you build across this subject, and in what order?

   <details><summary>Answer</summary>

   Two games, the Godot way: first Rooftop Runner, a 2D game, then Market Maze, a 3D game, and both are shipped to itch.io within the lessons.

   </details>

3. <!-- q: gap id="c7049504" answers="signal" -->
   The Godot idiom is "call down, ___ up": parents call child nodes, and children announce events upward with a signal.

   <details><summary>Answer</summary>

   Signal. A child emits a signal and a parent connects to it, so the child does not need to know its context.

   </details>

## Before moving on
<!-- bite: 61b02fc5-3587-403f-9603-5c050aac9614 -->

**Done when** you can summarise this subject in your own words: what Godot is for, the route from first scene to two shipped games, and the games you will build — and you know what [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]] will ask you to ready.

**Next:** [[game-development/engines/godot/01-installing-and-setting-up-godot|01 — Installing and Setting Up Godot]] gets the tool working. The project is then ready for your first scene in [[game-development/engines/godot/02-your-first-scene|lesson 02]].

## Related
<!-- bite: e437d793-c11e-4efb-b61d-60690d0b20b4 -->

- [[game-development/engines/index|All game engines]] · [[game-development/engines/godot/index|Godot subject index]]
- [[game-development/engines/godot/01-installing-and-setting-up-godot|01 — Installing and Setting Up Godot]]
- [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]: the core lesson this subject builds on

## About this lesson
<!-- bite: 2403c916-ba86-4abf-bc1c-a9998c02755b -->

**Level:** beginner; the full subject runs beginner to intermediate. **Covers:** what Godot is, why it exists, and the route through this subject only. **Sources:** the [[game-development/engines/godot/index|Godot subject index]] and [[game-development/engines/index|engines index]] for the definition and lesson route, the subject index's source line citing the Godot documentation, and [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]] for what to ready before it. The route's lessons are written, not run yet.
