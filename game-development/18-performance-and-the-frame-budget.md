---
id: 4e6dc44f-a0fb-485c-ac3a-808ecd208cf6
---

# Performance and the Frame Budget

**The frame budget is the 16.67 ms that everything a frame does (reading input, every step of the world, drawing) must fit in at 60 frames a second.**

## Before you start
<!-- bite: 06748ba0-6073-40e6-9413-3f0b533347a5 -->

You've read [[game-development/01-what-game-development-actually-is|What Game Development Actually Is]] (the 16.67 ms budget) and done [[game-development/11-cameras|Cameras]].

After this lesson you will be able to:

- measure how long each frame takes, and keep the last few seconds of times without slowing the game;
- read the worst frames, not the average;
- skip drawing what the camera can't see (culling), and work out how much that saves;
- avoid making garbage in the loop.

## What the frame budget is
<!-- bite: 84dc895c-df53-4398-ada3-e0fafe050596 -->

It's smooth on your laptop. Is it on a cheap phone? "It feels fine" isn't a measurement. That number is 1000 ÷ 60. A frame that takes 20 ms misses the screen's refresh and the player sees a stutter.

The budget is about the **worst** frames. A game that averages 10 ms but takes 40 ms once a second stutters once a second, and that's what players remember.

## Think of it like this
<!-- bite: 023990d9-3150-45d0-a225-7b479faa0690 -->

A danfo driver has to reach every bus stop on the timetable. Arriving early at nine stops doesn't make up for being twenty minutes late at the tenth: the people at the tenth stop missed their bus. Frames are the stops. Where the picture stops working: a late bus can still arrive; a late frame is simply skipped, and the picture on screen holds for one more refresh.

## Terms used in this lesson
<!-- bite: ae970bcd-3529-4b1d-9b55-971cce5a1e41 -->

1. **Frame budget**: The frame budget is the time one frame may take: 16.67 ms at 60 fps.
2. **Profiling**: Profiling is measuring where a program spends its time, instead of guessing.
3. **Culling**: Culling is skipping work for things that can't be seen, such as tiles off screen.
4. **Ring buffer**: A ring buffer is a fixed-size list where the newest value overwrites the oldest, so it never grows.
5. **Garbage**: Garbage is memory the program allocated and no longer uses. In JavaScript, Python or C#, a garbage collector frees it, and collecting can pause the game for a few milliseconds.

## 1. Measure, then read the worst
<!-- bite: 90e87d43-9feb-4b30-b4a1-1c555b832e24 -->

Read a high-resolution clock at the start and end of the frame's work and record the difference. Keep the last 120 frames (two seconds) in a ring buffer: a fixed array, so recording costs nothing extra.

![Twelve frame times averaging 12.5 ms, with frame 5 at 31.5 ms and frame 8 at 18.2 ms over the 16.67 ms budget](images/gd-frame-times.svg)

Worked: these twelve frame times average **12.5 ms**, comfortably under budget. But two frames, **31.5 ms** and **18.2 ms**, are over it. The average says "fine"; the player sees two stutters. Show the **worst** frame and the **count over budget** on a debug overlay, not the average.

## 2. Is it the CPU or the GPU?
<!-- bite: 9b3993ce-a887-4361-bea6-aa2a3535df08 -->

A frame has two workers: the processor (CPU) runs your code and sends drawing commands; the graphics chip (GPU) draws the pixels. Before speeding anything up, find which one is slow. Simple test: make the window tiny. If the frame gets faster, the GPU was the bottleneck (fewer pixels to fill); if not, it's your code on the CPU. [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games]] goes further.

## 3. Culling: draw only what's on screen
<!-- bite: 992bf44b-6257-49c9-9946-dca0fc277550 -->

The screen shows 640 px, and the level is wider. Drawing every tile every frame wastes time on tiles nobody can see. Work out the first and last visible columns from the camera:

```ts
first = Math.floor(camera.x / 32);
last  = Math.floor((camera.x + 640 - 1) / 32);
```

![With the camera at x = 3000 on a 200-column level, only columns 93 to 113 are drawn: 231 tiles instead of 2200](images/gd-culling.svg)

## 3. Culling: three worked cases
<!-- bite: 8e767e43-00d4-439f-8546-d9e3937b28cb -->

**Worked examples:**

1. **Camera at 0, level 40 columns.** first = 0, last = floor(639 ÷ 32) = 19: **20 columns**.
2. **Camera at 16.** first = 0, last = floor(655 ÷ 32) = 20: **21 columns**, because the screen now shows a sliver of two partial columns.
3. **A 200-column level, camera at 3000.** first = floor(3000 ÷ 32) = 93, last = floor(3639 ÷ 32) = 113: 21 columns × 11 rows = **231 tiles** instead of 200 × 11 = **2200**. Over 9 times less drawing, and it stays 231 however long the level gets.

## 4. No garbage in the loop
<!-- bite: 36b868f5-e419-4648-abd7-34f9b5fa7c39 -->

Making a new object every frame (`{ x, y }` for each tile, a new array of goats) feeds the garbage collector, which every so often pauses to clean up: a sudden 5 to 30 ms frame, exactly the stutter you saw in the chart. In the loop:

1. Reuse objects and arrays instead of making new ones.
2. Keep measurements in a fixed array (the ring buffer).
3. Build strings for the HUD only when the numbers change, or accept a small cost there.

## Common pitfalls
<!-- bite: 2740c269-4077-4165-a098-3adfe1e879f9 -->

1. **Optimising by guessing.** Measure first: the slow part is rarely where you think.
2. **Watching the average.** It hides exactly the frames that stutter.
3. **Measuring in a debug build.** Development builds run slower and differently. Check a release build too.
4. **Optimising too early.** Rooftop Runner's level 1 is 440 tiles; culling it saves almost nothing on a laptop. It matters when levels grow, or on a weak phone.

## Check your understanding
<!-- bite: ac6d540e-ea37-451d-be5f-0e555f597530 -->

1. <!-- q: exact id="a4c5e6f8" answer="8.33" tolerance="0.01" -->
   What is the frame budget, in milliseconds, at 120 frames per second?

   <details><summary>Answer</summary>

   1000 ÷ 120 = 8.33 ms.

   </details>

2. <!-- q: mcq id="b6d7f8a0" -->
   Frame times over the last second average 11 ms, and the worst is 42 ms. What does the player see?

   - [ ] perfectly smooth play
   - [x] smooth play with a visible stutter
   - [ ] a constant low frame rate

   <details><summary>Answer</summary>

   The 42 ms frame misses at least two screen refreshes: a stutter, even though the average is fine.

   </details>

3. <!-- q: open id="c8e9a0b2" -->
   A game stutters every few seconds, and frame times show a single 25 ms frame each time with no extra drawing. What's a likely cause in JavaScript, and the fix?

   <details><summary>Answer</summary>

   Garbage collection: the loop makes new objects every frame, and every few seconds the collector pauses to free them. Reuse objects and arrays in the loop instead of creating new ones.

   </details>

## Check your understanding: worked problems
<!-- bite: 7c3aae29-75f9-4905-8d42-fd479d5cceb8 -->

1. <!-- q: exact id="d0f1b2c4" answer="(31, 51)" accept="31,51|31, 51" -->
   Tiles are 32 px, the screen is 640 px wide, and the camera is at x = 1000 on a long level. Which columns are visible, written (first, last)?

   <details><summary>Answer</summary>

   first = floor(1000 ÷ 32) = 31; last = floor(1639 ÷ 32) = 51. Columns 31 to 51.

   </details>

2. <!-- q: exact id="e2a3c4d6" answer="315" -->
   On screen there are 21 visible columns and the level is 15 rows tall. How many tiles are drawn each frame?

   <details><summary>Answer</summary>

   21 × 15 = 315.

   </details>

3. <!-- q: exact id="f4b5d6e8" answer="3" -->
   These frame times were recorded at 60 fps: 12, 15, 17, 9, 25, 16, 18 ms. How many are over the 16.67 ms budget?

   <details><summary>Answer</summary>

   17, 25 and 18: 3 frames.

   </details>

## Before moving on
<!-- bite: 87da387a-63fa-4fc5-9fe5-eb883bdc775a -->

You can say what to measure, read a frame-time chart by its worst frames, and work out the visible columns for any camera position.

**Next:** [[game-development/19-shipping-a-game|Shipping a Game]]. Measured and smooth: time to put it where people can play it.

## Do it in your tool
<!-- bite: 41f118bd-1c3d-4f8d-ad52-1d3c31f6f7b4 -->

- [[game-development/libraries/canvas-threejs/18-performance/index|Canvas and Three.js: Performance]]

## Related
<!-- bite: 8f9e69d4-f982-427c-9949-1cfaf6a6e39c -->

- [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games]]: draw calls, overdraw and the GPU side of the budget.
- [[computer-architecture/10-caches-in-depth|Caches in Depth]]: why data layout changes speed.

## About this lesson
<!-- bite: 50935f8c-9e25-46d8-97f8-e9290359ee4c -->

- **Level:** intermediate. A core lesson of [[game-development/index|Game Development]].
- **Checked:** the frame-time average, the over-budget count and the culling numbers are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
