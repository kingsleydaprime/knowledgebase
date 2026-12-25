---
id: 04e1d01b-1a79-41d9-abeb-229681f5ab3d
---

# The Game Loop 1: Frames and Delta Time

**A game loop is: read what happened, change the world a little, draw it, repeat — and the amount the world changes each time is speed multiplied by how long the last frame took.**

## Before you start
<!-- bite: 27b8b1f3-7c66-4fb2-8561-49c1f923679a -->

You have [[game-development/libraries/pygame/02-your-first-window|Your First Window]] running: `main.py` opens the window and repaints the still frame. Read [[game-development/03-frame-time-and-delta-time|Frame Time and Delta Time]] for why speeds are multiplied by `dt`.

After this lesson you will be able to:

- keep a steady frame rate with `pygame.time.Clock`;
- measure each frame's `dt` in seconds and move Ada at 220 px/s at any frame rate;
- explain, with numbers, why moving "3 pixels per frame" is a bug and not a shortcut.

## What a game loop is
<!-- bite: a456f30c-5936-43a2-966f-cf9195faada7 -->

How does Ada run at the same speed on every screen? Last lesson's loop repainted the same frame forever. Now Ada runs to the right on her own, at 220 pixels per second on a 60 Hz screen, a 120 Hz screen, or a tired old laptop that manages 30 frames a second.

## Where we stopped
<!-- bite: 32ca46cc-41e7-457b-ad6f-32fc942aafdd -->

`main.py` draws the sky, the rooftop strip and Ada's box, pumps events, and flips — forever, unchanged.

## Frames arrive whenever the screen is ready
<!-- bite: b8b11cac-c933-47a0-9c33-5e13b9de6e00 -->

`pygame.time.Clock` does two jobs. `clock.tick(60)` waits, if needed, so the loop runs at most 60 times a second, and returns how many milliseconds the previous frame took. That returned time is the one new idea in this lesson: the frame's **dt** (delta time), the real duration of the last frame. Divide by 1000 to get seconds, because every speed in this subject is written per second.

The rule from [[game-development/03-frame-time-and-delta-time|the core lesson]] is one line:

$$\text{distance moved} = \text{speed} \times dt$$

**Formula:** distance $= v \times dt$. **What we know:** $v = 220$ px/s. **What we want:** distance in one frame, at different frame rates.

| Frame rate | $dt$ | Distance that frame, $220 \times dt$ | Distance in one second |
|---|---|---|---|
| 30 fps | $1/30$ s | **7.33 px** | 220 px |
| 60 fps | $1/60$ s | **3.67 px** | 220 px |
| 144 fps | $1/144$ s | **1.53 px** | 220 px |

The steps are different sizes, but the total per second is the same. Contrast that with "move 3 px per frame": in one second that covers $3 \times 30 = 90$ px on a slow screen and $3 \times 144 = 432$ px on a fast one. Same code, two different games. That is the bug `dt` exists to prevent:

![After one second, 3 px per frame covers 180 px at 60 Hz and 432 px at 144 Hz, while 220 times dt covers 220 px at both](../../images/gd-frame-rate-movement.svg)

## Terms used in this lesson
<!-- bite: 6bc00541-71e4-46e3-8b7e-5a8360e80b84 -->

1. **Frame**: A frame is one pass around the loop: events read, world changed, picture drawn and flipped. At 60 fps a frame gets $1000/60 \approx 16.67$ ms of real time.
2. **Clock**: The Clock is Pygame's stopwatch. `tick(frames_per_second)` waits out the rest of the frame budget and returns the milliseconds the last frame actually took.
3. **dt**: dt (delta time) is how long the last frame took, in seconds. Movement is always speed times dt, never speed times "one frame".

## Step 1: Ada runs
<!-- bite: 446430ac-e03a-44f5-8725-1596429cc9d6 -->

Replace `main.py` with the loop from [[game-development/libraries/pygame/02-your-first-window|lesson 02]] plus a clock and one moving number:

```python
import pygame

WIDTH, HEIGHT = 640, 352
SKY = (125, 211, 252)
ROOF = (180, 83, 9)
ADA = (37, 99, 235)
SPEED = 220                 # px per second


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Rooftop Runner")
    clock = pygame.time.Clock()

    x = 100.0                 # a float: she moves 3.67 px a frame, not whole pixels
    running = True
    while running:
        dt = clock.tick(60) / 1000.0     # ms -> seconds, capped at 60 fps

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        x += SPEED * dt
        if x > WIDTH:                    # walked off the right edge: wrap round
            x = -20.0

        screen.fill(SKY)
        pygame.draw.rect(screen, ROOF, (0, 288, WIDTH, 64))
        pygame.draw.rect(screen, ADA, (round(x), 260, 20, 28))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
```

Three things to notice:

1. `x` is a float and stays a float. She moves $220/60 \approx 3.67$ px per frame, and rounding to whole pixels every step would throw the fractions away. Round only when drawing: `round(x)`.
2. Ada's $y$ is now 260, not 200. Her box is 28 high, so her bottom is at $260 + 28 = 288$ — exactly the top of the rooftop strip. She stands on the roof now.
3. The wrap (`x = -20`, one box-width off the left edge) is training wheels so the movement stays visible. The level replaces it in [[game-development/libraries/pygame/07-the-level-as-a-grid|lesson 07]].

**Done when** Ada's box crosses the 640 px window in about 3 seconds ($640 / 220 \approx 2.9$ s) and wraps back to the left, standing on the rooftop strip the whole way.

## Step 2: prove the speed is the screen's, not the code's
<!-- bite: 164f9271-9511-41f3-a028-aac8305899cb -->

Change `clock.tick(60)` to `clock.tick(30)` and run again. Half as many frames per second, each with twice the `dt` — she still crosses in about 3 seconds, just in bigger, choppier steps. Now change the move line to `x += 3` (per frame, no `dt`) and run at both caps: at 60 fps she covers 180 px in a second; at 30 fps she crawls at half that. Put `SPEED * dt` and the 60 cap back.

**Done when** you have seen both behaviours and the line is `x += SPEED * dt` again. That crawl is the single most common beginner bug in game programming, and you have now met it on purpose.

## Your project so far
<!-- bite: 1061605a-02a9-4ef9-a2b6-687ac2771f2a -->

```text
rooftop-runner/
└── main.py             a Clock loop: Ada runs right at 220 px/s at any frame rate
```

One variable moves now. The problem with this loop is hiding in Step 2: when the frame rate drops, the steps get bigger, and physics simulated in uneven steps behaves unevenly. The next lesson fixes the step size itself.

## Common pitfalls
<!-- bite: ce15d32e-04f3-4867-8fd8-35f037996237 -->

1. **Forgetting `/ 1000.0`.** `tick` returns milliseconds. Without the division `dt` is a thousand times too big and Ada teleports off the screen on frame one.
2. **Moving per frame.** `x += 3` looks fine on your monitor and is a different game on everyone else's. Speeds are per second, multiplied by `dt`, always.
3. **Rounding the position every step.** `x = round(x + SPEED * dt)` discards up to half a pixel per frame and she stutters. Keep the float, round only the drawing.
4. **No frame cap at all.** `clock.tick()` with no argument measures but does not wait, so the loop spins and redraws as fast as the computer can, burning the fan. This subject caps at 60 until [[game-development/libraries/pygame/04-the-game-loop-2|lesson 04]] makes the cap unnecessary for correctness (it still uses one for sanity).

## Check your understanding
<!-- bite: 5834ff0f-f203-48d0-bc32-01b783de742d -->

1. <!-- q: exact id="0d414f2b" answer="0.025" -->
   The Clock's `tick` returns 25 for a frame. What is `dt` in seconds?

   <details><summary>Answer</summary>

   **Formula:** $dt = \text{ms} / 1000$. **What we know:** 25 ms. $25 / 1000 = \mathbf{0.025\ s}$.

   </details>

2. <!-- q: exact id="dc30ffe2" answer="5.5" -->
   Ada moves at 220 px/s and a frame has $dt = 0.025$ s. How far does she move in that frame?

   <details><summary>Answer</summary>

   **Formula:** distance $= v \times dt$. **What we know:** $v = 220$ px/s, $dt = 0.025$ s. $220 \times 0.025 = \mathbf{5.5\ px}$.

   </details>

3. <!-- q: mcq id="82e81b78" -->
   A classmate moves Ada with `x += SPEED` once per frame, with no `dt`. On a 144 Hz monitor Ada runs noticeably faster than on a 60 Hz monitor. Why?

   - [x] `SPEED` is now per frame, not per second, so more frames per second means more distance per second
   - [ ] The monitor makes Python run faster
   - [ ] The Clock returns a bigger number at 144 Hz
   - [ ] `x` is drawn with the wrong rounding

   <details><summary>Answer</summary>

   Without `dt`, the code adds a whole `SPEED` every frame. At 144 frames a second Ada gains `SPEED` 144 times a second; at 60, only 60 times. Multiplying by `dt` (seconds per frame) makes the total $v \times 1\ \text{s}$ on any screen.

   </details>

## Before moving on
<!-- bite: 0e6941f1-04ce-41b9-96b7-13a2f9cb502f -->

You're done when Ada crosses the window in about 3 seconds at a 60 cap and at a 30 cap, and you can explain why `x += 3` crawls when the cap drops.

**Next:** [[game-development/libraries/pygame/04-the-game-loop-2|The Game Loop 2: a Fixed Timestep]]. The speed is right now, but every step is a different size. Physics needs the same step every time, so the accumulator is next.

## About this lesson
<!-- bite: f3a9fe0a-e9f5-442c-a98d-406b1225a0f6 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/03-the-game-loop-1|Canvas and Three.js 02]] with the same numbers.
- **Written:** 2026-12-12.
