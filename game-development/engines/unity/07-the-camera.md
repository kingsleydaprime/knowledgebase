---
id: 80befa7d-92b0-4603-bd89-2b87fba9d078
---

# The Camera

**The camera should follow Ada without copying every small step she takes.**

## Before you start
<!-- bite: 3e09acd2-21ea-4d3f-a4d5-eee61d1b5ae1 -->

You have [[game-development/engines/unity/06-the-level-as-a-tilemap|lesson 06]]'s project: Ada runs and jumps on the `level1.txt` rooftops in a fixed 640 × 352 view, and runs off the right edge of the screen after a few steps. The level is 12.8 × 3.52 units — twice as wide as the view.

After this lesson you will be able to:

- install Cinemachine and rig a virtual camera with a **CinemachineBrain** on the Main Camera;
- follow a target with a **dead zone** and **damping**, and say what each does;
- confine the view inside the level with a **Confiner2D** bounding shape.

## What the camera changes
<!-- bite: 223ece84-4344-43d3-a7ed-c31e56a3a56a -->

Nothing about Ada changes. The camera is a second window onto the same world: the world is 12.8 units wide, the viewport shows 6.4 units of it, and the camera decides *which* 6.4. Cinemachine splits the job in two: a **virtual camera** (a plain GameObject with camera rules — follow this target, stay in this area) and the **CinemachineBrain** on the real Main Camera, which copies the virtual camera's result onto the real one every frame. You never move the Main Camera again; you edit the virtual one.

[[game-development/11-cameras|Core lesson 11]] used a **dead zone**: the camera only moves once Ada crosses a box around screen centre. Cinemachine's Follow component has exactly that, in world units, plus **damping**: instead of snapping to the ideal position it eases toward it, so direction changes trail softly. Two different mechanisms, same goal — a view that does not jerk at every step.

A third piece, the **confiner**, keeps the view inside the level, so the player never sees the empty space beyond it. Cinemachine does all three jobs, so there is almost no follow code to write.

## Terms used in this lesson
<!-- bite: 44996dc5-c299-4d1a-bf31-2ef39c37ad98 -->

1. **Virtual camera**: A virtual camera is a GameObject holding Cinemachine components (Follow, Confiner2D…) but no lens of its own: the Brain lends it the Main Camera's projection. The first enabled virtual camera a Brain sees takes over.
2. **CinemachineBrain**: The Brain is the component on the real Main Camera that blends between virtual cameras and copies the winner's position and rotation onto the Main Camera each frame. No Brain, no Cinemachine — the virtual camera does nothing visible.
3. **Dead zone**: The dead zone is a box (width × height, in world units) around the ideal framing. While the target stays inside it, the camera does not move to re-centre her; only crossing its edge drags the view.
4. **Confiner2D**: The confiner clamps the camera so its view rectangle stays inside a bounding **Collider2D** shape — here a rectangle matching the 12.8 × 3.52 level. The shape is pure maths for the camera; it must not also be a physical obstacle for Ada (Step 3 removes it from physics).

## Step 1: install Cinemachine and make the virtual camera
<!-- bite: f3daeb28-0241-4ec6-b88a-4162eec5ee4e -->

1. **Window → Package Manager → Unity Registry → Cinemachine**: install the latest 3.x (the Unity 6 line). Unity may recompile and prompt; let it finish.
2. Select **Main Camera** and **Add Component → Cinemachine Brain**.
3. **GameObject → Cinemachine → Cinemachine Camera**. Rename it `PlayerCam`. In its Inspector, set **Follow** (the target slot of the Follow component) to the `Player` instance in `Main.unity`.
4. On the Follow component, set **Position Offset** to $(0, 0, -10)$ — preserving the camera plane distance the Scene view already used. (Screen-space offsets come next; distance is the whole job here.)

The Scene view now shows an orange frustum and a gizmo box around PlayerCam — the dead-zone box, empty until Step 2 sizes it. Press **Play**: Ada is centred and the world already scrolls with her, camera locked to her centre at every position.

**Done when** Play follows Ada across the first screenful with her fixed at centre — Brain live, Follow target set.

## Step 2: dead zone and damping
<!-- bite: d8851f74-f582-446c-ab6f-61898ed79aab -->

On `PlayerCam`'s **Follow** component, set:

- **Dead Zone → Width** $1.28$, **Height** $0.64$ — a 128 × 64 px box at 100 px per unit, Ada's own width several times over;
- **Damping** to $(0.6,\ 0.6,\ 0)$ — the camera eases toward its ideal position over roughly half a second instead of snapping, X and Y (the Z offset never changes, so its damping is inert).

Run right, then step left and right by a few pixels: inside the box the world stays put; push past its edge and the view gives way, trailing a beat behind the change of direction.

**Done when** small steps don't move the view, and running drifts the camera with a soft lag instead of a snap.

## Step 3: confine the view to the level
<!-- bite: 4f80b0bf-be7c-4130-bf31-b81e7b7d8348 -->

1. **Project Settings → Tag Manager → Layers**: name the next free slot (9) `Bounds`.
2. In `Main.unity`, create an empty GameObject `LevelBounds`, set its **Layer** to Bounds, and add a **Polygon Collider 2D**. Edit its path (the **Edit Collider** button in the Inspector) to the rectangle $(0,0)$ → $(12.8,\ 3.52)$ — the level's pixel size from [[game-development/engines/unity/06-the-level-as-a-tilemap|lesson 06]], in units. Leave **Is Trigger** off; Step 4 keeps it out of physics instead.
3. **Project Settings → Physics 2D**: in the Layer Collision Matrix, untick every box in the **Bounds** row/column (equivalent to unticking Bounds × Default and Bounds × Ground — the rows for layers Ada and the tiles live on). The shape now exists for the camera only; nothing collides with it.
4. On `PlayerCam`, **Add Component → Cinemachine Confiner2D**, and set **Bounding Shape 2D** to `LevelBounds`' PolygonCollider2D.

Run the full level: the view scrolls from the left edge to the right, and never shows void beyond the tiles at either end.

**Done when** Ada can run the full 12.8-unit level and the view never scrolls past its edges, with the dead zone and easing from Step 2 still in effect.

## Worked example: where the view can be
<!-- bite: 3ed7e562-d7f0-4abb-ad0a-e6053b8141b5 -->

The camera's left edge wants to sit 3.2 units left of Ada (half the 6.4-unit view), clamped so the view stays inside the level.

**Formula:** left edge $= \text{clamp}(\text{Ada}_x - 3.2,\ 0,\ \text{level width} - \text{view width})$

**What we know:** view width 6.4, level width 12.8, so the right-hand clamp is $12.8 - 6.4 = 6.4$.

**What we want:** the left edge for three Ada positions $= ?$

| Ada centre $x$ | Unclamped $x - 3.2$ | Left edge | Ada on screen |
|---|---|---|---|
| 1.0 | $-2.2$ | 0 (clamped) | 1.0 units from the left |
| 6.4 | 3.2 | **3.2** | 3.2 units — dead centre |
| 12.0 | 8.8 | 6.4 (clamped) | 5.6 units from the left |

Near the ends Ada leaves the centre: at the level's left edge she stands 1 unit in, and at the flag end 5.6 units in, 0.8 units from the right edge. The camera would rather show level than centre her there. (The dead zone and damping change *when* the camera moves toward these edges, not where the edges are.) Vertically nothing moves: the level is exactly 3.52 units high, the viewport height, so Top 0 and Bottom 3.52 lock the view in place — the confiner derives the same clamp from the rectangle you drew.

## Your project so far
<!-- bite: 7e6972c7-8c6e-49c9-823e-95e6347cb9e8 -->

```text
rooftop-runner/
├── Assets/Scenes/Main.unity
│   ├── Main Camera (CinemachineBrain)
│   ├── PlayerCam (virtual camera: Follow Player, dead zone 1.28 × 0.64,
│   │              damping 0.6, Confiner2D → LevelBounds)
│   ├── LevelBounds (Bounds layer, non-colliding rectangle 12.8 × 3.52)
│   ├── Level → Tilemap
│   └── Player (instance)
└── Assets/PlayerController.cs   unchanged this lesson
```

## Common pitfalls
<!-- bite: d259e047-ad8f-48c8-a50a-421be3c99a7f -->

1. **Nothing follows in Play.** The Brain is missing from Main Camera, or `PlayerCam` is disabled: a virtual camera alone moves nothing. Brain on the Main Camera plus one enabled virtual camera is the whole circuit.
2. **Ada is shoved by an invisible wall at the level's edge.** The `LevelBounds` polygon still collides: its layer row in the Physics 2D matrix was not unticked. The confiner reads the shape; physics must be told to ignore it.
3. **Ada runs ahead of the centre and the view lags.** That is damping working, not a bug: the camera eases toward its target and trails a moving player. Lower the damping values toward 0 for a tighter follow, or raise the dead zone if small movements still drag the view.

## Check your understanding
<!-- bite: 4f08e973-5cdf-4182-8fd3-b1a9331f9348 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4fa9e975" -->
   The level is 12.8 units wide and the viewport shows 6.4 units. How far right can the camera's left edge go?

   - [x] 6.4 units
   - [ ] 12.8 units
   - [ ] 3.2 units
   - [ ] It cannot move; the confiner locks it at 0

   <details><summary>Answer</summary>

   The left edge ranges from $0$ to $12.8 - 6.4 = 6.4$, so the view's right edge reaches exactly the level's right edge and no further.

   </details>

2. <!-- q: mcq id="60759508" -->
   With a **dead zone** set, what does the camera do while Ada moves back and forth entirely inside the box?

   - [x] It does not move to re-centre her; the world stays still
   - [ ] It follows her exactly, keeping her centred
   - [ ] It freezes until she leaves the level
   - [ ] It zooms in on her

   <details><summary>Answer</summary>

   The dead zone is the region where the target is "close enough" — the camera's ideal position does not change while she stays inside it. Only crossing its edge (plus damping's easing) moves the view.

   </details>

3. <!-- q: open id="3a8d3a2e" -->
   Why use a virtual camera with a Brain instead of moving the Main Camera from `PlayerController` every step to follow Ada?

   <details><summary>Answer</summary>

   Model answer: the virtual camera carries the *rules* (follow target, dead zone, damping, confiner) as inspectable components, and the Brain applies them every frame — no hand-written clamp-and-lerp code to keep in sync with Ada, and blending between cameras (a title camera, a death camera) becomes adding virtual cameras rather than rewriting follow logic. The target is read from Player's Transform, so the rig can never fall out of sync with her.

   </details>

## Before moving on
<!-- bite: 5b8b470e-7324-4314-9639-393afc445e89 -->

You're done when Ada can be run across the whole level with the view following — dead zone, easing, clamped at both ends — and you can predict her screen position at either end from the worked example.

**Next:** [[game-development/engines/unity/08-sprites-and-animation|Sprites and Animation]]. Ada is still a blue box; next she gets her real sprite sheet and an Animator that runs when she runs.

## About this lesson
<!-- bite: a80f88c1-31e8-4411-9bce-945dde723bac -->

- **Not run yet:** written from memory of Unity 6 / Cinemachine 3 and not run, so menu and component names may differ a little between versions (Cinemachine 2 called these Transposer and Confiner). The clamp maths is asserted by `scripts/diagrams/gamedev.py`.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
