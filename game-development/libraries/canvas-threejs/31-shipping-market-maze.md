---
id: c90022aa-2f9b-4cd5-95fd-4e97a63ffac3
---

# Shipping Market Maze

**A 3D build is the same release build as Rooftop Runner's, with three differences: a bigger download, a physics engine in WebAssembly, and a graphics card that matters more than on a laptop.**

## Before you start
<!-- bite: 8d2fd0f3-fa76-41c6-b0f0-15205bcb280e -->

You've done [[game-development/libraries/canvas-threejs/30-the-3d-frame-budget|The 3D Frame Budget]] and shipped Rooftop Runner in [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|Shipping Rooftop Runner]]. The steps are the same; this lesson adds what 3D changes. [[game-development/30-tools-and-production|Tools and Production]] covers the bigger picture.

After this lesson you will be able to:

- check your `main.ts` against the whole of it, in one place;
- build Market Maze, test the build, and upload it to itch.io;
- say what 3D adds to the pre-release check.

## What changes for a 3D build
<!-- bite: f823fd53-ccb9-4c8b-9ac1-f60f93e7825d -->

Market Maze is fast and you can win or lose a round. What's left between it and a link you can send to a friend? **The download is bigger:** Three.js and Rapier's engine come to one or two megabytes, where Rooftop Runner was a few kilobytes, so test the first load on a slow connection. **Rapier's engine is WebAssembly:** the `-compat` package carries it inside its JavaScript, so Vite needs no extra setup and nothing extra to upload. **The GPU matters:** a phone's graphics can be far slower than its processor, so play the build on a phone, not just a laptop.

## Where we stopped
<!-- bite: 48e889de-dda5-442e-927d-f875c5cca783 -->

The game is complete and measured. It only runs on `npm run dev`.

## Step 1: the whole main.ts, for checking
<!-- bite: 61d4b9de-311f-43bb-bd67-13e74599b875 -->

[[game-development/libraries/canvas-threejs/20-into-3d|Lesson 20]] to [[game-development/libraries/canvas-threejs/30-the-3d-frame-budget|lesson 30]] built `main.ts` in pieces. Here it is whole. Compare yours with it; the rules stay in the tested modules.

```ts
// Market Maze: the browser side. Every rule lives in a tested module; this file wires them up and draws.
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import mapText from "./market.txt?raw";
import { advance, newLoop } from "./loop.ts";
import { vec } from "./space.ts";
import { CELL, cellToWorld, ITEM_NAMES, parseMarket, worldToCell, type Cell } from "./market.ts";
import { CAM_STIFFNESS, cameraTarget, damp, lookPoint } from "./followcam.ts";
import { facingYaw, moveDirection, walk } from "./controller.ts";
import { collideWithMarket } from "./collide3d.ts";
import { findPath } from "./astar.ts";
import { collect, goatBump, goatChoice, newRound, reachExit, RUN_HOME_FOR, tick } from "./round.ts";

// ---- renderer, scene, camera, lights (lessons 20, 23)
const canvas = document.querySelector<HTMLCanvasElement>("#game")!;
const hud = document.querySelector<HTMLDivElement>("#hud")!;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(1280, 720);
renderer.shadowMap.enabled = true;
const scene = new THREE.Scene();
scene.background = new THREE.Color("#bae6fd");
const camera = new THREE.PerspectiveCamera(60, 1280 / 720, 0.1, 100);

scene.add(new THREE.AmbientLight("#ffffff", 0.25));
const sun = new THREE.DirectionalLight("#ffffff", 0.75);
sun.position.set(18, 8, 10);
sun.target.position.set(12, 0, 10);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15 });
scene.add(sun, sun.target);

// ---- the market from the map (lessons 22, 30)
const market = parseMarket(mapText);
const W = market.cols * CELL, D = market.rows.length * CELL;
const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshLambertMaterial({ color: "#e7d7b1" }));
floor.rotation.x = -Math.PI / 2;
floor.position.set(W / 2, 0, D / 2);
floor.receiveShadow = true;
scene.add(floor);

const stallBox = new THREE.BoxGeometry(CELL, 1, CELL);
const stalls = new THREE.InstancedMesh(stallBox, new THREE.MeshLambertMaterial({ color: "#92400e" }), market.stalls.length);
const m4 = new THREE.Matrix4();
market.stalls.forEach((s, i) => {
  const { x, z } = cellToWorld(s);
  stalls.setMatrixAt(i, m4.makeTranslation(x, 0.5, z));
});
stalls.castShadow = stalls.receiveShadow = true;
scene.add(stalls);

const ITEM_COLOURS: Record<string, string> = { T: "#dc2626", Y: "#a16207", O: "#a855f7", R: "#f5f5f4", F: "#38bdf8" };
const itemBalls = market.items.map((item) => {
  const { x, z } = cellToWorld(item);
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(0.3), new THREE.MeshBasicMaterial({ color: ITEM_COLOURS[item.code] }));
  mesh.position.set(x, 0.5, z);
  scene.add(mesh);
  return { code: item.code, mesh };
});

const start = cellToWorld(market.ada);
const ada = new THREE.Mesh(new THREE.CapsuleGeometry(0.4, 1), new THREE.MeshLambertMaterial({ color: "#2563eb" }));
ada.position.set(start.x, 0.9, start.z);
ada.castShadow = true;
const nose = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 0.2), new THREE.MeshLambertMaterial({ color: "#1e3a8a" }));
nose.position.set(0, 0.5, -0.4);                              // on her front, so you can see which way she faces
ada.add(nose);
scene.add(ada);

const goatHome = market.goats[0];
const g0 = cellToWorld(goatHome);
const goatMesh = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 0.8), new THREE.MeshLambertMaterial({ color: "#f5f5f4" }));
goatMesh.position.set(g0.x, 0.4, g0.z);
goatMesh.castShadow = true;
scene.add(goatMesh);

// ---- keys held down
const keys = new Set<string>();
addEventListener("keydown", (e) => keys.add(e.key.toLowerCase()));
addEventListener("keyup", (e) => keys.delete(e.key.toLowerCase()));

// ---- the goat walks its path (lesson 28) and picks a goal (lesson 29)
const GOAT_SPEED = 2.5;
const goat = { mesh: goatMesh, path: [] as Cell[], replanIn: 0 };
function stepGoat(dt: number, goal: Cell) {
  goat.replanIn -= dt;
  if (goat.replanIn <= 0) {
    goat.path = findPath(market, worldToCell(goat.mesh.position.x, goat.mesh.position.z), goal) ?? [];
    goat.replanIn = 0.5;
  }
  if (goat.path.length < 2) return;
  const to = cellToWorld(goat.path[1]);
  const dx = to.x - goat.mesh.position.x, dz = to.z - goat.mesh.position.z;
  const d = Math.hypot(dx, dz);
  const move = Math.min(d, GOAT_SPEED * dt);
  if (d > 0) { goat.mesh.position.x += (dx / d) * move; goat.mesh.position.z += (dz / d) * move; }
  if (d <= GOAT_SPEED * dt) goat.path.shift();
}

const walkways: Cell[] = [];
market.rows.forEach((line, row) => [...line].forEach((ch, col) => { if (ch !== "#") walkways.push({ col, row }); }));
let wanderTo: Cell = goatHome;
function wanderGoal(): Cell {
  const here = worldToCell(goat.mesh.position.x, goat.mesh.position.z);
  if (here.col === wanderTo.col && here.row === wanderTo.row) wanderTo = walkways[Math.floor(Math.random() * walkways.length)];
  return wanderTo;
}

// ---- physics, the round, and the loop (lessons 24–30)
async function startGame() {
  await RAPIER.init();
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.timestep = 1 / 60;
  world.createCollider(RAPIER.ColliderDesc.cuboid(W / 2, 0.1, D / 2).setTranslation(W / 2, -0.1, D / 2));
  for (const s of market.stalls) {
    const { x, z } = cellToWorld(s);
    world.createCollider(RAPIER.ColliderDesc.cuboid(1, 0.5, 1).setTranslation(x, 0.5, z));
  }
  const crateBox = new THREE.BoxGeometry(0.5, 0.5, 0.5);
  const crates = Array.from({ length: 6 }, (_, i) => {
    const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(5 + (i % 2) * 0.3, 1 + i * 0.6, 3));
    world.createCollider(RAPIER.ColliderDesc.cuboid(0.25, 0.25, 0.25).setRestitution(0.2), body);
    const mesh = new THREE.Mesh(crateBox, new THREE.MeshLambertMaterial({ color: "#f59e0b" }));
    mesh.castShadow = true;
    scene.add(mesh);
    return { body, mesh };
  });
  const adaBody = world.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(start.x, 0.9, start.z));
  world.createCollider(RAPIER.ColliderDesc.capsule(0.5, 0.4), adaBody);

  const round = newRound(market.items.map((i) => i.code));
  let sinceBump = 99;
  let camYaw = 0;
  let camPos = cameraTarget(vec(start.x, 0, start.z), camYaw);

  function step(dt: number) {
    tick(round, dt);
    if (round.state === "shopping") {
      if (keys.has("q")) camYaw += 120 * dt;
      if (keys.has("e")) camYaw -= 120 * dt;
      const ix = (keys.has("d") ? 1 : 0) - (keys.has("a") ? 1 : 0);
      const iz = (keys.has("w") ? 1 : 0) - (keys.has("s") ? 1 : 0);
      const dir = moveDirection(ix, iz, camYaw);
      const next = walk(vec(ada.position.x, 0, ada.position.z), dir, dt);
      const safe = collideWithMarket(market, next.x, next.z);
      ada.position.x = safe.x;
      ada.position.z = safe.z;
      if (ix !== 0 || iz !== 0) ada.rotation.y = THREE.MathUtils.degToRad(facingYaw(dir));

      for (const ball of itemBalls) {
        const near = Math.hypot(ball.mesh.position.x - ada.position.x, ball.mesh.position.z - ada.position.z) < 0.8;
        if (ball.mesh.visible && near && collect(round, ball.code)) ball.mesh.visible = false;
      }
      const adaCell = worldToCell(ada.position.x, ada.position.z);
      if (adaCell.col === market.exit.col && adaCell.row === market.exit.row) reachExit(round);

      sinceBump += dt;
      const gap = Math.hypot(goat.mesh.position.x - ada.position.x, goat.mesh.position.z - ada.position.z);
      if (gap < 0.8 && sinceBump >= RUN_HOME_FOR) { goatBump(round); sinceBump = 0; }
      const choice = goatChoice(sinceBump, gap);
      stepGoat(dt, choice === "home" ? goatHome : choice === "chase" ? adaCell : wanderGoal());
    }

    adaBody.setNextKinematicTranslation({ x: ada.position.x, y: 0.9, z: ada.position.z });
    world.step();
    for (const c of crates) {
      c.mesh.position.copy(c.body.translation());
      c.mesh.quaternion.copy(c.body.rotation());
    }

    const feet = vec(ada.position.x, 0, ada.position.z);
    camPos = damp(camPos, cameraTarget(feet, camYaw), CAM_STIFFNESS, dt);
    camera.position.set(camPos.x, camPos.y, camPos.z);
    const look = lookPoint(feet);
    camera.lookAt(look.x, look.y, look.z);
  }

  const debug = new URLSearchParams(location.search).has("debug");
  let avgMs = 16.7;
  const loop = newLoop();
  let last = performance.now();
  function frame(now: number) {
    const t0 = performance.now();
    advance(loop, (now - last) / 1000, step);
    last = now;
    renderer.render(scene, camera);
    avgMs = avgMs * 0.95 + (performance.now() - t0) * 0.05;
    hud.textContent = round.state === "won" ? "You made it! 🎉"
      : round.state === "lost" ? "The market closed."
      : `${Math.ceil(round.timeLeft)} s · ${[...round.needed].map((c) => (round.got.has(c) ? "✓" : "") + ITEM_NAMES[c]).join(", ")}`;
    if (debug) hud.textContent += ` · ${avgMs.toFixed(1)} ms · ${renderer.info.render.calls} draws`;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

startGame();
```

## Step 2: relative paths, build, and test the build
<!-- bite: fbf87dea-e581-4c48-beb0-e1ec9b0bae39 -->

Make `vite.config.ts` exactly as in [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|lesson 19]], with `base: "./"`, then:

```bash
npm run build
npm run preview
```

Play the pre-release check on `npm run preview`, plus three 3D checks: the first load on the browser's "Slow 4G" setting (in the developer tools' Network panel), a whole round on a phone, and `?debug` on that phone.

**Done when** a round can be won and lost on `npm run preview`, and the phone stays near 60 frames a second.

## Step 3: zip and upload
<!-- bite: e3329959-7c0b-4598-9421-d1caae285069 -->

```bash
cd dist && zip -r ../market-maze.zip . && cd ..
```

On itch.io, as for Rooftop Runner: an **HTML** project, the zip, **This file will be played in the browser**, and an embed size of **1280 × 720**. Phones need on-screen buttons to play; until you add them, say "keyboard needed" in the description. Write the controls: WASD to walk, Q and E to turn the camera. Save as a draft, play the draft link, then publish.

**Done when** Market Maze plays on its itch.io page from the first item to the exit.

## Your project so far
<!-- bite: 250ae9e8-4c0b-4b90-8b97-964ac177e34c -->

```text
market-maze/
├── index.html, vite.config.ts, package.json
├── src/        9 modules + market.txt + main.ts + 8 test files
├── dist/       the release build
└── market-maze.zip
```

## Common pitfalls
<!-- bite: 0c94cf94-893d-4071-9587-a298c8f8f367 -->

1. **Testing only on a laptop.** Phones are where 3D games drop frames; check one before you publish.
2. **Forgetting `base: "./"`.** A blank page on itch.io, as in [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|lesson 19]].
3. **A sky-blue screen and nothing else.** `RAPIER.init()` failed or wasn't awaited. Look for the error in the browser console.

## Check your understanding
<!-- bite: 5299c346-31bd-4246-a0ac-05146c945422 -->

1. <!-- q: exact id="3bfea189" answer="7200" -->
   A round lasts 120 s and the game steps at a fixed 60 Hz. A player on a 144 Hz monitor plays a whole round. How many fixed steps does the game run?

   <details><summary>Answer</summary>

   120 × 60 = 7200. The fixed step doesn't depend on the monitor; only the number of frames drawn does.

   </details>

2. <!-- q: exact id="cc1e26b0" answer="2560" -->
   The renderer is 1280 × 720 and caps the pixel ratio at 2. A phone's ratio is 2.75. How many pixels wide is the canvas's drawing buffer?

   <details><summary>Answer</summary>

   min(2.75, 2) = 2, so 1280 × 2 = 2560.

   </details>

3. <!-- q: mcq id="d56b10e5" -->
   The build works on `npm run preview` but shows a blank page on itch.io. What's the likeliest cause?

   - [x] `base: "./"` is missing from `vite.config.ts`
   - [ ] the shadow map is too small
   - [ ] the goat has no path
   - [ ] the fixed step is too short

   <details><summary>Answer</summary>

   itch.io serves the game from a subfolder, so paths that start at the site's top break. `base: "./"` makes them relative.

   </details>

## Before moving on
<!-- bite: fd0c07e6-cbe6-4a9f-ac4f-29ed1b7b342b -->

You're done when Market Maze is on itch.io and someone else has played a round.

**Next:** that's both games. [[game-development/31-getting-started|Getting Started]] in the core subject suggests what to build next, and [[game-development/libraries/index|Game Libraries]] builds the same two games in Pygame and raylib, if you want to see how other tools do it.

## About this lesson
<!-- bite: 91eaca37-7fdf-4465-a9f0-4719374f45b7 -->

- **Not run yet (partly):** the build was run in the 2026-12-12 run-queue session (the `main.ts` above compiled under `tsc --noEmit` strict and built with Vite, preview served), but playing the browser game and the upload haven't been done yet. Listed in labs/README.md under "Market Maze in the browser". The download size is an estimate.
- **Level:** intermediate. The last on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
