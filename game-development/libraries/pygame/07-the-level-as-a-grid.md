---
id: deec2d4f-ee2f-4cd8-9975-e8eb531aec93
---

# The Level as a Grid

**A tile map is a level written as rows of text: one character per tile, `#` for solid rooftop, `.` for empty sky.**

## Before you start
<!-- bite: fc057690-50dd-4b97-aaf9-2d8001a58619 -->

You have [[game-development/libraries/pygame/06-running-and-gravity|Running and Gravity]]: Ada runs, jumps and lands on a flat floor at $y = 288$. Read [[game-development/07-tile-maps|Tile Maps]], which explains the grid, the pixel-to-tile maths, and why the sides of the map behave as walls.

After this lesson you will be able to:

- download the level file into the project and load it with `pathlib`;
- parse it into a `Level` and look tiles up by tile or pixel coordinates;
- draw every rooftop tile and the puff-puff from the text, with no coordinates written by hand.

## What a tile map is
<!-- bite: 2a0a951a-f00c-4755-9409-a88b71d5bb6b -->

How do you write a level down? Ada runs over a flat line at $y = 288$. The real level is 40 tiles wide and 11 tall, with rooftops, gaps, puff-puff to collect, a goat, a flag and her starting point — all in one text file you can edit in any editor. Now we load it, answers questions about it, and draws it. Colliding with it is [[game-development/libraries/pygame/08-collisions-1|lesson 08]]–[[game-development/libraries/pygame/09-collisions-2|lesson 09]].

## Terms used in this lesson
<!-- bite: eaf5928f-950e-47ca-a628-33c125f3810b -->

1. **Tile**: A tile is one square cell of the grid, 32 × 32 pixels in this game. The window is $640 / 32 = 20$ tiles across and $352 / 32 = 11$ down, which is why the window height is 352 and not a rounder number.
2. **Grid coordinates**: Grid coordinates (`tx`, `ty`) count tiles from the top-left: tile $(0, 0)$ is the first character of the first row, and its pixels span $x = 0$ to $31$, $y = 0$ to $31$.
3. **Solid**: A tile is solid if Ada cannot pass through it. In this level: exactly the `#` tiles — and, by the rules in `tile_at`, the columns outside the left and right edges of the map.

## Where we stopped
<!-- bite: 1881d808-b199-48ff-b678-11e89e83b691 -->

Ada runs and jumps on a flat floor line at $y = 288$, drawn as one brown strip across the bottom.

## Step 1: get the level
<!-- bite: df6a2b44-1bc0-44f3-b5c4-17040d88bf0e -->

From the project folder:

```bash
mkdir levels
curl -o levels/level1.txt https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/level1.txt
```

(On Windows the same `curl` works in Windows Terminal and modern PowerShell; in an old PowerShell without it, open the link in a browser and Save-as `levels\level1.txt`.)

The file is 11 rows of 40 characters. `#` is rooftop, `.` is sky, `*` is puff-puff, `P` is Ada's start, `G` is a goat's home, `F` is the flag:

![Level 1 as a 40 by 11 grid of 32 px tiles, with rooftops, puff-puff, a goat, the flag and Ada's start; pixel (100, 200) is in tile (3, 6)](../../images/gd-level-grid.svg)

Look at the bottom three rows: rooftops with two gaps. Ada will fall through those gaps in [[game-development/libraries/pygame/08-collisions-1|lesson 08]]. Until then she is still held up by the flat floor — she will visually sink 32 px into the top rooftop row, and [[game-development/libraries/pygame/08-collisions-1|lesson 08]] is exactly the fix.

## Step 2: the module
<!-- bite: 375750c9-60dd-486d-b8ea-a7797480830e -->

Make `level.py`:

```python
# The level is a grid of 32-pixel tiles, written as text.
from dataclasses import dataclass

TILE = 32


@dataclass
class Level:
    rows: list[str]
    cols: int
    height: int


def parse_level(text: str) -> Level:
    rows = [row.strip() for row in text.strip().splitlines()]
    cols = len(rows[0])
    for row in rows:
        if len(row) != cols:
            raise ValueError(f"every row needs {cols} tiles, one has {len(row)}")
    return Level(rows=rows, cols=cols, height=len(rows))


def to_tile(px: float) -> int:
    """Which tile a pixel coordinate falls in (floor division rounds down,
    including for negative pixels, which is what the walls rely on)."""
    return int(px // TILE)


def tile_at(level: Level, tx: int, ty: int) -> str:
    if tx < 0 or tx >= level.cols:
        return "#"          # the sides are walls
    if ty < 0 or ty >= level.height:
        return "."          # open sky above, a drop below
    return level.rows[ty][tx]


def is_solid(level: Level, tx: int, ty: int) -> bool:
    return tile_at(level, tx, ty) == "#"


def find_tiles(level: Level, kind: str) -> list[tuple[int, int]]:
    """Every tile of one kind, as (tx, ty): the start, the puff-puff, the goats."""
    found = []
    for ty, row in enumerate(level.rows):
        for tx, ch in enumerate(row):
            if ch == kind:
                found.append((tx, ty))
    return found
```

Three rules to notice, because [[game-development/libraries/pygame/08-collisions-1|lesson 08]]–[[game-development/libraries/pygame/09-collisions-2|lesson 09]] lean on all of them:

- **Rows first:** `rows[ty][tx]`. Swapping them is the classic tile-map bug; everything still "works" and the level comes out transposed.
- **Outside is defined, not an error:** left and right of the map are walls (`"#"`), above the map is sky, below it is a drop (`"."`). Ada can never leave the level sideways, and pits are lethal by falling out of the world, not by hitting an exception.
- **Ragged rows are refused at load.** A row one character short fails loudly here, at startup, instead of silently shifting every tile after it. `strip()` on each row also eats a stray `\r` from a level saved with Windows line endings.

## Step 3: draw the level
<!-- bite: 6c6ef0eb-1628-4ba0-9491-b9acbdd9204a -->

In `main.py`, load the level once and draw from it:

```python
from pathlib import Path

from level import TILE, find_tiles, is_solid, parse_level

level = parse_level(
    (Path(__file__).parent / "levels" / "level1.txt").read_text(encoding="utf-8")
)
```

(`Path(__file__).parent` is the project folder wherever you run the game from — without it, launching from a different working directory breaks the load with a confusing `FileNotFoundError`.)

Then replace the rooftop-strip drawing with the tiles. In the draw part of the frame loop:

```python
screen.fill(SKY)
for ty in range(level.height):
    for tx in range(level.cols):
        if is_solid(level, tx, ty):
            pygame.draw.rect(screen, ROOF, (tx * TILE, ty * TILE, TILE, TILE))
for tx, ty in find_tiles(level, "*"):
    pygame.draw.rect(screen, PUFF, (tx * TILE + 8, ty * TILE + 8, 16, 16))
```

with the colour defined at the top of `main.py` next to the others: `PUFF = (250, 204, 21)` (yellow, inset 8 px in its tile so it reads as a collectable, not a tile).

**Done when** the window shows the left half of level 1 — 20 of its 40 columns, since the window is 20 tiles wide and the camera does not exist yet: rooftops with two gaps, floating platforms, and yellow puff-puff squares on them. Ada still floats on her old flat floor line, sunk into the rooftops; collisions come in [[game-development/libraries/pygame/08-collisions-1|lesson 08]].

## Step 4: test it
<!-- bite: bc35da23-41c4-46f7-91ad-a2cf7ab17806 -->

Make `test_level.py` with a small fixture level in the test (so the test needs no file):

```python
import unittest

from level import find_tiles, is_solid, parse_level, tile_at, to_tile

FIXTURE = "..*..\n#*..*\n#####"


class TestLevel(unittest.TestCase):
    def test_shape(self):
        level = parse_level(FIXTURE)
        self.assertEqual((level.cols, level.height), (5, 3))

    def test_to_tile_rounds_down(self):
        self.assertEqual(to_tile(100), 3)       # 100 // 32
        self.assertEqual(to_tile(0), 0)
        self.assertEqual(to_tile(-1), -1)       # floor, not truncation

    def test_outside_the_map(self):
        level = parse_level(FIXTURE)
        self.assertEqual(tile_at(level, -1, 1), "#")    # sides are walls
        self.assertEqual(tile_at(level, 99, 1), "#")
        self.assertEqual(tile_at(level, 2, -1), ".")    # sky above
        self.assertEqual(tile_at(level, 2, 99), ".")    # a drop below
        self.assertTrue(is_solid(level, 0, 2))
        self.assertFalse(is_solid(level, 0, 0))

    def test_find(self):
        level = parse_level(FIXTURE)
        self.assertEqual(find_tiles(level, "*"), [(2, 0), (1, 1), (4, 1)])

    def test_ragged_rows_refused(self):
        with self.assertRaises(ValueError):
            parse_level("####\n##")


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_level -v`, and also check the real file loads:

```bash
python -c "from level import parse_level; from pathlib import Path; l = parse_level(Path('levels/level1.txt').read_text()); print(l.cols, l.height)"
```

**Done when** the five tests pass and the one-liner prints `40 11`.

## Your project so far
<!-- bite: d77d09a4-3d30-4660-8723-99a53190b082 -->

```text
rooftop-runner/
├── levels/level1.txt
├── main.py             draws the level's tiles and puff-puff from the text file
├── level.py            parse, to_tile, tile_at, is_solid, find_tiles
├── player.py, input.py, loop.py
└── test_loop.py, test_input.py, test_player.py, test_level.py
```

## Common pitfalls
<!-- bite: 808e1d07-439c-4b1f-b22a-c16a508a820c -->

1. **`rows[tx][ty]`.** Rows come first: `rows[ty][tx]`. The transposed version compiles, runs, and draws a level nobody designed.
2. **Pixels where tiles belong.** `tile_at(level, x, y)` with pixel coordinates instead of `to_tile(x)` first returns answers for the wrong cells, worst near the right edge where the outside-wall rule kicks in 32× too early.
3. **Paths relative to wherever you launched from.** `Path("levels/level1.txt")` breaks when you run `python /path/to/main.py` from another folder. Anchor to `Path(__file__).parent`.
4. **Drawing all 440 tiles every frame forever.** Fine at this size; [[game-development/libraries/pygame/18-performance|lesson 18]] draws only what is on screen. Note it, do not optimise it yet.

## Check your understanding
<!-- bite: 9f774058-7a97-4a61-b5a4-d5c59be7a15c -->

1. <!-- q: exact id="97895351" answer="3" -->
   `TILE` is 32. Using `to_tile`'s rule, in which tile column does pixel $x = 100$ fall?

   <details><summary>Answer</summary>

   **Formula:** $tx = \lfloor px / \text{TILE} \rfloor$. **What we know:** $px = 100$, $\text{TILE} = 32$. $100 // 32 = \mathbf{3}$ (tiles 3 spans pixels 96–127).

   </details>

2. <!-- q: exact id="f77bbced" answer="#" -->
   With this game's rules, what does `tile_at(level, -1, 3)` return?

   <details><summary>Answer</summary>

   `"#"`: any $tx$ outside $[0, \text{cols})$ is a wall, so Ada can never walk off the side of the level.

   </details>

3. <!-- q: exact id="83f28106" answer="3" -->
   A level's text is these three rows: `..*..`, `#*..*`, `#####`. How many tiles does `find_tiles(level, "*")` return?

   <details><summary>Answer</summary>

   **3**: one `*` in the first row and two in the second.

   </details>

## Before moving on
<!-- bite: 11a12390-a48c-47fb-b6b2-7c0bb6c25818 -->

You're done when level 1 is drawn from the text file, the tests pass, the real file reports 40 × 11, and you can say what `tile_at` returns above, below, and beside the map.

**Next:** [[game-development/libraries/pygame/08-collisions-1|Collisions 1: Boxes That Overlap]]. Ada still ignores the tiles and falls through the gaps in spirit if not in code. First we need to know when two boxes touch.

## About this lesson
<!-- bite: 3834d2b6-4540-4f61-beec-5fb86464c610 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/07-the-level-as-a-grid/index|Canvas and Three.js 06]] with the same level and numbers.
- **Written:** 2026-12-12.
