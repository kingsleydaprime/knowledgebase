---
id: 31bfc85d-a380-4651-b0a5-ade17b9ba45d
---

# Introduction to raylib

**raylib is a small library, written in C, for making games: it opens a window, draws in two and three dimensions, plays sound and reads input, with nothing hidden behind an editor.**

## Before you start
<!-- bite: 1681d3cc-0481-4244-868a-fe6b57ff24fe -->

[[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|Lesson 01]] assumes C basics such as variables, functions, conditionals, loops and structs (see [[languages/04-c/index|C]]), and that you can open a terminal and run a command (see [[devops/01-linux/index|Linux and the shell]]). [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|Lesson 01]] then sets up a C compiler, raylib itself and an editor on your system.

By the end of this lesson you can:

1. Say what raylib provides and what it leaves to you.
2. Name the two games in order.
3. Say why plain C is part of the point.

## What raylib is
<!-- bite: 60375c7b-6574-477f-b7e5-14474cc9f09d -->

Many people use it to learn how engines work underneath. There is no editor and nothing hidden: you write the game loop, physics and collisions yourself, and you manage your own memory.

Unlike Pygame, raylib draws in both two and three dimensions, so both games here use its own drawing. It has no physics engine, so falling and bouncing things are written by hand where needed.

## Think of it like this
<!-- bite: 6f63a2c2-48d6-4bf3-ad61-7cbc965d1700 -->

Think of raylib as a bicycle with its chain guard taken off. You can watch the pedals push the chain and the chain drive the back wheel, because nothing is covered over. A full game engine is more like a car with the bonnet shut: comfortable, but the working parts are out of sight. raylib does the window, drawing, sound and input, and leaves the moving parts visible in your own code, frame by frame.

The analogy stops there. raylib is not an unfinished machine: its drawing, sound and input tools are finished. What stays visible is what your game does every frame, not every bolt underneath.

## The key ideas, before you start
<!-- bite: 50b0a9d9-1703-4d96-b671-927ac3520c41 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A game is a loop.** Many times a second it reads the keys, moves everything a little and draws a fresh picture, and the time since the last frame keeps the speed the same on fast and slow computers ([[game-development/libraries/raylib/03-the-game-loop-1|lesson 03]] and [[game-development/libraries/raylib/04-the-game-loop-2|lesson 04]]).
2. **What you load, you unload.** In C nothing tidies up for you, so every picture, sound and model you load is freed again when you are done with it ([[game-development/libraries/raylib/12-sprites-and-animation|lesson 12]]).
3. **The level is a grid.** Rooftops are cells in a grid, so drawing the level and checking what Ada is touching both become simple lookups ([[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]] to [[game-development/libraries/raylib/09-collisions-2|lesson 09]]).
4. **Good feel comes from small numbers.** Gravity, jump height and a few frames of grace after leaving a ledge decide whether the game feels fair, so you tune them by playing ([[game-development/libraries/raylib/06-running-and-gravity|lesson 06]] and [[game-development/libraries/raylib/10-jumping-that-feels-good|lesson 10]]).
5. **The same small library does real 3D.** You set up a 3D camera, move things with transforms and even write your own crate physics, so nothing is hidden ([[game-development/libraries/raylib/20-into-3d|lesson 20]] to [[game-development/libraries/raylib/27-crates-with-your-own-physics|lesson 27]]).

## What you'll learn in this subject
<!-- bite: fd6e080d-10dc-4cd2-b608-05d8d4959fae -->

This subject builds the same two games as the other library subjects, in C:

- **Rooftop Runner** ([[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]]–[[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]]), a two-dimensional platformer. Ada runs and jumps across Lagos rooftops, collects puff-puff, stomps the goats and reaches the flag. You pass through the first window, the game loop, input, gravity, the level as a grid, collisions, jump feel, the camera, sprites, the goats, sound, screens, saving, performance and shipping.
- **Market Maze** ([[game-development/libraries/raylib/20-into-3d|lesson 20]]–[[game-development/libraries/raylib/31-shipping-market-maze|lesson 31]]), a genuine three-dimensional game. You set up a 3D camera, learn transforms, build the market from a grid, add models, materials and lights, follow the player, move relative to the camera, collide with stalls, write simple physics for crates, send goats across the grid, and finish with the shopping list, the clock, the frame budget and shipping.

The ideas behind each step are taught once in [[game-development/index|Game Development]]; these lessons put them into practice. By the end you will have two finished, shipped games, every part of both written by you.

## Check your understanding
<!-- bite: 024b2ecb-c9c3-4838-a1a3-93d8df686d16 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7abb79ef" -->
   Which of these does raylib itself provide?

   - [x] A window, two- and three-dimensional drawing, sound, and input reading
   - [ ] An editor with a scene tree
   - [ ] A physics engine
   - [ ] The game loop, written for you

   <details><summary>Answer</summary>

   raylib opens the window, draws in 2D and 3D, plays sound and reads input. There is no editor or physics engine, and the loop is yours to write.

   </details>

2. <!-- q: open id="76a6ac09" -->
   In your own words, what does plain C with raylib let you see that a shut engine would hide?

   <details><summary>Answer</summary>

   Model answer: exactly what the game does every frame — timing, movement, collision tests and the memory you manage — because nothing sits behind an editor.

   </details>

3. <!-- q: gap id="a5366599" answers="three-dimensional|3D" -->
   Unlike Pygame, raylib draws in two dimensions and in ___ dimensions.

   <details><summary>Answer</summary>

   Three-dimensional. It has its own 3D camera, models, materials and lights.

   </details>

## Before moving on
<!-- bite: e7f830a9-0836-46af-be15-5a5a652c4756 -->

Done when you can summarise this subject in your own words: what raylib provides, what it leaves to you, the two games in order, and why plain C is part of the point.

**Next:** [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|Installing a C Compiler and raylib]] — setting up a compiler, raylib and your editor.

## Related
<!-- bite: 254a097d-c3f8-454f-b886-60fc63a2db39 -->

- [[game-development/libraries/index|Game Libraries]] — the three library subjects and their shared games.
- [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|Installing a C Compiler and raylib]] — [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]], the set-up this introduction points to.
- [[game-development/index|Game Development]] — the theory behind each step.

## About this lesson
<!-- bite: 59c42ef2-4ffb-4b7c-bfba-b6e397841771 -->

- **Level:** beginner for readers who know C basics. It covers what raylib is, the route and what to have ready.
- **Sources:** the [[game-development/libraries/raylib/index|raylib subject index]] and [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]]. Read this first, then [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]].
