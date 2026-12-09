---
id: 82e237ef-686e-4c6f-8660-305db462188b
---

# Transforms and the Scene Graph

A sign sits on top of a stall. When the stall turns, how does the sign know where to go?

## Before you start
<!-- bite: bd4aaeff-6643-4ce3-ad46-788b383ff777 -->

You've done [[game-development/libraries/canvas-threejs/19-into-3d|Into 3D with Three.js]] and read [[game-development/20-space-and-transforms|Space and Transforms]], which works vectors, turning and parent transforms by hand.

After this lesson you will be able to:

- work out a vector's length and direction, and turn a point about the y axis, in `space.ts`;
- find a child's world position from its parent's position, turn and scale;
- build a stall in Three.js as a group with a sign inside it.

## What space.ts is
<!-- bite: ae93e872-85f1-452e-8e25-8139e33d296c -->

`space.ts` is Market Maze's own 3D maths, small enough to test without a browser. It has a `Vec3` type, `length` and `normalize`, `rotateY` to turn a point about the upright y axis, and `toWorld`, which places a child inside its parent: scale first, then turn, then move.

Three.js does the same sums for every object, every frame. We write them once ourselves so that, when a sign ends up in the wrong place, you know why.

## Where we stopped
<!-- bite: 0463a328-022b-4011-b972-2729f90f2e95 -->

A single box turns in the middle of the page. Nothing in the world belongs to anything else yet.

## Step 1: the module
<!-- bite: 705cd8c4-6320-4a38-a2f7-e2914242c6a4 -->

Make `src/space.ts`:

```ts
// Market Maze's 3D maths: vectors, turning about y, and a parent's transform.
export type Vec3 = { x: number; y: number; z: number };

export const vec = (x: number, y: number, z: number): Vec3 => ({ x, y, z });

export function length(v: Vec3): number {
  return Math.hypot(v.x, v.y, v.z);
}

export function normalize(v: Vec3): Vec3 {
  const n = length(v);
  return n > 0 ? vec(v.x / n, v.y / n, v.z / n) : vec(0, 0, 0);
}

export const toRadians = (degrees: number): number => (degrees * Math.PI) / 180;

// Turn a point about the y axis. A positive angle turns +z towards +x (Three.js does the same).
export function rotateY(v: Vec3, degrees: number): Vec3 {
  const t = toRadians(degrees);
  const c = Math.cos(t), s = Math.sin(t);
  return vec(v.x * c + v.z * s, v.y, -v.x * s + v.z * c);
}

// A child's world position: scale, then turn, then move by the parent's position.
export function toWorld(local: Vec3, parentPos: Vec3, parentYaw = 0, parentScale = 1): Vec3 {
  const scaled = vec(local.x * parentScale, local.y * parentScale, local.z * parentScale);
  const turned = rotateY(scaled, parentYaw);
  return vec(turned.x + parentPos.x, turned.y + parentPos.y, turned.z + parentPos.z);
}
```

A positive angle in `rotateY` turns +z towards +x. Three.js turns objects the same way when you raise `rotation.y`, so our numbers and its pictures agree.

## Seeing it
<!-- bite: 973c1e81-18cc-4dd6-a463-f89a7c05189a -->

![Three.js axes: x to the right, y up, z towards you; a stall at (7, 0, 5) with its sign at local (0, 1.8, 1) ends up at world (7, 1.8, 6)](../../../images/gd3-axes-and-parent.svg)

The sign's position (0, 1.8, 1) is **local**: measured from the stall, not from the market. Where it ends up in the world depends on the stall.

## Step 2: a stall as a group
<!-- bite: 2708dbf7-96a3-4929-88a9-f6c86fbb0e40 -->

A `THREE.Group` is an object with no look of its own. It's a parent: whatever you add to it moves, turns and scales with it. In `main.ts`, replace the turning box:

```ts
function makeStall(colour: string): THREE.Group {
  const stall = new THREE.Group();
  const table = new THREE.Mesh(new THREE.BoxGeometry(2, 1, 2), new THREE.MeshNormalMaterial());
  table.position.y = 0.5;                         // a 1 m box, sitting on the floor
  const sign = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.4, 0.1), new THREE.MeshBasicMaterial({ color: colour }));
  sign.position.set(0, 1.8, 1);                   // local: up and to the front of the stall
  stall.add(table, sign);
  return stall;
}

const stall = makeStall("#f97316");
stall.position.set(7, 0, 5);
stall.rotation.y = THREE.MathUtils.degToRad(90);
scene.add(stall);
```

## Seeing the turn
<!-- bite: f0597cf2-ae6f-441c-842a-bc24b26d692b -->

**Done when** the stall stands with its sign on the side facing +x. Change the 90 to 180 and the sign swings round to face −z.

![Seen from above: turning the stall by 0, 90 and 180 degrees about y carries its sign from (7, 6) to (8, 5) to (7, 4)](../../../images/gd3-turning.svg)

## Step 3: check against Three.js
<!-- bite: 9a1a2c27-6884-44da-b9d3-2ab3f78a18e9 -->

After `scene.add(stall)`, ask Three.js where it put the sign:

```ts
const where = new THREE.Vector3();
stall.children[1].getWorldPosition(where);
console.log(where);   // { x: 8, y: 1.8, z: 5 }, the same as toWorld(vec(0, 1.8, 1), vec(7, 0, 5), 90)
```

**Done when** the console shows (8, 1.8, 5), which is what the lab's test expects from `toWorld`.

## Seeing the order
<!-- bite: ecac1b55-a826-468a-8279-22699876a544 -->

![Order matters: scale, then turn, then move gives (8, 1.8, 5); moving first and then turning about the world origin gives (6, 1.8, -7)](../../../images/gd3-order.svg)

Scale, turn, then move. Done the other way round, the sign at (7, 1.8, 6) turned 90° swings round the market's corner to (6, 1.8, −7), which is the last test in the lab.

## Your project so far
<!-- bite: 008b7d34-a605-41f7-bbfb-894ed734e6a0 -->

```text
src/
├── main.ts     renderer, scene, camera; one stall group with a sign
├── space.ts    vec, length, normalize, rotateY, toWorld
├── loop.ts
└── space.test.ts
```

## Common pitfalls
<!-- bite: d7fec444-3bf4-42dc-8d9b-f1e895c6d4cf -->

1. **Degrees into `rotation.y`.** Three.js wants radians. 90 radians is about 14 full turns plus a bit, so the sign looks randomly placed.
2. **Giving the sign a world position.** Inside a group, positions are local. (7, 1.8, 6) inside a stall at (7, 0, 5) lands at (14, 1.8, 11).
3. **Normalising a zero vector.** Dividing by a length of 0 gives NaN, and NaN spreads to everything it touches. `normalize` returns (0, 0, 0) instead.

## Check your understanding
<!-- bite: 4f790172-a60d-4f46-82d8-0c7b04f60ad4 -->

1. <!-- q: exact id="624a9fd9" answer="10" -->
   What is the length of the vector (6, 0, 8)?

   <details><summary>Answer</summary>

   √(6² + 0² + 8²) = √100 = 10.

   </details>

2. <!-- q: mcq id="3d19a135" -->
   A stall stands at (3, 0, 9), turned 90°. Its sign is at local (0, 1.8, 1). Where is the sign in the world?

   - [x] (4, 1.8, 9)
   - [ ] (3, 1.8, 10)
   - [ ] (2, 1.8, 9)
   - [ ] (3, 1.8, 8)

   <details><summary>Answer</summary>

   Turning (0, 1.8, 1) by 90° takes +z to +x: (1, 1.8, 0). Then move by (3, 0, 9): (4, 1.8, 9).

   </details>

3. <!-- q: exact id="a7422271" answer="0.9" tolerance="0.001" -->
   A small stall is scaled 0.5. Its sign sits at local height 1.8 m. How high is the sign in the world, in metres?

   <details><summary>Answer</summary>

   Scale comes first: 1.8 × 0.5 = 0.9 m. The stall stands on the floor, so nothing is added.

   </details>

## Before moving on
<!-- bite: 7c32cfbb-1440-4459-9bf9-1bdd36b76d31 -->

You're done when the stall's sign follows it through any turn, and the lab's five tests pass.

**Next:** [[game-development/libraries/canvas-threejs/21-the-market-as-a-grid/index|The Market as a Grid]]. One stall is placed by hand. The market has 63, so they need to come from a map.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/20-transforms-and-the-scene-graph/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py transforms-and-the-scene-graph/typescript` runs the tests and checks this page still shows the same `space.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 07a968a1-1663-455d-9fe9-dae61e10e3ff -->

- **Not run yet:** the lab and the browser steps haven't been run, so the outputs here are what they should print. Listed in labs/README.md.
- **Level:** intermediate. Lesson 20 of 30, on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
