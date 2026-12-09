---
id: f172b402-4626-4926-b760-2937c3b2bd4f
---

# Game Feel

Ada's jump is honest, and it feels unfair: players press a moment early or late, and an honest game ignores them.

## Before you start
<!-- bite: f225c61d-9f84-4276-b172-8c9bfd691dbe -->

You've done [[game-development/09-collision-response|Collision Response]] (on the ground) and [[game-development/05-input-and-actions|Input and Actions]] (pressed and released).

After this lesson you will be able to:

- add coyote time, so a jump just after leaving a ledge still works;
- add a jump buffer, so a jump pressed just before landing still happens;
- add a jump cut, so tapping gives a hop and holding gives a full jump;
- count these in steps, and turn steps into milliseconds.

## What game feel is
<!-- bite: c41659f8-485f-441b-b34f-7350711eb914 -->

**Game feel** is how controlling a game feels in your hands: responsive or sluggish, fair or cheap. Players can't name it, but they feel it within seconds. Much of it comes from small, invisible rules that quietly forgive the player, because human timing is less exact than a game running at 60 steps a second.

Three of those rules make nearly every good platformer jump feel right.

## Think of it like this
<!-- bite: 45303a36-00dd-43eb-82fc-7eeffeac3685 -->

A danfo conductor sees you running for the bus as it pulls off, and holds the door for a second. Technically the bus had left; the conductor let you on anyway. Nobody calls that cheating; it feels kind. Coyote time is the conductor holding the door. Where the picture stops working: a conductor decides each time, but a game's grace is the same few steps for everyone, every time, so players can learn to rely on it.

## Terms used in this lesson
<!-- bite: f2af0973-40fc-46cc-a85b-1d4d59f12b82 -->

1. **Coyote time**: Coyote time is a short grace period after walking off a ledge during which a jump still works. It's named after the cartoon coyote who runs off a cliff and only falls when he looks down.
2. **Jump buffer**: A jump buffer remembers a jump press for a few steps, so a press just before landing jumps the moment the feet touch.
3. **Jump cut**: A jump cut cuts the upward speed when jump is released early, so the length of the press sets the height.
4. **Grace period**: A grace period is any short window in which the game accepts an input that's slightly early or late.

## 1. Coyote time
<!-- bite: 4cccdc5b-747f-43ff-aa50-e6b1caf6da66 -->

Without it: Ada runs off a ledge, the player presses jump one step later, and she's in the air, so nothing happens. To the player it looks like the game ate their jump.

With it: every step on the ground sets a counter to 6. Every step in the air counts it down by one. Jumping is allowed while the counter is above 0.

![Coyote time: a jump pressed 1 to 6 steps after the last step on the ledge still works; from step 7 on she falls](images/gd-coyote.svg)

Six steps is 6 × 1/60 = **0.1 s**, too short to notice as "floating", long enough to forgive late presses. Because the game steps at a fixed rate, counting steps is exact; counting seconds would leave rounding errors at the edges.

## 2. The jump buffer
<!-- bite: 09d457b3-3dc6-4e32-9ba4-10edd4de2be4 -->

The opposite mistake: the player presses jump a few steps **before** landing. Without a buffer the press arrives while she's in the air and is thrown away, and she lands and stands still.

With a buffer: a press sets a second counter to 6. Each step, if both counters are above 0 (a remembered press **and** recently on the ground), she jumps and both counters reset. Otherwise the buffer counts down.

```ts
if (input.wasPressed("jump")) buffer = 6;
if (buffer > 0 && coyote > 0) { vy = -JUMP_SPEED; buffer = 0; coyote = 0; }
// … move …
coyote = onGround ? 6 : Math.max(0, coyote - 1);
buffer = Math.max(0, buffer - 1);
```

One rule now covers both cases: "a press and the ground, within a few steps of each other, make a jump".

## 3. The jump cut
<!-- bite: cdfaf115-cc61-4b88-a804-85a4cd1f1fd2 -->

Holding jump and tapping it should feel different: a tap is a hop over a small gap, a hold clears a wall. When jump is **released** while Ada is still going up, her upward speed is halved.

![Holding jump reaches 101.7 px; letting go after 5 steps halves the upward speed and the hop peaks at 57.6 px](images/gd-jump-cut.svg)

## 3. The jump cut, worked
<!-- bite: 97df8a83-b155-475c-ace4-fca6ea12f684 -->

Worked:

1. Holding the whole time, she peaks at **101.7 px** after 20 steps ([[game-development/06-movement-and-gravity|Movement and Gravity]]).
2. Releasing after 5 steps: by then `vy` = −620 + 5 × 30 = −470. Released, it becomes −470 × 0.5 = −235. She keeps rising, slower, and peaks at **57.6 px** at step 12.

Between those two, the player sets the height with their thumb.

## 4. Worked examples: steps and milliseconds
<!-- bite: 39f0eae7-6b0d-40be-917e-70e80f55d636 -->

**Example 1.** A game steps at 1/60 s and has 6 steps of coyote time. In milliseconds: 6 × 16.67 = **100 ms**.

**Example 2.** A designer wants 80 ms of jump buffer at 60 steps a second. 80 ÷ 16.67 = 4.8, so **5 steps** (83 ms) is the nearest.

**Example 3.** A game running its physics at 120 steps a second wants the same 100 ms of coyote time. Each step is 8.33 ms, so 100 ÷ 8.33 = **12 steps**. Change the step rate and the counts must change too; that's the price of counting steps.

**Example 4.** With the jump cut at 0.5, a release when `vy` = −400 leaves `vy` = **−200**: still rising, but at half speed.

## Common pitfalls
<!-- bite: 3a87de0e-3387-4597-9ea9-741c488cdf1c -->

1. **Too much grace.** 0.3 s of coyote time lets players visibly run on air. Keep these windows around 0.1 s and test.
2. **Forgetting to reset the counters on a jump.** Without `coyote = 0`, a double press inside the window jumps twice.
3. **Cutting a falling jump.** Only cut while going up (`vy < 0`); cutting a fall would slow it, which feels like floating.
4. **Writing the windows in seconds and comparing floats.** At the edges, 0.1 − 6 × (1/60) isn't exactly 0. Count steps.

## Check your understanding
<!-- bite: 4de43562-7cee-4a60-a038-b6c5a31a2809 -->

1. <!-- q: mcq id="a2b3c4d6" -->
   A player walks off a ledge and presses jump 3 steps later. Which rule makes the jump still work?

   - [x] coyote time
   - [ ] the jump buffer
   - [ ] the jump cut

   <details><summary>Answer</summary>

   Coyote time: a short window after leaving the ground in which jumping is still allowed.

   </details>

2. <!-- q: mcq id="e6f7a8b0" -->
   A player presses jump 3 steps before landing. Which rule makes her jump as she lands?

   - [ ] coyote time
   - [x] the jump buffer
   - [ ] the jump cut

   <details><summary>Answer</summary>

   The jump buffer remembers the press for a few steps, so it's still there when the feet touch.

   </details>

3. <!-- q: exact id="c0d1e2f4" answer="−300" accept="-300" -->
   The jump cut is 0.5. Ada is rising with `vy` = −600 when the player lets go of jump. What is `vy` now?

   <details><summary>Answer</summary>

   −600 × 0.5 = −300: still rising, at half speed.

   </details>

4. <!-- q: open id="a4b5c6d8" -->
   Why do these windows count steps rather than seconds?

   <details><summary>Answer</summary>

   With a fixed step, a count is exact: 6 steps is always 6 steps. Subtracting 1/60 from 0.1 six times doesn't land exactly on 0 in floating point, so the last step of the window might or might not count. Counting steps removes that doubt.

   </details>

## Check your understanding: worked problems
<!-- bite: 8de0cd92-42ee-43d9-88b6-82c8c9203b80 -->

1. <!-- q: exact id="e8f9a0b3" answer="133" tolerance="1" -->
   A game steps at 1/60 s and gives 8 steps of coyote time. How many milliseconds is that? Round to the nearest millisecond.

   <details><summary>Answer</summary>

   8 × 16.67 = 133 ms.

   </details>

2. <!-- q: exact id="c2d3e4f7" answer="6" -->
   A designer wants 120 ms of jump buffer with physics at 50 steps a second. How many steps?

   <details><summary>Answer</summary>

   Each step is 20 ms. 120 ÷ 20 = 6 steps.

   </details>

3. <!-- q: exact id="a6b7c8d1" answer="−275" accept="-275" -->
   Jump speed is 700 px/s and gravity adds 30 px/s each step. The player releases jump after 5 steps, and the cut is 0.5. What is `vy` just after the cut?

   <details><summary>Answer</summary>

   After 5 steps: −700 + 5 × 30 = −550. Cut: −550 × 0.5 = −275.

   </details>

## Before moving on
<!-- bite: a73d7fe3-1419-43a8-902b-9db3e583ebf8 -->

You can say which of the three rules fixes which complaint, and convert between steps and milliseconds.

**Next:** [[game-development/11-cameras|Cameras]]. The level is 1280 px wide and the screen 640. Ada needs a camera that follows her without making the player seasick.

## Do it in your tool
<!-- bite: ba645baa-ad7d-4911-929b-08b7be339319 -->

- [[game-development/libraries/canvas-threejs/09-jumping-that-feels-good/index|Canvas and Three.js: Jumping That Feels Good]]

## Related
<!-- bite: 6c1313e5-e615-497c-8a17-5b7adbf00106 -->

- *Game Feel* by Steve Swink, the book that named the idea.

## About this lesson
<!-- bite: 03f3c7ae-62b0-4f48-b7c9-fc7f63f0cf17 -->

- **Level:** intermediate. Core lesson 10 of [[game-development/index|Game Development]].
- **Checked:** the coyote window (steps 1 to 6 jump, 7 on fall), the 101.7 and 57.6 px peaks and the quiz numbers are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
