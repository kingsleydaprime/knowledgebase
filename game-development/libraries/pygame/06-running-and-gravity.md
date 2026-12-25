---
id: 78dd2148-d58b-49bc-8771-c42b6c0d08c5
---

# Running and Gravity

**Velocity is speed with a direction, and gravity is velocity that grows every step; position is updated from velocity, never the other way round.**

## Before you start
<!-- bite: da036d61-f80b-433c-a8c4-dc054b3fbdba -->

You have [[game-development/libraries/pygame/05-input-and-actions|Input and Actions]]: Ada's box moves left and right by actions, in fixed 1/60 s steps. Read [[game-development/06-movement-and-gravity|Movement and Gravity]], which works the run-up and the jump arc through by hand — including why the game's jump peaks at 101.7 px, not the formula's 106.8.

After this lesson you will be able to:

- keep Ada's state in a `Player` object: position, velocity, size, on the ground;
- speed her up and slow her down with `approach`, without overshooting;
- jump and fall with gravity, landing on a flat floor, once per press.

## What velocity and gravity are
<!-- bite: 021da22f-e32e-430b-a862-5c99a27b875e -->

How does Ada speed up, jump and fall? Ada currently slides at full speed and stops dead, and she cannot leave the ground. Now we give her a `Player` with real numbers: acceleration up to run speed, a jump, falling capped at a top speed, and landing on the flat rooftop strip. The tile map replaces that strip in [[game-development/libraries/pygame/07-the-level-as-a-grid|lesson 07]].

## Terms used in this lesson
<!-- bite: c53ab3d1-9981-426a-ac2b-7bf0f42aba77 -->

1. **Velocity**: Velocity (`vx`, `vy`) is how fast the position changes, in pixels per second, with a sign for direction. Negative $v_y$ means moving up, because $y$ grows downwards.
2. **Gravity**: Gravity is acceleration downwards: every step adds $g \times dt$ to $v_y$. It changes velocity; velocity changes position.
3. **On ground**: `on_ground` is true while Ada stands on a surface. Jumping is allowed only from it, which is what stops every mid-air press becoming another jump.

## Where we stopped
<!-- bite: fe6aae45-d131-4cfe-9979-cdd6edaa323b -->

`main.py` moves a box by held actions at a fixed speed, clamped to the window. There is no vertical movement and no memory of speed.

## Step 1: the module
<!-- bite: bee9219e-f208-465c-9b0b-f449c4813c31 -->

Make `player.py`:

```python
# Ada: running and jumping, with a flat floor for now (tiles come in lesson 08).
from dataclasses import dataclass

GRAVITY = 1800        # px/s^2, pulling down
RUN_SPEED = 220       # px/s, top running speed
RUN_ACCEL = 2000      # px/s^2, speeding up while a direction is held
STOP_DECEL = 2400     # px/s^2, slowing down when nothing is held
JUMP_SPEED = 620      # px/s, upward speed at take-off
MAX_FALL = 900        # px/s, never fall faster than this
FLOOR_Y = 288         # the top of the rooftop strip


@dataclass
class Player:
    x: float
    y: float
    w: int = 20
    h: int = 28
    vx: float = 0.0
    vy: float = 0.0
    on_ground: bool = False


def approach(v: float, target: float, max_delta: float) -> float:
    """Move v towards target by at most max_delta, without overshooting."""
    if v < target:
        return min(v + max_delta, target)
    return max(v - max_delta, target)


def update_player(p: Player, inp, dt: float) -> None:
    direction = (1 if inp.is_held("right") else 0) - (1 if inp.is_held("left") else 0)
    p.vx = approach(p.vx, direction * RUN_SPEED,
                    (RUN_ACCEL if direction != 0 else STOP_DECEL) * dt)

    if p.on_ground and inp.was_pressed("jump"):
        p.vy = -JUMP_SPEED
        p.on_ground = False

    p.vy = min(p.vy + GRAVITY * dt, MAX_FALL)   # velocity first...
    p.x += p.vx * dt                            # ...then position
    p.y += p.vy * dt

    if p.y + p.h >= FLOOR_Y:                    # the floor
        p.y = FLOOR_Y - p.h
        p.vy = 0
        p.on_ground = True
```

Every number at the top is something you tune by playing. Try `GRAVITY = 1200` later and feel how floaty it gets — lower gravity, longer hang time, same jump speed.

## Step 2: use it
<!-- bite: e8a72329-dade-4f98-b0e7-07f7e5cd2d02 -->

In `main.py`, replace the `state` dict and the old `update` with a player:

```python
from player import Player, update_player

ada = Player(x=100.0, y=260.0)

def update(dt: float) -> None:
    update_player(ada, inp, dt)
    inp.end_step()
```

and draw her from the player:

```python
pygame.draw.rect(screen, ADA, (round(ada.x), round(ada.y), ada.w, ada.h))
```

(delete the `state` dict, the old move line, and the window clamp from [[game-development/libraries/pygame/05-input-and-actions|lesson 05]] — the floor in `player.py` owns her $y$ now, and horizontal clamping to the level arrives with the tiles.)

![The jump arc step by step: the formula says 106.8 px, the game reaches 101.7 px at step 20](../../images/gd-jump-arc.svg)

**Done when** Ada takes a few steps to reach full speed, slides briefly to a stop when you let go, and jumps about three of her own heights — 101.7 px at the peak — once per Space press, landing back on the strip.

## Step 3: test it
<!-- bite: 69fdf15d-d005-45d0-8526-cc074faa539e -->

Make `test_player.py`. Note the fake input: `player.py` is tested against a stand-in object with the same three questions, which is the payoff for keeping the rules separate from Pygame:

```python
import unittest

from loop import DT
from player import Player, update_player


class FakeInput:
    def __init__(self, held=(), pressed=()):
        self._held = set(held)
        self._pressed = set(pressed)

    def is_held(self, action):
        return action in self._held

    def was_pressed(self, action):
        return action in self._pressed


class TestPlayer(unittest.TestCase):
    def test_run_up(self):
        ada = Player(x=0.0, y=260.0)
        right = FakeInput(held={"right"})
        update_player(ada, right, DT)
        self.assertAlmostEqual(ada.vx, 2000 / 60, places=6)   # 33.3 px/s after step 1
        for _ in range(6):
            update_player(ada, right, DT)
        self.assertEqual(ada.vx, 220)                          # full speed on step 7

    def test_jump_height(self):
        ada = Player(x=0.0, y=260.0, on_ground=True)
        top = ada.y
        update_player(ada, FakeInput(pressed={"jump"}), DT)
        for _ in range(60):
            update_player(ada, FakeInput(), DT)
            top = min(top, ada.y)
        self.assertAlmostEqual(260.0 - top, 101.67, places=1)
        self.assertTrue(ada.on_ground)

    def test_no_double_jump(self):
        ada = Player(x=0.0, y=260.0, on_ground=True)
        update_player(ada, FakeInput(pressed={"jump"}), DT)
        airborne_vy = ada.vy
        update_player(ada, FakeInput(pressed={"jump"}), DT)    # pressed again mid-air
        self.assertLess(ada.vy, airborne_vy + 100)             # gravity only, no new jump
        self.assertNotEqual(ada.vy, -620 + 1800 / 60)


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_player -v`.

**Done when** the three tests pass: the run-up (33.3 px/s on step 1, 220 on step 7), the 101.7 px jump, and one take-off per press.

## Your project so far
<!-- bite: 6f0de19d-21fe-4130-979b-d2dc33c5b993 -->

```text
rooftop-runner/
├── main.py             update() -> update_player(); draw() reads ada
├── player.py           run, jump, gravity, a flat floor at y = 288
├── input.py, loop.py
└── test_loop.py, test_input.py, test_player.py
```

## Common pitfalls
<!-- bite: b3f3c146-8a61-487c-87c6-b9447d6de5ab -->

1. **Position before velocity.** `y += vy * dt` must come *after* `vy += GRAVITY * dt`. Swapped, the player gains a step of energy every step and jumps grow over time. The order in `update_player` is load-bearing.
2. **Jumping from the air.** The `on_ground` check before `was_pressed("jump")` is the whole rule. Remove it and every held-key repeat is another jump.
3. **Drawing at fractional pixels.** `round()` when drawing, never in the physics. Rounding `y` itself every step throws away the fraction and makes falls stutter step by step.
4. **Forgetting `end_step`.** Without it, one Space press is "pressed" in every step until the key is released — handled here because `update` in `main.py` calls `inp.end_step()` after `update_player`.

## Check your understanding
<!-- bite: 2ca005bc-94ce-4e7a-a174-dc4c8b6a5cd7 -->

1. <!-- q: exact id="ecf9ae79" answer="30" -->
   `GRAVITY` is 1800 px/s² and every step is $dt = 1/60$ s. By how many px/s does falling speed grow in one step?

   <details><summary>Answer</summary>

   **Formula:** $\Delta v = g \times dt$. **What we know:** $g = 1800$ px/s², $dt = 1/60$ s. $1800 \times (1/60) = \mathbf{30\ px/s}$ per step.

   </details>

2. <!-- q: exact id="f94cbd15" answer="30" -->
   Falling speed grows by 30 px/s per step and `MAX_FALL` is 900 px/s. Starting from rest in the air, on which step does Ada first reach terminal fall speed?

   <details><summary>Answer</summary>

   **Formula:** steps $= \text{MAX\_FALL} / \Delta v$. $900 / 30 = \mathbf{30}$ steps.

   </details>

3. <!-- q: mcq id="8d866aca" -->
   Why does `update_player` add gravity to `vy` *before* adding `vy * dt` to `y`?

   - [x] Velocity first, then position: using last step's velocity to move would lag the physics a step behind and gain energy
   - [ ] Because Python evaluates the lines in that order anyway
   - [ ] So the jump height comes out rounder
   - [ ] Because `y` is an integer

   <details><summary>Answer</summary>

   This ordering is semi-implicit Euler: update the velocity with this step's forces, then move with the new velocity. Reversed, she moves with stale velocity each step and the jump overshoots — see [[game-development/25-game-physics|Game Physics]] for the energy argument.

   </details>

## Before moving on
<!-- bite: 07fd673a-8ce1-4a2c-b9d0-3dd1019e6924 -->

You're done when Ada accelerates, stops, jumps 101.7 px and lands, the tests pass, and you can say why `vy` is updated before `y`.

**Next:** [[game-development/libraries/pygame/07-the-level-as-a-grid|The Level as a Grid]]. A flat line is not a level. Next, the rooftops of level 1, as a text file.

## About this lesson
<!-- bite: 5c5c4212-45db-4878-9398-aefea6e5f5e6 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/06-running-and-gravity/index|Canvas and Three.js 05]] with the same numbers.
- **Written:** 2026-12-12.
