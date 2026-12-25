---
id: 20c37c6d-e35b-499a-9d37-788aebe12032
---

# Introduction to Unity

**Unity is a game engine you program in C#, in which scenes are built from GameObjects — empty containers that gain behaviour from components attached to them.**

## Before you start
<!-- bite: 2fc961ef-5409-4231-9005-413b2bf7f8b8 -->

You need basic programming first: variables, functions, conditionals and loops → [[programming-fundamentals/index|Programming Fundamentals]]. Unity's language is [[languages/07-csharp/index|C#]], and you should have read the core lesson [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]], because this subject teaches the same course ideas the Unity way rather than re-teaching them here.

By the end of this lesson you can:

- say what Unity is for, in your own words;
- name the route through this subject, from first scene to two shipped games;
- say what you will build: Rooftop Runner in 2D, then Market Maze in 3D;
- know what to ready before [[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]]: the programming and core reading above, disk space, and the Unity 6 pieces that lesson is planned around.

## What Unity is
<!-- bite: b9fa805c-c5a2-49ce-a7b1-2ca2a4b7a3e3 -->

Unity sits on the game-development core, as one engine's way of doing what the core course explains once. [[game-development/engines/unity/01-installing-and-setting-up-unity|Lesson 01]] describes it as behind most indie and mobile games and a lot of virtual reality, and the engine with the most jobs. It comes in pieces you will meet by name: a Hub that installs editor versions and opens projects, an editor per project, and modules that add building for a platform. The personal licence is free below a revenue limit — check Unity's current terms when you sign up, as [[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]] says; licence terms on a proprietary engine are a dependency you do not control.

Its model is GameObject plus component — composition over inheritance. Behaviour comes from components attached to a container, many of them C# scripts you write, called by lifecycle hooks: per-frame work in one hook, fixed-step physics in another.

When is Unity chosen? The answer: for a job, for mobile or virtual reality work, and for the largest asset ecosystem. The first honest warning is fragmentation — three render pipelines, two input systems, two interface systems — so assets and tutorials for one part often miss another. Choose the modern combination at project start; that previews why [[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]] pins a specific editor line.

## Think of it like this
<!-- bite: d4dfdc8c-25a5-4a2c-af7d-8bcf763efd21 -->

Think of a film set built around empty crates. A crate by itself does nothing — it just sits there with a label. Tape a lamp to it and it lights the scene; strap wheels to it and it can be rolled across the floor; pin a script page to it and it follows written instructions. The crate is the container, and everything it can do comes from what you attach.

That is a GameObject and its components: the GameObject is the container in the scene, and components give it a transform, a renderer, a body, or behaviour written in C#.

**Where the analogy stops working.** Crates do not run code on a schedule. Unity components do: the engine calls lifecycle hooks on your scripts, and putting work in the per-frame hook instead of the fixed-step one is a real design distinction with real consequences. The analogy also hides Unity's size — the Hub, editor versions, modules and licences around the crates are part of the bargain.

## The key ideas, before you start
<!-- bite: b3a06204-15b5-4a20-9da3-f998bc72f0ca -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A GameObject is an empty container.** On its own it does nothing; Ada, a goat and the camera are all GameObjects ([[game-development/engines/unity/02-your-first-scene|lesson 02]] and [[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|lesson 03]]).
2. **Components give a GameObject its behaviour.** A picture, a collider and a physics body are components, and every C# script you write is a component too ([[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|lesson 03]]).
3. **Scripts run in two kinds of step.** One runs every frame for things you see, the other runs at a fixed pace for movement and physics, so jumps behave the same on every computer ([[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|lesson 03]]).
4. **A prefab is built once and placed many times.** Ada and the goat are prefabs, so a change to the prefab changes every copy in the level ([[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|lesson 03]] and [[game-development/engines/unity/09-goats|lesson 09]]).
5. **The engine does the heavy lifting.** Physics, tile maps, cameras and builds are built in, so you set them up more than you write them ([[game-development/engines/unity/06-the-level-as-a-tilemap|lesson 06]], [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]] and [[game-development/engines/unity/16-crates-and-physics|lesson 16]]).

## What you'll learn in this subject
<!-- bite: 927a145f-6690-4d70-9c90-50d8619ac473 -->

This subject builds the same two games as the library subjects, the Unity way, in C#, and ships both to itch.io in the lessons. The ideas behind each step are taught once in [[game-development/index|Game Development]].

The lessons, in order:

- **Rooftop Runner (2D):** setting up; first scene and C# script; GameObjects, components and the game loop; input and running; jumping that feels good; tilemap level; camera; sprites and animation; goats; sound; menus and saving; shipping.
- **Market Maze (3D):** into 3D; market from a map; third-person character and camera; crates and physics; goats that find their way; shopping list and clock; performance and shipping.

All 19 lessons on that route are written, but written, not run — each carries that warning until it has been built and played in the editor.

## Check your understanding
<!-- bite: 892ed482-1bb0-479a-9072-3739d806fb09 -->

Try each one before you open the answer.

1. <!-- q: mcq id="07a0bf64" -->
   In one engine, a scene object is an empty container with a transform, and it gains a renderer, a body and behaviour only from parts attached to it. What are the containers and the attached parts called?

   - [x] GameObjects and components
   - [ ] Nodes and signals
   - [ ] Actors and blueprints

   <details><summary>Answer</summary>

   GameObjects and components. Behaviour comes from components attached to the container, many of them C# scripts — composition over inheritance.

   </details>

2. <!-- q: open id="c8ec07bc" -->
   In your own words, what will you build across this subject, and in what order?

   <details><summary>Answer</summary>

   Two games, the Unity way: first Rooftop Runner, a 2D game, then Market Maze, a 3D game, and both are shipped to itch.io within the lessons.

   </details>

3. <!-- q: gap id="e23390bd" answers="Update" -->
   Unity physics work belongs in the fixed-step hook, FixedUpdate, rather than in the per-frame hook, ___.

   <details><summary>Answer</summary>

   Update. Putting physics in the per-frame hook makes behaviour frame-rate dependent; that is the most common Unity beginner bug.

   </details>

## Before moving on
<!-- bite: a888c230-148a-4287-837b-5852175d8379 -->

**Done when** you can summarise this subject in your own words: what Unity is for, the route from first scene to two shipped games, and the games you will build — and you know what [[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]] will ask you to ready.

**Next:** [[game-development/engines/unity/01-installing-and-setting-up-unity|01 — Installing and Setting Up Unity]] gets the tool working. The project is then ready for your first scene in [[game-development/engines/unity/02-your-first-scene|lesson 02]].

## Related
<!-- bite: 092d3098-4dd4-47ab-b7d3-f48aff0cb91b -->

- [[game-development/engines/index|All game engines]] · [[game-development/engines/unity/index|Unity subject index]]
- [[game-development/engines/unity/01-installing-and-setting-up-unity|01 — Installing and Setting Up Unity]]
- [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]: the core lesson this subject builds on

## About this lesson
<!-- bite: 3380a587-844e-4c43-a9a0-2a10a53ce514 -->

**Level:** beginner in this lesson; the full subject is intermediate. **Covers:** what Unity is, why it exists, and the route through this subject only. **Sources:** the [[game-development/engines/unity/index|Unity subject index]] and [[game-development/engines/index|engines index]] for the definition and lesson route, the subject index's source line citing the Unity documentation and public licensing reporting, and [[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]] for what to ready before it. The route's lessons are written, not run yet.
