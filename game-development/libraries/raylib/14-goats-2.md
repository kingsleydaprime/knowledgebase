---
id: 357d3d6a-cee8-43bb-8bbe-917a89dcbc01
---

# Goats 2: Chasing and Stomping

**The goat gets a second state: when Ada is within 160 px on its level it chases, and it only gives up past 240 px — the gap between 160 and 240 is hysteresis, and it stops the goat flickering between states.**

## Before you start
<!-- bite: bf93a53f-4a51-4469-9b5b-8a869f1ac92f -->

You have [[game-development/libraries/raylib/13-goats-1|Goats 1]]: the goat patrols its rooftop and Ada passes straight through it. Read [[game-development/13-enemy-state-machines|Enemy State Machines]] (chase, hysteresis) and [[game-development/14-character-collisions|Character Collisions]] (stomp or hurt).

After this lesson you will be able to:

- add a chase state with two thresholds to the goat;
- decide stomp or hurt from Ada's feet in the previous step;
- give Ada three lives and send her back to the start when hurt.

## What chasing and stomping are
<!-- bite: 53de07e2-2c59-4871-abbe-40de75567ec6 -->

When does the goat chase Ada, and who wins when they touch? And when Ada and a goat touch, one question decides who wins: where were her feet *last* step? Landing on top from above stomps; anything else costs a life.

## Terms used in this lesson
<!-- bite: 2cb6d699-a3fc-43ab-b4bf-f9436e63f2b3 -->

1. **State machine**: The goat's state machine is its two modes — `GOAT_PATROL` and `GOAT_CHASE` — plus `goat_think`, the function that applies the switching rules each step.
2. **Hysteresis**: Hysteresis is using two different thresholds for entering and leaving a state (160 px to start chasing, 240 px to give up), so standing near one boundary doesn't flip the state every step.
3. **Stomp**: A stomp is landing on a goat from above while falling — her feet last step were at or above its top (within a 4 px slack). Anything else that touches is a hurt.

## Where we stopped
<!-- bite: 50861dc6-42c9-461b-9470-420a8c9e374c -->

The goat patrols its roof for ever and ignores Ada completely.

## Step 1: the goat thinks
<!-- bite: 3e3bc645-9d7b-4dd3-9095-790251feade8 -->

Replace `enemy.h` and `enemy.c`. `goat_update` now takes Ada's box, so it can think about her:

```c
#ifndef ENEMY_H
#define ENEMY_H

#include <stdbool.h>
#include "collide.h"
#include "level.h"

/* The goat: walks up and down its rooftop, and charges when Ada comes close. */

#define PATROL_SPEED 60.0f      /* px/s */
#define CHASE_SPEED 110.0f      /* px/s */
#define NOTICE_PX 160.0f        /* starts chasing when Ada is this close (px, sideways) */
#define GIVE_UP_PX 240.0f       /* stops chasing when she gets this far away */
#define SAME_LEVEL_PX 48.0f     /* and only if she's roughly on its level (px, up or down) */

typedef enum {
    GOAT_PATROL = 0,
    GOAT_CHASE
} GoatState;

typedef struct {
    float x;
    float y;
    int w;
    int h;
    float vx;
    float vy;
    bool on_ground;
    GoatState state;
    int dir;                    /* walking direction: 1 right, -1 left */
    bool alive;
} Goat;

void goat_spawn(Goat *goat, int tx, int ty);
Box goat_box(const Goat *goat);
bool goat_blocked_ahead(const Goat *goat, const Level *level);
void goat_think(Goat *goat, Box ada);
void goat_update(Goat *goat, Box ada, const Level *level, float dt);

#endif
```

```c
#include <math.h>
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
    goat->state = GOAT_PATROL;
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

/* The state machine: what the goat is doing decides how it reacts. */
void goat_think(Goat *goat, Box ada) {
    float dx = (ada.x + ada.w / 2.0f) - (goat->x + goat->w / 2.0f);
    float dy = fabsf((ada.y + ada.h) - (goat->y + goat->h));
    int sees = dy <= SAME_LEVEL_PX;
    if (goat->state == GOAT_PATROL && sees && fabsf(dx) <= NOTICE_PX) {
        goat->state = GOAT_CHASE;
    } else if (goat->state == GOAT_CHASE && (!sees || fabsf(dx) > GIVE_UP_PX)) {
        goat->state = GOAT_PATROL;
    }
    if (goat->state == GOAT_CHASE) {
        goat->dir = dx >= 0.0f ? 1 : -1;
    }
}

void goat_update(Goat *goat, Box ada, const Level *level, float dt) {
    if (!goat->alive) return;
    goat_think(goat, ada);
    if (goat_blocked_ahead(goat, level)) {
        if (goat->state == GOAT_PATROL) {
            goat->dir = -goat->dir;             /* patrolling: turn round */
        } else {
            goat->vx = 0.0f;                    /* chasing: stop at the edge */
            return;
        }
    }
    goat->vx = goat->dir * (goat->state == GOAT_CHASE ? CHASE_SPEED : PATROL_SPEED);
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

![The goat state machine: patrol to chase within 160 px on its level, chase to patrol past 240 px](../../images/gd-goat-states.svg)

Note the chase column of the same rule: blocked while chasing, the goat stops (`vx = 0`, return) instead of turning — a chasing goat that turned at every ledge would run away from the player it is chasing. It stands at the edge, facing her, until she comes to it or leaves its level.

## Step 2: who wins
<!-- bite: 44b6f889-dcc2-4362-9c64-7082e0aaa4cf -->

Make `combat.h` and `combat.c`:

```c
#ifndef COMBAT_H
#define COMBAT_H

#include <stdbool.h>
#include "collide.h"

/* What happens when Ada and a goat touch: landing on it from above wins,
   anything else hurts. */

#define STOMP_BOUNCE 400.0f     /* px/s, Ada's upward speed after a stomp */
#define STOMP_SLACK 4.0f        /* px: her feet may be this far below the goat's top last step */

typedef enum {
    TOUCH_NONE = 0,
    TOUCH_STOMP,
    TOUCH_HURT
} Touch;

/* prev_bottom: where Ada's feet were before this step's move. */
Touch touch_result(Box ada, float ada_vy, float prev_bottom, Box goat, bool goat_alive);

#endif
```

```c
#include "combat.h"

Touch touch_result(Box ada, float ada_vy, float prev_bottom, Box goat, bool goat_alive) {
    if (!goat_alive || !box_overlaps(ada, goat)) return TOUCH_NONE;
    if (ada_vy > 0.0f && prev_bottom <= goat.y + STOMP_SLACK) return TOUCH_STOMP;
    return TOUCH_HURT;
}
```

![Stomp or hurt: falling with feet at 234 last step is a stomp; walking in with feet at 256 is hurt](../../images/gd-stomp-vs-hurt.svg)

The 4 px slack is because at full fall speed she moves 15 px in a step: by the step she overlaps, her feet last step may already be a few pixels below the goat's top. Without the slack, fast falls would read as walk-ins.

## Step 3: lives, stomps and hurts
<!-- bite: 34a5f171-a30b-495d-a769-3a9ecfc2ba84 -->

In `main.c`, add a `hurt()` helper and a `lives` counter, and rewire the per-step order — `prev_bottom` is saved **before** Ada moves, and touches are checked **after** both have moved:

```c
static int lives;

static void hurt(void) {
    lives--;
    player_spawn(&ada, start_tx, start_ty);
}
```

```c
    lives = 3;
```

```c
    float prev_bottom = ada.y + ada.h;          /* BEFORE Ada moves */
    player_update(&ada, &input, &level, dt);
    Box ada_box = {ada.x, ada.y, ada.w, ada.h};
    for (int i = 0; i < goat_count; i++) {
        goat_update(&goats[i], ada_box, &level, dt);
        Touch hit = touch_result(ada_box, ada.vy, prev_bottom,
                                 goat_box(&goats[i]), goats[i].alive);
        if (hit == TOUCH_STOMP) {
            goats[i].alive = false;
            ada.vy = -STOMP_BOUNCE;
        } else if (hit == TOUCH_HURT) {
            hurt();
            ada_box = (Box){ada.x, ada.y, ada.w, ada.h};
        }
    }
```

(The `ada_box` refresh after a hurt matters: she has been teleported back to the start, and the puff-puff loop below must test where she *is*, not where she was hurt.)

Falls used to respawn for free in [[game-development/libraries/raylib/09-collisions-2|lesson 09]]; now they go through `hurt()` like everything else — replace the fall-respawn block with:

```c
    if (ada.y > level.height * TILE) {          /* fell off the roofs */
        hurt();
    }
```

and add the lives to the HUD line from [[game-development/libraries/raylib/11-the-camera|lesson 11]]:

```c
        snprintf(hud, sizeof hud, "Lives %d   Puff-puff %d/%d", lives, got, puff_count);
```

The Makefile recipe gains `combat.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c camera.c anim.c enemy.c combat.c -o rooftop-runner $(LIBS)
```

**Done when** the goat charges when Ada comes near on its roof, stops at the gap rather than jumping in after her, gives up when she runs far off, disappears with a bounce when she lands on it (44.4 px of bounce — a little over a tile), and costs a life when she walks into it or falls off.

## Step 4: test it
<!-- bite: 61e55327-1978-4908-abd9-3c28b661f029 -->

Replace `test_enemy.c` with the patrol test (now with a far-away Ada box, because `goat_think` reads her position), the state machine tests, and the touch tests:

```c
#include <math.h>
#include <stdio.h>
#include "combat.h"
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

    /* Patrol still works, with Ada far away (lesson 13's test, new signature). */
    Box far_away = {0.0f, 0.0f, 20, 28};
    Goat goat;
    goat_spawn(&goat, 12, 7);
    expect(fabsf(goat.x - 388.0f) < 0.001f && fabsf(goat.y - 236.0f) < 0.001f,
           "goat from G at (12, 7) spawns at (388, 236)");
    int turns = 0;
    int prev_dir = goat.dir;
    float min_x = goat.x, max_x = goat.x;
    for (int i = 0; i < 20 * 60; i++) {
        goat_update(&goat, far_away, &level, (float)LOOP_DT);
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

    /* think: the two thresholds, and staying on its level. */
    Goat g;
    goat_spawn(&g, 12, 7);
    goat_think(&g, (Box){g.x + 150.0f, g.y, 20, 28});
    expect(g.state == GOAT_CHASE, "150 px away: chase");

    goat_spawn(&g, 12, 7);
    goat_think(&g, (Box){g.x + 200.0f, g.y, 20, 28});
    expect(g.state == GOAT_PATROL, "200 px away: keep patrolling");

    g.state = GOAT_CHASE;
    goat_think(&g, (Box){g.x + 200.0f, g.y, 20, 28});
    expect(g.state == GOAT_CHASE, "hysteresis: 200 px keeps chasing");

    goat_think(&g, (Box){g.x + 250.0f, g.y, 20, 28});
    expect(g.state == GOAT_PATROL, "250 px away: give up");

    goat_spawn(&g, 12, 7);
    goat_think(&g, (Box){g.x + 100.0f, g.y - 96.0f, 20, 28});
    expect(g.state == GOAT_PATROL, "close but a level up: no chase");

    /* touch: stomp, hurt, hurt, none, none. */
    goat_spawn(&g, 12, 7);                        /* (388, 236, 24, 20) */
    Box goatbox = goat_box(&g);
    expect(touch_result((Box){390.0f, 210.0f, 20, 28}, 300.0f, 234.0f,
                        goatbox, g.alive) == TOUCH_STOMP,
           "falling with feet at 234 last step stomps");
    expect(touch_result((Box){370.0f, 228.0f, 20, 28}, 0.0f, 256.0f,
                        goatbox, g.alive) == TOUCH_HURT,
           "walking in from the side hurts");
    expect(touch_result((Box){390.0f, 214.0f, 20, 28}, 300.0f, 248.0f,
                        goatbox, g.alive) == TOUCH_HURT,
           "falling but too low last step hurts");
    expect(touch_result((Box){0.0f, 0.0f, 20, 28}, 300.0f, 28.0f,
                        goatbox, g.alive) == TOUCH_NONE,
           "no touch, no verdict");
    expect(touch_result((Box){370.0f, 228.0f, 20, 28}, 0.0f, 256.0f,
                        goatbox, false) == TOUCH_NONE,
           "a dead goat cannot hurt");

    if (failures == 0) printf("all enemy tests passed\n");
    return failures != 0;
}
```

Compile and run it:

```bash
gcc -Wall -Wextra -std=c99 test_enemy.c enemy.c combat.c player.c level.c collide.c input.c -o test_enemy $(pkg-config --cflags --libs raylib) -lm
./test_enemy
```

**Done when** it prints the patrol range, then `all enemy tests passed`: patrol to chase at 150 but not 200; chase kept at 200 and dropped at 250; no chase when Ada is 96 px higher; and stomp, hurt, hurt, none, none for the five touches.

## Your project so far
<!-- bite: 626227c9-7f8d-411a-8855-ccde2a77ed70 -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── ada-sheet.svg, ada-sheet.png
├── Makefile          ← builds main.c and every module
├── main.c            ← lives; stomp or hurt each step; falls cost a life
├── enemy.h, enemy.c  ← patrol and chase, with hysteresis
├── combat.h, combat.c  ← touch_result: TOUCH_NONE, TOUCH_STOMP or TOUCH_HURT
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
<!-- bite: e9a6ffa9-1f75-4e24-a128-70ff7832cad9 -->

1. **Saving `prev_bottom` after `player_update`.** Then it's her new position, her feet are already below the goat's top, and every touch looks like a walk-in. It must be read before she moves.
2. **Checking touches before the goat moves.** Check with positions after both have moved this step, so what's checked is what's drawn.
3. **Forgetting `alive`.** A stomped goat that's only hidden (not drawn) still hurts if `touch_result` doesn't check the flag first.
4. **Testing the stale `ada_box` after a hurt.** `hurt()` teleports her; rebuild the box before the puff-puff loop tests it, or she collects puff-puff at the pit she fell into.

## Check your understanding
<!-- bite: 72b2865f-e358-40ef-804a-d65e2c84a804 -->

1. <!-- q: mcq id="61468736" -->
   A patrolling goat starts chasing within 160 px and gives up past 240 px. Ada is 170 px away on its level. What state is it in after `goat_think`?

   - [x] patrol
   - [ ] chase

   <details><summary>Answer</summary>

   170 > 160, so the start rule doesn't fire: still patrol. (Had it already been chasing, 170 < 240 would keep it chasing — that's the hysteresis doing its job.)

   </details>

2. <!-- q: exact id="22cefd61" answer="304" -->
   A goat's top is at $y = 300$, and `STOMP_SLACK` is 4. Ada is falling and overlaps it. What is the largest `prev_bottom` (her feet last step) that still counts as a stomp?

   <details><summary>Answer</summary>

   **Formula:** $\text{prev\_bottom} \le goat.y + \text{STOMP\_SLACK}$. **What we know:** goat top 300, slack 4. $300 + 4 = \mathbf{304}$.

   </details>

3. <!-- q: exact id="6095e053" answer="44.4" tolerance="0.1" -->
   After a stomp Ada's $v_y$ is −400 px/s, and gravity is 1800 px/s². By the formula $v^2 / 2g$, how high does the bounce lift her, in pixels?

   <details><summary>Answer</summary>

   **Formula:** $h = v^2 / (2g)$. **What we know:** $v = 400$, $g = 1800$. $400^2 / (2 \times 1800) = 160000 / 3600 = \mathbf{44.4}$ px, a little over a tile.

   </details>

## Before moving on
<!-- bite: ca76e5fc-2e23-48cc-9209-1f54b7b8cdfa -->

You're done when goats chase and give up, stomps bounce and hurts cost lives, and the tests pass.

**Next:** [[game-development/libraries/raylib/15-sound-and-volume|Sound and Volume]]. All of this happens in silence.

## About this lesson
<!-- bite: 07a01de2-a0a7-4f57-a4d2-817f5ea09280 -->

- **Not run yet:** the game hasn't been run by you, so the chase and the bounce are what the code should do, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/14-goats-2/index|Canvas and Three.js 13]] with the same thresholds and numbers. Read [[game-development/13-enemy-state-machines|Enemy State Machines]] and [[game-development/14-character-collisions|Character Collisions]] alongside it.
- **Written:** 2026-12-12.
