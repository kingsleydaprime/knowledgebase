---
id: 39c8cf43-acea-4367-8d11-54eaefcc8462
---

# Collisions 1: Boxes That Overlap

**Two boxes overlap when they overlap on the x axis AND on the y axis — four comparisons, and every 2D game you will ever write starts with exactly this test.**

## Before you start
<!-- bite: a2db1151-6f39-46f6-bb4e-ceabe1de8956 -->

You have [[game-development/libraries/pygame/07-the-level-as-a-grid|The Level as a Grid]]: level 1 is drawn from `levels/level1.txt`, and Ada runs and jumps on the flat floor at $y = 288$, sunk into the top rooftop row. Read [[game-development/08-collision-detection|Collision Detection]], which works the overlap test through three cases — overlapping, touching, and overlapping on one axis only.

After this lesson you will be able to:

- write `overlaps` and `overlap_amount` for boxes with an `x`, `y`, `w` and `h`;
- say why touching edges do not count as overlapping;
- collect puff-puff by touch in `main.py`.

## What a box overlap test is
<!-- bite: 314b95cb-2a86-4d23-9aea-3e8318e275f0 -->

How does the game know two things touch? Ada still runs through the rooftops as if they were painted on, held up by [[game-development/libraries/pygame/06-running-and-gravity|lesson 06]]'s flat floor. Now we give the game a way to know when two things touch, and proves it on screen the first safe way there is: puff-puff that disappears when Ada jumps into it. Making the rooftops solid is [[game-development/libraries/pygame/09-collisions-2|lesson 09]].

## Terms used in this lesson
<!-- bite: a09cada8-ac44-437f-beb5-07dd480c4ec1 -->

1. **Box**: A box is an axis-aligned rectangle described by its top-left corner $(x, y)$ and its size $(w, h)$ — the same shape `pygame.draw.rect` draws. Ada, a puff-puff and a tile are all boxes.
2. **Overlap**: Two boxes overlap when the area they share has positive width *and* positive height. Sharing only an edge or a corner is touching, not overlapping.
3. **Axis-aligned**: Axis-aligned means the box's sides are parallel to the screen's axes — no rotation. Every box in this game is axis-aligned, which is why four comparisons are enough.

## Where we stopped
<!-- bite: ee45e796-73f9-41e6-ba52-5c5cae0f7b2d -->

Ada runs and jumps on a flat line at $y = 288$ and is drawn over the rooftops, ignoring them. Puff-puff are drawn from the level text but cannot be collected.

## Step 1: the module
<!-- bite: f9f26c18-69fa-4f55-ad61-257100fceeeb -->

Make `collide.py`:

```python
# Boxes, and whether two of them overlap.
from dataclasses import dataclass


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
```

Nothing here mentions Pygame, Ada or tiles: any object with `x`, `y`, `w` and `h` attributes works, which is why the `Player` from [[game-development/libraries/pygame/06-running-and-gravity|lesson 06]] and the puff-puff below can be tested against each other directly. Read the test as two sentences: "they overlap on x" is `a.x < b.x + b.w and b.x < a.x + a.w`, and the boxes overlap only when that *and* the y version are both true.

![Three pairs of boxes: overlapping by 20 by 20, touching at an edge (not overlapping), and overlapping on x but not on y](../../images/gd-aabb-cases.svg)

The strict `<` matters: in the middle picture the boxes share the edge $x = 100$, and `100 < 100` is false, so they do not overlap. [[game-development/libraries/pygame/09-collisions-2|Lesson 09]] leans on this — Ada standing exactly on a rooftop, her feet at $y = 256$ and the roof top at 256, is *touching* it, not inside it.

## Step 2: collect puff-puff by touch
<!-- bite: 335df22b-3c94-4e4d-b175-bc8cffece6dc -->

In `main.py`, keep the puff-puff as objects with a `got` flag instead of drawing them straight from the level text. Near the top of the file, next to the colours:

```python
from dataclasses import dataclass


@dataclass
class Puff:
    x: float
    y: float
    w: int = 16
    h: int = 16
    got: bool = False
```

After the level is loaded:

```python
from collide import overlaps

puffs = [Puff(tx * TILE + 8, ty * TILE + 8) for tx, ty in find_tiles(level, "*")]
```

In `update(dt)`, after Ada moves:

```python
for puff in puffs:
    if not puff.got and overlaps(ada, puff):
        puff.got = True
```

And in the draw code from [[game-development/libraries/pygame/07-the-level-as-a-grid|lesson 07]], draw the puff-puff you have not collected yet, from the list instead of the text:

```python
for puff in puffs:
    if not puff.got:
        pygame.draw.rect(screen, PUFF, (round(puff.x), round(puff.y), puff.w, puff.h))
```

(delete the old `for tx, ty in find_tiles(level, "*")` draw loop.)

**Done when** jumping into the first puff-puff — the one just above Ada's start on the left — makes it disappear, and it stays gone.

## Step 3: test it
<!-- bite: 4ac15a5c-1c38-46df-9506-bd8d9071f3a0 -->

Make `test_collide.py`. Besides the three cases in the picture, it checks that Ada standing exactly on a rooftop only touches it:

```python
import unittest

from collide import Box, overlap_amount, overlaps


class TestOverlap(unittest.TestCase):
    def test_picture_cases(self):
        a = Box(40, 40, 60, 50)
        self.assertTrue(overlaps(a, Box(80, 70, 60, 50)))
        self.assertEqual(overlap_amount(a, Box(80, 70, 60, 50)), (20, 20))
        self.assertFalse(overlaps(a, Box(100, 60, 60, 50)))   # touching edges only
        self.assertEqual(overlap_amount(a, Box(100, 60, 60, 50)), (0, 30))
        self.assertFalse(overlaps(a, Box(70, 110, 60, 40)))   # overlap on x, not on y
        self.assertEqual(overlap_amount(a, Box(70, 110, 60, 40)), (30, 0))

    def test_puff_puff(self):
        ada = Box(60, 190, 20, 28)
        puff = Box(72, 200, 16, 16)
        self.assertTrue(overlaps(ada, puff))
        self.assertEqual(overlap_amount(ada, puff)[0], 8)

    def test_standing_on_a_roof_only_touches_it(self):
        ada = Box(0, 228, 20, 28)          # feet at 256
        roof = Box(0, 256, 32, 32)         # top at 256
        self.assertFalse(overlaps(ada, roof))


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_collide -v`.

**Done when** the three tests pass.

## Your project so far
<!-- bite: b11b62b4-fc1f-4edf-8490-7c8bff90899f -->

```text
rooftop-runner/
├── main.py             puff-puff collected by overlap
├── collide.py          Box, overlaps, overlap_amount
├── level.py, player.py, input.py, loop.py
└── test_loop.py, test_input.py, test_player.py, test_level.py, test_collide.py
```

## Common pitfalls
<!-- bite: f282ce29-2321-48f4-b2ef-8290b4af6986 -->

1. **Using `<=` in `overlaps`.** Then touching counts as overlapping, and [[game-development/libraries/pygame/09-collisions-2|lesson 09]]'s standing-on-the-floor case breaks: Ada flush against a wall would read as inside it.
2. **Mixing a puff-puff's tile with its box.** The tile is 32 px; the puff-puff box is 16 px, inset 8 px from the tile's corner. Test against the box she actually touches.
3. **Forgetting `got`.** Without the flag the check passes on every step she stands there, and the puff-puff would be collected over and over (you will ever so slightly care about this in [[game-development/libraries/pygame/15-sound-and-volume|lesson 15]], when collecting makes a sound).

## Check your understanding
<!-- bite: e0bdbea7-818f-4493-955c-46fab356bc78 -->

1. <!-- q: mcq id="10610481" -->
   Box A is at (0, 0), 32 × 32. Box B is at (32, 0), 32 × 32. What does `overlaps(A, B)` return?

   - [ ] true
   - [x] false

   <details><summary>Answer</summary>

   A ends at $x = 32$ where B starts; `32 < 32` is false. They touch, but don't overlap — the strict `<` is doing exactly this job.

   </details>

2. <!-- q: exact id="b875205f" answer="8" -->
   A puff-puff box is at (72, 200), 16 × 16. Ada is at (60, 190), 20 × 28. What is $dx$ from `overlap_amount`?

   <details><summary>Answer</summary>

   **Formula:** $dx = \min(a.x + a.w,\ b.x + b.w) - \max(a.x,\ b.x)$, clamped at 0. **What we know:** Ada's right edge is $60 + 20 = 80$; the puff-puff's is $72 + 16 = 88$. $dx = \min(80, 88) - \max(60, 72) = 80 - 72 = \mathbf{8}$.

   </details>

3. <!-- q: exact id="f867a200" answer="20" -->
   In the picture's first pair, A is at (40, 40), 60 × 50, and B is at (80, 70), 60 × 50. What is $dy$ from `overlap_amount`?

   <details><summary>Answer</summary>

   **Formula:** $dy = \min(a.y + a.h,\ b.y + b.h) - \max(a.y,\ b.y)$. **What we know:** A's bottom is $40 + 50 = 90$; B's is $70 + 50 = 120$. $dy = \min(90, 120) - \max(40, 70) = 90 - 70 = \mathbf{20}$.

   </details>

## Before moving on
<!-- bite: b49ddbb6-ce76-4fe5-ab08-25ad0c7468db -->

You're done when the puff-puff disappears on touch, the three tests pass, and you can say why a box exactly touching a tile is not overlapping it.

**Next:** [[game-development/libraries/pygame/09-collisions-2|Collisions 2: Pushing Out of the Tiles]]. Knowing they overlap is half the job. Next, Ada stands on the rooftops instead of the flat line.

## About this lesson
<!-- bite: 9bffa260-c53e-4b02-8fff-a22778e04d33 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/08-collisions-1/index|Canvas and Three.js 07]] with the same boxes and numbers.
- **Written:** 2026-12-12.
