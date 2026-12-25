---
id: 1b53b6fc-aac4-452f-910b-0c8813178667
---

# The Camera

**A game camera should never show what lies outside the level.**

## Before you start
<!-- bite: 45f8a692-bb59-452b-a2bf-2cfc474d4688 -->

You have [[game-development/engines/unreal/07-the-level-as-a-tile-map|lesson 07]]'s project: Ada running and jumping on the $1280 \times 352$ tile level in a fixed 640-wide view, running off the right edge after a few steps. [[game-development/11-cameras|Core lesson 11]] covered dead zones and smoothing as ideas.

After this lesson you will be able to:

- turn the loose `CameraActor` into `BP_Camera`, a Blueprint that follows the player character;
- clamp the follow target inside the level so the view stops at both ends;
- smooth the follow with `FInterpTo`, and say how that differs from a dead zone.

## What the camera changes
<!-- bite: de2abe7b-afab-4bdc-8899-768dafbeadb4 -->

Nothing about Ada changes. The camera is a window: the world is 1280 cm wide, the orthographic view shows 640 cm of it, and the camera decides *which* 640. [[game-development/engines/unreal/02-your-first-level|Lesson 02]] parked a static camera at the level's centre; now the camera's $x$ follows Ada's, its $z$ never moves (the level is exactly one view high), and its $y$ stays 500 cm in front of the plane.

[[game-development/11-cameras|Core lesson 11]] used a **dead zone**: the camera only moves once Ada crosses a box around screen centre. Unreal's usual alternative is **smoothing**: every tick, ease the camera part-way toward where it should be. The camera trails a moving player slightly and settles when she stops — a gentle rubber-band instead of a waiting game.

![A dead zone around the centre of the screen: the Canvas build waits until Ada crosses it, while smoothing eases the camera toward her every tick instead](../../images/gd-dead-zone.svg)

The camera is its own Blueprint Actor, and its position is clamped so the view stops at the level's edges.

## Terms used in this lesson
<!-- bite: 62546663-ead3-4450-b8df-a5cea8c73eca -->

1. **Orthographic camera**: An orthographic camera draws without perspective: far things are the same size as near ones. A side-on 2D game wants exactly that, with Ortho Width 640 showing a 640 cm slice of world.
2. **Clamp**: Clamp forces a value into a range: below the minimum it returns the minimum, above the maximum the maximum. Our camera target is clamped between 320 and 960 so the view stays inside the level.
3. **Interp (FInterpTo)**: Interp is exponential smoothing: each tick, move a fraction of the remaining distance to the target. `FInterpTo` does it for a float; the Interp Speed sets how quickly the fraction closes the gap.

## Step 1: BP_Camera, an orthographic camera in a Blueprint
<!-- bite: f45b50e8-98bd-4946-b377-0771fd68778b -->

1. Create a Blueprint Class with parent **CameraActor**, name it `BP_Camera`.
2. Select its `CameraComponent`. Set **Projection Mode** to **Orthographic**, **Ortho Width** $640$, **Aspect Ratio** $1.818$, tick **Constrain Aspect Ratio** — [[game-development/engines/unreal/02-your-first-level|lesson 02]]'s camera settings, now on the class.
3. Compile and save.

**Done when** `BP_Camera` saves with an orthographic camera component at width 640.

## Step 2: follow, clamp, smooth — in Tick
<!-- bite: cd6a4e12-d5a9-4b84-803c-707981bded9c -->

In `BP_Camera`'s Event Graph:

1. **Event BeginPlay:** get the player character (**Get Player Character**, index $0$), read its location, and **Set Actor Location** to (clamped $x$, $-500$, $176$) using the clamp in Step 3's worked example — start framed, do not ease in from the default origin.
2. **Event Tick** (its pin gives `DeltaTime`):
   - **Get Player Character (0)** → **Get Actor Location** → its **X**.
   - **Clamp** that X between **320** and **960** (the **Clamp** node, min and max pins) → the target.
   - **Get Actor Location** (the camera's own) → X, into **FInterpTo**'s *Current* input, with *Target* = the clamped X, *Delta Time* = Tick's pin, *Interp Speed* = $5$.
   - **Set Actor Location** to (the FInterpTo result, $-500$, $176$).
3. Compile.

The $z$ is pinned at 176 — half the 352-high level — because the orthographic view height is $640 \div 1.818 \approx 352$: the whole level height is always on screen, and only $x$ ever scrolls.

**Done when** `BP_Camera` compiles with BeginPlay framing and the Tick clamp-interp-set chain.

## Worked example: where the view can be
<!-- bite: 5f19f88f-da4f-4a8c-ad86-f67617cdb61c -->

The camera's centre wants to sit above Ada, clamped so the 640-wide view stays inside the 1280-wide level.

**Formula:** centre $x = \text{clamp}(\text{Ada}_x,\ 320,\ \text{level width} - 320)$

**What we know:** view width 640 (half is 320), level width 1280, so the right-hand clamp is $1280 - 320 = 960$.

**What we want:** centre $x$ for three Ada positions.

| Ada centre $x$ | Unclamped centre | Centre $x$ | Ada on screen |
|---|---|---|---|
| 100 | 100 | 320 (clamped) | 100 cm from the left edge |
| 640 | 640 | **640** | 320 cm — dead centre |
| 1200 | 1200 | 960 (clamped) | 560 cm from the left |

Near the ends Ada leaves the centre: at the level's left edge she stands 100 cm in, and at the flag end 560 cm in, 80 cm from the right edge. The camera would show empty sky past the edges without the clamp; with it, the view's edges exactly reach the level's.

## Step 3: swap the cameras
<!-- bite: f07f8098-864e-40fd-b846-68f6ad729cf1 -->

1. In `L_RooftopRunner`, delete the loose `CameraActor` from [[game-development/engines/unreal/02-your-first-level|lesson 02]].
2. Drag in `BP_Camera`. Set its **Location** to $(640, -500, 176)$ and **Rotation** $(0°, 90°, 0°)$ — yawed a quarter-turn to look along $+y$ at the level plane, as before. Tick overwrites the location every frame anyway; the rotation is what persists.
3. Save and press **Play**. Run Ada the full level: the world scrolls, eases as she changes direction, and stops dead at both ends, never showing past the rooftops.

**Done when** Ada can run the full 1280 cm level, the view follows with a slight ease, and it never scrolls past either edge.

## Your project so far
<!-- bite: a408d1a6-3479-4fe7-985c-ac42b32ed73c -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── level1.txt
├── Config/
├── Source/
│   └── RooftopRunner/
│       └── AdaMover.h/.cpp    lesson 04's demonstration (unused in play)
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, TM_Level1, BP_Ada, BP_Camera
    ├── Blueprints/
    │   ├── BP_Ada             Character: capsule, running, jumping
    │   └── BP_Camera          CameraActor: ortho 640, clamp + FInterpTo follow
    ├── Input/                 IA_Move, IA_Jump, IMC_Rooftop
    ├── Textures/              T_RootTile
    ├── TS_Rooftop / TM_Level1
    └── Materials/             M_Sky, M_Ada
```

Ada is still a blue cube, however well framed. Next lesson replaces the cube with her real sprite and animation — Paper2D flipbooks cut from her shared sprite sheet.

## Common pitfalls
<!-- bite: 01cb422a-1f6c-4059-9688-2eb0cac41df6 -->

1. **The view does not follow at all.** The placed Actor is still the loose lesson-02 `CameraActor` (it draws fine and never moves), or `BP_Camera`'s Tick is disabled in its Class Defaults. Swap the instance (Step 3) and check the Tick event exists.
2. **The view shows the level edge-on.** The rotation is $(0°, 0°, 0°)$, so the camera looks along $+x$ down the level's length instead of at its face. It needs Yaw $90°$.
3. **Ada runs ahead of the centre, then the camera catches up.** That is smoothing working, not a bug: `FInterpTo` at speed 5 eases toward its target and trails a moving player. Raise the Interp Speed toward 10 for a tighter follow.

## Check your understanding
<!-- bite: bc0558d4-f45a-4295-a064-bb9eb5f34a2f -->

Try each one before you open the answer.

1. <!-- q: mcq id="50e07580" -->
   The level is 1280 cm wide and the view shows 640 cm. How far right can the camera's centre go?

   - [x] 960 cm
   - [ ] 1280 cm
   - [ ] 640 cm
   - [ ] 320 cm

   <details><summary>Answer</summary>

   The centre is clamped to $1280 - 320 = 960$, so the view's right edge ($960 + 320$) reaches exactly the level's right edge and no further. The left clamp is symmetrically 320.

   </details>

2. <!-- q: mcq id="7de74655" -->
   With `FInterpTo` smoothing at Interp Speed 5, what does the camera do when Ada changes direction?

   - [x] It eases toward the new target, trailing slightly while she moves and settling when she stops
   - [ ] It waits until she crosses a dead-zone box, then snaps
   - [ ] It teleports to her position every tick
   - [ ] Nothing — smoothing only applies when she stops

   <details><summary>Answer</summary>

   `FInterpTo` moves a fraction of the remaining distance each tick — exponential easing. That is the opposite of the dead-zone picture: it moves constantly, but always a little behind.

   </details>

3. <!-- q: open id="218ee828" -->
   Why does the camera live in its own Blueprint Actor with a Tick, rather than being attached to Ada in the level?

   <details><summary>Answer</summary>

   Model answer: an attached camera inherits Ada's position exactly, so it can never be clamped or eased — the clamp needs to *override* her $x$ at the ends, and smoothing needs to lag behind it. A separate Actor reads her location each tick and writes its own, which is the only way the clamp and the interp have anything to act on.

   </details>

## Before moving on
<!-- bite: 32bea029-ede7-4c94-845d-8584bc978af2 -->

You're done when Ada can run the full level, the camera follows with a slight ease, stops at both ends, and you have worked the clamp for her three positions.

**Next:** [[game-development/engines/unreal/09-flipbooks-and-animation|Flipbooks and Animation]]. Ada stops being a blue cube: a Paper2D flipbook plays her idle, run, jump and fall poses from the shared sprite sheet.

## About this lesson
<!-- bite: 4d857ef6-4dd4-47c0-86af-b05a878efc78 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so node names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
