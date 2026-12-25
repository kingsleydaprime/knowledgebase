---
id: 9122931a-8ba6-4c94-81fe-c93b008807b0
---

# Jumping That Feels Good

**A jump that only works when her feet are exactly on a roof feels unfair, so the game forgives: a few steps after leaving a ledge still count (coyote time), a press a few steps before landing still counts (jump buffering), and letting go early cuts the jump short.**

## Before you start
<!-- bite: c3d3d271-1d0a-4080-9661-1777381fd39d -->

You have [[game-development/libraries/raylib/09-collisions-2|Collisions 2]]: Ada moves through the tiles and jumps only when `on_ground`. Read [[game-development/10-game-feel|Game Feel]], which explains the three rules and why they count steps instead of seconds.

After this lesson you will be able to:

- add coyote time and a jump buffer with two step counters;
- cut the jump short when jump is released while rising;
- remember which way Ada faces, for drawing in the next lessons.

## What a forgiving jump is
<!-- bite: a84eb16c-e88a-4724-abdd-50351d107e0a -->

Why does a strict jump feel unfair? Three small counters in `player.c`, counted in steps because everything else in this game is counted in steps. Nothing else about jumping changes.

## Terms used in this lesson
<!-- bite: 1564a935-6ef4-4fa9-a0dd-439d19b8946f -->

1. **Coyote time**: Coyote time is a grace period after leaving the ground during which a jump still works, named for the cartoon coyote who runs on air for a step or two before looking down. Here: 6 steps, 0.1 s.
2. **Jump buffer**: The jump buffer remembers a jump press for a few steps, so pressing slightly *before* landing still jumps the moment she lands. Here: 6 steps.
3. **Jump cut**: The jump cut is letting go of jump while rising, which halves the upward speed — a tap becomes a short hop instead of a full jump.

## Where we stopped
<!-- bite: c81c0ec6-3f02-4aba-a23a-97979891e8c7 -->

Ada's jump is exact and unforgiving: press while airborne and nothing happens, however close to the ground or the ledge she is.

## Step 1: the final player module
<!-- bite: 0d023491-f6e6-462c-af34-7a005debc634 -->

`Player` gains three fields — `coyote`, `buffer` and `facing` — and the jump rule becomes "a remembered press and recent ground, together". This is the last version of `player.h`/`player.c` for the rest of the game; nothing else in them changes. Replace both files:

```c
#ifndef PLAYER_H
#define PLAYER_H

#include <stdbool.h>
#include "input.h"
#include "level.h"

/* Ada: running, gravity, jumping, and the small tricks that make jumping feel fair. */

#define GRAVITY 1800.0f     /* px/s^2, pulling down */
#define RUN_SPEED 220.0f    /* px/s, top running speed */
#define RUN_ACCEL 2000.0f   /* px/s^2, speeding up while a direction is held */
#define STOP_DECEL 2400.0f  /* px/s^2, slowing down when nothing is held */
#define JUMP_SPEED 620.0f   /* px/s, upward speed at take-off */
#define MAX_FALL 900.0f     /* px/s, never fall faster than this */
#define COYOTE_STEPS 6      /* can still jump for 6 steps (0.1 s) after leaving a ledge */
#define BUFFER_STEPS 6      /* a jump pressed up to 6 steps before landing still counts */
#define JUMP_CUT 0.5f       /* letting go of jump early halves the upward speed */

typedef struct {
    float x;
    float y;
    int w;
    int h;
    float vx;
    float vy;
    bool on_ground;
    int coyote;             /* steps of coyote time left */
    int buffer;             /* steps a jump press is remembered for */
    int facing;             /* 1 right, -1 left: the way she last ran */
} Player;

void player_init(Player *player, float x, float y);
/* Ada standing on tile (tx, ty): centred across it, feet on its bottom edge. */
void player_spawn(Player *player, int tx, int ty);
float approach(float v, float target, float max_delta);
void player_update(Player *player, const Input *input,
                   const Level *level, float dt);

#endif
```

```c
#include "collide.h"
#include "player.h"

void player_init(Player *player, float x, float y) {
    player->x = x;
    player->y = y;
    player->w = 20;
    player->h = 28;
    player->vx = 0.0f;
    player->vy = 0.0f;
    player->on_ground = false;
    player->coyote = 0;
    player->buffer = 0;
    player->facing = 1;
}

void player_spawn(Player *player, int tx, int ty) {
    player_init(player, 0.0f, 0.0f);
    player->x = tx * TILE + (TILE - player->w) / 2.0f;
    player->y = (ty + 1) * TILE - player->h;
}

/* Move v towards target by at most max_delta, without overshooting. */
float approach(float v, float target, float max_delta) {
    if (v < target) {
        float next = v + max_delta;
        return next < target ? next : target;
    }
    float next = v - max_delta;
    return next > target ? next : target;
}

void player_update(Player *player, const Input *input,
                   const Level *level, float dt) {
    /* 1. Running */
    int direction = (input_is_held(input, ACT_RIGHT) ? 1 : 0)
                  - (input_is_held(input, ACT_LEFT) ? 1 : 0);
    float accel = direction != 0 ? RUN_ACCEL : STOP_DECEL;
    player->vx = approach(player->vx, direction * RUN_SPEED, accel * dt);
    if (direction != 0) player->facing = direction;

    /* 2. Jumping: remember the press for a few steps, allow it a few steps after the ledge */
    if (input_was_pressed(input, ACT_JUMP)) {
        player->buffer = BUFFER_STEPS;
    }
    if (player->buffer > 0 && player->coyote > 0) {
        player->vy = -JUMP_SPEED;
        player->buffer = 0;
        player->coyote = 0;
    }
    if (input_was_released(input, ACT_JUMP) && player->vy < 0.0f) {
        player->vy *= JUMP_CUT;                   /* a short tap, a short hop */
    }

    /* 3. Gravity, then move: x first, then y */
    player->vy += GRAVITY * dt;
    if (player->vy > MAX_FALL) player->vy = MAX_FALL;
    player->on_ground = false;                    /* move_y sets it again if she lands */
    Box body = {player->x, player->y, player->w, player->h};
    body_move_x(&body, &player->vx, level, player->vx * dt);
    body_move_y(&body, &player->vy, &player->on_ground, level, player->vy * dt);
    player->x = body.x;
    player->y = body.y;

    /* 4. Count the timers down */
    player->coyote = player->on_ground ? COYOTE_STEPS
                       : (player->coyote > 0 ? player->coyote - 1 : 0);
    player->buffer = player->buffer > 0 ? player->buffer - 1 : 0;
}
```

Look at the order: the jump check uses `coyote` from the **end of the last step**, and the counters are counted down **after** the move, from this step's `on_ground`. Move the countdown before the check and walking off a ledge loses a step of grace.

![Coyote time: a jump pressed 1 to 6 steps after the last step on the ledge still works; from step 7 she falls](../../images/gd-coyote.svg)

## Step 2: feel it
<!-- bite: 5c225abc-625b-4864-ac38-97cc9e6d7b8c -->

`main.c` needs no change. Play:

1. Run off the end of the first rooftop and press jump just after leaving it: she still jumps.
2. Press jump just before landing: she jumps the moment she lands.
3. Tap jump: a short hop. Hold it: a full jump.

![Holding jump peaks at 101.7 px; releasing after 5 steps peaks at 57.6 px](../../images/gd-jump-cut.svg)

**Done when** all three work. Then try `COYOTE_STEPS` at 20 to feel what "too much grace" looks like (she visibly runs on air for a third of a second), and put it back to 6.

## Step 3: test it
<!-- bite: 81705160-ca49-4b85-9f34-4daab0405201 -->

Replace `test_player.c`. There is still no fake-input type to invent: the test builds a real `Input` with `input_init` and sets its fields directly, because `player_update` only ever asks the struct questions. It settles Ada on fixture floors and sets up each case directly:

```c
#include <math.h>
#include <stdio.h>
#include "loop.h"
#include "player.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static Level flat;      /* three rows; the bottom row is the floor */
static Level ledge;     /* two floor tiles, then a drop */

/* An Input built by hand: the real struct, no window anywhere. */
static Input fake_input(bool held_right, bool jump_pressed, bool jump_released) {
    Input in;
    input_init(&in);
    in.held[ACT_RIGHT] = held_right;
    if (jump_pressed) input_press(&in, ACT_JUMP);
    if (jump_released) input_release(&in, ACT_JUMP);
    return in;
}

static void settle(Player *ada, const Level *level) {
    /* One quiet step on the ground, so on_ground and coyote are set. */
    Input none = fake_input(false, false, false);
    player_update(ada, &none, level, (float)LOOP_DT);
}

static float jump_height(int release_after) {     /* release_after < 0: never let go */
    Player ada;
    player_spawn(&ada, 1, 1);
    settle(&ada, &flat);
    float top = ada.y;
    Input jump = fake_input(false, true, false);
    player_update(&ada, &jump, &flat, (float)LOOP_DT);
    if (ada.y < top) top = ada.y;
    for (int step = 2; step < 80; step++) {
        Input in = fake_input(false, false, release_after == step - 1);
        player_update(&ada, &in, &flat, (float)LOOP_DT);
        if (ada.y < top) top = ada.y;
        if (ada.on_ground) break;
    }
    return 36.0f - top;         /* she took off with her top at y = 36 */
}

int main(void) {
    expect(level_parse(&flat, ".....\n.....\n#####"), "fixture floor parses");
    expect(level_parse(&ledge, ".....\n.....\n##..."), "fixture ledge parses");

    /* The run-up: 33.3 px/s after step 1, full speed on step 7. */
    Player ada;
    player_spawn(&ada, 0, 1);
    settle(&ada, &flat);
    Input right = fake_input(true, false, false);
    player_update(&ada, &right, &flat, (float)LOOP_DT);
    expect(fabsf(ada.vx - 2000.0f / 60.0f) < 0.01f, "33.3 px/s after step 1");
    for (int i = 0; i < 6; i++) player_update(&ada, &right, &flat, (float)LOOP_DT);
    expect(fabsf(ada.vx - 220.0f) < 0.01f, "full speed on step 7");

    expect(fabsf(jump_height(-1) - 101.7f) < 0.1f, "held jump peaks at 101.7 px");
    printf("held jump: %.1f px, tapped jump: %.1f px\n",
           jump_height(-1), jump_height(5));
    expect(fabsf(jump_height(5) - 57.6f) < 0.1f, "tapped jump peaks at 57.6 px");

    /* Coyote time: pressed on the first airborne step's next step, still jumps. */
    player_spawn(&ada, 1, 1);                      /* on the two-tile ledge, feet at 64 */
    settle(&ada, &ledge);
    right = fake_input(true, false, false);
    for (int i = 0; i < 60 && ada.on_ground; i++) {
        player_update(&ada, &right, &ledge, (float)LOOP_DT);
    }
    Input press = fake_input(true, true, false);
    player_update(&ada, &press, &ledge, (float)LOOP_DT);
    expect(ada.vy < 0.0f, "jump inside the coyote window");

    /* ...and 6 steps later the grace has run out. */
    player_spawn(&ada, 1, 1);
    settle(&ada, &ledge);
    right = fake_input(true, false, false);
    for (int i = 0; i < 60 && ada.on_ground; i++) {
        player_update(&ada, &right, &ledge, (float)LOOP_DT);
    }
    for (int i = 0; i < 6; i++) player_update(&ada, &right, &ledge, (float)LOOP_DT);
    press = fake_input(true, true, false);
    player_update(&ada, &press, &ledge, (float)LOOP_DT);
    expect(ada.vy >= 0.0f, "no jump after the coyote window");

    /* A press a few steps before landing jumps the moment she lands. */
    player_spawn(&ada, 2, 1);
    ada.y = 10.0f;                                 /* in the air above the floor */
    int pressed = 0, landed = 0;
    for (int i = 0; i < 60; i++) {
        int now = (pressed == 0 && ada.y > 30.0f);
        Input in = fake_input(false, now != 0, false);
        if (now) pressed = 1;
        player_update(&ada, &in, &flat, (float)LOOP_DT);
        if (ada.on_ground) { landed = 1; break; }
    }
    expect(landed, "she lands");
    Input none = fake_input(false, false, false);
    player_update(&ada, &none, &flat, (float)LOOP_DT);   /* the buffered press fires now */
    expect(ada.vy < 0.0f, "buffered press jumps on landing");

    if (failures == 0) printf("all player tests passed\n");
    return failures != 0;
}
```

Compile and run it (the same command as [[game-development/libraries/raylib/09-collisions-2|lesson 09]]):

```bash
gcc -Wall -Wextra -std=c99 test_player.c player.c input.c level.c collide.c -o test_player $(pkg-config --cflags --libs raylib) -lm
./test_player
```

**Done when** it prints `held jump: 101.7 px, tapped jump: 57.6 px` and `all player tests passed`: the run-up, 101.7 px held against 57.6 px tapped, coyote time inside and outside its window, and a buffered press jumping on the step after landing.

## Your project so far
<!-- bite: 83a8f0c8-c34c-460f-8494-17feb92fa16b -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── Makefile          ← builds main.c and every module
├── main.c            ← the frame loop: poll, fixed steps, draw the level, ada, puff-puff
├── player.h, player.c  ← run, jump, gravity, tiles, coyote time, buffer, cut, facing
├── collide.h, collide.c
├── loop.h, loop.c
├── input.h, input.c
├── level.h, level.c
├── version.c
└── test_loop.c, test_input.c, test_player.c, test_level.c, test_collide.c
```

## Common pitfalls
<!-- bite: 59540b70-75ab-4e4e-a037-08a683621b86 -->

1. **Counting `coyote` down before the jump check.** Then walking off a ledge loses a step of grace, and standing still can block a jump on the landing step. The counters move after the physics, always.
2. **Not zeroing both counters on a jump.** A second press inside the window — or the same buffered press on the next step — jumps again in mid-air.
3. **Cutting while falling.** The `player->vy < 0.0f` check is load-bearing: releasing jump on the way down must not slow the fall.
4. **Building a fake Input type for the test.** `Input` already *is* the fake: `input_init` then set `held`/`pressed`/`released` fields (or call `input_press`). The real poll from raylib fills the same struct in the game.

## Check your understanding
<!-- bite: 242d49e1-5eb8-419d-ae3f-f7f6e2b55347 -->

1. <!-- q: exact id="1c21c1f5" answer="150" -->
   `COYOTE_STEPS` is changed to 9, with steps of 1/60 s. How many milliseconds of coyote time is that?

   <details><summary>Answer</summary>

   **Formula:** steps $\times 1000 \div 60$ ms. **What we know:** 9 steps at 60 steps per second. $9 \times 1000 / 60 = \mathbf{150\ ms}$.

   </details>

2. <!-- q: exact id="74b771cb" answer="-250" accept="-250.0" -->
   `JUMP_CUT` is 0.5. Ada is rising at $v_y = -500$ when the player releases jump. What is $v_y$ straight after the cut (before gravity)?

   <details><summary>Answer</summary>

   **Formula:** $v_y \times \text{JUMP\_CUT}$. $-500 \times 0.5 = \mathbf{-250}$ px/s.

   </details>

3. <!-- q: mcq id="f9a20f07" -->
   With these rules, which of these makes Ada jump?

   - [x] jump pressed 3 steps after walking off a ledge
   - [ ] jump pressed 10 steps after walking off a ledge
   - [ ] jump held down since before she landed, never pressed again
   - [ ] jump released while she's falling

   <details><summary>Answer</summary>

   Only the first: 3 steps is inside the 6-step coyote window. Holding the key isn't a new press ([[game-development/libraries/raylib/05-input-and-actions|lesson 05]]), releasing doesn't jump, and 10 steps is past the grace.

   </details>

## Before moving on
<!-- bite: 25dd4624-58c0-421a-98ca-d33d3a5865be -->

You're done when the three rules work in play, the tests pass, and you can say why the counters are updated after the move.

**Next:** [[game-development/libraries/raylib/11-the-camera|The Camera]]. Ada plays well, but half the level — including the flag — is off screen to the right. Time for a camera that follows her.

## About this lesson
<!-- bite: 75ac605b-fd00-4b51-9bd4-28fd434ce43b -->

- **Not run yet:** the game hasn't been run by you, so the three rules are what the tests should show, not what you felt. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/10-jumping-that-feels-good/index|Canvas and Three.js 09]] with the same timers and numbers. Read [[game-development/10-game-feel|the core lesson]] alongside it.
- **Written:** 2026-12-12.
