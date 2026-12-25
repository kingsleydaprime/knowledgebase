---
id: 41961d59-6171-4fef-81f3-d5f5895f9cfa
---

# Your First Level

**An Unreal level is a place, and you fill it with Actors.**

## Before you start
<!-- bite: 42f6ee1b-bb2d-4471-8119-518063a201b1 -->

You have the project from [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|Installing and Setting Up Unreal Engine]]: `RooftopRunner` open, Paper2D switched on, and Play working on an empty level.

After this lesson you will be able to:

- save a level under your own name and place Actors in it;
- give a mesh a colour with a simple Material;
- explain where Ada sits in Unreal's centimetres with $z$ up, and make a Blueprint print when the level starts.

## What a level is
<!-- bite: 819d02d5-a4b0-4814-b10f-04c063e4aa0b -->

The empty level from [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]] already exists. Now we put something in it: a sky backdrop, a box for Ada, and a Blueprint that says hello.

Unreal's editor is a world editor. The **Viewport** in the centre is the world, seen from wherever the camera floats. The **Outliner** (top right) lists every Actor in the level, and selecting one shows its components and settings in **Details** (bottom right). Saving the level writes all of those Actors — their classes, positions and settings — into one map file under `Content/`.

Running the game means Unreal loads that map, spawns every Actor in it, and starts them. So "draw the sky and Ada" is really "place three Actors — sky, Ada, camera — in the right places".

Unreal measures in **centimetres**, with $x$ to the right, $y$ away from the starting camera, and $z$ **up**. For our side-on game the level lives in the $x$–$z$ plane at $y = 0$: $x$ runs $0$ to $1280$ across the level, and $z$ runs $0$ at the bottom to $352$ at the top. One centimetre here is one pixel in the other builds of Rooftop Runner, so every number from those lessons carries over unchanged — only the axis names change.

## Terms used in this lesson
<!-- bite: 4dd3b0ab-70c7-47d8-aa86-d5ab51145f9d -->

1. **Level**: A level is a saved map: every Actor placed in the world, with its position and settings. Our whole Rooftop Runner fits in one level for now.
2. **Actor**: An Actor is anything placeable in a level — a mesh, a camera, a light. Every Actor is built from components, which is [[game-development/engines/unreal/03-actors-components-and-the-game-loop|lesson 03]].
3. **Material**: A Material is what decides how a surface looks: its colour, roughness and shine. A mesh with no material assigned uses the engine's grey checker.
4. **Level Blueprint**: The Level Blueprint is the script that belongs to one level. Its `BeginPlay` node runs once, when the level starts.
5. **CameraActor**: A CameraActor is a placeable camera. The first camera Unreal finds is the one the game looks through.

## Step 1: save the level as our own
<!-- bite: aa876b9c-a7d6-453a-8b7b-11560e33820f -->

1. Press **Ctrl+S**. Unreal asks where to save the untitled map.
2. Name it `L_RooftopRunner`, in `Content/Maps/`, and save.

From now on this map is the game. Everything we place goes into it.

**Done when** the tab title shows `L_RooftopRunner` with no unsaved asterisk.

## Step 2: the sky
<!-- bite: 835ea96f-ec85-46f2-9ff3-f83ff31b5a20 -->

Add the sky as a big flat box behind the play plane, the same trick as the other builds' full-screen rectangle:

1. In the **Place Actors** panel (or **Shift+1**), add a **Cube**.
2. In Details, set **Location** to $(640, 50, 176)$ and **Scale** to $(12.8, 0.1, 3.52)$. The engine's cube is 100 cm, so it now spans $x = 0$ to $1280$ and $z = 0$ to $352$ — the whole level, 50 cm behind the $y = 0$ play plane.
3. Make its colour: in the **Content Browser**, right-click → **Material**, name it `M_Sky`. Open it, add a **Constant3Vector** node, set its colour to sky blue hex `57A6FF`, and connect it to **Base Color**. Apply, then close.
4. Back on the cube, in Details under **Static Mesh Component → Materials**, set element 0 to `M_Sky`.

The viewport fills with flat blue. There is nothing to light it — a Material's Base Color shows through fine in an unlit-looking flat level like this.

**Done when** the viewport is a full-level blue slab seen side-on.

## Step 3: Ada
<!-- bite: f5e95b24-f290-43ad-949b-fac5d84116e7 -->

Add a second cube for Ada, at the start every other build uses — tile $(1, 7)$ of `level1.txt`, standing on the ground whose top is $z = 96$:

1. Add another **Cube**. Rename it `Ada` in the Outliner.
2. Set **Location** $(48, 0, 110)$ and **Scale** $(0.2, 0.2, 0.28)$ — a $20 \times 28$ cm box, centred 14 cm above her feet, so her bottom sits at $z = 96$.
3. Make `M_Ada` the same way as `M_Sky`, colour hex `2B6CB0`, and assign it.

Ada's box spans $x = 38$ to $58$. Because $z$ grows **upwards**, the top of the level is the big $z$ values — the mirror image of Godot's $y$-down screen, and the reason every height in this subject is measured from the floor up.

**Done when** a blue box stands on the invisible ground line in the lower left of the blue sky.

## Step 4: a camera to play through
<!-- bite: b1d19e24-fbcd-4df1-a304-6a813a64b0be -->

Pressing Play with no pawn and no camera leaves Unreal looking through the editor's floating view. Add the camera every 2D build needs (we make it follow Ada properly in [[game-development/engines/unreal/08-the-camera|lesson 08]]):

1. Add a **CameraActor**. Set **Location** $(640, -500, 176)$ and **Rotation** $(0°, 90°, 0°)$: yawed a quarter-turn, it looks along $+y$, straight at the level plane.
2. In its **Camera Component** details: **Projection Mode** → **Orthographic**, **Ortho Width** $640$ (so the view shows 640 cm across, exactly the other builds' 640 px), **Aspect Ratio** $1.818$ ($640 \div 352$), and tick **Constrain Aspect Ratio**.

**Done when** Play shows the full height of the level with Ada in the lower left.

## Step 5: Ada's first Blueprint
<!-- bite: 996c43e0-3999-438e-a8fb-91905b399506 -->

The Level Blueprint is the level's own script. We use it once, to prove scripts run:

1. Menu **Blueprints → Level Blueprint**. Add an **Event BeginPlay** node.
2. From it, add a **Print String** node with the text `Ada is on the roof.`
3. Compile, close the editor, and press **Play**. Read the **Output Log** (Window → Output Log).

`BeginPlay` is the function Unreal calls once, when the level is about to start. `Print String` sends a message to the Output Log.

**Done when** Play shows the sky, Ada and the camera view, and the Output Log says `Ada is on the roof.` exactly once.

## Your project so far
<!-- bite: 22f036a5-a1fe-42ac-bd39-55442f012585 -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── Config/                  settings, including the Paper2D plugin
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    the level: Sky, Ada, CameraActor
    └── Materials/             M_Sky (57A6FF), M_Ada (2B6CB0)
```

This Level Blueprint is a throwaway too: next lesson Ada becomes a Blueprint of her own and this script goes into it instead.

## Common pitfalls
<!-- bite: 1ef67f6e-0911-4cf2-981c-9e1f27d9c2be -->

1. **Ada is upside-down in the world.** You put her at $z = 228$ thinking of Godot's pixel coordinates. In Unreal $z$ grows up, so $z = 228$ is in the upper half of the level. Her centre belongs at $z = 110$, 14 cm above her feet at $z = 96$.
2. **The sky cube hides everything.** The camera sits at $y = -500$ looking along $+y$, so larger $y$ is further away. The sky belongs at $y = +50$, behind Ada. If Ada vanishes behind blue, the sky's $y$ went negative — in front of her.
3. **Nothing prints.** The `Print String` node is not connected to `BeginPlay`, or the editor was not compiled. Check the white execution wire, compile, then Play.

## Check your understanding
<!-- bite: 07e5c983-4896-43f7-b23c-4af03f1f4605 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0903a6c6" -->
   Ada's cube is centred at $(48, 0, 110)$ with scale $(0.2, 0.2, 0.28)$ on the 100 cm engine cube. Where are her left, right and bottom edges?

   - [x] $x = 38$ to $58$, bottom at $z = 96$
   - [ ] $x = 38$ to $58$, bottom at $z = 124$
   - [ ] $x = 48$ to $68$, bottom at $z = 96$
   - [ ] $x = 28$ to $48$, bottom at $z = 110$

   <details><summary>Answer</summary>

   Half-width is $20 \div 2 = 10$, so $x$ runs $48 - 10 = 38$ to $48 + 10 = 58$. Half-height is $28 \div 2 = 14$, so the bottom is $110 - 14 = 96$ — standing on the ground row, as placed.

   </details>

2. <!-- q: mcq id="db58b570" -->
   Which node runs once when the level starts?

   - [x] `Event BeginPlay`
   - [ ] `Event Tick`
   - [ ] `Event ActorBeginOverlap`
   - [ ] `Print String`

   <details><summary>Answer</summary>

   `Event BeginPlay` fires once at start-up. `Event Tick` fires every frame, overlap fires when something touches the Actor, and `Print String` only prints.

   </details>

3. <!-- q: open id="24dd0fb2" -->
   The view shows 640 cm across and the level is 1280 cm wide. In your own words, why does Ada still stand full-size on screen even though Unreal's units are centimetres while the other builds used pixels?

   <details><summary>Answer</summary>

   Model answer: because the camera's Ortho Width is 640 cm, the same span the other builds showed as 640 px. Screen size comes from how much world the camera shows, not from the unit name — we chose 1 cm to stand for 1 px everywhere, so every distance and speed number carries over.

   </details>

## Before moving on
<!-- bite: 8c74be8d-a20b-42a0-9bea-185acdeebff5 -->

You're done when Play shows the sky and Ada through the orthographic camera and the Output Log prints the message once.

**Next:** [[game-development/engines/unreal/03-actors-components-and-the-game-loop|Actors, Components and the Game Loop]]. Ada is a loose cube glued into the level; next she becomes a Blueprint Actor of her own, and we meet Tick, `BeginPlay`'s bigger brother.

## About this lesson
<!-- bite: 93e8a955-46ca-4a3b-bce0-cd56ed3183f1 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
