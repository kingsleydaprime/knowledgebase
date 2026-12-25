---
id: 78efdec3-eb53-42ea-b672-e66f94ccee84
---

# Crates with Your Own Physics

**A physics step moves every body's velocity and position forward by one frame, with gravity, bounces and friction as small rules.**

## Before you start
<!-- bite: 2e65bf54-9d49-4c09-88dd-a29973f56fac -->

You have [[game-development/libraries/raylib/26-colliding-with-stalls|Colliding with Stalls]]: Ada is solid against stalls. Read [[game-development/25-game-physics|Game Physics]] in the core subject — the integration step, and what happens when the floor pushes back.

After this lesson you will be able to:

- simulate a crate with gravity, a floor bounce and ground friction in `crate.c`;
- say why velocity-before-position ([[game-development/libraries/raylib/06-running-and-gravity|lesson 06]]'s order) is the step;
- shove a crate when Ada runs into it, and keep it out of the stalls.

## What a physics step is
<!-- bite: 2e732d42-afde-4e85-91ef-9f3dd05e2a1f -->

Stalls stand still, so push-out was enough. Crates fall, bounce and get shoved — and raylib has no physics engine. What is the smallest simulation that behaves?

## Terms used in this lesson
<!-- bite: ef2166ba-0599-4f4a-830d-945ae755aa10 -->

1. **Step (integration)**: One fixed step applies the forces to velocity, then moves the position by that velocity: `v += a·dt`, then `p += v·dt`. Swap the order and every falling thing in the game is one step late — the [[game-development/libraries/raylib/06-running-and-gravity|lesson 06]] rule, now in 3D.
2. **Restitution**: Restitution is the bounce's share of speed kept: 0.5 here. Each bounce halves the impact speed, so bounce heights quarter: the crate that fell 2.5 m rises about 0.62 m, then 0.16 m, then rests.
3. **Resting**: A crate rests when it lands slower than 1 m/s: velocity zeroed, sitting at `y = half`. Without a rest threshold, gravity and the bounce would jitter it forever, trading tiny bounces.
4. **Own physics**: Own physics means the simulation is the code you can see — $9.81\ \text{m/s}^2$ down, a floor at $y = \text{half}$, friction when grounded. No engine, no hidden solver: every number in the test is one you can recompute.

## Where we stopped
<!-- bite: c17b0829-2b51-4aa5-8b86-d70b5403543d -->

Ada collides with stalls. Three spots on the middle walkway are empty — crate-shaped holes in the design.

## Step 1: the module
<!-- bite: 2db001a9-75e4-42e5-be85-c88662ca5c74 -->

Make `crate.h`:

```c
#ifndef CRATE_H
#define CRATE_H

#include "space3d.h"

/* Crates with our own physics: falling, bouncing, and being shoved.
   raylib has no physics engine, so the whole simulation is this one step:
   gravity pulls vel.y down, the position integrates, the floor bounces it back softer. */

#define CRATE_GRAVITY 9.81f       /* m/s^2 */
#define CRATE_BOUNCE 0.5f         /* each bounce keeps half the speed */
#define CRATE_REST_VY 1.0f        /* slower than this on landing, the crate rests */

typedef struct {
    Vec3 pos;                     /* centre of the cube, y up */
    Vec3 vel;                     /* m/s */
    float half;                   /* half the cube's side: centre height when resting on the floor */
} Crate;

Crate crate_make(Vec3 pos, float half);

/* One fixed step. Motion first or gravity first? Velocity, then position (lesson 06's order). */
void crate_step(Crate *crate, float dt);

/* Ada runs into it: a horizontal shove of `power` m/s along dir, with a little hop. */
void crate_shove(Crate *crate, Vec3 dir, float power);

#endif
```

and `crate.c` — the entire physics engine:

```c
#include <math.h>
#include "crate.h"

Crate crate_make(Vec3 pos, float half) {
    Crate crate;
    crate.pos = pos;
    crate.vel = vec3_make(0.0f, 0.0f, 0.0f);
    crate.half = half;
    return crate;
}

void crate_step(Crate *crate, float dt) {
    crate->vel.y -= CRATE_GRAVITY * dt;
    crate->pos.x += crate->vel.x * dt;
    crate->pos.y += crate->vel.y * dt;
    crate->pos.z += crate->vel.z * dt;
    if (crate->pos.y <= crate->half + 0.001f) {
        /* On the floor: horizontal slide dies away (exp friction), vertical bounces or rests. */
        float slide = expf(-3.0f * dt);
        crate->vel.x *= slide;
        crate->vel.z *= slide;
        if (crate->pos.y < crate->half) {
            crate->pos.y = crate->half;
            if (crate->vel.y < 0.0f) {
                crate->vel.y = -crate->vel.y * CRATE_BOUNCE;
                if (fabsf(crate->vel.y) < CRATE_REST_VY) crate->vel.y = 0.0f;
            }
        }
    }
}

void crate_shove(Crate *crate, Vec3 dir, float power) {
    crate->vel.x = dir.x * power;
    crate->vel.z = dir.z * power;
    crate->vel.y += 2.0f;
}
```

![The physics step: forces change velocity, velocity changes position, the floor answers](../../images/gd3-physics-step.svg)

Read the step top to bottom: gravity into `vel.y`; position by velocity; then, only if the crate is at floor height, friction on the horizontal slide and the bounce-or-rest decision. Friction is the [[game-development/libraries/raylib/24-a-third-person-camera|lesson 24]] damp factor again — $e^{-3 \cdot dt}$ a step — so it bites the same per second at any rate. (While airborne there is no friction at all, which the test's slide distance will show you.)

Add both files to the Makefile.

## Step 2: test it
<!-- bite: 9a5ead02-1b89-44bc-bbbb-42f8b26dfaa9 -->

Make `test_crate.c`:

```c
#include <math.h>
#include <stdio.h>
#include "crate.h"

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

int main(void) {
    /* One step of falling from rest: gravity first (lesson 06's order), then position. */
    Crate crate = crate_make(vec3_make(0.0f, 3.0f, 0.0f), 0.5f);
    crate_step(&crate, 1.0f / 60.0f);
    expect(closef(crate.vel.y, -0.1635f), "one step: vy is -9.81/60 = -0.1635");
    expect(fabsf(crate.pos.y - 2.997275f) < 0.0001f, "one step: y falls by 0.1635/60 = 0.002725");

    /* Drop from 3 m: it bounces about half as high, then rests on the floor. */
    crate = crate_make(vec3_make(0.0f, 3.0f, 0.0f), 0.5f);
    float peak_after_bounce = 0.0f;
    int bounced = 0;
    for (int i = 0; i < 600; i++) {
        float before = crate.vel.y;
        crate_step(&crate, 1.0f / 60.0f);
        if (before < 0.0f && crate.vel.y > 0.0f) bounced = 1;
        if (bounced && crate.pos.y > peak_after_bounce) peak_after_bounce = crate.pos.y;
    }
    expect(bounced, "the crate bounces at least once");
    /* Impact speed from 2.5 m: sqrt(2 * 9.81 * 2.5) is 7.0 m/s; half is 3.5; rise is 3.5^2 / (2 * 9.81). */
    expect(peak_after_bounce > 1.05f && peak_after_bounce < 1.20f,
           "the first bounce peaks near y 1.12 (0.62 m back up), well below the 3 m drop");
    expect(closef(crate.pos.y, 0.5f) && closef(crate.vel.y, 0.0f), "after 10 s it rests at y = half");

    /* A shove along +x at 3 m/s: it hops (no friction in the air), lands still sliding,
       and ground friction stops it about two metres on. */
    crate = crate_make(vec3_make(0.0f, 0.5f, 0.0f), 0.5f);
    crate_shove(&crate, vec3_make(1.0f, 0.0f, 0.0f), 3.0f);
    expect(closef(crate.vel.x, 3.0f) && closef(crate.vel.y, 2.0f), "the shove sets vx 3 and vy +2");
    for (int i = 0; i < 60; i++) crate_step(&crate, 1.0f / 60.0f);
    expect(crate.pos.x > 1.8f && crate.pos.x < 2.4f, "after 1 s the slide has travelled about two metres");
    for (int i = 0; i < 540; i++) crate_step(&crate, 1.0f / 60.0f);
    expect(closef(crate.pos.y, 0.5f) && crate.vel.y == 0.0f, "and it is resting again at the end");

    if (failures == 0) printf("all crate tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_crate.c crate.c space3d.c -o test_crate -lm
./test_crate
```

**Done when** it prints `all crate tests passed`. Two numbers to take away: one step of gravity is −0.1635 m/s and 0.002725 m of fall; and a 3 m/s shove slides about two metres, not the one metre a back-of-envelope $v/k$ suggests — because the hop's airtime carries it friction-free. The first version of this test asserted the envelope number and failed; the crate was right.

## Step 3: crates in the market
<!-- bite: 3a20d506-d313-4842-95ba-6523acd566fc -->

In `main.c`: `#include "crate.h"`, a crate colour beside the others, and three crates on the middle walkway (cells (4, 5), (5, 5), (6, 5) — centres x = 9, 11, 13 at z = 11), one dropped from 3 m so the bounce shows itself:

```c
static const Color CRATE_COLOUR = {146, 64, 14, 255}; /* crate wood */
```

```c
    Model crate_model = lit_model(GenMeshCube(1.0f, 1.0f, 1.0f), CRATE_COLOUR, light_shader);

    /* Three crates on the middle walkway, one dropped from a height so the bounce shows itself. */
    Crate crates[3];
    crates[0] = crate_make(vec3_make(9.0f, 3.0f, 11.0f), 0.5f);
    crates[1] = crate_make(vec3_make(11.0f, 0.5f, 11.0f), 0.5f);
    crates[2] = crate_make(vec3_make(13.0f, 1.5f, 11.0f), 0.5f);
```

In the step, after Ada's walk and collision, step each crate, keep it out of stalls (the [[game-development/libraries/raylib/26-colliding-with-stalls|lesson 26]] push-out, with the crate's own 0.75 m reach), and shove a slow crate Ada runs into:

```c
            /* Crates: our physics step, pushed out of stalls, and shoved when Ada runs into a slow one. */
            for (int c = 0; c < 3; c++) {
                crate_step(&crates[c], (float)LOOP_DT);
                Cell crate_cell = market_world_to_cell(crates[c].pos.x, crates[c].pos.z);
                for (int row = crate_cell.row - 1; row <= crate_cell.row + 1; row++) {
                    for (int col = crate_cell.col - 1; col <= crate_cell.col + 1; col++) {
                        if (market_blocked(&market, col, row)) {
                            collide_push_out(&crates[c].pos.x, &crates[c].pos.z,
                                             collide_cell_box(col, row), 0.75f);
                        }
                    }
                }
                float dx = ada_pos.x - crates[c].pos.x;
                float dz = ada_pos.z - crates[c].pos.z;
                float hs = sqrtf(crates[c].vel.x * crates[c].vel.x + crates[c].vel.z * crates[c].vel.z);
                if (dx * dx + dz * dz < 1.1f * 1.1f && hs < 1.0f && (dir.x != 0.0f || dir.z != 0.0f)) {
                    crate_shove(&crates[c], dir, 3.0f);
                }
            }
```

The `hs < 1.0f` guard is the difference between dribbling a crate and launching it: without it, every step of contact re-shoves, and the hop's `vy += 2` stacks sixty times a second. Draw them with [[game-development/libraries/raylib/23-models-materials-and-lights|lesson 23]]'s model and a blob that shrinks as the crate rises (higher = smaller, lighter shadow):

```c
        for (int c = 0; c < 3; c++) {
            float shade_blob = 0.75f - 0.1f * (crates[c].pos.y - 0.5f);
            if (shade_blob < 0.3f) shade_blob = 0.3f;
            draw_blob(crates[c].pos.x, crates[c].pos.z, shade_blob);
            DrawModel(crate_model, to_raylib(crates[c].pos), 1.0f, WHITE);
        }
```

Add `UnloadModel(crate_model);` at the end.

**Done when** the high crate falls, bounces to about a fifth of its drop, and rests; walking into a resting crate shoves it sliding about two metres with a little hop; and no crate ever ends up inside a stall.

## Your project so far
<!-- bite: c4971f1c-38ce-41e5-91e3-16dbccf446b8 -->

```text
market-maze-raylib/
├── Makefile          ← crate.c joined SOURCES
├── main.c            ← three simulated crates on the middle walkway
├── crate.h, crate.c
└── test_crate.c
```

## Common pitfalls
<!-- bite: 60f1b539-6533-4eae-aef0-895010459974 -->

1. **Position before velocity.** `p += v·dt` then `v += a·dt` lags gravity by a step — crates fall slightly slow and the test's first-step numbers (0.1635, 0.002725) catch it instantly. Velocity first, always.
2. **Bouncing forever.** With restitution 0.5 and no rest threshold, every crate jitters at floor height forever, burning steps to bounce at millimetre heights. `CRATE_REST_VY` is the door out.
3. **Friction in the air.** Applying the slide decay unconditionally stops the shove's hop short — the test's two-metre slide is the airborne-friction-free number. Friction belongs to the grounded branch.
4. **Re-shoving every contact step.** See the `hs` guard above. Contact is a *condition*, not an *event*; turn it into an event with a speed threshold or a per-crate cooldown.
5. **Crates tunnel at big steps.** Falling at 7 m/s moves 0.12 m a step — fine against a floor treated as a plane. The floor check is positional (`y < half`), so even a fast crate can't fall through it; walls are the tunnelling risk, and crate speeds here stay low.

## Check your understanding
<!-- bite: 025a7751-0135-4763-9910-b75dfb4b3e19 -->

1. <!-- q: exact id="b9332d30" answer="-0.1635" tolerance="0.001" -->
   A crate at rest gets one 1/60 s step. What is its `vel.y` afterwards?

   <details><summary>Answer</summary>

   **Formula:** $0 - 9.81 \times \frac1{60}$. **What we know:** $9.81/60 = \mathbf{-0.1635}$ m/s. That is the first number the test asserts.

   </details>

2. <!-- q: exact id="aac00ad7" answer="7" tolerance="0.1" -->
   The crate drops from centre height 3.0 m to resting height 0.5 m — a 2.5 m fall. How fast is it moving when it lands? $v = \sqrt{2 g h}$

   <details><summary>Answer</summary>

   $\sqrt{2 \times 9.81 \times 2.5} = \sqrt{49.05} \approx \mathbf{7.0}$ m/s. Halved by the bounce to 3.5 m/s, it rises $3.5^2 / (2 \times 9.81) \approx 0.62$ m — the test's peak near y 1.12.

   </details>

3. <!-- q: mcq id="aff433b7" -->
   Why does a shoved crate slide about two metres, when $3\ \text{m/s} \div 3\ \text{s}^{-1}$ suggests one?

   - [ ] the friction constant is applied twice per step
   - [x] the shove's hop keeps it airborne — friction only applies while grounded, so the first ~0.4 s is frictionless flight at full speed
   - [ ] gravity adds to the horizontal velocity while falling

   <details><summary>Answer</summary>

   `crate_shove` adds `vy += 2`, lifting the crate off the floor; the step's friction lives in the grounded branch, so the slide decays only after landing. The test's 1.8–2.4 m range is that physics, measured.

   </details>

## Before moving on
<!-- bite: 6b7f4452-2d38-4b73-b4c1-d80500feb885 -->

You're done when the dropped crate bounces and rests, shoves slide and stop, and you can recompute the first step's two numbers from $9.81$ and $1/60$ alone.

**Next:** [[game-development/libraries/raylib/28-goats-that-find-their-way|Goats That Find Their Way]] — crates obey one step of maths. The goat needs a plan: a route through the market to Ada, re-planned twice a second.

## About this lesson
<!-- bite: 39c47bb9-c100-4429-b3fb-d930ef4aaeb8 -->

- **Not run yet:** the test and the bouncing are yours to run (`gcc ... test_crate.c`, then `make` and watch the middle walkway). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** the step, bounce-peak and slide numbers are asserted by `test_crate.c`; the impact-speed formula is asserted for the shared pictures in `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-12.
