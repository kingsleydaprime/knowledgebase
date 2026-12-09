---
id: 6bdd950e-1809-4ef9-b5b6-93e4c80034af
---

# A Third-Person Camera

The camera hangs still above the market. In a third-person game it rides behind Ada's shoulder, so how does it follow her without jerking?

## Before you start
<!-- bite: 9f139890-1261-47ed-9e59-8ef5ef769a05 -->

You've done [[game-development/libraries/canvas-threejs/22-meshes-materials-and-lights/index|Meshes, Materials and Lights]] and read [[game-development/22-3d-cameras-and-character-controllers|3D Cameras and Character Controllers]], which works the follow camera and damping by hand.

After this lesson you will be able to:

- work out where the camera wants to sit, from Ada's position and the camera's yaw, with `followcam.ts`;
- ease the camera there with damping that behaves the same at any frame rate;
- turn the camera round Ada with two keys.

## What followcam.ts is
<!-- bite: d6d73478-05ff-469b-a355-4c3c7de86b29 -->

`followcam.ts` answers two questions every step. **Where should the camera be?** `cameraTarget` puts it 6 m from a point 1 m above Ada's feet, tilted 30° down, behind her as seen from the camera's own **yaw** (its turn about the upright y axis). **How far should it move this step?** `damp` closes a share of the gap between where it is and where it wants to be, so it glides instead of snapping.

The 2D camera in [[game-development/libraries/canvas-threejs/10-the-camera/index|The Camera]] used a dead zone. In 3D, damping does the same job: small movements are smoothed away, big ones are followed.

## Where we stopped
<!-- bite: af4affaa-5188-4366-8346-fa9ebd3cbe34 -->

The market, lit and shadowed, seen from a fixed camera high above it.

## Step 1: the module
<!-- bite: 39b063af-814c-42b9-815c-b1b693f453fc -->

Make `src/followcam.ts`:

```ts
// The follow camera: where it wants to sit behind Ada, and how it eases there.
import { toRadians, vec, type Vec3 } from "./space.ts";

export const CAM_DISTANCE = 6;    // m from the look point
export const CAM_PITCH = 30;      // degrees, tilted down
export const LOOK_HEIGHT = 1;     // the camera aims 1 m above Ada's feet
export const CAM_STIFFNESS = 10;  // k: bigger catches up faster

export const lookPoint = (ada: Vec3): Vec3 => vec(ada.x, ada.y + LOOK_HEIGHT, ada.z);

// Back along the camera's own forward direction, and up.
export function cameraTarget(ada: Vec3, yawDegrees: number): Vec3 {
  const t = toRadians(yawDegrees), p = toRadians(CAM_PITCH);
  const look = lookPoint(ada);
  const back = CAM_DISTANCE * Math.cos(p);
  return vec(look.x + back * Math.sin(t), look.y + CAM_DISTANCE * Math.sin(p), look.z + back * Math.cos(t));
}

// The share of the gap to close this step: the same share per second at any frame rate.
export const dampShare = (k: number, dt: number): number => 1 - Math.exp(-k * dt);

export function damp(from: Vec3, to: Vec3, k: number, dt: number): Vec3 {
  const s = dampShare(k, dt);
  return vec(from.x + (to.x - from.x) * s, from.y + (to.y - from.y) * s, from.z + (to.z - from.z) * s);
}
```

## Seeing where it sits
<!-- bite: 5d9bd017-4183-4ee5-99b0-65274a194173 -->

![The follow camera seen from the side: 6 m from Ada at a 30 degree pitch, so 5.196 m back and 3 m up from a point 1 m above her feet](../../../images/gd3-follow-camera.svg)

6 m along a line tilted 30° is 6 × cos 30° = 5.196 m back and 6 × sin 30° = 3 m up. From Ada at (3, 0, 3) and yaw 0, that's (3, 4, 8.196).

## Why the share uses e
<!-- bite: 15852fcd-4560-42d5-a327-0aaa8ba099dd -->

Closing a fixed share per step, say 10%, would make the camera faster on a 144 Hz screen than on a 60 Hz one, because it gets more steps a second. `dampShare = 1 − e^(−k·dt)` fixes that: two short steps close exactly as much as one long one. With k = 10, a 60 Hz step closes 0.1535 of the gap, and after one second the gap left is the same at 60 Hz or 144 Hz. The lab's last test checks that.

## Step 2: follow Ada
<!-- bite: 2e641db9-8246-4ff4-b312-0b0266ea2def -->

In `main.ts`, inside the fixed step (Ada doesn't move yet; lesson 24 does that):

```ts
import { CAM_STIFFNESS, cameraTarget, damp, lookPoint } from "./followcam.ts";
import { vec } from "./space.ts";

let camYaw = 0;                                          // degrees
let camPos = cameraTarget(vec(ada.position.x, 0, ada.position.z), camYaw);

// in the step:
if (keys.has("q")) camYaw += 120 * dt;                   // 120° a second
if (keys.has("e")) camYaw -= 120 * dt;
const feet = vec(ada.position.x, 0, ada.position.z);
camPos = damp(camPos, cameraTarget(feet, camYaw), CAM_STIFFNESS, dt);
camera.position.set(camPos.x, camPos.y, camPos.z);
const look = lookPoint(feet);
camera.lookAt(look.x, look.y, look.z);
```

`keys` is a `Set` of the keys held down, filled by `keydown` and emptied by `keyup` listeners, as `input.ts` did for Rooftop Runner.

**Done when** the view starts just behind Ada, and holding Q or E swings the camera smoothly round her, with no jump when you let go.

## Your project so far
<!-- bite: a3e67e56-9a8f-47bc-8e3d-e810790583da -->

```text
src/
├── main.ts        camYaw from Q/E; camera eased to cameraTarget each step
├── followcam.ts   cameraTarget, lookPoint, dampShare, damp
├── light.ts, market.ts, market.txt, space.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: f170d9ed-8494-4803-a82c-1c78a2372367 -->

1. **Damping with a plain 0.1.** `pos += (target − pos) × 0.1` per frame ties the camera's speed to the frame rate. Use `dampShare(k, dt)`.
2. **Looking at Ada's feet.** The camera then stares at the floor and her head leaves the top of the screen. Look 1 m up.
3. **Moving the camera in `frame` and Ada in the step.** They drift out of time and the camera judders. Move both in the step.

## Check your understanding
<!-- bite: f985d26a-c8b2-4bd1-b9fe-0b45827cc79e -->

1. <!-- q: exact id="8595f71d" answer="0.2835" tolerance="0.0005" -->
   k = 10 and the game steps at 30 Hz, so dt = 1/30 s. What share of the gap does one step close, using 1 − e^(−k·dt)? Give four decimal places.

   <details><summary>Answer</summary>

   k·dt = 10/30 = 0.3333, e^(−0.3333) = 0.7165, so 1 − 0.7165 = 0.2835.

   </details>

2. <!-- q: mcq id="3c568a6b" -->
   Ada stands at (5, 0, 7) and the camera's yaw is 0. The camera sits 6 m from the point 1 m above her feet, tilted 30° down. Where does `cameraTarget` put it?

   - [x] (5, 4, 12.196)
   - [ ] (5, 3, 12.196)
   - [ ] (5, 4, 13)
   - [ ] (5, 6.196, 10)

   <details><summary>Answer</summary>

   The look point is (5, 1, 7). Back 6 × cos 30° = 5.196 along +z, up 6 × sin 30° = 3: (5, 1 + 3, 7 + 5.196) = (5, 4, 12.196).

   </details>

3. <!-- q: exact id="ba5ab1a9" answer="3.386" tolerance="0.002" -->
   k = 10 at 60 Hz closes 0.1535 of the gap each step. The camera is 4 m from where it wants to be. How far is it after one step, in metres?

   <details><summary>Answer</summary>

   4 × (1 − 0.1535) = 4 × 0.8465 = 3.386 m.

   </details>

## Before moving on
<!-- bite: 3e1a9d7e-efec-4b67-8ae2-504c62d5497f -->

You're done when the camera follows Ada smoothly and swings round her with Q and E, and the lab's three tests pass.

**Next:** [[game-development/libraries/canvas-threejs/24-moving-relative-to-the-camera/index|Moving Relative to the Camera]]. The camera can turn, but Ada can't walk yet. When she does, "forward" has to mean "away from the camera".

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/23-a-third-person-camera/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py a-third-person-camera/typescript` runs the tests and checks this page still shows the same `followcam.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 062ec09e-7d14-4efb-8051-00ab3530a9f4 -->

- **Not run yet:** the lab and the browser steps haven't been run, so the outputs here are what they should print. Listed in labs/README.md.
- **Level:** intermediate. Lesson 23 of 30, on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
