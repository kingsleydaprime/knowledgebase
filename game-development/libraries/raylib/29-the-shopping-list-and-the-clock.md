---
id: 531a175a-fef4-4a3b-8c7a-f4182fa226e8
---

# The Shopping List and the Clock

**A round is the rules that turn movement into a game: five items to collect, an exit to reach, a 120-second clock, and a cost for every goat bump.**

## Before you start
<!-- bite: fdf87028-92c0-4b84-aaed-189de647c82d -->

You have [[game-development/libraries/raylib/28-goats-that-find-their-way|Goats That Find Their Way]]: an A*-following goat. Read [[game-development/28-game-ai-2-behaviour-trees-and-utility|Game AI 2: Behaviour Trees and Utility]] in the core subject — the selector pattern your goat's brain will use.

After this lesson you will be able to:

- run a round in `roundrules.c`: 120 s clock, five-item list, −10 s bumps, win at the exit;
- drive the goat with a three-branch selector: run home, chase, wander;
- draw the HUD and restart a finished round with Enter.

## What a round is
<!-- bite: f7b085cb-b42a-4cc6-9477-3fbbe1880bbc -->

The goat can chase Ada forever now. Forever isn't a game — what ends a round, what does Ada collect, and what does a bump cost her?

## Terms used in this lesson
<!-- bite: b6a2b4eb-2fa5-4d48-895f-954788ffbc5f -->

1. **Round**: A round is one attempt: clock at 120 s, list empty, state `shopping` until it flips to `won` (exit with the list complete) or `lost` (clock at zero). Tick, bump and collect only act while shopping.
2. **Bump**: A bump is Ada touching the goat: −10 s on the clock, and the goat's `since_bump` timer resets — which is what sends it running home next.
3. **Selector**: A selector tries branches in order and takes the first that applies: just bumped (< 3 s ago) → run home; Ada within 10 m → chase; otherwise → wander. Order *is* the behaviour.
4. **Re-plan goal**: The cell [[game-development/libraries/raylib/28-goats-that-find-their-way|lesson 28]]'s A* plans to. The selector picks it at every re-plan: home cell, Ada's cell, or the next item on Ada's list for the goat to wander between.

## Where we stopped
<!-- bite: 959ed4a2-f47e-4ecc-937c-7747d0a79ae7 -->

Ada walks, collides, shoves crates. The goat A*-paths to wherever Ada is, forever, at 2.5 m/s. There is no list, no clock, no winning.

## Step 1: the round module
<!-- bite: 4f944e15-b5dd-45a0-a3fd-004984af8e90 -->

Make `roundrules.h`:

```c
#ifndef ROUNDRULES_H
#define ROUNDRULES_H

#include <stdbool.h>

/* One round of Market Maze: the list, the clock, goat bumps, winning and losing,
   and the goat's three-branch behaviour tree as a selector. */

#define ROUND_SECONDS 120.0f      /* the market stays open two minutes */
#define HIT_PENALTY 10.0f         /* seconds lost when a goat bumps Ada */
#define RUN_HOME_FOR 3.0f         /* seconds a goat runs home after a bump */
#define NOTICE_DIST 10.0f         /* m: a goat chases Ada inside this distance */

typedef enum {
    ROUND_SHOPPING,
    ROUND_WON,
    ROUND_LOST
} RoundState;

typedef enum {
    GOAT_HOME,
    GOAT_CHASE,
    GOAT_WANDER
} GoatChoice;

typedef struct {
    float time_left;
    float since_bump;             /* seconds since the last bump; starts huge (never bumped) */
    char needed[8];               /* item codes, e.g. "TYORF" */
    int needed_count;
    char got[8];
    int got_count;
    RoundState state;
} RoundRules;

void round_init(RoundRules *round, const char *needed_codes);
void round_tick(RoundRules *round, float dt);
void round_bump(RoundRules *round);

/* True only the first time an item on the list is picked up. */
bool round_collect(RoundRules *round, char code);

/* The exit wins only with everything on the list. True when this call won the round. */
bool round_reach_exit(RoundRules *round);

/* The goat's behaviour tree: a selector over run home, chase, wander -- tried in that order. */
GoatChoice round_goat_choice(float seconds_since_bump, float distance_to_ada);

#endif
```

## Step 1b: the implementation (`roundrules.c`)
<!-- bite: 67629998-5425-479f-8ca6-281d3096e4c8 -->

Make `roundrules.c`:

```c
#include <string.h>
#include "roundrules.h"

void round_init(RoundRules *round, const char *needed_codes) {
    round->time_left = ROUND_SECONDS;
    round->since_bump = 1000000.0f;
    round->needed_count = 0;
    round->got_count = 0;
    round->state = ROUND_SHOPPING;
    while (needed_codes[round->needed_count] && round->needed_count < 7) {
        round->needed[round->needed_count] = needed_codes[round->needed_count];
        round->needed_count++;
    }
    round->needed[round->needed_count] = '\0';
    round->got[0] = '\0';
}

static void lose_time(RoundRules *round, float seconds) {
    round->time_left -= seconds;
    if (round->time_left < 0.0f) round->time_left = 0.0f;
    if (round->time_left == 0.0f) round->state = ROUND_LOST;
}

void round_tick(RoundRules *round, float dt) {
    round->since_bump += dt;
    if (round->state == ROUND_SHOPPING) lose_time(round, dt);
}

void round_bump(RoundRules *round) {
    if (round->state != ROUND_SHOPPING) return;
    round->since_bump = 0.0f;
    lose_time(round, HIT_PENALTY);
}

bool round_collect(RoundRules *round, char code) {
    if (round->state != ROUND_SHOPPING) return false;
    int wanted = 0;
    for (int i = 0; i < round->needed_count; i++) {
        if (round->needed[i] == code) wanted = 1;
    }
    if (!wanted) return false;
    for (int i = 0; i < round->got_count; i++) {
        if (round->got[i] == code) return false;      /* already picked up */
    }
    round->got[round->got_count++] = code;
    round->got[round->got_count] = '\0';
    return true;
}

bool round_reach_exit(RoundRules *round) {
    if (round->state != ROUND_SHOPPING) return false;
    if (round->got_count != round->needed_count) return false;
    round->state = ROUND_WON;
    return true;
}

GoatChoice round_goat_choice(float seconds_since_bump, float distance_to_ada) {
    if (seconds_since_bump < RUN_HOME_FOR) return GOAT_HOME;
    if (distance_to_ada <= NOTICE_DIST) return GOAT_CHASE;
    return GOAT_WANDER;
}
```

![The goat's behaviour tree as a selector: run home first, then chase, then wander — order is the behaviour](../../images/gd3-behaviour-tree.svg)

Note the two clamps doing quiet work: `time_left` never goes negative (a bump at 5 s left loses the round at exactly 0, it does not refund −5), and `since_bump` starts at a million seconds, so "just bumped" is false until a real bump happens. Add both files to the Makefile.

## Step 2: test it
<!-- bite: d52b6770-ec02-48c5-a77c-25895cc82877 -->

Make `test_roundrules.c`:

```c
#include <math.h>
#include <stdio.h>
#include "roundrules.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static int closef(float a, float b) {
    return fabsf(a - b) < 0.001f;
}

int main(void) {
    RoundRules round;
    round_init(&round, "TYORF");
    expect(round.state == ROUND_SHOPPING && closef(round.time_left, 120.0f), "a round opens with 120 s");

    /* The clock runs down, and a bump costs 10 s: 120 - 37.5 - 10 = 72.5. */
    round_tick(&round, 37.5f);
    expect(closef(round.time_left, 82.5f), "after 37.5 s there are 82.5 s left");
    round_bump(&round);
    expect(closef(round.time_left, 72.5f), "a bump takes it to 72.5 s");

    /* The list: first pickup counts, the same item again does not, wrong codes never do. */
    expect(round_collect(&round, 'T'), "first tomatoes count");
    expect(!round_collect(&round, 'T'), "the same tomatoes again do not");
    expect(!round_collect(&round, 'P'), "a non-item code never counts");
    expect(round.got_count == 1, "one of five collected");

    /* The exit refuses you until the list is complete. */
    expect(!round_reach_exit(&round) && round.state == ROUND_SHOPPING, "the exit refuses an incomplete list");
    expect(round_collect(&round, 'Y') && round_collect(&round, 'O')
           && round_collect(&round, 'R') && round_collect(&round, 'F'), "the other four count");
    expect(round_reach_exit(&round) && round.state == ROUND_WON, "with the list done, the exit wins");
    float won_at = round.time_left;
    round_tick(&round, 30.0f);
    expect(closef(round.time_left, won_at), "the clock stops once the round is won");

    /* Losing: the clock reaching zero, by ticking or by bump. */
    RoundRules losing;
    round_init(&losing, "TYORF");
    round_tick(&losing, 115.0f);
    round_bump(&losing);
    expect(closef(losing.time_left, 0.0f) && losing.state == ROUND_LOST,
           "5 s left and a 10 s bump loses the round (clamped at 0, never negative)");

    RoundRules timed;
    round_init(&timed, "TYORF");
    round_tick(&timed, 120.0f);
    expect(timed.state == ROUND_LOST, "120 s of ticking loses the round");

    /* The selector, in order: home beats chase beats wander. */
    expect(round_goat_choice(2.9f, 3.0f) == GOAT_HOME, "just bumped: run home, even with Ada close");
    expect(round_goat_choice(3.0f, 3.0f) == GOAT_CHASE, "3 s later, close: chase");
    expect(round_goat_choice(99.0f, 10.0f) == GOAT_CHASE, "exactly 10 m away: still chase");
    expect(round_goat_choice(99.0f, 10.1f) == GOAT_WANDER, "past 10 m: wander");

    if (failures == 0) printf("all roundrules tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_roundrules.c roundrules.c -o test_roundrules -lm
./test_roundrules
```

**Done when** it prints `all roundrules tests passed`: 72.5 s after the tick-and-bump, the exit refusing at one of five, the round lost at exactly 0 by bump, and the selector's four boundary cases (2.9 s home, 3.0 s chase, 10.0 m chase, 10.1 m wander).

## Step 3: wire the round into the step
<!-- bite: a94f3041-28af-4238-8f2a-349e86356120 -->

In `main.c`: `#include "roundrules.h"`, HUD colours beside the others (`INK`, `CLOCK_RED` — plain `RED` is raylib's own preset macro, so it can't be a variable name), and the round state after the goat state. The needed list *is* the map's items, in map order:

```c
    /* The round: the shopping list (codes in map order), the clock, and which items are taken. */
    char needed_codes[8];
    for (int i = 0; i < market.item_count; i++) needed_codes[i] = market.items[i].code;
    needed_codes[market.item_count] = '\0';
    RoundRules round;
    round_init(&round, needed_codes);
    int item_taken[MARKET_MAX_ITEMS];
    for (int i = 0; i < MARKET_MAX_ITEMS; i++) item_taken[i] = 0;
```

The goat gains a speed set by the selector at each re-plan and a wander target index. Replace [[game-development/libraries/raylib/28-goats-that-find-their-way|lesson 28]]'s re-plan block with the selector version — charged speeds: home 3.0, chase 2.5, wander 1.5 m/s, wander touring the item cells:

```c
            /* The goat: the selector picks the goal (home, chase Ada, or wander between the items),
               re-planned twice a second; charge speed by branch: home 3, chase 2.5, wander 1.5 m/s. */
            goat_replan += (float)LOOP_DT;
            if (goat_replan >= 0.5f) {
                goat_replan = 0.0f;
                Cell from = market_world_to_cell(goat_pos.x, goat_pos.z);
                float dx_ada = ada_pos.x - goat_pos.x;
                float dz_ada = ada_pos.z - goat_pos.z;
                float dist_ada = sqrtf(dx_ada * dx_ada + dz_ada * dz_ada);
                GoatChoice choice = round_goat_choice(round.since_bump, dist_ada);
                Cell to;
                if (choice == GOAT_HOME) {
                    to = market.goats[0];
                    goat_speed = 3.0f;
                } else if (choice == GOAT_CHASE) {
                    to = market_world_to_cell(ada_pos.x, ada_pos.z);
                    goat_speed = 2.5f;
                } else {
                    to = market.items[goat_wander_idx % market.item_count].cell;
                    if (to.col == from.col && to.row == from.row) {
                        goat_wander_idx = (goat_wander_idx + 1) % market.item_count;
                        to = market.items[goat_wander_idx].cell;
                    }
                    goat_speed = 1.5f;
                }
                if (astar_find(&market, from, to, &goat_path)) goat_wp = 1;
            }
```

(and the follow code below it now steps by `goat_speed` instead of the hard-coded 2.5f.)

Then, still inside the step, the round itself: tick the clock, pick up items within 1 m, try the exit within 1 m, and a bump when Ada touches the goat — with a second's grace (`since_bump > 1.0f`) so one touch is one −10 s, not sixty. A bump also forces an immediate re-plan next step, now towards home:

```c
            /* The round itself: clock, pickups within 1 m, the exit, and a goat bump
               (touching the goat, with a second's grace so one touch is one bump). */
            round_tick(&round, (float)LOOP_DT);
            if (round.state == ROUND_SHOPPING) {
                for (int i = 0; i < market.item_count; i++) {
                    if (item_taken[i]) continue;
                    Vec3 ic = market_cell_to_world(market.items[i].cell);
                    float dx = ada_pos.x - ic.x;
                    float dz = ada_pos.z - ic.z;
                    if (dx * dx + dz * dz < 1.0f) {
                        if (round_collect(&round, market.items[i].code)) item_taken[i] = 1;
                    }
                }
                Vec3 ec = market_cell_to_world(market.exit_cell);
                float ex = ada_pos.x - ec.x;
                float ez = ada_pos.z - ec.z;
                if (ex * ex + ez * ez < 1.0f) round_reach_exit(&round);
                float gx = ada_pos.x - goat_pos.x;
                float gz = ada_pos.z - goat_pos.z;
                if (gx * gx + gz * gz < 0.8f * 0.8f && round.since_bump > 1.0f) {
                    round_bump(&round);
                    goat_replan = 0.5f;                /* re-plan next step: now it runs home */
                }
            }
```

## Step 4: the HUD, taken items, and restart
<!-- bite: b87bc3a5-1663-4bb8-884e-1f02728b31c0 -->

Draw only untaken items, bobbing so they read as pickups:

```c
        for (int i = 0; i < market.item_count; i++) {
            if (item_taken[i]) continue;
            Vector3 centre = to_raylib(market_cell_to_world(market.items[i].cell));
            centre.y = 0.5f + 0.1f * sinf((float)GetTime() * 3.0f + (float)i);
            DrawSphere(centre, 0.3f, item_colour(market.items[i].code));
        }
```

After `EndMode3D()`, the HUD in screen space — list with `[x]`s (raylib's default font has no ✓ glyph, so ASCII it is), clock turning red under 15 s, controls, and the end-of-round messages:

```c
        /* The HUD, in screen space: the list with [x]s, the clock, and the controls. */
        DrawText("Market Maze", 16, 14, 28, INK);
        char clock_text[32];
        int secs = (int)round.time_left;
        snprintf(clock_text, sizeof clock_text, "%d:%02d left", secs / 60, secs % 60);
        DrawText(clock_text, 16, 48, 24, round.time_left < 15.0f ? CLOCK_RED : INK);
        for (int i = 0; i < round.needed_count; i++) {
            char line[64];
            int have = 0;
            for (int g = 0; g < round.got_count; g++) {
                if (round.got[g] == round.needed[i]) have = 1;
            }
            snprintf(line, sizeof line, "%s %s", have ? "[x]" : "[ ]", market_item_name(round.needed[i]));
            DrawText(line, 16, 84 + i * 26, 22, INK);
        }
        DrawText("WASD walk - Q/E or arrows turn - Enter restarts a finished round", 16, HEIGHT - 30, 20, INK);
        if (round.state == ROUND_WON) {
            const char *msg = "You did your shopping! Press Enter to play again.";
            DrawText(msg, (WIDTH - MeasureText(msg, 32)) / 2, HEIGHT / 2 - 40, 32, INK);
        } else if (round.state == ROUND_LOST) {
            const char *msg = "The market closed. Press Enter to try again.";
            DrawText(msg, (WIDTH - MeasureText(msg, 32)) / 2, HEIGHT / 2 - 40, 32, CLOCK_RED);
        }
```

And Enter, checked once per frame (not per step — `IsKeyPressed` is a per-frame fact), restarts a finished round: fresh list and clock, everybody home, items back, crates back:

```c
        /* Enter restarts a finished round: fresh clock and list, everybody home, crates back. */
        if (round.state != ROUND_SHOPPING && IsKeyPressed(KEY_ENTER)) {
            round_init(&round, needed_codes);
            ada_pos = market_cell_to_world(market.ada);
            ada_yaw = 0.0f;
            goat_pos = market_cell_to_world(market.goats[0]);
            goat_yaw = 0.0f;
            goat_path.length = 0;
            goat_wp = 0;
            goat_wander_idx = 0;
            goat_replan = 0.5f;
            for (int i = 0; i < MARKET_MAX_ITEMS; i++) item_taken[i] = 0;
            crates[0] = crate_make(vec3_make(9.0f, 3.0f, 11.0f), 0.5f);
            crates[1] = crate_make(vec3_make(11.0f, 0.5f, 11.0f), 0.5f);
            crates[2] = crate_make(vec3_make(13.0f, 1.5f, 11.0f), 0.5f);
        }
```

**Done when** a full round plays: list ticks off as items disappear, the clock runs down (red under 15 s), the goat chases inside 10 m, bumps cost 10 s and send it home at 3 m/s for 3 s, the exit refuses until the list is done, and Enter starts over. That — walk, collect, dodge, exit — is the game.

## Your project so far
<!-- bite: cea0e3b5-26f2-474a-acf6-9386b4ca290b -->

```text
market-maze-raylib/
├── Makefile          ← roundrules.c joined SOURCES
├── main.c            ← the complete round: list, clock, selector goat, HUD
├── roundrules.h, roundrules.c
└── test_roundrules.c
```

## Common pitfalls
<!-- bite: 22195500-2c0f-4c3b-8520-78e6fdb68d83 -->

1. **Bump every step.** Touching is a condition lasting many steps; without the grace second, one encounter drains 10 s × 60. `since_bump > 1.0f` turns a condition into an event.
2. **Counting a collected item again.** `round_collect` already refuses duplicates; the `item_taken` flags are the matching half for drawing. Do both, or the list and the world disagree.
3. **Selector order flipped.** Chase-first would make the goat bump Ada, then instantly re-chase her from touching distance — bump, chase, bump. Home *must* outrank chase: that's the tree's whole point.
4. **Ticking past the end.** `round_tick` guards on state; trust it instead of adding guards in `main` that drift from the module's.
5. **Restarting mid-round on Enter.** The check is `state != ROUND_SHOPPING` — Enter during play does nothing, by design. If you want a mid-round reset key, that's F5's job, not Enter's.

## Check your understanding
<!-- bite: 4a38381c-f615-4c68-929e-1509a9cdc4e6 -->

1. <!-- q: exact id="c3f47788" answer="72.5" tolerance="0.001" -->
   A round opens at 120 s. After 37.5 s of ticking and one bump, how much time is left?

   <details><summary>Answer</summary>

   **Formula:** $120 - 37.5 - 10$. **What we know:** 37.5 s elapsed, 10 s penalty: $120 - 47.5 = \mathbf{72.5}$ s. The test asserts this exact sequence.

   </details>

2. <!-- q: exact id="584e2690" answer="0" -->
   The clock shows 5 s. A goat bumps Ada (−10 s). What does `time_left` become?

   <details><summary>Answer</summary>

   **0** — clamped, never negative. The round is lost at exactly zero, and the test's bump-at-5 case pins it.

   </details>

3. <!-- q: mcq id="67ec4790" -->
   Ada bumped the goat 1 second ago and is standing 4 m away. What does the selector choose?

   - [ ] chase — she is well inside 10 m
   - [x] home — "just bumped" (< 3 s) is tried before distance, so the goat runs home even with Ada close
   - [ ] wander — one bump clears its aggression entirely

   <details><summary>Answer</summary>

   The selector tries home first: `1.0 < 3.0` is true, so the goat runs home at 3 m/s regardless of distance. That's what makes a bump buy Ada three seconds of peace instead of an instant re-bump.

   </details>

## Before moving on
<!-- bite: 1c9e4e62-d4a9-40bc-991a-d0efce5b654c -->

You're done when a round is winnable, losable, bumpable and restartable — the complete game loop, with the test pinning the rules.

**Next:** [[game-development/libraries/raylib/30-the-3d-frame-budget|The 3D Frame Budget]] — the game is complete. Now measure it: worst frame against the 16.67 ms budget, and 126 stall draws collapsed to 2.

## About this lesson
<!-- bite: f90db837-d46b-41ff-8979-96b16052706b -->

- **Not run yet:** the test and the full round are yours to run (`gcc ... test_roundrules.c`, then `make` and play a round — bump included). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** the clock, list, bump and selector numbers are asserted by `test_roundrules.c`.
- **Written:** 2026-12-12.
