---
id: e4923ddf-fb18-4648-bfc3-fa4919a01181
---

# The Camera

**The camera is a `Camera2D` child of the Player: it follows Ada automatically, eases toward her instead of snapping, and is clamped inside the level so the view never shows the void beyond it.** No follow code to write — the camera inherits Ada's transform because it lives under her in the tree.

## Before you start
<!-- bite: 3562c24f-848f-4fee-a344-fd33faba41aa -->

You have lesson 06's project: Ada runs and jumps on the `level1.txt` rooftops in a fixed 640 × 352 view, and runs off the right edge of the screen after a few steps. The level is 1280 × 352 px — twice as wide as the view.

After this lesson you will be able to:

- add an enabled `Camera2D` under the Player and centre the view on her;
- set camera limits so the view stays inside the 1280 × 352 level;
- explain what position smoothing does, and how it differs from a dead zone.

## What the camera changes
<!-- bite: 98c29ffb-9528-4cae-aeea-8a4f953fd4e7 -->

Nothing about Ada changes. The camera is a second window onto the same world: the world is 1280 px wide, the viewport shows 640 px of it, and the camera decides *which* 640. Because the `Camera2D` sits under `Player`, its position is always Player's position plus its own offset — move Ada and the camera moves with her, with no code.

[[game-development/11-cameras|Core lesson 11]] used a **dead zone**: the camera only moves once Ada crosses a box around screen centre. Godot's built-in alternative is **position smoothing**: the camera eases toward its target every frame, so it trails slightly behind a running Ada and settles when she stops. Different mechanism, same goal — a view that does not jerk at every step.

![A dead zone around the centre of the screen, 256 to 384 px in a 640-wide view: the Canvas build waits until Ada crosses it, Godot's smoothing eases the camera toward her instead](../../images/gd-dead-zone.svg)

## Terms used in this lesson
<!-- bite: c5f894d8-23d1-4d05-b69a-ba12ea67dd28 -->

1. **Camera2D**: A Camera2D is the node that decides which part of the world the viewport shows. The first enabled Camera2D in the tree becomes the active camera; with none enabled, the view sits at the origin.
2. **Limit**: The limits are the rectangle the camera may not scroll outside, set as Limit Left, Top, Right and Bottom in pixels. Ours keep the 640 × 352 view inside the 1280 × 352 level.
3. **Position smoothing**: Position smoothing makes the camera ease toward where it should be instead of snapping there. The smoothing speed sets how tightly it follows — higher hugs Ada closely, lower lags lazily behind her.
4. **Anchor mode**: Anchor mode decides what the camera's position means. Fixed Top Left (the default) means the position is the view's top-left corner; Drag Center means it is the view's centre. We use Fixed Top Left and offset the camera by half the viewport.

## Step 1: add Camera2D to Player
<!-- bite: 1596157c-7c68-4a76-8d11-75638eae6167 -->

1. Open `player.tscn` and add a **Camera2D** child of `Player`, below `CollisionShape2D`.
2. Tick **Enabled** in the Inspector so this camera becomes active.
3. Set its **Position** to $(-320, -176)$ — half the 640 × 352 viewport left and up from Ada's centre.

With Fixed Top Left anchoring, the camera's position is the view's top-left corner. Offsetting it by $(-320, -176)$ from Ada puts her exactly in the centre of the view. Selecting the camera in the 2D editor shows a **Preview** button that draws the view rectangle before you run anything.

**Done when** F6 on `player.tscn` shows Ada centred, and F5 in the main scene keeps her centred as she runs.

## Step 2: limits and smoothing
<!-- bite: f349e8b6-3229-4341-a18f-0219aefe0ee2 -->

In the `Camera2D` Inspector, under **Limit**, set:

- **Limit Left** $0$, **Limit Top** $0$;
- **Limit Right** $1280$, **Limit Bottom** $352$ — the level's pixel size from lesson 06 ($40 \times 32$ by $11 \times 32$).

Under **Position Smoothing**, tick **Enabled** and leave **Speed** at its default 5.0. Run the main scene and run Ada right: the world scrolls, stops at the level's right edge, and never shows void beyond the tiles.

**Done when** Ada can run the full 1280 px level and the view never scrolls past its edges, with a slight ease as the camera catches up after she changes direction.

## Worked example: where the view can be
<!-- bite: 24e0d155-02f5-46ee-ae0a-7d7ac6540a93 -->

The camera's left edge wants to sit half a viewport left of Ada, clamped so the view stays inside the level.

**Formula:** left edge $= \text{clamp}(\text{Ada}_x - 320,\ 0,\ \text{level width} - \text{view width})$

**What we know:** view width 640, level width 1280, so the right-hand clamp is $1280 - 640 = 640$.

**What we want:** the left edge for three Ada positions $= ?$

| Ada centre $x$ | Unclamped $x - 320$ | Left edge | Ada on screen |
|---|---|---|---|
| 100 | $-220$ | 0 (clamped) | 100 px from the left |
| 640 | 320 | **320** | 320 px — dead centre |
| 1200 | 880 | 640 (clamped) | 560 px from the left |

Near the ends Ada leaves the centre: at the level's left edge she stands 100 px in, and at the flag end she stands 560 px in, 80 px from the right edge. The camera would rather show level than centre her there. Vertically nothing moves: the level is exactly 352 px high, the viewport height, so Limit Top 0 and Bottom 352 lock the view in place.

## Your project so far
<!-- bite: 8aec1fb7-6bd1-4d3b-b797-88473bf84a44 -->

```text
rooftop-runner/
├── project.godot
├── level1.txt
├── main.tscn           Main (main.gd) → Sky, TileMapLayer, Player
├── main.gd             builds the TileSet and places the level
├── player.tscn         Player (player.gd)
│                       ├── Body (ColorRect)
│                       ├── CollisionShape2D (20 × 28)
│                       └── Camera2D (enabled, at -320, -176,
│                           limits 0, 0, 1280, 352, smoothing on)
└── player.gd           run and jump, unchanged this lesson
```

## Common pitfalls
<!-- bite: 22a7fb6c-2750-4c8e-b533-38b0d604502d -->

1. **The view does not follow at all.** The camera was added but **Enabled** is unticked, so no camera is active and the view stays at the origin while Ada runs off it. The tick is the whole fix.
2. **Ada is stuck in a corner of the screen.** The Position offset is $(0, 0)$ with Fixed Top Left anchoring, so Ada sits at the view's top-left corner instead of its centre. The $(-320, -176)$ offset is half the viewport in each direction.
3. **Ada runs ahead of the centre.** That is smoothing working, not a bug: the camera eases toward its target and trails a moving player. Raise the smoothing speed for a tighter follow, or turn smoothing off to snap every tick.

## Check your understanding
<!-- bite: 554541ce-e0d2-45c4-9887-875891779858 -->

Try each one before you open the answer.

1. <!-- q: mcq id="88578a9d" -->
   The level is 1280 px wide and the viewport shows 640 px. How far right can the camera's left edge go?

   - [x] 640 px
   - [ ] 1280 px
   - [ ] 320 px
   - [ ] It cannot move; the limits lock it at 0

   <details><summary>Answer</summary>

   The left edge ranges from $0$ to $1280 - 640 = 640$, so the view's right edge reaches exactly the level's right edge and no further.

   </details>

2. <!-- q: mcq id="60cccb29" -->
   With **Position Smoothing** enabled at speed 5.0, what does the camera do when Ada changes direction?

   - [x] It eases toward the new target position instead of snapping there
   - [ ] It freezes until Ada stops
   - [ ] It zooms in on Ada
   - [ ] It ignores the limits

   <details><summary>Answer</summary>

   Smoothing lerps the camera toward where it should be, so it trails slightly behind a moving player and settles when she stops — the opposite of the dead-zone picture, with the same goal.

   </details>

3. <!-- q: open id="78cf3040" -->
   Why put the `Camera2D` under `Player` rather than moving a camera from `main.gd` every tick to follow Ada?

   <details><summary>Answer</summary>

   Model answer: as Player's child the camera inherits Ada's position automatically — it can never fall out of sync, and no code runs to keep it glued to her. It also travels with the scene: instance Player anywhere and its centred, limited camera comes with it, and F6 previews the framing without the level.

   </details>

## Before moving on
<!-- bite: 9c340783-e0fb-4fec-99b8-59b08d547087 -->

You're done when Ada can be run across the whole level with the view following, clamped at both ends, and you can predict her screen position at either end from the worked example.

**Next:** [[game-development/engines/godot/08-sprites-and-animation|Sprites and Animation]]. Ada is still a blue box; next she gets her real sprite sheet and an `AnimatedSprite2D` that runs when she runs.

## About this lesson
<!-- bite: e271f749-e23b-455e-b488-3803635c650a -->

- **Not run yet:** written from memory of Godot 4 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Lesson 07 of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
