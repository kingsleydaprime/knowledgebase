---
id: 695d0b19-34f7-496b-b63d-3514db48bb06
---

# Saving Progress

A personal best, and a refresh wipes it. How do we save so it survives updates and breakage?

## Before you start
<!-- bite: 09bceec6-0668-4d98-9b9e-9b3655f6c887 -->

You've done [[game-development/libraries/canvas-threejs/15-screens-menus-and-the-hud/index|Screens, Menus and the HUD]] and read [[game-development/17-saving-progress|Saving Progress]], which explains versions, migration and falling back to a fresh save.

After this lesson you will be able to:

- save and load a versioned JSON save with `save.ts`;
- upgrade a version 1 save to version 2;
- test saving without a browser, using a fake storage.

## What localStorage is
<!-- bite: d7060b72-8710-4adc-8b9a-e190ff562d30 -->

`localStorage` is a small key–value store the browser keeps for each website, which lasts after the tab closes. It only stores strings, so the save goes in as JSON. `save.ts` never touches `localStorage` directly: it takes any object with `getItem` and `setItem`, so the tests can pass in a `Map` instead.

## Where we stopped
<!-- bite: a8a30089-1b0f-4f80-aeaa-b5305eaa5905 -->

The game has a title, pause, win and game over, and forgets everything on refresh.

## Step 1: the module
<!-- bite: 51c59060-4f24-4df6-a05f-83be4c779bbc -->

Make `src/save.ts`:

```ts
// Saving progress as versioned JSON. A save from an older version is upgraded;
// a broken save is replaced by a fresh one instead of crashing the game.

export const SAVE_KEY = "rooftop-runner/save";
export const VERSION = 2;

export type SaveV1 = { version: 1; bestTime: number | null };
export type Save = {
  version: 2;
  bestTimes: Record<string, number>;   // level name → fastest finish, in seconds
  puffPuff: number;                     // collected over all runs
  volume: { music: number; sfx: number };   // dB
};

// The small part of localStorage we use, so tests can pass in a fake.
export type Storage = { getItem(k: string): string | null; setItem(k: string, v: string): void };

export function freshSave(): Save {
  return { version: 2, bestTimes: {}, puffPuff: 0, volume: { music: -12, sfx: 0 } };
}

export function migrate(data: { version?: unknown }): Save {
  if (data.version === 2) return data as Save;
  if (data.version === 1) {
    const old = data as SaveV1;
    const save = freshSave();
    if (old.bestTime !== null) save.bestTimes["level1"] = old.bestTime;   // v1 only had one level
    return save;
  }
  throw new Error(`unknown save version ${String(data.version)}`);
}

export function load(storage: Storage): Save {
  const text = storage.getItem(SAVE_KEY);
  if (text === null) return freshSave();
  try {
    return migrate(JSON.parse(text));
  } catch {
    return freshSave();   // corrupt or from the future: start again rather than crash
  }
}

export function store(storage: Storage, save: Save): void {
  storage.setItem(SAVE_KEY, JSON.stringify(save));
}

// Record a finish; returns true if it's a new best.
export function recordFinish(save: Save, level: string, seconds: number): boolean {
  const best = save.bestTimes[level];
  if (best !== undefined && best <= seconds) return false;
  save.bestTimes[level] = seconds;
  return true;
}
```

![Loading a save: nothing saved is a fresh save, version 2 is used, version 1 is upgraded, anything broken or unknown is a fresh save](../../../images/gd-save-flow.svg)

## Step 2: save at the flag, show the best
<!-- bite: dc34de78-2293-42f8-bea7-39a26a2cdcf0 -->

In `main.ts`:

```ts
import { load, recordFinish, store } from "./save.ts";

const save = load(localStorage);

// where Ada reaches the flag, before changing mode:
const isBest = recordFinish(save, "level1", clock);
store(localStorage, save);

// on the title screen message:
const best = save.bestTimes["level1"];
// "Rooftop Runner: press Enter" + (best ? `   Best ${best.toFixed(1)} s` : "")
```

Count puff-puff into `save.puffPuff` as Ada collects them (it's stored with the next finish), and use `save.volume.sfx` for the sfx bus's gain in place of 0 dB.

**Done when** a finish shows on the title screen as your best, survives a page refresh, and only changes when you beat it. To see the upgrade work, in the browser's console run `localStorage.setItem("rooftop-runner/save", JSON.stringify({ version: 1, bestTime: 60 }))`, refresh, and the title shows "Best 60.0 s".

## Step 3: test it
<!-- bite: 250b4e79-b570-48e9-b80f-e355704c383a -->

Copy the lab's test to `src/save.test.ts`.

**Done when** the five tests pass: nothing saved, a v1 upgrade, a v1 with no best time, broken and unknown saves, and a best time that round-trips through storage.

## Your project so far
<!-- bite: 8dbb37cf-652d-4cd9-a763-97a1bb8faa72 -->

```text
src/
├── main.ts       load on start; recordFinish and store at the flag; best on the title
├── save.ts       versioned save: freshSave, migrate, load, store, recordFinish
├── … the rest as before
```

## Common pitfalls
<!-- bite: 763ec0b5-4bfa-48c6-a98f-5fa47f038e3a -->

1. **`JSON.parse` without `try`.** One broken save and the game never starts again for that player.
2. **Calling `localStorage` inside `save.ts`.** Then it can't be tested in Node, and a private-mode browser that blocks storage crashes it.
3. **Saving every frame.** Save at the flag and on settings changes; writing storage in the loop is slow.

## Check your understanding
<!-- bite: 89f8d531-c68c-4f78-9bf7-15c69768c0e6 -->

1. <!-- q: exact id="8b9c0d1f" answer="52" -->
   `load` finds `{"version": 1, "bestTime": 52}`. What is `bestTimes.level1` in the save it returns?

   <details><summary>Answer</summary>

   52: `migrate` copies the version 1 best time into `bestTimes.level1`.

   </details>

2. <!-- q: mcq id="2d3e4f5a" -->
   The best time for level1 is 30.5. What does `recordFinish(save, "level1", 31)` return?

   - [ ] true
   - [x] false

   <details><summary>Answer</summary>

   False: 31 is slower than 30.5, so the best stays.

   </details>

3. <!-- q: mcq id="6f7a8b9c" -->
   `localStorage` holds `{"version": 2, "bestTi`, cut off when the browser crashed. What does `load` return?

   - [x] a fresh save
   - [ ] the half it can read
   - [ ] null
   - [ ] it throws an error

   <details><summary>Answer</summary>

   `JSON.parse` throws, the `catch` returns `freshSave()`, and the game starts normally.

   </details>

## Before moving on
<!-- bite: f7df4ab1-5c7d-41e9-a3e8-f1d0725c3c79 -->

You're done when best times survive refreshes and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/17-performance/index|Performance]]. The game is complete. Next, check it keeps to its 16.67 ms.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/16-saving-progress/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py saving-progress/typescript` runs the tests and checks this page still shows the same `save.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 013a962c-61d2-49da-889c-add825a28f42 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 16 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
