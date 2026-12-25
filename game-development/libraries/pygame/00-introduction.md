---
id: 2f9e963d-8214-4a71-b58d-58ac17b42129
---

# Introduction to Pygame

**Pygame is a Python library for making two-dimensional games: it opens a window, draws pictures, plays sounds and reads the keyboard, and leaves the rest of the game to you.**

## Before you start
<!-- bite: 157b949f-4c33-4b68-8d76-be41cb17d6cb -->

[[game-development/libraries/pygame/01-installing-python-and-pygame|Lesson 01]] assumes Python basics such as variables, functions, conditionals and loops (see [[languages/06-python/index|Python]]), and that you can open a terminal and run a command (see [[devops/01-linux/index|Linux and the shell]]). [[game-development/libraries/pygame/01-installing-python-and-pygame|Lesson 01]] then sets up Python, Pygame and an editor on your system.

By the end of this lesson you can:

1. Say what Pygame provides and what you still write yourself.
2. Name the two games in order.
3. Say why the second game is a raycaster.

## What Pygame is
<!-- bite: 90c329ab-6e47-4a92-9a43-56cc3025e288 -->

It has been around since 2000, and many people wrote their first game in it. This subject uses pygame-ce, the community edition kept more actively up to date; your code still talks to it as Pygame.

There is no editor and no scene tree. You write the game loop, physics and collisions yourself, which is the point of the library subjects: once you have written a jump or a camera, an engine's version is easier to read.

Pygame is excellent for two-dimensional games, but it does not draw three-dimensional scenes itself.

## Think of it like this
<!-- bite: 1ba14ecc-2384-4d2c-9708-d152bf58a56c -->

Think of Pygame as a workbench handed to a carpenter. The bench is ready to work on, the tools for drawing and playing sound are laid out, and the keys are within reach. You still design the furniture and build every piece yourself: the running, jumping, colliding and scoring are your code.

The analogy stops there. A carpenter's tools mostly wait to be picked up, but a game must call its drawing and input tools again and again, every frame, in a loop you write and time yourself.

## The key ideas, before you start
<!-- bite: 81b20474-a0b5-4b0c-a5d4-a9c6f7238148 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A game is a loop.** Many times a second it reads the keys, moves everything a little and draws a fresh picture, and the time since the last frame keeps the speed the same on fast and slow computers ([[game-development/libraries/pygame/03-the-game-loop-1|lesson 03]] and [[game-development/libraries/pygame/04-the-game-loop-2|lesson 04]]).
2. **Each frame redraws the whole window.** You draw everything onto a hidden picture, then show it all at once, so the player never sees half a frame ([[game-development/libraries/pygame/02-your-first-window|lesson 02]]).
3. **The level is a grid.** Rooftops are cells in a grid, so drawing the level and checking what Ada is touching both become simple lookups ([[game-development/libraries/pygame/07-the-level-as-a-grid|lesson 07]] to [[game-development/libraries/pygame/09-collisions-2|lesson 09]]).
4. **Good feel comes from small numbers.** Gravity, jump height and a few frames of grace after leaving a ledge decide whether the game feels fair, so you tune them by playing ([[game-development/libraries/pygame/06-running-and-gravity|lesson 06]] and [[game-development/libraries/pygame/10-jumping-that-feels-good|lesson 10]]).
5. **Market Maze is 3D drawn from a flat map.** Pygame has no 3D, so you cast one ray per column of the screen across the map and draw a taller wall where the ray hits something close ([[game-development/libraries/pygame/20-into-3d-casting-rays|lesson 20]] to [[game-development/libraries/pygame/22-walls-in-perspective|lesson 22]]).

## What you'll learn in this subject
<!-- bite: f32ce5d8-8a79-4bc7-82ae-1eaa102a422f -->

This subject builds the same two games as the other library subjects, in Python:

- **Rooftop Runner** ([[game-development/libraries/pygame/01-installing-python-and-pygame|lesson 01]]–[[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]]), a two-dimensional platformer. Ada runs and jumps across Lagos rooftops, collects puff-puff, stomps the goats and reaches the flag. You pass through the first window, the game loop, input, gravity, the level as a grid, collisions, jump feel, the camera, sprites, the goats, sound, screens, saving, performance and shipping.
- **Market Maze** ([[game-development/libraries/pygame/20-into-3d-casting-rays|lesson 20]]–[[game-development/libraries/pygame/27-shipping-market-maze|lesson 27]]). With no three-dimensional drawing of its own, Pygame builds this game as a raycaster: a first-person view drawn from a flat market map, the trick behind the first 3D shooters. You cast rays, build walls in perspective, walk and turn, collide with stalls, send goats across the grid, and finish with the shopping list, the clock and shipping.

The ideas behind each step are taught once in [[game-development/index|Game Development]]; these lessons put them into practice. By the end you will have two finished, shipped games, every part of both written by you.

## Check your understanding
<!-- bite: 115fb755-e4a7-412c-8989-f429bd180ca5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cf3c5003" -->
   Which of these does Pygame itself provide?

   - [x] A window, drawing, sound, and keyboard reading
   - [ ] A level editor and a built-in scene tree
   - [ ] The game loop, written for you
   - [ ] Three-dimensional drawing

   <details><summary>Answer</summary>

   Pygame opens the window, draws, plays sound and reads keys. The loop and collisions are yours, there is no editor, and it does not draw in 3D.

   </details>

2. <!-- q: open id="6d2c08c4" -->
   In your own words, why is Market Maze a raycaster instead of an ordinary three-dimensional game?

   <details><summary>Answer</summary>

   Model answer: Pygame has no 3D drawing of its own, so the first-person view is drawn from the flat market map instead, with wall height coming from distance.

   </details>

3. <!-- q: gap id="085d154d" answers="two-dimensional|2D" -->
   Pygame is a library for making ___ games.

   <details><summary>Answer</summary>

   Two-dimensional. Sprites, tiles and collisions all happen on a flat picture, redrawn every frame.

   </details>

## Before moving on
<!-- bite: f202b1cc-56d7-4bf7-9fb4-8cff85842f13 -->

Done when you can summarise this subject in your own words: what Pygame provides, what you still write, the two games in order, and why the second is a raycaster.

**Next:** [[game-development/libraries/pygame/01-installing-python-and-pygame|Installing Python and Pygame]] — setting up Python, Pygame and your editor.

## Related
<!-- bite: 91a4c4dd-d3f7-4260-9437-496640448493 -->

- [[game-development/libraries/index|Game Libraries]] — the three library subjects and their shared games.
- [[game-development/libraries/pygame/01-installing-python-and-pygame|Installing Python and Pygame]] — [[game-development/libraries/pygame/01-installing-python-and-pygame|lesson 01]], the set-up this introduction points to.
- [[game-development/index|Game Development]] — the theory behind each step.

## About this lesson
<!-- bite: bb69973d-5e15-4b54-ac23-a7776f6fd45f -->

- **Level:** beginner. It covers what Pygame is, the route and what to have ready.
- **Sources:** the [[game-development/libraries/pygame/index|Pygame subject index]] and [[game-development/libraries/pygame/01-installing-python-and-pygame|lesson 01]]. Read this first, then [[game-development/libraries/pygame/01-installing-python-and-pygame|lesson 01]].
