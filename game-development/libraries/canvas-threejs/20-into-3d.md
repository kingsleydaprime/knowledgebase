---
id: a12c35d6-fd0e-42a8-96be-6bfe69d72ff9
---

# Into 3D with Three.js

**Three.js is a library that draws 3D scenes in the browser.**

## Before you start
<!-- bite: d0b2e71f-9baa-4f23-ab09-3f8a717d6388 -->

You've shipped [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|Rooftop Runner]], and read [[game-development/20-space-and-transforms|Space and Transforms]] and [[game-development/21-the-3d-rendering-pipeline|The 3D Rendering Pipeline]] in the core subject.

After this lesson you will be able to:

- make a Vite project with Three.js in it;
- set up the three things every Three.js game needs: a scene, a camera and a renderer;
- turn a box on the same fixed-timestep loop Rooftop Runner used.

## What Three.js is
<!-- bite: 72820fe4-00cd-4d49-a9f4-572206aa68b3 -->

In Rooftop Runner we painted every rectangle ourselves. Once the world has depth, something has to work out what the camera sees, so who draws it now? You describe the world as objects (a box here, a light there, a camera looking at them) and Three.js sends it all to the graphics card through **WebGL**, the browser's way of talking to the GPU.

So the split of work changes. In Rooftop Runner your `draw()` painted every pixel itself. Now you only keep the objects in the right places, and one call, `renderer.render(scene, camera)`, draws the frame. The game loop, the input and the rules are still yours, exactly as before.

## What we'll build: Market Maze
<!-- bite: 270ad2ba-3c82-4731-9546-fd0b3ebe733d -->

**Market Maze** is a third-person 3D game. Ada walks through a covered market, 12 by 10 cells of 2 m each, to pick up five things on her shopping list (tomatoes, yam, onions, rice and fish) and reach the exit before the market closes in 120 seconds. Goats wander the walkways, find their way to her, and every bump costs her 10 seconds.

![The Market Maze map from above: 12 by 10 cells of 2 m, stalls in brown, five shopping-list items, Ada top-left, a goat, and the exit at the bottom](../../images/gd3-market-map.svg)

[[game-development/libraries/canvas-threejs/20-into-3d|Lesson 20]] to [[game-development/libraries/canvas-threejs/31-shipping-market-maze|lesson 31]] build it one piece at a time, the same way [[game-development/libraries/canvas-threejs/02-your-first-frame|lesson 02]] to [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|lesson 19]] built Rooftop Runner.

## Terms used in this lesson
<!-- bite: edf58664-bbb8-4bc2-a40d-392e9280fc53 -->

1. **Scene**: The scene is the container for everything in the world. Whatever you `add` to it can be drawn.
2. **Mesh**: A mesh is one visible object. It joins a shape (the geometry, such as a box) to a look (the material, such as "flat orange").
3. **Perspective camera**: A perspective camera sees the way an eye does, so things further away look smaller. Its field of view (fov) is how wide it sees, in degrees from top to bottom.
4. **Renderer**: The renderer is the object that turns the scene, seen through the camera, into pixels on a canvas.
5. **Aspect ratio**: The aspect ratio is the canvas width divided by its height. The camera needs it, or circles come out as ovals.

## Step 1: make the project
<!-- bite: 655a4355-6736-44a0-b67d-5abc84e5c2b4 -->

In the folder where you keep projects:

```bash
npm create vite@latest market-maze -- --template vanilla-ts
cd market-maze
npm install three@0.170.0
npm install --save-dev @types/three@0.170.0
```

Clear out the starter files as in [[game-development/libraries/canvas-threejs/02-your-first-frame|lesson 02]]. Then copy `loop.ts` from Rooftop Runner into `src/`. The fixed timestep doesn't care whether the world is flat or not.

**Done when** `npm run dev` opens a blank page with no errors in the browser console.

## Step 2: a scene, a camera and a renderer
<!-- bite: 3a1cc317-5088-428b-a070-c36a0e80add8 -->

Put one canvas in `index.html`, `<canvas id="game"></canvas>`, and start `src/main.ts`:

```ts
import * as THREE from "three";

const canvas = document.querySelector<HTMLCanvasElement>("#game")!;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));   // sharp on phones, but never more than 2 × 2
renderer.setSize(1280, 720);

const scene = new THREE.Scene();
scene.background = new THREE.Color("#bae6fd");

// 60° from top to bottom, 1280/720 wide, and draw only what is between 0.1 m and 100 m away.
const camera = new THREE.PerspectiveCamera(60, 1280 / 720, 0.1, 100);
camera.position.set(0, 2, 5);   // 2 m up, 5 m back
camera.lookAt(0, 0, 0);
```

## Step 3: a box on the fixed loop
<!-- bite: cd119d2b-f2dc-4e76-9e12-36739fdbea74 -->

```ts
import { advance, newLoop } from "./loop.ts";

const box = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshNormalMaterial());
scene.add(box);

const loop = newLoop();
let last = performance.now();
function frame(now: number) {
  advance(loop, (now - last) / 1000, (dt) => {
    box.rotation.y += 1.2 * dt;   // 1.2 radians a second
  });
  last = now;
  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
```

`MeshNormalMaterial` colours each face by the way it points, so you can see the box turn before there are any lights.

**Done when** a box with differently coloured faces turns slowly in the middle of a pale blue page, at the same speed on a 60 Hz screen and a 144 Hz one.

## Seeing the camera
<!-- bite: 2fc1eba9-0897-42f6-9411-c61ceb5c0201 -->

![Seen from the side: points (1, 0, -5) and (2, 0, -10) lie on the same line through the camera, so both land at screen x 764.7](../../images/gd3-perspective.svg)

A point twice as far away has to be twice as far to the side to land on the same pixel. So move `camera.position` from z = 5 to z = 10 and the box looks half as tall. Rooftop Runner never did this: there, a tile was 32 pixels wherever it was.

## Your project so far
<!-- bite: b054a8b7-73fa-44ec-914b-c472c89d080c -->

```text
market-maze/
├── index.html     one canvas
└── src/
    ├── main.ts    renderer, scene, camera; a box turning on the loop
    └── loop.ts    copied from Rooftop Runner
```

## Common pitfalls
<!-- bite: 9bba129b-8163-4acc-83ae-72f5ad4b709e -->

1. **A black or empty page.** The camera is inside the box or looking away from it. Check `camera.position` and `lookAt`.
2. **A squashed box.** The camera's aspect ratio doesn't match the canvas. Use the same width and height in both.
3. **Turning in `frame`, not in the step.** Then the box spins faster on a faster screen, the bug [[game-development/libraries/canvas-threejs/03-the-game-loop-1|lesson 03]] fixed.

## Check your understanding
<!-- bite: 18b64b39-1985-4c1c-99c8-eed123ec99eb -->

1. <!-- q: exact id="c63cf3e7" answer="1.78" tolerance="0.01" -->
   A canvas is 1600 × 900 pixels. What aspect ratio does its camera need, to two decimal places?

   <details><summary>Answer</summary>

   1600 / 900 = 1.78.

   </details>

2. <!-- q: exact id="076786bd" answer="3686400" -->
   The renderer is 1280 × 720, the phone's `devicePixelRatio` is 3, and the code caps it at 2. How many pixels does the GPU fill each frame?

   <details><summary>Answer</summary>

   The ratio used is min(3, 2) = 2, so 1280 × 2 by 720 × 2 = 2560 × 1440 = 3,686,400.

   </details>

3. <!-- q: exact id="b4b65c2e" answer="0.9" tolerance="0.001" -->
   The box turns 1.5 radians a second, one 1/60 s step at a time. How many radians has it turned after 36 steps?

   <details><summary>Answer</summary>

   36 steps × 1/60 s = 0.6 s, and 1.5 × 0.6 = 0.9 radians.

   </details>

## Before moving on
<!-- bite: 7311df7d-a403-4c13-9741-252518f5582f -->

You're done when the box turns at the same speed on any screen.

**Next:** [[game-development/libraries/canvas-threejs/21-transforms-and-the-scene-graph/index|Transforms and the Scene Graph]]. One box turning on the spot is easy. A market full of stalls with signs on them needs objects that carry other objects.

## About this lesson
<!-- bite: d0b16814-9951-4486-8ea7-775903822bb2 -->

- **Not run yet:** the browser steps haven't been run, so what the page shows is what it should show. Listed in labs/README.md under "Market Maze in the browser".
- **Level:** intermediate. The first on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
