---
id: 685443a3-c715-4937-bde7-c9465f7fc176
---

# Performance

**Measure the worst frame, not the average — one 31.5 ms frame in a row of 10 ms frames is a visible stutter the average hides — and draw only the tile columns the camera can see.**

## Before you start
<!-- bite: 7c4708d9-c0bb-4fd1-a439-099bc39c4a23 -->

You have [[game-development/libraries/pygame/17-saving-progress|Saving Progress]]: the game is complete — title, play, goats, sound, saves. Read [[game-development/18-performance-and-the-frame-budget|Performance and the Frame Budget]], which explains reading the worst frames and works out the visible columns.

After this lesson you will be able to:

- record frame times in a ring buffer with `FrameStats`, allocating nothing per frame;
- show the worst frame and the count over budget on an F3 overlay;
- draw only the visible tile columns;
- profile a run with Python's `cProfile` and name its slowest function.

## What the worst frame tells you
<!-- bite: b708ab1e-07cf-41ee-993f-6411fcf131a1 -->

Why measure the worst frame, not the average? This game is tiny and will likely never stutter, but these are the two habits that find out why a bigger game does: a ring buffer of frame times on an F3 overlay, and culling everything off screen.

## Terms used in this lesson
<!-- bite: c6b4c158-de54-4a40-8c58-98e43938371a -->

1. **Frame budget**: The frame budget is the time one frame may take: at 60 frames a second, $1000 / 60 = 16.67$ ms. Over budget, the frame stutters.
2. **Ring buffer**: A ring buffer is a fixed-size array written in a circle: each new value overwrites the oldest, and nothing is allocated per frame. Here: the last 120 frame times (two seconds).
3. **Culling**: Culling is skipping work the player cannot see. For tiles: computing the first and last visible columns from the camera, and drawing only those.

## Where we stopped
<!-- bite: 6a52b89c-5430-4ae2-a818-97ff3b9f32e0 -->

The game is complete and (on any modern machine) smooth — but nothing proves it, and the tile loop still draws all 440 tiles of level 1 every frame, seen or not.

## Step 1: the module
<!-- bite: fbd4648e-5183-4e44-809d-ed4ab2c0e790 -->

Make `perf.py`:

```python
# Measuring frames, and drawing only what the camera can see.
from level import TILE

BUDGET_MS = 1000 / 60     # 16.67 ms per frame at 60 frames a second


# The last N frame times, kept in a ring: the oldest is overwritten, nothing is allocated per frame.
class FrameStats:
    def __init__(self, size: int) -> None:
        self.times = [0.0] * size
        self.count = 0
        self.next = 0

    def add(self, ms: float) -> None:
        self.times[self.next] = ms
        self.next = (self.next + 1) % len(self.times)
        self.count = min(self.count + 1, len(self.times))

    def worst(self) -> float:
        return max(self.times[: self.count], default=0.0)

    def over_budget(self) -> int:
        return sum(1 for t in self.times[: self.count] if t > BUDGET_MS)


# The tile columns the camera can see: draw these, skip the rest.
def visible_columns(cam_x: float, view_w: int, level_cols: int) -> tuple[int, int]:
    first = max(0, int(cam_x // TILE))
    last = min(level_cols - 1, int((cam_x + view_w - 1) // TILE))
    return first, last
```

## Step 2: measure, and show it on F3
<!-- bite: a4ddced3-1e44-4dfe-9f87-3136bb91eedb -->

In `main.py`, time the frame's own work with `time.perf_counter()` — Python's high-resolution clock. (Pygame's `Clock` already measured the frame for the accumulator in [[game-development/libraries/pygame/03-the-game-loop-1|lesson 03]]; this measures *your code's* share of it, which is the part you control.)

```python
import time

from perf import FrameStats, visible_columns

stats = FrameStats(120)              # the last two seconds
show_stats = False

# at the top of the frame loop:
t0 = time.perf_counter()

# … events, loop.advance(...), draw(), pygame.display.flip() …

stats.add((time.perf_counter() - t0) * 1000)     # seconds -> ms

# in draw(), last, in screen coordinates:
if show_stats:
    line = font.render(
        f"worst {stats.worst():.1f} ms   over budget {stats.over_budget()}/120", True, (17, 24, 39))
    screen.blit(line, (12, VIEW_H - 24))
```

F3 toggles the overlay. It needs the same key-repeat guard as Enter and Escape in [[game-development/libraries/pygame/16-screens-menus-and-the-hud|lesson 16]], or holding F3 strobes it on and off — add it to the menu-key handling:

```python
elif event.key == pygame.K_F3:
    if event.key not in menu_down:
        menu_down.add(event.key)
        show_stats = not show_stats
```

## Step 2: reading the overlay
<!-- bite: 570872d4-9c4b-4e11-9013-587ca7745a3c -->

Press F3 and play for a few seconds. The number to watch is `worst`:

![Twelve frame times averaging 12.5 ms, with two over the 16.67 ms budget: 31.5 and 18.2 ms](../../images/gd-frame-times.svg)

The average of those twelve frames is a comfortable 12.5 ms, yet two of them — 31.5 and 18.2 ms — blew the budget and stuttered. That is why the overlay leads with the worst frame and a count over budget, never the average.

## Step 3: draw only what's on screen
<!-- bite: 875676a8-a9e8-4448-849f-e0cd689b6551 -->

Replace the tile loop in `draw()`:

```python
first, last = visible_columns(cam.x, VIEW_W, level.cols)
for tx in range(first, last + 1):
    for ty in range(level.height):
        if is_solid(level, tx, ty):
            pygame.draw.rect(screen, ROOF, (tx * TILE - cam_x, ty * TILE, TILE, TILE))
```

![Culling with the camera at 3000 on a 200-column level: columns 93 to 113, 231 tiles drawn instead of 2200](../../images/gd-culling.svg)

On level 1 the saving is modest — 20 or 21 of 40 columns instead of 40 — but the habit is the point: on a 200-column level it is 231 tiles drawn instead of 2,200, and on a real game it is the difference between keeping up and not. (Puff-puff, goats and Ada are few and mostly on screen; the tiles were the thousands. Cull the crowd, not the cast.)

**Done when** F3 shows the overlay, the worst frame stays under 16.67 ms while playing, and the level still draws correctly at both ends — first column 0 at the start, last column 39 at the flag.

## Step 4: profile once
<!-- bite: ac339402-98ff-4bcc-b559-46f2e8ab81b4 -->

Pygame has no browser Performance panel, but Python ships one: `cProfile` counts time per function. Close the game first, then run it under the profiler and close the window after playing a few seconds (the report prints when `main()` returns):

```bash
python -m cProfile -s tottime main.py
```

Read the top of the table — the functions sorted by the time spent *in* them. Then, to feel what a slow machine does, there is no CPU throttle knob here; instead, look at the overlay while dragging other windows around and see what the worst frame does when the machine is busy.

**Done when** you can name the function that takes most of a frame's time (very likely `draw` or `loop.advance` — and under `cProfile` everything is slower, so compare the *ranking*, not the absolute numbers).

## Step 5: test it
<!-- bite: b1b96c00-b450-4219-a162-3b8fc01d0f06 -->

Make `test_perf.py`. It also prints the culling saving for a 200-column level:

```python
import unittest

from perf import FrameStats, visible_columns


class TestPerf(unittest.TestCase):
    def test_visible_columns(self):
        self.assertEqual(visible_columns(0, 640, 40), (0, 19))
        self.assertEqual(visible_columns(16, 640, 40), (0, 20))
        self.assertEqual(visible_columns(640, 640, 40), (20, 39))
        first, last = visible_columns(3000, 640, 200)
        self.assertEqual((first, last), (93, 113))
        self.assertEqual((last - first + 1) * 11, 231)
        print(f"camera at 3000: {(last - first + 1) * 11} tiles drawn instead of {200 * 11}")

    def test_worst_and_over_budget(self):
        stats = FrameStats(4)
        for t in (30, 12, 11, 10, 9):
            stats.add(t)
        self.assertEqual(stats.worst(), 12)        # the 30 was overwritten by the ring
        stats = FrameStats(4)
        for t in (16, 17, 20, 15):
            stats.add(t)
        self.assertEqual(stats.over_budget(), 2)   # 17 and 20 are over 16.67


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_perf -v`.

**Done when** the two tests pass and it prints `camera at 3000: 231 tiles drawn instead of 2200`.

## Your project so far
<!-- bite: b810276c-42a2-4c20-b092-95389d6f95f6 -->

```text
rooftop-runner/
├── main.py       FrameStats around the frame; F3 overlay; culled tile loop
├── perf.py       FrameStats, visible_columns, BUDGET_MS
├── … the rest as before
```

## Common pitfalls
<!-- bite: 480e4dcd-e4d6-4594-979f-de6f87563c10 -->

1. **Showing the average.** It hides the stutters; show the worst and the over-budget count.
2. **A growing list of times.** `times.append(ms)` grows for ever and keeps old frames in the stats. The ring buffer overwrites and allocates nothing.
3. **Profiling a debug build and believing the numbers.** `cProfile` slows everything it touches — it ranks functions honestly but inflates the total. Compare rankings run-to-run, not milliseconds against the budget (that is what the F3 overlay, unprofiled, is for).

## Check your understanding
<!-- bite: a6a2ef02-2a99-497d-b30a-78e10f91be25 -->

1. <!-- q: exact id="73fae52b" answer="35" -->
   Tiles are 32 px, the window is 640 px wide and the level has 40 columns. The camera is at $x = 500$. What is `last` from `visible_columns`?

   <details><summary>Answer</summary>

   **Formula:** $last = \lfloor (cam\_x + view\_w - 1) / \text{TILE} \rfloor$, clamped to the level. **What we know:** $\lfloor (500 + 640 - 1) / 32 \rfloor = \lfloor 1139 / 32 \rfloor = \lfloor 35.6 \rfloor = \mathbf{35}$.

   </details>

2. <!-- q: exact id="8c694fed" answer="12" -->
   A `FrameStats(4)` gets these frame times in order: 30, 12, 11, 10, 9. What does `worst()` return?

   <details><summary>Answer</summary>

   The ring holds only the last 4: 12, 11, 10, 9 (the 30 was overwritten). The worst is **12**.

   </details>

3. <!-- q: exact id="a9eef7d3" answer="2" -->
   The budget is 16.67 ms. A `FrameStats` holds 16, 17, 20 and 15. What does `over_budget()` return?

   <details><summary>Answer</summary>

   **Formula:** count of stored times $> 16.67$ ms. 17 and 20 are over: **2**.

   </details>

## Before moving on
<!-- bite: 96b10cbc-53e5-4d5c-9451-bbceb7b79def -->

You're done when the F3 overlay works, the culling draws correctly at both ends, you have profiled once and can name the slowest function, and the tests pass.

**Next:** [[game-development/libraries/pygame/19-shipping-rooftop-runner|Shipping Rooftop Runner]]. Measured and smooth. Time to let other people play.

## About this lesson
<!-- bite: 84e46520-bdf1-4297-b1dc-5d186a63faa7 -->

- **Level:** intermediate. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/18-performance/index|Canvas and Three.js 17]] with the same budget, numbers and culling.
- **Written:** 2026-12-12.
