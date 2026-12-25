---
id: 6b9cfc93-9e19-46e5-8f41-607e33d33490
---

# Goats 1: Patrol

**A goat is a body with a direction: it walks at a steady speed, looks one pixel ahead for a wall or a drop, and turns round before either.**

## Before you start
<!-- bite: 0ad536d6-7162-43e7-9c0e-62ee2a78adf0 -->

You have [[game-development/libraries/pygame/12-sprites-and-animation|Sprites and Animation]]: Ada runs, jumps and animates over the whole level, alone. Read [[game-development/13-enemy-state-machines|Enemy State Machines]], sections 1 and 4 (patrol, and why a state machine at all).

After this lesson you will be able to:

- make a goat a body, so `move_x` and `move_y` move it like Ada;
- look one pixel ahead for a wall or a drop and turn round;
- spawn every `G` in the level.

## What a patrolling goat is
<!-- bite: b77e766f-5fef-4a3b-811a-331348799981 -->

How does a goat walk without falling off the roof? Level 1 has one `G` at tile (12, 7). Now we turn that letter into a goat patrolling its rooftop — reusing Ada's `move_x`/`move_y`, so goats land, stop at walls and fall exactly like she does. Touching Ada comes in [[game-development/libraries/pygame/14-goats-2|lesson 14]].

## Terms used in this lesson
<!-- bite: 6fc417e9-d8ed-4481-81e8-32c893684c08 -->

1. **Patrol**: Patrol is an enemy walking a set route back and forth — here, one rooftop, turning at whatever ends it: a wall or a drop.
2. **Blocked ahead**: Blocked ahead means the tile one pixel in front of the goat's leading foot is solid (a wall), or the tile below that is empty (a drop). Either way, turn.
3. **State machine**: A state machine is a small set of named modes (`patrol`, soon `chase`) plus the rules for switching between them. This lesson builds the first state; [[game-development/libraries/pygame/14-goats-2|lesson 14]] adds the second.

## Where we stopped
<!-- bite: c54bc713-4257-42c9-bcf9-8e01cc2d9479 -->

Ada animates over the whole level. The `G` in the level text is still just a letter.

## Step 1: the module
<!-- bite: 8dbca80d-da29-4630-9987-267f40ad6fc6 -->

Make `enemy.py`:

```python
# The goat: walks up and down its rooftop, turning at walls and drops.
from dataclasses import dataclass

from collide import move_x, move_y
from level import TILE, is_solid, to_tile
from player import GRAVITY, MAX_FALL

PATROL_SPEED = 60     # px/s


@dataclass
class Goat:
    x: float
    y: float
    w: int = 24
    h: int = 20
    vx: float = 0.0
    vy: float = 0.0
    on_ground: bool = False
    dir: int = -1
    alive: bool = True


def new_goat(tx: int, ty: int) -> Goat:
    w, h = 24, 20
    return Goat(x=tx * TILE + (TILE - w) / 2, y=(ty + 1) * TILE - h, w=w, h=h)


# Is there a wall in front, or no floor in front? Then turn round.
def blocked_ahead(g: Goat, level) -> bool:
    ahead_x = g.x + g.w + 1 if g.dir > 0 else g.x - 1
    tx = to_tile(ahead_x)
    feet = to_tile(g.y + g.h - 1)
    return is_solid(level, tx, feet) or not is_solid(level, tx, feet + 1)


def update_goat(g: Goat, level, dt: float) -> None:
    if not g.alive:
        return
    if blocked_ahead(g, level):
        g.dir = -g.dir
    g.vx = g.dir * PATROL_SPEED
    g.vy = min(g.vy + GRAVITY * dt, MAX_FALL)
    g.on_ground = False
    move_x(g, level, g.vx * dt)
    move_y(g, level, g.vy * dt)
```

`blocked_ahead` looks from the goat's **leading edge**, one pixel past it: the tile at its feet level (solid means a wall — the little rooftop block at columns 15–16, row 7), and the tile below that (empty means the gap at columns 8–9). It takes `GRAVITY` and `MAX_FALL` from `player.py`, so a goat that does fall, falls exactly like Ada.

![The goat patrols between the drop at column 9 and the wall at column 15, turning round at each](../../images/gd-goat-patrol.svg)

## Step 2: spawn and draw them
<!-- bite: 7724224e-ef8b-4bf8-b24b-cb72d584314d -->

In `main.py`:

```python
from enemy import new_goat, update_goat

goats = [new_goat(tx, ty) for tx, ty in find_tiles(level, "G")]

# in update(dt), after Ada moves:
for goat in goats:
    update_goat(goat, level, dt)

# in draw(), with the other world drawing (minus the camera):
for goat in goats:
    if goat.alive:
        pygame.draw.rect(screen, GOAT, (round(goat.x) - cam_x, round(goat.y), goat.w, goat.h))
```

with `GOAT = (107, 114, 128)` defined with the other colours. The goat is a grey box for now; a goat sprite sheet would work exactly like Ada's in [[game-development/libraries/pygame/12-sprites-and-animation|lesson 12]].

**Done when** the goat walks left from its start at (388, 236), turns at the gap, walks right, turns at the little wall of rooftop at column 15, and keeps going for ever. Ada passes straight through it: touching comes next lesson.

## Step 3: test it
<!-- bite: 18fd80c7-05e7-4a52-adb3-6c365ad40a39 -->

Make `test_enemy.py`. It runs twenty seconds of patrol on the real level 1 (downloaded in [[game-development/libraries/pygame/07-the-level-as-a-grid|lesson 07]]) and prints how far the goat walked:

```python
import unittest
from pathlib import Path

from enemy import new_goat, update_goat
from level import parse_level
from loop import DT

LEVEL = parse_level(Path(__file__).parent.joinpath("levels/level1.txt").read_text())


class TestGoat(unittest.TestCase):
    def test_patrol_between_drop_and_wall(self):
        goat = new_goat(12, 7)
        self.assertEqual((goat.x, goat.y), (388, 236))
        turns = 0
        prev_dir = goat.dir
        xs = []
        for _ in range(20 * 60):
            update_goat(goat, LEVEL, DT)
            if goat.dir != prev_dir:
                turns += 1
                prev_dir = goat.dir
            xs.append(goat.x)
        print(f"patrolled x {min(xs):.1f} to {max(xs):.1f}, turned {turns} times")
        self.assertGreater(turns, 5)
        self.assertLess(min(xs), 340)
        self.assertGreater(max(xs), 450)
```

Run `python -m unittest test_enemy -v`.

**Done when** the test passes and prints `patrolled x 320.0 to 455.0, turned 9 times` for the twenty seconds — the exact turn count can be one off, depending on the step it turns on.

## Your project so far
<!-- bite: d305da70-c97a-4c87-8fa0-23894eecef6e -->

```text
rooftop-runner/
├── main.py             goats spawned from G, updated and drawn
├── enemy.py            Goat, new_goat, blocked_ahead, update_goat (patrol only)
├── anim.py, camera.py, player.py, collide.py, level.py, input.py, loop.py
└── test_*.py
```

## Common pitfalls
<!-- bite: dc79fb91-35aa-4a1c-8b47-1b986bb90ff5 -->

1. **Looking ahead from the centre.** The goat turns half a body too late and hangs over the drop. Look from its leading edge, one pixel past it.
2. **Checking the tile at its feet only.** It finds walls but walks straight off ledges. Check below the ahead tile as well — a drop is blocked too.
3. **A separate movement system for enemies.** Reusing `move_x`/`move_y` means goats land, stop at walls and fall exactly like Ada, with none of the physics written twice.

## Check your understanding
<!-- bite: e2577245-90cf-47b0-bf3f-7272a01960f9 -->

1. <!-- q: exact id="152ff6c0" answer="164" -->
   Tiles are 32 px. A goat 24 px wide spawns from a `G` at tile (5, 3), centred across its tile. What is its x?

   <details><summary>Answer</summary>

   **Formula:** $x = tx \times \text{TILE} + (\text{TILE} - w) / 2$. **What we know:** $tx = 5$, TILE $= 32$, $w = 24$. $x = 5 \times 32 + (32 - 24) / 2 = 160 + 4 = \mathbf{164}$.

   </details>

2. <!-- q: exact id="c33afea8" answer="135" -->
   A goat patrols at 60 px/s with steps of 1/60 s. How many steps does it take to walk 135 px?

   <details><summary>Answer</summary>

   **Formula:** $\text{steps} = \text{distance} / (\text{speed} \times dt)$. **What we know:** $60 \times (1/60) = 1$ px per step. $135 / 1 = \mathbf{135}$ steps (2.25 s).

   </details>

3. <!-- q: mcq id="d6fc6228" -->
   When does `blocked_ahead` return true?

   - [x] the tile one pixel ahead at its feet is solid, or the tile below that is empty
   - [ ] Ada is in front of it
   - [ ] it has walked 160 px
   - [ ] it's on the ground

   <details><summary>Answer</summary>

   A solid tile ahead is a wall; an empty tile under the next step is a drop. Either way it turns — Ada has nothing to do with it yet, that is [[game-development/libraries/pygame/14-goats-2|lesson 14]].

   </details>

## Before moving on
<!-- bite: 951e055c-6f93-4be9-b28d-e24a26d718ff -->

You're done when the goat patrols its roof between the gap and the wall, for ever, and the test passes with its printed range.

**Next:** [[game-development/libraries/pygame/14-goats-2|Goats 2: Chasing and Stomping]]. A goat that ignores Ada isn't much of a guard.

## About this lesson
<!-- bite: c786270f-470f-4445-ba4e-12ae47754b46 -->

- **Level:** intermediate. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/13-goats-1/index|Canvas and Three.js 12]] with the same patrol route and numbers.
- **Written:** 2026-12-12.
