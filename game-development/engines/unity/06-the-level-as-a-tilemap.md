---
id: c0a45cdc-cdbd-442c-a415-269d2397c8d8
---

# The Level as a TileMap

**One text file can hold the whole level.**

## Before you start
<!-- bite: 5cd122f7-b971-4754-8166-8e7bea2ea92c -->

You have [[game-development/engines/unity/05-jumping-that-feels-good|lesson 05]]'s project: Ada runs, jumps with coyote time and buffering, standing on the temporary invisible `TestFloor`. [[game-development/07-tile-maps|Core lesson 07]] explained levels as grids of tiles.

After this lesson you will be able to:

- build a `Tile` in code: one 32 × 32 sprite with grid colliders;
- read `level1.txt` as a TextAsset and place tiles with `SetTile()`;
- convert between pixel positions and tile coordinates — in y-up units this time — and say the level's size in metres' worth of units.

## What a Tilemap is
<!-- bite: 0fae2ecb-6281-40a4-b819-826826001167 -->

A **Tilemap** is a GameObject that paints a grid of tiles. Which tiles exist — their pictures, their size, and what collides — lives in the tile assets themselves. A tile can carry collision, so the floor Ada stands on is the tiles themselves, not a separate body per platform: a **TilemapCollider2D** on the Tilemap generates colliders from the tiles that ask for them.

You can paint a level in the editor: make tile assets from texture files, open the Tile Palette, then brush tiles onto the map. It is a fine way to work, and the result is the same Tilemap. These lessons build the level from `level1.txt` instead, for two reasons: the level is then the identical file Canvas, Pygame and raylib build from, so you can diff and compare builds; and it is a text file that versions in git next to the code. Painting is an editor skill you can add afterwards — nothing about Ada's script changes either way.

One axis flips from the Godot build: Unity's Tilemap is **y-up**. File row 0 is the *top* row of the level, so file row $r$ becomes cell $y = 10 - r$ (11 rows, 0–10). Forgetting the flip puts the level upside down — rooftops hanging from the sky.

The file is 40 tiles wide and 11 tiles high, and it's read when the game starts. It replaces the test floor, so Ada now runs and jumps on real rooftops, with pits to fall into.

## Terms used in this lesson
<!-- bite: ea22bab1-cd99-4e3f-925b-e99582b346ab -->

1. **Tilemap**: A Tilemap is the component on a GameObject that holds the painted grid. Each cell either is empty or shows one tile, and tiles whose collider type asks for it collide.
2. **Tile**: A Tile is the asset placed in a cell: a sprite to draw, and a collider type. `ColliderType.Grid` means "collide as a full cell square" — exactly a solid roof tile.
3. **Grid**: The Grid is the Tilemap's parent GameObject component: it defines the cell size (here 0.32 × 0.32 units, 32 px at 100 px per unit) and converts cells to world positions.
4. **TextAsset**: A TextAsset is Unity's import of a text file: drop `level1.txt` into `Assets` and its `.text` property is the file's contents at runtime, packed into builds.

## Step 1: get the level file
<!-- bite: 382ad427-831a-49d8-b2b5-67168e84902b -->

Download the shared level into the project's `Assets` folder — Unity imports it as a TextAsset named `level1`:

```bash
curl -o Assets/level1.txt https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/level1.txt
```

Run it in the project folder, or download the file in a browser and move it there. The file is 40 columns by 11 rows: `#` is solid roof, `*` puff-puff, `G` a goat, `F` the flag, `P` Ada's start, and `.` empty. This lesson places only the `#` tiles; the other markers get dealt with when they appear in the game.

**Done when** `level1` shows in the Project panel as a TextAsset.

## Step 2: add the Grid and Tilemap
<!-- bite: abd7fe3b-4d5a-4dea-8af8-2274cc657c4c -->

In `Main.unity`:

1. **GameObject → Create Empty**, rename it `Level`, and add a **Grid** component. Set its **Cell Size** to $(0.32,\ 0.32,\ 0)$ — 32 px tiles at 100 px per unit. Its Position stays $(0,0,0)$: cell $(0,0)$ is the level's bottom-left tile.
2. As a child of `Level`, create an empty GameObject named `Tilemap` and add a **Tilemap** component, then a **Tilemap Collider 2D** component (the collider-generating half — the Tilemap alone only draws).
3. Attach a script to `Level` — **Add Component → New script**, name it `LevelBuilder` — and set the Tilemap GameObject's **Layer** to **Ground**.

The script in the next step builds one tile in code and assigns placements at startup; the Tilemap component is the grid it fills. Tilemap Collider 2D on the Ground layer is what Ada's `IsTouchingLayers` test from [[game-development/engines/unity/05-jumping-that-feels-good|lesson 05]] will stand her on.

**Done when** the Hierarchy holds `Level` (Grid + LevelBuilder) with its `Tilemap` child, and running the game still works (an empty Tilemap draws nothing).

## Step 3: build the tile and place the level in code
<!-- bite: 8de15780-08cf-49b7-8acc-1b2792eec8cb -->

Replace `LevelBuilder.cs` with:

```csharp
using UnityEngine;
using UnityEngine.Tilemaps;

public class LevelBuilder : MonoBehaviour
{
    const int TileSizePx = 32;
    const int Rows = 11;

    public TextAsset levelFile;   // drag Assets/level1.txt here in the Inspector

    Tilemap _tilemap;

    void Awake()
    {
        _tilemap = GetComponentInChildren<Tilemap>();
        Tile roof = _make_roof_tile();
        string[] rows = levelFile.text.Trim().Split('\n');
        for (int y = 0; y < rows.Length; y++)
        {
            string row = rows[y].TrimEnd('\r');
            for (int x = 0; x < row.Length; x++)
            {
                if (row[x] == '#')
                {
                    // File row 0 is the top; Unity cells are y-up.
                    _tilemap.SetTile(new Vector3Int(x, Rows - 1 - y, 0), roof);
                }
            }
        }
    }

    Tile _make_roof_tile()
    {
        var texture = new Texture2D(TileSizePx, TileSizePx);
        var pixels = new Color32[TileSizePx * TileSizePx];
        for (int i = 0; i < pixels.Length; i++)
            pixels[i] = new Color32(89, 64, 46, 255);
        texture.SetPixels32(pixels);
        texture.Apply();
        var sprite = Sprite.Create(texture,
            new Rect(0, 0, TileSizePx, TileSizePx), new Vector2(0.5f, 0.5f), 100f);
        var tile = ScriptableObject.CreateInstance<Tile>();
        tile.sprite = sprite;
        tile.colliderType = Tile.ColliderType.Grid;   // collide as a full cell
        return tile;
    }
}
```

Read it in parts. `_make_roof_tile()` creates a 32 × 32 brown image, wraps it as a sprite, and makes a Tile from it whose collider type is Grid — solid over the whole cell, which is what a roof tile is. `Awake()` reads the level file, splits it into rows, and calls `SetTile(cell, tile)` for every `#`: file cell $(x, y)$ lands at Unity cell $(x,\ 10 - y)$ because the file is written top-row-first and Unity counts up. Awake, not Start, so the floor exists before the first physics step can drop Ada through an unbuilt level.

Then select `level1` in the Project panel and drag it onto the **Level File** slot in LevelBuilder's Inspector. Now delete the temporary floor: select `TestFloor` in `Main.unity` and delete the GameObject. Save the scene and press **Play**.

**Done when** Ada stands on brown roof tiles three rows deep along the bottom, the raised blocks and steps from `level1.txt` are there to jump on, and the two pits in the ground rows let her fall out of the world — nothing catches a fall yet, and dying in pits comes later with the game's lives.

## Worked example: from pixels to tiles
<!-- bite: 8fbf0676-d0a7-4ce8-9091-5d8494993925 -->

The tile containing a pixel is found by dividing by the tile size and rounding down — the same maths as every build, with Unity's y measured from the bottom.

**Formula:** tile $= \left(\left\lfloor \dfrac{x}{32} \right\rfloor, \left\lfloor \dfrac{352 - y_{\text{top}}}{32} \right\rfloor\right)$ in pixel terms

**What we know:** pixel $(100, 200)$ measured from the top-left (the shared level's convention), tile size 32.

**What we want:** the Unity tile containing that pixel $= ?$

**Put in the values:**

$$\left(\left\lfloor \frac{100}{32} \right\rfloor, \left\lfloor \frac{352 - 200}{32} \right\rfloor\right) = (3,\ 4)$$

So the pixel is in Unity cell $(3, 4)$ — column 3, and 152 px up from the bottom, which is the 5th cell from the bottom (cell 4). In file terms that is row $10 - 4 = 6$, the same row the Godot build calls $(3, 6)$ from the top. The same maths sizes the level: $40 \times 32 = 1280$ px $= 12.8$ units wide and $11 \times 32 = 352$ px $= 3.52$ units high — exactly the viewport height, and twice its width, which the camera needs next lesson.

## Your project so far
<!-- bite: 5d10aa67-e493-4feb-bcc5-a044226fc688 -->

```text
rooftop-runner/
├── Assets/level1.txt          the shared 40 × 11 level (TextAsset)
├── Assets/Scenes/Main.unity
│   ├── Main Camera
│   ├── Level (Grid 0.32, LevelBuilder.cs)
│   │   └── Tilemap (Tilemap + Tilemap Collider 2D, Ground layer)
│   └── Player (instance)
├── Assets/Prefabs/Player.prefab
└── Assets/PlayerController.cs   run, jump; TestFloor deleted
```

## Common pitfalls
<!-- bite: f89eec83-b2dc-4dda-8113-555685af257b -->

1. **Tiles draw, but Ada falls through them.** The tile has a picture but its collider type is None, or the Tilemap has no Tilemap Collider 2D. A drawn tile is not automatically a solid tile: `ColliderType.Grid` plus the collider component is the pair.
2. **The level is upside down.** The $10 - y$ flip was dropped: file row 0 (the top of the level, mostly empty sky) landed at Unity cell $y = 0$, and the ground rows hang from the top of the screen. Unity counts up from the bottom-left; the file counts down from the top-left.
3. **Nothing appears and the Console reports a null reference.** `levelFile` was never dragged into the Inspector slot, so `levelFile.text` throws in `Awake`. A public field is a promise the Inspector must keep.

## Check your understanding
<!-- bite: 1909dcf1-2fce-44ff-a07d-5f4e3b430d21 -->

Try each one before you open the answer.

1. <!-- q: mcq id="85ec039e" -->
   Which Unity cell contains the pixel 100 px from the left and 200 px from the top of the 352 px-high level?

   - [x] $(3, 4)$
   - [ ] $(3, 6)$
   - [ ] $(6, 3)$
   - [ ] $(100, 200)$

   <details><summary>Answer</summary>

   $\left(\lfloor 100/32 \rfloor, \lfloor (352-200)/32 \rfloor\right) = (3, 4)$: 100 px is in the fourth column, and 200 px from the top is 152 px from the bottom — the fifth cell up. $(3,6)$ is the same cell numbered from the top, as Godot numbers it.

   </details>

2. <!-- q: mcq id="8ad39013" -->
   `Awake()` only places tiles where the character is `#`. Why?

   - [x] Only `#` is solid roof in this lesson; `*`, `G`, `F` and `P` are markers handled when those objects are built
   - [ ] `SetTile()` can only be called 40 times a row
   - [ ] The other characters are not valid in a text file
   - [ ] Tilemap refuses non-`#` cells

   <details><summary>Answer</summary>

   The file is a shared map: `#` means solid, and the rest are spawn and pickup markers for later lessons. Placing a tile picture for them now would also make them solid (with grid colliders), which they are not.

   </details>

3. <!-- q: open id="0a8b9a61" -->
   The level is 40 tiles wide and 11 tiles high, each 32 px. What is its size in world units, and why does the camera (next lesson) care?

   <details><summary>Answer</summary>

   Model answer: $40 \times 32 = 1280$ px $= 12.8$ units wide and $11 \times 32 = 352$ px $= 3.52$ units high at 100 px per unit. The camera needs those bounds to confine its view (the Cinemachine confiner next lesson), so the view never scrolls past the level's edges into empty space.

   </details>

## Before moving on
<!-- bite: 90580929-98a5-4380-ac7d-4d0e3e695f2c -->

You're done when Ada stands and jumps on the real rooftops, both pits drop her out of the world, and you can convert a top-left pixel to a Unity cell without looking.

**Next:** [[game-development/engines/unity/07-the-camera|The Camera]]. The level is 12.8 units wide and the viewport shows 6.4 — Ada is about to run off the edge of what the player can see.

## About this lesson
<!-- bite: 616f4453-4dee-468a-9879-9b7bbdfeb77c -->

- **Not run yet:** written from memory of Unity 6 and not run, so menu names may differ a little between versions. The tile maths is asserted by `scripts/diagrams/gamedev.py`.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
