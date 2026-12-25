---
id: 1ae5ca46-7718-4f1a-8fa4-cf567337411b
---

# Running and Gravity

**Velocity is speed with a direction, and gravity is velocity that grows every step; position is updated from velocity, never the other way round.**

## Before you start
<!-- bite: ac794bce-b91d-4258-847e-ad7658e1726c -->

You have [[game-development/libraries/raylib/05-input-and-actions|Input and Actions]]: Ada's box moves left and right by actions, in fixed 1/60 s steps. Read [[game-development/06-movement-and-gravity|Movement and Gravity]], which works the run-up and the jump arc through by hand — including why the game's jump peaks at 101.7 px, not the formula's 106.8.

After this lesson you will be able to:

- keep Ada's state in a `Player` struct: position, velocity, size, on the ground;
- speed her up and slow her down with `approach`, without overshooting;
- jump and fall with gravity, landing on a flat floor, once per press.

## What velocity and gravity are
<!-- bite: 3fffe8c5-20c5-4912-bf8f-ffdb5efe9c88 -->

How does Ada speed up, jump and fall? Ada currently slides at full speed and stops dead, and she cannot leave the ground. Now we give her a `Player` with real numbers: acceleration up to run speed, a jump, falling capped at a top speed, and landing on the flat rooftop strip. The tile map replaces that strip in [[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]].

## Terms used in this lesson
<!-- bite: 000a18d5-fc2d-4fd1-aaa3-1e09e968dcf0 -->

1. **Velocity**: Velocity (`vx`, `vy`) is how fast the position changes, in pixels per second, with a sign for direction. Negative $v_y$ means moving up, because $y$ grows downwards.
2. **Gravity**: Gravity is acceleration downwards: every step adds $g \times dt$ to $v_y$. It changes velocity; velocity changes position.
3. **On ground**: `on_ground` is true while Ada stands on a surface. Jumping is allowed only from it, which is what stops every mid-air press becoming another jump.

## Where we stopped
<!-- bite: b5b08fe4-8a19-45e4-ba35-57b1ccfc1806 -->

`main.c` moves a box by held actions at a fixed speed, clamped to the window. There is no vertical movement and no memory of speed.

## Step 1: the module
<!-- bite: ec47a6f9-637f-4c3d-b849-184c53ee2686 -->

Make `player.h`:

```c
#ifndef PLAYER_H
#define PLAYER_H

#include <stdbool.h>
#include "input.h"

/* Ada: running and jumping, with a flat floor for now (tiles come in lesson 08). */

#define GRAVITY 1800.0f     /* px/s^2, pulling down */
#define RUN_SPEED 220.0f    /* px/s, top running speed */
#define RUN_ACCEL 2000.0f   /* px/s^2, speeding up while a direction is held */
#define STOP_DECEL 2400.0f  /* px/s^2, slowing down when nothing is held */
#define JUMP_SPEED 620.0f   /* px/s, upward speed at take-off */
#define MAX_FALL 900.0f     /* px/s, never fall faster than this */
#define FLOOR_Y 288.0f      /* the top of the rooftop strip */

typedef struct {
    float x;
    float y;
    int w;
    int h;
    float vx;
    float vy;
    bool on_ground;
} Player;

void player_init(Player *player, float x, float y);
float approach(float v, float target, float max_delta);
void player_update(Player *player, const Input *input, float dt);

#endif
```

## Step 1: the implementation (`player.c`)
<!-- bite: eab941dc-b4d2-425b-bfe3-d021d1892e43 -->

`player.c` is the physics: steer the velocity toward the target, jump once from the ground, then move.

```c
#include "player.h"

void player_init(Player *player, float x, float y) {
    player->x = x;
    player->y = y;
    player->w = 20;
    player->h = 28;
    player->vx = 0.0f;
    player->vy = 0.0f;
    player->on_ground = false;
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

void player_update(Player *player, const Input *input, float dt) {
    int direction = (input_is_held(input, ACT_RIGHT) ? 1 : 0)
                  - (input_is_held(input, ACT_LEFT) ? 1 : 0);
    float accel = direction != 0 ? RUN_ACCEL : STOP_DECEL;
    player->vx = approach(player->vx, direction * RUN_SPEED, accel * dt);

    if (player->on_ground && input_was_pressed(input, ACT_JUMP)) {
        player->vy = -JUMP_SPEED;
        player->on_ground = false;
    }

    player->vy += GRAVITY * dt;                 /* velocity first... */
    if (player->vy > MAX_FALL) player->vy = MAX_FALL;
    player->x += player->vx * dt;               /* ...then position */
    player->y += player->vy * dt;

    if (player->y + player->h >= FLOOR_Y) {     /* the floor */
        player->y = FLOOR_Y - player->h;
        player->vy = 0.0f;
        player->on_ground = true;
    }
}
```

Every number at the top is something you tune by playing. Try `GRAVITY 1200.0f` later and feel how floaty it gets — lower gravity, longer hang time, same jump speed.

## Step 2: use it
<!-- bite: 11d8c20c-4ec9-4e48-b6f0-dbd7702b7cc6 -->

In `main.c`, add `#include "player.h"` (and `<math.h>` is already there from [[game-development/libraries/raylib/04-the-game-loop-2|lesson 04]]), declare the player next to the input, and replace the old `update`:

```c
static Player ada;
static Input input;

static void update(float dt) {
    player_update(&ada, &input, dt);
    input_end_step(&input);
}
```

```c
    player_init(&ada, 100.0f, 260.0f);
    input_init(&input);
```

and draw her from the player:

```c
        DrawRectangle((int)lroundf(ada.x), (int)lroundf(ada.y), ada.w, ada.h, ADA);
```

(delete the `ada_x` variable, the old move lines, the window clamp and the `printf("jump!")` from [[game-development/libraries/raylib/05-input-and-actions|lesson 05]] — the floor in `player.c` owns her $y$ now, and horizontal clamping to the level arrives with the tiles). The Makefile recipe gains `player.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c -o rooftop-runner $(LIBS)
```

![The jump arc step by step: the formula says 106.8 px, the game reaches 101.7 px at step 20](../../images/gd-jump-arc.svg)

**Done when** Ada takes a few steps to reach full speed, slides briefly to a stop when you let go, and jumps about three of her own heights — 101.7 px at the peak — once per Space press, landing back on the strip.

## Step 3: test it
<!-- bite: c47bde21-cfe8-4af2-8e52-50723e8396ef -->

Make `test_player.c`. Note there is no fake input this time: `player_update` asks an `Input` struct the same three questions, and a test can simply build one and press its actions directly — the payoff for keeping the rules separate from raylib:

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

int main(void) {
    /* The run-up: 33.3 px/s after step 1, full speed on step 7. */
    Player ada;
    player_init(&ada, 0.0f, 260.0f);
    Input right;
    input_init(&right);
    input_press(&right, ACT_RIGHT);
    player_update(&ada, &right, (float)LOOP_DT);
    expect(fabsf(ada.vx - 2000.0f / 60.0f) < 0.01f, "33.3 px/s after step 1");
    for (int i = 0; i < 6; i++) player_update(&ada, &right, (float)LOOP_DT);
    expect(fabsf(ada.vx - 220.0f) < 0.01f, "full speed on step 7");

    /* The jump: she peaks 101.7 px above where she stood, then lands. */
    player_init(&ada, 0.0f, 260.0f);
    ada.on_ground = true;
    Input jump;
    input_init(&jump);
    input_press(&jump, ACT_JUMP);
    player_update(&ada, &jump, (float)LOOP_DT);
    float top = ada.y;
    Input none;
    input_init(&none);
    for (int i = 0; i < 60; i++) {
        player_update(&ada, &none, (float)LOOP_DT);
        if (ada.y < top) top = ada.y;
    }
    printf("jump height: %.1f px\n", 260.0f - top);
    expect(fabsf((260.0f - top) - 101.67f) < 0.1f, "jump peaks at 101.7 px");
    expect(ada.on_ground, "landed back on the floor");

    /* Pressing jump again mid-air does not jump again. */
    player_init(&ada, 0.0f, 260.0f);
    ada.on_ground = true;
    input_init(&jump);
    input_press(&jump, ACT_JUMP);
    player_update(&ada, &jump, (float)LOOP_DT);
    float airborne_vy = ada.vy;
    input_init(&jump);
    input_press(&jump, ACT_JUMP);                   /* pressed again mid-air */
    player_update(&ada, &jump, (float)LOOP_DT);
    expect(ada.vy < airborne_vy + 100.0f, "gravity only, no second jump");
    expect(fabsf(ada.vy - (-620.0f + 2.0f * 1800.0f / 60.0f)) < 0.1f,
           "no fresh -620 px/s mid-air");

    if (failures == 0) printf("all player tests passed\n");
    return failures != 0;
}
```

Compile and run it in the project folder (it links `player.c` and `input.c`, so raylib's flags come along even though no window opens):

```bash
gcc -Wall -Wextra -std=c99 test_player.c player.c input.c -o test_player $(pkg-config --cflags --libs raylib) -lm
./test_player
```

**Done when** it prints `jump height: 101.7 px` and `all player tests passed`: the run-up (33.3 px/s on step 1, 220 on step 7), the 101.7 px jump, and one take-off per press.

## Your project so far
<!-- bite: fcba9545-1343-4d7d-a277-b28f624b01b6 -->

```text
rooftop-runner/
├── version.c     ← prints raylib's version: the install works (lesson 01)
├── Makefile      ← builds main.c, loop.c, input.c and player.c
├── main.c        ← the frame loop: poll, fixed steps, draw ada
├── loop.h, loop.c
├── input.h, input.c
├── player.h      ← Ada's numbers: gravity, run speed, jump speed, the floor
├── player.c      ← run, jump, gravity, a flat floor at y = 288
├── test_loop.c, test_input.c
└── test_player.c
```

Ada runs, stops and jumps on a flat line. A flat line is not a level — next lesson draws the real one.

## Common pitfalls
<!-- bite: bb3856fd-e454-4aa3-a35b-73778697fd65 -->

1. **Position before velocity.** `y += vy * dt` *before* `vy += GRAVITY * dt` uses last step's velocity, so gravity acts one step late and the jump peak changes. Velocity first, then position, always — the order is the physics.
2. **Jumping without the `on_ground` check.** `was_pressed` alone lets every mid-air press reset $v_y$ to $-620$, and holding jump becomes flying. The press only jumps from the ground.
3. **`approach` overshooting.** `vx += accel * dt` without the clamp sails past the target and oscillates around it. `approach` stops exactly on its target, which is also why full speed arrives on step 7 instead of step 8.
4. **Forgetting to zero $v_y$ on landing.** Leaving the falling velocity in place means the first step off a ledge starts from the old fall speed. The floor sets `vy = 0` when it sets `on_ground`.

![The run-up: holding right, vx climbs by 33.3 px/s a step and reaches the 220 px/s cap on step 7](../../images/gd-run-speed.svg)

## Check your understanding
<!-- bite: 0cda60a8-84a5-4e41-9bb3-870abeb427c9 -->

1. <!-- q: exact id="52abbc49" answer="33.3" sigfigs="3" -->
   Ada holds right from rest. `RUN_ACCEL` is 2000 px/s² and the step is 1/60 s. At what speed is she moving after one step?

   <details><summary>Answer</summary>

   **Formula:** $\Delta v = a \times dt$. **What we know:** $a = 2000$ px/s², $dt = 1/60$ s. $\Delta v = 2000/60 \approx 33.3$ px/s — the first step of the run-up test.

   </details>

2. <!-- q: exact id="1cc59b7d" answer="101.7" sigfigs="4" -->
   Ada jumps from $y = 260$ and the test measures her highest point. If the peak jump height is 101.7 px, at what $y$ does she peak?

   <details><summary>Answer</summary>

   $260 - 101.7 = 158.3$. (The formula $v^2 / 2g$ promises $620^2 / 3600 \approx 106.8$ px; the stepped game reaches 101.7 because gravity is already acting during the first step.)

   </details>

3. <!-- q: open id="222d77cd" -->
   The player presses jump again in mid-air. Trace what `player_update` does with that press, and why she does not climb.

   <details><summary>Answer</summary>

   Model answer: `player_update` checks `on_ground && was_pressed` before jumping. Mid-air, `on_ground` is false, so the press is ignored for jumping; the step still adds gravity to $v_y$, which is already pointing up or has turned down. Only the landing floor check sets `on_ground` again, so the next press from the ground jumps normally — and the press itself is cleared by `input_end_step` at the end of the step either way.

   </details>

## Before moving on
<!-- bite: 5b4d24d9-3704-44bb-a383-055cb180411f -->

You're done when `./test_player` prints `jump height: 101.7 px` and `all player tests passed`, the game jumps once per press, and you can say why the peak is 101.7 px and not 106.8.

**Next:** [[game-development/libraries/raylib/07-the-level-as-a-grid|The Level as a Grid]]. A flat line is not a level. Next, the rooftops of level 1, as a text file.

## About this lesson
<!-- bite: 7f362676-1d89-424a-b091-1cb6a8b34b02 -->

- **Not run yet:** the game hasn't been run by you, so the jump feel is what the test program should print, not what you felt. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/06-running-and-gravity/index|Canvas and Three.js 05]] with the same numbers. Read [[game-development/06-movement-and-gravity|the core lesson]] alongside it.
- **Written:** 2026-12-12.
