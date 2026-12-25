---
id: 793144ad-6ce4-4e36-a058-47a1134b0dcf
---

# Collisions 2: Pushing Out of the Tiles

**Move, check, push back: move along one axis, and if the box ends up inside a solid tile, put it flush against that tile's edge and stop.**

## Before you start
<!-- bite: a3cf4d7c-8961-475f-8de7-2ff3c0e3cab2 -->

You have [[game-development/libraries/raylib/08-collisions-1|Collisions 1]]: `box_overlaps` knows when boxes touch, and puff-puff vanish on contact. Read [[game-development/09-collision-response|Collision Response]], which works the wall push ($x = 140$) and the landing ($y = 36$) through by hand and explains why x and y move separately.

After this lesson you will be able to:

- move a body through the tile map with `body_move_x` and `body_move_y`;
- set `on_ground` from a landing and use it for jumping;
- start Ada on her `P` tile and send her back there when she falls off the roofs.

## What move, check, push back is
<!-- bite: 32aaaea8-3b45-44be-adaf-5beedf651a43 -->

How does Ada stand on a rooftop instead of falling through it? That one method, applied to x and then to y, is how Ada stands on rooftops, stops at walls and bonks her head — and it replaces [[game-development/libraries/raylib/06-running-and-gravity|lesson 06]]'s flat floor entirely. The rooftops stop being decoration in this lesson.

## Terms used in this lesson
<!-- bite: 8dcf9a76-c317-421f-aa85-ca6f2a0d2a76 -->

1. **Body**: A body is a box that moves: a `Box` plus velocity (`vx`, `vy`) and an `on_ground` flag. Ada is a body; goats will be bodies in [[game-development/libraries/raylib/13-goats-1|lesson 13]]. In C the two move functions are handed the body's fields directly — a `Box` to move, and pointers to its velocity and ground flag to zero or set — because C has no duck typing: `Player` and `Goat` share the physics by both passing the same fields in.
2. **Leading edge**: A body's leading edge on an axis is the side in the direction of travel — the right edge when moving right, the bottom edge when falling. It is the only edge that can newly enter a tile.
3. **Flush**: Flush means pushed back until the box exactly touches the tile's edge — right edge against the wall's left edge — neither inside it nor a pixel away.

## Where we stopped
<!-- bite: 40a26a5b-133e-42c6-b028-c170118a4ef6 -->

Ada runs and jumps on a flat line at $y = 288$ and sinks into the drawn rooftops. Puff-puff are collected by touch.

## Step 1: the module
<!-- bite: 5d1270bc-f3ca-45d7-993e-b87197869a01 -->

Replace `collide.h` and `collide.c` with the versions that also move bodies (the overlap half is unchanged, so the [[game-development/libraries/raylib/08-collisions-1|lesson 08]] tests still pass):

```c
#ifndef COLLIDE_H
#define COLLIDE_H

#include <stdbool.h>
#include "level.h"

/* Boxes, and moving a box through the tile map without passing into solid tiles. */

typedef struct {
    float x;                    /* top-left corner */
    float y;
    int w;
    int h;
} Box;

/* Two boxes overlap when they overlap on x AND on y. */
bool box_overlaps(Box a, Box b);

/* How far they overlap on each axis (0 when they don't touch on that axis). */
void box_overlap_amount(Box a, Box b, float *dx, float *dy);

/* Move along x only. If the box ends up inside a solid tile, push it back
   to the tile's edge, zero *vx and return true. */
bool body_move_x(Box *body, float *vx, const Level *level, float dx);

/* Move along y only. Landing on a tile sets *on_ground. */
bool body_move_y(Box *body, float *vy, bool *on_ground,
                 const Level *level, float dy);

#endif
```

```c
#include <math.h>
#include "collide.h"

/* So a box that exactly touches a tile edge isn't counted as inside it. */
#define EPS 0.001f

bool box_overlaps(Box a, Box b) {
    return a.x < b.x + b.w && b.x < a.x + a.w
        && a.y < b.y + b.h && b.y < a.y + a.h;
}

void box_overlap_amount(Box a, Box b, float *dx, float *dy) {
    float ox = fminf(a.x + a.w, b.x + b.w) - fmaxf(a.x, b.x);
    float oy = fminf(a.y + a.h, b.y + b.h) - fmaxf(a.y, b.y);
    *dx = ox > 0.0f ? ox : 0.0f;
    *dy = oy > 0.0f ? oy : 0.0f;
}

bool body_move_x(Box *body, float *vx, const Level *level, float dx) {
    body->x += dx;
    int top = level_to_tile(body->y);
    int bottom = level_to_tile(body->y + body->h - EPS);
    if (dx > 0.0f) {
        int tx = level_to_tile(body->x + body->w - EPS);
        for (int ty = top; ty <= bottom; ty++) {
            if (level_is_solid(level, tx, ty)) {
                body->x = tx * TILE - body->w;      /* flush against the tile */
                *vx = 0.0f;
                return true;
            }
        }
    } else if (dx < 0.0f) {
        int tx = level_to_tile(body->x);
        for (int ty = top; ty <= bottom; ty++) {
            if (level_is_solid(level, tx, ty)) {
                body->x = (tx + 1) * TILE;
                *vx = 0.0f;
                return true;
            }
        }
    }
    return false;
}

bool body_move_y(Box *body, float *vy, bool *on_ground,
                 const Level *level, float dy) {
    body->y += dy;
    int left = level_to_tile(body->x);
    int right = level_to_tile(body->x + body->w - EPS);
    if (dy > 0.0f) {
        int ty = level_to_tile(body->y + body->h - EPS);
        for (int tx = left; tx <= right; tx++) {
            if (level_is_solid(level, tx, ty)) {
                body->y = ty * TILE - body->h;
                *vy = 0.0f;
                *on_ground = true;
                return true;
            }
        }
    } else if (dy < 0.0f) {
        int ty = level_to_tile(body->y);
        for (int tx = left; tx <= right; tx++) {
            if (level_is_solid(level, tx, ty)) {
                body->y = (ty + 1) * TILE;
                *vy = 0.0f;
                return true;
            }
        }
    }
    return false;
}
```

Three things to notice:

- **`EPS` on the right and bottom edges.** An edge at exactly $x = 160$ is the first pixel of tile column 5. Subtracting 0.001 before `level_to_tile` means a box flush against a wall is counted in the tile it touches, not the one beyond — without it she would stick to every wall she touches.
- **Only the leading edge's tiles are checked.** Moving right, only the column the right edge entered can newly contain her, and only the rows her body spans. At Ada's speeds nothing tunnels: a full-speed fall moves $900 \times dt = 15$ px per step, less than half a tile.
- **The push-back is exact arithmetic.** Inside column 5 moving right, she goes to $x = 5 \times 32 - 20 = 140$: flush, `vx` zeroed, done.

![Moving right into a wall: the box moves 3.67 px to a right edge of 161.67, inside column 5, and is pushed back to x = 140](../../images/gd-resolve-x.svg)

![One axis at a time: moving x first never finds the floor beside her, so she slides along it and lands cleanly](../../images/gd-why-axis.svg)

## Step 2: Ada uses the tiles
<!-- bite: 4321ae7a-22dc-4bec-af1b-f879c1976960 -->

In `player.h`, delete `FLOOR_Y` and the flat-floor comment, add `#include "level.h"`, a spawn function, and give `player_update` the level. In `player.c`, add the spawn, and replace the flat-floor ending with the two moves. The whole two files, as they now stand:

```c
#ifndef PLAYER_H
#define PLAYER_H

#include <stdbool.h>
#include "input.h"
#include "level.h"

/* Ada: running and jumping through the tile map. */

#define GRAVITY 1800.0f     /* px/s^2, pulling down */
#define RUN_SPEED 220.0f    /* px/s, top running speed */
#define RUN_ACCEL 2000.0f   /* px/s^2, speeding up while a direction is held */
#define STOP_DECEL 2400.0f  /* px/s^2, slowing down when nothing is held */
#define JUMP_SPEED 620.0f   /* px/s, upward speed at take-off */
#define MAX_FALL 900.0f     /* px/s, never fall faster than this */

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
    player->on_ground = false;                  /* move_y sets it again if she lands */
    Box body = {player->x, player->y, player->w, player->h};
    body_move_x(&body, &player->vx, level, player->vx * dt);
    body_move_y(&body, &player->vy, &player->on_ground, level, player->vy * dt);
    player->x = body.x;
    player->y = body.y;
}
```

The pattern to notice: `player_update` copies Ada into a plain `Box`, moves the box, and writes the position back. The velocity and ground flag travel as pointers, because those are the fields the push-back zeroes or sets. Nothing here mentions raylib, so the tests still need no window.

In `main.c`, three changes. The level moves to file scope, so `update` can reach it (alongside `ada` and `input`):

```c
static Level level;
static int start_tx, start_ty;
```

Ada starts on her `P` tile instead of the hand-picked spot, found once after the level loads:

```c
    if (level_find_tiles(&level, 'P', &start_tx, &start_ty, 1) != 1) return 1;
```

```c
    player_spawn(&ada, start_tx, start_ty);
```

(tile (1, 7) — her `P` — gives $(1 \times 32 + 6,\ 8 \times 32 - 28) = (38, 228)$; [[game-development/07-tile-maps|Tile Maps]] works this out.) `update` passes the level in, and sends her back to the start when she falls off the world:

```c
    player_update(&ada, &input, &level, dt);
```

```c
    if (ada.y > level.height * TILE) {          /* fell off the roofs */
        player_spawn(&ada, start_tx, start_ty);
    }
```

**Done when** Ada stands on the first rooftop at (38, 228) instead of sinking into it, cannot walk through the platform at columns 5–8 (but can jump onto it), and falling into the gap at columns 8–9 puts her back at the start.

## Step 3: test it
<!-- bite: 5766bd27-a72d-432e-baa4-17cdb5c4a4ac -->

Replace `test_collide.c` with the fuller version (it keeps [[game-development/libraries/raylib/08-collisions-1|lesson 08]]'s overlap tests and adds the movement ones, against a tiny level of its own), and replace `test_player.c` for the new signature — the same three tests as [[game-development/libraries/raylib/06-running-and-gravity|lesson 06]], now against a three-row fixture level whose bottom row is the floor:

```c
#include <math.h>
#include <stdio.h>
#include "collide.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

int main(void) {
    Box a = {40.0f, 40.0f, 60, 50};
    float dx, dy;

    box_overlap_amount(a, (Box){80.0f, 70.0f, 60, 50}, &dx, &dy);
    expect(box_overlaps(a, (Box){80.0f, 70.0f, 60, 50}), "the overlapping pair overlaps");
    expect(fabsf(dx - 20.0f) < 0.001f && fabsf(dy - 20.0f) < 0.001f,
           "overlapping by 20 by 20");

    box_overlap_amount(a, (Box){100.0f, 60.0f, 60, 50}, &dx, &dy);
    expect(!box_overlaps(a, (Box){100.0f, 60.0f, 60, 50}), "touching edges only");
    expect(fabsf(dx) < 0.001f && fabsf(dy - 30.0f) < 0.001f,
           "touching pair overlaps 0 by 30");

    box_overlap_amount(a, (Box){70.0f, 110.0f, 60, 40}, &dx, &dy);
    expect(!box_overlaps(a, (Box){70.0f, 110.0f, 60, 40}), "overlap on x, not on y");
    expect(fabsf(dx - 30.0f) < 0.001f && fabsf(dy) < 0.001f,
           "x-only pair overlaps 30 by 0");

    /* Ada jumping into a puff-puff, and Ada standing exactly on a roof. */
    Box ada = {60.0f, 190.0f, 20, 28};
    Box puff = {72.0f, 200.0f, 16, 16};
    box_overlap_amount(ada, puff, &dx, &dy);
    expect(box_overlaps(ada, puff), "Ada overlaps the puff-puff");
    expect(fabsf(dx - 8.0f) < 0.001f, "8 px of x overlap with the puff-puff");

    Box standing = {0.0f, 228.0f, 20, 28};      /* feet at 256 */
    Box roof = {0.0f, 256.0f, 32, 32};          /* top at 256 */
    expect(!box_overlaps(standing, roof), "standing on a roof only touches it");

    /* Moving a body through a tiny level with a wall in column 5. */
    Level wall;
    expect(level_parse(&wall, ".....#....\n.....#....\n##########"), "wall fixture parses");
    float vx = 220.0f, vy = 0.0f;
    bool on_ground = false;

    Box b = {138.0f, 36.0f, 20, 28};
    expect(body_move_x(&b, &vx, &wall, 220.0f / 60.0f), "moving right hits the wall");
    expect(fabsf(b.x - 140.0f) < 0.001f, "pushed flush to x = 140");
    expect(vx == 0.0f, "vx zeroed by the wall");

    vy = 900.0f;
    Box falling = {40.0f, 34.0f, 20, 28};
    expect(body_move_y(&falling, &vy, &on_ground, &wall, 900.0f / 60.0f),
           "falling hits the floor");
    expect(fabsf(falling.y - 36.0f) < 0.001f, "landed at y = 36");
    expect(on_ground, "landing sets on_ground");

    vy = 30.0f;                                  /* one quiet step of gravity */
    Box resting = {40.0f, 36.0f, 20, 28};
    body_move_y(&resting, &vy, &on_ground, &wall, 1.0f);
    expect(fabsf(resting.y - 36.0f) < 0.001f, "standing still stays at 36");

    vx = 220.0f;
    Box touching = {140.0f, 36.0f, 20, 28};      /* right edge exactly at the wall, x = 160 */
    expect(!body_move_x(&touching, &vx, &wall, 0.0f),
           "touching a wall is not inside it");

    if (failures == 0) printf("all collide tests passed\n");
    return failures != 0;
}
```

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

static void settle(Player *ada) {        /* one quiet step, so she is on the ground */
    Input none;
    input_init(&none);
    player_update(ada, &none, &flat, (float)LOOP_DT);
}

int main(void) {
    expect(level_parse(&flat, ".....\n.....\n#####"), "fixture floor parses");

    /* The run-up: 33.3 px/s after step 1, full speed on step 7. */
    Player ada;
    player_spawn(&ada, 0, 1);
    settle(&ada);
    Input right;
    input_init(&right);
    input_press(&right, ACT_RIGHT);
    player_update(&ada, &right, &flat, (float)LOOP_DT);
    expect(fabsf(ada.vx - 2000.0f / 60.0f) < 0.01f, "33.3 px/s after step 1");
    for (int i = 0; i < 6; i++) player_update(&ada, &right, &flat, (float)LOOP_DT);
    expect(fabsf(ada.vx - 220.0f) < 0.01f, "full speed on step 7");

    /* The jump: she peaks 101.7 px above where she stood, then lands. */
    player_spawn(&ada, 1, 1);
    settle(&ada);
    float top = ada.y;
    Input jump;
    input_init(&jump);
    input_press(&jump, ACT_JUMP);
    player_update(&ada, &jump, &flat, (float)LOOP_DT);
    if (ada.y < top) top = ada.y;
    Input none;
    input_init(&none);
    for (int i = 0; i < 60; i++) {
        player_update(&ada, &none, &flat, (float)LOOP_DT);
        if (ada.y < top) top = ada.y;
    }
    printf("jump height: %.1f px\n", 36.0f - top);
    expect(fabsf((36.0f - top) - 101.67f) < 0.1f, "jump peaks at 101.7 px");
    expect(ada.on_ground, "landed back on the floor");

    /* Pressing jump again mid-air does not jump again. */
    player_spawn(&ada, 1, 1);
    settle(&ada);
    input_init(&jump);
    input_press(&jump, ACT_JUMP);
    player_update(&ada, &jump, &flat, (float)LOOP_DT);
    float airborne_vy = ada.vy;
    input_init(&jump);
    input_press(&jump, ACT_JUMP);                   /* pressed again mid-air */
    player_update(&ada, &jump, &flat, (float)LOOP_DT);
    expect(ada.vy < airborne_vy + 100.0f, "gravity only, no second jump");
    expect(fabsf(ada.vy - (-620.0f + 2.0f * 1800.0f / 60.0f)) < 0.1f,
           "no fresh -620 px/s mid-air");

    if (failures == 0) printf("all player tests passed\n");
    return failures != 0;
}
```

Compile and run both in the project folder. The player test links raylib's flags because `input.c` does, even though no window opens:

```bash
gcc -Wall -Wextra -std=c99 test_collide.c collide.c level.c -o test_collide -lm
./test_collide
gcc -Wall -Wextra -std=c99 test_player.c player.c input.c level.c collide.c -o test_player $(pkg-config --cflags --libs raylib) -lm
./test_player
```

Note the `resting` case in the collide test: one quiet step of gravity ($v_y = 30$, so $dy = 0.5$ px into the floor) still lands her at 36 — that is the step every standing frame does, and it is why `on_ground` stays true while she stands still.

**Done when** both print their passed lines, the player test still prints `jump height: 101.7 px` — the wall push to 140, the landing at 36 on the ground, standing still staying at 36, touching exactly not counting as inside, and the run-up and the 101.7 px jump, now against real tiles.

## Your project so far
<!-- bite: 0d6898f7-ae1e-4084-a64e-c95a4d900fe4 -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── Makefile          ← builds main.c and every module
├── main.c            ← the frame loop: level at file scope, Ada starts on P, respawns after a fall
├── collide.h         ← Box, overlaps, and moving a body through the tiles
├── collide.c
├── player.h, player.c  ← a Player that moves through the level (no more flat floor)
├── loop.h, loop.c
├── input.h, input.c
├── level.h, level.c
├── version.c
└── test_loop.c, test_input.c, test_player.c, test_level.c, test_collide.c
```

## Common pitfalls
<!-- bite: f0e80440-55ea-48a3-b1e8-35d20416cd86 -->

1. **Moving both axes, then resolving.** Ada snags on the seams between floor tiles and sticks to corners. One axis at a time: x, then y, is the whole trick.
2. **Not resetting `on_ground` before the moves.** She keeps last step's landing and can jump in mid-air after walking off a ledge. `body_move_y` sets it again only if she lands this step.
3. **Removing the `EPS`.** She sticks to walls she's only touching, and `body_move_x` with `dx = 0` against a wall pushes her out of a tile she was never inside.
4. **Testing a `Player` where a `Box` belongs.** `body_move_x` takes a `Box*`: pass a box built from Ada's fields, as `player_update` does, and write the position back afterwards — moving a throwaway copy and forgetting the write-back leaves Ada where she was.

## Check your understanding
<!-- bite: 499c7cc5-5e0c-4e8f-8c79-e75ffb7b21dd -->

1. <!-- q: exact id="78314178" answer="168" -->
   Tiles are 32 px. A goat 24 px wide walks right and its right edge enters solid column 6. Where is its x after `body_move_x` pushes it back?

   <details><summary>Answer</summary>

   **Formula:** $x = tx \times \text{TILE} - w$. **What we know:** $tx = 6$, TILE $= 32$, $w = 24$. $x = 6 \times 32 - 24 = 192 - 24 = \mathbf{168}$.

   </details>

2. <!-- q: exact id="edc51685" answer="128" -->
   Tiles are 32 px. Ada jumps and her top edge enters solid row 3. Where is her y after `body_move_y` pushes her back down?

   <details><summary>Answer</summary>

   **Formula:** $y = (ty + 1) \times \text{TILE}$. **What we know:** $ty = 3$. $y = 4 \times 32 = \mathbf{128}$ — just below row 3. Her upward speed becomes 0 and she starts to fall.

   </details>

3. <!-- q: mcq id="e2e13d3f" -->
   Why do `body_move_x` and `body_move_y` subtract a tiny `EPS` from the right and bottom edges?

   - [x] so a box exactly touching a tile isn't counted as inside it
   - [ ] to stop tunnelling
   - [ ] to make movement smoother
   - [ ] because floats can't hold 32

   <details><summary>Answer</summary>

   An edge at exactly $x = 160$ is the first pixel of the next tile. Without the epsilon, a box resting against a wall would count as inside it, and the push-back would shove it a whole tile away from the wall it was touching.

   </details>

## Before moving on
<!-- bite: cbcd559e-9359-44d4-89e0-aa5dbdce4060 -->

You're done when Ada stands on the rooftops, walks into walls, lands on platforms, falls through gaps back to the start, and both tests pass.

**Next:** [[game-development/libraries/raylib/10-jumping-that-feels-good|Jumping That Feels Good]]. The jump is honest now, and harsh. Next, the three rules that make it fair.

## About this lesson
<!-- bite: 3fcdfa81-421a-4161-9cc3-b81c5c0b0777 -->

- **Not run yet:** the game hasn't been run by you, so Ada standing on the rooftops is what the code should do, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/09-collisions-2/index|Canvas and Three.js 08]] with the same push-backs and numbers. Read [[game-development/09-collision-response|the core lesson]] alongside it.
- **Written:** 2026-12-12.
