---
id: d862ffe3-d413-4de6-acb1-6951b07956ce
---

# Introduction to Canvas and Three.js

**Canvas and Three.js are how this subject builds two complete games in TypeScript in the browser: the first drawn on the browser's canvas, the second drawn in three dimensions with Three.js.**

## Before you start
<!-- bite: 53ddc33c-420b-4ec2-a5cc-731db6939d72 -->

The subject assumes TypeScript or JavaScript basics such as variables, functions, objects, conditionals and loops (see [[programming-fundamentals/index|Programming Fundamentals]]). [[game-development/libraries/canvas-threejs/01-installing-node-and-vite|Lesson 01]] installs Node and npm, which run the TypeScript labs, and sets up the project. The theory lives in [[game-development/index|Game Development]], whose opening notes [[game-development/libraries/canvas-threejs/02-your-first-frame|lesson 02]] asks you to read.

By the end of this lesson you can:

1. Say what each tool draws: the browser canvas, and Three.js in three dimensions.
2. Name the two games in order.
3. Say what to have ready before [[game-development/libraries/canvas-threejs/01-installing-node-and-vite|lesson 01]].

## What Canvas and Three.js are
<!-- bite: b8011508-73c5-4f5d-88cc-abb3cac33aec -->

The canvas is the part of a web page your code paints on directly — a rectangle of pixels you fill yourself, rather than buttons and text boxes laid out for you. That control of every pixel is what a two-dimensional game wants.

Three.js is a library for drawing three-dimensional scenes in the browser. Together they cover both games here: you write the loop, physics, collisions and enemies yourself, with no game editor in between.

One honest note on the lessons: they are not all stored the same way. Some are single files in this folder; many middle lessons live in their own folders. The lesson numbers give the order either way — follow the numbers, not the file shapes.

## Think of it like this
<!-- bite: 658f85f1-c707-42f8-aeff-4d2a94ca564e -->

Think of the browser as a stage almost every computer and phone already has in the room. The canvas is a drawing board on that stage: your code paints every pixel, frame after frame, and nothing appears unless you paint it. Three.js dresses the same stage in three dimensions, with a camera looking at lit objects placed in space. Because the stage is the browser, there is little to bring with you, and shipping a game means handing over the finished files.

The analogy stops at the stage doors. A set stays put once built; a browser game must redraw many times a second, at the same speed on a slow laptop and a fast monitor, on screens of many sizes.

## The key ideas, before you start
<!-- bite: ad7b15d3-59e6-40fb-831f-4aa3248d2b88 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A game is a loop.** Many times a second it reads the keys, moves everything a little and draws a fresh picture, and the time since the last frame keeps the speed the same on fast and slow computers ([[game-development/libraries/canvas-threejs/03-the-game-loop-1|lesson 03]] and [[game-development/libraries/canvas-threejs/04-the-game-loop-2/index|lesson 04]]).
2. **Nothing stays on the canvas by itself.** Each frame you clear it and draw Ada, the goats and the rooftops again from scratch ([[game-development/libraries/canvas-threejs/02-your-first-frame|lesson 02]]).
3. **The level is a grid.** Rooftops are cells in a grid, so drawing the level and checking what Ada is touching both become simple lookups ([[game-development/libraries/canvas-threejs/07-the-level-as-a-grid/index|lesson 07]] to [[game-development/libraries/canvas-threejs/09-collisions-2/index|lesson 09]]).
4. **Good feel comes from small numbers.** Gravity, jump height and a few frames of grace after leaving a ledge decide whether the game feels fair, so you tune them by playing ([[game-development/libraries/canvas-threejs/06-running-and-gravity/index|lesson 06]] and [[game-development/libraries/canvas-threejs/10-jumping-that-feels-good/index|lesson 10]]).
5. **In 3D you describe a scene instead of drawing it.** You place objects, lights and a camera, and Three.js draws the market as the camera sees it ([[game-development/libraries/canvas-threejs/20-into-3d|lesson 20]] to [[game-development/libraries/canvas-threejs/23-meshes-materials-and-lights/index|lesson 23]]).

## What you'll learn in this subject
<!-- bite: 508ef91d-3f8e-4a7b-bd3b-53a921130bcc -->

Two complete games, from an empty folder to one anyone can play:

- **Rooftop Runner** ([[game-development/libraries/canvas-threejs/01-installing-node-and-vite|lesson 01]]–[[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|lesson 19]]), a two-dimensional platformer. Ada runs and jumps across Lagos rooftops, collects puff-puff, stomps the goats and reaches the flag. You pass through the first frame, the game loop, input, gravity, the level as a grid, collisions, jump feel, the camera, sprites, the goats, sound, menus, saving and shipping.
- **Market Maze** ([[game-development/libraries/canvas-threejs/20-into-3d|lesson 20]]–[[game-development/libraries/canvas-threejs/31-shipping-market-maze|lesson 31]]), a three-dimensional game with Three.js. Find everything on the shopping list before the market closes, while goats find their way to you. You pass through a scene and camera, transforms, the market grid, meshes and lights, a following camera, moving relative to it, colliding with stalls, a physics engine, goats on the grid, the frame budget and shipping.

By the end you will be able to build and ship a browser game and explain every part of it, because you wrote each part yourself.

## Check your understanding
<!-- bite: ef9a1c34-9cf8-45c9-81b4-a0bb07300cf1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="45e1bc42" -->
   What does each tool draw in this subject?

   - [x] Canvas draws the two-dimensional game; Three.js draws the three-dimensional game
   - [ ] Canvas draws the three-dimensional game; Three.js draws the menus
   - [ ] Both draw the same two-dimensional game in different browsers
   - [ ] Three.js draws both games and the canvas holds the page text

   <details><summary>Answer</summary>

   The canvas carries Rooftop Runner, pixel by pixel. Three.js draws Market Maze, with its scene, camera and lights.

   </details>

2. <!-- q: open id="860bfabf" -->
   In your own words, why is the browser convenient for learning games, according to this subject?

   <details><summary>Answer</summary>

   Model answer: there is almost nothing to install, every device already runs a browser, and shipping means handing over the web files.

   </details>

3. <!-- q: gap id="35a81c9d" answers="TypeScript" -->
   Both games are built in ___ and run through Node while you learn.

   <details><summary>Answer</summary>

   TypeScript, with JavaScript basics underneath it.

   </details>

## Before moving on
<!-- bite: 782f5d03-5b35-42a4-958b-a2dc6c144098 -->

Done when you can summarise this subject in your own words: what each tool draws, the two games in order, what to have ready before [[game-development/libraries/canvas-threejs/01-installing-node-and-vite|lesson 01]], and that lesson numbers — not file shapes — are the route.

**Next:** [[game-development/libraries/canvas-threejs/01-installing-node-and-vite|Installing Node and Vite]] — Node, a Vite project and an editor, each with a check that it works.

## Related
<!-- bite: f852c39d-ef50-476f-93da-4fe70ed1d04d -->

- [[game-development/libraries/index|Game Libraries]] — the three library subjects and their shared games.
- [[game-development/libraries/canvas-threejs/01-installing-node-and-vite|Installing Node and Vite]] — [[game-development/libraries/canvas-threejs/01-installing-node-and-vite|lesson 01]], the set-up this introduction points to.
- [[game-development/index|Game Development]] — the theory these lessons put into practice.

## About this lesson
<!-- bite: 7d3c6895-6845-4dbd-a5ab-e211e49527a6 -->

- **Level:** beginner. It covers what Canvas and Three.js are, the route and what to have ready.
- **Sources:** the [[game-development/libraries/canvas-threejs/index|Canvas and Three.js subject index]] and [[game-development/libraries/canvas-threejs/01-installing-node-and-vite|lesson 01]]. Read this first, then [[game-development/libraries/canvas-threejs/01-installing-node-and-vite|lesson 01]] by number.
