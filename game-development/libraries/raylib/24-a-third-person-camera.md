---
id: ee1b4ebe-d1ed-48dd-8e02-0ea17f275238
---

# A Third-Person Camera

**A third-person camera follows behind and above the character, and orbits round it when the player turns it.**

## Before you start
<!-- bite: b1b16dae-84e0-4da3-bba5-7931c1ef9546 -->

You have [[game-development/libraries/raylib/23-models-materials-and-lights|Models, Materials and Lights]]: a lit market seen from above. Read [[game-development/22-3d-cameras-and-character-controllers|3D Cameras and Character Controllers]] in the core subject — the follow camera and its easing, worked out once.

After this lesson you will be able to:

- place a camera 6 m behind Ada, 30 degrees up, from a yaw;
- ease the camera towards its target with a frame-rate-independent damp;
- turn the camera with Q/E while Ada stands still.

## What a third-person camera is
<!-- bite: f57d69bb-2778-490c-b52a-27facfe5f282 -->

The market is lit — but you're still watching it from a rooftop crane. When Ada walks, what does the camera do, and how does it turn?

## Terms used in this lesson
<!-- bite: 16fd3471-5308-4491-a379-8e02181ca896 -->

1. **Yaw**: the camera's heading around Ada, in degrees. Yaw 0 puts the camera south of her looking north (−z); yaw 90 puts it east looking west. [[game-development/libraries/raylib/25-moving-relative-to-the-camera|Lesson 25]]'s movement is relative to this yaw.
2. **Pitch**: the camera's tilt down, fixed here at 30 degrees — how far above Ada's feet the camera sits for its 6 m distance. $6 \sin 30° = 3$ m up, $6 \cos 30° = 5.196$ m back.
3. **Damp**: Damping is easing by a share of the remaining gap: each step closes a *fraction* of what's left, so the camera glides and settles instead of teleporting or oscillating. The share is $1 - e^{-k \cdot dt}$ — the same share per second at any frame rate.
4. **Look point**: the point the camera aims at: 1 m above Ada's feet, roughly her chest. Aiming at her feet would put the horizon at her head.

## Where we stopped
<!-- bite: 9ecbae0d-d177-4d5c-8fee-1985a751d8bc -->

The lit market from a fixed high camera at (12, 18, 27). Ada is a box at her start cell and doesn't move yet.

## Step 1: the follow module
<!-- bite: c84727ff-62d4-43c1-8e8a-f75061767361 -->

Make `follow3d.h`:

```c
#ifndef FOLLOW3D_H
#define FOLLOW3D_H

#include "space3d.h"

/* The follow camera: where it wants to sit behind Ada, and how it eases there. */

#define FOLLOW_DIST 6.0f          /* m from the look point */
#define FOLLOW_PITCH 30.0f        /* degrees, tilted down */
#define FOLLOW_LOOK_H 1.0f        /* the camera aims 1 m above Ada's feet */
#define FOLLOW_K 10.0f            /* stiffness: bigger catches up faster */

/* The point the camera looks at: just above Ada. */
Vec3 follow_look_point(Vec3 ada);

/* Where the camera wants to sit: back along the camera's own forward direction, and up. */
Vec3 follow_camera_target(Vec3 ada, float yaw_degrees);

/* The share of the gap to close in dt seconds: the same share per second at any frame rate. */
float follow_damp_factor(float k, float dt);

/* Ease `from` towards `to` by that share. */
Vec3 follow_damp(Vec3 from, Vec3 to, float k, float dt);

#endif
```

and `follow3d.c`:

```c
#include <math.h>
#include "follow3d.h"

Vec3 follow_look_point(Vec3 ada) {
    return vec3_make(ada.x, ada.y + FOLLOW_LOOK_H, ada.z);
}

Vec3 follow_camera_target(Vec3 ada, float yaw_degrees) {
    Vec3 look = follow_look_point(ada);
    float t = vec3_to_radians(yaw_degrees);
    float p = vec3_to_radians(FOLLOW_PITCH);
    float back = FOLLOW_DIST * cosf(p);
    return vec3_make(look.x + back * sinf(t),
                     look.y + FOLLOW_DIST * sinf(p),
                     look.z + back * cosf(t));
}

float follow_damp_factor(float k, float dt) {
    return 1.0f - expf(-k * dt);
}

Vec3 follow_damp(Vec3 from, Vec3 to, float k, float dt) {
    float s = follow_damp_factor(k, dt);
    return vec3_make(from.x + (to.x - from.x) * s,
                     from.y + (to.y - from.y) * s,
                     from.z + (to.z - from.z) * s);
}
```

Add both to the Makefile. Note where the camera sits: *back along the camera's own forward direction* — at yaw 0 forward is −z, so "back" is +z, and the camera sits at Ada's z + 5.196 looking north. One line of trig does the whole rig; no parent objects needed because there is no scene graph in raylib — the camera's transform *is* these numbers.

![The follow camera: 6 m back at 30 degrees, eased towards its target, always aiming 1 m above Ada's feet](../../images/gd3-follow-camera.svg)

## Step 2: test it
<!-- bite: dfb5e79e-2d6a-480f-a1f0-bddc6421ba54 -->

Make `test_follow3d.c`:

```c
#include <math.h>
#include <stdio.h>
#include "follow3d.h"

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
    Vec3 ada = vec3_make(3.0f, 0.0f, 3.0f);

    /* Where the camera wants to sit: 6 m back and up at 30 degrees, behind a yaw. */
    expect(close3(follow_look_point(ada), vec3_make(3.0f, 1.0f, 3.0f)), "the look point is 1 m up");
    expect(close3(follow_camera_target(ada, 0.0f), vec3_make(3.0f, 4.0f, 8.196f)),
           "at yaw 0 the camera sits at (3, 4, 8.196)");
    expect(close3(follow_camera_target(ada, 90.0f), vec3_make(8.196f, 4.0f, 3.0f)),
           "at yaw 90 the camera sits at (8.196, 4, 3)");
    expect(fabsf(6.0f * cosf(vec3_to_radians(30.0f)) - 5.196f) < 0.001f, "6 cos 30 degrees is 5.196");
    expect(fabsf(6.0f * sinf(vec3_to_radians(30.0f)) - 3.0f) < 0.001f, "6 sin 30 degrees is 3");

    /* Easing: one 1/60 s step closes this share of the gap. */
    float share = follow_damp_factor(10.0f, 1.0f / 60.0f);
    expect(fabsf(share - 0.1535f) < 0.0001f, "k=10 for 1/60 s closes 0.1535 of the gap");
    Vec3 from = vec3_make(0.0f, 0.0f, 0.0f);
    Vec3 to = vec3_make(2.0f, 0.0f, 0.0f);
    Vec3 moved = follow_damp(from, to, 10.0f, 1.0f / 60.0f);
    expect(fabsf(moved.x - 2.0f * share) < 0.001f, "one step moves 2 * 0.1535 = 0.307");

    /* The same after a whole second, at any frame rate: what is left is 2 * e^-10 either way. */
    float left60 = 2.0f;
    for (int i = 0; i < 60; i++) left60 *= (1.0f - follow_damp_factor(10.0f, 1.0f / 60.0f));
    float left144 = 2.0f;
    for (int i = 0; i < 144; i++) left144 *= (1.0f - follow_damp_factor(10.0f, 1.0f / 144.0f));
    expect(fabsf(left60 - left144) < 0.0001f, "60 steps and 144 steps leave the same gap after 1 s");
    expect(fabsf(left60 - 2.0f * expf(-10.0f)) < 0.0001f, "and what is left is 2 * e^-10, about 0.00009");

    if (failures == 0) printf("all follow3d tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_follow3d.c follow3d.c space3d.c -o test_follow3d -lm
./test_follow3d
```

**Done when** it prints `all follow3d tests passed` — including the 60-steps-versus-144-steps check: frame-rate independence is *proved*, not hoped.

## Step 3: put the rig on the camera
<!-- bite: 1ae589c2-97dd-47be-abd4-842bf27add57 -->

In `main.c`, `#include "follow3d.h"` and replace the fixed camera setup after `InitWindow`:

```c
    Camera3D camera = {0};
    camera.up = (Vector3){0.0f, 1.0f, 0.0f};
    camera.fovy = 60.0f;
    camera.projection = CAMERA_PERSPECTIVE;

    /* The follow rig: a yaw the player turns with Q/E, and a position eased towards its target.
       Ada stands at her start cell this lesson; lesson 25 walks her. */
    Vec3 ada_pos = market_cell_to_world(market.ada);
    float cam_yaw = 0.0f;
    Vec3 cam_pos = follow_camera_target(ada_pos, cam_yaw);
```

Ada's `ada_pos` now lives up here (delete the later local declaration where she was read from the map each frame). In the loop, turn the yaw in the fixed steps, then ease once per frame with the frame's own `dt` — `follow_damp_factor` is what makes "once per frame with a varying dt" equal to "every step":

```c
        int steps = loop_advance(&loop, GetFrameTime());
        for (int i = 0; i < steps; i++) {
            if (IsKeyDown(KEY_Q)) cam_yaw -= 90.0f * (float)LOOP_DT;
            if (IsKeyDown(KEY_E)) cam_yaw += 90.0f * (float)LOOP_DT;
        }
        /* Ease once per frame, with the frame's own dt: follow_damp_factor makes that the same
           at 60 Hz and 144 Hz, which the test proves. */
        cam_pos = follow_damp(cam_pos, follow_camera_target(ada_pos, cam_yaw), FOLLOW_K, GetFrameTime());
        camera.position = to_raylib(cam_pos);
        camera.target = to_raylib(follow_look_point(ada_pos));
```

(The `(void)loop_advance(...)` from [[game-development/libraries/raylib/22-the-market-as-a-grid|lesson 22]] goes away now that the steps are used.)

**Done when** the view drops from the crane to just behind Ada at her start cell, and holding Q or E swings the camera smoothly around her — easing into the new side, not snapping — while she stands still.

## Your project so far
<!-- bite: ff4a8ebf-9d18-452a-87c1-5393bb034206 -->

```text
market-maze-raylib/
├── Makefile          ← follow3d.c joined SOURCES
├── main.c            ← a follow camera behind Ada; Q/E turn it
├── follow3d.h, follow3d.c
└── test_follow3d.c
```

## Common pitfalls
<!-- bite: 1a92f21a-5211-4f7d-89af-b84c029278b4 -->

1. **`dt` per step where the frame is meant.** Easing inside the fixed steps with `LOOP_DT` also works, but easing per frame with `GetFrameTime()` is the point: the factor $1 - e^{-k \cdot dt}$ is correct for *any* dt, which a fixed-percentage lerp (`pos += (to-pos) * 0.1`) is not. At 144 Hz that lerp catches up 2.4× faster than at 60 Hz.
2. **Snapping `camera.position` to the target.** Then the easing numbers are decoration and turns whip. The damp *is* the camera feel.
3. **Aiming at Ada's feet.** The look point is 1 m up; aim at y = 0 and the camera pitches down steeply and the horizon cuts through her. `follow_look_point` exists so you change it in one place.
4. **Turning the yaw the wrong sign.** Q decreases yaw here. If yours feels backwards, flip the signs — but do it once, in the input lines, so [[game-development/libraries/raylib/25-moving-relative-to-the-camera|lesson 25]]'s movement-relative-to-camera maths stays consistent.

## Check your understanding
<!-- bite: 8b49a7cb-6f30-4441-b1e8-b127d2df7e8b -->

1. <!-- q: exact id="7d38b71e" answer="8.196" tolerance="0.01" -->
   Ada stands at (3, 0, 3) and the camera yaw is 0. What is the z coordinate of `follow_camera_target`?

   <details><summary>Answer</summary>

   **Formula:** Ada's z + 6 cos 30°. **What we know:** cos 30° ≈ 0.866, so 6 × 0.866 = 5.196 m back along +z from her look point at z = 3: **8.196**. (The target is (3, 4, 8.196); height is 1 + 6 sin 30° = 4.)

   </details>

2. <!-- q: exact id="8eb7c57b" answer="0.1535" tolerance="0.001" -->
   With stiffness k = 10, what share of the gap does one 1/60 s step close: $1 - e^{-10/60}$?

   <details><summary>Answer</summary>

   $e^{-1/6} \approx 0.8465$, so the share is $1 - 0.8465 = \mathbf{0.1535}$ — about a sixth of the gap per step, which is why k = 10 feels like a gentle glide and not a snap.

   </details>

3. <!-- q: mcq id="34cd242c" -->
   A 2 m gap closes by the damp factor every frame. After one second, a 60 Hz screen and a 144 Hz screen have closed…

   - [ ] more on the 144 Hz screen — it took more steps
   - [x] the same — what remains is $2e^{-10}$ either way, because each step multiplies the remainder by $e^{-k \cdot dt}$ and the exponents add up to the same second
   - [ ] the same only if the gap was small to start with

   <details><summary>Answer</summary>

   The test checks exactly this: 60 steps of 1/60 and 144 steps of 1/144 both leave $2e^{-10} \approx 0.00009$. A fixed-percentage lerp would *not* have this property — that's the whole reason for the exponential factor.

   </details>

## Before moving on
<!-- bite: 6a4a0c66-c3e8-4913-a256-6fed43913fe7 -->

You're done when Q/E swing the camera around a standing Ada and the motion settles instead of snapping.

**Next:** [[game-development/libraries/raylib/25-moving-relative-to-the-camera|Moving Relative to the Camera]] — now that the camera can turn, WASD has to mean "forward on screen", wherever the camera is.

## About this lesson
<!-- bite: c416ca0c-db6a-4bad-9928-4a09c89e8151 -->

- **Not run yet:** the test and the camera are yours to run (`gcc ... test_follow3d.c`, then `make` and hold Q). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** the target positions and damp shares are asserted by `test_follow3d.c` (and by `scripts/diagrams/gamedev3d.py` for the shared pictures).
- **Written:** 2026-12-12.
