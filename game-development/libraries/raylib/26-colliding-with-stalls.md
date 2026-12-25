---
id: b2ac3f8a-2cca-4d0f-821c-9050c5021a00
---

# Colliding with Stalls

**Colliding with stalls is finding where Ada's circle overlaps a stall's box and pushing her back out the shortest way.**

## Before you start
<!-- bite: d90cafa6-2df3-483a-aec2-c6a9103110b7 -->

You have [[game-development/libraries/raylib/25-moving-relative-to-the-camera|Moving Relative to the Camera]]: WASD walks Ada camera-relative at 4 m/s, straight through the furniture. Read [[game-development/09-collision-response|Collision Response]] in the core subject — pushing a body out of what it hit, and why sliding along a wall wants separate axes handled gently.

After this lesson you will be able to:

- push a circle out of a box to exactly its radius, face-on or corner-on, in `collide3d.c`;
- collide Ada against the 3 × 3 cells around her and slide along walls;
- say what the "centre inside the box" case can't do, and why it can't happen at 4 m/s in 1/60 s steps.

## What circle-against-box collision is
<!-- bite: 6e908151-d7da-418d-b9c8-4a7f9bf57fd5 -->

Ada walks through stalls like a ghost. Stalls are boxes, Ada is a circle on the floor — when they overlap, who moves, and which way?

## Terms used in this lesson
<!-- bite: 2be3a5c6-26e6-4172-9244-5659487b9974 -->

1. **Circle vs box**: Ada is treated as a circle of radius 0.4 m on the floor plan (ignoring height — stalls are taller than she is, so the footprint is the whole question). A stall is its cell's box, (minx, minz) to (maxx, maxz).
2. **Nearest point**: The nearest point of a box to a centre is the centre clamped into the box's ranges, axis by axis. The vector from that point to the centre is the push-out direction — face-on it points straight out; corner-on it points diagonally.
3. **Push-out**: Push-out is collision response by correction: if the centre is closer than the radius, move it along that vector until it is exactly the radius away. No velocity is changed; the next step's walk re-collides if she pushes again — which is what sliding is.
4. **3 × 3 neighbourhood**: The cells that can touch Ada are the ones around her current cell. Checking nine cells instead of 63 stalls is the broad phase, bought with the grid.

## Where we stopped
<!-- bite: 040d65bb-9a42-4265-89fa-d96b77d76e97 -->

Ada walks camera-relative at 4 m/s and passes through stalls, items and the goat alike. Facing works; solidity doesn't.

## Step 1: the module
<!-- bite: 85e25510-e9d5-4b45-869b-538dfe6296fa -->

Make `collide3d.h`:

```c
#ifndef COLLIDE3D_H
#define COLLIDE3D_H

#include "market.h"

/* Ada is a circle on the floor; stalls are boxes. Push her out of any she overlaps. */

#define ADA_RADIUS 0.4f           /* m */

typedef struct {
    float min_x;
    float min_z;
    float max_x;
    float max_z;
} Box2;

Box2 collide_cell_box(int col, int row);

/* Push the circle at (*px, *pz) out of one box, if it overlaps. */
void collide_push_out(float *px, float *pz, Box2 box, float radius);

/* Check the 3 by 3 cells around her and push her out of every stall among them. */
void collide_with_market(const Market *market, float *px, float *pz);

#endif
```

and `collide3d.c`:

```c
#include <math.h>
#include "collide3d.h"

Box2 collide_cell_box(int col, int row) {
    Box2 box = {col * MARKET_CELL, row * MARKET_CELL,
                col * MARKET_CELL + MARKET_CELL, row * MARKET_CELL + MARKET_CELL};
    return box;
}

void collide_push_out(float *px, float *pz, Box2 box, float radius) {
    float nearest_x = fminf(fmaxf(*px, box.min_x), box.max_x);   /* the box's nearest point to the centre */
    float nearest_z = fminf(fmaxf(*pz, box.min_z), box.max_z);
    float dx = *px - nearest_x;
    float dz = *pz - nearest_z;
    float d = sqrtf(dx * dx + dz * dz);
    if (d >= radius || d == 0.0f) return;          /* clear (or the centre is inside: can't tell which way) */
    float k = (radius - d) / d;                    /* stretch (dx, dz) until it's exactly radius long */
    *px += dx * k;
    *pz += dz * k;
}

void collide_with_market(const Market *market, float *px, float *pz) {
    Cell centre = market_world_to_cell(*px, *pz);
    for (int row = centre.row - 1; row <= centre.row + 1; row++) {
        for (int col = centre.col - 1; col <= centre.col + 1; col++) {
            if (market_blocked(market, col, row)) {
                collide_push_out(px, pz, collide_cell_box(col, row), ADA_RADIUS);
            }
        }
    }
}
```

Read `collide_push_out` as one picture: clamp the centre into the box to get the nearest point; the centre-to-nearest vector is either already `radius` long (nothing to do) or too short (stretch it to exactly `radius`). Face-on, the vector is perpendicular to the wall, so she stops dead against it. Corner-on, it's diagonal, so she slides around the corner. Wall-sliding comes free: pushing diagonally into a face removes only the into-wall part of the step, and the along-wall part survives to the next frame.

![A circle pushed out of a box: face-on to exactly the radius, corner-on along the diagonal](../../images/gd3-push-out.svg)

Add both files to the Makefile.

## Step 2: test it
<!-- bite: c8e92a0d-5e6e-4b10-aaa8-f0d1edd7e00a -->

Make `test_collide3d.c`. The working box is cell (2, 2): corners (4, 4) to (6, 6):

```c
#include <math.h>
#include <stdio.h>
#include "collide3d.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static int closef(float a, float b) {
    return fabsf(a - b) < 0.0001f;
}

static const char *MARKET_TEXT =
    "############\n"
    "#P.....#..T#\n"
    "#.##.#.#.#.#\n"
    "#.##.#...#.#\n"
    "#....###.#.#\n"
    "#Y#.......O#\n"
    "#.#.##.##..#\n"
    "#...#R..#G.#\n"
    "#F#...#....#\n"
    "#####E######\n";

static void push_at(float x, float z, Box2 box, float *ox, float *oz) {
    *ox = x;
    *oz = z;
    collide_push_out(ox, oz, box, ADA_RADIUS);
}

int main(void) {
    /* Cell (2, 2) is the box with corners (4, 4) to (6, 6). */
    Box2 box = collide_cell_box(2, 2);
    expect(closef(box.min_x, 4.0f) && closef(box.min_z, 4.0f)
           && closef(box.max_x, 6.0f) && closef(box.max_z, 6.0f),
           "cell (2, 2) is the box (4, 4) to (6, 6)");

    float x, z;
    /* Straight at a face: centre 0.3 m from the wall, pushed back to radius 0.4. */
    push_at(3.7f, 5.0f, box, &x, &z);
    expect(closef(x, 3.6f) && closef(z, 5.0f), "centre (3.7, 5) is pushed to (3.6, 5)");

    /* At a corner: pushed diagonally out to exactly radius from the corner point. */
    push_at(3.8f, 3.8f, box, &x, &z);
    expect(closef(x, 3.7172f) && closef(z, 3.7172f), "centre (3.8, 3.8) is pushed to (3.7172, 3.7172)");

    /* Clear already: untouched. Touching at exactly radius: untouched (d >= radius). */
    push_at(3.5f, 5.0f, box, &x, &z);
    expect(closef(x, 3.5f) && closef(z, 5.0f), "centre (3.5, 5) is clear and stays");
    push_at(3.6f, 5.0f, box, &x, &z);
    expect(closef(x, 3.6f) && closef(z, 5.0f), "centre (3.6, 5) touches at radius and stays");

    /* Through the market: Ada at her start, pushed into the stall cell (2, 2)'s neighbour.
       World (3.75, 5.0) is cell (1, 2), open, next to stall (2, 2): pushed to (3.6, 5). */
    Market market;
    expect(market_parse(MARKET_TEXT, &market), "the real market parses");
    float mx = 3.75f, mz = 5.0f;
    collide_with_market(&market, &mx, &mz);
    expect(closef(mx, 3.6f) && closef(mz, 5.0f), "in the market, (3.75, 5) is pushed to (3.6, 5)");

    /* Sliding: pushing diagonally into a wall face keeps the along-wall movement.
       From (3.5, 5) move (+0.2, +0.3) would end inside; the push-out removes only the into-wall part. */
    float sx = 3.7f, sz = 5.3f;
    collide_with_market(&market, &sx, &sz);
    expect(closef(sx, 3.6f) && closef(sz, 5.3f), "sliding along the wall keeps z at 5.3");

    if (failures == 0) printf("all collide3d tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_collide3d.c collide3d.c market.c space3d.c -o test_collide3d -lm
./test_collide3d
```

**Done when** it prints `all collide3d tests passed`: face push to (3.6, 5), corner push to (3.7172, 3.7172), touching-at-radius left alone, and sliding keeps z.

Note the one case the module refuses to handle: centre *inside* the box (`d == 0` after clamping, because the nearest point is the centre itself). Push-out can't tell which way out is shortest from inside. It also can't happen here: Ada moves 0.0667 m a step, so she enters a box overlap from outside by at most that much. Teleports are how you get inside — nothing teleports in this game.

## Step 3: collide in the step
<!-- bite: 598ce0ae-f1be-4b59-a0a9-bf44608a868e -->

In `main.c`, `#include "collide3d.h"` and add the push-out right after the walk, inside the fixed step:

```c
            /* WASD relative to the camera, then pushed out of any stall she walked into. */
            int ix = (IsKeyDown(KEY_D) ? 1 : 0) - (IsKeyDown(KEY_A) ? 1 : 0);
            int iz = (IsKeyDown(KEY_W) ? 1 : 0) - (IsKeyDown(KEY_S) ? 1 : 0);
            Vec3 dir = controller_move_direction(ix, iz, cam_yaw);
            if (dir.x != 0.0f || dir.z != 0.0f) {
                ada_pos = controller_walk(ada_pos, dir, (float)LOOP_DT);
                ada_yaw = controller_facing_yaw(dir);
                collide_with_market(&market, &ada_pos.x, &ada_pos.z);
            }
```

**Done when** walking into any stall stops Ada at its face, walking diagonally into a wall slides her along it, and corners let her round them — the camera follows throughout, since the camera target reads the corrected position.

## Your project so far
<!-- bite: ab67983a-ae9f-4ed9-a266-5d4fa6b103d1 -->

```text
market-maze-raylib/
├── Makefile          ← collide3d.c joined SOURCES
├── main.c            ← Ada collides: push-out after every walk step
├── collide3d.h, collide3d.c
└── test_collide3d.c
```

## Common pitfalls
<!-- bite: 9d91c3df-4522-4829-8746-a0e4c1930465 -->

1. **Checking every stall every step.** 63 boxes is survivable; the 3 × 3 neighbourhood is the habit to build, and it's exact: a circle in one cell can only reach its neighbours. ([[game-development/libraries/raylib/30-the-3d-frame-budget|Lesson 30]] meets the general version: broad phase first, narrow phase second.)
2. **Colliding before walking.** Push-out after the move corrects *this* step's overlap. Before, you'd correct last frame's and draw Ada inside the wall for one frame — visible as jitter against faces.
3. **Using the cell centre as the wall.** Stalls are drawn 1.8 m in 2 m cells; the collision box is the whole cell. That is deliberate — the 10 cm gap all round is elbow room, and it means the drawn stall never quite touches Ada. Shrink `collide_cell_box` if you want it tight; don't shrink the radius and call it the same thing.
4. **Expecting push-out to handle tunnels.** At 4 m/s in 1/60 s steps she moves 0.0667 m a step — far less than her radius. Teleport her (or raise the speed a hundredfold) and the inside-the-box case is real. Step size vs radius is the whole tunnelling question, and the core subject's tunnelling picture is the general warning.

## Check your understanding
<!-- bite: 478fd715-d5c1-42bd-b075-d772ba3583f8 -->

1. <!-- q: exact id="be51177e" answer="3.6" tolerance="0.0001" -->
   The box (4, 4)–(6, 6) is ahead of Ada. Her centre ends a step at (3.7, 5.0), radius 0.4. After push-out, what is her x coordinate?

   <details><summary>Answer</summary>

   **Formula:** wall − radius on the approach axis. **What we know:** nearest point is (4, 5), distance 0.3 < 0.4, so she is stretched back along −x to 0.4 from the wall: $4 - 0.4 = \mathbf{3.6}$. Asserted in `test_collide3d.c`.

   </details>

2. <!-- q: exact id="0ba223cc" answer="3.7172" tolerance="0.001" -->
   Same box and radius. Her centre is at (3.8, 3.8), diagonal to the corner (4, 4). What is her x after push-out?

   <details><summary>Answer</summary>

   The centre is $\sqrt{0.2^2 + 0.2^2} \approx 0.2828$ from the corner; stretching that diagonal to 0.4 moves each coordinate out by $0.2 \times (0.4/0.2828 - 1) \approx 0.0828$: $3.8 - 0.0828 = \mathbf{3.7172}$.

   </details>

3. <!-- q: mcq id="dca5f944" -->
   Ada walks diagonally into a flat wall face. What does push-out do to her along-wall movement?

   - [ ] it removes the whole step — she stops dead against the wall
   - [x] it removes only the into-wall part; the along-wall part survives, so she slides
   - [ ] it reflects her velocity, so she bounces off

   <details><summary>Answer</summary>

   Push-out moves the centre along the centre-to-nearest vector, which face-on is purely perpendicular to the wall. The tangential part of the step is untouched — that is exactly the test's "sliding keeps z at 5.3" case, and why no separate slide code exists.

   </details>

## Before moving on
<!-- bite: cfbcc0e3-d23c-48f1-903e-a866c75c4cae -->

You're done when Ada is solid: faces stop her, walls slide her, corners round her — and you can say why the inside-the-box case can't bite at this speed and step size.

**Next:** [[game-development/libraries/raylib/27-crates-with-your-own-physics|Crates with Your Own Physics]] — stalls stand still, so push-out was enough. Crates fall, bounce and get shoved: they need actual simulation, written by hand.

## About this lesson
<!-- bite: e6083845-aba4-4721-96da-76e13151e35e -->

- **Not run yet:** the test and the walking-into-walls are yours to run (`gcc ... test_collide3d.c`, then `make` and hold W into a stall). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** every push-out number is asserted by `test_collide3d.c` (and by `scripts/diagrams/gamedev3d.py` for the shared push-out picture).
- **Written:** 2026-12-12.
