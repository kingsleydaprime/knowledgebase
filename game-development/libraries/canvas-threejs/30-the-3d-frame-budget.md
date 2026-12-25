---
id: 97849203-d399-45db-a5ec-61ea7186b3ea
---

# The 3D Frame Budget

**The frame budget is the 16.67 ms each frame has, at 60 frames a second, for everything: the game's steps, the physics, and drawing.**

## Before you start
<!-- bite: e8bebdaa-7ac0-475a-a6bf-8186ff40fd6c -->

You've done [[game-development/libraries/canvas-threejs/29-the-shopping-list-and-the-clock/index|The Shopping List and the Clock]] and read [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games 1: The 3D Frame Budget]]. Rooftop Runner's [[game-development/libraries/canvas-threejs/18-performance/index|Performance]] lesson measured the 2D version.

After this lesson you will be able to:

- measure how long a frame takes, and how many draw calls it makes;
- draw all 63 stalls in one draw call with an `InstancedMesh`;
- say what Three.js already does for you: frustum culling.

## What the frame budget is
<!-- bite: a8a89be4-0b03-4daa-afd9-94a22a388e65 -->

Market Maze plays well on a laptop. Will it still run smoothly on a cheap phone, and how would we know? That number is 1000 / 60. Go over it and the game drops frames, and the player feels it as stutter.

In 3D, a big cost is the **draw call**: each time the CPU tells the GPU "draw this mesh", there's a fixed overhead, whatever the mesh's size. Our market makes one call per stall, 63 calls for 63 identical boxes.

## Where we stopped
<!-- bite: 3e88054c-2f5e-4fab-9dda-46cefe3230a5 -->

The whole game works: a list, a clock, a goat with a behaviour tree, crates. Nothing has been measured.

## Step 1: measure
<!-- bite: 7d77acdd-6a7b-4867-8cf4-18b61ba566a5 -->

Add a debug readout, shown only when the address ends in `?debug`:

```ts
const debug = new URLSearchParams(location.search).has("debug");
let avgMs = 16.7;

// in frame(), around the work:
const t0 = performance.now();
advance(loop, (now - last) / 1000, step);
renderer.render(scene, camera);
avgMs = avgMs * 0.95 + (performance.now() - t0) * 0.05;      // smoothed, so the number doesn't flicker
if (debug) hud.textContent += ` · ${avgMs.toFixed(1)} ms · ${renderer.info.render.calls} draws`;
```

`performance.now()` measures the CPU's side only. The GPU draws after `render` returns, so on a slow GPU the frame can still be late while this number looks fine. The browser's Performance panel shows both.

**Done when** `?debug` shows a time and a draw-call count, and the count drops by one when an item is picked up.

## Step 2: one draw call for 63 stalls
<!-- bite: 72bb63e8-c391-4bf6-b0d1-4f8ba96e509d -->

An **InstancedMesh** draws one geometry many times in one call, each copy with its own position. Replace the stall loop from [[game-development/libraries/canvas-threejs/22-the-market-as-a-grid/index|lesson 22]]:

```ts
const stalls = new THREE.InstancedMesh(stallBox, new THREE.MeshLambertMaterial({ color: "#92400e" }), market.stalls.length);
const m4 = new THREE.Matrix4();
market.stalls.forEach((s, i) => {
  const { x, z } = cellToWorld(s);
  stalls.setMatrixAt(i, m4.makeTranslation(x, 0.5, z));     // copy i's transform
});
stalls.castShadow = stalls.receiveShadow = true;
scene.add(stalls);
```

## Seeing the saving
<!-- bite: a9cb316a-2514-49fe-a7ca-03b313c5b953 -->

![Draw calls: 63 stalls drawn one by one cost 63 draw calls; drawn as one instanced mesh they cost 1](../../images/gd3-instancing.svg)

**Done when** the market looks exactly as before and the draw count has fallen by 62 (more, with shadows on, since the shadow pass draws the stalls too).

## What Three.js already skips
<!-- bite: 327e69d9-524b-4190-bcf2-38d3f0bd7d3e -->

![Frustum culling seen from above: of 400 trees in a grid, 44 are inside a 90 degree, 30 m view and get drawn](../../images/gd3-frustum.svg)

Three.js checks every mesh against the camera's view, the **frustum**, and doesn't draw what's outside it. In a big world that saves most of the work. One catch: an `InstancedMesh` is checked as one object, so all 63 stalls are drawn even if only a few are in view. For 63 boxes that's a good trade.

## Your project so far
<!-- bite: 5666d24a-9af3-4501-b0f6-3e7a166ae5d8 -->

```text
src/
├── main.ts       stalls as one InstancedMesh; ?debug shows ms and draw calls
├── round.ts, astar.ts, collide3d.ts, controller.ts, followcam.ts, light.ts, market.ts, market.txt, space.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 21ab86a6-f462-4289-9cae-a1ed9b27a0bd -->

1. **Measuring with the debug readout off.** Turning debug on changes the HUD text each frame; compare numbers with it on both times.
2. **Instancing things that move without updating them.** Moving crates in an `InstancedMesh` need `setMatrixAt` every step and `instanceMatrix.needsUpdate = true`.
3. **Guessing.** Measure first, on the slowest device you have. The slow part is often not the one you'd guess.

## Check your understanding
<!-- bite: 1d795f3b-df02-41dd-9933-6e5af3eceb77 -->

1. <!-- q: exact id="e5b6a439" answer="16" -->
   A scene draws 63 stalls and 15 other meshes, one draw call each. The stalls become one InstancedMesh. How many draw calls is that now?

   <details><summary>Answer</summary>

   1 for the stalls + 15 others = 16, down from 78.

   </details>

2. <!-- q: exact id="aadeaa35" answer="47.6" tolerance="0.1" -->
   Each frame takes 21 ms. How many frames a second is that, to one decimal place?

   <details><summary>Answer</summary>

   1000 / 21 = 47.6, short of 60.

   </details>

3. <!-- q: exact id="ca926a19" answer="6.94" tolerance="0.01" -->
   A 144 Hz monitor draws a frame every 1/144 s. What is the frame budget in milliseconds, to two decimal places?

   <details><summary>Answer</summary>

   1000 / 144 = 6.94 ms.

   </details>

## Before moving on
<!-- bite: dcd598e0-b334-47bb-abcc-1a9cd39b7877 -->

You're done when `?debug` shows the stalls costing one draw call and the frame time is well under 16.67 ms on your slowest device.

**Next:** [[game-development/libraries/canvas-threejs/31-shipping-market-maze|Shipping Market Maze]]. It's fast and it's fun. Time to put it where people can play it.

## About this lesson
<!-- bite: c48c54ef-ea6b-4e62-a628-0f6886ac2370 -->

- **Not run yet:** the browser steps haven't been run, so the numbers you see will differ from any given here. Listed in labs/README.md under "Market Maze in the browser".
- **Level:** intermediate. On Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
