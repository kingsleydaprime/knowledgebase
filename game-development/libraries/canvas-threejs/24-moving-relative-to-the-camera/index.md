---
id: 16450d73-1683-4b0b-a03f-599fced6124a
---

# Moving Relative to the Camera

The camera can swing all the way round Ada. So when you press W, which way should she walk?

## Before you start
<!-- bite: 64e311cb-ee0f-4c00-aebb-c24d17c1d515 -->

You've done [[game-development/libraries/canvas-threejs/23-a-third-person-camera/index|A Third-Person Camera]] and read [[game-development/22-3d-cameras-and-character-controllers|3D Cameras and Character Controllers]].

After this lesson you will be able to:

- turn WASD into a walking direction relative to the camera with `controller.ts`;
- walk Ada at 4 m/s, no faster on the diagonal;
- turn Ada's model to face the way she walks.

## What controller.ts is
<!-- bite: d7a3c748-70c8-4055-af47-8a51d4b385d8 -->

`controller.ts` makes W mean "away from the camera", whichever way the camera points. It takes the camera's yaw, works out the camera's **forward** and **right** directions along the floor, and adds them up from the keys: W and S along forward, D and A along right. Then it normalises the sum, so W and D together are no faster than W alone. `walk` moves Ada along that direction for one step, and `facingYaw` gives the turn that points her model the same way.

## Where we stopped
<!-- bite: c2ad6d9a-30a4-497b-80a0-68516d10c87d -->

The camera follows Ada and turns with Q and E. Ada stands still.

## Step 1: the module
<!-- bite: 43fbb4a6-23cb-4972-8f50-5426e5c0d909 -->

Make `src/controller.ts`:

```ts
// Keys into a direction relative to the camera, one step of walking, and which way Ada faces.
import { normalize, toRadians, vec, type Vec3 } from "./space.ts";

export const WALK_SPEED = 4;   // m/s

// At yaw 0 the camera looks along -z, and its right is +x.
export const forwardOf = (yaw: number): Vec3 => vec(-Math.sin(toRadians(yaw)), 0, -Math.cos(toRadians(yaw)));
export const rightOf = (yaw: number): Vec3 => vec(Math.cos(toRadians(yaw)), 0, -Math.sin(toRadians(yaw)));

// ix: D is +1, A is -1. iz: W is +1, S is -1. Normalised, so diagonals aren't faster.
export function moveDirection(ix: number, iz: number, cameraYaw: number): Vec3 {
  const f = forwardOf(cameraYaw), r = rightOf(cameraYaw);
  return normalize(vec(r.x * ix + f.x * iz, 0, r.z * ix + f.z * iz));
}

export function walk(pos: Vec3, dir: Vec3, dt: number): Vec3 {
  return vec(pos.x + dir.x * WALK_SPEED * dt, pos.y, pos.z + dir.z * WALK_SPEED * dt);
}

// The yaw, in degrees, that turns a model facing -z to face along dir.
export const facingYaw = (dir: Vec3): number => (Math.atan2(-dir.x, -dir.z) * 180) / Math.PI;
```

## Seeing it from above
<!-- bite: bc494046-c105-43db-a4a0-ece60386c2e5 -->

![Seen from above: at camera yaw 0, forward is -z and right is +x, so W and D together move along (0.7071, 0, -0.7071); at yaw 90, W moves along -x](../../../images/gd3-camera-relative.svg)

W + D at yaw 0 adds (0, 0, −1) and (1, 0, 0) to get (1, 0, −1), 1.414 long. Normalised it's (0.7071, 0, −0.7071), 1 long, so the diagonal is no faster.

## Step 2: walk in the step
<!-- bite: 721c7ee4-6097-48ff-ac68-9027894d1212 -->

In the fixed step in `main.ts`, before the camera code:

```ts
import { facingYaw, moveDirection, walk } from "./controller.ts";

const ix = (keys.has("d") ? 1 : 0) - (keys.has("a") ? 1 : 0);
const iz = (keys.has("w") ? 1 : 0) - (keys.has("s") ? 1 : 0);
const dir = moveDirection(ix, iz, camYaw);
const next = walk(vec(ada.position.x, 0, ada.position.z), dir, dt);
ada.position.x = next.x;
ada.position.z = next.z;
if (ix !== 0 || iz !== 0) ada.rotation.y = THREE.MathUtils.degToRad(facingYaw(dir));   // only turn while moving
```

Give the capsule a small box on its front (at local z = −0.4) so you can see which way she faces.

**Done when** W walks Ada away from the camera at any camera angle, she turns to face the way she walks, and she keeps facing that way when you stop.

## Your project so far
<!-- bite: 30011f0b-faa2-4b0e-8685-61c705045edd -->

```text
src/
├── main.ts         WASD → moveDirection → walk; Ada faces her direction; then the camera
├── controller.ts   forwardOf, rightOf, moveDirection, walk, facingYaw
├── followcam.ts, light.ts, market.ts, market.txt, space.ts, loop.ts
└── *.test.ts
```

Ada still walks straight through stalls. Lesson 25 stops that.

## Common pitfalls
<!-- bite: c27ad9b9-7e46-4cb2-a7a8-cb2f8cb44930 -->

1. **Using world axes.** If W is always −z, pressing W after the camera has swung round walks Ada towards the camera.
2. **Not normalising.** The diagonal is then 1.414 times faster, which players find and use.
3. **Turning when no key is held.** The direction is (0, 0, 0), `atan2(0, 0)` is 0, and Ada snaps to face −z every time she stops.

## Check your understanding
<!-- bite: 88061126-b176-4a17-aa6f-e467e7c725b3 -->

1. <!-- q: mcq id="6daea150" -->
   The camera's yaw is 180°, so it looks along +z. Using forward = (−sin yaw, 0, −cos yaw), which way does W walk Ada?

   - [x] (0, 0, 1)
   - [ ] (0, 0, −1)
   - [ ] (1, 0, 0)
   - [ ] (−1, 0, 0)

   <details><summary>Answer</summary>

   −sin 180° = 0 and −cos 180° = 1, so forward is (0, 0, 1). W walks away from the camera, which is along +z here.

   </details>

2. <!-- q: exact id="26ed0a7b" answer="5.0667" tolerance="0.0005" -->
   Ada stands at x = 5 and walks along (1, 0, 0) at 4 m/s. Where is her x after one 1/60 s step?

   <details><summary>Answer</summary>

   5 + 1 × 4 × 1/60 = 5 + 0.0667 = 5.0667.

   </details>

3. <!-- q: exact id="95951c44" answer="90" -->
   Ada walks along (−1, 0, 0). Using facingYaw = atan2(−x, −z) in degrees, what yaw is she turned to?

   <details><summary>Answer</summary>

   atan2(1, 0) = 90°. A model that faces −z, turned 90°, faces −x.

   </details>

## Before moving on
<!-- bite: 315787fb-6f78-40c5-b24e-e4a302ce201b -->

You're done when Ada walks the market with WASD, relative to the camera, and the lab's five tests pass.

**Next:** [[game-development/libraries/canvas-threejs/25-colliding-with-stalls/index|Colliding with Stalls]]. Ada walks through stalls as if they weren't there.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/24-moving-relative-to-the-camera/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py moving-relative-to-the-camera/typescript` runs the tests and checks this page still shows the same `controller.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 92662110-a176-4f8e-906a-33a3d08f28c0 -->

- **Not run yet:** the lab and the browser steps haven't been run, so the outputs here are what they should print. Listed in labs/README.md.
- **Level:** intermediate. Lesson 24 of 30, on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
