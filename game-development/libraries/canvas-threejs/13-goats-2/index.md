---
id: 24c02b97-38e7-4cef-9bed-05cf5b4a8cbc
---

# Goats 2: Chasing and Stomping

The goat ignores Ada, even when she lands on its head. Next: a second state, and who wins when they touch.

## Before you start
<!-- bite: e59d9a63-a70b-4189-832d-fc808a129ce0 -->

You've done [[game-development/libraries/canvas-threejs/12-goats-1/index|Goats 1]] and read [[game-development/13-enemy-state-machines|Enemy State Machines]] (chase, hysteresis) and [[game-development/14-character-collisions|Character Collisions]] (stomp or hurt).

After this lesson you will be able to:

- add a chase state with two thresholds to the goat;
- decide stomp or hurt from Ada's feet in the previous step;
- give Ada three lives and send her back to the start when hurt.

## What changes
<!-- bite: ea5de00d-595b-4b9b-a414-c4d329dda287 -->

`enemy.ts` gets the state machine: a `state` field, a `think` function with the two transitions (start chasing within 160 px on the same level, give up past 240 px), and chase behaviour (face Ada, run at 110 px/s, stop at drops). A new `combat.ts` has one function, `touch`, that says `"none"`, `"stomp"` or `"hurt"`.

## Where we stopped
<!-- bite: 6a01e6ab-c631-4763-9c88-760951ada401 -->

The goat patrols; Ada passes through it.

## Step 1: the goat thinks
<!-- bite: 16ca3cb5-04b6-485a-8a2e-0f07ed544fe2 -->

Replace `src/enemy.ts`:

```ts
// The goat: walks up and down its rooftop, and charges when Ada comes close.
import { type Body, type Box, moveX, moveY } from "./collide.ts";
import { type Level, TILE, isSolid, toTile } from "./level.ts";
import { GRAVITY, MAX_FALL } from "./player.ts";

export const PATROL_SPEED = 60;   // px/s
export const CHASE_SPEED = 110;   // px/s
export const NOTICE = 160;        // starts chasing when Ada is this close (px, sideways)
export const GIVE_UP = 240;       // stops chasing when she gets this far away
export const SAME_LEVEL = 48;     // and only if she's roughly on its level (px, up or down)

export type GoatState = "patrol" | "chase";
export type Goat = Body & { state: GoatState; dir: 1 | -1; alive: boolean };

export function newGoat(tx: number, ty: number): Goat {
  const w = 24, h = 20;
  return {
    x: tx * TILE + (TILE - w) / 2, y: (ty + 1) * TILE - h, w, h,
    vx: 0, vy: 0, onGround: false, state: "patrol", dir: -1, alive: true,
  };
}

// Is there a wall in front, or no floor in front? Then turn round.
export function blockedAhead(g: Goat, level: Level): boolean {
  const aheadX = g.dir > 0 ? g.x + g.w + 1 : g.x - 1;
  const tx = toTile(aheadX);
  const feet = toTile(g.y + g.h - 1);
  return isSolid(level, tx, feet) || !isSolid(level, tx, feet + 1);
}

// The state machine: what the goat is doing decides how it reacts.
export function think(g: Goat, ada: Box): void {
  const dx = (ada.x + ada.w / 2) - (g.x + g.w / 2);
  const dy = Math.abs((ada.y + ada.h) - (g.y + g.h));
  const sees = dy <= SAME_LEVEL;
  if (g.state === "patrol" && sees && Math.abs(dx) <= NOTICE) g.state = "chase";
  else if (g.state === "chase" && (!sees || Math.abs(dx) > GIVE_UP)) g.state = "patrol";
  if (g.state === "chase") g.dir = dx >= 0 ? 1 : -1;
}

export function updateGoat(g: Goat, ada: Box, level: Level, dt: number): void {
  if (!g.alive) return;
  think(g, ada);
  if (blockedAhead(g, level)) {
    if (g.state === "patrol") g.dir = g.dir === 1 ? -1 : 1;   // patrolling: turn round
    else { g.vx = 0; return; }                                // chasing: stop at the edge, don't jump off
  }
  g.vx = g.dir * (g.state === "chase" ? CHASE_SPEED : PATROL_SPEED);
  g.vy = Math.min(g.vy + GRAVITY * dt, MAX_FALL);
  g.onGround = false;
  moveX(g, level, g.vx * dt);
  moveY(g, level, g.vy * dt);
}
```

`updateGoat` now takes Ada's box, so it can think about her.

![The goat state machine: patrol to chase within 160 px on its level, chase to patrol past 240 px](../../../images/gd-goat-states.svg)

## Step 2: who wins
<!-- bite: 61a10793-e23e-403d-a5ab-0977aea64bea -->

Make `src/combat.ts`:

```ts
// What happens when Ada and a goat touch: landing on it from above wins, anything else hurts.
import { type Box, overlaps } from "./collide.ts";

export const STOMP_BOUNCE = 400;   // px/s, Ada's upward speed after a stomp
export const STOMP_SLACK = 4;      // px: her feet may be this far below the goat's top last step

export type Hit = "none" | "stomp" | "hurt";

// prevBottom: where Ada's feet were before this step's move.
export function touch(ada: Box & { vy: number }, prevBottom: number, goat: Box & { alive: boolean }): Hit {
  if (!goat.alive || !overlaps(ada, goat)) return "none";
  if (ada.vy > 0 && prevBottom <= goat.y + STOMP_SLACK) return "stomp";
  return "hurt";
}
```

![Stomp or hurt: falling with feet at 234 last step is a stomp; walking in with feet at 256 is hurt](../../../images/gd-stomp-vs-hurt.svg)

## Step 3: lives, stomps and hurts
<!-- bite: 0e58e448-7a8d-4ce3-babe-114076e48e39 -->

In `main.ts`:

```ts
import { STOMP_BOUNCE, touch } from "./combat.ts";

let lives = 3;

function hurt(): void {
  lives -= 1;
  Object.assign(ada, newPlayer(start.tx, start.ty));   // back to the start (lesson 15 adds game over)
}

// in update():
const prevBottom = ada.y + ada.h;                       // BEFORE Ada moves
updatePlayer(ada, input, level, dt);
for (const g of goats) {
  updateGoat(g, ada, level, dt);
  const hit = touch(ada, prevBottom, g);
  if (hit === "stomp") { g.alive = false; ada.vy = -STOMP_BOUNCE; }
  else if (hit === "hurt") hurt();
}
if (ada.y > level.height * TILE) hurt();               // a fall costs a life too
```

## Step 3: what you should see
<!-- bite: 9d776f3d-dde1-4e37-a7d9-c5cbc93dac1c -->

Add `Lives ${lives}` to the HUD line.

**Done when** the goat charges when Ada comes near on its roof, stops at the gap rather than jumping in, gives up when she runs far off, disappears with a bounce when she lands on it, and costs a life when she walks into it.

## Step 4: test it
<!-- bite: 9544af8d-282f-4e54-83fe-7bfbf9a67e85 -->

Copy the lab's test to `src/enemy.test.ts` (it replaces the last one).

**Done when** the four tests pass: patrol to chase at 150 but not 200; chase kept at 200 and dropped at 250; no chase when Ada is 96 px higher; and stomp, hurt, hurt and none for the four touches.

## Your project so far
<!-- bite: 015cfaa2-0ef4-4c2a-bf01-99cdb9e80771 -->

```text
src/
├── main.ts       lives; stomp or hurt each step; falls cost a life
├── enemy.ts      patrol and chase, with hysteresis
├── combat.ts     touch: none, stomp or hurt
├── anim.ts, camera.ts, player.ts, collide.ts, level.ts, input.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: e40e69d4-e054-4fef-a528-9a897b408812 -->

1. **Saving `prevBottom` after `updatePlayer`.** Then it's her new position, and every touch looks like a walk-in.
2. **Checking touches before the goat moves.** Use positions after both have moved this step, so what's checked is what's drawn.
3. **Forgetting `alive`.** A stomped goat that's only hidden still hurts.

## Check your understanding
<!-- bite: ccfe50e0-1f61-47bb-a34b-bdf0512e0ed8 -->

1. <!-- q: mcq id="2e3f4a5c" -->
   A patrolling goat starts chasing within 160 px and gives up past 240 px. Ada is 170 px away on its level. What state is it in after `think`?

   - [x] patrol
   - [ ] chase

   <details><summary>Answer</summary>

   170 > 160, so the start rule doesn't fire: still patrol.

   </details>

2. <!-- q: exact id="6a7b8c9e" answer="304" -->
   A goat's top is at y = 300, and `STOMP_SLACK` is 4. Ada is falling and overlaps it. What is the largest `prevBottom` (her feet last step) that still counts as a stomp?

   <details><summary>Answer</summary>

   `prevBottom <= goat.y + STOMP_SLACK`, so 300 + 4 = 304.

   </details>

3. <!-- q: exact id="0c1d2e3b" answer="44.4" tolerance="0.1" -->
   After a stomp Ada's `vy` is −400 px/s, and gravity is 1800 px/s². By the formula v² ÷ 2g, how high does the bounce lift her, in pixels?

   <details><summary>Answer</summary>

   400² ÷ (2 × 1800) = 160000 ÷ 3600 = 44.4 px, a little over a tile.

   </details>

## Before moving on
<!-- bite: 094ea3c1-dd7a-4d3c-baf2-f62524b35e78 -->

You're done when goats chase, stomps and hurts work, and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/14-sound-and-volume/index|Sound and Volume]]. All of this happens in silence.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/13-goats-2/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py goats-2/typescript` runs the tests and checks this page still shows the same `enemy.ts` and `combat.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 5a40a822-5eac-472d-83ae-82c098eb85be -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Lesson 13 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
