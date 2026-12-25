---
id: 88a0df48-b017-4f30-9437-9f6b7ba0c679
---

# Into 3D: Casting Rays

**A raycaster never draws a 3D world: it casts one flat ray per screen column into the flat map, and the length of each ray decides how tall that column of wall is.**

## Before you start
<!-- bite: a0a09fa8-6964-4bd4-84a2-f49330b94382 -->

You have [[game-development/libraries/pygame/19-shipping-rooftop-runner|Shipping Rooftop Runner]]: a shipped 2D game. You also already know the level-as-a-grid idea from [[game-development/libraries/pygame/07-the-level-as-a-grid|The Level as a Grid]] — this game is the same grid, seen from inside it. Read [[game-development/21-the-3d-rendering-pipeline|The 3D Rendering Pipeline]] for where raycasting sits among the ways to draw 3D.

After this lesson you will be able to:

- start Market Maze as its own project next to Rooftop Runner;
- cast a ray through a grid cell by cell with DDA and say where it stopped;
- draw the rays from above, so you can see what the 3D view will be built from.

## What a raycaster is
<!-- bite: 85273b45-9342-4f0a-b60a-4bb9fa5f4117 -->

How do you draw 3D with a library that has no 3D? Pygame has no 3D at all, so *Market Maze* here is a first-person view built from a top-down grid — the trick behind the first 3D shooters, and the reason a 1992 game could look like this on a home computer. Now we cast the rays; [[game-development/libraries/pygame/22-walls-in-perspective|lesson 22]] turns them into walls.

## Terms used in this lesson
<!-- bite: d63d56b7-1936-4edc-b0df-4a2c40aa3022 -->

1. **Raycaster**: A raycaster is a way of drawing a first-person 3D view from a flat map: for every column of the screen, cast a ray into the map, find the first wall it meets, and draw that column as a wall strip sized by the distance.
2. **Ray**: A ray is a position plus a direction — "start here, look this way" — with no length of its own. Ada at $(1.5, 1.5)$ looking east is the ray $(1, 0)$ from $(1.5, 1.5)$.
3. **DDA**: DDA stands for Digital Differential Analysis. It is the cell-by-cell walk: from the current cell, step across whichever grid line comes first, until the cell you step into is a wall.

## Where we stopped
<!-- bite: 10815db3-f74b-43ca-9696-8c283dab8253 -->

Rooftop Runner is shipped. Market Maze is a new game in a new folder beside it, the same game the Canvas subject builds in Three.js — Ada, a market, shopping — except here every stall is one cell of a text grid and the view is drawn one column at a time.

## Step 1: the project and the module
<!-- bite: 15427a0a-1120-4be9-b1a2-1486c8f798d4 -->

Make a folder `market-maze-pygame/` beside `rooftop-runner-pygame/`, with its own `.venv` as in [[game-development/libraries/pygame/01-installing-python-and-pygame|lesson 01]] (same `pip install pygame-ce`). In it, make `rays.py`:

```python
# Casting one ray through the grid: Digital Differential Analysis (DDA) steps
# from cell to cell until it reaches a stall, instead of creeping along the ray.
import math
from dataclasses import dataclass


@dataclass
class Hit:
    dist: float          # distance along the ray to the wall (the ray's own units)
    side: int            # 0 = crossed a vertical grid line (x step), 1 = horizontal (y step)
    col: int
    row: int
    wall_x: float        # where along the wall face the ray landed, 0.0 to 1.0


def cell_at(rows, col, row):
    if row < 0 or row >= len(rows) or col < 0 or col >= len(rows[0]):
        return "#"
    return rows[row][col]


def cast(rows, x, y, ray_dir_x, ray_dir_y) -> Hit:
    map_x, map_y = int(x), int(y)
    delta_x = abs(1.0 / ray_dir_x) if ray_dir_x != 0 else math.inf
    delta_y = abs(1.0 / ray_dir_y) if ray_dir_y != 0 else math.inf
    if ray_dir_x < 0:
        step_x, side_x = -1, (x - map_x) * delta_x
    else:
        step_x, side_x = 1, (map_x + 1.0 - x) * delta_x
    if ray_dir_y < 0:
        step_y, side_y = -1, (y - map_y) * delta_y
    else:
        step_y, side_y = 1, (map_y + 1.0 - y) * delta_y
    side = 0
    while True:
        if side_x < side_y:
            side_x += delta_x
            map_x += step_x
            side = 0
        else:
            side_y += delta_y
            map_y += step_y
            side = 1
        if cell_at(rows, map_x, map_y) == "#":
            break
    if side == 0:
        dist = (map_x - x + (1 - step_x) / 2) / ray_dir_x
        wall_x = y + dist * ray_dir_y
    else:
        dist = (map_y - y + (1 - step_y) / 2) / ray_dir_y
        wall_x = x + dist * ray_dir_x
    return Hit(dist, side, map_x, map_y, wall_x - math.floor(wall_x))
```

The two numbers that drive it: `delta_x` is how far along the ray you travel to cross one whole cell in x — for a ray going east, `abs(1/1) = 1` cell of ray per cell crossed, and straight north a ray never crosses a vertical line at all, so `delta_x` is infinite and the x-step never wins. `side_x` is how far to the *first* vertical grid line. Each step crosses the nearer of the two next grid lines, which is the whole algorithm: the ray is never sampled point by point, so it cannot slip between two cells or miss a corner that a point-stepper would jump over.

![Casting rays from Ada at (1.5, 1.5) on a 5-by-5 grid: east hits the stall at x = 4 after 2.5 cells, north after 0.5](../../images/gd-ray-casting.svg)

Read the east ray in the picture: from $(1.5, 1.5)$ it crosses cell $(2, 1)$, then $(3, 1)$, then steps into the stall at $(4, 1)$ — 2.5 cells of ray, and the hit point is at $x = 1.5 + 2.5 = 4$, exactly the stall's left face. The north ray needs only half a cell: she is standing in row 1, and row 0 is all stalls.

## Step 2: see the rays from above
<!-- bite: b751672a-78eb-44cb-9739-221794d087a5 -->

Make `main.py` — for now it draws from above, the debug view every raycaster keeps while it is built:

```python
import math

import pygame

from rays import cast

GRID = ["#####", "#P..#", "###.#", "#...#", "#####"]
CELL = 80

pygame.init()
screen = pygame.display.set_mode((640, 480))
pygame.display.set_caption("Market Maze — rays from above")
clock = pygame.time.Clock()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((248, 250, 252))
    for row, line in enumerate(GRID):
        for col, ch in enumerate(line):
            if ch == "#":
                pygame.draw.rect(screen, (180, 83, 9), (col * CELL, row * CELL, CELL, CELL))
    ox, oy = 1.5 * CELL, 1.5 * CELL
    for ray_dir_x, ray_dir_y in ((1, 0), (1, 0.66), (1, -0.66), (0, -1), (0.3, 1)):
        hit = cast(GRID, 1.5, 1.5, ray_dir_x, ray_dir_y)
        pygame.draw.line(screen, (220, 38, 38),
                         (ox, oy), (ox + ray_dir_x * hit.dist * CELL, oy + ray_dir_y * hit.dist * CELL), 2)
    pygame.draw.circle(screen, (37, 99, 235), (round(ox), round(oy)), 8)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
```

Every line ends exactly on a stall face, including the two edge rays at $\pm 0.66$ — those two are the edges of Ada's view, the outermost columns of the screen in [[game-development/libraries/pygame/22-walls-in-perspective|lesson 22]]. The hit point is `origin + ray_dir * dist` in cell units, then scaled by `CELL` pixels.

**Done when** the five red lines fan out from Ada and each stops on a stall wall — none of them crosses a brown cell.

## Step 3: test it
<!-- bite: e0293e48-9225-4ca1-bb21-4a43838ff6eb -->

Make `test_rays.py`:

```python
import unittest

from rays import cast

SMALL = ["#####", "#P..#", "###.#", "#...#", "#####"]


class TestRays(unittest.TestCase):
    def test_east(self):
        hit = cast(SMALL, 1.5, 1.5, 1, 0)
        self.assertEqual((hit.dist, hit.side, hit.col, hit.row), (2.5, 0, 4, 1))
        self.assertEqual(hit.wall_x, 0.5)

    def test_north(self):
        hit = cast(SMALL, 1.5, 1.5, 0, -1)
        self.assertEqual((hit.dist, hit.side, hit.col, hit.row), (0.5, 1, 1, 0))

    def test_diagonal_steps_cell_by_cell(self):
        hit = cast(SMALL, 1.5, 1.5, 1, 1)
        self.assertEqual((hit.dist, hit.side, hit.col, hit.row), (0.5, 1, 1, 2))
```

Run `python -m unittest test_rays -v`.

**Done when** the three tests pass: east 2.5 along the middle of the stall face (`wall_x` 0.5), north 0.5, and the diagonal found the stall below her in half a cell of ray — the cell-by-cell walk, not a lucky sample.

## Your project so far
<!-- bite: 44672784-fb3d-4909-a227-f3b48ef886df -->

```text
market-maze-pygame/
├── main.py             top-down debug view: the grid and five rays
├── rays.py             cast() — DDA the whole raycaster stands on
└── test_rays.py
```

## Common pitfalls
<!-- bite: e3242b40-cbcd-4b18-a3fc-3f7cfa94a467 -->

1. **Stepping the ray a fixed small amount.** Advancing 0.01 cells at a time and asking "am I in a wall yet?" is slower and can miss a wall corner entirely. DDA steps grid line to grid line — it is exact by construction.
2. **Dividing by a zero direction.** A ray going straight east never crosses a horizontal line, so `1/0` must become infinity ("never"), not an exception. The `if ray_dir_x != 0` guard is doing real work.
3. **Forgetting the outside is a wall.** `cell_at` answers `"#"` outside the grid, so a ray that leaves the map stops at the edge instead of looping forever.

## Check your understanding
<!-- bite: e58aae94-1451-490e-ae3b-6a452c059a17 -->

1. <!-- q: exact id="b0f6eb17" answer="2.5" -->
   Ada stands at $(1.5, 1.5)$ on the small grid and casts east, $(1, 0)$. The stall face is at $x = 4$. What `dist` does `cast` return?

   <details><summary>Answer</summary>

   **Formula:** $dist = \text{hit } x - \text{start } x$ along a unit east ray. $4 - 1.5 = \mathbf{2.5}$ cells.

   </details>

2. <!-- q: exact id="8a6a3ff0" answer="0.5" -->
   She casts north, $(0, -1)$, from the same spot. Row 0 is all stalls, its face is at $y = 1$. What `dist`?

   <details><summary>Answer</summary>

   **Formula:** $dist = \text{start } y - \text{hit } y$. $1.5 - 1 = \mathbf{0.5}$.

   </details>

3. <!-- q: exact id="8b72bde7" answer="1" -->
   The diagonal ray $(1, 1)$ from $(1.5, 1.5)$ stops in cell $(1, 2)$. Which way did it step last — an x-step (side 0) or a y-step (side 1)?

   <details><summary>Answer</summary>

   Cell $(1, 2)$ differs from her cell $(1, 1)$ in the row only, so the last step crossed a horizontal grid line: side $\mathbf{1}$.

   </details>

## Before moving on
<!-- bite: 4bef15e1-e7b2-4205-9d33-8d86920bd02d -->

You're done when the debug view's rays all stop on stall faces and the three tests pass.

**Next:** [[game-development/libraries/pygame/21-the-market-as-a-grid|The Market as a Grid]]. The raycast works on any grid of strings — now feed it the real market instead of a 5-by-5 sketch.

## About this lesson
<!-- bite: 47f0c77f-3393-4a43-b28f-2697c08f5052 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/20-into-3d|Canvas and Three.js 19]] in building Market Maze (there, a Three.js scene; here, a raycaster).
- **Written:** 2026-12-12.
