---
id: cb2d5d97-79bf-4e98-a001-7359d773f28d
---

# The Shopping List and the Clock

Ada can walk, the goat can chase, but nothing is at stake. What turns this into a game you can win or lose?

## Before you start
<!-- bite: 3cfa01c5-7fd9-43e0-abc1-90c4c8640376 -->

You've done [[game-development/libraries/canvas-threejs/27-goats-that-find-their-way/index|Goats That Find Their Way]] and read [[game-development/28-game-ai-2-behaviour-trees-and-utility|Game AI 2: Behaviour Trees and Utility]]. Rooftop Runner's [[game-development/libraries/canvas-threejs/15-screens-menus-and-the-hud/index|Screens, Menus and the HUD]] did the same job in 2D.

After this lesson you will be able to:

- run one round of Market Maze with `round.ts`: the list, the clock, bumps, winning and losing;
- give the goat a behaviour tree: run home, chase, or wander;
- show the time and the list on screen.

## What round.ts is
<!-- bite: 29fe26f8-7b45-4c98-93df-36ebc5c9618e -->

`round.ts` holds the rules, apart from any drawing. A **round** starts with 120 seconds and five things to buy. The clock runs down while Ada shops. Each item counts once, and only if it's on the list. A goat bump costs 10 seconds, and if the clock reaches 0 the round is lost. The exit wins only when all five are in the bag, and after that the clock stops.

The same file has the goat's **behaviour tree**, `goatChoice`: if it bumped Ada less than 3 seconds ago, run home; else if she's within 10 m, chase; else wander. The first branch that applies wins.

## Where we stopped
<!-- bite: 2f4fa665-4622-4866-90fd-1b5d7f7aa8bc -->

The goat finds its way to Ada, but touching her does nothing, and the items are just coloured balls.

## Step 1: the module
<!-- bite: a8ff4239-30da-4923-88d9-66f7809f491a -->

Make `src/round.ts`:

```ts
// One round of Market Maze: the list, the clock, goat bumps, winning and losing,
// and the goat's three-branch behaviour tree.
export const ROUND_SECONDS = 120;
export const HIT_PENALTY = 10;     // seconds lost when a goat bumps Ada
export const RUN_HOME_FOR = 3;     // seconds a goat runs home after a bump
export const NOTICE = 10;          // m: a goat chases Ada inside this distance

export type Round = {
  timeLeft: number;
  needed: Set<string>;
  got: Set<string>;
  state: "shopping" | "won" | "lost";
};

export const newRound = (items: string[]): Round => ({ timeLeft: ROUND_SECONDS, needed: new Set(items), got: new Set(), state: "shopping" });

function loseTime(r: Round, seconds: number): void {
  r.timeLeft = Math.max(0, r.timeLeft - seconds);
  if (r.timeLeft === 0) r.state = "lost";
}

export function tick(r: Round, dt: number): void {
  if (r.state === "shopping") loseTime(r, dt);
}

export function goatBump(r: Round): void {
  if (r.state === "shopping") loseTime(r, HIT_PENALTY);
}

// True only the first time an item on the list is picked up.
export function collect(r: Round, code: string): boolean {
  if (r.state !== "shopping" || !r.needed.has(code) || r.got.has(code)) return false;
  r.got.add(code);
  return true;
}

// The exit wins only with everything on the list.
export function reachExit(r: Round): void {
  if (r.state === "shopping" && r.got.size === r.needed.size) r.state = "won";
}

// The goat's behaviour tree: a selector over run home, chase, wander.
export function goatChoice(secondsSinceBump: number, distanceToAda: number): "home" | "chase" | "wander" {
  if (secondsSinceBump < RUN_HOME_FOR) return "home";
  if (distanceToAda <= NOTICE) return "chase";
  return "wander";
}
```

## Seeing the goat's tree
<!-- bite: 709bd5aa-118f-4d1c-bc05-59892d66b991 -->

![A goat's behaviour tree: a selector tries run home (if just hit), then chase Ada (if within 10 m), then wander](../../../images/gd3-behaviour-tree.svg)

A **selector** tries its children in order and stops at the first that runs. Put "chase" above "run home" and a goat that has just bumped Ada would bump her again at once.

## Step 2: wire the rules into the step
<!-- bite: 6077e52a-1d12-45d9-a6e5-e1942c1c3463 -->

```ts
import { collect, goatBump, goatChoice, newRound, reachExit, tick } from "./round.ts";

const round = newRound(market.items.map((i) => i.code));
let sinceBump = 99;                                            // seconds since the goat last bumped Ada

// in the step:
tick(round, dt);
for (const ball of itemBalls) {                               // itemBalls: { code, mesh } from lesson 21
  const near = Math.hypot(ball.mesh.position.x - ada.position.x, ball.mesh.position.z - ada.position.z) < 0.8;   // along the floor
  if (ball.mesh.visible && near && collect(round, ball.code)) ball.mesh.visible = false;
}
const adaCell = worldToCell(ada.position.x, ada.position.z);
if (adaCell.col === market.exit.col && adaCell.row === market.exit.row) reachExit(round);

sinceBump += dt;
const gap = Math.hypot(goat.mesh.position.x - ada.position.x, goat.mesh.position.z - ada.position.z);
if (gap < 0.8 && sinceBump >= 3) { goatBump(round); sinceBump = 0; }
const choice = goatChoice(sinceBump, gap);
const goal = choice === "home" ? market.goats[0] : choice === "chase" ? adaCell : wanderGoal();
stepGoat(dt, goal);
```

`wanderGoal()` returns a random walkway cell, kept until the goat gets there. Stop moving Ada and the goat once `round.state` isn't `"shopping"`.

## Step 3: the HUD
<!-- bite: 093168fa-a2eb-4932-a766-08753a7cc34f -->

Add `<div id="hud"></div>` over the canvas in `index.html`, styled `position: absolute; top: 12px; left: 12px`. At the end of `frame`:

```ts
hud.textContent = round.state === "won" ? "You made it! 🎉"
  : round.state === "lost" ? "The market closed."
  : `${Math.ceil(round.timeLeft)} s · ${[...round.needed].map((c) => (round.got.has(c) ? "✓" : "") + ITEM_NAMES[c]).join(", ")}`;
```

**Done when** the clock counts down from 120, items vanish and get a ✓ when Ada walks over them, a goat bump takes 10 s and sends the goat home for 3 s, the exit only works with all five, and the round can be lost.

## Your project so far
<!-- bite: a707a9e9-4696-4243-8dd7-6167cb0aaacb -->

```text
src/
├── main.ts       the round: tick, collect, exit, bumps; goatChoice picks the goat's goal; HUD
├── round.ts      newRound, tick, goatBump, collect, reachExit, goatChoice
├── astar.ts, collide3d.ts, controller.ts, followcam.ts, light.ts, market.ts, market.txt, space.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 1541d846-6ee1-49f7-a8b4-584dfd305c34 -->

1. **No cooldown on bumps.** The goat touches Ada for many steps in a row, and each step costs 10 s: the round is lost in a fifth of a second.
2. **The clock in `frame`.** Time must come off in the fixed step, or a faster screen ends the round sooner.
3. **Rules in `main.ts`.** Keep them in `round.ts`, where a test can check them without a browser.

## Check your understanding
<!-- bite: f3735576-0154-4eee-8994-980075abbec4 -->

1. <!-- q: exact id="e9d72582" answer="49.5" tolerance="0.001" -->
   A round starts at 120 s. Ada shops for 50.5 s and is bumped twice, 10 s each. How many seconds are left?

   <details><summary>Answer</summary>

   120 − 50.5 − 2 × 10 = 49.5.

   </details>

2. <!-- q: mcq id="3cee629c" -->
   The goat bumped Ada 4 s ago and is 12 m from her. Running home lasts 3 s and the goat notices Ada within 10 m. What does `goatChoice` return?

   - [ ] home
   - [ ] chase
   - [x] wander
   - [ ] nothing

   <details><summary>Answer</summary>

   4 s is not under 3, so not home. 12 m is more than 10, so not chase. Wander is what's left.

   </details>

3. <!-- q: exact id="f9561a5a" answer="2" -->
   The list is tomatoes, yam, onions, rice and fish. Ada walks over tomatoes, tomatoes again, then garri (not on the list), then yam. How many items has she got?

   <details><summary>Answer</summary>

   Tomatoes count once, garri isn't on the list, and yam counts: 2.

   </details>

## Before moving on
<!-- bite: 7f5e56aa-877f-4a7f-a825-9a3f4cdee2b1 -->

You're done when you can play a round to a win and to a loss, and the lab's five tests pass.

**Next:** [[game-development/libraries/canvas-threejs/29-the-3d-frame-budget|The 3D Frame Budget]]. The game works. Is it fast enough on a cheap phone?

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/28-the-shopping-list-and-the-clock/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py the-shopping-list-and-the-clock/typescript` runs the tests and checks this page still shows the same `round.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: da149a73-0711-40ae-8c70-12f12a6b70f3 -->

- **Not run yet:** the lab and the browser steps haven't been run, so the outputs here are what they should print. Listed in labs/README.md.
- **Level:** intermediate. Lesson 28 of 30, on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
