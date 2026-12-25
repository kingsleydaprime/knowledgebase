---
id: b81c0d8a-51f1-4ed7-99bd-bfd496138baa
---

# Input and Actions

**An action is a named intention — "left", "right", "jump" — and the game asks about actions, never about physical keys.**

## Before you start
<!-- bite: 8c36abe4-fdb6-4004-bbf8-065ff9f90b58 -->

You have [[game-development/libraries/raylib/04-the-game-loop-2|The Game Loop 2]] running: `update(dt)` always gets exactly 1/60 s, called by `loop_advance`. Read [[game-development/05-input-and-actions|Input and Actions]] in the core course, which explains held, pressed and released and why pressed is cleared after every step.

After this lesson you will be able to:

- turn raylib's keys into a small set of actions with an `Input` struct;
- tell a tap from a hold, and stop one press counting in several steps;
- drive Ada's box left and right with actions, and clear one-off events at the end of each step.

## What an action is
<!-- bite: 7d1e9ff1-5ba9-40d4-ac36-9945b20e0357 -->

Should the game care which key you pressed? raylib reports keys through `IsKeyDown` (held), `IsKeyPressed` (went down this frame) and `IsKeyReleased` (came up this frame), which is not when our fixed steps run. Now we put an `Input` between raylib's keys and the game, so the game can ask three different questions: is it **held**, was it **pressed** this step, was it **released** this step?

## Terms used in this lesson
<!-- bite: 26bab7bd-d024-4207-a80a-64e23f1d0f03 -->

1. **Action**: An action is one named thing the player can mean: `ACT_LEFT`, `ACT_RIGHT`, `ACT_JUMP`. Several physical keys can mean the same action — the left arrow and the `A` key are both `ACT_LEFT`.
2. **Held**: An action is held while its key is down. Holding is a state, true every step the key stays down.
3. **Pressed**: An action was pressed if its key went down since the last step. Pressed is an event, true for exactly one step no matter how long the key stays down.
4. **Released**: An action was released if its key came up since the last step. Like pressed, it is true for exactly one step.

## Where we stopped
<!-- bite: aac37321-e9c0-4092-9a3d-a3582d040b17 -->

`update(dt)` moves the box steadily right at 220 px/s, called by `loop_advance` in fixed steps. Nobody is steering.

## Step 1: the module
<!-- bite: 6f811c77-c944-47b9-ab1f-afc00925892d -->

Make `input.h`:

```c
#ifndef INPUT_H
#define INPUT_H

#include <stdbool.h>

/* Keys become actions. The game asks "is jump held?" or "was jump pressed
   this step?", never "is the space bar down?". */

typedef enum {
    ACT_LEFT = 0,
    ACT_RIGHT,
    ACT_JUMP,
    ACT_COUNT
} Action;

typedef struct {
    bool held[ACT_COUNT];
    bool pressed[ACT_COUNT];    /* went down since the last step */
    bool released[ACT_COUNT];   /* came up since the last step */
} Input;

void input_init(Input *input);
void input_press(Input *input, Action action);    /* an action's key went down */
void input_release(Input *input, Action action);  /* an action's key came up */
bool input_is_held(const Input *input, Action action);
bool input_was_pressed(const Input *input, Action action);
bool input_was_released(const Input *input, Action action);
void input_blur(Input *input);      /* window lost focus: forget held keys */
void input_end_step(Input *input);  /* call at the end of every step */
void input_poll(Input *input);      /* read raylib's keys; needs an open window */

#endif
```

## Step 1: the implementation (`input.c`)
<!-- bite: 067e5589-0b9a-498a-a3a2-33e2aaa5b410 -->

`input.c` is the state machine: press, release and end-of-step over three small arrays, plus the one function that talks to raylib.

```c
#include "input.h"
#include "raylib.h"

void input_init(Input *input) {
    for (int i = 0; i < ACT_COUNT; i++) {
        input->held[i] = false;
        input->pressed[i] = false;
        input->released[i] = false;
    }
}

void input_press(Input *input, Action action) {
    if (input->held[action]) return;    /* already held: not a fresh press */
    input->held[action] = true;
    input->pressed[action] = true;
}

void input_release(Input *input, Action action) {
    input->held[action] = false;
    input->released[action] = true;
}

bool input_is_held(const Input *input, Action action) {
    return input->held[action];
}

bool input_was_pressed(const Input *input, Action action) {
    return input->pressed[action];
}

bool input_was_released(const Input *input, Action action) {
    return input->released[action];
}

void input_blur(Input *input) {
    for (int i = 0; i < ACT_COUNT; i++) input->held[i] = false;
}

void input_end_step(Input *input) {
    for (int i = 0; i < ACT_COUNT; i++) {
        input->pressed[i] = false;
        input->released[i] = false;
    }
}

/* One call per frame, before the fixed steps run. Held is re-read from the
   keys every frame, so two keys for one action (the arrow and A) both count. */
void input_poll(Input *input) {
    if (!IsWindowFocused()) {
        input_blur(input);
        return;
    }
    if (IsKeyPressed(KEY_LEFT) || IsKeyPressed(KEY_A)) input_press(input, ACT_LEFT);
    if (IsKeyPressed(KEY_RIGHT) || IsKeyPressed(KEY_D)) input_press(input, ACT_RIGHT);
    if (IsKeyPressed(KEY_UP) || IsKeyPressed(KEY_W) || IsKeyPressed(KEY_SPACE)) {
        input_press(input, ACT_JUMP);
    }
    if (IsKeyReleased(KEY_LEFT) || IsKeyReleased(KEY_A)) input_release(input, ACT_LEFT);
    if (IsKeyReleased(KEY_RIGHT) || IsKeyReleased(KEY_D)) input_release(input, ACT_RIGHT);
    if (IsKeyReleased(KEY_UP) || IsKeyReleased(KEY_W) || IsKeyReleased(KEY_SPACE)) {
        input_release(input, ACT_JUMP);
    }
    input->held[ACT_LEFT] = IsKeyDown(KEY_LEFT) || IsKeyDown(KEY_A);
    input->held[ACT_RIGHT] = IsKeyDown(KEY_RIGHT) || IsKeyDown(KEY_D);
    input->held[ACT_JUMP] = IsKeyDown(KEY_UP) || IsKeyDown(KEY_W) || IsKeyDown(KEY_SPACE);
}
```

Two details carry the lesson:

- The early `return` when the action is already held. Holding a key down must not count as a fresh press every step — and it also means pressing `A` while the left arrow is already held is not a new press of `ACT_LEFT`.
- `input_end_step` clears the one-off events. That is what makes "pressed" true for exactly one step.

`input_poll` is the only function that touches raylib, once per frame. Everything else is plain C over an `Input` struct — which is what Step 4 tests, with no window.

## Step 2: connect raylib
<!-- bite: f48473fa-da8a-40af-8027-21df06a26d54 -->

In `main.c`, add `#include "input.h"` and declare the input next to the loop, then poll it once per frame, before the fixed steps run:

```c
static Input input;
```

```c
    input_init(&input);
    Loop loop;
    loop_init(&loop);
```

```c
        input_poll(&input);
        int steps = loop_advance(&loop, GetFrameTime());
```

Polling once per frame, not per step, is the point: a frame that runs zero steps keeps its pressed for the next frame's step, and a frame that runs three steps spends that pressed on the first of them, because `update` calls `input_end_step` last.

`input_poll` also handles losing focus: while the window is not focused it forgets every held key. Alt-tab away while holding Right, let go, come back — without that clear, Ada runs right forever on a key nobody is holding.

## Step 3: drive the box with actions
<!-- bite: 2e08c4e9-439d-4b7a-8ded-7565ca706f8a -->

In `update`, steer by actions, then clear the one-off events last:

```c
static void update(float dt) {
    int direction = (input_is_held(&input, ACT_RIGHT) ? 1 : 0)
                  - (input_is_held(&input, ACT_LEFT) ? 1 : 0);
    ada_x += direction * SPEED * dt;
    if (ada_x < 0.0f) ada_x = 0.0f;
    if (ada_x > WIDTH - 20) ada_x = WIDTH - 20;
    if (input_was_pressed(&input, ACT_JUMP)) printf("jump!\n");
    input_end_step(&input);
}
```

(delete the automatic rightward move and wrap from [[game-development/libraries/raylib/04-the-game-loop-2|lesson 04]]; `x` now starts at 100 and is clamped to the window so she cannot walk off). The Makefile recipe gains `input.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c -o rooftop-runner $(LIBS)
```

![The jump key goes down on step 2 and up on step 7: held for five steps, pressed only on step 2, released only on step 7](../../images/gd-input-edges.svg)

**Done when** the left/right arrows and A/D move the box both ways, holding Space prints `jump!` **once** (at the press, not over and over), and releasing activates nothing. Jump itself does nothing yet — Ada has no gravity until the next lesson.

## Step 4: test it
<!-- bite: 54ca34d1-7d65-4f71-88df-d6451946ce31 -->

Make `test_input.c`. It drives the pure press/release functions directly, so it needs no window — but it does link raylib, because `input.c` also contains `input_poll`:

```c
#include <stdio.h>
#include "input.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

int main(void) {
    /* A tap: down on step 1, held through step 2, up on step 3. */
    Input in;
    input_init(&in);

    input_press(&in, ACT_JUMP);                     /* step 1: key down */
    expect(input_is_held(&in, ACT_JUMP), "held on the step it goes down");
    expect(input_was_pressed(&in, ACT_JUMP), "pressed on the step it goes down");
    input_end_step(&in);

    expect(input_is_held(&in, ACT_JUMP), "still held next step");
    expect(!input_was_pressed(&in, ACT_JUMP), "not pressed again while held");
    input_press(&in, ACT_JUMP);                     /* still down: no fresh press */
    expect(!input_was_pressed(&in, ACT_JUMP), "pressing a held action is not fresh");
    input_end_step(&in);

    input_release(&in, ACT_JUMP);                   /* step 3: key up */
    expect(!input_is_held(&in, ACT_JUMP), "not held after release");
    expect(input_was_released(&in, ACT_JUMP), "released on the step it comes up");
    input_end_step(&in);
    expect(!input_was_released(&in, ACT_JUMP), "released lasts one step");

    /* Losing the window forgets held keys, so nothing sticks. */
    input_press(&in, ACT_RIGHT);
    input_end_step(&in);
    input_blur(&in);
    expect(!input_is_held(&in, ACT_RIGHT), "blur forgets a held key");

    if (failures == 0) printf("all input tests passed\n");
    return failures != 0;
}
```

Compile and run it in the project folder:

```bash
gcc -Wall -Wextra -std=c99 test_input.c input.c -o test_input $(pkg-config --cflags --libs raylib) -lm
./test_input
```

**Done when** it prints `all input tests passed`, and in the game Space prints `jump!` once per press.

## Your project so far
<!-- bite: ac5cdcfc-ffa1-4af4-8628-87e1946ab10c -->

```text
rooftop-runner/
├── version.c     ← prints raylib's version: the install works (lesson 01)
├── Makefile      ← builds main.c, loop.c and input.c into rooftop-runner
├── main.c        ← the frame loop: poll keys, run fixed steps, draw
├── loop.h, loop.c
├── input.h       ← the actions: ACT_LEFT, ACT_RIGHT, ACT_JUMP
├── input.c       ← held/pressed/released, plus the raylib poll
├── test_loop.c
└── test_input.c
```

Ada moves when told and stops when released — instantly, full speed both ways. Running like that feels like a slide, not feet. Next lesson gives her acceleration, gravity and a jump.

## Common pitfalls
<!-- bite: 91fad703-c276-4b29-860a-ff0930662bd9 -->

1. **Asking raylib's key functions inside `update`.** `IsKeyPressed` answers per frame, but `update` runs zero, one or several times per frame: a press can be spent by the first step and missed by the rest, or counted in three steps at once. Poll once per frame into the `Input`, and let steps ask the `Input`.
2. **Forgetting `input_end_step`.** Without the clear at the end of `update`, "pressed" stays true every step after the press, and a held Space jumps again as soon as she lands. Cleared at the end of the step, it is true exactly once.
3. **Polling after the steps.** A press that arrives during a three-step frame belongs to the first of those steps. Poll before `loop_advance`, so every step in the frame sees the same held set and only the first sees the pressed.
4. **No focus clear.** Alt-tab while holding a key and the game never hears the release: she keeps running on a key nobody holds. `input_poll` clears held keys while the window is unfocused, every frame.

## Check your understanding
<!-- bite: 64b334f3-4b53-4e3c-af89-d0173a6a0695 -->

1. <!-- q: exact id="2d2c39db" answer="5" -->
   The jump key goes down on step 2 and up on step 7, as in the picture above. For how many steps is `ACT_JUMP` held (steps when `input_is_held` is true)?

   <details><summary>Answer</summary>

   Steps 2, 3, 4, 5 and 6: **5** steps held, pressed only on step 2 and released only on step 7.

   </details>

2. <!-- q: mcq id="ec12d4f9" -->
   A frame runs three fixed steps (`loop_advance` returns 3) and the player pressed jump during that frame. `input_end_step` is called at the end of `update`. In which steps does `input_was_pressed(..., ACT_JUMP)` return true?

   - [x] Only the first step
   - [ ] All three steps
   - [ ] None of them — the press is lost between frames
   - [ ] Only the last step

   <details><summary>Answer</summary>

   Only the first. `input_poll` ran before the steps and set pressed; the first `update` sees it and clears it with `input_end_step`, so steps two and three see a clean slate.

   </details>

3. <!-- q: open id="9e59a0ae" -->
   Why does the game ask about `ACT_JUMP` instead of asking raylib whether the space bar is down? What does the indirection buy?

   <details><summary>Answer</summary>

   Model answer: the game thinks in intentions, not keys. One action can be several keys (arrows and WASD), the mapping lives in one place (`input_poll`), and held/pressed/released are normalised to steps — including surviving zero-step frames and being spent exactly once in multi-step frames. The update code reads the same whatever the player presses.

   </details>

## Before moving on
<!-- bite: 0fe92bc0-06b7-400d-988a-7675f42bcff8 -->

You're done when `./test_input` passes, the box moves both ways by actions, Space prints `jump!` exactly once per press, and alt-tabbing away mid-hold does not leave her running.

**Next:** [[game-development/libraries/raylib/06-running-and-gravity|Running and Gravity]]. Instant full-speed sliding and no vertical movement — next lesson is acceleration, braking, gravity and the jump arc.

## About this lesson
<!-- bite: 36f4b54b-7172-47b2-b354-1ce591d7bc1d -->

- **Not run yet:** the game hasn't been run by you, so the printed `jump!` is what the code should do, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]]. Read [[game-development/05-input-and-actions|the core lesson]] alongside it.
- **Written:** 2026-12-12.
