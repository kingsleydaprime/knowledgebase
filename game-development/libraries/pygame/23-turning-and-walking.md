---
id: eed7c57e-1de6-4c41-81e6-8f6c793a98f1
---

# Turning and Walking

**Turning rotates two vectors at once — her direction and her camera plane — by the same angle, and walking adds her direction, scaled by speed and time, to her position.**

## Before you start
<!-- bite: 24a75ea2-4228-4864-9b57-eb193a399960 -->

You have [[game-development/libraries/pygame/22-walls-in-perspective|Walls in Perspective]]: a fixed view down the top walkway. The rotation is the 2D rotation from Rooftop Runner's world, applied to a direction instead of a sprite; the timing is [[game-development/libraries/pygame/03-the-game-loop-1|The Game Loop 1]]'s delta time, which this lesson returns to after the fixed timestep of [[game-development/libraries/pygame/04-the-game-loop-2|lesson 04]]–[[game-development/libraries/pygame/10-jumping-that-feels-good|lesson 10]].

After this lesson you will be able to:

- hold Ada's facing as a direction vector and a plane, and rotate both together;
- turn with the left and right arrows and walk forward and back with up/down or W/S;
- say why she currently walks through stalls, and what changes next lesson.

## What turning and walking are
<!-- bite: f165aff2-f6d1-4fcb-9e77-085907b89b16 -->

How does Ada look round and walk? At 2 cells a second (the Canvas Ada's 4 m/s in 2 m cells) and a turn rate of 2.4 radians a second, Ada can now look and walk down the market's walkways — straight through stalls, which [[game-development/libraries/pygame/24-colliding-with-stalls|lesson 24]] fixes properly. Rows increase downwards on this map, so a positive angle turns clockwise as seen from above: east rotates to south.

## Terms used in this lesson
<!-- bite: e4228691-0adc-4cd2-920c-cb508f29a429 -->

1. **Direction**: Her direction is the unit vector she faces. Rotating the view means rotating this vector; nothing else about her changes.
2. **Plane**: Her camera plane is the vector square across her direction, length 0.66. It must rotate by exactly the same angle, or the view shears — the plane is what makes the left and right edges of the screen.
3. **Delta time**: Delta time is the seconds since the last frame, from `Clock.tick()` with no argument. Movement per frame is speed × delta time, so she moves 2 cells a second at any frame rate.

## Where we stopped
<!-- bite: bab0b52c-5f0e-4b61-9820-1d965f9b38e3 -->

Ada stands at $(1.5, 1.5)$ facing east, seeing the corridor ahead. The arrow keys do nothing.

## Step 1: the module
<!-- bite: 38a94028-cbc6-4053-9af7-da3d890f280b -->

Make `player3d.py`:

```python
# Ada in the maze: a position in cell units, a direction she faces, and the
# camera plane that sits square across that direction.
import math
from dataclasses import dataclass

WALK_SPEED = 2.0       # cells a second (4 m/s in the Three.js market's 2 m cells)
TURN_SPEED = 2.4       # radians a second, about 137 degrees a second


@dataclass
class Player3D:
    x: float
    y: float
    dir_x: float = 1.0
    dir_y: float = 0.0
    plane_x: float = 0.0
    plane_y: float = 0.66


def rotate(p: Player3D, angle: float) -> None:
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    p.dir_x, p.dir_y = (p.dir_x * cos_a - p.dir_y * sin_a,
                        p.dir_x * sin_a + p.dir_y * cos_a)
    p.plane_x, p.plane_y = (p.plane_x * cos_a - p.plane_y * sin_a,
                            p.plane_x * sin_a + p.plane_y * cos_a)


def step(p: Player3D, move: float, turn: float, dt: float) -> None:
    # move is -1, 0 or 1 (back, still, forward); turn likewise (left, still, right).
    rotate(p, turn * TURN_SPEED * dt)
    p.x += p.dir_x * move * WALK_SPEED * dt
    p.y += p.dir_y * move * WALK_SPEED * dt
```

Rotation by $\theta$ sends $(x, y)$ to $(x\cos\theta - y\sin\theta,\ x\sin\theta + y\cos\theta)$ — the same matrix both vectors get, so the plane stays square across the direction and both keep their lengths: east $(1, 0)$ turned a quarter-turn clockwise (rows point down, so positive is clockwise from above) becomes south $(0, 1)$, and the plane $(0, 0.66)$ becomes $(-0.66, 0)$. `step` turns *first*, then walks along the new facing — hold right-arrow and up together and she curves like a car, not like a crab.

## Step 2: keys, timing, and the walk
<!-- bite: dfdd59c0-685e-4f11-8652-8f56772c9352 -->

In `main.py`, replace the fixed numbers with a `Player3D`, read the held keys each frame, and time the step with a variable delta:

```python
from player3d import Player3D, step

player = Player3D(1.5, 1.5)
clock = pygame.time.Clock()

# in the loop:
dt = clock.tick() / 1000                       # seconds since the last frame
keys = pygame.key.get_pressed()
turn = (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
move = (1 if keys[pygame.K_UP] or keys[pygame.K_w] else 0) \
     - (1 if keys[pygame.K_DOWN] or keys[pygame.K_s] else 0)
step(player, move, turn, dt)
draw_walls(screen, ROWS, player.x, player.y,
           player.dir_x, player.dir_y, player.plane_x, player.plane_y)
```

**Done when** left and right turn the view smoothly at any frame rate, up/W walks forward along wherever she faces, down/S backs up, and turning while walking curves. She will walk through stalls — that is next lesson's whole subject, and it is fine for one lesson: you are learning what collision has to stop.

## Step 3: test it
<!-- bite: 7f249588-010e-45a7-b0f9-01182938880d -->

Make `test_player3d.py`:

```python
import math
import unittest

from player3d import Player3D, rotate, step


class TestPlayer3D(unittest.TestCase):
    def test_rotate_quarter_turn(self):
        p = Player3D(1.5, 1.5)
        rotate(p, math.pi / 2)
        self.assertAlmostEqual(p.dir_x, 0)
        self.assertAlmostEqual(p.dir_y, 1)
        self.assertAlmostEqual(p.plane_x, -0.66)
        self.assertAlmostEqual(p.plane_y, 0)

    def test_walk_forward(self):
        p = Player3D(1.5, 1.5)
        step(p, 1, 0, 0.5)
        self.assertEqual((p.x, p.y), (2.5, 1.5))

    def test_turn_left_then_walk_north(self):
        p = Player3D(1.5, 1.5)
        step(p, 0, -1, (math.pi / 2) / 2.4)   # a quarter-turn left at turn speed
        step(p, 1, 0, 0.25)
        self.assertAlmostEqual(p.y, 1.0)
        self.assertAlmostEqual(p.x, 1.5)
```

Run `python -m unittest test_player3d -v`.

**Done when** the quarter-turn lands facing south with the plane swung round too, half a second of walking east moves exactly one cell (2 cells/s × 0.5 s), and a left quarter-turn then 0.25 s forward puts her half a cell north: $1.5 - 2 \times 0.25 = 1.0$.

## Your project so far
<!-- bite: 436b5c40-f46d-4499-8c2e-6be43305fbf2 -->

```text
market-maze-pygame/
├── main.py             held keys, delta time, step(), draw through her facing
├── player3d.py         Player3D, rotate, step
├── view.py, market.py, rays.py, market.txt
└── test_*.py
```

## Common pitfalls
<!-- bite: ec7e8cac-71af-4625-bf41-3293f6928bb0 -->

1. **Rotating the direction but not the plane.** The view shears a little more every frame and the walls smear. Both vectors, same angle, every time — that pair is the whole camera.
2. **Moving before turning.** Step order decides whether a turning walk curves or sidesteps. Turn first (as `step` does): hold up + right and she drives in an arc.
3. **Fixed per-frame movement.** `x += 2` a frame is 120 cells a second on a 60 Hz screen and 288 on a 144 Hz one — [[game-development/libraries/pygame/03-the-game-loop-1|lesson 03]]'s crawl, in 3D. Speed × `dt`, always.

## Check your understanding
<!-- bite: db60c929-91e8-47a9-8328-642f5fdadd48 -->

1. <!-- q: exact id="697c9b5e" answer="-1" -->
   Ada faces east, $(1, 0)$. She turns left (counterclockwise from above, negative angle) by a quarter-turn. What is her new direction's y component?

   <details><summary>Answer</summary>

   East turned left points north, $(0, -1)$ on a rows-down map: the y component is $\mathbf{-1}$.

   </details>

2. <!-- q: exact id="a28324e9" answer="2.5" -->
   She walks forward for half a second at 2 cells a second, from $x = 1.5$ facing east. Where is she?

   <details><summary>Answer</summary>

   **Formula:** $x += \text{speed} \times dt$. $1.5 + 2 \times 0.5 = \mathbf{2.5}$.

   </details>

3. <!-- q: exact id="0bb46cd5" answer="0.66" -->
   Her plane starts at $(0, 0.66)$. After *any* rotation, what is the length of her plane vector?

   <details><summary>Answer</summary>

   Rotation preserves lengths, and the plane is never rescaled: $\mathbf{0.66}$, before and after every turn. (If it drifts, something is normalising one vector and not the other.)

   </details>

## Before moving on
<!-- bite: e2f206c5-dd6d-4c67-8589-8f06487a171c -->

You're done when she turns and walks by the arrows at any frame rate, the rotation tests pass, and you have walked through at least one stall on purpose.

**Next:** [[game-development/libraries/pygame/24-colliding-with-stalls|Colliding with Stalls]]. Through-stall walking was allowed for exactly one lesson.

## About this lesson
<!-- bite: c3f8ff3e-ae61-43b7-a27e-3fd1b3989236 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/25-moving-relative-to-the-camera/index|Canvas and Three.js 24]] — there "forward" is away from a third-person camera; here it is her own facing vector.
- **Written:** 2026-12-12.
