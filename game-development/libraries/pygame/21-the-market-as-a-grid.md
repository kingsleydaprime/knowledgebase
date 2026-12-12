---
id: cd712cf4-02a6-49c1-aa33-2e7c9f7034f0
---

# The Market as a Grid

**The market is 12 by 10 cells of text: 63 stalls, five shopping-list items, Ada, a goat and an exit, all placed by characters in one file.** Where Rooftop Runner's level was a picture Ada runs across, this grid is the world she is *inside* — the raycaster casts into exactly these rows, and later lessons pathfind on them. One cell is one unit here; the Three.js market's cells are 2 m, and a raycaster only ever measures in cells.

## Before you start
<!-- bite: 2e104f71-13b2-4bde-a804-3fe8d04f18ca -->

You have [[game-development/libraries/pygame/20-into-3d-casting-rays|Into 3D: Casting Rays]]: rays stopping on the faces of a 5-by-5 sketch grid. The parsing is the same shape as [[game-development/libraries/pygame/07-the-level-as-a-grid|The Level as a Grid]], one lesson's worth of new questions — *where* things start, and what a position between cells means.

After this lesson you will be able to:

- read `market.txt` into stalls, items, Ada, the goat and the exit;
- convert a cell to the point at its centre, and a point back to its cell;
- ask "is this cell blocked?" including off the edge of the map.

## Terms used in this lesson
<!-- bite: f398318f-8727-4665-8aaf-0aa1615984b2 -->

1. **Cell**: A cell is one square of the grid, addressed by column and row counting from the top-left: Ada's `P` is cell $(1, 1)$, the exit `E` is $(5, 9)$.
2. **Centre**: A cell's centre is the point in the middle of the square, $(col + 0.5,\ row + 0.5)$. Ada starts at $(1.5, 1.5)$ — cell coordinates are integers, positions never are.
3. **Blocked**: A cell is blocked if Ada (or a ray, or a goat) cannot enter it: a stall `#`, or any cell outside the map.

## Where we stopped
<!-- bite: 87c10cd9-56b7-4477-a475-23bbfe7218b9 -->

Rays fan out over a hand-typed 5-by-5 grid in the debug view. The real market replaces the sketch.

## Step 1: get the map
<!-- bite: fa687bf3-d287-4610-b3f8-8ee4c9cbaf89 -->

From the project folder:

```bash
curl -o market.txt https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/market.txt
```

![The Market Maze map from above: 12 by 10 cells, stalls in brown, five shopping-list items, Ada top-left, a goat, and the exit at the bottom](../../images/gd3-market-map.svg)

`#` is a stall, `.` a walkway, `P` Ada, `G` a goat, `E` the exit, and T, Y, O, R and F the tomatoes, yam, onions, rice and fish.

## Step 2: the module
<!-- bite: 16804670-7ea0-47dc-a9db-3f6ff6da7ab4 -->

Make `market.py`:

```python
# The market map: text into stalls, items and starts. One cell is one unit here
# (the Three.js market's cells are 2 m; a raycaster only ever sees cells).
import math
from dataclasses import dataclass, field

ITEM_NAMES = {"T": "tomatoes", "Y": "yam", "O": "onions", "R": "rice", "F": "fish"}


@dataclass
class Market:
    rows: list
    cols: int
    stalls: list = field(default_factory=list)    # [(col, row), ...]
    items: list = field(default_factory=list)     # [(code, col, row), ...]
    ada: tuple = (0, 0)
    goats: list = field(default_factory=list)
    exit: tuple = (0, 0)


def parse_market(text: str) -> Market:
    rows = [line.strip() for line in text.strip().split("\n")]
    cols = len(rows[0])
    m = Market(rows, cols)
    for row, line in enumerate(rows):
        if len(line) != cols:
            raise ValueError(f"row {row} is {len(line)} wide, not {cols}")
        for col, ch in enumerate(line):
            if ch == "#":
                m.stalls.append((col, row))
            elif ch in ITEM_NAMES:
                m.items.append((ch, col, row))
            elif ch == "P":
                m.ada = (col, row)
            elif ch == "G":
                m.goats.append((col, row))
            elif ch == "E":
                m.exit = (col, row)
    return m


def centre(cell) -> tuple:
    col, row = cell
    return col + 0.5, row + 0.5


def cell_at_pos(x, y) -> tuple:
    return math.floor(x), math.floor(y)


def blocked(m: Market, col: int, row: int) -> bool:
    # Outside the map counts as a stall, so nothing walks off the edge.
    if row < 0 or row >= len(m.rows) or col < 0 or col >= m.cols:
        return True
    return m.rows[row][col] == "#"
```

`parse_market` refuses a ragged row instead of guessing: a map edited by hand with one short line would otherwise shift every later row's meaning silently. The counts it finds in the real file: 63 stalls, items T at $(10, 1)$, Y at $(1, 5)$, O at $(10, 5)$, R at $(5, 7)$ and F at $(1, 8)$, Ada $(1, 1)$, one goat at $(9, 7)$, exit $(5, 9)$.

## Step 3: draw the market from above
<!-- bite: 577e1811-214c-4f23-a482-3cd047f05847 -->

Replace the sketch grid in `main.py` with the loaded map, still drawn from above — the raycaster's world, so you can check the parse against the picture:

```python
from pathlib import Path

from market import ITEM_NAMES, centre, parse_market

market = parse_market(Path("market.txt").read_text())
CELL = 48
ITEM_COLOURS = {"T": (220, 38, 38), "Y": (161, 98, 7), "O": (168, 85, 247),
                "R": (245, 245, 244), "F": (56, 189, 248)}

# instead of the GRID loop and the five rays:
for row, line in enumerate(market.rows):
    for col, ch in enumerate(line):
        if ch == "#":
            pygame.draw.rect(screen, (180, 83, 9), (col * CELL, row * CELL, CELL, CELL))
for code, col, row in market.items:
    cx, cy = centre((col, row))
    pygame.draw.circle(screen, ITEM_COLOURS[code], (round(cx * CELL), round(cy * CELL)), 10)
for cell, colour in ((market.ada, (37, 99, 235)), (market.goats[0], (229, 231, 235)), (market.exit, (5, 150, 105))):
    cx, cy = centre(cell)
    pygame.draw.circle(screen, colour, (round(cx * CELL), round(cy * CELL)), 14)
```

The window from lesson 20 is 640×480 and the market at 48 px a cell is $12 \times 48$ by $10 \times 48$ = 576×480, so it fills the window with a margin on the right. Ada is the blue dot top-left, the goat the white one lower right, the exit the green one at the bottom.

**Done when** the stalls match the map, the five coloured items sit on their walkways, and Ada, the goat and the exit are where the characters are.

## Step 4: test it
<!-- bite: 2295f6de-16e6-49d8-ac28-c4858a70e24d -->

Make `test_market.py`:

```python
import unittest

from market import blocked, centre, parse_market

TEXT = open("market.txt").read()


class TestMarket(unittest.TestCase):
    def setUp(self): self.m = parse_market(TEXT)

    def test_counts(self):
        self.assertEqual((self.m.cols, len(self.m.rows)), (12, 10))
        self.assertEqual(len(self.m.stalls), 63)
        self.assertEqual(len(self.m.items), 5)

    def test_starts(self):
        self.assertEqual(self.m.ada, (1, 1))
        self.assertEqual(self.m.goats, [(9, 7)])
        self.assertEqual(self.m.exit, (5, 9))

    def test_centre_and_blocked(self):
        self.assertEqual(centre(self.m.ada), (1.5, 1.5))
        self.assertEqual(centre((10, 1)), (10.5, 1.5))
        self.assertTrue(blocked(self.m, 0, 0))
        self.assertFalse(blocked(self.m, 1, 1))
        self.assertTrue(blocked(self.m, -1, 1))
```

Run `python -m unittest test_market -v`.

**Done when** the counts, the starts and the two centre conversions all pass — 63 stalls is the number to trust, because it is also what the Canvas market builds.

## Your project so far
<!-- bite: 9984362c-68ba-44c3-ad68-a3495aa96850 -->

```text
market-maze-pygame/
├── main.py             draws the parsed market from above
├── market.py           parse_market, centre, cell_at_pos, blocked
├── rays.py             from lesson 20
├── market.txt          the market, 12 by 10
└── test_rays.py, test_market.py
```

## Common pitfalls
<!-- bite: e871aec3-ca0b-4399-b5c0-a7d313ab5f53 -->

1. **Mixing cells and positions.** `ada` is the cell $(1, 1)$; Ada *stands* at $(1.5, 1.5)$. The raycaster, the mover and the goat all work in positions; only the map questions work in cells. `centre` and `cell_at_pos` are the only two conversions — use them, don't add 0.5 inline in three places.
2. **Letting the edge be open.** A rally of `blocked` calls with no outside rule lets Ada walk off the map and the raycaster cast to infinity. Outside is a stall, always.
3. **Accepting a ragged map.** One short line in an edited file shifts nothing visibly in the parse — every row after it is just *read* with the wrong columns. Failing loudly at load time is the kindest bug.

## Check your understanding
<!-- bite: bf077a44-dc5b-411f-8d5c-c1f708582a69 -->

1. <!-- q: exact id="786fd952" answer="63" -->
   How many stall cells are in `market.txt`?

   <details><summary>Answer</summary>

   Counting the `#` characters — the same 63 the Canvas and Godot markets build: **63**.

   </details>

2. <!-- q: exact id="0cbde64a" answer="10.5" -->
   The tomatoes `T` are at cell $(10, 1)$. What is the x of their centre, in position units?

   <details><summary>Answer</summary>

   **Formula:** centre $x = col + 0.5$. $10 + 0.5 = \mathbf{10.5}$.

   </details>

3. <!-- q: exact id="493c99f7" answer="5" -->
   The exit `E` is at cell $(5, 9)$. What x does Ada's position reach when she first steps into that cell?

   <details><summary>Answer</summary>

   Cell $5$ spans positions $x$ from $5$ to $6$, so she is in it from $x = \mathbf{5}$ onwards (its centre, 5.5, is where she stands still).

   </details>

## Before moving on
<!-- bite: a2bbecc4-88b9-4f9a-badb-d2d6c1f77cb3 -->

You're done when the top-down drawing matches `market.txt` and the parser tests pass.

**Next:** [[game-development/libraries/pygame/22-walls-in-perspective|Walls in Perspective]]. The world is loaded; now stand Ada inside it and let the rays draw what she sees.

## About this lesson
<!-- bite: 3850e821-4c4f-4693-9689-e21c8fce220f -->

- **Not run by you yet:** every test here was run against the lesson code while writing it, but the lesson stays in labs/README.md, "Labs not run yet", until you have run it in your project and the tests pass there.
- **Level:** beginner. Lesson 21 of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/21-the-market-as-a-grid/index|Canvas and Three.js 21]] — same map, same 63 stalls, in cell units instead of metres.
- **Written:** 2026-12-12.
