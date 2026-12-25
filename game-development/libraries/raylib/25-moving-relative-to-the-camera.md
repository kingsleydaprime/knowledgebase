---
id: 0a4ce339-770f-4109-910f-08ff5c0abc52
---

# Moving Relative to the Camera

**Camera-relative movement turns the player's keys into directions measured from where the camera faces, not from the map.**

## Before you start
<!-- bite: abb162ac-10ee-4fdd-8783-2cbcab34ae0b -->

You have [[game-development/libraries/raylib/24-a-third-person-camera|A Third-Person Camera]]: a follow camera with a yaw you turn by hand. Read [[game-development/22-3d-cameras-and-character-controllers|3D Cameras and Character Controllers]] — why movement must be relative to the camera, and turning to face the way you walk.

After this lesson you will be able to:

- turn WASD into a world direction for any camera yaw, in `controller3d.c`;
- walk Ada at 4 m/s in fixed steps, diagonally no faster than straight;
- face Ada the way she walks, with a nose that shows it.

## What camera-relative movement is
<!-- bite: ec5b2af5-9805-442e-b6a4-7d08d9f14f06 -->

Turn the camera 90 degrees with Q, then press W. Should Ada walk north on the map, or away from you on the screen?

## Terms used in this lesson
<!-- bite: 98577dc5-938a-4ccd-81c4-08e877258a9f -->

1. **Camera-relative**: Camera-relative movement means the keys mean directions *on screen* — W is away from the camera, D is to its right — whatever the camera's yaw. The map doesn't care which way is north; the player does.
2. **Forward/right of a yaw**: At yaw 0 the camera looks along −z and its right is +x. Turning the yaw rotates both compass directions by the same angle (`vec3_forward_of`/`vec3_right_of`, [[game-development/libraries/raylib/21-transforms-with-raymath|lesson 21]]).
3. **Facing yaw**: The yaw that turns a model built facing −z to face along a direction: $\text{atan2}(-x, -z)$ in degrees. Facing +x is yaw −90; facing −z is yaw 0.
4. **Normalised diagonal**: W+D unnormalised is $(\sqrt2)$ times too fast — the vector (0.7071, 0, −0.7071) is the fix: same direction, unit length.

## Where we stopped
<!-- bite: 891be267-3818-47d4-a363-4266be01074a -->

A follow camera behind a standing Ada. Pressing W does nothing; Q/E only swing the view.

## Step 1: the controller module
<!-- bite: e91bc2bf-c611-47ab-83c9-a77a25b7edf2 -->

Make `controller3d.h`:

```c
#ifndef CONTROLLER3D_H
#define CONTROLLER3D_H

#include "space3d.h"

/* Keys into a direction relative to the camera, one step of walking, and which way Ada faces. */

#define WALK_SPEED 4.0f           /* m/s */

/* ix: +1 right (D), -1 left (A). iz: +1 forward (W), -1 back (S).
   At yaw 0 the camera looks along -z and its right is +x. Normalised, so diagonals aren't faster. */
Vec3 controller_move_direction(int ix, int iz, float camera_yaw_degrees);

/* One fixed step of walking: the position, moved along dir at WALK_SPEED. */
Vec3 controller_walk(Vec3 pos, Vec3 dir, float dt);

/* The yaw, in degrees, that turns a model facing -z to face along dir. */
float controller_facing_yaw(Vec3 dir);

#endif
```

and `controller3d.c`:

```c
#include <math.h>
#include "controller3d.h"

#define CONTROLLER_PI 3.14159265358979323846

Vec3 controller_move_direction(int ix, int iz, float camera_yaw_degrees) {
    Vec3 f = vec3_forward_of(camera_yaw_degrees);
    Vec3 r = vec3_right_of(camera_yaw_degrees);
    Vec3 v = vec3_make(r.x * ix + f.x * iz, 0.0f, r.z * ix + f.z * iz);
    return vec3_normalize(v);
}

Vec3 controller_walk(Vec3 pos, Vec3 dir, float dt) {
    return vec3_make(pos.x + dir.x * WALK_SPEED * dt, pos.y, pos.z + dir.z * WALK_SPEED * dt);
}

float controller_facing_yaw(Vec3 dir) {
    return atan2f(-dir.x, -dir.z) * 180.0f / (float)CONTROLLER_PI;
}
```

The whole idea is one sentence: *right × ix + forward × iz*, then normalise. No keys gives the zero vector, and `vec3_normalize` makes that safe ([[game-development/libraries/raylib/21-transforms-with-raymath|lesson 21]]'s pitfall, paying rent).

![Camera-relative movement: the same keys, turned with the camera — W is always away from you](../../images/gd3-camera-relative.svg)

Add both files to the Makefile.

## Step 2: test it
<!-- bite: 42e80f25-6724-46c8-b207-8135e2cbf75d -->

Make `test_controller3d.c`:

```c
#include <math.h>
#include <stdio.h>
#include "controller3d.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static int close3(Vec3 a, Vec3 b) {
    return fabsf(a.x - b.x) < 0.001f && fabsf(a.y - b.y) < 0.001f && fabsf(a.z - b.z) < 0.001f;
}

int main(void) {
    /* At yaw 0: W is -z, D is +x, like the Three.js subject. */
    expect(close3(controller_move_direction(0, 1, 0.0f), vec3_make(0.0f, 0.0f, -1.0f)), "W at yaw 0 is -z");
    expect(close3(controller_move_direction(1, 0, 0.0f), vec3_make(1.0f, 0.0f, 0.0f)), "D at yaw 0 is +x");
    expect(close3(controller_move_direction(0, -1, 0.0f), vec3_make(0.0f, 0.0f, 1.0f)), "S at yaw 0 is +z");

    /* Turn the camera 90 degrees and the same keys point somewhere else. */
    expect(close3(controller_move_direction(0, 1, 90.0f), vec3_make(-1.0f, 0.0f, 0.0f)), "W at yaw 90 is -x");
    expect(close3(controller_move_direction(1, 0, 90.0f), vec3_make(0.0f, 0.0f, -1.0f)), "D at yaw 90 is -z");
    expect(close3(controller_move_direction(-1, 0, 90.0f), vec3_make(0.0f, 0.0f, 1.0f)), "A at yaw 90 is +z");

    /* Diagonals are normalised: W+D is unit length, not sqrt(2) faster. */
    Vec3 diag = controller_move_direction(1, 1, 0.0f);
    expect(fabsf(vec3_length(diag) - 1.0f) < 0.001f, "a diagonal direction is still unit length");
    expect(close3(diag, vec3_make(0.7071f, 0.0f, -0.7071f)), "W+D at yaw 0 is (0.7071, 0, -0.7071)");

    /* No keys, no direction (and no divide by zero in normalize). */
    expect(close3(controller_move_direction(0, 0, 0.0f), vec3_make(0.0f, 0.0f, 0.0f)), "no keys is no direction");

    /* Walking: 4 m/s for one 1/60 s step is 0.0667 m, diagonals included. */
    Vec3 pos = vec3_make(3.0f, 0.0f, 3.0f);
    Vec3 fwd = controller_move_direction(0, 1, 0.0f);
    expect(close3(controller_walk(pos, fwd, 1.0f / 60.0f), vec3_make(3.0f, 0.0f, 2.9333f)),
           "one W step at yaw 0 lands at (3, 0, 2.9333)");
    expect(fabsf(WALK_SPEED * (1.0f / 60.0f) - 0.0667f) < 0.0001f, "4 m/s for 1/60 s is 0.0667 m");

    /* Facing: the yaw that turns a -z-facing model along a direction. */
    expect(fabsf(controller_facing_yaw(vec3_make(1.0f, 0.0f, 0.0f)) + 90.0f) < 0.001f,
           "facing +x is yaw -90");
    expect(fabsf(controller_facing_yaw(vec3_make(0.0f, 0.0f, -1.0f))) < 0.001f, "facing -z is yaw 0");
    expect(fabsf(fabsf(controller_facing_yaw(vec3_make(0.0f, 0.0f, 1.0f))) - 180.0f) < 0.001f,
           "facing +z is yaw 180 (atan2 of -0 gives -180, the same turn)");

    if (failures == 0) printf("all controller3d tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_controller3d.c controller3d.c space3d.c -o test_controller3d -lm
./test_controller3d
```

**Done when** it prints `all controller3d tests passed`. (One wart the test documents: facing +z comes out as −180, because `atan2(-0, -1)` is −π. Same turn, different sign — harmless for a rotation, and the test says so.)

## Step 3: walk her, and turn her nose with her
<!-- bite: 70800bb4-6f2e-49bb-a4a4-4957c11d6a78 -->

In `main.c`: `#include "controller3d.h"`, declare `float ada_yaw = 0.0f;` beside `ada_pos`, and make Ada a lit model next to the other `lit_model` calls:

```c
    Model ada_model = lit_model(GenMeshCube(0.6f, 1.2f, 0.6f), ADA_COLOUR, light_shader);
```

Replace the step loop's camera-only input with movement (the arrow keys join Q/E as camera turners):

```c
            if (IsKeyDown(KEY_Q) || IsKeyDown(KEY_LEFT)) cam_yaw -= 90.0f * (float)LOOP_DT;
            if (IsKeyDown(KEY_E) || IsKeyDown(KEY_RIGHT)) cam_yaw += 90.0f * (float)LOOP_DT;
            /* WASD relative to the camera. No colliding yet: she walks through stalls until lesson 26. */
            int ix = (IsKeyDown(KEY_D) ? 1 : 0) - (IsKeyDown(KEY_A) ? 1 : 0);
            int iz = (IsKeyDown(KEY_W) ? 1 : 0) - (IsKeyDown(KEY_S) ? 1 : 0);
            Vec3 dir = controller_move_direction(ix, iz, cam_yaw);
            if (dir.x != 0.0f || dir.z != 0.0f) {
                ada_pos = controller_walk(ada_pos, dir, (float)LOOP_DT);
                ada_yaw = controller_facing_yaw(dir);
            }
```

And replace Ada's drawn cube with the model turned by `ada_yaw`, plus a small nose cube placed by [[game-development/libraries/raylib/21-transforms-with-raymath|lesson 21]]'s parent sum so you can *see* facing:

```c
        /* Ada, turned to face the way she walks; the small cube is her front, placed by lesson 21's sum. */
        DrawModelEx(ada_model, (Vector3){ada_pos.x, 0.6f, ada_pos.z}, (Vector3){0.0f, 1.0f, 0.0f},
                    ada_yaw, (Vector3){1.0f, 1.0f, 1.0f}, WHITE);
        Vec3 nose = vec3_to_world(vec3_make(0.0f, 0.95f, -0.38f), ada_pos, ada_yaw, 1.0f);
        DrawCubeV(to_raylib(nose), (Vector3){0.3f, 0.3f, 0.15f}, AWNING);
```

Add `UnloadModel(ada_model);` with the other unloads.

**Done when** W walks Ada away from the camera, Q/E swing the camera and W now walks her the new "away", D strafes screen-right at any yaw, W+D is no faster than W alone, and her nose always points where she's going. She walks through stalls like a ghost for exactly one lesson — colliding is next.

## Your project so far
<!-- bite: 74d23c16-c30e-447b-a6bd-bc3dd13cd86a -->

```text
market-maze-raylib/
├── Makefile          ← controller3d.c joined SOURCES
├── main.c            ← WASD walks her, camera-relative; she faces her walk
├── controller3d.h, controller3d.c
└── test_controller3d.c
```

## Common pitfalls
<!-- bite: 067ad48c-4325-4859-849d-f1de9f858e91 -->

1. **World-aligned WASD.** `W = -z` always feels broken the moment the camera turns. The keys must go through `controller_move_direction(ix, iz, cam_yaw)` — the yaw is an argument, not a constant.
2. **The $\sqrt2$ diagonal.** Forgetting `vec3_normalize` makes W+D 41% faster. Players find that exploit in minutes; the test's unit-length check is the lock.
3. **Facing from the keys, not the direction.** Facing yaw must come from the resulting world direction (`controller_facing_yaw(dir)`), or she faces screen-up while walking screen-left after a camera turn.
4. **A model with no front.** A plain cube turned by any yaw looks identical — if you can't tell which way she's facing, add the nose (or any asymmetrical part) before debugging the angle.

## Check your understanding
<!-- bite: aebc5027-6824-4353-934e-796c84b3ef3f -->

1. <!-- q: exact id="79876894" answer="2.9333" tolerance="0.001" -->
   Ada is at (3, 0, 3), camera yaw 0. She holds W for one 1/60 s step at 4 m/s. What is her new z coordinate?

   <details><summary>Answer</summary>

   **Formula:** $z + \text{dir}_z \times 4 \times \frac1{60}$. **What we know:** W at yaw 0 is −z, and $4/60 = 0.0667$, so $3 - 0.0667 = \mathbf{2.9333}$. Asserted in `test_controller3d.c`.

   </details>

2. <!-- q: exact id="d58ed0d3" answer="-90" tolerance="0.001" -->
   Ada walks along +x. What facing yaw turns her −z-facing model to match?

   <details><summary>Answer</summary>

   $\text{atan2}(-1, -0) = -90°$. **−90** — the minus sign is not a typo; turning −90 about y swings −z onto +x.

   </details>

3. <!-- q: mcq id="a79bdf70" -->
   Why must `controller_move_direction` normalise its result?

   - [ ] so the walk speed becomes 1 m/s
   - [x] so a diagonal (W+D) travels at the same 4 m/s as a straight line, not √2 times faster
   - [ ] so the zero vector cannot happen

   <details><summary>Answer</summary>

   Right × 1 + forward × 1 has length √2; times WALK_SPEED that is 5.66 m/s diagonally. Normalising keeps the *direction* and restores unit length — and separately, `vec3_normalize` returning zero for the zero vector is what makes "no keys" safe.

   </details>

## Before moving on
<!-- bite: fbf604ad-c3d5-4da5-bb4e-85c0d2f888bc -->

You're done when W always means "away from you" at every camera yaw, diagonals aren't faster, and her nose points along her walk.

**Next:** [[game-development/libraries/raylib/26-colliding-with-stalls|Colliding with Stalls]] — she walks through stalls like a ghost today. A circle pushed out of boxes makes her solid.

## About this lesson
<!-- bite: e21f7e72-d70b-4e63-9e82-cdc40536a4db -->

- **Not run yet:** the test and the walking are yours to run (`gcc ... test_controller3d.c`, then `make` and hold W, then Q and W again). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** every direction, step and facing number is asserted by `test_controller3d.c`.
- **Written:** 2026-12-12.
