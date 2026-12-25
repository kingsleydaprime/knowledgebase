---
id: 581b4bfc-58c1-4886-8d00-0c3ed1ba1b50
---

# Collisions 2: Pushing Out of the Tiles

**Move, check, push back: move along one axis, and if the box ends up inside a solid tile, put it flush against that tile's edge and stop.**

## Before you start
<!-- bite: af18ce4a-c352-41ff-a46f-c6020f548c0a -->

You have [[game-development/libraries/pygame/08-collisions-1|Collisions 1]]: `overlaps` knows when boxes touch, and puff-puff vanish on contact. Read [[game-development/09-collision-response|Collision Response]], which works the wall push ($x = 140$) and the landing ($y = 36$) through by hand and explains why x and y move separately.

After this lesson you will be able to:

- move a body through the tile map with `move_x` and `move_y`;
- set `on_ground` from a landing and use it for jumping;
- start Ada on her `P` tile and send her back there when she falls off the roofs.

## What move, check, push back is
<!-- bite: a9e8b589-55e7-4484-9c15-5273e010a074 -->

How does Ada stand on a rooftop instead of falling through it? That one method, applied to x and then to y, is how Ada stands on rooftops, stops at walls and bonks her head — and it replaces [[game-development/libraries/pygame/06-running-and-gravity|lesson 06]]'s flat floor entirely. The rooftops stop being decoration in this lesson.

## Terms used in this lesson
<!-- bite: 75077f8b-6ea5-4fce-aa0e-4bb21352ceba -->

1. **Body**: A body is a box that moves: a `Box` plus velocity (`vx`, `vy`) and an `on_ground` flag. Ada is a body; goats will be bodies in [[game-development/libraries/pygame/13-goats-1|lesson 13]].
2. **Leading edge**: A body's leading edge on an axis is the side in the direction of travel — the right edge when moving right, the bottom edge when falling. It is the only edge that can newly enter a tile.
3. **Flush**: Flush means pushed back until the box exactly touches the tile's edge — right edge against the wall's left edge — neither inside it nor a pixel away.

## Where we stopped
<!-- bite: 5d207ed0-4939-47d4-bd80-4fe4974fb51f -->

Ada runs and jumps on a flat line at $y = 288$ and sinks into the drawn rooftops. Puff-puff are collected by touch.

## Step 1: the module
<!-- bite: 9cbddcd0-f748-4674-a604-a01235cb0dbd -->

Replace `collide.py` with the version that also moves bodies:

```python
# Boxes, and moving a box through the tile map without passing into solid tiles.
from dataclasses import dataclass

from level import TILE, is_solid, to_tile

EPS = 0.001    # so a box that exactly touches a tile edge isn't counted as inside it


@dataclass
class Box:
    """Anything with a top-left corner and a size: Ada, a puff-puff, the flag."""
    x: float
    y: float
    w: float
    h: float


# Two boxes overlap when they overlap on x AND on y.
def overlaps(a, b) -> bool:
    return a.x < b.x + b.w and b.x < a.x + a.w and a.y < b.y + b.h and b.y < a.y + a.h


# How far they overlap on each axis (0 when they don't touch on that axis).
def overlap_amount(a, b) -> tuple[float, float]:
    dx = min(a.x + a.w, b.x + b.w) - max(a.x, b.x)
    dy = min(a.y + a.h, b.y + b.h) - max(a.y, b.y)
    return max(0.0, dx), max(0.0, dy)


# Move along x only. If the box ends up inside a solid tile, push it back to the tile's edge.
def move_x(b, level, dx: float) -> bool:
    b.x += dx
    top = to_tile(b.y)
    bottom = to_tile(b.y + b.h - EPS)
    if dx > 0:
        tx = to_tile(b.x + b.w - EPS)
        for ty in range(top, bottom + 1):
            if is_solid(level, tx, ty):
                b.x = tx * TILE - b.w
                b.vx = 0
                return True
    elif dx < 0:
        tx = to_tile(b.x)
        for ty in range(top, bottom + 1):
            if is_solid(level, tx, ty):
                b.x = (tx + 1) * TILE
                b.vx = 0
                return True
    return False


# Move along y only. Landing on a tile sets on_ground.
def move_y(b, level, dy: float) -> bool:
    b.y += dy
    left = to_tile(b.x)
    right = to_tile(b.x + b.w - EPS)
    if dy > 0:
        ty = to_tile(b.y + b.h - EPS)
        for tx in range(left, right + 1):
            if is_solid(level, tx, ty):
                b.y = ty * TILE - b.h
                b.vy = 0
                b.on_ground = True
                return True
    elif dy < 0:
        ty = to_tile(b.y)
        for tx in range(left, right + 1):
            if is_solid(level, tx, ty):
                b.y = (ty + 1) * TILE
                b.vy = 0
                return True
    return False
```

Three things to notice:

- **`EPS` on the right and bottom edges.** An edge at exactly $x = 160$ is the first pixel of tile column 5. Subtracting 0.001 before `to_tile` means a box flush against a wall is counted in the tile it touches, not the one beyond — without it she would stick to every wall she touches.
- **Only the leading edge's tiles are checked.** Moving right, only the column the right edge entered can newly contain her, and only the rows her body spans. At Ada's speeds nothing tunnels: a full-speed fall moves $900 \times dt = 15$ px per step, less than half a tile.
- **The push-back is exact arithmetic.** Inside column 5 moving right, she goes to $x = 5 \times 32 - 20 = 140$: flush, `vx` zeroed, done.

![Moving right into a wall: the box moves 3.67 px to a right edge of 161.67, inside column 5, and is pushed back to x = 140](../../images/gd-resolve-x.svg)

![One axis at a time: moving x first never finds the floor beside her, so she slides along it and lands cleanly](../../images/gd-why-axis.svg)

## Step 2: Ada uses the tiles
<!-- bite: 0fb65aa0-ca01-4c2a-bfba-b8aaf4ae76ff -->

In `player.py`, three changes. Delete `FLOOR_Y`. Add a factory that stands Ada on a given tile, and replace the flat-floor ending of `update_player` with the two moves:

```python
from collide import move_x, move_y
from level import TILE


def new_player(tx: int, ty: int) -> Player:
    """Ada standing on tile (tx, ty): centred across it, feet on its bottom edge."""
    w, h = 20, 28
    return Player(x=tx * TILE + (TILE - w) / 2, y=(ty + 1) * TILE - h, w=w, h=h)
```

(tile (1, 7) — her `P` — gives $(1 \times 32 + 6,\ 8 \times 32 - 28) = (38, 228)$; [[game-development/07-tile-maps|Tile Maps]] works this out.)

`update_player` now also takes the level, and ends like this instead of the flat floor:

```python
def update_player(p: Player, inp, level, dt: float) -> None:
    direction = (1 if inp.is_held("right") else 0) - (1 if inp.is_held("left") else 0)
    p.vx = approach(p.vx, direction * RUN_SPEED,
                    (RUN_ACCEL if direction != 0 else STOP_DECEL) * dt)

    if p.on_ground and inp.was_pressed("jump"):
        p.vy = -JUMP_SPEED
        p.on_ground = False

    p.vy = min(p.vy + GRAVITY * dt, MAX_FALL)   # velocity first, as before
    p.on_ground = False                         # move_y sets it again if she lands
    move_x(p, level, p.vx * dt)
    move_y(p, level, p.vy * dt)
```

`player.py` does not import `pygame` still — it imports `move_x`/`move_y` from `collide.py`, which imports the tile helpers from `level.py`. Three pure modules, no window anywhere.

In `main.py`, start Ada on her `P` tile instead of the hand-picked spot, pass the level in, and send her back to the start when she falls off the world:

```python
from player import new_player, update_player

start = find_tiles(level, "P")[0]
ada = new_player(*start)

# in update(dt), replacing the old update_player call:
update_player(ada, inp, level, dt)
if ada.y > level.height * TILE:      # fell off the roofs
    ada = new_player(*start)
```

(`ada` is assigned inside the nested `update`, so `main.py` needs `nonlocal ada` at the top of `update` — Python's rule for assigning to a variable from the enclosing function. The one-line version: `nonlocal ada` as the first line of `update`.)

**Done when** Ada stands on the first rooftop at (38, 228) instead of sinking into it, cannot walk through the platform at columns 5–8 (but can jump onto it), and falling into the gap at columns 8–9 puts her back at the start.

## Step 3: test it
<!-- bite: da60f916-26c1-4efb-bdd5-b88e93e2f686 -->

Replace `test_collide.py` with the fuller version (it uses a tiny level of its own), and update `test_player.py` for the new signature — same three tests as [[game-development/libraries/pygame/06-running-and-gravity|lesson 06]], now against a three-row fixture level whose bottom row is the floor:

```python
import unittest

from collide import Box, move_x, move_y, overlap_amount, overlaps
from level import parse_level
from loop import DT
from player import new_player, update_player

FLAT = parse_level(".....\n.....\n#####")


class FakeInput:
    def __init__(self, held=(), pressed=(), released=()):
        self._held = set(held)
        self._pressed = set(pressed)
        self._released = set(released)

    def is_held(self, action):
        return action in self._held

    def was_pressed(self, action):
        return action in self._pressed

    def was_released(self, action):
        return action in self._released


class TestPlayer(unittest.TestCase):
    def test_run_up(self):
        ada = new_player(0, 1)
        update_player(ada, FakeInput(), FLAT, DT)              # settle on the floor
        right = FakeInput(held={"right"})
        update_player(ada, right, FLAT, DT)
        self.assertAlmostEqual(ada.vx, 2000 / 60, places=6)   # 33.3 px/s after step 1
        for _ in range(6):
            update_player(ada, right, FLAT, DT)
        self.assertEqual(ada.vx, 220)                          # full speed on step 7

    def test_jump_height(self):
        ada = new_player(1, 1)
        update_player(ada, FakeInput(), FLAT, DT)
        top = ada.y
        update_player(ada, FakeInput(pressed={"jump"}), FLAT, DT)
        for _ in range(60):
            update_player(ada, FakeInput(), FLAT, DT)
            top = min(top, ada.y)
        self.assertAlmostEqual(36.0 - top, 101.7, places=1)
        self.assertTrue(ada.on_ground)

    def test_no_double_jump(self):
        ada = new_player(1, 1)
        update_player(ada, FakeInput(), FLAT, DT)
        update_player(ada, FakeInput(pressed={"jump"}), FLAT, DT)
        airborne_vy = ada.vy
        update_player(ada, FakeInput(pressed={"jump"}), FLAT, DT)   # pressed again mid-air
        self.assertLess(ada.vy, airborne_vy + 100)                  # gravity only
        self.assertNotEqual(ada.vy, -620 + 1800 / 60)
```

and `test_collide.py` gains the movement tests (keep [[game-development/libraries/pygame/08-collisions-1|lesson 08]]'s overlap tests above them):

```python
from collide import move_x, move_y
from level import parse_level


class Body(Box):
    vx = 0.0
    vy = 0.0
    on_ground = False


WALL = parse_level(".....#....\n.....#....\n##########")


class TestMove(unittest.TestCase):
    def test_wall_push(self):
        b = Body(138.0, 36.0, 20, 28)
        b.vx = 220.0
        hit = move_x(b, WALL, 220 / 60)     # right edge 158 -> 161.67, inside column 5
        self.assertTrue(hit)
        self.assertEqual(b.x, 140)          # flush against column 5 (x = 160)
        self.assertEqual(b.vx, 0)

    def test_landing(self):
        b = Body(40.0, 34.0, 20, 28)
        b.vy = 900.0
        hit = move_y(b, WALL, 900 / 60)     # falls 15 px into the floor row
        self.assertTrue(hit)
        self.assertEqual(b.y, 36)           # feet on top of row 2 (y = 64)
        self.assertTrue(b.on_ground)

    def test_standing_still_stays(self):
        b = Body(40.0, 36.0, 20, 28)
        move_y(b, WALL, 1.0)
        self.assertEqual(b.y, 36)

    def test_touching_a_wall_is_not_inside_it(self):
        b = Body(140.0, 36.0, 20, 28)       # right edge exactly at the wall, x = 160
        self.assertFalse(move_x(b, WALL, 0.0))
```

Run `python -m unittest test_collide test_player -v`. Note `Body` in the test: `move_x` only needs `x`, `y`, `w`, `h`, `vx` (and `vy`, `on_ground` for `move_y`) — any object with those attributes is a body, which is why `Player` and, in [[game-development/libraries/pygame/13-goats-1|lesson 13]], `Goat` work unchanged.

**Done when** all seven tests pass: the wall push to 140, the landing at 36 on the ground, standing still staying at 36, touching exactly not counting as inside — and the run-up and the 101.7 px jump, now against real tiles.

## Your project so far
<!-- bite: 580ff72b-02dc-4d22-b278-ac42ee4f4fdf -->

```text
rooftop-runner/
├── main.py             Ada starts on P, respawns after a fall
├── collide.py          Box, overlaps, overlap_amount, move_x, move_y
├── player.py           a Player that moves through the level (no more flat floor)
├── level.py, input.py, loop.py
└── test_*.py
```

## Common pitfalls
<!-- bite: 08a038b6-396b-4c47-943c-b5cfd3f3c2b2 -->

1. **Moving both axes, then resolving.** Ada snags on the seams between floor tiles and sticks to corners. One axis at a time: x, then y, is the whole trick.
2. **Not resetting `on_ground` before the moves.** She keeps last step's landing and can jump in mid-air after walking off a ledge. `move_y` sets it again only if she lands this step.
3. **Removing the `EPS`.** She sticks to walls she's only touching, and `move_x` with `dx = 0` against a wall pushes her out of a tile she was never inside.
4. **Forgetting `nonlocal ada` in `update`.** Reassigning `ada = new_player(...)` inside the nested function without it creates a local variable and raises `UnboundLocalError` on the first fall.

## Check your understanding
<!-- bite: 81f74a69-032e-4df5-9fc2-9a9bfef2b6d6 -->

1. <!-- q: exact id="21db8c16" answer="168" -->
   Tiles are 32 px. A goat 24 px wide walks right and its right edge enters solid column 6. Where is its x after `move_x` pushes it back?

   <details><summary>Answer</summary>

   **Formula:** $x = tx \times \text{TILE} - w$. **What we know:** $tx = 6$, TILE $= 32$, $w = 24$. $x = 6 \times 32 - 24 = 192 - 24 = \mathbf{168}$.

   </details>

2. <!-- q: exact id="e7cf57c9" answer="128" -->
   Tiles are 32 px. Ada jumps and her top edge enters solid row 3. Where is her y after `move_y` pushes her back down?

   <details><summary>Answer</summary>

   **Formula:** $y = (ty + 1) \times \text{TILE}$. **What we know:** $ty = 3$. $y = 4 \times 32 = \mathbf{128}$ — just below row 3. Her upward speed becomes 0 and she starts to fall.

   </details>

3. <!-- q: mcq id="7c64c44c" -->
   Why do `move_x` and `move_y` subtract a tiny `EPS` from the right and bottom edges?

   - [x] so a box exactly touching a tile isn't counted as inside it
   - [ ] to stop tunnelling
   - [ ] to make movement smoother
   - [ ] because floats can't hold 32

   <details><summary>Answer</summary>

   An edge at exactly $x = 160$ is the first pixel of the next tile. Without the epsilon, a box resting against a wall would count as inside it, and the push-back would shove it a whole tile away from the wall it was touching.

   </details>

## Before moving on
<!-- bite: 662b6be5-fccd-4550-93e3-d1bfe4c478a5 -->

You're done when Ada stands on the rooftops, walks into walls, lands on platforms, falls through gaps back to the start, and all seven tests pass.

**Next:** [[game-development/libraries/pygame/10-jumping-that-feels-good|Jumping That Feels Good]]. The jump is honest now, and harsh. Next, the three rules that make it fair.

## About this lesson
<!-- bite: 52fe5220-9b36-4cdc-aa13-a84137a1090b -->

- **Level:** intermediate. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/09-collisions-2/index|Canvas and Three.js 08]] with the same push-backs and numbers.
- **Written:** 2026-12-12.
