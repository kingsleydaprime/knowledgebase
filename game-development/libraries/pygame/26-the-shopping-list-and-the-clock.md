---
id: a8bf6d74-84d7-4f3a-b2b5-a386d2a8510c
---

# The Shopping List and the Clock

**One round of Market Maze is five items, 120 seconds, and a goat whose bumps cost 10 seconds each — get the list, reach the exit, beat the clock.**

## Before you start
<!-- bite: e4d05967-14c5-45e7-8a5d-1b7163b2e63b -->

You have [[game-development/libraries/pygame/25-goats-that-find-their-way|Goats That Find Their Way]]: the goat chases Ada and is drawn in her view. The behaviour tree is [[game-development/28-game-ai-2-behaviour-trees-and-utility|Game AI 2]]'s selector, and the HUD text is [[game-development/libraries/pygame/11-the-camera|lesson 11]]'s font, reused.

After this lesson you will be able to:

- collect the five items by walking over them and finish only at the exit with all five;
- count the clock down, lose 10 seconds per goat bump, and lose at zero;
- drive the goat by a three-branch selector — home, chase, wander — and show it all on a HUD.

## What a round is
<!-- bite: b2cc6169-2ee7-4272-955e-79711873c426 -->

What turns walking round a market into a game? The rules live in one small module that knows nothing about pixels: what has been collected, how much time is left, whether the round is won or lost, and which of three things the goat should do next — run home, chase, or wander — decided by a selector in that order. At 1.25 cells a second the goat's 14-step run home to Ada takes her about 11 seconds to escape; the 3-second run-home after a bump is what stops one bump becoming five.

## Terms used in this lesson
<!-- bite: f6e06aa2-6820-4b2b-a6b8-563602f45495 -->

1. **Round**: A round is one game of Market Maze: the list, the clock, and the state (`shopping`, `won` or `lost`). A new round resets all three.
2. **Selector**: A selector is a behaviour-tree node that tries its children in order and stops at the first that applies: run home if just bumped, else chase if close, else wander. Order is the policy.
3. **HUD**: The HUD is the heads-up display: text drawn in screen coordinates over the view — the clock and the list — that never scrolls with the world.

## Where we stopped
<!-- bite: c9d951aa-0b6f-4a0d-a747-0b6e694110b4 -->

Ada collects nothing, the goat chases forever, and there is no way to win, lose, or restart.

## Step 1: the module
<!-- bite: 7e365c99-fc14-44a8-855a-20bcc313419a -->

Make `round.py`:

```python
# One round of Market Maze: the shopping list, the clock, goat bumps, winning
# and losing, and the goat's three-branch behaviour tree (a selector).
from dataclasses import dataclass, field

ROUND_SECONDS = 120.0
HIT_PENALTY = 10.0       # seconds a goat bump costs Ada
RUN_HOME_FOR = 3.0       # seconds a goat runs home after a bump
NOTICE = 5.0             # cells (10 m in the Three.js market): inside this, the goat chases
PICKUP_RANGE = 0.4       # cells (0.8 m there)
BUMP_RANGE = 0.4


@dataclass
class Round:
    needed: list
    got: set = field(default_factory=set)
    time_left: float = ROUND_SECONDS
    state: str = "shopping"          # shopping | won | lost


def new_round(codes) -> Round:
    return Round(list(codes))


def _lose_time(r: Round, seconds: float) -> None:
    r.time_left = max(0.0, r.time_left - seconds)
    if r.time_left == 0:
        r.state = "lost"


def tick(r: Round, dt: float) -> None:
    if r.state == "shopping":
        _lose_time(r, dt)


def goat_bump(r: Round) -> None:
    if r.state == "shopping":
        _lose_time(r, HIT_PENALTY)


def collect(r: Round, code: str) -> bool:
    if r.state != "shopping" or code not in r.needed or code in r.got:
        return False
    r.got.add(code)
    return True


def reach_exit(r: Round) -> None:
    if r.state == "shopping" and len(r.got) == len(r.needed):
        r.state = "won"


def goat_choice(seconds_since_bump: float, distance_to_ada: float) -> str:
    if seconds_since_bump < RUN_HOME_FOR:
        return "home"
    if distance_to_ada <= NOTICE:
        return "chase"
    return "wander"
```

Distances are in cells, the market's own units: `NOTICE` 5 cells is the Canvas goat's 10 m in 2 m cells, and the pickup and bump ranges are its 0.8 m. `collect` returns True only the first time — that is what lets the caller hide the item exactly once. Nothing here knows where anything *is*; `main.py` measures distances and tells the round what happened.

![A goat's behaviour tree: a selector tries run home (if just hit), then chase Ada (if within 5 cells), then wander](../../images/gd3-behaviour-tree.svg)

Put "chase" above "run home" and a goat that just bumped Ada, still touching her, would bump her again next frame. The order — home first — is the cooldown.

## Step 2: wire the rules into the step
<!-- bite: 078f1e2d-73da-4bb9-b293-1bf463135c08 -->

In `main.py` keep a reset that rebuilds the round, the items' taken set and both actors, and gate the whole update on the round still shopping:

```python
import random

from market import ITEM_NAMES, blocked, centre
from player3d import Player3D
from round import (BUMP_RANGE, PICKUP_RANGE, collect, goat_bump, goat_choice,
                   new_round, reach_exit, tick)


def reset():
    start = centre(market.ada)
    player = Player3D(start[0], start[1])
    items = [(code, *centre((col, row))) for code, col, row in market.items]
    return player, Goat(market.goats[0]), new_round([code for code, _, _ in market.items]), items, None


def wander_cell():
    free = [(c, r) for r in range(len(ROWS)) for c in range(market.cols) if not blocked(market, c, r)]
    return random.choice(free)


player, goat, rnd, items, wander = reset()
taken = set()

# in the loop, on a KEYDOWN event:
#   if event.key == pygame.K_RETURN and rnd.state != "shopping":
#       player, goat, rnd, items, wander = reset(); taken = set()

# and the update body replaced by:
if rnd.state == "shopping":
    # … keys, turn, step_colliding as in lesson 24 …
    tick(rnd, dt)
    for code, ix, iy in items:
        if code not in taken and math.hypot(ix - player.x, iy - player.y) < PICKUP_RANGE:
            taken.add(code)
            collect(rnd, code)
    if (math.floor(player.x), math.floor(player.y)) == market.exit:
        reach_exit(rnd)

    goat.since_bump += dt
    gap = math.hypot(goat.x - player.x, goat.y - player.y)
    if gap < BUMP_RANGE and goat.since_bump >= 3:
        goat_bump(rnd)
        goat.since_bump = 0
    choice = goat_choice(goat.since_bump, gap)
    if choice == "home":
        goal = goat.home
    elif choice == "chase":
        goal = (math.floor(player.x), math.floor(player.y))
    else:
        if wander is None or (math.floor(goat.x), math.floor(goat.y)) == wander:
            wander = wander_cell()
        goal = wander
    step_towards(goat, market, goal, dt)
```

The bump check needs `since_bump >= 3` as well as the selector's own run-home rule: the penalty fires once, then the goat spends 3 seconds running home and cannot re-bump until that is over. The items leave the floor the same frame they are collected — `taken` is what the drawing skips.

## Step 3: draw the items and the HUD
<!-- bite: 08c3c107-dec7-4d69-8915-38cc1e90fa2d -->

Items are sprites too — smaller, coloured, drawn before the goat so the goat is on top when they overlap. After `draw_walls`, before the goat:

```python
ITEM_COLOURS = {"T": (220, 38, 38), "Y": (161, 98, 7), "O": (168, 85, 247),
                "R": (245, 245, 244), "F": (56, 189, 248)}

for code, ix, iy in items:
    if code in taken:
        continue
    proj = project(player, ix, iy)
    if proj and in_front_of_wall(depths, proj[0], proj[1]):
        screen_x, _, size = proj
        s = size * 0.35
        pygame.draw.rect(screen, ITEM_COLOURS[code],
                         (screen_x - s / 2, VIEW_H / 2 - s / 2, s, s))
```

And the HUD, in screen coordinates after everything 3D (the font from [[game-development/libraries/pygame/11-the-camera|lesson 11]], at 24 px, plus a 48 px one for the end):

```python
font = pygame.font.Font(None, 24)
big = pygame.font.Font(None, 48)

if rnd.state == "won":
    msg = big.render("You made it! Press Enter", True, (17, 24, 39))
elif rnd.state == "lost":
    msg = big.render("The market closed. Press Enter", True, (17, 24, 39))
else:
    msg = font.render(f"{math.ceil(rnd.time_left)} s · " + ", ".join(
        ("✓" if code in rnd.got else "") + ITEM_NAMES[code] for code in rnd.needed), True, (17, 24, 39))
screen.blit(msg, (12, 10))
```

**Done when** the clock counts down from 120, items vanish and tick off the list as Ada walks over them, a goat bump takes 10 s and sends it home for 3 s, the exit only wins with all five, the round can be lost at zero, and Enter starts a fresh round from either ending.

## Step 4: test it
<!-- bite: 3d6a0f23-c1c6-4484-9502-329a1ac14ba1 -->

Make `test_round.py`:

```python
import unittest

from round import collect, goat_bump, goat_choice, new_round, reach_exit, tick


class TestRound(unittest.TestCase):
    def test_clock_and_bump(self):
        r = new_round("TYORF")
        tick(r, 37.5)
        goat_bump(r)
        self.assertEqual(r.time_left, 72.5)

    def test_list_and_exit(self):
        r = new_round("TY")
        reach_exit(r)
        self.assertEqual(r.state, "shopping")      # exit refuses an unfinished list
        self.assertTrue(collect(r, "T"))
        self.assertFalse(collect(r, "T"))          # only the first time counts
        collect(r, "Y")
        reach_exit(r)
        self.assertEqual(r.state, "won")

    def test_goat_choice(self):
        self.assertEqual(goat_choice(2, 0.3), "home")
        self.assertEqual(goat_choice(99, 5), "chase")
        self.assertEqual(goat_choice(99, 6), "wander")

    def test_loss_at_zero(self):
        r = new_round("T")
        tick(r, 200)
        self.assertEqual((r.time_left, r.state), (0.0, "lost"))
```

Run `python -m unittest test_round -v`.

**Done when** 120 − 37.5 − 10 = 72.5 s remain after a tick and a bump, the exit refuses a two-of-five list and accepts a complete one, the selector answers home/chase/wander at 2 s touching, 99 s at exactly 5 cells, and 99 s at 6, and an over-long tick loses at exactly 0.

## Your project so far
<!-- bite: 76a7e048-f631-47ea-89a2-6a9db78a2c45 -->

```text
market-maze-pygame/
├── main.py             the whole game loop: rules, items, goat AI, HUD, restart
├── round.py            new_round, tick, collect, reach_exit, goat_bump, goat_choice
├── astar.py, goat.py, sprites.py, collide3d.py, player3d.py
├── view.py, market.py, rays.py, market.txt
└── test_*.py
```

That is a complete game: get the list, dodge the goat, beat the clock.

## Common pitfalls
<!-- bite: 60005a09-995a-4f6f-ab9c-9970852c8c63 -->

1. **Charging the bump every frame.** Touching a goat for 2 seconds at 60 fps is 120 penalties. The bump fires only when `since_bump >= 3`, and the selector's run-home branch exists to enforce the gap.
2. **Winning at the exit with a partial list.** `reach_exit` checks the list is complete; the tempting version — walk on `E`, win — makes the shopping optional.
3. **Letting the world run after the round ends.** Without the `shopping` gate, the goat keeps hunting a finished Ada and the clock keeps counting past a loss. Ended rounds freeze; Enter resets.

## Check your understanding
<!-- bite: 27b41ee5-cbc7-4028-8e1d-15c2ea8e8f00 -->

1. <!-- q: exact id="1eeef2fd" answer="72.5" -->
   A round ticks for 37.5 s and takes one goat bump. How much time is left?

   <details><summary>Answer</summary>

   **Formula:** $120 - 37.5 - 10 = \mathbf{72.5}$ s.

   </details>

2. <!-- q: exact id="8e83b950" answer="home" -->
   The goat bumped Ada 2 seconds ago and is standing on her. What does `goat_choice` return?

   <details><summary>Answer</summary>

   $2 < 3$ seconds of run-home remain, and home is tried first: $\mathbf{home}$ — this ordering is the whole cooldown.

   </details>

3. <!-- q: exact id="3abef223" answer="wander" -->
   99 seconds since a bump, and Ada is 6 cells away (notice range 5). What does the goat do?

   <details><summary>Answer</summary>

   Not home (long past 3 s), not chase ($6 > 5$): $\mathbf{wander}$, to a random free cell it keeps until it arrives.

   </details>

## Before moving on
<!-- bite: fbdafd5d-2aef-4c63-85bf-27bda0447b6d -->

You're done when a round can be won and lost, the goat's three behaviours all show themselves, and the round tests pass.

**Next:** [[game-development/libraries/pygame/27-shipping-market-maze|Shipping Market Maze]]. The game works. Now make it run anywhere Python doesn't — a browser tab and a desktop double-click, as in [[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]].

## About this lesson
<!-- bite: 9eb2ef19-e46f-4249-9b0f-d2c4ecd6fd34 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/29-the-shopping-list-and-the-clock/index|Canvas and Three.js 28]] — same 120 seconds, same 10-second bump, same selector, in cell units.
- **Written:** 2026-12-12.
