---
id: 8def5764-6a7f-49a7-b987-32f428159576
---

# The Game Loop 2: a Fixed Timestep

**A fixed timestep means the game world always changes in steps of exactly 1/60 of a second, however long each real frame took.**

## Before you start
<!-- bite: db9a663b-60e4-4a2d-8909-c63ef34c324e -->

You have [[game-development/libraries/raylib/03-the-game-loop-1|The Game Loop 1]] running: Ada crosses at 220 px/s with `x += SPEED * dt` inside a `SetTargetFPS(60)` loop, `dt` from `GetFrameTime()`. Read [[game-development/04-the-fixed-timestep|The Fixed Timestep]] for the accumulator worked by hand.

After this lesson you will be able to:

- write the accumulator as a `Loop` struct in its own files, `loop.h` and `loop.c`;
- test it with a plain C test program, with no window open;
- drive `update` from `loop_advance` so `update` always receives exactly $1/60$ s.

## What a fixed timestep is
<!-- bite: 3f832227-41b5-4947-8e8b-b7486ae74869 -->

Why should every step of the world be the same size? [[game-development/libraries/raylib/03-the-game-loop-1|Lesson 03]] made Ada's average speed right on any screen, but each step was a different size: 7.33 px on a slow frame, 1.53 px on a fast one, and whatever a hiccup hands you. Step 1 of the hitches is where jumps start tunnelling through floors. Now we i the accumulator from [[game-development/04-the-fixed-timestep|the core lesson]], written as its own small module so it can be tested without a window.

## Terms used in this lesson
<!-- bite: 6f1423da-997e-4f20-b246-30b1fd8ebd71 -->

1. **Accumulator**: The accumulator (`acc`) is saved-up real time that has not been simulated yet. Each frame adds its `dt` to it; while it holds at least one step, the world runs one step and the step's worth is subtracted.
2. **Fixed step**: The fixed step `LOOP_DT = 1/60` s is the only `dt` the world ever sees. `update(LOOP_DT)` is called zero, one, or several times per frame — never with any other value.
3. **Clamp**: The clamp caps how much real time one frame may add: at most 0.25 s. Without it, a stall (dragging the window, a breakpoint, sleep) creates a backlog the loop must catch up in one frame — the spiral of death.

## Where we stopped
<!-- bite: 5749f676-1ef8-4954-82e3-53b7aefbc7ae -->

`main.c` moves Ada's box by `SPEED * dt` inside the loop, with a different step size every frame.

## Step 1: the module
<!-- bite: 9f8adedb-dd84-4737-be81-fff4db71f92e -->

Make `loop.h`:

```c
#ifndef LOOP_H
#define LOOP_H

/* The fixed-timestep loop: the game always moves in steps of exactly 1/60 s,
   however fast or slow the screen draws. */

#define LOOP_DT (1.0 / 60.0)    /* one simulation step, in seconds */
#define LOOP_MAX_FRAME 0.25     /* never catch up more than a quarter second */

typedef struct {
    double acc;                 /* time waiting to be simulated */
} Loop;

void loop_init(Loop *loop);

/* Feed in how long the last frame took, clamped to LOOP_MAX_FRAME.
   Returns how many whole LOOP_DT steps the saved-up time pays for. */
int loop_advance(Loop *loop, double frame_time);

/* How far we are towards the next step, 0 to 1, for drawing. */
double loop_alpha(const Loop *loop);

#endif
```

## Step 1: the implementation (`loop.c`)
<!-- bite: 19c74174-ad3f-402e-ab18-cfe7c1711a72 -->

`loop.c` is the accumulator itself: fed a frame time, it hands back how many whole steps the saved-up time pays for.

```c
#include "loop.h"

void loop_init(Loop *loop) {
    loop->acc = 0.0;
}

int loop_advance(Loop *loop, double frame_time) {
    int steps = 0;
    if (frame_time > LOOP_MAX_FRAME) frame_time = LOOP_MAX_FRAME;
    loop->acc += frame_time;
    while (loop->acc >= LOOP_DT) {
        steps++;
        loop->acc -= LOOP_DT;
    }
    return steps;
}

double loop_alpha(const Loop *loop) {
    return loop->acc / LOOP_DT;
}
```

`loop.c` knows nothing about raylib: no window, no drawing. That is what lets a plain C test drive it — and what makes it worth keeping when the game gets bigger. `loop_advance` returns a count rather than calling your `update` itself, so `main` stays in charge of when steps run.

## Step 2: test it
<!-- bite: 46adc7f8-2a65-43f7-beeb-0a5d1f821046 -->

Make `test_loop.c`. It needs no window and no raylib — it links `loop.c` alone (plus `-lm` for `fabs`), and it prints one line per failure, then a summary:

```c
#include <math.h>
#include <stdio.h>
#include "loop.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

int main(void) {
    /* Four frames of 10, 10, 10 and 50 ms pay for 0, 1, 0 and 3 steps. */
    Loop loop;
    loop_init(&loop);
    double frames[] = {0.010, 0.010, 0.010, 0.050};
    int want[] = {0, 1, 0, 3};
    for (int i = 0; i < 4; i++) {
        int steps = loop_advance(&loop, frames[i]);
        expect(steps == want[i], "four frames give 0, 1, 0, 3 steps");
    }
    expect(fabs(loop.acc - 0.01333) < 0.0001, "13.33 ms left in the accumulator");

    /* A 2-second stall is clamped to a quarter second: 15 steps, not 120. */
    Loop stalled;
    loop_init(&stalled);
    int steps = loop_advance(&stalled, 2.0);
    expect(steps <= 15, "a stall never pays for more than 15 steps");
    expect(steps >= 14, "a stall still pays for about 15 steps");

    if (failures == 0) printf("all loop tests passed\n");
    return failures != 0;
}
```

Compile and run it in the project folder:

```bash
gcc -Wall -Wextra -std=c99 test_loop.c loop.c -o test_loop -lm
./test_loop
```

(On macOS, `clang` with the same flags. On Windows, the same `gcc` in the w64devkit terminal from [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]].)

The first test feeds the four frames 10, 10, 10 and 50 ms from the core lesson's picture and expects 0, 1, 0 and 3 steps:

![The accumulator over frames of 10, 10, 10 and 50 ms: 0, 1, 0 and 3 steps](../../images/gd-accumulator.svg)

**Done when** it prints `all loop tests passed`. The point of the lesson is hiding in the test: `update` will only ever be handed `LOOP_DT`, because the accumulator — not the screen — decides the steps.

## Step 3: drive the game with it
<!-- bite: 88397c5b-e478-4454-808d-5344cebd5051 -->

In `main.c`, move the changing out of the frame loop into an `update` function, and let `loop_advance` say how many times to run it. Add `#include "loop.h"` with the other includes, then replace the `float x` declaration and the move lines:

```c
static float ada_x = 100.0f;

static void update(float dt) {
    ada_x += SPEED * dt;
    if (ada_x > WIDTH) ada_x = -20.0f;    /* walked off the right edge: wrap round */
}
```

and in `main`, alongside `SetTargetFPS(60)`:

```c
    Loop loop;
    loop_init(&loop);
```

and inside the `while` loop, where `x += SPEED * dt` used to be:

```c
        int steps = loop_advance(&loop, GetFrameTime());
        for (int i = 0; i < steps; i++) update((float)LOOP_DT);
```

(the drawing code stays, now reading `ada_x` with `(int)lroundf(ada_x)` where it drew `(int)lroundf(x)` before).

The game now has two files, so the `Makefile` recipe needs `loop.c` added. Change its command line to:

```text
$(CC) $(CFLAGS) main.c loop.c -o rooftop-runner $(LIBS)
```

**Done when** `make` builds, Ada still crosses in about 3 seconds — now in exact 1/60 s steps, 0, 1 or several at a time — and `./test_loop` still passes.

## Your project so far
<!-- bite: 04c5f405-d45b-4c0d-9f97-7462f5a551dd -->

```text
rooftop-runner/
├── version.c     ← prints raylib's version: the install works (lesson 01)
├── Makefile      ← builds main.c and loop.c into rooftop-runner
├── main.c        ← the frame loop: poll time, run fixed steps, draw
├── loop.h        ← the accumulator's declaration: LOOP_DT and the Loop struct
├── loop.c        ← the accumulator: saved-up time in, whole steps out
└── test_loop.c   ← the loop's tests, no window needed
```

One variable still moves on its own. Nobody is steering her yet — input is next.

## Common pitfalls
<!-- bite: c2016fb6-7a2f-4768-93b2-51b00bf2a0c7 -->

1. **Feeding `update` the raw frame `dt` anyway.** If any code path still calls `update(GetFrameTime())`, the fixed step is a lie. Everything that moves the world goes through the accumulator's steps.
2. **Forgetting the clamp.** Feed a 2 s stall straight in and the loop tries to run 120 steps in one frame, takes longer than 2 s doing it, and stalls harder — the spiral of death. `LOOP_MAX_FRAME` caps the catch-up at a quarter second.
3. **Comparing frame times in the wrong units.** `GetFrameTime()` returns seconds, so `LOOP_DT` and the test frames are seconds too. A frame of `16.7` (milliseconds) fed into `loop_advance` pays for a thousand steps. It gets clamped to 15, and the game slows to a crawl instead of crashing — check the units when it does.
4. **Drawing inside `update`.** Steps can run zero or several times per frame; drawing belongs once per frame, after the steps, between `BeginDrawing()` and `EndDrawing()`.

## Check your understanding
<!-- bite: 9b96553a-cc4a-47f8-8425-e6b59e0701e1 -->

1. <!-- q: exact id="466c1b01" answer="1" -->
   The accumulator holds 0.020 s and a frame of 0.010 s arrives. A step is 1/60 s (about 0.01667 s). How many steps run for that frame, and how much time is left afterwards? Give the step count.

   <details><summary>Answer</summary>

   $0.020 + 0.010 = 0.030$ s saved up, which pays for **1** step of 0.01667 s, leaving about 0.01333 s in the accumulator — the same leftover as the lesson's four-frame test.

   </details>

2. <!-- q: exact id="6b76966a" answer="15" -->
   The window is dragged for 2 seconds and `GetFrameTime()` reports 2.0 s. The clamp caps one frame at 0.25 s. How many steps does the loop run to catch up?

   <details><summary>Answer</summary>

   At most $0.25 / (1/60) = 15$ steps, not the 120 steps an unclamped 2 s would demand. The game runs a quarter second slow and then carries on.

   </details>

3. <!-- q: open id="a8afcdef" -->
   Why is `update` never allowed to see the raw frame time, even though [[game-development/libraries/raylib/03-the-game-loop-1|lesson 03]]'s version worked fine on screen?

   <details><summary>Answer</summary>

   Model answer: with the raw `dt`, every step is a different size, so anything stepped by hand — gravity, collision pushes, animation timers — behaves differently at different frame rates and after every hitch. The fixed step gives the world one step size, always 1/60 s, so the physics is the same game on every screen; only how many steps per frame varies.

   </details>

## Before moving on
<!-- bite: d1068af6-7b66-434f-8148-c068df899862 -->

You're done when `./test_loop` passes, Ada crosses in about 3 seconds in exact steps, and you can say what the accumulator holds after the 10, 10, 10, 50 ms frames (about 13.33 ms).

**Next:** [[game-development/libraries/raylib/05-input-and-actions|Input and Actions]]. Ada runs by herself; now the player steers, through named actions instead of raw keys.

## About this lesson
<!-- bite: cb50c202-de76-45e7-966d-871b329398f0 -->

- **Not run yet:** the game hasn't been run by you, so the step counts here are what the test program should print, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]]. Read [[game-development/04-the-fixed-timestep|the core lesson]] alongside it.
- **Written:** 2026-12-12.
