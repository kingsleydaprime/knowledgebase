---
id: db8a989d-68d9-4d48-89b6-181ee4d25ba7
---

# The Level as a Tile Map

**A level can be painted, one square at a time.**

## Before you start
<!-- bite: 0c44d88a-e0f0-4939-8816-36f004c4d93d -->

You have [[game-development/engines/unreal/06-jumping-that-feels-good|lesson 06]]'s project: Ada runs and jumps on the temporary `TestFloor` slab. [[game-development/07-tile-maps|Core lesson 07]] covered tile maps as data.

After this lesson you will be able to:

- build a Paper2D tile set: one 32 × 32 tile with full-tile collision;
- paint a 40 × 11 tile map exactly from `level1.txt`, run by run;
- convert between world centimetres and tiles, and say the level's size in both.

## What a tile map is in Paper2D
<!-- bite: a656ccd4-3652-4cdf-b4f3-84f99b66e358 -->

Paper2D splits the idea in two assets. A **tile set** says what tiles exist: their pictures, their size, and which ones collide. A **tile map** is one painted grid naming a tile (or nothing) in each cell. Placing the tile map asset in a level as an Actor draws the grid *and* generates collision for the tiles that have it — one Actor for the whole level, instead of a hundred loose cubes.

Paper2D draws and paints in its own 2D plane (local $x$ right, local $y$ up, viewed along local $z$). Our level lives in the world $x$–$z$ plane viewed along $-y$, so the tile map Actor is rotated a quarter-turn about the world $x$ axis to lay its plane onto ours. Everything else — tile size, painting, collision — is plane-local and unaffected.

Ours is 40 × 11 tiles of 32 cm, copied from the same `level1.txt` every other build of Rooftop Runner uses. It replaces the test floor, so Ada's jump from [[game-development/engines/unreal/06-jumping-that-feels-good|lesson 06]] has rooftops to land on.

## Terms used in this lesson
<!-- bite: 4a0ccfd3-babb-45b2-a118-074148fd8f35 -->

1. **Tile Set**: A tile set is the asset defining the tiles: texture, tile size, and per-tile collision. Ours has one tile, tile 0, a 32 × 32 brown square.
2. **Tile Map**: A tile map is a painted grid of tile-set cells, width × height. Ours is $40 \times 11$ and is the level's solid geometry.
3. **Tile collision**: Tile collision is the collision box stored on a tile in the tile set. Painted tiles with collision are what Ada stands on; the box here covers the whole tile.

## Step 1: get the level file
<!-- bite: d316c87e-fe68-4bb2-9fd3-3983cddb178a -->

Download the shared level into the project folder (next to the `.uproject`):

```bash
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/level1.txt
```

The file is 40 columns by 11 rows, `#` solid, `.` empty, `P` Ada's start, `*` puff-puff and `G` the goat. This lesson paints only the `#` cells; the markers are placed in [[game-development/engines/unreal/10-goats|lesson 10]].

**Done when** `level1.txt` sits in the project folder and you can read its 11 rows.

## Step 2: one tile, with collision
<!-- bite: 49ddb56a-6c19-4d3a-b884-06c57faa3f3a -->

1. Make a 32 × 32 px PNG in any paint program: fill it solid rooftop brown, hex `59402E`. Name it `T_RootTile.png` and import it into `Content/Textures/`.
2. Right-click `T_RootTile` → **Paper2D → Create Tile Set** (or Content Browser → **Paper2D → Tile Set**), name it `TS_Rooftop`, and open it.
3. Set **Tile Set Texture** to `T_RootTile` and **Tile Size** to $(32, 32)$. The texture becomes one tile, tile 0, at atlas $(0, 0)$.
4. Select tile 0 and give it collision covering the whole tile: in the tile set editor's collision controls, add a box from $(-16, -16)$ to $(16, 16)$ in tile-local centimetres (the tile is centred on its own origin in the editor). Save.

**Done when** `TS_Rooftop` shows one brown tile whose details show a full-tile collision box.

## Step 3: paint the level, run by run
<!-- bite: 02e63780-52e4-4ab1-b328-11d854efbef1 -->

1. Create a **Paper2D → Tile Map** asset, `TM_Level1`. Set **Tile Set** to `TS_Rooftop`, **Map Width** $40$, **Map Height** $11$. Save.
2. Double-click `TM_Level1` to open the **Tile Map Editor**. Painting happens in the editor's plane: the first row you see at the top is file row 0.
3. Paint tile 0 into exactly the `#` runs of `level1.txt`. Rows are counted from the **top** of the file (row 0 is the empty sky row):

   | File row | Fill columns (inclusive) |
   |---|---|
   | 3 | 15–19 |
   | 4 | 22–24, 28–30 |
   | 5 | 7–9, 33–38 |
   | 7 | 5–8, 15–16, 26–30 |
   | 8 | 0–7, 10–19, 23–30, 34–39 |
   | 9 | 0–7, 10–19, 23–30, 34–39 |
   | 10 | 0–7, 10–19, 23–30, 34–39 |

   Rows 0, 1, 2 and 6 stay empty. Each run is a click-drag (or a rectangle fill) with tile 0 selected — 21 runs in all, and the bottom three rows are the same four runs repeated, which is the game's ground.

4. Save the tile map.

**Done when** the Tile Map Editor shows the rooftops from `level1.txt`, three rows deep at the bottom with the two ground pits, and the raised blocks above.

## Step 4: put it in the level, delete the slab
<!-- bite: 6e4a2eb1-438f-4ab2-bdb2-312cebf38e80 -->

1. Drag `TM_Level1` into `L_RooftopRunner` as a **Paper Tile Map Actor**.
2. Lay it onto our plane: set its **Rotation Roll ($x$)** to $-90°$ so the map's local up points along world $+z$, and adjust its **Location** so tile $(0, 10)$ — bottom-left, file row 10 column 0 — has its centre at $(16, 0, 16)$, one tile in from the level's bottom-left corner. The quick check: Ada, standing at $(48, 0, 110)$, should rest with her feet at $z = 96$ on the top of file row 8.
3. Delete `TestFloor`. The sky cube from [[game-development/engines/unreal/02-your-first-level|lesson 02]] stays behind the tiles, their collision keeps Ada up.

Save and press **Play**. Ada stands on brown rooftops, jumps the one-tile steps, and falls into both pits — out of the world, which [[game-development/engines/unreal/10-goats|lesson 10]] turns into a respawn.

**Done when** Ada stands and jumps on the real rooftops, both pits drop her out of the level, and the tile map's bottom-left tile sits at the world origin corner.

## Worked example: from centimetres to tiles
<!-- bite: 4a926c80-623c-440f-bfb1-48a832c0f416 -->

The tile containing a point is found by dividing by the tile size and rounding down — on $x$ directly, and on $z$ from the top, because the map's rows are counted downwards from the sky while world $z$ counts up from the floor.

**Formula:** col $= \left\lfloor \dfrac{x}{32} \right\rfloor$, row from top $= \left\lfloor \dfrac{352 - z}{32} \right\rfloor$

**What we know:** point $(100, 0, 152)$ (200 cm below the level's top), tile size 32.

**What we want:** the tile containing that point $= ?$

$$\text{col} = \left\lfloor \frac{100}{32} \right\rfloor = 3, \qquad \text{row} = \left\lfloor \frac{352 - 152}{32} \right\rfloor = \left\lfloor \frac{200}{32} \right\rfloor = 6$$

So the point is in tile $(3, 6)$ — the same cell the pixel builds call $(100, 200)$. The same maths sizes the level: $40 \times 32 = 1280$ cm wide and $11 \times 32 = 352$ cm high, which is why the camera in [[game-development/engines/unreal/08-the-camera|lesson 08]] can be clamped to exactly those bounds.

![Level 1 as a 40 by 11 grid of 32 cm tiles; the point 100 across and 200 down from the top falls in tile 3, 6, and Ada starts in tile 1, 7](../../images/gd-level-grid.svg)

## Your project so far
<!-- bite: 9fab2206-10ba-4d18-b587-d44cfccb6a79 -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── level1.txt               the shared level, 40 × 11 (painting plan)
├── Config/
├── Source/
│   └── RooftopRunner/
│       └── AdaMover.h/.cpp    lesson 04's demonstration (unused in play)
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, TM_Level1 (Tile Map Actor), BP_Ada, CameraActor
    ├── Blueprints/
    │   └── BP_Ada             Character: capsule, running, jumping
    ├── Input/                 IA_Move, IA_Jump, IMC_Rooftop
    ├── Textures/
    │   └── T_RootTile         32 × 32 brown tile texture
    ├── TileSets/  (or Content root)
    │   └── TS_Rooftop         one tile (0) with full-tile collision
    ├── TileMaps/  (or Content root)
    │   └── TM_Level1          40 × 11, painted from level1.txt
    └── Materials/             M_Sky, M_Ada
```

The level is 1280 cm wide and the camera shows 640 — Ada is about to run off the edge of the view. Next lesson makes the camera follow her, clamped inside the level.

## Common pitfalls
<!-- bite: fe0502e3-fcc4-4574-b99c-7dd6d63fbefe -->

1. **Tiles draw, but Ada falls through them.** The tile has a picture but no collision: the collision box was never added to tile 0 in the tile set, or it was added with the tile's centre at a corner. The box must cover the whole $32 \times 32$ tile.
2. **The level is sideways or vertical.** The Tile Map Actor's Roll is $0$ or $+90°$, so the map's plane is not the $x$–$z$ plane, or it faces away. It needs $-90°$ about $x$; if it faces backwards (painted side away from the camera), use $+90°$ and mirror-check the painting instead.
3. **Everything is shifted by half a level.** The map Actor sits at its centre-origin placement while you assumed a corner origin. Align by the check that matters: tile $(0, 10)$ centred at $(16, 0, 16)$ and Ada's feet at $z = 96$.

## Check your understanding
<!-- bite: 37871111-343b-4b33-aa4e-4c61e1e47b7f -->

Try each one before you open the answer.

1. <!-- q: mcq id="099db776" -->
   Which tile of the 32 cm grid contains the point 100 cm across and 200 cm down from the top of the level?

   - [x] Tile $(3, 6)$ — column 3, row 6 from the top
   - [ ] Tile $(3, 4)$ — column 3, row 4 from the bottom
   - [ ] Tile $(6, 3)$
   - [ ] Tile $(100, 200)$

   <details><summary>Answer</summary>

   Column $= \lfloor 100 / 32 \rfloor = 3$; row from top $= \lfloor 200 / 32 \rfloor = 6$. (Counted from the bottom of an 11-row map that same tile is row $10 - 6 = 4$, which is why the formula states its direction.)

   </details>

2. <!-- q: mcq id="604d07ea" -->
   Why does painting stop at the `#` cells, leaving the `P`, `*` and `G` cells empty in the tile map?

   - [x] The file is a shared map: `#` means solid, and the rest are spawn and pickup markers placed as Actors in [[game-development/engines/unreal/10-goats|lesson 10]]
   - [ ] Paper2D cannot paint lettered tiles
   - [ ] TileMapLayer refuses non-`#` cells
   - [ ] The markers would draw over Ada

   <details><summary>Answer</summary>

   The file is one map shared with every build: `#` is geometry, the letters are where things *go*. Painting pictures for them now would also make them solid — a puff-puff you cannot walk through.

   </details>

3. <!-- q: open id="b88783c1" -->
   The level is 40 tiles wide and 11 tiles high, each 32 cm. What is its size in centimetres, and why does the camera (next lesson) care?

   <details><summary>Answer</summary>

   Model answer: $40 \times 32 = 1280$ cm wide and $11 \times 32 = 352$ cm high. The camera needs those bounds to clamp its view, so the 640-wide window never scrolls past either end of the level.

   </details>

## Before moving on
<!-- bite: 33812b42-48f3-47d2-b0e8-0e0cf4998510 -->

You're done when Ada stands and jumps on the real rooftops, both pits drop her out of the world, and you can name the level's size in centimetres from its tile count.

**Next:** [[game-development/engines/unreal/08-the-camera|The Camera]]. The level is 1280 cm wide and the view shows 640 — Ada is about to run off the edge of the screen.

## About this lesson
<!-- bite: ed2d24a0-35c2-4664-b35e-f98c8952d982 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so editor names may differ a little between versions. The tile maths is asserted by `scripts/diagrams/gamedev.py`, which draws the level grid.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
