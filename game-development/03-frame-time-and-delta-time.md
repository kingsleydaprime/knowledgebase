---
id: 0d30d784-ae7e-4e67-98b2-70eb3e1cd827
---

# Frame Time and Delta Time

The loop redraws the world many times a second. But how many? It differs on every computer, and that breaks any game that ignores it.

## Before you start
<!-- bite: 51a51ff8-86e9-403d-a138-6166f71a8585 -->

You've read [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]: you know every game repeats read input, update, draw.

After this lesson you will be able to:

- explain why moving "3 pixels per frame" makes a game run at different speeds on different screens;
- move things in units per second using delta time;
- work out how far something moves in one frame at any frame rate.

## What delta time is
<!-- bite: 75cb41c3-f414-4cfc-9c65-b90f7444b13c -->

**Delta time**, written `dt`, is how much time passed since the last frame, in seconds. "Delta" is the Greek letter Δ that scientists use for "change in", so delta time is "the change in time".

At 60 frames a second each frame is about 1/60 s, so `dt` ≈ 0.0167. At 144 frames a second it's about 0.0069. When the computer is busy, one frame might take 0.1 s. A game that multiplies every speed by `dt` moves the same distance per **second**, however many frames that second holds.

## Think of it like this
<!-- bite: 3d391190-2a53-4f11-8645-1e91fa8f87c7 -->

Two people walk to the same shop. One takes small quick steps, the other takes big slow ones. If you told both "take 100 steps", they'd end up in different places. If you told both "walk at 5 km/h for 10 minutes", they'd arrive together.

"Move 3 pixels every frame" is "take 100 steps": the faster computer takes more steps. "Move 220 pixels per second" is "walk at 5 km/h". Where the picture stops working: a person's steps are smooth, but a game only moves in jumps from one frame to the next, and when one frame is very long, the jump is very big. That's the next lesson's problem.

## Terms used in this lesson
<!-- bite: 690026b3-1d2b-4ade-91ed-77fb04403ce1 -->

1. **Frame**: A frame is one picture the game draws. The loop draws one frame per time round.
2. **Frame rate**: The frame rate is how many frames are drawn each second, written fps (frames per second) or Hz (hertz, "per second"). Most screens refresh at 60 Hz; gaming monitors at 120, 144 or 240 Hz.
3. **Frame time**: The frame time is how long one frame took, the frame rate turned upside down: 60 fps means 1/60 s = 16.67 ms per frame.
4. **Delta time (`dt`)**: Delta time is the frame time in seconds, handed to the update step so it can scale every movement.

## 1. Why this exists
<!-- bite: 04362493-5dbb-4508-9f4b-6ad8aa37e291 -->

Suppose Ada moves 3 pixels to the right every frame. On a 60 Hz laptop that's 3 × 60 = 180 pixels a second. On a 144 Hz monitor it's 3 × 144 = 432 pixels a second: the same game is 2.4 times faster. Old games did exactly this, which is why some old PC games are unplayably fast on modern machines.

## 1. Why this exists: speed per second
<!-- bite: 899e0e7f-7ec1-4bd8-875a-1c708e0ff00d -->

The fix is to describe movement as a **speed** (pixels per second) and multiply by how long the frame was:

```ts
x += speed * dt;      // pixels per second × seconds = pixels
```

![After one second, moving 3 px per frame covers 180 px at 60 Hz and 432 px at 144 Hz, while 220 times dt covers 220 px at both](images/gd-frame-rate-movement.svg)

Read the units in that line: pixels per second times seconds gives pixels. If the units of a movement line don't come out right, the line is wrong.

## 2. Worked examples
<!-- bite: 8ca47f83-4ad0-41e6-8824-1fed7674a558 -->

**Example 1: one frame at 60 Hz.** Ada's speed is 220 px/s.

- Formula: distance = speed × `dt`.
- Knowns: speed = 220 px/s, `dt` = 1/60 s. Unknown: distance = ?
- Put in the values: 220 × 1/60 = **3.667 px** this frame. Sixty of those make 220 px.

**Example 2: one frame at 144 Hz.** Same speed, a faster screen.

- Knowns: speed = 220 px/s, `dt` = 1/144 s. Unknown: distance = ?
- 220 × 1/144 = **1.528 px** this frame. Smaller steps, but 144 of them, so still 220 px in a second.

## 2. Worked examples: a slow frame, and choosing a speed
<!-- bite: 1c613b71-cf54-4522-809c-f6250cad6ded -->

**Example 3: one slow frame.** The computer stalls and one frame takes 100 ms.

- Knowns: speed = 220 px/s, `dt` = 0.1 s. Unknown: distance = ?
- 220 × 0.1 = **22 px** in a single frame. Ada is still where she should be after the stall, but she got there in one big jump. A wall thinner than 22 px could be skipped right over.

**Example 4: which speed for a given distance?** You want a goat to cross a 160 px rooftop in 2 seconds.

- Formula: distance = speed × time, so speed = distance ÷ time.
- Knowns: distance = 160 px, time = 2 s. Unknown: speed = ?
- speed = 160 ÷ 2 = **80 px/s**, whatever the frame rate.

## 3. Where delta time comes from
<!-- bite: f3cf5c70-ae90-48af-87ac-ed73bfad48ae -->

The loop measures it: read the clock at the start of each frame, subtract the previous reading.

```ts
let last = clockInSeconds();
while (running) {
  const now = clockInSeconds();
  const dt = now - last;     // how long the last frame took
  last = now;
  update(dt);
  draw();
}
```

Every tool gives you this clock in its own way: the browser hands a time to `requestAnimationFrame`, Pygame's `Clock.tick()` returns milliseconds, raylib has `GetFrameTime()`, Godot passes `delta` to `_process`, Unity has `Time.deltaTime`, Unreal passes `DeltaTime` to `Tick`. Same idea, six names.

## Common pitfalls
<!-- bite: f804bfa9-76b2-4ef5-a1ec-8ef905badbf5 -->

1. **Forgetting `dt` on one line.** One speed without `dt` and that one thing runs faster on fast screens. Check the units of every movement line.
2. **Using `dt` in milliseconds with speeds in seconds.** Many clocks give milliseconds. 220 × 16.67 = 3667 px per frame: Ada leaves the screen in one frame. Convert once, where you read the clock.
3. **Thinking `dt` fixes everything.** It fixes speed. It doesn't stop a long frame from making a big jump, and it doesn't make physics give the same result on every computer. The next lesson does that.

## Check your understanding
<!-- bite: 6b3868ee-4094-474b-a82a-20bbee6d93e4 -->

1. <!-- q: exact id="0b1c2d3e" answer="432" -->
   A game moves a character 3 px every frame with no delta time. How many pixels does it move in one second on a 144 Hz monitor?

   <details><summary>Answer</summary>

   432 px: 3 px per frame × 144 frames.

   </details>

2. <!-- q: exact id="4f5a6b7c" answer="2.5" -->
   A ball moves at 150 px/s. The game runs at 60 frames a second. How many pixels does it move in one frame?

   <details><summary>Answer</summary>

   distance = speed × `dt` = 150 × 1/60 = 2.5 px.

   </details>

3. <!-- q: exact id="8d9e0f1a" answer="45" -->
   A car moves at 300 px/s. One frame takes 150 ms because the computer stalled. How many pixels does the car move in that frame?

   <details><summary>Answer</summary>

   `dt` = 150 ms = 0.15 s. distance = 300 × 0.15 = 45 px, all in one jump.

   </details>

4. <!-- q: mcq id="2b3c4d5e" -->
   Which line moves the same distance per second at any frame rate? (`dt` is in seconds.)

   - [ ] `x += 4`
   - [x] `x += 240 * dt`
   - [ ] `x += 240 / dt`
   - [ ] `x += dt`

   <details><summary>Answer</summary>

   `x += 240 * dt`: pixels per second times seconds gives pixels. `x += dt` also scales with time, but at 1 px/s.

   </details>

5. <!-- q: open id="6f7a8b9c" -->
   A player complains the game runs faster when they turn off V-sync and the frame rate goes from 60 to 200. What's the most likely bug, and how do you fix it?

   <details><summary>Answer</summary>

   Some movement is written per frame (`x += 3`) instead of per second. With 200 frames a second that line runs 200 times instead of 60. Fix it by giving the movement a speed in units per second and multiplying by `dt`.

   </details>

## Check your understanding: worked problems
<!-- bite: 83850dc7-ca64-4e6b-8d88-5f6abd57c49d -->

1. <!-- q: exact id="0a1b2c3e" answer="1.25" -->
   A lift must rise 250 px in 2 s. At 100 frames a second, how many pixels does it rise per frame?

   <details><summary>Answer</summary>

   speed = 250 ÷ 2 = 125 px/s. Per frame: 125 × 1/100 = 1.25 px.

   </details>

2. <!-- q: exact id="4d5e6f7b" answer="90" -->
   A goat must cross a 270 px roof in 3 s. What speed, in px/s, do you give it?

   <details><summary>Answer</summary>

   speed = distance ÷ time = 270 ÷ 3 = 90 px/s.

   </details>

## Before moving on
<!-- bite: b3c8e11c-82fb-4d07-ae76-f9cbd29d3690 -->

You can explain why "per frame" movement changes speed with the frame rate, and you can work out a per-frame distance from a speed and a `dt`.

**Next:** [[game-development/04-the-fixed-timestep|The Fixed Timestep]]. Delta time keeps speeds right, but example 3's 22 px jump is still there, and physics with a different `dt` every frame gives different answers on every computer.

## Do it in your tool
<!-- bite: 43f06c83-3bbd-47ec-9948-c3be3fb97770 -->

- [[game-development/libraries/canvas-threejs/02-the-game-loop-1|Canvas and Three.js: The Game Loop 1]]

## Related
<!-- bite: de262012-6c88-4b01-bb69-2fdf3b52131a -->

- [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]: the loop this lesson measures.

## About this lesson
<!-- bite: 0086d2b2-b8f9-42fe-9791-9ce038f1d002 -->

- **Level:** beginner. Core lesson 3 of [[game-development/index|Game Development]].
- **Checked:** every number here is asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
