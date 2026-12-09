---
id: cb0585a3-5db8-436f-989d-90b6e561b665
---

# Input and Actions

The browser reports keys whenever they happen, not when our steps run. How do we get held, pressed and released?

## Before you start
<!-- bite: d3489929-a40f-4d9f-bdc6-e590d48bc92f -->

You've done [[game-development/libraries/canvas-threejs/03-the-game-loop-2/index|The Game Loop 2]] and read [[game-development/05-input-and-actions|Input and Actions]], which explains held, pressed and released and why pressed is cleared after every step.

After this lesson you will be able to:

- turn `keydown` and `keyup` events into actions with an `Input` class;
- stop the arrow keys and Space from scrolling the page;
- clear one-off events at the end of each step.

## What the Input class is
<!-- bite: 830c5c9d-526c-4da1-bb69-6b30acff8ded -->

`Input` sits between the browser and the game. The browser calls `keyDown` and `keyUp` with a key's `code` (such as `"Space"` or `"ArrowLeft"`); the game asks `isHeld`, `wasPressed` and `wasReleased` about actions. `event.code` names the physical key, so W, A and D work in the same place on any keyboard layout.

## Where we stopped
<!-- bite: a9f0f6a2-e4ea-4d50-ba75-f4c1965e6098 -->

`update(dt)` moves the box right at a steady speed, called by `advance` in fixed steps.

## Step 1: the class
<!-- bite: 785e0374-6c60-4f37-af50-658da5f3f195 -->

Make `src/input.ts`:

```ts
// Keys become actions. The game asks "is jump held?" or "was jump pressed
// this step?", never "is the space bar down?".

export type Action = "left" | "right" | "jump";

const KEYS: Record<string, Action> = {
  ArrowLeft: "left", KeyA: "left",
  ArrowRight: "right", KeyD: "right",
  ArrowUp: "jump", KeyW: "jump", Space: "jump",
};

export class Input {
  held = new Set<Action>();
  pressed = new Set<Action>();   // went down since the last step
  released = new Set<Action>();  // came up since the last step

  keyDown(code: string): void {
    const action = KEYS[code];
    if (!action || this.held.has(action)) return;  // ignore the keyboard's auto-repeat
    this.held.add(action);
    this.pressed.add(action);
  }

  keyUp(code: string): void {
    const action = KEYS[code];
    if (!action) return;
    this.held.delete(action);
    this.released.add(action);
  }

  isHeld(action: Action): boolean { return this.held.has(action); }
  wasPressed(action: Action): boolean { return this.pressed.has(action); }
  wasReleased(action: Action): boolean { return this.released.has(action); }

  // Call at the end of every simulation step.
  endStep(): void {
    this.pressed.clear();
    this.released.clear();
  }
}
```

The early `return` when the action is already held is what ignores key repeat.

## Step 2: connect the browser
<!-- bite: 1dc807b3-aae2-49ce-9d3e-435a1110cc5d -->

In `main.ts`:

```ts
import { Input } from "./input.ts";

const input = new Input();
addEventListener("keydown", (e) => {
  if (e.code === "Space" || e.code.startsWith("Arrow")) e.preventDefault();   // don't scroll the page
  input.keyDown(e.code);
});
addEventListener("keyup", (e) => input.keyUp(e.code));
addEventListener("blur", () => input.held.clear());                         // window lost focus
```

## Step 2: drive the box with actions
<!-- bite: 2ca820da-5a34-49e1-b3fb-49eeb66ee804 -->

And in `update`, drive the box with actions, then clear the one-off events last:

```ts
function update(dt: number): void {
  const dir = (input.isHeld("right") ? 1 : 0) - (input.isHeld("left") ? 1 : 0);
  x += dir * SPEED * dt;
  if (input.wasPressed("jump")) console.log("jump!");
  input.endStep();
}
```

![The jump key goes down on step 2 and up on step 7: held for five steps, pressed only on step 2, released only on step 7](../../../images/gd-input-edges.svg)

**Done when** the arrow keys and A/D move the box both ways, the page doesn't scroll, and holding Space prints "jump!" **once**, not over and over.

## Step 3: test it
<!-- bite: 759bf975-7727-4b12-8ed5-8d19d9c1f88b -->

Copy the test from the lab into `src/input.test.ts` and run `node --test`. It checks that a press lasts one step, that key repeat isn't a press, that Space, W and up all mean jump, and that a tap inside a frame with no step is still seen.

**Done when** all four tests pass.

## Your project so far
<!-- bite: a6b39354-4476-4902-9751-809df9bd08a5 -->

```text
src/
├── main.ts          key events → Input; update() moves by actions
├── input.ts         keys → actions; held, pressed, released
├── loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 9cd21ab3-0ffd-4114-a088-327ed82f601b -->

1. **`event.key` instead of `event.code`.** `key` is the letter typed, which changes with the layout and with Shift; `code` is the physical key.
2. **Forgetting `preventDefault`.** Space and the arrows scroll the page while you play.
3. **Calling `endStep` in `frame` instead of `update`.** One press then counts in every step of a busy frame.

## Check your understanding
<!-- bite: 6183549d-3f5b-4a85-8b74-986deb9b5dc8 -->

1. <!-- q: mcq id="3e4f5a6c" -->
   Why does `keyDown` return early when the action is already held?

   - [x] to ignore the keyboard's auto-repeat, so holding a key isn't many presses
   - [ ] to save memory
   - [ ] because the browser sends keydown twice
   - [ ] to allow two keys for one action

   <details><summary>Answer</summary>

   Holding a key makes the browser repeat `keydown`. The action is already held, so the repeat must not count as a new press.

   </details>

2. <!-- q: mcq id="7a8b9c0e" -->
   Where should `input.endStep()` be called?

   - [x] at the end of `update`, once per step
   - [ ] at the end of `frame`, once per frame
   - [ ] in the keyup handler

   <details><summary>Answer</summary>

   Once per step, so a press is seen by exactly one step even when a frame runs several.

   </details>

3. <!-- q: gap id="1c2d3e4a" answers="preventDefault" -->
   To stop Space and the arrow keys scrolling the page, the keydown handler calls `e.___()`.

   <details><summary>Answer</summary>

   `e.preventDefault()`.

   </details>

## Before moving on
<!-- bite: eea4b41a-2cbc-4b8a-9499-dfa7ac5b59ff -->

You're done when the box moves both ways, the page stays still, and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/05-running-and-gravity/index|Running and Gravity]]. The box slides at a fixed speed. Ada should speed up, slow down, fall and jump.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/04-input-and-actions/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py input-and-actions/typescript` runs the tests and checks this page still shows the same `input.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: f307cc53-ee31-4732-b44e-1a6fb8572c9d -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 4 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
