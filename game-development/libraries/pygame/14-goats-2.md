---
id: 74218c33-1493-4f90-9d5d-55a54041522e
---

# Goats 2: Chasing and Stomping

**The goat gets a second state: when Ada is within 160 px on its level it chases, and it only gives up past 240 px — the gap between 160 and 240 is hysteresis, and it stops the goat flickering between states.**

## Before you start
<!-- bite: 51d00839-7387-46e1-8823-9d6453dc8fda -->

You have [[game-development/libraries/pygame/13-goats-1|Goats 1]]: the goat patrols its rooftop and Ada passes straight through it. Read [[game-development/13-enemy-state-machines|Enemy State Machines]] (chase, hysteresis) and [[game-development/14-character-collisions|Character Collisions]] (stomp or hurt).

After this lesson you will be able to:

- add a chase state with two thresholds to the goat;
- decide stomp or hurt from Ada's feet in the previous step;
- give Ada three lives and send her back to the start when hurt.

## What chasing and stomping are
<!-- bite: fc3e5fab-092f-4e53-8b35-f7137ad8fad5 -->

When does the goat chase Ada, and who wins when they touch? And when Ada and a goat touch, one question decides who wins: where were her feet *last* step? Landing on top from above stomps; anything else costs a life.

## Terms used in this lesson
<!-- bite: 515d200d-560c-4bc2-9dfe-4c9f68bdace4 -->

1. **State machine**: The goat's state machine is its two modes — `patrol` and `chase` — plus `think`, the function that applies the switching rules each step.
2. **Hysteresis**: Hysteresis is using two different thresholds for entering and leaving a state (160 px to start chasing, 240 px to give up), so standing near one boundary doesn't flip the state every step.
3. **Stomp**: A stomp is landing on a goat from above while falling — her feet last step were at or above its top (within a 4 px slack). Anything else that touches is a hurt.

## Where we stopped
<!-- bite: fff5a7fe-b5d0-4063-a1cd-bed269ea5814 -->

The goat patrols its roof for ever and ignores Ada completely.

## Step 1: the goat thinks
<!-- bite: 3f32c35f-f577-479e-9d3d-e368f63df072 -->

Replace `enemy.py`. `update_goat` now takes Ada's box, so it can think about her:

```python
# The goat: walks up and down its rooftop, and charges when Ada comes close.
from dataclasses import dataclass

from collide import move_x, move_y
from level import TILE, is_solid, to_tile
from player import GRAVITY, MAX_FALL

PATROL_SPEED = 60     # px/s
CHASE_SPEED = 110     # px/s
NOTICE = 160          # starts chasing when Ada is this close (px, sideways)
GIVE_UP = 240         # stops chasing when she gets this far away
SAME_LEVEL = 48       # and only if she's roughly on its level (px, up or down)


@dataclass
class Goat:
    x: float
    y: float
    w: int = 24
    h: int = 20
    vx: float = 0.0
    vy: float = 0.0
    on_ground: bool = False
    state: str = "patrol"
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


# The state machine: what the goat is doing decides how it reacts.
def think(g: Goat, ada) -> None:
    dx = (ada.x + ada.w / 2) - (g.x + g.w / 2)
    dy = abs((ada.y + ada.h) - (g.y + g.h))
    sees = dy <= SAME_LEVEL
    if g.state == "patrol" and sees and abs(dx) <= NOTICE:
        g.state = "chase"
    elif g.state == "chase" and (not sees or abs(dx) > GIVE_UP):
        g.state = "patrol"
    if g.state == "chase":
        g.dir = 1 if dx >= 0 else -1


def update_goat(g: Goat, ada, level, dt: float) -> None:
    if not g.alive:
        return
    think(g, ada)
    if blocked_ahead(g, level):
        if g.state == "patrol":
            g.dir = -g.dir                     # patrolling: turn round
        else:
            g.vx = 0                           # chasing: stop at the edge, don't jump off
            return
    g.vx = g.dir * (CHASE_SPEED if g.state == "chase" else PATROL_SPEED)
    g.vy = min(g.vy + GRAVITY * dt, MAX_FALL)
    g.on_ground = False
    move_x(g, level, g.vx * dt)
    move_y(g, level, g.vy * dt)
```

![The goat state machine: patrol to chase within 160 px on its level, chase to patrol past 240 px](../../images/gd-goat-states.svg)

Note the chase column of the same rule: blocked while chasing, the goat stops (`vx = 0`, return) instead of turning — a chasing goat that turned at every ledge would run away from the player it is chasing. It stands at the edge, facing her, until she comes to it or leaves its level.

## Step 2: who wins
<!-- bite: d0145361-e4e5-414d-bf34-96d6d398e17c -->

Make `combat.py`:

```python
# What happens when Ada and a goat touch: landing on it from above wins, anything else hurts.
from collide import overlaps

STOMP_BOUNCE = 400    # px/s, Ada's upward speed after a stomp
STOMP_SLACK = 4       # px: her feet may be this far below the goat's top last step


# prev_bottom: where Ada's feet were before this step's move. Returns "none", "stomp" or "hurt".
def touch(ada, prev_bottom: float, goat) -> str:
    if not goat.alive or not overlaps(ada, goat):
        return "none"
    if ada.vy > 0 and prev_bottom <= goat.y + STOMP_SLACK:
        return "stomp"
    return "hurt"
```

![Stomp or hurt: falling with feet at 234 last step is a stomp; walking in with feet at 256 is hurt](../../images/gd-stomp-vs-hurt.svg)

The 4 px slack is because at full fall speed she moves 15 px in a step: by the step she overlaps, her feet last step may already be a few pixels below the goat's top. Without the slack, fast falls would read as walk-ins.

## Step 3: lives, stomps and hurts
<!-- bite: 4e8fa34d-c0f7-4a1e-bf0b-98abd3fc6fed -->

In `main.py`, add a `hurt()` helper and rewire the per-step order — `prev_bottom` is saved **before** Ada moves, and touches are checked **after** both have moved:

```python
from combat import STOMP_BOUNCE, touch

lives = 3

def hurt() -> None:
    nonlocal lives, ada
    lives -= 1
    ada = new_player(*start)              # back to the start (lesson 16 adds game over)

# in update(dt):
prev_bottom = ada.y + ada.h               # BEFORE Ada moves
update_player(ada, inp, level, dt)
for goat in goats:
    update_goat(goat, ada, level, dt)
    hit = touch(ada, prev_bottom, goat)
    if hit == "stomp":
        goat.alive = False
        ada.vy = -STOMP_BOUNCE
    elif hit == "hurt":
        hurt()
if ada.y > level.height * TILE:
    hurt()                                # a fall costs a life too
```

(Falls used to respawn for free in [[game-development/libraries/pygame/09-collisions-2|lesson 09]]; now they go through `hurt()` like everything else. And add `Lives {lives}` to the HUD line from [[game-development/libraries/pygame/11-the-camera|lesson 11]].)

**Done when** the goat charges when Ada comes near on its roof, stops at the gap rather than jumping in after her, gives up when she runs far off, disappears with a bounce when she lands on it (44.4 px of bounce — a little over a tile), and costs a life when she walks into it or falls off.

## Step 4: test it
<!-- bite: a0039a0b-5ae5-4d4f-920c-de1ea72c6bc4 -->

Replace `test_enemy.py`'s patrol test with the state machine and touch tests (the patrol test from [[game-development/libraries/pygame/13-goats-1|lesson 13]] still passes with the new signature — `update_goat(goat, ada, LEVEL, DT)`, with `ada` a `Player` far away, because `think` reads her position — keep it, and add):

```python
from combat import touch
from enemy import new_goat, think, update_goat
from player import Player


class TestThink(unittest.TestCase):
    def test_thresholds(self):
        goat = new_goat(12, 7)
        ada = Player(x=goat.x + 150, y=goat.y)
        think(goat, ada)
        self.assertEqual(goat.state, "chase")        # 150 <= 160: chase

        goat = new_goat(12, 7)
        ada = Player(x=goat.x + 200, y=goat.y)
        think(goat, ada)
        self.assertEqual(goat.state, "patrol")       # 200 > 160: keep patrolling

        goat.state = "chase"
        ada = Player(x=goat.x + 200, y=goat.y)
        think(goat, ada)
        self.assertEqual(goat.state, "chase")        # hysteresis: 200 < 240, keep chasing

        ada = Player(x=goat.x + 250, y=goat.y)
        think(goat, ada)
        self.assertEqual(goat.state, "patrol")       # 250 > 240: give up

        goat = new_goat(12, 7)
        ada = Player(x=goat.x + 100, y=goat.y - 96)  # close, but a level up
        think(goat, ada)
        self.assertEqual(goat.state, "patrol")


class TestTouch(unittest.TestCase):
    def setUp(self):
        self.goat = new_goat(12, 7)            # (388, 236, 24, 20)

    def test_stomp(self):
        ada = Player(x=390, y=210, vy=300)
        self.assertEqual(touch(ada, 234, self.goat), "stomp")

    def test_hurt_from_the_side(self):
        ada = Player(x=370, y=228, vy=0)
        self.assertEqual(touch(ada, 256, self.goat), "hurt")

    def test_falling_but_too_low_last_step_is_hurt(self):
        ada = Player(x=390, y=214, vy=300)
        self.assertEqual(touch(ada, 248, self.goat), "hurt")

    def test_no_touch_no_verdict(self):
        ada = Player(x=0, y=0, vy=300)
        self.assertEqual(touch(ada, 28, self.goat), "none")

    def test_dead_goat_cant_hurt(self):
        self.goat.alive = False
        ada = Player(x=370, y=228, vy=0)
        self.assertEqual(touch(ada, 256, self.goat), "none")
```

Run `python -m unittest test_enemy -v`.

**Done when** the tests pass: patrol to chase at 150 but not 200; chase kept at 200 and dropped at 250; no chase when Ada is 96 px higher; and stomp, hurt, hurt, none, none for the five touches.

## Your project so far
<!-- bite: 58f3a59c-00a9-4e7b-a36b-0216dbda65a8 -->

```text
rooftop-runner/
├── main.py       lives; stomp or hurt each step; falls cost a life
├── enemy.py      patrol and chase, with hysteresis
├── combat.py     touch: "none", "stomp" or "hurt"
├── anim.py, camera.py, player.py, collide.py, level.py, input.py, loop.py
└── test_*.py
```

## Common pitfalls
<!-- bite: 8090c1ac-df02-450d-9aa1-466a2eb01981 -->

1. **Saving `prev_bottom` after `update_player`.** Then it's her new position, her feet are already below the goat's top, and every touch looks like a walk-in. It must be read before she moves.
2. **Checking touches before the goat moves.** Check with positions after both have moved this step, so what's checked is what's drawn.
3. **Forgetting `alive`.** A stomped goat that's only hidden (not drawn) still hurts if `touch` doesn't check the flag first.

## Check your understanding
<!-- bite: 5eb713dd-df8e-4e02-bd0a-15dc4c5115f2 -->

1. <!-- q: mcq id="2915ed25" -->
   A patrolling goat starts chasing within 160 px and gives up past 240 px. Ada is 170 px away on its level. What state is it in after `think`?

   - [x] patrol
   - [ ] chase

   <details><summary>Answer</summary>

   170 > 160, so the start rule doesn't fire: still patrol. (Had it already been chasing, 170 < 240 would keep it chasing — that's the hysteresis doing its job.)

   </details>

2. <!-- q: exact id="7bbb6ab8" answer="304" -->
   A goat's top is at $y = 300$, and `STOMP_SLACK` is 4. Ada is falling and overlaps it. What is the largest `prev_bottom` (her feet last step) that still counts as a stomp?

   <details><summary>Answer</summary>

   **Formula:** $\text{prev\_bottom} \le goat.y + \text{STOMP\_SLACK}$. **What we know:** goat top 300, slack 4. $300 + 4 = \mathbf{304}$.

   </details>

3. <!-- q: exact id="e661c229" answer="44.4" tolerance="0.1" -->
   After a stomp Ada's $v_y$ is −400 px/s, and gravity is 1800 px/s². By the formula $v^2 / 2g$, how high does the bounce lift her, in pixels?

   <details><summary>Answer</summary>

   **Formula:** $h = v^2 / (2g)$. **What we know:** $v = 400$, $g = 1800$. $400^2 / (2 \times 1800) = 160000 / 3600 = \mathbf{44.4}$ px, a little over a tile.

   </details>

## Before moving on
<!-- bite: 78ec492b-e3d7-495a-8fde-fd51fb6ce762 -->

You're done when goats chase and give up, stomps bounce and hurts cost lives, and the tests pass.

**Next:** [[game-development/libraries/pygame/15-sound-and-volume|Sound and Volume]]. All of this happens in silence.

## About this lesson
<!-- bite: 1fc90248-1a82-4683-9dd1-6510c988cd09 -->

- **Level:** intermediate. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/14-goats-2/index|Canvas and Three.js 13]] with the same thresholds and numbers.
- **Written:** 2026-12-12.
