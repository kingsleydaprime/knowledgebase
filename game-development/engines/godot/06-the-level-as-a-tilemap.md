---
id: 5ff130fa-f2a5-4476-8393-979dbfbdee2e
---

# The Level as a TileMap

**A tile map draws a whole level out of a few small squares.**

## Before you start
<!-- bite: 0c6f39c5-1ab7-4dbd-b8f3-6dc8fad8b9cf -->

You have [[game-development/engines/godot/05-jumping-that-feels-good|lesson 05]]'s project: Ada runs, jumps with coyote time and buffering, on the temporary invisible `TestFloor`. [[game-development/07-tile-maps|Core lesson 07]] explained levels as grids of tiles.

After this lesson you will be able to:

- build a `TileSet` in code: one 32 × 32 atlas tile with a full-tile physics polygon;
- read `level1.txt` with `FileAccess` and place tiles with `set_cell()`;
- convert between pixel positions and tile coordinates, and say the level's pixel size.

## What a TileMapLayer is
<!-- bite: e90a67af-a92c-4eda-88fd-8240019cab8b -->

A `TileMapLayer` is a node that paints a grid of tiles. Which tiles exist — their pictures, their size, and what collides — lives in a separate resource, the **TileSet**. A tile can carry physics shapes, so the floor Ada stands on is the tiles themselves, not a separate body per platform.

You can paint a level in the editor: make a TileSet from texture files, then brush tiles onto the layer. It is a fine way to work, and the result is the same node and the same TileSet. These lessons build the level from `level1.txt` instead, for two reasons: the level is then the identical file Canvas, Pygame and raylib build from, so you can diff and compare builds; and it is a text file Godot can version in git next to the code. Painting is an editor skill you can add afterwards — nothing about Ada's script changes either way.

The file is 40 tiles wide and 11 tiles high, and it's read when the game starts. It replaces the test floor, so Ada now runs and jumps on real rooftops, with pits to fall into.

## Terms used in this lesson
<!-- bite: 2cf05396-f205-44bf-8548-e6d85fbc732f -->

1. **TileMapLayer**: A TileMapLayer is the node in the scene that holds the painted grid. Each cell either is empty or shows one tile from its TileSet, and solid tiles collide.
2. **TileSet**: A TileSet is the resource that defines the tile size, the tile pictures, and the physics layers. One TileSet can back many TileMapLayers.
3. **Atlas source**: An atlas source is one texture image cut into a grid of tiles. Our texture is a single 32 × 32 square, so the only tile is atlas coordinate $(0, 0)$.
4. **Physics layer**: A physics layer in a TileSet is a numbered slot (here layer 0) whose collision polygons are the shapes solid tiles get. The polygon points are written relative to the tile's centre, so a full tile is $(-16, -16)$ to $(16, 16)$.

## Step 1: get the level file
<!-- bite: 2b4c07d6-c94f-447d-a7a2-bbd25c1b9c30 -->

Download the shared level into the project root — the editor's FileSystem panel should show it beside `main.tscn`:

```bash
curl -o level1.txt https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/level1.txt
```

Run it in the project folder, or download the file in a browser and move it there, then click the FileSystem panel's refresh. The file is 40 columns by 11 rows: `#` is solid roof, `*` puff-puff, `G` a goat, `F` the flag, `P` Ada's start, and `.` empty. This lesson places only the `#` tiles; the other markers get dealt with when they appear in the game.

**Done when** `level1.txt` is visible in the FileSystem panel.

## Step 2: add the TileMapLayer node
<!-- bite: 0f0ce2b3-e9af-4ca2-b634-f1f67874715a -->

In `main.tscn`, add a **TileMapLayer** child of `Main`, below `Sky` in the tree so tiles draw over the sky but under Ada. Its TileSet is empty for now — the script in the next step builds one in code and assigns it at startup.

**Done when** `main.tscn` holds a `TileMapLayer` node and running the game still works (an empty layer draws nothing).

## Step 3: build the tile set and place the level in code
<!-- bite: a842367f-9c6f-43af-94d2-c0cc991273ae -->

Attach a script to the `Main` root (path `main.gd`) and replace it with the whole file:

```gdscript
extends Node2D

const TILE_SIZE := 32

func _ready() -> void:
	var tiles := $TileMapLayer as TileMapLayer
	tiles.tile_set = _make_tile_set()
	_place_level(tiles)

func _make_tile_set() -> TileSet:
	var image := Image.create_empty(TILE_SIZE, TILE_SIZE, false, Image.FORMAT_RGBA8)
	image.fill(Color(0.35, 0.25, 0.18))
	var texture := ImageTexture.create_from_image(image)

	var source := TileSetAtlasSource.new()
	source.texture = texture
	source.texture_region_size = Vector2i(TILE_SIZE, TILE_SIZE)
	source.create_tile(Vector2i(0, 0))

	var tile_set := TileSet.new()
	tile_set.tile_size = Vector2i(TILE_SIZE, TILE_SIZE)
	tile_set.add_physics_layer(0)
	tile_set.add_source(source, 0)

	var data := source.get_tile_data(Vector2i(0, 0), 0)
	data.add_collision_polygon(0)
	data.set_collision_polygon_points(0, 0, PackedVector2Array([
		Vector2(-16, -16), Vector2(16, -16),
		Vector2(16, 16), Vector2(-16, 16)
	]))
	return tile_set

func _place_level(tiles: TileMapLayer) -> void:
	var text := FileAccess.get_file_as_string("res://level1.txt")
	var rows := text.strip_edges().split("\n")
	for y in rows.size():
		var row: String = rows[y]
		for x in row.length():
			if row[x] == "#":
				tiles.set_cell(Vector2i(x, y), 0, Vector2i(0, 0))
```

Read it in parts. `_make_tile_set()` creates a 32 × 32 brown image, wraps it as a texture, and makes it an atlas with one tile at $(0, 0)$. The tile gets one physics polygon on layer 0 covering the whole tile — points are relative to the tile centre, so a full tile runs from $(-16, -16)$ to $(16, 16)$. `_place_level()` reads the level file, splits it into rows, and calls `set_cell(coords, source_id, atlas_coords)` for every `#`: cell $(x, y)$ gets tile $(0, 0)$ from source 0. `_ready()` runs both when the main scene starts.

Now delete the temporary floor: select `TestFloor` in `main.tscn` and delete the node. Save everything and press **F5**.

**Done when** Ada stands on brown roof tiles three rows deep, the raised blocks and steps from `level1.txt` are there to jump on, and the two pits in the ground rows let her fall out of the world — nothing catches a fall yet, and dying in pits comes later with the game's lives.

## Worked example: from pixels to tiles
<!-- bite: 30e0634b-0994-4648-b728-485e3fe96363 -->

The tile containing a pixel is found by dividing by the tile size and rounding down.

**Formula:** tile $= \left(\left\lfloor \dfrac{x}{32} \right\rfloor, \left\lfloor \dfrac{y}{32} \right\rfloor\right)$

**What we know:** pixel $(100, 200)$, tile size 32.

**What we want:** the tile containing that pixel $= ?$

**Put in the values:**

$$\left(\left\lfloor \frac{100}{32} \right\rfloor, \left\lfloor \frac{200}{32} \right\rfloor\right) = (3, 6)$$

So pixel $(100, 200)$ is in tile $(3, 6)$. The same maths sizes the level: $40 \times 32 = 1280$ px wide and $11 \times 32 = 352$ px high — exactly the viewport height, and twice its width, which the camera needs next lesson.

![Level 1 as a 40 by 11 grid of 32 px tiles; pixel 100, 200 falls in tile 3, 6, and Ada starts in tile 1, 7](../../images/gd-level-grid.svg)

## Your project so far
<!-- bite: 9374e321-3788-425c-ba15-57b20a1c43e8 -->

```text
rooftop-runner/
├── project.godot
├── level1.txt          the shared 40 × 11 level
├── main.tscn           Main (main.gd) → Sky, TileMapLayer, Player
├── main.gd             builds the TileSet and places the # tiles at startup
├── player.tscn         Player → Body, CollisionShape2D
└── player.gd           run, jump; TestFloor deleted
```

## Common pitfalls
<!-- bite: 15d8d909-3695-438f-ae1d-f2a1da5fa39a -->

1. **Tiles draw, but Ada falls through them.** The tile has a picture but no collision: the physics polygon was not added, or its points were written from a corner $(0, 0)$ to $(32, 32)$ instead of around the centre. A drawn tile is not automatically a solid tile.
2. **The level never appears and the Output reports a file error.** `level1.txt` is not in the project root, so `res://level1.txt` does not resolve. The file must sit beside `main.tscn` in the FileSystem panel.
3. **Cells placed with source $-1$ show nothing.** `set_cell` with the default source id $-1$ clears a cell instead of filling it. The source was added with id override 0, so the call passes 0 explicitly.

## Check your understanding
<!-- bite: 06fd1b43-2fbe-4447-bada-63f6538bbc0e -->

Try each one before you open the answer.

1. <!-- q: mcq id="ddf75622" -->
   Which tile of the 32 px grid contains pixel $(100, 200)$?

   - [x] $(3, 6)$
   - [ ] $(6, 3)$
   - [ ] $(100, 200)$
   - [ ] $(3, 200)$

   <details><summary>Answer</summary>

   $\left(\lfloor 100/32 \rfloor, \lfloor 200/32 \rfloor\right) = (3, 6)$: 100 px is in the fourth column of tiles, 200 px in the seventh row.

   </details>

2. <!-- q: mcq id="92215c60" -->
   `_place_level()` only places cells where the character is `#`. Why?

   - [x] Only `#` is solid roof in this lesson; `*`, `G`, `F` and `P` are markers handled when those objects are built
   - [ ] `set_cell()` can only be called 40 times a row
   - [ ] The other characters are not valid in a text file
   - [ ] TileMapLayer refuses non-`#` cells

   <details><summary>Answer</summary>

   The file is a shared map: `#` means solid, and the rest are spawn and pickup markers for later lessons. Placing a tile picture for them now would also make them solid, which they are not.

   </details>

3. <!-- q: open id="4e47d97c" -->
   The level is 40 tiles wide and 11 tiles high, each 32 px. What is its size in pixels, and why does the camera (next lesson) care?

   <details><summary>Answer</summary>

   Model answer: $40 \times 32 = 1280$ px wide and $11 \times 32 = 352$ px high. The camera needs those pixel bounds to set its limits, so the view never scrolls past the level's edges into empty space.

   </details>

## Before moving on
<!-- bite: 2a4eadaa-dd78-445e-8bc2-093ace8fa7ef -->

You're done when Ada stands and jumps on the real rooftops, both pits drop her out of the world, and you can name the level's pixel size from its tile counts.

**Next:** [[game-development/engines/godot/07-the-camera|The Camera]]. The level is 1280 px wide and the viewport shows 640 — Ada is about to run off the edge of what the player can see.

## About this lesson
<!-- bite: a0df9016-77d5-4520-9797-49affff29e00 -->

- **Not run yet:** written from memory of Godot 4 and not run, so menu names may differ a little between versions. The tile maths is asserted by `scripts/diagrams/gamedev.py`.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
