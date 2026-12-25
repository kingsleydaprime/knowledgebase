---
id: e711027b-0067-4472-a04b-28474ffd6e66
---

# Introduction to Unreal Engine

**Unreal Engine is a game engine for building levels from Actors, programmed in C++ or in Blueprints — code drawn as boxes joined by wires — and known for the best-looking 3D.**

## Before you start
<!-- bite: 5cd818f8-99da-4ebd-a275-cf32977ea335 -->

You need basic programming first: variables, functions, conditionals and loops → [[programming-fundamentals/index|Programming Fundamentals]]. Unreal's code is C++ and its visual scripting is Blueprints, and you should have read the core lesson [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]], because this subject teaches the same course ideas the Unreal way rather than re-teaching them here. Unreal also asks a lot of a computer — [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]] names a graphics card with up-to-date drivers, 16 gigabytes of memory or more, and tens of gigabytes of free disk space.

By the end of this lesson you can:

- say what Unreal Engine is for, in your own words;
- name the route through this subject, from first level to two shipped games;
- say what you will build: Rooftop Runner in 2D, then Market Maze in 3D;
- know what to ready before [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]]: that reading, a capable computer, and the engine 5 pieces planned there.

## What Unreal Engine is
<!-- bite: 7dff7f08-5031-4f25-909e-e407f8655835 -->

Unreal sits on the game-development core, as one engine's way of doing what the core course explains once. [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|Lesson 01]] states its terms plainly: Epic Games' engine, free to use with a royalty above a high threshold — check its current terms — and 3D-first, with a built-in plugin, Paper2D, providing the 2D sprites and tile maps Rooftop Runner needs.

Its model is Actor plus component, with a heavier framework than its siblings. The design to understand early is the pawn and controller split: a body driven by a player or by artificial intelligence without changing the body. Two programming routes run through everything. Its C++ is a dialect with its own system and memory rules, so ordinary C++ transfers about half. Blueprints are not a toy: the mature convention is systems work in C++, exposed so designers compose gameplay in Blueprints.

When is Unreal chosen? The answer: photorealism, and employment on large productions. The reason is what you get by default — high visual quality before you configure anything, from its lighting, geometry, physics and networking systems. Honest costs: scale and steepness — tens of gigabytes, long compiles, a wide learning curve, large builds, overkill for 2D and small games — and a royalty to model, not discover.

## Think of it like this
<!-- bite: f5785294-adca-4906-b94e-748c38a7a93b -->

Think of a large studio backlot. The things wheeled onto a set — a car, a doorway, a costumed performer — are the pieces placed in a level, each able to carry equipment: wheels, a working door, a costume. The performer is separate from whoever gives the cues, and can follow a director or another performer without being rebuilt.

That separation is the heart of it. Actors are the placeable pieces, components their equipment, and a controller the separate "brain" driving an actor that can be possessed by a player or by artificial intelligence.

**Where the analogy stops working.** Unreal is a framework with strong opinions, its own C++ dialect and long compiles. In networked games the split matters beyond convenience: the controller is where authority lives.

## The key ideas, before you start
<!-- bite: e2ab943c-87c6-47c7-8de5-1907f5287f44 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Everything in a level is an Actor.** Ada, a goat and a crate are Actors, and each one is made of components that draw it, bump into things or move it ([[game-development/engines/unreal/03-actors-components-and-the-game-loop|lesson 03]]).
2. **Blueprints and C++ do the same job.** A Blueprint is code drawn as boxes joined by wires; C++ is the typed version; a game can mix both ([[game-development/engines/unreal/04-blueprints-and-cpp|lesson 04]]).
3. **Actors act every frame.** Each Actor can run a little code on every tick of the game loop, and the engine handles physics and drawing around it ([[game-development/engines/unreal/03-actors-components-and-the-game-loop|lesson 03]]).
4. **Templates give you a head start.** The third-person template comes with a character, camera and controls already working, and you build the market around them ([[game-development/engines/unreal/14-into-3d-with-the-third-person-template|lesson 14]]).
5. **Goats think with behaviour trees.** Instead of one long script, a goat's choices (wander, chase, give up) are drawn as a tree the engine checks again and again ([[game-development/engines/unreal/19-behaviour-trees|lesson 19]]).

## What you'll learn in this subject
<!-- bite: 660ed7eb-1c8f-4c96-b915-c63f78c87095 -->

This subject builds the same two games as the library subjects, the Unreal way, in Blueprints and C++, and ships both within the lessons — Rooftop Runner as a download, since Unreal 5 does not build for the web. The ideas behind each step are taught once in [[game-development/index|Game Development]].

The lessons, in order:

- **Rooftop Runner (2D):** setting up; first level and Blueprint; Actors, components and the game loop; Blueprints and C++ side by side; input and running; jumping that feels good; tile-map level; camera; flipbook animation; goats; sound; menus and saving; packaging.
- **Market Maze (3D):** into 3D with the third-person template; market from a map; materials and lights; crates and physics; goats and behaviour trees; shopping list and clock; performance and shipping.

All 21 lessons on that route are written, but written, not run — each carries that warning until it has been built and played in the editor.

## Check your understanding
<!-- bite: 629fe649-4177-4404-a5c5-b7725665b877 -->

Try each one before you open the answer.

1. <!-- q: mcq id="dbf0bcda" -->
   In one engine, anything placeable in a level is one kind of object, and behaviour is attached to it in separate pieces. What are the placeable objects and the attached pieces called?

   - [x] Actors and components
   - [ ] GameObjects and components
   - [ ] Nodes and scenes

   <details><summary>Answer</summary>

   Actors and components. An Actor is anything placeable in a level; a component is behaviour attached to an actor. GameObjects are Unity's counterpart, and nodes are Godot's.

   </details>

2. <!-- q: open id="b29e66f4" -->
   In your own words, what will you build across this subject, and in what order?

   <details><summary>Answer</summary>

   Two games, the Unreal way: first Rooftop Runner, a 2D game, then Market Maze, a 3D game, and both are shipped within the lessons — Rooftop Runner as a packaged download rather than a web build.

   </details>

3. <!-- q: gap id="be39fc09" answers="Pawn" -->
   In Unreal's split, an actor that can be possessed and driven by a controller is called a ___.

   <details><summary>Answer</summary>

   Pawn. Separating the pawn body from its controller lets the same body be driven by a player or by artificial intelligence, and puts authority with the controller in multiplayer.

   </details>

## Before moving on
<!-- bite: 534df2ba-6ce2-4971-990f-8b699d875389 -->

**Done when** you can summarise this subject in your own words: what Unreal Engine is for, the route from first level to two shipped games, and the games you will build — and you know what [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]] will ask you to ready.

**Next:** [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|01 — Installing and Setting Up Unreal Engine]] gets the tool working. The project is then ready for your first level in [[game-development/engines/unreal/02-your-first-level|lesson 02]].

## Related
<!-- bite: a981f453-3ba0-4e54-abe9-04890144e301 -->

- [[game-development/engines/index|All game engines]] · [[game-development/engines/unreal/index|Unreal Engine subject index]]
- [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|01 — Installing and Setting Up Unreal Engine]]
- [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]: the core lesson this subject builds on

## About this lesson
<!-- bite: e2183baf-3d47-44a6-9832-43993a43c886 -->

**Level:** beginner in this lesson; the full subject is advanced. **Covers:** what Unreal Engine is, why it exists, and the route through this subject only. **Sources:** the [[game-development/engines/unreal/index|Unreal Engine subject index]] and [[game-development/engines/index|engines index]] for the definition and lesson route, the subject index's source line citing the Unreal Engine documentation, and [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]] for what to ready before it. The route's lessons are written, not run yet.
