---
id: 4209b2a8-f68b-40c0-837a-017e159a3574
---

# Goats That Find Their Way

**A\* searches outward from the goat but always looks next at the cell with the smallest $f = g + h$ — steps taken plus a Manhattan-distance guess of steps remaining — so it walks round stalls to Ada instead of into them.**

## Before you start
<!-- bite: 9cee0cb5-c4c7-4c1b-8ba2-44c5479605a6 -->

You have [[game-development/libraries/pygame/24-colliding-with-stalls|Colliding with Stalls]] and the market grid from [[game-development/libraries/pygame/21-the-market-as-a-grid|The Market as a Grid]]. Read [[game-development/27-game-ai-1-pathfinding|Game AI 1: Pathfinding]] for the search written out with worked examples — this lesson is that algorithm wearing a goat.

After this lesson you will be able to:

- find the shortest four-way path between two cells on the market grid with A\*;
- walk the goat along a path's cell centres, re-planning twice a second;
- project the goat into Ada's view as a sprite, depth-tested against the walls.

## What A* search is
<!-- bite: 12436bff-c718-417d-8afa-beca97e37d51 -->

How does the goat find its way round the stalls? From its start at $(9, 7)$ the goat finds Ada's start in 14 steps. Then the goat has to exist in her view: a sprite projected into camera space, sized by its depth, and hidden when a stall is in front of it. The goat walks at 1.25 cells a second, slower than Ada's 2, so she can get away.

## Terms used in this lesson
<!-- bite: 95772b14-28f7-49cb-a876-775dba358d21 -->

1. **A\***: A\* is a shortest-path search: it expands the cell with the smallest $f = g + h$ next, where $g$ is steps already taken to reach it and $h$ is a guess of steps still to go. Here $h$ is the Manhattan distance, columns apart plus rows apart, which never overestimates — so the first path found is a shortest one.
2. **Re-planning**: Re-planning is searching again from where the goat stands now. Ada moves, so the goat re-plans twice a second instead of obeying a stale path into a corner she has left.
3. **Sprite**: A sprite here is a flat picture drawn facing Ada — a box goat, grey with a head and eyes — projected from its floor position by the same depth rules as the walls. There is no goat model; there is a projection.

## Where we stopped
<!-- bite: 4cbce3f2-d17c-45c1-9360-d0ef6718c192 -->

Ada turns, walks, stops and slides at stalls. The market is hers alone.

## Step 1: the module
<!-- bite: 4d02c95e-ebc7-4e84-acbc-ddbb0c1b86d7 -->

Make `astar.py`:

```python
# A* on the market grid: the shortest four-way path between two cells, or
# None if there is no path. f = g + h, with h the Manhattan distance.
import heapq

from market import blocked


def find_path(m, start, goal):
    def h(cell):
        return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])

    openq = [(h(start), 0, start)]
    came = {start: None}
    best_g = {start: 0}
    while openq:
        _, g, cur = heapq.heappop(openq)
        if g > best_g.get(cur, 1 << 30):
            continue
        if cur == goal:
            path = []
            while cur is not None:
                path.append(cur)
                cur = came[cur]
            return path[::-1]
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cur[0] + dc, cur[1] + dr)
            if blocked(m, nxt[0], nxt[1]):
                continue
            if g + 1 < best_g.get(nxt, 1 << 30):
                best_g[nxt] = g + 1
                came[nxt] = cur
                heapq.heappush(openq, (g + 1 + h(nxt), g + 1, nxt))
    return None
```

`blocked` is [[game-development/libraries/pygame/21-the-market-as-a-grid|lesson 21]]'s, stalls and outside included, so the path can never leave the walkways. The path back from the goat's start to Ada's start is 14 steps — $(9,7) \to (9,6) \to (9,5) \to (8,5) \to \dots \to (1,1)$ — and from Ada's start the five items are 13, 4, 13, 12 and 7 steps away, the numbers a fair round is built on.

![A* on a small grid: from S to G round a wall in 7 steps, opening 13 cells where breadth-first search opens 21](../../images/gd3-astar-small.svg)

Breadth-first search finds the same shortest path but opens every cell in rings; the $h$ guess steers A\* goalward, so it opens far fewer. (On this small market either would do — the heap is the version that still works when the map grows.)

## Step 2: walk the path
<!-- bite: c162e478-429e-421f-a7f2-c824893e6b46 -->

Make `goat.py`:

```python
# The goat: walks the centres of the cells on its A* path, re-planning twice
# a second towards whatever goal it is given.
import math

from astar import find_path
from market import centre, cell_at_pos

GOAT_SPEED = 1.25      # cells a second (2.5 m/s with the Three.js market's 2 m cells)


class Goat:
    def __init__(self, cell):
        self.x, self.y = centre(cell)
        self.home = cell
        self.path = []
        self.replan_in = 0.0
        self.since_bump = 99.0


def step_towards(goat: Goat, m, goal_cell, dt) -> None:
    goat.replan_in -= dt
    if goat.replan_in <= 0:
        goat.path = find_path(m, cell_at_pos(goat.x, goat.y), goal_cell) or []
        goat.replan_in = 0.5
    if len(goat.path) < 2:
        return
    tx, ty = centre(goat.path[1])
    dx, dy = tx - goat.x, ty - goat.y
    d = math.hypot(dx, dy)
    move = min(d, GOAT_SPEED * dt)
    if d > 0:
        goat.x += dx / d * move
        goat.y += dy / d * move
    if d <= GOAT_SPEED * dt:
        goat.path.pop(0)
```

`path[0]` is the cell the goat is already in, so it walks to `path[1]`'s centre and pops it on arrival; re-planning replaces the whole path twice a second. `since_bump` and `home` are carried from the start for [[game-development/libraries/pygame/26-the-shopping-list-and-the-clock|lesson 26]] — the goat's behaviour tree needs both.

![The market from above: a goat at cell (9, 7) finds a 14-step path to Ada at cell (1, 1) with A*](../../images/gd3-market-path.svg)

## Step 3: put the goat in her view
<!-- bite: b1d68776-252d-4ac0-83c4-511340030853 -->

Walls are drawn column by column; a goat is a thing standing on the floor, so it needs the projection of Step 1's rays run backwards: where on screen, and how big, is a point at a given depth? Make `sprites.py`:

```python
# Putting a thing that stands on the floor (a goat, a shopping item) onto the
# screen: turn its position into camera space, then size it by its depth.
from view import VIEW_W, VIEW_H


def project(p, sx, sy):
    inv_det = 1.0 / (p.plane_x * p.dir_y - p.dir_x * p.plane_y)
    rel_x, rel_y = sx - p.x, sy - p.y
    transform_x = inv_det * (p.dir_y * rel_x - p.dir_x * rel_y)
    transform_y = inv_det * (-p.plane_y * rel_x + p.plane_x * rel_y)
    if transform_y <= 0:
        return None                      # behind Ada: nothing to draw
    screen_x = (VIEW_W / 2) * (1 + transform_x / transform_y)
    size = VIEW_H / transform_y
    return screen_x, transform_y, size


def in_front_of_wall(depths, screen_x, depth) -> bool:
    col = int(screen_x) // 2
    if col < 0 or col >= len(depths):
        return False
    return depth < depths[col]
```

`transform_y` is the sprite's depth ahead of Ada — the same perpendicular distance the wall strips use, so size is $480 / \text{depth}$, the wall formula again. `transform_x` is how far left or right of her facing it sits; dividing one by the other puts it on screen exactly where the centre ray of that column would meet it. Behind her, depth goes negative and there is nothing to draw. The depth test compares against [[game-development/libraries/pygame/22-walls-in-perspective|lesson 22]]'s returned wall depths at the sprite's column: nearer than the wall there, it shows; farther, a stall hides it.

![A goat 2 cells ahead projects to a 240 px sprite; the same goat 4 cells ahead is 120 px](../../images/gd-ray-sprite.svg)

In `main.py`, after `draw_walls` (keep its returned depths), chase and draw:

```python
from goat import Goat, step_towards
from sprites import in_front_of_wall, project

goat = Goat(market.goats[0])

# in the loop, after Ada moves:
step_towards(goat, market, (math.floor(player.x), math.floor(player.y)), dt)

# after draw_walls returns depths:
proj = project(player, goat.x, goat.y)
if proj and in_front_of_wall(depths, proj[0], proj[1]):
    screen_x, _, size = proj
    w, h = size * 0.8, size * 0.55
    bottom = VIEW_H / 2 + size / 2
    pygame.draw.rect(screen, (229, 231, 235), (screen_x - w / 2, bottom - h, w, h))
    pygame.draw.rect(screen, (229, 231, 235), (screen_x - w * 0.2, bottom - h - size * 0.25, w * 0.4, size * 0.25))
    pygame.draw.rect(screen, (17, 24, 39), (screen_x - 4, bottom - h - size * 0.18, 4, 4))
    pygame.draw.rect(screen, (17, 24, 39), (screen_x + 2, bottom - h - size * 0.18, 4, 4))
```

**Done when** the grey goat walks the walkways towards Ada, round stalls rather than into them, changes course when she moves — and vanishes behind a stall she cannot see it past, reappearing larger as it nears.

## Step 4: test it
<!-- bite: 53822b62-4d71-4235-8177-f3a004da2def -->

Make `test_goat.py`:

```python
import unittest
from pathlib import Path

from astar import find_path
from goat import Goat, step_towards
from market import parse_market

m = parse_market(Path("market.txt").read_text())


class TestGoat(unittest.TestCase):
    def test_path_length(self):
        path = find_path(m, (9, 7), (1, 1))
        self.assertEqual(len(path) - 1, 14)
        self.assertEqual(path[0], (9, 7))
        self.assertEqual(path[-1], (1, 1))

    def test_item_distances_from_ada(self):
        for code, col, row in m.items:
            self.assertEqual(len(find_path(m, m.ada, (col, row))) - 1,
                             {"T": 13, "Y": 4, "O": 13, "R": 12, "F": 7}[code])

    def test_goat_walks_the_path(self):
        g = Goat((9, 7))
        for _ in range(70):
            step_towards(g, m, (1, 1), 0.2)
        self.assertAlmostEqual(g.x, 1.5, places=6)
        self.assertAlmostEqual(g.y, 1.5, places=6)


class TestSprites(unittest.TestCase):
    def test_project(self):
        from player3d import Player3D
        from sprites import project

        p = Player3D(1.5, 1.5)
        self.assertEqual(project(p, 3.5, 1.5), (320.0, 2.0, 240.0))
        self.assertIsNone(project(p, 0.5, 1.5))
        sx, ty, size = project(p, 3.5, 2.5)
        self.assertAlmostEqual(sx, 562.42, places=2)
        self.assertEqual((ty, size), (2.0, 240.0))
```

Run `python -m unittest test_goat -v`.

**Done when** the path is 14 steps, the item distances are 13/4/13/12/7, the goat walking its own plan arrives at Ada's centre, and a sprite 2 cells dead ahead projects to screen centre at 240 px while one behind her projects to nothing.

## Your project so far
<!-- bite: bbc8ea3e-ff9a-4e03-8d14-09d7d7dca11f -->

```text
market-maze-pygame/
├── main.py             the goat chases; its sprite is depth-tested
├── astar.py            find_path
├── goat.py             Goat, step_towards
├── sprites.py          project, in_front_of_wall
├── player3d.py, collide3d.py, view.py, market.py, rays.py, market.txt
└── test_*.py
```

## Common pitfalls
<!-- bite: 5069b5e2-1a36-4631-a383-8a61d8835366 -->

1. **Walking to `path[0]`.** That is the cell the goat is already in — it would stand still forever, re-planning bravely. It walks to `path[1]`'s centre.
2. **Re-planning every frame.** Sixty searches a second per goat buys nothing: Ada cannot cross a cell in half a second. Twice a second is the rate.
3. **Drawing the sprite without the depth test.** A goat behind a stall drawn on top of it teleports through walls visually. The wall depths from `draw_walls` are the test — nearer than the wall at that column, or hidden.

## Check your understanding
<!-- bite: bcbc8ed8-bf30-44a8-9739-4a18c3166cb3 -->

1. <!-- q: exact id="3227a59e" answer="14" -->
   The goat at $(9, 7)$ plans to Ada's start $(1, 1)$. How many steps is the shortest path `find_path` returns?

   <details><summary>Answer</summary>

   The Manhattan guess is $|9-1| + |7-1| = 14$, and the stalls force no detour beyond it: **14** steps — which is why this path is the one the tests assert.

   </details>

2. <!-- q: exact id="bf5019d3" answer="240" -->
   A sprite is 2 cells ahead of Ada (`transform_y` = 2) in the 480-high window. How tall is it drawn?

   <details><summary>Answer</summary>

   **Formula:** size $= 480 / \text{depth}$. $480 / 2 = \mathbf{240}$ px — the same law as wall strips.

   </details>

3. <!-- q: exact id="12333a34" answer="320" -->
   A sprite 2 cells straight ahead of Ada (`transform_x` = 0) projects to which screen x in the 640-wide window?

   <details><summary>Answer</summary>

   $\text{screen\_x} = 320 \times (1 + 0/2) = \mathbf{320}$ — dead centre, as symmetry demands.

   </details>

## Before moving on
<!-- bite: 3a33b09a-51f5-4722-bb05-98a1e97c95a4 -->

You're done when the goat hunts Ada round corners, hides correctly behind stalls, and the path and projection tests pass.

**Next:** [[game-development/libraries/pygame/26-the-shopping-list-and-the-clock|The Shopping List and the Clock]]. The goat can reach Ada, but nothing happens when it does, and there is nothing to win yet.

## About this lesson
<!-- bite: 822e61ed-5dab-4583-8c3c-8d49e0b81e20 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/28-goats-that-find-their-way/index|Canvas and Three.js 27]] — the same A\* and the same 14 steps, with the goat drawn as a projected sprite instead of a 3D mesh.
- **Written:** 2026-12-12.
