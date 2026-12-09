---
id: 161bfe3d-a045-4a6e-8bea-ce1ce70105a6
---

# Screens, Menus and the HUD

The game starts on load and never ends. How do we add a title, pause and endings as one small module?

## Before you start
<!-- bite: 32b7c4fc-df74-476e-8cbc-07a003f51506 -->

You've done [[game-development/libraries/canvas-threejs/14-sound-and-volume/index|Sound and Volume]] and read [[game-development/16-game-states-and-menus|Game States and Menus]], which draws the five modes and the nine transitions.

After this lesson you will be able to:

- write the game's modes as a transition table in `modes.ts`;
- only update the world while playing, and draw a message in the other modes;
- reset the level when a new game starts, and win at the flag.

## What modes.ts is
<!-- bite: aa8fc73a-a8fb-4082-ba6a-3114dc2352d6 -->

`modes.ts` is the core lesson's table as code: a `Mode` type, a `GameEvent` type, a `NEXT` table, and `next(mode, event)`, which returns the new mode or the same one if the event means nothing here. `simulates(mode)` says whether the world moves.

## Where we stopped
<!-- bite: f2a6a37d-454e-4557-ad65-26ae0cb72732 -->

Everything works, all at once, from page load, for ever.

## Step 1: the module
<!-- bite: c53712bb-c0b0-423a-b910-d414b33301c0 -->

Make `src/modes.ts`:

```ts
// The game's screens as a state machine: one mode at a time, and a table of
// which event moves to which mode.

export type Mode = "title" | "playing" | "paused" | "won" | "over";
export type GameEvent = "start" | "pause" | "resume" | "reachFlag" | "loseLastLife" | "backToTitle";

const NEXT: Record<Mode, Partial<Record<GameEvent, Mode>>> = {
  title: { start: "playing" },
  playing: { pause: "paused", reachFlag: "won", loseLastLife: "over" },
  paused: { resume: "playing", backToTitle: "title" },
  won: { backToTitle: "title" },
  over: { start: "playing", backToTitle: "title" },
};

// An event that makes no sense in this mode is ignored, not an error.
export function next(mode: Mode, event: GameEvent): Mode {
  return NEXT[mode][event] ?? mode;
}

// Only "playing" moves the world. Every mode still draws.
export function simulates(mode: Mode): boolean {
  return mode === "playing";
}
```

![The five game modes and the nine events between them; only playing moves the world](../../../images/gd-modes.svg)

## Step 2: wire it in
<!-- bite: 31aa2f2f-5fe8-4c12-ab3a-524c771454b6 -->

In `main.ts`, three changes.

**A `reset()`** that builds a fresh level, Ada, goats, puff-puff, camera, three lives and a zeroed clock, by moving the set-up lines you already have into one function. Call it once at start-up.

## Step 2: keys for the menu
<!-- bite: cbec94bb-f0d5-4161-812d-9b286f0cfc52 -->

**Keys for the menu**, handled before the game's actions:

```ts
let mode: Mode = "title";

// in the keydown handler, after startAudio():
if (e.repeat) return;
if (e.code === "Enter") {
  const before = mode;
  mode = next(mode, mode === "paused" ? "resume" : "start");
  if ((before === "title" || before === "over") && mode === "playing") reset();
} else if (e.code === "Escape") {
  mode = next(mode, mode === "playing" ? "pause" : "backToTitle");
} else input.keyDown(e.code);
```

## Step 2: update only while playing
<!-- bite: 9d32b549-9e1a-4625-9015-618ec47ddaef -->

**Update only while playing**, with the two endings:

```ts
function update(dt: number): void {
  if (simulates(mode)) {
    clock += dt;
    // … everything update() did before …
    if (lives === 0) mode = next(mode, "loseLastLife");
    if (overlaps(ada, { x: flag.x, y: flag.y, w: TILE, h: TILE })) mode = next(mode, "reachFlag");
  }
  input.endStep();
}
```

`flag` is the `F` tile's corner (`find(level, "F")[0]` times `TILE`), set in `reset()`. In `draw`, after the HUD (now `Lives 3   Puff-puff 2/6   12.4 s`), show one line for every mode but playing: "Rooftop Runner: press Enter", "Paused: Enter to go on, Esc for the title", "Made it in 41.3 s! Esc for the title", "Out of lives: Enter to try again".

**Done when** the game opens on the title, Enter starts it, Escape pauses with Ada frozen mid-air and Enter resumes, the flag shows your time, and losing the third life shows game over.

## Step 3: test it
<!-- bite: 88967fe5-2e02-4c7f-bd8a-a4fd510fc52e -->

Copy the lab's test to `src/modes.test.ts`.

**Done when** the four tests pass: a whole game's modes, ignored events, restarting from game over, and only playing simulating.

## Your project so far
<!-- bite: 0f7e95d3-cb3f-4f61-9873-09c8c84945f6 -->

```text
src/
├── main.ts       mode; reset(); Enter and Escape; update only while playing; messages
├── modes.ts      Mode, GameEvent, next, simulates
├── … the rest as before
```

## Common pitfalls
<!-- bite: 1e4648ec-979c-41a0-8fec-5347f00b963b -->

1. **Resetting on every entry to playing.** Resuming from pause would restart the level. Reset only when coming from title or over.
2. **Skipping `input.endStep()` outside playing.** A jump pressed on the pause screen would fire the moment play resumes.
3. **Menu keys reaching the game.** Enter and Escape are handled first and never passed to `input`.

## Check your understanding
<!-- bite: 1f57819d-54ce-4531-b5ef-e81f5892764a -->

1. <!-- q: mcq id="6c7d8e9a" -->
   Starting on the title, these events arrive in order: start, pause, backToTitle. Which mode is the game in at the end?

   - [x] title
   - [ ] paused
   - [ ] playing
   - [ ] over

   <details><summary>Answer</summary>

   title → playing → paused → title.

   </details>

2. <!-- q: mcq id="0e1f2a3d" -->
   The game is in "over" and a pause event arrives. What does `next` return?

   - [x] "over"
   - [ ] "paused"
   - [ ] "title"
   - [ ] an error

   <details><summary>Answer</summary>

   "over" has no pause entry, so the event is ignored and the mode stays the same.

   </details>

3. <!-- q: open id="4a5b6c7f" -->
   Pausing in this game is one `if` in `update`. Why does the frozen world still appear on screen?

   <details><summary>Answer</summary>

   The loop keeps running and `draw` runs every frame in every mode. Only `update` is skipped, so the world is drawn exactly where it stopped, with the "Paused" line on top.

   </details>

## Before moving on
<!-- bite: 1728052e-f16c-49c7-89e7-41b476419dc8 -->

You're done when the game has a beginning, a pause and two endings, and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/16-saving-progress/index|Saving Progress]]. "Made it in 41.3 s!" deserves to be remembered.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/15-screens-menus-and-the-hud/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py screens-menus-and-the-hud/typescript` runs the tests and checks this page still shows the same `modes.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 56b28da1-06ff-419d-a5f3-b1b9858ca9ab -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 15 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
