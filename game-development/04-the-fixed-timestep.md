---
id: 500de36a-0f8d-4ada-9b75-fd7db27cf7dd
---

# The Fixed Timestep

**A fixed timestep means the world always moves forward in steps of exactly the same length, usually 1/60 s, however fast or slow the screen draws.**

## Before you start
<!-- bite: 675944d2-4815-41f7-8b82-82b5c4bc14eb -->

You've done [[game-development/03-frame-time-and-delta-time|Frame Time and Delta Time]]: you can turn a speed and a `dt` into a distance.

After this lesson you will be able to:

- show with numbers why a varying `dt` makes physics give different answers;
- run the world in fixed steps with an accumulator, and say how many steps a frame runs;
- stop a long stall from freezing the game (the "spiral of death");
- smooth the picture between steps with interpolation.

## What a fixed timestep is
<!-- bite: 0fe9ab49-4392-4984-8496-67af2911a959 -->

Delta time keeps speeds right. So why not pass each frame's `dt` to the physics? Because a jump would land differently on every computer. Drawing and simulating come apart: the screen draws when it can; the world steps on its own steady clock.

## Think of it like this
<!-- bite: d8822ef2-a3e5-4798-ae0d-19a5030db421 -->

Think of a bus that leaves the park every 10 minutes exactly. Passengers arrive whenever they like. Sometimes nobody is waiting when a bus is due; sometimes so many have piled up that three buses leave one after the other. The buses never change their timetable to suit the passengers.

The frames are the passengers, arriving at uneven times. The simulation steps are the buses, always 1/60 s apart. Where the picture stops working: a real park can't send three buses at once, but a game can run three steps in a row inside one frame, and it does.

## Terms used in this lesson
<!-- bite: ad9cad43-3ead-45e7-b4c1-e2f3053bd0e9 -->

1. **Step**: A step is one update of the world by a fixed amount of time, here `DT` = 1/60 s.
2. **Accumulator**: The accumulator is a running total of real time that hasn't been simulated yet. Each frame adds its frame time; each step takes away `DT`.
3. **Deterministic**: A simulation is deterministic when the same inputs always give exactly the same result. Replays, online multiplayer and reproducing a bug all depend on it.
4. **Interpolation**: Interpolation is drawing things part of the way between where they were at the last step and where they are now, so motion looks smooth.

## 1. Why a varying dt is a problem
<!-- bite: 055ff727-c8b7-4213-909c-f5299d8c552a -->

Drop a ball from rest under gravity of 1800 px/s² for half a second. The exact answer from physics is ½ × 1800 × 0.5² = 225 px. A game works it out in small steps: each step, add gravity to the speed, then add the speed to the position.

- Stepping at 1/60 s (30 steps): the ball falls **232.5 px**.
- Stepping at 1/30 s (15 steps): the ball falls **240 px**.

![A ball dropped for 0.5 s: exact physics says 225 px, steps of 1/60 s give 232.5 px, steps of 1/30 s give 240 px](images/gd-fall-steps.svg)

## 1. Why a varying dt is a problem: the answers disagree
<!-- bite: a034dcc4-710a-4e3c-aec0-1e0465840962 -->

Neither is exactly 225, and that's fine for a game. The problem is that they disagree with **each other**. If the step is whatever the last frame took, a fast computer and a slow one give different falls, different jump heights, and different replays. With a fixed step, every computer computes 232.5 px, every time.

## 2. The accumulator
<!-- bite: 4119c43c-a086-4dcd-8754-54d3839be1f9 -->

Each frame adds its frame time to the accumulator. Then, while there's at least one step's worth of time saved up, run a step and take `DT` away:

```ts
acc += frameTime;
while (acc >= DT) {
  step(DT);          // always exactly 1/60 s
  acc -= DT;
}
draw();
```

## 2. The accumulator, frame by frame
<!-- bite: 25182ce8-ea1b-4d9d-bafe-a9ad85a27c2a -->

Watch it over four frames of 10, 10, 10 and 50 ms:

![The accumulator over frames of 10, 10, 10 and 50 ms: it holds 10, 20, 13.33 and 63.33 ms, runs 0, 1, 0 and 3 steps, and keeps 10, 3.33, 13.33 and 13.33 ms](images/gd-accumulator.svg)

1. Frame 1: the accumulator holds 10 ms, less than 16.67. **No step** this frame; 10 ms waits.
2. Frame 2: 10 + 10 = 20 ms. **One step**, leaving 20 − 16.67 = 3.33 ms.
3. Frame 3: 3.33 + 10 = 13.33 ms. **No step.**
4. Frame 4: 13.33 + 50 = 63.33 ms. **Three steps** (50 ms of steps), leaving 13.33 ms.

Over the four frames, 80 ms of real time passed and 4 steps (66.67 ms) ran. The 13.33 ms left over isn't lost; it's waiting for the next frame.

## 3. The spiral of death
<!-- bite: 05d5c99f-5300-4596-93e7-f7eb26787d62 -->

Suppose one frame takes 2 seconds, because the laptop slept or you stopped at a breakpoint. The accumulator wants 120 steps. If running 120 steps takes longer than a frame, the next frame is even longer, which wants even more steps, and the game never catches up. That's the **spiral of death**.

The cure is one line: never add more than a quarter of a second in one frame.

```ts
acc += Math.min(frameTime, 0.25);
```

Now a 2 s stall runs at most 15 steps (0.25 ÷ 1/60). The world loses 1.75 s and carries on; nobody minds.

## 4. Smoothing with interpolation
<!-- bite: cfe244de-5e9e-4cb0-8529-4e122d9c48e9 -->

After the loop, `acc / DT` says how far we are towards the next step: a number from 0 to 1, called **alpha**. In frame 1 above it was 10 ÷ 16.67 = 0.6.

If Ada was at x = 100 at the last step and is at x = 103.67 now, draw her at 100 + 0.6 × 3.67 = 102.2. On a 144 Hz screen, where frames come more often than steps, this keeps her gliding instead of jumping every few frames. Many 2D games at 60 Hz skip interpolation, because at 60 Hz there is about one step per frame anyway; Rooftop Runner draws positions as they are, and returns alpha in case you want it.

## Common pitfalls
<!-- bite: 01ced09b-53ea-4b17-abc9-984c7e708baa -->

1. **Taking `DT` from the frame.** The whole point is that `step` always gets the same `DT`. Pass the constant, not the frame time.
2. **No clamp.** Without `Math.min(frameTime, 0.25)`, one breakpoint locks the game in the spiral of death.
3. **Reading input once per frame but simulating several steps.** A "pressed this step" flag must be cleared after each step, not each frame, or one press jumps three times. The next lesson handles this.

## Check your understanding
<!-- bite: e821d813-5bad-4283-91be-9a2940257004 -->

1. <!-- q: exact id="a1b2c3d4" answer="2" -->
   `DT` is 1/60 s (16.67 ms) and the accumulator holds 5 ms. The next frame takes 30 ms. How many steps run in that frame?

   <details><summary>Answer</summary>

   5 + 30 = 35 ms. Two steps take 33.33 ms, leaving 1.67 ms, which is less than one step. So 2 steps.

   </details>

2. <!-- q: exact id="e5f6a7b8" answer="1.67" tolerance="0.01" -->
   Same as above: how many milliseconds are left in the accumulator after those steps?

   The accumulator held 5 ms, the frame took 30 ms, and `DT` is 16.67 ms.

   <details><summary>Answer</summary>

   35 − 2 × 16.67 = 1.67 ms (1.666… exactly).

   </details>

3. <!-- q: exact id="c9d0e1f2" answer="15" -->
   A game clamps each frame's time to 0.25 s and steps at 1/60 s. The computer freezes for 3 seconds. At most how many steps run in the next frame?

   <details><summary>Answer</summary>

   The 3 s frame is clamped to 0.25 s, and 0.25 ÷ (1/60) = 15 steps.

   </details>

4. <!-- q: mcq id="a3b4c5d6" -->
   Why do replays and online multiplayer need a fixed timestep?

   - [ ] It makes the game run faster
   - [x] The same inputs then give exactly the same result on every computer
   - [ ] It removes the need for delta time
   - [ ] It stops the screen from tearing

   <details><summary>Answer</summary>

   Determinism. A replay is just the inputs played back; if the steps differ, the replay goes somewhere else.

   </details>

5. <!-- q: open id="e7f8a9b0" -->
   What is the spiral of death, and what single line prevents it?

   <details><summary>Answer</summary>

   After one very long frame, the accumulator demands so many steps that running them takes longer than a frame, so the next frame is longer still, and the game never catches up. Clamping the frame time, `acc += Math.min(frameTime, 0.25)`, caps the catch-up at a quarter of a second.

   </details>

## Check your understanding: worked problems
<!-- bite: 85c1a2f2-a317-43c6-b406-e98c2fbe12ed -->

1. <!-- q: exact id="c1d2e3f4" answer="0.4" tolerance="0.01" -->
   `DT` is 1/50 s (20 ms). After a frame's steps the accumulator holds 8 ms. What is alpha?

   <details><summary>Answer</summary>

   alpha = acc ÷ `DT` = 8 ÷ 20 = 0.4.

   </details>

2. <!-- q: exact id="a5b6c7d8" answer="206" -->
   A box was at x = 200 at the last step and is at x = 210 now. Alpha is 0.6. At what x is it drawn?

   <details><summary>Answer</summary>

   200 + 0.6 × (210 − 200) = 206.

   </details>

3. <!-- q: exact id="e9f0a1b2" answer="3" -->
   `DT` is 1/60 s. The accumulator starts at 0, then three frames of 20 ms each arrive. How many steps run in total over the three frames?

   <details><summary>Answer</summary>

   Frame 1: 20 → 1 step, 3.33 left. Frame 2: 23.33 → 1 step, 6.67 left. Frame 3: 26.67 → 1 step, 10 left. 3 steps.

   </details>

## Before moving on
<!-- bite: a15ff29b-1510-481a-82a4-59648f753f03 -->

You can run frame times through an accumulator by hand and say how many steps each frame runs, and you know why the clamp is there.

**Next:** [[game-development/05-input-and-actions|Input and Actions]]. Now that one frame can run several steps, reading the keyboard needs care: a single press must count once.

## Do it in your tool
<!-- bite: fb055087-4f22-457f-a75e-d19130dffdf8 -->

- [[game-development/libraries/canvas-threejs/04-the-game-loop-2/index|Canvas and Three.js: The Game Loop 2]]

## Related
<!-- bite: 048fb1e1-4135-465e-8604-26c6694b1334 -->

- [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]: the short version of this idea, and Glenn Fiedler's *Fix Your Timestep!*, the article every game programmer reads.
- [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Ordinary differential equations]]: why stepping gives 232.5 instead of 225.
- [[game-development/29-multiplayer-and-networking|Multiplayer and Networking]]: where determinism pays off.

## About this lesson
<!-- bite: 78c8e8b2-4063-46ea-99ec-86ae10b1abd2 -->

- **Level:** beginner → intermediate. Core lesson 4 of [[game-development/index|Game Development]].
- **Checked:** the accumulator trace, the falls of 232.5 and 240 px, and the 15-step clamp are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
