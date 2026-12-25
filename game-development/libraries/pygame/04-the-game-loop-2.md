---
id: a1b652d4-ec83-4589-b05c-d685c831834d
---

# The Game Loop 2: a Fixed Timestep

**A fixed timestep means the game world always changes in steps of exactly 1/60 of a second, however long each real frame took.**

## Before you start
<!-- bite: 0a93470a-b5d1-4613-8b66-909a37479bb4 -->

You have [[game-development/libraries/pygame/03-the-game-loop-1|The Game Loop 1]] running: Ada crosses at 220 px/s with `x += SPEED * dt` inside a `clock.tick(60)` loop. Read [[game-development/04-the-fixed-timestep|The Fixed Timestep]] for the accumulator worked by hand.

After this lesson you will be able to:

- write the accumulator as a `Loop` class in its own file, `loop.py`;
- test it with `unittest`, with no window open;
- drive `update` from the Clock so `update` always receives exactly $1/60$ s.

## What a fixed timestep is
<!-- bite: 00e3a2f6-2f83-4fb1-bdec-0b34a0eabfa4 -->

Why should every step of the world be the same size? [[game-development/libraries/pygame/03-the-game-loop-1|Lesson 03]] made Ada's average speed right on any screen, but each step was a different size: 7.33 px on a slow frame, 1.53 px on a fast one, and whatever a hiccup hands you. Step 1 of the hitches is where jumps start tunnelling through floors. Now we i the accumulator from [[game-development/04-the-fixed-timestep|the core lesson]], written as its own small module so it can be tested without a window.

## Terms used in this lesson
<!-- bite: f8b92d23-5bbd-440d-8e7d-08a18e0e79ae -->

1. **Accumulator**: The accumulator (`acc`) is saved-up real time that has not been simulated yet. Each frame adds its `dt` to it; while it holds at least one step, the world runs one step and the step's worth is subtracted.
2. **Fixed step**: The fixed step `DT = 1/60` s is the only `dt` the world ever sees. `update(DT)` is called zero, one, or several times per frame — never with any other value.
3. **Clamp**: The clamp caps how much real time one frame may add: at most 0.25 s. Without it, a stall (dragging the window, a breakpoint, sleep) creates a backlog the loop must then "catch up" in one frame — the spiral of death.

## Where we stopped
<!-- bite: 717ac8e1-3980-42aa-ac89-e51923b75992 -->

`main.py` moves Ada's box by `SPEED * dt` inside the loop, with a different step size every frame.

## Step 1: the module
<!-- bite: 4b32b714-9a71-4b0e-bdf0-b1f5d7a96b3e -->

Make `loop.py`:

```python
# The fixed-timestep loop: the game always moves in steps of exactly 1/60 s,
# however fast or slow the screen draws.

DT = 1 / 60          # one simulation step, in seconds
MAX_FRAME = 0.25     # never catch up more than a quarter of a second


class Loop:
    def __init__(self) -> None:
        self.acc = 0.0          # time waiting to be simulated

    def advance(self, frame_time: float, step) -> float:
        """Feed in how long the last frame took. Runs `step(DT)` as many
        times as the saved-up time allows and returns how far we are
        towards the next step (0 to 1), for drawing."""
        self.acc += min(frame_time, MAX_FRAME)
        while self.acc >= DT:
            step(DT)
            self.acc -= DT
        return self.acc / DT
```

`loop.py` knows nothing about Pygame: no window, no events. That is what lets a plain Python test drive it.

## Step 2: test it
<!-- bite: da5d1c0d-72d8-4c90-b92e-6dbe6014310c -->

Make `test_loop.py`:

```python
import unittest

from loop import DT, Loop


class TestLoop(unittest.TestCase):
    def test_four_frames(self):
        loop = Loop()
        steps = []
        counts = []
        for frame in (0.010, 0.010, 0.010, 0.050):
            before = len(steps)
            loop.advance(frame, lambda dt: steps.append(dt))
            counts.append(len(steps) - before)
        self.assertEqual(counts, [0, 1, 0, 3])
        self.assertAlmostEqual(loop.acc, 0.01333, places=4)

    def test_stall_is_clamped(self):
        loop = Loop()
        steps = []
        loop.advance(2.0, lambda dt: steps.append(dt))   # a 2 s stall
        self.assertLessEqual(len(steps), 15)             # 0.25 s at 1/60
        self.assertGreaterEqual(len(steps), 14)          # floating point may drop one

    def test_every_step_is_exactly_dt(self):
        loop = Loop()
        seen = []
        loop.advance(0.1, seen.append)
        self.assertTrue(seen)
        self.assertTrue(all(dt == DT for dt in seen))


if __name__ == "__main__":
    unittest.main()
```

Run it in the project folder with the environment activated:

```bash
python -m unittest test_loop -v
```

The first test feeds the four frames 10, 10, 10 and 50 ms from the core lesson's picture and expects 0, 1, 0 and 3 steps:

![The accumulator over frames of 10, 10, 10 and 50 ms: 0, 1, 0 and 3 steps](../../images/gd-accumulator.svg)

**Done when** all three tests pass. The third is the point of the lesson: `update` never sees any `dt` except `DT`.

## Step 3: drive the game with it
<!-- bite: 30d3ae44-ed36-420e-924c-e97bddc3ba98 -->

In `main.py`, move the changing out of the frame loop into an `update` function, and let `advance` call it:

```python
import pygame

from loop import Loop

# ... WIDTH, HEIGHT, colours, SPEED as before ...

def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Rooftop Runner")
    clock = pygame.time.Clock()
    loop = Loop()

    state = {"x": 100.0}          # Ada's position, for now just a number

    def update(dt: float) -> None:
        state["x"] += SPEED * dt          # dt is always exactly 1/60 here
        if state["x"] > WIDTH:
            state["x"] = -20.0

    running = True
    while running:
        frame_time = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        loop.advance(frame_time, update)

        screen.fill(SKY)
        pygame.draw.rect(screen, ROOF, (0, 288, WIDTH, 64))
        pygame.draw.rect(screen, ADA, (round(state["x"]), 260, 20, 28))
        pygame.display.flip()

    pygame.quit()
```

The frame now only measures time, pumps events, hands the time to `advance`, and draws once. (The little `state` dict is a stand-in: next-but-one lesson Ada gets a real `Player` object and the dict goes away.)

**Done when** the box moves exactly as before, and dragging the window around for ten seconds and letting go no longer makes it leap: the clamp caps the catch-up at a quarter of a second.

## Your project so far
<!-- bite: c5f98604-8335-4f83-8e5f-04ded37b3316 -->

```text
rooftop-runner/
├── main.py             Clock → advance(frame_time, update) → draw once per frame
├── loop.py             the fixed-timestep accumulator
└── test_loop.py        three tests, run with python -m unittest
```

## Common pitfalls
<!-- bite: 1629d361-6a59-4265-9171-b8a760abac49 -->

1. **Passing `frame_time` to `update`.** Then nothing is fixed. `update` takes the `dt` that `advance` passes it, which is always `DT`.
2. **Drawing inside `update`.** A busy frame runs `update` three times; drawing would happen three times too. Draw once per frame, after `advance`.
3. **Expecting exactly 15 steps from a 0.25 s catch-up.** 0.25 is 15 × 1/60 only on paper; in floating point the last step can fall a hair short, giving 14. The test accepts 14 or 15 — asserting exactly 15 would make a correct loop fail.
4. **Dropping the clamp "because it never happens".** It happens the first time you drag the window, breakpoint, or suspend the laptop. 0.25 s of catch-up is invisible; 10 s is a teleport, and the frame after that is worse — the spiral of death from the core lesson.

## Check your understanding
<!-- bite: 0ea2f1f3-73f4-4790-ba12-c10d2ebb9487 -->

1. <!-- q: exact id="c339676c" answer="3" -->
   `DT` is 1/60 s. The accumulator already holds 0.01 s, and `advance` is called with a frame time of 0.04 s. How many times is `step` called?

   <details><summary>Answer</summary>

   **Formula:** total saved time $T = \text{acc} + \text{frame}$, steps $= \lfloor T / DT \rfloor$. **What we know:** $\text{acc} = 0.01$ s, frame $= 0.04$ s, $DT \approx 0.01667$ s. $T = 0.05$ s, and $0.05 / 0.01667 = 3$ steps, leaving $0.05 - 3 \times 0.01667 = 0.0$ s. **3 times.**

   </details>

2. <!-- q: mcq id="92773742" -->
   Why does `Loop.advance` clamp the frame time to 0.25 s?

   - [x] So one long stall cannot demand seconds of catch-up steps in a single frame (the spiral of death)
   - [ ] Because the Clock cannot measure more than 0.25 s
   - [ ] To make the game run at 4 fps
   - [ ] Because `DT` is 0.25 s

   <details><summary>Answer</summary>

   A stall adds its whole duration to the accumulator. Unclamped, a 10 s pause means 600 steps of work in the next frame, which stalls again — the spiral of death. The clamp plays at most a quarter second of catch-up and forgives the rest.

   </details>

3. <!-- q: open id="d8abcb8a" -->
   Where does drawing happen in the new `main.py`, and why not inside `update`? Answer in your own words.

   <details><summary>Answer</summary>

   Model answer: drawing happens once per frame, after `advance` returns. `update` runs zero, one, or several times per frame, so drawing inside it would draw several times a frame (wasted work, and intermediate pictures the player never sees) or not at all on a frame with no step.

   </details>

## Before moving on
<!-- bite: 833f234d-c7c7-4d4f-9c61-1e8220a02942 -->

You're done when the three tests pass, the box moves as before, and a ten-second window-drag no longer makes it leap.

**Next:** [[game-development/libraries/pygame/05-input-and-actions|Input and Actions]]. The box moves on its own, in perfect steps. Time to let the player drive it.

## About this lesson
<!-- bite: 61df6f55-9ce1-4807-88f9-2c09bb5b70da -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/04-the-game-loop-2/index|Canvas and Three.js 03]] with the same numbers.
- **Written:** 2026-12-12.
