---
id: df6d3970-04d9-4e37-ba8b-f93e5ec5b8af
---

# Goats 1: Patrol

**A goat is a body with a direction: it walks at a steady speed, looks one pixel ahead for a wall or a drop, and turns round before either.**

## Before you start
<!-- bite: 47dd7567-e68d-4db4-bf99-e4ebe816af5f -->

You have [[game-development/libraries/raylib/12-sprites-and-animation|Sprites and Animation]]: Ada runs, jumps and animates over the whole level, alone. Read [[game-development/13-enemy-state-machines|Enemy State Machines]], sections 1 and 4 (patrol, and why a state machine at all).

After this lesson you will be able to:

- make a goat a body, so `body_move_x` and `body_move_y` move it like Ada;
- look one pixel ahead for a wall or a drop and turn round;
- spawn every `G` in the level.

## What a patrolling goat is
<!-- bite: 3dfd04bf-6985-461e-833f-c7936287504a -->

How does a goat walk without falling off the roof? Level 1 has one `G` at tile (12, 7). Now we turn that letter into a goat patrolling its rooftop — reusing Ada's `body_move_x`/`body_move_y`, so goats land, stop at walls and fall exactly like she does. Touching Ada comes in [[game-development/libraries/raylib/14-goats-2|lesson 14]].

## Terms used in this lesson
<!-- bite: 3f8749d6-a351-436d-8fd9-3355f6456255 -->

1. **Patrol**: Patrol is an enemy walking a set route back and forth — here, one rooftop, turning at whatever ends it: a wall or a drop.
2. **Blocked ahead**: Blocked ahead means the tile one pixel in front of the goat's leading foot is solid (a wall), or the tile below that is empty (a drop). Either way, turn.
3. **State machine**: A state machine is a small set of named modes (`patrol`, soon `chase`) plus the rules for switching between them. This lesson builds the first state; [[game-development/libraries/raylib/14-goats-2|lesson 14]] adds the second.

## Where we stopped
<!-- bite: fdc372bc-0ad4-4d5d-aa4a-3a082788942f -->

Ada animates over the whole level. The `G` in the level text is still just a letter.

## Step 1: the module
<!-- bite: e07fd41b-2a6d-43e0-8927-e95fcab42da4 -->

Make `enemy.h` and `enemy.c`:

```c
#ifndef ENEMY_H
#define ENEMY_H

#include <stdbool.h>
#include "collide.h"
#include "level.h"

/* The goat: walks up and down its rooftop, turning at walls and drops. */

#define PATROL_SPEED 60.0f      /* px/s */

typedef struct {
    float x;
    float y;
    int w;
    int h;
    float vx;
    float vy;
    bool on_ground;
    int dir;                    /* walking direction: 1 right, -1 left */
    bool alive;
} Goat;

void goat_spawn(Goat *goat, int tx, int ty);
Box goat_box(const Goat *goat);
bool goat_blocked_ahead(const Goat *goat, const Level *level);
void goat_update(Goat *goat, const Level *level, float dt);

#endif
```

```c
#include "enemy.h"
#include "player.h"

void goat_spawn(Goat *goat, int tx, int ty) {
    goat->x = tx * TILE + (TILE - 24) / 2.0f;
    goat->y = (ty + 1) * TILE - 20;
    goat->w = 24;
    goat->h = 20;
    goat->vx = 0.0f;
    goat->vy = 0.0f;
    goat->on_ground = false;
    goat->dir = -1;
    goat->alive = true;
}

Box goat_box(const Goat *goat) {
    Box b = {goat->x, goat->y, goat->w, goat->h};
    return b;
}

/* Is there a wall in front, or no floor in front? Then turn round. */
bool goat_blocked_ahead(const Goat *goat, const Level *level) {
    float ahead_x = goat->dir > 0 ? goat->x + goat->w + 1.0f : goat->x - 1.0f;
    int tx = level_to_tile(ahead_x);
    int feet = level_to_tile(goat->y + goat->h - 1.0f);
    return level_is_solid(level, tx, feet)
        || !level_is_solid(level, tx, feet + 1);
}

void goat_update(Goat *goat, const Level *level, float dt) {
    if (!goat->alive) return;
    if (goat_blocked_ahead(goat, level)) {
        goat->dir = -goat->dir;
    }
    goat->vx = goat->dir * PATROL_SPEED;
    goat->vy += GRAVITY * dt;
    if (goat->vy > MAX_FALL) goat->vy = MAX_FALL;
    goat->on_ground = false;
    Box body = goat_box(goat);
    body_move_x(&body, &goat->vx, level, goat->vx * dt);
    body_move_y(&body, &goat->vy, &goat->on_ground, level, goat->vy * dt);
    goat->x = body.x;
    goat->y = body.y;
}
```

`goat_blocked_ahead` looks from the goat's **leading edge**, one pixel past it: the tile at its feet level (solid means a wall — the little rooftop block at columns 15–16, row 7), and the tile below that (empty means the gap at columns 8–9). It takes `GRAVITY` and `MAX_FALL` from `player.h`, so a goat that does fall, falls exactly like Ada. And like Ada, it moves through a plain `Box` copied out of its fields and written back — `body_move_x` never learns what a goat is.

![The goat patrols between the drop at column 9 and the wall at column 15, turning round at each](../../images/gd-goat-patrol.svg)

## Step 2: spawn and draw them
<!-- bite: 7d92b281-7f8f-49ff-8cfe-892c6f6fc25a -->

In `main.c`, keep the goats in a fixed array next to the puff-puff (the level has room for 16; it uses one), and a `GOAT` colour with the others:

```c
static const Color GOAT = {107, 114, 128, 255};   /* goat grey, for now */
```

```c
static Goat goats[16];
static int goat_count;
```

Spawn every `G` after the level loads, beside the puff-puff build:

```c
    goat_count = level_find_tiles(&level, 'G', txs, tys, 16);
    for (int i = 0; i < goat_count; i++) {
        goat_spawn(&goats[i], txs[i], tys[i]);
    }
```

Update them in `update`, after Ada moves:

```c
    for (int i = 0; i < goat_count; i++) {
        goat_update(&goats[i], &level, dt);
    }
```

and draw the living ones in the world pass, after Ada:

```c
        for (int i = 0; i < goat_count; i++) {
            if (goats[i].alive) {
                DrawRectangle((int)lroundf(goats[i].x), (int)lroundf(goats[i].y),
                              goats[i].w, goats[i].h, GOAT);
            }
        }
```

The Makefile recipe gains `enemy.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c camera.c anim.c enemy.c -o rooftop-runner $(LIBS)
```

The goat is a grey box for now; a goat sprite sheet would work exactly like Ada's in [[game-development/libraries/raylib/12-sprites-and-animation|lesson 12]].

**Done when** the goat walks left from its start at (388, 236), turns at the gap, walks right, turns at the little wall of rooftop at column 15, and keeps going for ever. Ada passes straight through it: touching comes next lesson.

## Step 3: test it
<!-- bite: 4514be87-0c2f-4296-a325-7e01588ad663 -->

Make `test_enemy.c`. It runs twenty seconds of patrol on the real level 1 (downloaded in [[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]]) and prints how far the goat walked:

```c
#include <math.h>
#include <stdio.h>
#include "enemy.h"
#include "loop.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

int main(void) {
    Level level;
    expect(level_load(&level, "levels/level1.txt"), "the real level loads");

    Goat goat;
    goat_spawn(&goat, 12, 7);
    expect(fabsf(goat.x - 388.0f) < 0.001f && fabsf(goat.y - 236.0f) < 0.001f,
           "goat from G at (12, 7) spawns at (388, 236)");

    int turns = 0;
    int prev_dir = goat.dir;
    float min_x = goat.x, max_x = goat.x;
    for (int i = 0; i < 20 * 60; i++) {
        goat_update(&goat, &level, (float)LOOP_DT);
        if (goat.dir != prev_dir) {
            turns++;
            prev_dir = goat.dir;
        }
        if (goat.x < min_x) min_x = goat.x;
        if (goat.x > max_x) max_x = goat.x;
    }
    printf("patrolled x %.1f to %.1f, turned %d times\n", min_x, max_x, turns);
    expect(turns > 5, "turned more than 5 times in 20 seconds");
    expect(min_x < 340.0f, "walked left past 340");
    expect(max_x > 450.0f, "walked right past 450");

    if (failures == 0) printf("all enemy tests passed\n");
    return failures != 0;
}
```

Compile and run it in the project folder (raylib's flags come along because `enemy.c` uses `player.c`'s constants through `input.c`'s file — no window opens):

```bash
gcc -Wall -Wextra -std=c99 test_enemy.c enemy.c player.c level.c collide.c input.c -o test_enemy $(pkg-config --cflags --libs raylib) -lm
./test_enemy
```

**Done when** it prints `patrolled x 320.0 to 455.0, turned 9 times` for the twenty seconds, then `all enemy tests passed` — the exact turn count can be one off, depending on the step it turns on.

## Your project so far
<!-- bite: 7b20597b-59b3-4b18-b97f-a2d04e1b7df3 -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── ada-sheet.svg, ada-sheet.png
├── Makefile          ← builds main.c and every module
├── main.c            ← goats spawned from G, updated and drawn
├── enemy.h, enemy.c  ← Goat, goat_spawn, goat_blocked_ahead, goat_update (patrol only)
├── anim.h, anim.c
├── camera.h, camera.c
├── collide.h, collide.c
├── player.h, player.c
├── loop.h, loop.c
├── input.h, input.c
├── level.h, level.c
├── version.c
└── test_*.c
```

## Common pitfalls
<!-- bite: 84370b0a-4a21-4810-8bd8-dd01656de844 -->

1. **Looking ahead from the centre.** The goat turns half a body too late and hangs over the drop. Look from its leading edge, one pixel past it.
2. **Checking the tile at its feet only.** It finds walls but walks straight off ledges. Check below the ahead tile as well — a drop is blocked too.
3. **A separate movement system for enemies.** Reusing `body_move_x`/`body_move_y` means goats land, stop at walls and fall exactly like Ada, with none of the physics written twice — the `Box` copied out of the goat's fields is the whole adapter.

## Check your understanding
<!-- bite: 8e4f2c06-340c-4fc0-80a2-a258d6a295a4 -->

1. <!-- q: exact id="c6a57797" answer="164" -->
   Tiles are 32 px. A goat 24 px wide spawns from a `G` at tile (5, 3), centred across its tile. What is its x?

   <details><summary>Answer</summary>

   **Formula:** $x = tx \times \text{TILE} + (\text{TILE} - w) / 2$. **What we know:** $tx = 5$, TILE $= 32$, $w = 24$. $x = 5 \times 32 + (32 - 24) / 2 = 160 + 4 = \mathbf{164}$.

   </details>

2. <!-- q: exact id="5fb32a92" answer="135" -->
   A goat patrols at 60 px/s with steps of 1/60 s. How many steps does it take to walk 135 px?

   <details><summary>Answer</summary>

   **Formula:** $\text{steps} = \text{distance} / (\text{speed} \times dt)$. **What we know:** $60 \times (1/60) = 1$ px per step. $135 / 1 = \mathbf{135}$ steps (2.25 s).

   </details>

3. <!-- q: mcq id="5e976722" -->
   When does `goat_blocked_ahead` return true?

   - [x] the tile one pixel ahead at its feet is solid, or the tile below that is empty
   - [ ] Ada is in front of it
   - [ ] it has walked 160 px
   - [ ] it's on the ground

   <details><summary>Answer</summary>

   A solid tile ahead is a wall; an empty tile under the next step is a drop. Either way it turns — Ada has nothing to do with it yet, that is [[game-development/libraries/raylib/14-goats-2|lesson 14]].

   </details>

## Before moving on
<!-- bite: 431ea7cb-7bb5-49d5-9ac1-d65959d18cea -->

You're done when the goat patrols its roof between the gap and the wall, for ever, and the test passes with its printed range.

**Next:** [[game-development/libraries/raylib/14-goats-2|Goats 2: Chasing and Stomping]]. A goat that ignores Ada isn't much of a guard.

## About this lesson
<!-- bite: e63bb76a-2a81-4ac7-911e-b412a3c82036 -->

- **Not run yet:** the game hasn't been run by you, so the patrol is what the test should show, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/13-goats-1/index|Canvas and Three.js 12]] with the same patrol route and numbers. Read [[game-development/13-enemy-state-machines|the core lesson]] alongside it.
- **Written:** 2026-12-12.
