---
id: d977c84b-8a38-45e9-b25e-4689b501057e
---

# Shipping Rooftop Runner

**A Vite build is the release version of the game: `npm run build` type-checks and bundles the project, then writes everything a browser needs into `dist/`.**

## Before you start
<!-- bite: a2a0c18f-3783-4bbe-be10-abbfbacb229d -->

You've done [[game-development/libraries/canvas-threejs/18-performance/index|Performance]] and read [[game-development/19-shipping-a-game|Shipping a Game]], which lists the steps, the three classic web-build bugs and the pre-release check.

After this lesson you will be able to:

- make a release build with `npm run build` that works from any folder;
- test the build locally before anyone else sees it;
- upload it to itch.io as a playable HTML game.

## What a Vite build is
<!-- bite: c93fafda-c6f5-44f5-b7d7-fc3db7c829eb -->

The game only runs through Vite's dev server. How do we make files anyone can play from a link? `npm run build` makes the **release build**: Vite type-checks the project, bundles every module into one JavaScript file, shrinks it, and writes everything a browser needs into `dist/`: `index.html`, an `assets/` folder, and the files from `public/` (Ada's sprite sheet). `dist/` is the game; the rest of the project is how you make it.

## Where we stopped
<!-- bite: feedae8f-87fd-425f-9ad4-18dfd1866814 -->

The complete game: title, play, goats, sound, saves, a debug overlay.

## Step 1: the whole main.ts, for checking
<!-- bite: 2342f51c-a74c-40a7-8225-fc4017488638 -->

Your `main.ts` grew a piece at a time. Here it is whole, so you can compare yours line by line:

```ts
// Rooftop Runner: the browser side. Everything the game decides lives in the other
// modules; this file reads the keyboard, runs the loop, plays sounds and draws.
import { type Animator, FRAME, pickAnim, sourceRect, tick } from "./anim.ts";
import { type Camera, follow, VIEW_H, VIEW_W } from "./camera.ts";
import { overlaps } from "./collide.ts";
import { STOMP_BOUNCE, touch } from "./combat.ts";
import { type Goat, newGoat, updateGoat } from "./enemy.ts";
import { Input } from "./input.ts";
import { find, isSolid, type Level, parseLevel, TILE } from "./level.ts";
import { advance, newLoop } from "./loop.ts";
import { dbToGain } from "./mixer.ts";
import { type Mode, next, simulates } from "./modes.ts";
import { FrameStats, visibleColumns } from "./perf.ts";
import { newPlayer, type Player, updatePlayer } from "./player.ts";
import { load, recordFinish, store } from "./save.ts";
import levelText from "../levels/level1.txt?raw";

const canvas = document.querySelector<HTMLCanvasElement>("#game")!;
const ctx = canvas.getContext("2d")!;
ctx.imageSmoothingEnabled = false;
const sheet = new Image();
sheet.src = "ada-sheet.svg";

const input = new Input();
const loop = newLoop();
const stats = new FrameStats(120);
const save = load(localStorage);
let showStats = false;

// ---- the world, rebuilt by reset() ----
let mode: Mode = "title";
let level: Level, start: { tx: number; ty: number }, ada: Player, goats: Goat[];
let puffs: { x: number; y: number; w: number; h: number; got: boolean }[];
let flag: { x: number; y: number }, cam: Camera, anim: Animator, lives: number, clock: number;

function reset(): void {
  level = parseLevel(levelText);
  start = find(level, "P")[0];
  ada = newPlayer(start.tx, start.ty);
  goats = find(level, "G").map((t) => newGoat(t.tx, t.ty));
  puffs = find(level, "*").map((t) => ({ x: t.tx * TILE + 8, y: t.ty * TILE + 8, w: 16, h: 16, got: false }));
  const f = find(level, "F")[0];
  flag = { x: f.tx * TILE, y: f.ty * TILE };
  cam = { x: 0, y: 0 };
  anim = { name: "idle", time: 0 };
  lives = 3;
  clock = 0;
}

// ---- sound: master and sfx buses, made on the first key ----
let audio: AudioContext | null = null;
let sfxBus: GainNode;

function startAudio(): void {
  if (audio) return;
  audio = new AudioContext();
  const master = audio.createGain();
  master.gain.value = dbToGain(0);
  master.connect(audio.destination);
  sfxBus = audio.createGain();
  sfxBus.gain.value = dbToGain(save.volume.sfx);
  sfxBus.connect(master);
}

function beep(freq: number, seconds: number): void {
  if (!audio) return;
  const osc = audio.createOscillator();
  const env = audio.createGain();
  osc.frequency.value = freq * (0.97 + Math.random() * 0.06);
  env.gain.value = 0.2;
  osc.connect(env).connect(sfxBus);
  osc.start();
  osc.stop(audio.currentTime + seconds);
}

// ---- one fixed step ----
function hurt(): void {
  lives -= 1;
  beep(110, 0.3);
  if (lives === 0) mode = next(mode, "loseLastLife");
  else Object.assign(ada, newPlayer(start.tx, start.ty));
}

function update(dt: number): void {
  if (simulates(mode)) {
    clock += dt;
    const prevBottom = ada.y + ada.h;
    const wasOnGround = ada.onGround;
    updatePlayer(ada, input, level, dt);
    if (wasOnGround && ada.vy < 0) beep(660, 0.08);
    for (const g of goats) {
      updateGoat(g, ada, level, dt);
      const hit = touch(ada, prevBottom, g);
      if (hit === "stomp") { g.alive = false; ada.vy = -STOMP_BOUNCE; beep(880, 0.1); }
      else if (hit === "hurt") hurt();
    }
    for (const p of puffs) {
      if (!p.got && overlaps(ada, p)) { p.got = true; save.puffPuff++; beep(1320, 0.05); }
    }
    if (ada.y > level.height * TILE) hurt();
    if (mode === "playing" && overlaps(ada, { x: flag.x, y: flag.y, w: TILE, h: TILE })) {
      recordFinish(save, "level1", clock);
      store(localStorage, save);
      mode = next(mode, "reachFlag");
    }
    follow(cam, ada, level.cols * TILE);
    tick(anim, pickAnim(ada), dt);
  }
  input.endStep();
}

// ---- one frame's picture ----
function draw(): void {
  ctx.fillStyle = "#7dd3fc";
  ctx.fillRect(0, 0, VIEW_W, VIEW_H);
  ctx.save();
  ctx.translate(-Math.round(cam.x), -Math.round(cam.y));
  const { first, last } = visibleColumns(cam.x, VIEW_W, level.cols);
  ctx.fillStyle = "#b45309";
  for (let tx = first; tx <= last; tx++) {
    for (let ty = 0; ty < level.height; ty++) if (isSolid(level, tx, ty)) ctx.fillRect(tx * TILE, ty * TILE, TILE, TILE);
  }
  ctx.fillStyle = "#facc15";
  for (const p of puffs) if (!p.got) ctx.fillRect(p.x, p.y, p.w, p.h);
  ctx.fillStyle = "#16a34a";
  ctx.fillRect(flag.x + 12, flag.y, 8, TILE);
  ctx.fillStyle = "#6b7280";
  for (const g of goats) if (g.alive) ctx.fillRect(Math.round(g.x), Math.round(g.y), g.w, g.h);
  const { sx, sy } = sourceRect(anim);
  ctx.translate(Math.round(ada.x + ada.w / 2), Math.round(ada.y + ada.h - FRAME));
  ctx.scale(ada.facing, 1);
  ctx.drawImage(sheet, sx, sy, FRAME, FRAME, -FRAME / 2, 0, FRAME, FRAME);
  ctx.restore();

  ctx.fillStyle = "#111827";
  ctx.font = "16px system-ui";
  ctx.fillText(`Lives ${lives}   Puff-puff ${puffs.filter((p) => p.got).length}/${puffs.length}   ${clock.toFixed(1)} s`, 12, 22);
  const best = save.bestTimes["level1"];
  const message: Partial<Record<Mode, string>> = {
    title: `Rooftop Runner: press Enter${best !== undefined ? `   Best ${best.toFixed(1)} s` : ""}`,
    paused: "Paused: Enter to go on, Esc for the title",
    won: `Made it in ${clock.toFixed(1)} s! Esc for the title`,
    over: "Out of lives: Enter to try again",
  };
  if (message[mode]) ctx.fillText(message[mode]!, 12, VIEW_H / 2);
  if (showStats) ctx.fillText(`worst ${stats.worst().toFixed(1)} ms   over budget ${stats.overBudget()}/120`, 12, 340);
}

// ---- keys ----
addEventListener("keydown", (e) => {
  startAudio();
  if (e.code === "Space" || e.code.startsWith("Arrow")) e.preventDefault();
  if (e.code === "F3") { showStats = !showStats; e.preventDefault(); return; }
  if (e.repeat) return;
  if (e.code === "Enter") {
    const before = mode;
    mode = next(mode, mode === "paused" ? "resume" : "start");
    if ((before === "title" || before === "over") && mode === "playing") reset();
  } else if (e.code === "Escape") {
    mode = next(mode, mode === "playing" ? "pause" : "backToTitle");
  } else input.keyDown(e.code);
});
addEventListener("keyup", (e) => input.keyUp(e.code));
addEventListener("blur", () => input.held.clear());

// ---- the loop ----
let lastTime = performance.now();
function frame(now: number): void {
  const frameTime = (now - lastTime) / 1000;
  lastTime = now;
  const t0 = performance.now();
  advance(loop, frameTime, update);
  draw();
  stats.add(performance.now() - t0);
  requestAnimationFrame(frame);
}

reset();
requestAnimationFrame(frame);
```

## Step 2: relative paths
<!-- bite: 03a79ab3-01ea-4f37-8761-79ad0be9415c -->

itch.io serves your game from a subfolder, so paths that start at the site's top (`/assets/…`) break. Make `vite.config.ts` in the project folder:

```ts
import { defineConfig } from "vite";

export default defineConfig({
  base: "./",   // find every file relative to index.html
});
```

## Step 3: build and test the build
<!-- bite: 4753beb9-45f2-4184-a0eb-d8df68a6a1e7 -->

```bash
npm run build
npm run preview
```

`preview` serves `dist/` the way a real host would, usually at `http://localhost:4173/`. Play the **pre-release check** from the core lesson on this, not on `npm run dev`: title, a stomp, a hurt, a fall, pause, game over, the flag, sound after the first key, the best time after a refresh, and F3's worst frame.

![Shipping: src and public are built by Vite into dist, zipped, and uploaded to an itch.io HTML page](../../images/gd-ship-pipeline.svg)

**Done when** every item in the check passes on `npm run preview`.

## Step 4: zip and upload
<!-- bite: f8987aaf-538b-40d4-96dc-1b2da453bd8c -->

Zip the **contents** of `dist/`, so `index.html` is at the top of the zip:

```bash
cd dist && zip -r ../rooftop-runner.zip . && cd ..
```

On itch.io: **Upload new project**, Kind of project **HTML**, upload the zip and tick **This file will be played in the browser**. Under embed options set the size to **960 × 528** (the canvas's 640 × 352 shown 1.5 times larger, as `index.html` does). Write the controls in the description: arrows or A/D to run, Space, W or up to jump, Enter to start, Esc to pause, F3 for frame times. Add a screenshot. Save as a **draft** first, open the draft link and play it once more.

**Done when** the game plays on its itch.io page from start to flag, and someone who hasn't seen it can start without asking you anything.

## Your project so far
<!-- bite: 1d09f5b9-0141-4d73-96ee-cd70e6d73a18 -->

```text
rooftop-runner/
├── index.html, vite.config.ts, package.json
├── levels/level1.txt
├── public/ada-sheet.svg
├── src/        12 modules + main.ts + 12 test files
├── dist/       the release build
└── rooftop-runner.zip
```

That's a complete, shipped 2D game, every part of which you wrote.

## Common pitfalls
<!-- bite: 5135b77d-f3ed-4353-a286-72c4d6959af1 -->

1. **Zipping the `dist` folder itself.** The zip then holds `dist/index.html`, and itch.io can't find the game. Zip what's inside.
2. **Forgetting `base: "./"`.** A blank page on itch.io, while `npm run preview` worked.
3. **Testing only `npm run dev`.** The build is bundled differently; test what you ship.

## Check your understanding
<!-- bite: 0bfcc739-89e7-4f53-bb9c-e2e795722a6e -->

1. <!-- q: mcq id="2e3f4a5d" -->
   What does `base: "./"` in `vite.config.ts` do?

   - [x] makes the built page find its files relative to `index.html`, so it works from any folder
   - [ ] puts the build in the current folder
   - [ ] turns off bundling
   - [ ] serves the game at the site's root

   <details><summary>Answer</summary>

   It writes relative paths into the build, so it works in itch.io's subfolder.

   </details>

2. <!-- q: mcq id="6a7b8c9f" -->
   Which command should the pre-release check be played on?

   - [ ] `npm run dev`
   - [x] `npm run preview`, after `npm run build`
   - [ ] `node --test`

   <details><summary>Answer</summary>

   `preview` serves the real release build from `dist/`.

   </details>

3. <!-- q: exact id="0c1d2e3c" answer="960" -->
   The canvas is 640 × 352 and the page shows it 1.5 times larger. How wide should the itch.io embed be, in pixels?

   <details><summary>Answer</summary>

   640 × 1.5 = 960 (and 352 × 1.5 = 528 high).

   </details>

## Before moving on
<!-- bite: e8ecab6b-c6da-4e76-ac32-c3e01a5be2d9 -->

You're done when Rooftop Runner plays on its itch.io page. Send the link to someone.

**Next:** Market Maze, the 3D game in Three.js, comes in the next set of lessons. Meanwhile, [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games]] in the core subject is the bridge: what drawing costs, and how games fake what they can't afford.

## Related
<!-- bite: 66ef1e3f-b87c-483e-8ad9-0db77b35df44 -->

- [[game-development/19-shipping-a-game|Shipping a Game]]: the check, and why shipping small matters.

## About this lesson
<!-- bite: e0bea85b-ebed-4c49-817b-6bd2d36303b0 -->

- **Not run yet (partly):** the production build was run in the 2026-12-12 run-queue session (`tsc --noEmit && vite build`, preview served, title screen screenshotted headless), but the itch.io upload and playing it on the page haven't been done yet. Listed in labs/README.md, "Labs not run yet" (Rooftop Runner in the browser).
- **Level:** beginner. In [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
