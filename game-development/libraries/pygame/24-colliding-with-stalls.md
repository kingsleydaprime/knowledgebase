---
id: 1a0d693e-f64a-4623-81da-34e4415b9934
---

# Colliding with Stalls

**Ada is a square 0.4 of a cell across, and she moves one axis at a time: try the x move, keep it only if her square fits; try the y move the same way.**

## Before you start
<!-- bite: 7e5d3c05-16c0-4d96-8a8c-992c95fe0b9a -->

You have [[game-development/libraries/pygame/23-turning-and-walking|Turning and Walking]]: she turns and walks, through stalls. The axis-separated move is [[game-development/libraries/pygame/09-collisions-2|Collisions 2]]'s `move_x`/`move_y` with the axes renamed — worth re-reading before this lesson if that one is hazy.

After this lesson you will be able to:

- test whether Ada's square fits at a position, stalls and map edge included;
- move axis by axis so she stops at stalls and slides along them;
- clamp delta time so a hitch cannot tunnel her through a wall.

## What one-axis-at-a-time collision is
<!-- bite: 9a0b6983-1b69-4b6c-8a83-6c8de13bf0e1 -->

How does Ada slide along a stall instead of sticking to it? A blocked axis simply doesn't move, which is exactly what makes her slide along a stall's face instead of sticking to it — the same trick Rooftop Runner used against rooftops in [[game-development/libraries/pygame/09-collisions-2|lesson 09]] and [[game-development/libraries/pygame/24-colliding-with-stalls|lesson 24]], laid flat. One more guard belongs here: clamp the frame time, or a half-second stall after dragging the window would move her a whole cell in one step and tunnel her through a stall.

## Terms used in this lesson
<!-- bite: f4e9fb06-c209-48d8-b615-36e5ef2e23b9 -->

1. **Radius**: Ada's radius is 0.2 cells — half her 0.4 width. Her square at $(x, y)$ spans $x \pm 0.2$ and $y \pm 0.2$.
2. **Fits**: A position fits if none of the cells her square overlaps is a stall (or off the map). Fitting is a question about four corners' cells, answered before moving.
3. **Sliding**: Sliding is what axis-separated movement gives for free: walking diagonally into a stall, the blocked axis stays and the free axis moves, so she glides along the face.

## Where we stopped
<!-- bite: 15e851a5-ec58-49d3-a1e3-46a3969042e3 -->

Ada walks at 2 cells a second along her facing, through stalls as if they were air.

## Step 1: the module
<!-- bite: 3371a9c7-0ba4-428b-b61c-ab63c85a8c0c -->

Make `collide3d.py`:

```python
# Ada is a small square (0.4 of a cell across) moving through the stall grid.
# She tries the x move, then the y move; a blocked axis just doesn't move,
# which is what makes her slide along stalls — the same trick as Rooftop
# Runner's lessons 09 and 24, on the flat instead of up in the air.
import math

RADIUS = 0.2


def box_blocked(rows, x, y, r=RADIUS) -> bool:
    for row in range(math.floor(y - r), math.floor(y + r) + 1):
        for col in range(math.floor(x - r), math.floor(x + r) + 1):
            if row < 0 or row >= len(rows) or col < 0 or col >= len(rows[0]):
                return True
            if rows[row][col] == "#":
                return True
    return False


def try_move(rows, p, dx, dy) -> None:
    if not box_blocked(rows, p.x + dx, p.y):
        p.x += dx
    if not box_blocked(rows, p.x, p.y + dy):
        p.y += dy
```

`box_blocked` checks every cell the square touches: from $\lfloor x - r \rfloor$ to $\lfloor x + r \rfloor$ in each axis — with $r = 0.2$ that is one or two cells per axis. Off the map counts as a stall, so the market's rim keeps her inside just as it stops the rays.

## Step 2: move through it, and clamp the frame
<!-- bite: 4a2f2564-c47b-46ab-997a-87d4e214dbf8 -->

Add the colliding step to `player3d.py` — the turn is unchanged, only the move goes through `try_move`:

```python
def step_colliding(p: Player3D, move: float, turn: float, dt: float, rows) -> None:
    from collide3d import try_move

    rotate(p, turn * TURN_SPEED * dt)
    try_move(rows, p,
             p.dir_x * move * WALK_SPEED * dt,
             p.dir_y * move * WALK_SPEED * dt)
```

And in `main.py`, swap the call and clamp the frame time where it is measured:

```python
dt = min(clock.tick() / 1000, 0.05)      # seconds, clamped so a stall can't tunnel her
step_colliding(player, move, turn, dt, ROWS)
```

The clamp is a collision rule, not a courtesy: at 2 cells a second, a clamped 0.05 s frame moves her at most $2 \times 0.05 = 0.1$ cells — less than her radius, far less than a cell — so she can never jump clean over the cell her square is tested against. Without it, dragging the window for ten seconds and releasing would step her $2 \times 10 = 20$ cells in one `try_move`, and "does she fit at the destination?" would happily land her inside a stall on the far side. (Testing swept positions along the way is the thorough fix; clamping dt so the sweep is never longer than her own width is the standard cheap one, and with speed 2 and cap 0.05 it is provably enough here.)

**Done when** she stops dead at every stall face, slides along a face when you walk into it at an angle, slips round corners, and a window-drag hitch no longer teleports her.

## Step 3: test it
<!-- bite: 34aab2aa-6cac-48e2-8934-fc822e2d4285 -->

Make `test_collide3d.py`:

```python
import unittest

from collide3d import box_blocked, try_move
from player3d import Player3D

SMALL = ["#####", "#P..#", "###.#", "#...#", "#####"]


class TestCollide3D(unittest.TestCase):
    def test_box(self):
        self.assertFalse(box_blocked(SMALL, 3.7, 1.5))
        self.assertTrue(box_blocked(SMALL, 3.9, 1.5))

    def test_wall_stops_x_but_y_slides(self):
        p = Player3D(3.7, 1.5)
        try_move(SMALL, p, 0.4, 0.4)
        self.assertEqual(p.x, 3.7)
        self.assertAlmostEqual(p.y, 1.9)
```

Run `python -m unittest test_collide3d -v`.

**Done when** her square fits at $x = 3.7$ (right edge 3.9, still in the walkway cell 3) but not at 3.9 (edge 4.1, inside the stall cell 4), and a diagonal step east-then-south into that stall keeps $x$ at 3.7 while $y$ still advances to 1.9 — stopped and sliding in one move.

## Your project so far
<!-- bite: 6c90c8be-06cc-4f82-b17f-a58fe563b17a -->

```text
market-maze-pygame/
├── main.py             step_colliding, clamped dt
├── collide3d.py        box_blocked, try_move
├── player3d.py         gains step_colliding
├── view.py, market.py, rays.py, market.txt
└── test_*.py
```

## Common pitfalls
<!-- bite: 3de326a6-44dd-41b1-9418-0ffa780fb6fd -->

1. **Testing only her centre cell.** A centre test lets her overlap a stall by up to her full radius before stopping — she visibly sinks into walls. The square's cells are the test.
2. **Moving both axes or neither.** All-or-nothing movement sticks her to any face she touches diagonally; she should slide. Axis-separated is the whole point.
3. **Forgetting the time clamp.** Collision tested only at the destination is exact only while steps stay shorter than a cell. The 0.05 s clamp is what keeps that promise after every hitch.

## Check your understanding
<!-- bite: 36286873-5e9e-4334-82a0-d91b8c1a345a -->

1. <!-- q: exact id="91497d7d" answer="0.1" -->
   Walk speed is 2 cells a second and `dt` is clamped to 0.05 s. What is the largest distance she can move in one step?

   <details><summary>Answer</summary>

   **Formula:** $\text{speed} \times dt_{max}$. $2 \times 0.05 = \mathbf{0.1}$ cells — less than her 0.2 radius, so no step can skip a cell.

   </details>

2. <!-- q: exact id="272b1a2c" answer="3.9" -->
   In the test, her square (radius 0.2) at $x = 3.9$ touches which cell column, and is it blocked? Give the column number.

   <details><summary>Answer</summary>

   Her right edge is $3.9 + 0.2 = 4.1$, inside column $\mathbf{4}$ — the stall. (At $x = 3.7$ the edge is 3.9, still column 3, walkway.)

   </details>

3. <!-- q: exact id="9fa1ee9e" answer="1.9" -->
   From $(3.7, 1.5)$ she tries to move $(+0.4, +0.4)$. The x move is blocked by the stall, the y move is free. Where does she end up in y?

   <details><summary>Answer</summary>

   Sliding keeps the free axis: $y = 1.5 + 0.4 = \mathbf{1.9}$, while x stays at 3.7 against the wall.

   </details>

## Before moving on
<!-- bite: 885b9481-a561-47c3-bfec-2aa70e083203 -->

You're done when she stops, slides and rounds corners at stalls, the hitch can't tunnel her, and the collide tests pass.

**Next:** [[game-development/libraries/pygame/25-goats-that-find-their-way|Goats That Find Their Way]]. Ada is solid now. The goat needs to come after her — round the stalls, not through them.

## About this lesson
<!-- bite: 712cf74a-434a-4a64-a4b8-0d59dd243581 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/26-colliding-with-stalls/index|Canvas and Three.js 25]] — there a circle is pushed out of stall boxes; here the axis-split square does the same job with Rooftop Runner's own trick.
- **Written:** 2026-12-12.
