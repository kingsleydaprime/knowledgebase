---
id: b2e4691a-f261-4ce9-bcd1-8b48819b717b
---

# Colliding with Stalls

**`collide3d.ts` stops Ada at stalls by treating her, seen from above, as a circle and each stall as a box, and pushing her out when they overlap.**

## Before you start
<!-- bite: 58e027f1-a002-4d54-a98e-d9485fdb400d -->

You've done [[game-development/libraries/canvas-threejs/25-moving-relative-to-the-camera/index|Moving Relative to the Camera]], and [[game-development/libraries/canvas-threejs/09-collisions-2/index|Collisions 2]] from Rooftop Runner. [[game-development/25-game-physics|Game Physics]] in the core subject covers push-out and tunnelling.

After this lesson you will be able to:

- push a circle out of a box with `collide3d.ts`;
- check only the stalls next to Ada, not all 63;
- say why a walking character can't tunnel through a stall at this speed.

## What collide3d.ts is
<!-- bite: 1dcb0c55-2b36-4d5a-b686-0719438866b1 -->

Ada walks straight through the stalls. Rooftop Runner stopped Ada with boxes against boxes. What changes when she's round and walks in any direction? From above, Ada is a **circle** of radius 0.4 m and each stall is a 2 m **box**. `pushOut` finds the point of the box nearest Ada's centre. If that point is closer than 0.4 m, she overlaps, so it pushes her straight away from that point until the gap is exactly 0.4 m. Against a stall's side that's a straight push back; at a corner it's a diagonal one, which is why she slides round corners instead of catching on them.

`collideWithMarket` checks only the 3 × 3 cells around Ada, since a stall further away can't be touching her.

## Where we stopped
<!-- bite: 50b1ca78-a705-488f-988e-d331dd4c8e54 -->

Ada walks anywhere with WASD, stalls included.

## Step 1: the module
<!-- bite: c3e24692-19ce-4f6b-b5cc-43e165cb0584 -->

Make `src/collide3d.ts`:

```ts
// Ada is a circle on the floor; stalls are boxes. Push her out of any she overlaps.
import { blocked, CELL, type Market, worldToCell } from "./market.ts";

export const ADA_RADIUS = 0.4;   // m

export type Box2 = { minX: number; minZ: number; maxX: number; maxZ: number };

export const cellBox = (col: number, row: number): Box2 => ({
  minX: col * CELL, minZ: row * CELL, maxX: col * CELL + CELL, maxZ: row * CELL + CELL,
});

export function pushOut(x: number, z: number, b: Box2, radius = ADA_RADIUS): { x: number; z: number } {
  const nx = Math.min(Math.max(x, b.minX), b.maxX);   // the box's nearest point to the centre
  const nz = Math.min(Math.max(z, b.minZ), b.maxZ);
  const dx = x - nx, dz = z - nz;
  const d = Math.hypot(dx, dz);
  if (d >= radius || d === 0) return { x, z };         // clear (or the centre is inside: can't tell which way)
  const k = (radius - d) / d;                          // stretch (dx, dz) until it's exactly radius long
  return { x: x + dx * k, z: z + dz * k };
}

// Check the 3 × 3 cells around Ada and push her out of every stall among them.
export function collideWithMarket(m: Market, x: number, z: number): { x: number; z: number } {
  const c = worldToCell(x, z);
  let p = { x, z };
  for (let row = c.row - 1; row <= c.row + 1; row++) {
    for (let col = c.col - 1; col <= c.col + 1; col++) {
      if (blocked(m, col, row)) p = pushOut(p.x, p.z, cellBox(col, row));
    }
  }
  return p;
}
```

## Seeing the push
<!-- bite: a3ec6a77-8cde-4568-9ba3-824db22eecf6 -->

![A circle of radius 0.4 against a stall box from x 4 to 6: at (3.7, 3) it overlaps by 0.1 and is pushed to (3.6, 3); at the corner it is pushed out diagonally](../../../images/gd3-push-out.svg)

At (3.7, 3) the nearest point of the box is (4, 3), 0.3 m away. That's 0.1 m too close, so she goes back 0.1 m to (3.6, 3).

## Step 2: push out after walking
<!-- bite: f4285b47-a6c9-4d31-ab03-20e6dd486475 -->

In the step, right after `walk`:

```ts
import { collideWithMarket } from "./collide3d.ts";

const next = walk(vec(ada.position.x, 0, ada.position.z), dir, dt);
const safe = collideWithMarket(market, next.x, next.z);
ada.position.x = safe.x;
ada.position.z = safe.z;
```

**Done when** Ada stops at every stall, slides along a stall's side when you walk into it at an angle, and slips round corners.

## Why she can't tunnel
<!-- bite: c2ad4ec0-f0d5-438d-9edc-6860bf460e1d -->

![Tunnelling: a ball at 30 m/s moves 0.5 m per 1/60 s step, so a 0.2 m wall can fall between two steps and never be touched](../../../images/gd3-tunnelling.svg)

A fast object can skip right over a thin wall between two steps. Ada walks 4 m/s, so one step moves her 4 × 1/60 = 0.067 m, far less than her 0.4 m radius, and the stalls are 2 m thick. She can't jump past one. A bullet would need the engine's continuous checks from [[game-development/libraries/canvas-threejs/27-crates-and-a-physics-engine|lesson 27]].

## Your project so far
<!-- bite: e719ad8b-9623-4cd2-9c8c-17663117368a -->

```text
src/
├── main.ts         walk, then collideWithMarket, then the camera
├── collide3d.ts    cellBox, pushOut, collideWithMarket
├── controller.ts, followcam.ts, light.ts, market.ts, market.txt, space.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 08f28160-dc70-4a95-ab41-48a84dcdf5c6 -->

1. **Centre inside the box.** Then the nearest point is the centre itself, the distance is 0, and there's no direction to push. `pushOut` leaves it alone, so keep steps small enough that it never happens.
2. **Checking only Ada's own cell.** She overlaps a stall next door long before her centre enters its cell.
3. **Pushing before walking.** Push out after the move, or each frame ends inside a stall.

## Check your understanding
<!-- bite: c870579a-9c08-49da-a248-b93fb63b1a24 -->

1. <!-- q: exact id="76b2c188" answer="5.6" tolerance="0.001" -->
   A stall's box runs from x = 6 to 8. Ada's centre is at (5.8, 3), inside the box's z range, and her radius is 0.4 m. Where is her x after `pushOut`?

   <details><summary>Answer</summary>

   The nearest point is (6, 3), 0.2 m away: 0.2 m too close. She goes back 0.2 m to x = 5.6.

   </details>

2. <!-- q: exact id="fb340df5" answer="9" -->
   How many cells does `collideWithMarket` check each step?

   <details><summary>Answer</summary>

   The 3 × 3 block around Ada's cell: 9, whatever the size of the market.

   </details>

3. <!-- q: exact id="c61c92db" answer="24" -->
   Ada's radius is 0.4 m and the game steps at 60 Hz. At what walking speed, in m/s, would one step move her as far as her radius?

   <details><summary>Answer</summary>

   0.4 m per step × 60 steps a second = 24 m/s, six times her walking speed.

   </details>

## Before moving on
<!-- bite: fa31e8f6-113c-48bc-bd5d-dfb75b3f9a7a -->

You're done when Ada can't walk through any stall but slides along them, and the lab's five tests pass.

**Next:** [[game-development/libraries/canvas-threejs/27-crates-and-a-physics-engine|Crates and a Physics Engine]]. Stalls never move, so our own sums were enough. Crates that tumble and stack need an engine.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/26-colliding-with-stalls/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py colliding-with-stalls/typescript` runs the tests and checks this page still shows the same `collide3d.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 24729c47-7518-4502-8cc5-78eeeabb3d44 -->

- **Level:** intermediate. On Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
