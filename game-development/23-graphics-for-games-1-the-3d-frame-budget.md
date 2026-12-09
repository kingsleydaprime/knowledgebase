---
id: 5d1de9b2-b042-4c52-b4bf-12587733eee8
---

# Graphics for Games 1: The 3D Frame Budget

A film can spend hours drawing one frame. Market Maze gets 16.67 milliseconds, and the CPU and the graphics card both have to finish inside it. How do games fit?

## Before you start
<!-- bite: 0a9d4360-a626-4088-a7c9-a4ac6cc9aa3e -->

You've done [[game-development/21-the-3d-rendering-pipeline|The 3D Rendering Pipeline]] and [[game-development/18-performance-and-the-frame-budget|Performance and the Frame Budget]], which measured 2D frames.

After this lesson you will be able to:

- split a 16.67 ms frame between the CPU's work and the graphics card's;
- tell a CPU-bound frame from a GPU-bound one;
- cut draw calls with instancing;
- skip what the camera can't see (frustum culling) and simplify what's far away (level of detail);
- work out what screen resolution costs the fragment shader.

## What the frame budget is in 3D
<!-- bite: 1f4d90e1-0546-4b0d-8f26-d75d0a7cbe71 -->

The **frame budget** is the time one frame may take: 1000 / 60 = 16.67 ms at 60 frames per second, 33.33 ms at 30. In 3D, two processors share it. The **CPU** runs the game and prepares the drawing (which objects, which materials, in what order). The **GPU**, the graphics card, does the drawing. They work at the same time, one frame apart, so the frame is as slow as the **slower** of the two.

Real-time graphics is the art of **not doing work**: not drawing what can't be seen, not drawing detail nobody can make out, and faking the expensive things.

## Think of it like this
<!-- bite: 4b60a02a-c28f-42c8-8d89-871b1999f64a -->

Think of a buka at lunch hour. The cashier takes orders and writes tickets (the CPU); the cooks cook (the GPU). If the cashier is slow, the cooks stand idle; if the cooks are slow, tickets pile up. Hiring a faster cook does nothing when the queue is at the till. And the cashier writing one ticket for "ten plates of rice" instead of ten tickets is instancing.

Where the picture stops working: a buka can make a customer wait. A game that misses its 16.67 ms shows a stutter.

## Terms used in this lesson
<!-- bite: dde93bad-4688-4be7-b111-29c668779901 -->

1. **Draw call**: A draw call is one request from the CPU to the GPU to draw one mesh with one material. Each has a fixed CPU cost, however little it draws.
2. **CPU-bound**: A frame is CPU-bound when the CPU's side takes longer, so the GPU waits.
3. **GPU-bound**: A frame is GPU-bound when the drawing takes longer, so the CPU waits.
4. **Instancing**: Instancing is drawing many copies of the same mesh in one draw call, each with its own transform.
5. **Frustum**: The frustum is the shape of the space a camera can see: a pyramid with its tip cut off.
6. **Level of detail (LOD)**: Level of detail means having simpler versions of a mesh and drawing a simpler one the further away it is.

## 1. Where 16.67 ms goes
<!-- bite: 73791e3d-1c95-496d-8b35-6bd0406d8104 -->

A typical 3D frame at 60 fps, as a rough plan:

```text
CPU                                GPU
  2 ms  game logic, AI, physics      3 ms  shadow map
  1 ms  animation                    5 ms  the main scene
  1 ms  culling                      2 ms  post-processing (glow, colour)
  3 ms  preparing draw calls         1 ms  the HUD
```

The two columns run side by side: the GPU draws frame $n$ while the CPU prepares frame $n + 1$. **The first question in any slow frame is which side is slow.** Shrink the window: if the frame gets faster, the GPU was the limit (fewer pixels); if it doesn't, the CPU was. Guessing wrong wastes days.

## 2. Draw calls and instancing
<!-- bite: b3345b01-3628-4b1c-972e-8c3123377825 -->

Market Maze has 63 stall cells. Drawn as 63 separate meshes, that's 63 draw calls. Add a sign to each and it's 126.

![Draw calls: 63 stalls drawn one by one cost 63 draw calls; drawn as one instanced mesh they cost 1](images/gd3-instancing.svg)

Every stall is the same box with the same material, only placed differently. An **instanced mesh** sends the box once plus a list of 63 transforms: **one** draw call. The GPU does the same drawing either way; the CPU's work drops 63 times.

**Example.** A city scene has 300 lamp posts, each a post and a lamp: 600 draw calls. If each costs about 0.02 ms of CPU time (an assumed figure; measure your own), that's 12 ms, most of the budget, before any game logic. As two instanced meshes, it's 2 calls.

## 3. Frustum culling
<!-- bite: 824f6b33-f429-40d7-82d1-4aca07edd35b -->

Anything outside the camera's frustum can't show, so don't send it. The test uses each object's bounding box or sphere, not its triangles, so it's cheap.

![Frustum culling seen from above: of 400 trees in a grid, 44 are inside a 90 degree, 30 m view and get drawn](images/gd3-frustum.svg)

**Example.** A forest of 400 trees, 4 m apart, all round the camera. The camera sees 90° wide and 30 m far. Only **44** trees are inside the frustum; the other 356 are skipped before the GPU hears of them. Three.js does this for you on every mesh (`frustumCulled` is true by default), which is one reason it's worth knowing how big your objects' bounds are.

**Occlusion culling** goes further and skips what's hidden behind other things, such as the stalls behind the stall in front of you. It's harder, because you need to know what's in front first; engines precompute it for still scenery.

## 4. Level of detail
<!-- bite: bb391790-f2e5-45a7-86c6-522063459d36 -->

A goat 40 m away covers a few pixels. Drawing its 5,000-triangle mesh there is wasted work. Keep three versions and pick by distance:

| Distance | Mesh |
|---|---|
| under 10 m | high (5,000 triangles) |
| 10 m to under 25 m | medium (1,200) |
| 25 m and over | low (300) |

**Examples.** A goat at 6 m: high. At 18 m: medium. At 40 m: low.

The switch can **pop**, a visible jump in shape. Games hide it by fading between the two versions or by switching where the jump is too small to see. Three.js has `LOD` objects that switch for you.

## 5. Pixels cost too
<!-- bite: c247dac8-4538-4e48-aec5-0c769749dc20 -->

The fragment shader runs once per pixel each surface covers. 1920 × 1080 is 2,073,600 pixels; 1280 × 720 is 921,600, only **44%** as many. Drawing at a lower resolution and stretching the picture up is the quickest fix for a GPU-bound game, and it's why consoles and phones do it.

**Overdraw** multiplies it: where surfaces overlap, pixels are shaded more than once. At an average overdraw of 2.5, a 1080p frame shades 2,073,600 × 2.5 = 5,184,000 fragments. Drawing solid objects front to back lets the depth test throw away hidden fragments early, before the expensive shading.

## Common pitfalls
<!-- bite: bb288dbb-97f6-45c6-8f9c-5dabf8a49438 -->

1. **Optimising the wrong side.** Simplifying shaders when the CPU is the limit changes nothing. Find out which side is slow first.
2. **One mesh per copy.** Hundreds of identical objects as separate meshes: instance them.
3. **Huge bounding boxes.** A mesh whose bounds cover the whole level is never culled.
4. **Measuring on a fast machine.** Your laptop isn't your player's phone. Measure on the slowest machine you want to support.

## Check your understanding
<!-- bite: f96ae3fb-12fe-4acf-80ff-cb3928b0b558 -->

1. <!-- q: mcq id="9f52c182" -->
   A game runs at 45 fps. Halving the window's size makes no difference. What does that tell you?

   - [ ] it's GPU-bound
   - [x] it's CPU-bound
   - [ ] the fragment shader is too slow
   - [ ] the screen's refresh rate is too low

   <details><summary>Answer</summary>

   Fewer pixels would speed up a GPU-bound frame. No change means the CPU side (logic, draw calls) is the limit.

   </details>

2. <!-- q: exact id="04f6cd23" answer="150" -->
   A market scene has 50 stalls, each made of 3 separate meshes (counter, roof, sign), each its own draw call. How many draw calls is that?

   <details><summary>Answer</summary>

   50 × 3 = 150. With instancing it could be 3.

   </details>

3. <!-- q: open id="41af624d" -->
   Why does frustum culling test bounding boxes instead of triangles?

   <details><summary>Answer</summary>

   Testing a box is a handful of comparisons; testing every triangle would cost as much as drawing them. If the box is outside the view, everything inside it is too.

   </details>

## Check your understanding: worked problems
<!-- bite: 39e25a44-9f45-40fb-9202-e04b6978b808 -->

1. <!-- q: exact id="a3883054" answer="4" -->
   How many times as many pixels does 3840 × 2160 (4K) have as 1920 × 1080?

   <details><summary>Answer</summary>

   8,294,400 / 2,073,600 = 4. Twice as wide and twice as tall.

   </details>

2. <!-- q: mcq id="335a279a" -->
   LOD distances: high under 10 m, medium from 10 m to under 25 m, low from 25 m. Which mesh does a goat exactly 25 m away use?

   - [ ] high
   - [ ] medium
   - [x] low
   - [ ] none

   <details><summary>Answer</summary>

   Medium is "under 25 m"; 25 m is not under 25, so low.

   </details>

3. <!-- q: exact id="ba2443e4" answer="6.94" tolerance="0.01" -->
   What is the frame budget in milliseconds at 144 frames per second?

   <details><summary>Answer</summary>

   1000 / 144 = 6.94 ms.

   </details>

## Before moving on
<!-- bite: 75bd1bbb-bbdf-484b-85fc-bd16e6b5b768 -->

You can split a frame between CPU and GPU, find which side is slow, and name the three ways to do less: instance, cull, and lower the detail or resolution.

**Next:** [[game-development/24-graphics-for-games-2-shaders-and-tricks|Graphics for Games 2: Shaders and Tricks]]. What's left after culling still has to look good. That's shaders, and the cheap tricks that look like expensive light.

## Do it in your tool
<!-- bite: 2cbb83b3-1dc3-4826-b19a-1b8b8c866714 -->

- [[game-development/libraries/canvas-threejs/29-the-3d-frame-budget|Canvas and Three.js: The 3D Frame Budget]]

## About this lesson
<!-- bite: 1b697fcd-0cfb-4597-9b6c-ed48c90b2fcf -->

- **Level:** intermediate. Core lesson 23 of [[game-development/index|Game Development]].
- **Rewritten:** 2026-12-09, from the August 2026 note "Graphics for Games" (it was note 03, then 20), split into two lessons with worked examples and pictures.
- **Checked:** the 63 stalls, 44 of 400 trees, the LOD picks and the pixel counts are asserted by `scripts/diagrams/gamedev3d.py`. The 0.02 ms per draw call is an assumed figure for the example, not a measurement.
- **Source:** checked against the [roadmap.sh game developer roadmap](https://roadmap.sh/game-developer) and the Three.js documentation.
