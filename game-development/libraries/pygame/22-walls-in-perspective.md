---
id: 784a4480-659f-47ad-ae9b-8c2db45259e9
---

# Walls in Perspective

**One ray per screen column, and each column's wall is as tall as the window is high divided by how far away the wall is: a stall 1 cell ahead fills the screen, 2 cells ahead fills half of it, 4 cells ahead a quarter.** That single division is the whole of raycaster perspective. The window here is 640×480, Ada stands at her start facing east down the top walkway, and for the first time the market looks like a place instead of a diagram.

## Before you start
<!-- bite: efafa915-4670-471a-9cd2-672b35771c7e -->

You have [[game-development/libraries/pygame/21-the-market-as-a-grid|The Market as a Grid]] drawn from above, and [[game-development/libraries/pygame/20-into-3d-casting-rays|Into 3D: Casting Rays]]' `cast()` stopping on stall faces. Read [[game-development/22-3d-cameras-and-character-controllers|3D Cameras and Character Controllers]] for the camera ideas this replaces — there is no camera object here, just a direction and a plane.

After this lesson you will be able to:

- aim one ray per column using a direction and a camera plane;
- turn a ray's distance into a wall strip's height, with no fisheye bulge;
- draw ceiling, floor and shaded walls from the hit's side.

## Terms used in this lesson
<!-- bite: 595a815e-f419-4131-9285-49b601dc5a6e -->

1. **Direction**: Ada's direction is the unit vector she faces, $(1, 0)$ for east. It is where the middle of the screen looks.
2. **Camera plane**: The camera plane is the line segment square across her direction, half of it each side of the middle ray. Its half-length is $\tan(\text{field of view}/2)$ — here $0.66$, a 66-degree view, the classic raycaster's angle.
3. **Perpendicular distance**: The perpendicular distance to a wall is how far ahead it is *along her facing*, not along the angled ray. The centre column's ray is her direction, so its `dist` is already perpendicular; an edge column's ray is longer than the perpendicular distance to the same wall, and using the raw ray length is what bends flat walls into a barrel — the fisheye pitfall below.

## Where we stopped
<!-- bite: 75b682da-72c5-4cc6-a2ef-48f3cd4efca7 -->

The market drawn from above, Ada a blue dot at $(1.5, 1.5)$. She cannot see anything yet.

## Step 1: one ray per column
<!-- bite: 40a7f2d4-f4a5-4bcb-ad51-0525b0c273ec -->

Make `view.py`. The ray for column $x$ is `direction + plane * camera_x`, where `camera_x` runs from $-1$ at the left edge, through $0$ at the centre column, to almost $+1$ at the right edge:

```python
# The 3D view: one ray per screen column, each column drawn as a vertical
# strip whose height is the window height over the distance to the wall.
import pygame

from rays import cast

VIEW_W, VIEW_H = 640, 480
PLANE_LEN = 0.66                       # tan(66 deg / 2): a 66-degree field of view
CEILING = (135, 206, 235)
FLOOR = (146, 64, 14)
WALL_X = (180, 83, 9)                  # faces crossed going east/west (side 0)
WALL_Y = (120, 53, 4)                  # faces crossed going north/south (side 1)


def column_ray(dir_x, dir_y, plane_x, plane_y, x):
    camera_x = 2 * x / VIEW_W - 1      # -1 at the left edge, 0 in the middle, +1 at the right
    return dir_x + plane_x * camera_x, dir_y + plane_y * camera_x


def line_height(perp: float) -> int:
    if perp <= 0:
        return VIEW_H * 4
    return int(VIEW_H / perp)


def draw_walls(screen, rows, px, py, dir_x, dir_y, plane_x, plane_y):
    screen.fill(CEILING)
    pygame.draw.rect(screen, FLOOR, (0, VIEW_H // 2, VIEW_W, VIEW_H // 2))
    depths = []
    for x in range(0, VIEW_W, 2):
        ray_x, ray_y = column_ray(dir_x, dir_y, plane_x, plane_y, x)
        hit = cast(rows, px, py, ray_x, ray_y)
        depths.append(hit.dist)
        h = line_height(hit.dist)
        y0 = (VIEW_H - h) // 2
        colour = WALL_X if hit.side == 0 else WALL_Y
        pygame.draw.rect(screen, colour, (x, y0, 2, h))
    return depths
```

Why `hit.dist` from `column_ray` needs no correction: the column ray is `direction + plane * camera_x`, and the plane is square to the direction, so the parameter `dist` along that ray already measures distance *along the direction*. A flat wall straight ahead therefore stays flat on screen. (Cast with a unit-length ray at each column's angle instead, and you must multiply by the cosine of the angle off-centre — that correction is the fisheye fix this formulation gets for free.)

Columns are drawn 2 px wide, 320 casts a frame, because a 1 px strip and a 2 px strip look identical once the wall is textured by eye — and they halve the work. `draw_walls` also returns the 320 distances: lesson 25 needs them to hide a goat behind a stall.

![Wall strips for the 640 by 480 window: 1 cell away fills it, 2 cells half, 4 cells a quarter, half a cell taller than the window](../../images/gd-ray-walls.svg)

## Step 2: stand Ada in the market
<!-- bite: 2574d223-6330-4a0d-b1bd-e68f920a034b -->

In `main.py`, throw away the top-down drawing and the debug rays. Ada stands still at her start, facing east, plane across her facing:

```python
from market import parse_market
from view import VIEW_H, VIEW_W, draw_walls

market = parse_market(open("market.txt").read())
ROWS = market.rows
px, py = 1.5, 1.5                  # Ada's start cell centre
dir_x, dir_y = 1.0, 0.0            # facing east
plane_x, plane_y = 0.0, 0.66       # square across her facing, 66-degree view

# in the loop, instead of the top-down drawing:
draw_walls(screen, ROWS, px, py, dir_x, dir_y, plane_x, plane_y)
```

She is looking down row 1: walkway cells $(2, 1)$ to $(6, 1)$, then the stall at $(7, 1)$ — the wall in the middle of the screen, 5.5 cells away by the centre ray ($7 - 1.5$), strips about $480 / 5.5 \approx 87$ px tall, with the side walls of the corridor converging towards it.

**Done when** the window shows a corridor: sky and floor bands, a brown wall dead ahead in the middle distance, and the darker side walls running back past her on both sides. No top-down map any more.

## Step 3: test it
<!-- bite: 54763bd2-494b-4137-a07b-be8f04bdee31 -->

Make `test_view.py`:

```python
import unittest

from rays import cast
from view import column_ray, line_height


class TestView(unittest.TestCase):
    def test_camera_x(self):
        self.assertEqual(column_ray(1, 0, 0, 0.66, 320), (1.0, 0.0))
        self.assertAlmostEqual(column_ray(1, 0, 0, 0.66, 0)[1], -0.66)
        self.assertAlmostEqual(column_ray(1, 0, 0, 0.66, 639)[1], 0.66 * (2 * 639 / 640 - 1), places=6)

    def test_line_height(self):
        self.assertEqual([line_height(d) for d in (0.5, 1, 2, 4)], [960, 480, 240, 120])

    def test_centre_ray_perp_distance(self):
        rows = ["#####", "#P..#", "###.#", "#...#", "#####"]
        hit = cast(rows, 1.5, 1.5, *column_ray(1, 0, 0, 0.66, 320))
        self.assertEqual(hit.dist, 2.5)
```

Run `python -m unittest test_view -v`.

**Done when** the centre column is exactly her direction, the edge columns lean by the full plane length, heights run 960/480/240/120, and the centre ray of the small grid measures 2.5 with no correction applied.

## Your project so far
<!-- bite: 8e33e524-11aa-4be4-a55e-5b47b3c40938 -->

```text
market-maze-pygame/
├── main.py             stands Ada at her start and draws the walls
├── view.py             column_ray, line_height, draw_walls
├── market.py, rays.py, market.txt
└── test_rays.py, test_market.py, test_view.py
```

## Common pitfalls
<!-- bite: 6cc03f2b-e37e-4986-9ba2-27e27d11fb33 -->

1. **The fisheye.** If flat walls bow towards you at the edges, you are sizing strips by the raw length of angled rays. With `direction + plane * camera_x` rays the DDA `dist` is already the perpendicular distance — don't "fix" it a second time.
2. **A plane as long as the direction.** `PLANE_LEN` is $\tan(\text{half the field of view})$: 0.66 for 66°. Set it to 1 and the view stretches to 90° and everything smears; the number *is* the lenses.
3. **Negative heights when close.** Half a cell from a wall the strip is 960 px on a 480 window. `line_height` must not divide by zero (or return negative), and drawing a strip taller than the window is fine — `pygame.draw.rect` clips it.

## Check your understanding
<!-- bite: 65c0e4ce-2fd6-4bfe-b6f3-2ed2f7e3b4d7 -->

1. <!-- q: exact id="fbbcbb12" answer="240" -->
   The window is 480 px high. A wall is 2 cells ahead. How tall is its strip?

   <details><summary>Answer</summary>

   **Formula:** height $= 480 / \text{distance}$. $480 / 2 = \mathbf{240}$ px — exactly half the window, centred on the horizon.

   </details>

2. <!-- q: exact id="6854acec" answer="1" -->
   A wall strip is 480 px tall in the 480-high window. How far away is the wall?

   <details><summary>Answer</summary>

   $480 / \text{distance} = 480$, so the distance is $\mathbf{1}$ cell.

   </details>

3. <!-- q: exact id="ada6d9e3" answer="0" -->
   Which column's `camera_x` is 0 — the left edge ($x = 0$), the middle ($x = 320$), or the right edge ($x = 639$)? Give its `camera_x` value.

   <details><summary>Answer</summary>

   $\text{camera\_x} = 2x/640 - 1$; at $x = 320$ that is $1 - 1 = \mathbf{0}$ — the middle column casts exactly her direction.

   </details>

## Before moving on
<!-- bite: 017c5e38-9f33-49b7-b288-1361b7bc0100 -->

You're done when Ada's corridor fills the window as described and the view tests pass.

**Next:** [[game-development/libraries/pygame/23-turning-and-walking|Turning and Walking]]. She sees east and nothing else, forever. Time to turn her head and walk.

## About this lesson
<!-- bite: e761d35d-1406-47b7-bffc-b7a335bbf80b -->

- **Not run by you yet:** every test here was run against the lesson code while writing it, but the lesson stays in labs/README.md, "Labs not run yet", until you have run it in your project and the tests pass there.
- **Level:** beginner. Lesson 22 of [[game-development/libraries/pygame/index|Pygame]], where the Canvas subject's [[game-development/libraries/canvas-threejs/19-into-3d|Into 3D with Three.js]] puts a turning box in a real 3D scene — here the same view is 320 flat casts.
- **Written:** 2026-12-12.
