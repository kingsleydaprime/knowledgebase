---
id: 225e7509-7ef4-4b01-ad76-8bab221166a5
---

# Crates and a Physics Engine

Stalls never move, so a few lines of our own maths stopped Ada. How do we get crates of oranges that fall, tumble, stack and get knocked over?

## Before you start
<!-- bite: e411a520-f996-4aaa-a56b-d9414d4deadc -->

You've done [[game-development/libraries/canvas-threejs/25-colliding-with-stalls/index|Colliding with Stalls]] and read [[game-development/26-physics-engines|Physics Engines]], which explains bodies, colliders and the physics step.

After this lesson you will be able to:

- add the Rapier physics engine to Market Maze;
- make static, kinematic and dynamic bodies, and say which is which;
- keep each Three.js mesh in step with its Rapier body.

## What Rapier is
<!-- bite: 852818d1-d017-436c-8bc7-d4ae7c7e67e3 -->

**Rapier** is a physics engine written in Rust, with a JavaScript version. You tell it about **bodies** (things that can move) and **colliders** (their shapes), and each time you call `world.step()` it moves the bodies forward 1/60 s: gravity, contacts, friction, bounces and toppling. It knows nothing about Three.js. Rapier holds where things are; Three.js draws them there.

Writing tumbling boxes ourselves would mean rotation, stacking and friction, weeks of work. This is the point where an engine earns its place.

## Three kinds of body
<!-- bite: 63915d22-e149-4e7d-a604-eddf088070c6 -->

![Three kinds of body: static stalls never move, a kinematic goat is moved by code, a dynamic crate of oranges is moved by the engine](../../images/gd3-body-types.svg)

1. **Static** bodies never move: the floor and the stalls. Others bounce off them.
2. **Kinematic** bodies are moved by your code, and push others out of the way without being pushed back: Ada and the goats.
3. **Dynamic** bodies are moved by the engine: the crates.

## Step 1: install and start the world
<!-- bite: e87a8964-041d-41b4-b418-14bfb118a828 -->

```bash
npm install @dimforge/rapier3d-compat@0.14.0
```

In `main.ts`, before the loop starts:

```ts
import RAPIER from "@dimforge/rapier3d-compat";

await RAPIER.init();                                   // loads the engine's WebAssembly
const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
world.timestep = 1 / 60;                               // the same step as our loop

world.createCollider(RAPIER.ColliderDesc.cuboid(12, 0.1, 10).setTranslation(12, -0.1, 10));   // the floor
for (const s of market.stalls) {
  const { x, z } = cellToWorld(s);
  world.createCollider(RAPIER.ColliderDesc.cuboid(1, 0.5, 1).setTranslation(x, 0.5, z));       // a fixed stall
}
```

`cuboid` takes **half** sizes: `cuboid(1, 0.5, 1)` is a 2 × 1 × 2 m box.

Vite's default build target doesn't allow `await` at the top of a file, so wrap the setup and the loop's start in `async function start() { … }` and call `start()` at the bottom of `main.ts`.

## Step 2: drop some crates
<!-- bite: 1fb08646-a855-44c9-b674-5100433e523e -->

```ts
const crates: { body: RAPIER.RigidBody; mesh: THREE.Mesh }[] = [];
const crateBox = new THREE.BoxGeometry(0.5, 0.5, 0.5);
for (let i = 0; i < 6; i++) {
  const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(5 + (i % 2) * 0.3, 1 + i * 0.6, 3));
  world.createCollider(RAPIER.ColliderDesc.cuboid(0.25, 0.25, 0.25).setRestitution(0.2), body);
  const mesh = new THREE.Mesh(crateBox, new THREE.MeshLambertMaterial({ color: "#f59e0b" }));
  mesh.castShadow = true;
  scene.add(mesh);
  crates.push({ body, mesh });
}
```

Restitution 0.2 means a crate bounces back at a fifth of the speed it landed with: a dull wooden thud, not a rubber ball.

## Step 3: step the world, copy to the meshes
<!-- bite: 0ed2cd36-02f5-43a6-8814-84646576e6b5 -->

In the fixed step, after Ada moves:

```ts
adaBody.setNextKinematicTranslation({ x: ada.position.x, y: 0.9, z: ada.position.z });
world.step();
for (const c of crates) {
  c.mesh.position.copy(c.body.translation());
  c.mesh.quaternion.copy(c.body.rotation());           // a quaternion is how engines store a turn
}
```

`adaBody` is a kinematic body with a capsule collider, made once like the crates:

```ts
const adaBody = world.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(3, 0.9, 3));
world.createCollider(RAPIER.ColliderDesc.capsule(0.5, 0.4), adaBody);   // half-height 0.5 + radius 0.4 = 0.9
```

Ada still uses `collide3d.ts` against the stalls; Rapier only lets her shove crates.

**Done when** six crates fall, land in a heap at (5, 3) and settle, and Ada walking into the heap knocks crates over.

## Seeing one step
<!-- bite: 0ab73bc3-7edb-4d89-a38c-0b4ea4092433 -->

![One physics step: 499,500 possible pairs are cut by the broad phase, tested exactly in the narrow phase, and the contacts go to the solver](../../images/gd3-physics-step.svg)

Each `world.step()` runs this: the broad phase skips pairs that are far apart, the narrow phase tests the rest exactly, and the solver pushes touching bodies apart.

## Your project so far
<!-- bite: 4741936e-5d25-4aef-966c-4d40c7d96229 -->

```text
src/
├── main.ts         Rapier world: floor, stalls, 6 crates, Ada's kinematic body; step, then copy
├── collide3d.ts, controller.ts, followcam.ts, light.ts, market.ts, market.txt, space.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 30f246b7-87b4-4dae-aa1c-bfc62bbf5856 -->

1. **Full sizes in `cuboid`.** `cuboid(2, 1, 2)` is a 4 × 2 × 4 m box, so crates float above the stall tops.
2. **Stepping in `frame`.** The engine then runs faster on a faster screen. Step it inside the fixed step.
3. **Moving a mesh instead of its body.** Rapier puts it back next step. Move the body; copy to the mesh.

## Check your understanding
<!-- bite: 0b6f1900-9e02-47cd-837d-c003c459240e -->

1. <!-- q: exact id="cc9aa0f7" answer="4.952" tolerance="0.005" -->
   A crate falls 1.25 m onto the floor with g = 9.81 m/s². Using v = √(2gh), how fast is it going when it lands, in m/s?

   <details><summary>Answer</summary>

   √(2 × 9.81 × 1.25) = √24.525 = 4.952 m/s.

   </details>

2. <!-- q: exact id="27608e23" answer="0.05" tolerance="0.001" -->
   That crate lands at 4.952 m/s with restitution 0.2. Using h = v² / (2g), how high does it bounce, in metres?

   <details><summary>Answer</summary>

   It leaves at 0.2 × 4.952 = 0.990 m/s. 0.990² / (2 × 9.81) = 0.980 / 19.62 = 0.05 m.

   </details>

3. <!-- q: mcq id="1871aefa" -->
   A crate is 0.8 m wide, 0.6 m high and 0.4 m deep. Which Rapier collider fits it?

   - [x] `cuboid(0.4, 0.3, 0.2)`
   - [ ] `cuboid(0.8, 0.6, 0.4)`
   - [ ] `cuboid(1.6, 1.2, 0.8)`
   - [ ] `cuboid(0.2, 0.3, 0.4)`

   <details><summary>Answer</summary>

   `cuboid` takes half sizes: 0.8/2, 0.6/2, 0.4/2.

   </details>

## Before moving on
<!-- bite: 67958c1b-6051-4e6f-8479-6947523542ef -->

You're done when the crates fall, heap and topple when Ada walks into them, the same on any screen.

**Next:** [[game-development/libraries/canvas-threejs/27-goats-that-find-their-way/index|Goats That Find Their Way]]. The market moves now, but the goat just stands there. It needs to find a way round the stalls to Ada.

## About this lesson
<!-- bite: a33e89f3-429f-45d4-b47c-2de7e83f745a -->

- **Not run yet:** the browser steps haven't been run, so what the page shows is what it should show. Listed in labs/README.md under "Market Maze in the browser". Rapier's JavaScript API was taken from its 0.14 documentation, not checked by running.
- **Level:** intermediate. Lesson 26 of 30, on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
