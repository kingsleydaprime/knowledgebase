---
id: 4f56d3b0-1b83-49a3-994a-05a112803e13
---

# Your First Frame

Every game is a picture redrawn many times a second. So where do we draw the first one? On a canvas.

## Before you start
<!-- bite: 73581eec-d844-493c-b202-70988f4744a5 -->

You need Node 22.18 or later and npm, and you've read [[game-development/01-what-game-development-actually-is|What Game Development Actually Is]] and [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]].

After this lesson you will be able to:

- make a Vite project for a TypeScript game;
- put a 640 × 352 canvas on a page and draw on it;
- say where (0, 0) is on a canvas and which way y grows.

## What a canvas is
<!-- bite: 23929020-1a77-49c5-8511-9aca0cbbde2e -->

A **canvas** is a rectangle of pixels on a web page that your code can paint on. You don't place buttons or text boxes on it the way you would in a normal page; you say "fill this rectangle blue" and the pixels change. That's exactly what a game wants: full control of every pixel, every frame.

Our game, **Rooftop Runner**, will be 640 pixels wide and 352 high. That's 20 tiles of 32 pixels across and 11 down, which is why the height isn't a rounder number. By the end of this lesson the canvas will show a sky and Ada, drawn for now as a small blue box.

## Where we stopped
<!-- bite: 372297e4-7a82-42c4-99de-23e259d94088 -->

Nowhere yet: this is the first lesson. There's no project folder.

## Think of it like this
<!-- bite: c2cbf5ee-4caf-4a9b-aaa8-13217bc05c99 -->

Think of the canvas as graph paper turned upside down. On graph paper (0, 0) is the bottom-left and y goes up. On a screen, (0, 0) is the **top-left** corner and y goes **down**, because screens were always drawn line by line from the top.

![The 640 by 352 canvas with (0, 0) at the top-left, x growing right, y growing down, and Ada as a 20 by 28 box drawn by fillRect at (100, 200)](../../images/gd-canvas-coords.svg)

So `fillRect(100, 200, 20, 28)` paints a box whose top-left corner is 100 pixels from the left and 200 from the **top**. Remember the flip: in this game, falling means y getting **bigger**.

## Terms used in this lesson
<!-- bite: 79de8ffb-5602-4973-a7d4-943125b2e708 -->

1. **Canvas**: A canvas is an HTML element, `<canvas>`, that holds a grid of pixels your code can draw on.
2. **Context**: The context is the object you draw with. You get it from the canvas with `getContext("2d")`, and it has the drawing methods such as `fillRect`.
3. **Vite**: Vite is a tool that serves your TypeScript to the browser while you work, reloading the page when you save, and later packs it into plain files for the web.

## Step 1: make the project
<!-- bite: 7bbf082a-6032-46be-9cb9-e4ef6dcfa7d3 -->

In a terminal, in the folder where you keep projects:

```bash
npm create vite@latest rooftop-runner -- --template vanilla-ts
cd rooftop-runner
npm install
```

Vite makes a small starter app. Delete what you don't need: `src/counter.ts`, `src/typescript.svg`, `public/vite.svg` and everything in `src/style.css`.

**Done when** `npm run dev` prints a local address such as `http://localhost:5173/` and the page opens.

## Step 2: the page
<!-- bite: ffce2953-8f7a-4efa-956f-5b3df3ffbda1 -->

Replace `index.html` with a page that holds one canvas:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>Rooftop Runner</title>
    <style>
      body { margin: 0; background: #111827; display: grid; place-items: center; height: 100vh; }
      canvas { width: 960px; image-rendering: pixelated; }
    </style>
  </head>
  <body>
    <canvas id="game" width="640" height="352"></canvas>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
```

Look at the two sizes. `width="640" height="352"` is how many pixels the canvas **has**; the CSS `width: 960px` is how big it **looks**, 1.5 times larger. `image-rendering: pixelated` keeps the blown-up pixels sharp instead of blurry.

## Step 3: draw the first frame
<!-- bite: 2491cfea-51d8-48ea-9a90-6ed6031afdd7 -->

Replace `src/main.ts`:

```ts
const canvas = document.querySelector<HTMLCanvasElement>("#game")!;
const ctx = canvas.getContext("2d")!;

ctx.fillStyle = "#7dd3fc";            // sky
ctx.fillRect(0, 0, 640, 352);

ctx.fillStyle = "#b45309";            // one rooftop along the bottom
ctx.fillRect(0, 288, 640, 64);

ctx.fillStyle = "#2563eb";            // Ada, for now a box
ctx.fillRect(100, 200, 20, 28);
```

The `!` tells TypeScript "this won't be null": we know the page has a canvas called `game`.

**Done when** the page shows a light-blue sky, a brown strip along the bottom and a small blue box standing above it, a little left of centre.

## Your project so far
<!-- bite: c4dc9539-6cbe-486c-9d91-84afa99a0771 -->

```text
rooftop-runner/
├── index.html        the page with one 640 × 352 canvas
├── package.json
└── src/
    └── main.ts       draws one frame: sky, rooftop, Ada
```

Nothing moves yet: we drew one frame and stopped. A game draws a new frame about 60 times a second.

## Common pitfalls
<!-- bite: 4af9ff34-aca4-4f3d-b7d7-3b788c468ea2 -->

1. **Setting the size only in CSS.** A canvas with no `width` and `height` attributes has 300 × 150 pixels, stretched to whatever CSS says, and everything looks blurry and squashed.
2. **Forgetting that y grows downwards.** "Move Ada up" means **subtracting** from y.
3. **Drawing in the wrong order.** The canvas paints over itself, so the sky must be drawn first, or it covers Ada.

## Check your understanding
<!-- bite: c1d88dd1-6239-4448-82cb-17ad45f90fec -->

1. <!-- q: mcq id="1a2b3c4d" -->
   On a 640 × 352 canvas, where is the point (0, 0)?

   - [ ] the bottom-left corner
   - [x] the top-left corner
   - [ ] the centre
   - [ ] the top-right corner

   <details><summary>Answer</summary>

   The top-left corner. x grows to the right and y grows downwards.

   </details>

2. <!-- q: exact id="5e6f7a8b" answer="230" -->
   A box is drawn with `fillRect(100, 200, 20, 30)`. What is the y coordinate of its bottom edge?

   <details><summary>Answer</summary>

   230: the top edge is at y = 200 and the box is 30 high, so the bottom is at 200 + 30 = 230 (further down the screen).

   </details>

3. <!-- q: gap id="9c0d1e2f" answers="decreases|gets smaller|goes down" -->
   When a character jumps upwards on a canvas, its y coordinate ___.

   <details><summary>Answer</summary>

   Decreases. y grows downwards, so moving up the screen means y gets smaller.

   </details>

4. <!-- q: open id="3a4b5c6d" -->
   A canvas has `width="320" height="180"` in the HTML and `width: 960px` in the CSS. How many pixels does your code draw on across, and why does the game still fill 960 pixels of the screen?

   <details><summary>Answer</summary>

   The code draws on 320 pixels across: the attributes set how many pixels the canvas has. The CSS only sets how big it looks, so the browser stretches each canvas pixel to 3 screen pixels. With `image-rendering: pixelated` the stretched pixels stay sharp.

   </details>

## Before moving on
<!-- bite: 64343890-a1cd-43eb-a9b1-a3f5519ef333 -->

You're done when your page shows the sky, the rooftop and Ada's box, and you can say why "up" means a smaller y.

**Next:** [[game-development/libraries/canvas-threejs/02-the-game-loop-1|The Game Loop 1]]. One frame is a picture; a game is a new picture every 1/60 of a second, and Ada should move between them.

## Related
<!-- bite: e35305ca-7721-4cf1-ae68-4f59e1d5f374 -->

- [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]: why every game is a loop of frames.
- [[computer-graphics/index|Computer Graphics]]: how pixels and coordinates work underneath.

## About this lesson
<!-- bite: d42e3cf6-758c-4fa7-9c3d-42b102352a52 -->

- **Not run yet:** the page hasn't been opened in a browser yet, so what "you should see" is what it should show. Listed in labs/README.md, "Labs not run yet" (Rooftop Runner in the browser).
- **Level:** beginner. Lesson 1 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09. The canvas picture comes from `scripts/diagrams/gamedev.py`.
