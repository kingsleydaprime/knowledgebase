---
id: dbd11cbc-c688-4a0f-a5d5-3901fa6badaa
---

# Jumping That Feels Good

**A jump that only works when her feet are exactly on a roof feels unfair, so the game forgives: a few steps after leaving a ledge still count (coyote time), a press a few steps before landing still counts (jump buffering), and letting go early cuts the jump short.**

## Before you start
<!-- bite: bcd4411a-bbdf-4969-b702-a809ff8ca2ef -->

You have [[game-development/libraries/pygame/09-collisions-2|Collisions 2]]: Ada moves through the tiles and jumps only when `on_ground`. Read [[game-development/10-game-feel|Game Feel]], which explains the three rules and why they count steps instead of seconds.

After this lesson you will be able to:

- add coyote time and a jump buffer with two step counters;
- cut the jump short when jump is released while rising;
- remember which way Ada faces, for drawing in the next lessons.

## What a forgiving jump is
<!-- bite: 06e3fe5a-3274-4d04-b325-66f9c9ca3650 -->

Why does a strict jump feel unfair? Three small timers in `player.py`, counted in steps because everything else in this game is counted in steps. Nothing else about jumping changes.

## Terms used in this lesson
<!-- bite: 5b259c72-e75c-4164-ae01-d4ff32694ec3 -->

1. **Coyote time**: Coyote time is a grace period after leaving the ground during which a jump still works, named for the cartoon coyote who runs on air for a step or two before looking down. Here: 6 steps, 0.1 s.
2. **Jump buffer**: The jump buffer remembers a jump press for a few steps, so pressing slightly *before* landing still jumps the moment she lands. Here: 6 steps.
3. **Jump cut**: The jump cut is letting go of jump while rising, which halves the upward speed — a tap becomes a short hop instead of a full jump.

## Where we stopped
<!-- bite: 29d1171a-d38b-4666-8ac3-cf844eb30f40 -->

Ada's jump is exact and unforgiving: press while airborne and nothing happens, however close to the ground or the ledge she is.

## Step 1: the final player.py
<!-- bite: bc5f3d0a-f758-4073-82d2-db073843bdbc -->

`Player` gains three fields — `coyote`, `buffer` and `facing` — and the jump rule becomes "a remembered press and recent ground, together". This is the last version of `player.py` for the rest of the game; nothing else in it changes. Replace the file:

```python
# Ada: running, gravity, jumping, and the small tricks that make jumping feel fair.
from dataclasses import dataclass

from collide import move_x, move_y
from level import TILE

GRAVITY = 1800        # px/s^2, pulling down
RUN_SPEED = 220       # px/s, top running speed
RUN_ACCEL = 2000      # px/s^2, speeding up while a direction is held
STOP_DECEL = 2400     # px/s^2, slowing down when nothing is held
JUMP_SPEED = 620      # px/s, upward speed at take-off
MAX_FALL = 900        # px/s, never fall faster than this
COYOTE_STEPS = 6      # can still jump for 6 steps (0.1 s) after leaving a ledge
BUFFER_STEPS = 6      # a jump pressed up to 6 steps before landing still counts
JUMP_CUT = 0.5        # letting go of jump early halves the upward speed


@dataclass
class Player:
    x: float
    y: float
    w: int = 20
    h: int = 28
    vx: float = 0.0
    vy: float = 0.0
    on_ground: bool = False
    coyote: int = 0
    buffer: int = 0
    facing: int = 1


def new_player(tx: int, ty: int) -> Player:
    """Ada standing on tile (tx, ty): centred across it, feet on its bottom edge."""
    w, h = 20, 28
    return Player(x=tx * TILE + (TILE - w) / 2, y=(ty + 1) * TILE - h, w=w, h=h)


def approach(v: float, target: float, max_delta: float) -> float:
    """Move v towards target by at most max_delta, without overshooting."""
    if v < target:
        return min(v + max_delta, target)
    return max(v - max_delta, target)


def update_player(p: Player, inp, level, dt: float) -> None:
    # 1. Running
    direction = (1 if inp.is_held("right") else 0) - (1 if inp.is_held("left") else 0)
    p.vx = approach(p.vx, direction * RUN_SPEED,
                    (RUN_ACCEL if direction != 0 else STOP_DECEL) * dt)
    if direction != 0:
        p.facing = direction

    # 2. Jumping: remember the press for a few steps, allow it for a few steps after the ledge
    if inp.was_pressed("jump"):
        p.buffer = BUFFER_STEPS
    if p.buffer > 0 and p.coyote > 0:
        p.vy = -JUMP_SPEED
        p.buffer = 0
        p.coyote = 0
    if inp.was_released("jump") and p.vy < 0:
        p.vy *= JUMP_CUT               # a short tap, a short hop

    # 3. Gravity, then move: x first, then y
    p.vy = min(p.vy + GRAVITY * dt, MAX_FALL)
    p.on_ground = False
    move_x(p, level, p.vx * dt)
    move_y(p, level, p.vy * dt)

    # 4. Count the timers down
    p.coyote = COYOTE_STEPS if p.on_ground else max(0, p.coyote - 1)
    p.buffer = max(0, p.buffer - 1)
```

Look at the order: the jump check uses `coyote` from the **end of the last step**, and the counters are counted down **after** the move, from this step's `on_ground`. Move the countdown before the check and walking off a ledge loses a step of grace.

![Coyote time: a jump pressed 1 to 6 steps after the last step on the ledge still works; from step 7 she falls](../../images/gd-coyote.svg)

## Step 2: feel it
<!-- bite: 35dbee57-8db3-480b-b7c6-93aba09cbb92 -->

`main.py` needs no change. Play:

1. Run off the end of the first rooftop and press jump just after leaving it: she still jumps.
2. Press jump just before landing: she jumps the moment she lands.
3. Tap jump: a short hop. Hold it: a full jump.

![Holding jump peaks at 101.7 px; releasing after 5 steps peaks at 57.6 px](../../images/gd-jump-cut.svg)

**Done when** all three work. Then try `COYOTE_STEPS = 20` to feel what "too much grace" looks like (she visibly runs on air for a third of a second), and put it back to 6.

## Step 3: test it
<!-- bite: a5fdc2db-c945-49a8-bdb8-b0055089784b -->

Replace `test_player.py` — it settles Ada on fixture floors and sets up each case directly:

```python
import unittest

from level import parse_level
from loop import DT
from player import new_player, update_player

FLAT = parse_level(".....\n.....\n#####")
LEDGE = parse_level(".....\n.....\n##...")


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


def settle(p, level):
    """One quiet step on the ground, so on_ground and coyote are set."""
    update_player(p, FakeInput(), level, DT)


def jump_height(release_after=None):
    ada = new_player(1, 1)
    settle(ada, FLAT)
    top = ada.y
    update_player(ada, FakeInput(pressed={"jump"}), FLAT, DT)
    top = min(top, ada.y)
    for step in range(2, 80):
        released = {"jump"} if release_after == step - 1 else ()
        update_player(ada, FakeInput(released=released), FLAT, DT)
        top = min(top, ada.y)
        if ada.on_ground:
            break
    return 36.0 - top          # she took off with her top at y = 36


class TestPlayer(unittest.TestCase):
    def test_run_up(self):
        ada = new_player(0, 1)
        settle(ada, FLAT)
        right = FakeInput(held={"right"})
        update_player(ada, right, FLAT, DT)
        self.assertAlmostEqual(ada.vx, 2000 / 60, places=6)   # 33.3 px/s after step 1
        for _ in range(6):
            update_player(ada, right, FLAT, DT)
        self.assertEqual(ada.vx, 220)                          # full speed on step 7

    def test_jump_height(self):
        self.assertAlmostEqual(jump_height(), 101.7, places=1)

    def test_jump_cut(self):
        self.assertAlmostEqual(jump_height(release_after=5), 57.6, places=1)

    def test_coyote_time(self):
        ada = new_player(1, 1)                 # on the two-tile ledge, feet at 64
        settle(ada, LEDGE)
        right = FakeInput(held={"right"})
        for _ in range(60):
            update_player(ada, right, LEDGE, DT)
            if not ada.on_ground:
                break
        # pressed on the first airborne step's next step: inside the window
        update_player(ada, FakeInput(held={"right"}, pressed={"jump"}), LEDGE, DT)
        self.assertLess(ada.vy, 0)

    def test_coyote_expires(self):
        ada = new_player(1, 1)
        settle(ada, LEDGE)
        right = FakeInput(held={"right"})
        for _ in range(60):
            update_player(ada, right, LEDGE, DT)
            if not ada.on_ground:
                break
        for _ in range(6):                     # let the grace run out
            update_player(ada, right, LEDGE, DT)
        update_player(ada, FakeInput(held={"right"}, pressed={"jump"}), LEDGE, DT)
        self.assertGreaterEqual(ada.vy, 0)     # falling, no jump

    def test_buffered_press_jumps_on_landing(self):
        ada = new_player(2, 1)
        ada.y = 10.0                           # in the air above the floor
        pressed = False
        landed = False
        for _ in range(60):
            inp = FakeInput()
            if not pressed and ada.y > 30:     # press a few steps before landing
                inp = FakeInput(pressed={"jump"})
                pressed = True
            update_player(ada, inp, FLAT, DT)
            if ada.on_ground:
                landed = True
                break
        self.assertTrue(landed)
        update_player(ada, FakeInput(), FLAT, DT)   # the buffered press fires now
        self.assertLess(ada.vy, 0)
```

Run `python -m unittest test_player -v`.

**Done when** the six tests pass: the run-up, 101.7 px held against 57.6 px tapped, coyote time inside and outside its window, and a buffered press jumping on the step after landing.

## Your project so far
<!-- bite: 703bdcad-1265-4988-a481-29e8f7543ff6 -->

```text
rooftop-runner/
├── player.py     run, jump, gravity, tiles, coyote time, buffer, cut, facing
├── collide.py, level.py, input.py, loop.py, main.py
└── test_*.py
```

## Common pitfalls
<!-- bite: dd242256-3fc5-40ed-8b7f-e4f31f925444 -->

1. **Counting `coyote` down before the jump check.** Then walking off a ledge loses a step of grace, and standing still can block a jump on the landing step. The counters move after the physics, always.
2. **Not zeroing both counters on a jump.** A second press inside the window — or the same buffered press on the next step — jumps again in mid-air.
3. **Cutting while falling.** The `p.vy < 0` check is load-bearing: releasing jump on the way down must not slow the fall.
4. **Reading `was_released` from the old test fake.** Your `FakeInput` needs all three questions now (`is_held`, `was_pressed`, `was_released`) — the real `Input` already had them since [[game-development/libraries/pygame/05-input-and-actions|lesson 05]].

## Check your understanding
<!-- bite: bf9c48fe-9a33-41ef-9208-8e25a2a7ff4d -->

1. <!-- q: exact id="d62b9162" answer="150" -->
   `COYOTE_STEPS` is changed to 9, with steps of 1/60 s. How many milliseconds of coyote time is that?

   <details><summary>Answer</summary>

   **Formula:** steps $\times 1000 \div 60$ ms. **What we know:** 9 steps at 60 steps per second. $9 \times 1000 / 60 = \mathbf{150\ ms}$.

   </details>

2. <!-- q: exact id="401e5aee" answer="-250" accept="-250.0" -->
   `JUMP_CUT` is 0.5. Ada is rising at $v_y = -500$ when the player releases jump. What is $v_y$ straight after the cut (before gravity)?

   <details><summary>Answer</summary>

   **Formula:** $v_y \times \text{JUMP\_CUT}$. $-500 \times 0.5 = \mathbf{-250}$ px/s.

   </details>

3. <!-- q: mcq id="9c7b9dff" -->
   With these rules, which of these makes Ada jump?

   - [x] jump pressed 3 steps after walking off a ledge
   - [ ] jump pressed 10 steps after walking off a ledge
   - [ ] jump held down since before she landed, never pressed again
   - [ ] jump released while she's falling

   <details><summary>Answer</summary>

   Only the first: 3 steps is inside the 6-step coyote window. Holding the key isn't a new press ([[game-development/libraries/pygame/05-input-and-actions|lesson 05]]), releasing doesn't jump, and 10 steps is past the grace.

   </details>

## Before moving on
<!-- bite: 0a732020-8411-4214-bd27-60c0d518cf3f -->

You're done when the three rules work in play, the six tests pass, and you can say why the counters are updated after the move.

**Next:** [[game-development/libraries/pygame/11-the-camera|The Camera]]. Ada plays well, but half the level — including the flag — is off screen to the right. Time for a camera that follows her.

## About this lesson
<!-- bite: 59385a90-e1f8-4380-8fab-dcdeac0250e7 -->

- **Level:** intermediate. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/10-jumping-that-feels-good/index|Canvas and Three.js 09]] with the same timers and numbers.
- **Written:** 2026-12-12.
