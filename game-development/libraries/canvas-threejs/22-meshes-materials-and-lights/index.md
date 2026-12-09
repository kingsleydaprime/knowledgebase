---
id: 5c8c48dd-337f-43c4-8b2c-6c7cd3d46e0c
---

# Meshes, Materials and Lights

Every face of the market is coloured by the way it points. How do we light it like a real place, with a sun and shadows under the stalls?

## Before you start
<!-- bite: 1cbf0cee-57c1-49cc-9660-d4fe56525ee4 -->

You've done [[game-development/libraries/canvas-threejs/21-the-market-as-a-grid/index|The Market as a Grid]] and read [[game-development/21-the-3d-rendering-pipeline|The 3D Rendering Pipeline]], which works Lambert lighting by hand.

After this lesson you will be able to:

- work out how bright a face is under a sun with `light.ts`;
- light the market with an ambient light and a sun in Three.js;
- turn on shadows, and say what they cost.

## What light.ts is
<!-- bite: 8b20c297-ce09-495e-b051-b09ba88338fb -->

`light.ts` does one sum: how much of a surface's colour shows. **Lambert lighting** says a face is as bright as it is turned towards the light: 1 when it faces the sun head-on, 0 when it is side-on or turned away. That number is the dot product of the face's normal (the direction it faces) and the direction to the light.

A face turned away would be pure black, and real places are never that dark, because light bounces off everything. So we add a floor, **ambient** light, of 0.25: `shade = 0.25 + 0.75 × lambert`. Three.js's `MeshLambertMaterial` with an ambient light and a sun works out roughly the same sum for every pixel.

## Where we stopped
<!-- bite: b5105d2e-964b-4d3f-89bd-26d64a4c6a08 -->

The whole market, built from the map, in `MeshNormalMaterial` colours.

## Step 1: the module
<!-- bite: fb94cbb6-9d5f-4b0d-a320-0bb3eb66a920 -->

Make `src/light.ts`:

```ts
// Lambert lighting with an ambient floor: what Three.js's MeshLambertMaterial works out per pixel.
import { normalize, type Vec3 } from "./space.ts";

export const AMBIENT = 0.25;   // light that reaches every face, standing in for light bounced off everything else

// How directly a surface faces the light: 1 head-on, 0 side-on or facing away.
export function lambert(normal: Vec3, toLight: Vec3): number {
  const n = normalize(normal), l = normalize(toLight);
  return Math.max(0, n.x * l.x + n.y * l.y + n.z * l.z);
}

// The share of the surface's colour that shows.
export const shade = (normal: Vec3, toLight: Vec3): number => AMBIENT + (1 - AMBIENT) * lambert(normal, toLight);
```

## Seeing it
<!-- bite: 4a57a920-ebb2-4391-ba6f-e99d130b9dfc -->

![Lambert lighting: a floor facing up, lit from 60 degrees off vertical, gets cos 60 = 0.5 of the full light](../../../images/gd3-lambert.svg)

The further the sun leans from straight overhead, the less light lands on each square metre of floor. At 60° off vertical, half.

## Step 2: a sun and ambient light
<!-- bite: 231cd52b-ef32-46ec-91a1-a56bf45d1af4 -->

In `main.ts`, give the floor and stalls `MeshLambertMaterial` instead of `MeshNormalMaterial` (sand-coloured floor, wooden stalls), then:

```ts
scene.add(new THREE.AmbientLight("#ffffff", 0.25));      // the 0.25 floor

const sun = new THREE.DirectionalLight("#ffffff", 0.75);  // the 0.75 that depends on the angle
sun.position.set(12 + 6, 8, 10);                          // up and to the +x side of the middle
sun.target.position.set(12, 0, 10);                       // shining at the middle of the floor
scene.add(sun, sun.target);
```

A directional light shines in one direction everywhere, like the sun. The direction is from `position` to `target`: here (6, 8, 0), which normalised is (0.6, 0.8, 0), the sun the lab's tests use.

**Done when** the stall tops are brightest, their +x sides a little darker, and their −x sides dim but not black.

## Step 3: shadows
<!-- bite: 060f7083-1d66-4656-80ea-f5ffe561ed02 -->

```ts
renderer.shadowMap.enabled = true;
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);                          // the shadow map's resolution
Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15 });  // cover the market
floor.receiveShadow = true;
// and for each stall: stall.castShadow = true; stall.receiveShadow = true;
```

![Shadow mapping: draw depth from the light, then each pixel compares its distance to the light with the stored depth](../../../images/gd3-shadow-map.svg)

Shadows draw the scene a second time, from the sun, every frame. [[game-development/24-graphics-for-games-2-shaders-and-tricks|Graphics for Games 2]] explains the trick and why its edges go blocky.

**Done when** each stall throws a shadow on the walkway on its −x side.

## Your project so far
<!-- bite: 1d0c287a-c3e4-44a3-ab57-6b8507db60b6 -->

```text
src/
├── main.ts      Lambert materials; ambient + sun; shadows
├── light.ts     lambert, shade
├── market.ts, market.txt, space.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 86a0e436-2ff0-4eff-bf43-b859e7ebe0d0 -->

1. **Forgetting `sun.target`.** The target must be in the scene, or the sun keeps shining at (0, 0, 0), the market's corner.
2. **Shadows cut off.** The shadow camera's box is too small for the market, so stalls outside it cast nothing.
3. **An unnormalised normal.** A normal of length 2 doubles the light. `lambert` normalises both vectors first.

## Check your understanding
<!-- bite: 1f5296d9-d087-4d69-b9fa-52603818a349 -->

1. <!-- q: exact id="55f07d51" answer="0.7" tolerance="0.001" -->
   A floor faces straight up, (0, 1, 0). The direction to the sun is (0, 0.6, 0.8). Using shade = 0.25 + 0.75 × lambert, what share of the floor's colour shows?

   <details><summary>Answer</summary>

   lambert = 0 × 0 + 1 × 0.6 + 0 × 0.8 = 0.6. shade = 0.25 + 0.75 × 0.6 = 0.25 + 0.45 = 0.7.

   </details>

2. <!-- q: exact id="de68ff7a" answer="0.25" tolerance="0.001" -->
   The same sun, (0, 0.6, 0.8). A stall's back faces (0, 0, −1). What share of its colour shows?

   <details><summary>Answer</summary>

   The dot product is −0.8, which Lambert clamps to 0. So shade = 0.25 + 0.75 × 0 = 0.25: dim, not black.

   </details>

3. <!-- q: exact id="cbf92500" answer="4" -->
   A shadow map is 1024 × 1024 and stores 4 bytes per pixel. How many MiB is it? (1 MiB = 1,048,576 bytes.)

   <details><summary>Answer</summary>

   1024 × 1024 × 4 = 4,194,304 bytes, and 4,194,304 / 1,048,576 = 4 MiB.

   </details>

## Before moving on
<!-- bite: d9cc00cd-0e48-4fbb-b835-edb90070e218 -->

You're done when the market has a sun, dim but visible shady sides, and shadows, and the lab's four tests pass.

**Next:** [[game-development/libraries/canvas-threejs/23-a-third-person-camera/index|A Third-Person Camera]]. The camera hangs still above the market. In a third-person game it follows Ada.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/22-meshes-materials-and-lights/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py meshes-materials-and-lights/typescript` runs the tests and checks this page still shows the same `light.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 660e5371-4355-4f7e-be12-d30499316a35 -->

- **Not run yet:** the lab and the browser steps haven't been run, so the outputs here are what they should print. Listed in labs/README.md.
- **Level:** intermediate. Lesson 22 of 30, on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
