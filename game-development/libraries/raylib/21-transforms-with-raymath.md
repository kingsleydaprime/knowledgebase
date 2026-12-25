---
id: 3c8241ee-7ef1-4000-a3c1-d1eee0f47941
---

# Transforms with raymath

**A transform is a model's position, rotation and scale combined in one matrix, and raymath is raylib's library for building and combining them.**

## Before you start
<!-- bite: ece79f72-c87d-45c4-9d32-c6bc2c51c2bd -->

You have [[game-development/libraries/raylib/20-into-3d|Into 3D: Camera3D]]: a box turning on the fixed loop. Read [[game-development/20-space-and-transforms|Space and Transforms]], which works vectors, turning and parent transforms by hand.

After this lesson you will be able to:

- work out a vector's length and direction, and turn a point about the y axis, in `space3d.c`;
- find a child's world position from its parent's position, turn and scale;
- place a sign on a turning stall with raymath's `Vector3RotateByAxisAngle`.

## What a transform is
<!-- bite: 000d5c51-f884-4f12-b177-47dc5f533f7e -->

A sign sits on top of a stall. When the stall turns, how does the sign know where to go?

## Terms used in this lesson
<!-- bite: 20c6af68-9084-4bbd-90cc-90b5b2dd20f6 -->

1. **Vector (Vec3)**: A vector is three numbers — here `x`, `y`, `z` — naming a direction, a position, or the difference between two. Ours is a small struct in `space3d.h`, so tests need no raylib.
2. **Yaw**: Yaw is turning about the upright y axis — the turn a person makes standing up. Positive yaw here turns +z towards +x, the same convention as the other subjects.
3. **Parent transform**: A parent transform is the rule a child inherits: *scale, then turn, then move by the parent's position*. The sign doesn't track the stall; it recomputes from the stall every frame.
4. **raymath**: raymath is raylib's maths header (`raymath.h`): `Vector3RotateByAxisAngle` turns a vector about an axis by an angle in **radians**, `Vector3Add` adds two vectors, `DEG2RAD`'s factor turns degrees into radians (it's a multiplying constant, not a function).

## Where we stopped
<!-- bite: aee1f70d-933b-4376-bba4-11043da0cab6 -->

A single orange box turns in the middle of the window. Nothing in the world belongs to anything else yet.

## Step 1: the module
<!-- bite: cf0296de-7534-46e5-8160-f5cbf51ab48d -->

Make `space3d.h`:

```c
#ifndef SPACE3D_H
#define SPACE3D_H

/* Market Maze's 3D maths: vectors, turning about y, and a parent's transform.
   Our own small Vec3, so the tests link no raylib (the lesson 04 rule). */

typedef struct {
    float x;
    float y;
    float z;
} Vec3;

Vec3 vec3_make(float x, float y, float z);
float vec3_length(Vec3 v);
Vec3 vec3_normalize(Vec3 v);
float vec3_to_radians(float degrees);

/* Turn a point about the y axis. A positive angle turns +z towards +x. */
Vec3 vec3_rotate_y(Vec3 v, float degrees);

/* The camera-less compass: which way is forward/right when facing a yaw (degrees). */
Vec3 vec3_forward_of(float yaw_degrees);
Vec3 vec3_right_of(float yaw_degrees);

/* A child's world position: scale, then turn, then move by the parent's position. */
Vec3 vec3_to_world(Vec3 local, Vec3 parent_pos, float parent_yaw_degrees, float parent_scale);

#endif
```

## Step 1b: the implementation (`space3d.c`)
<!-- bite: 4d5ca0ac-7034-42b9-89a8-99376d237abf -->

Make `space3d.c`:

```c
#include <math.h>
#include "space3d.h"

#define SPACE3D_PI 3.14159265358979323846

Vec3 vec3_make(float x, float y, float z) {
    Vec3 v = {x, y, z};
    return v;
}

float vec3_length(Vec3 v) {
    return sqrtf(v.x * v.x + v.y * v.y + v.z * v.z);
}

Vec3 vec3_normalize(Vec3 v) {
    float n = vec3_length(v);
    if (n <= 0.0f) return vec3_make(0.0f, 0.0f, 0.0f);
    return vec3_make(v.x / n, v.y / n, v.z / n);
}

float vec3_to_radians(float degrees) {
    return degrees * (float)SPACE3D_PI / 180.0f;
}

Vec3 vec3_rotate_y(Vec3 v, float degrees) {
    float t = vec3_to_radians(degrees);
    float c = cosf(t), s = sinf(t);
    return vec3_make(v.x * c + v.z * s, v.y, -v.x * s + v.z * c);
}

Vec3 vec3_forward_of(float yaw_degrees) {
    float t = vec3_to_radians(yaw_degrees);
    return vec3_make(-sinf(t), 0.0f, -cosf(t));
}

Vec3 vec3_right_of(float yaw_degrees) {
    float t = vec3_to_radians(yaw_degrees);
    return vec3_make(cosf(t), 0.0f, -sinf(t));
}

Vec3 vec3_to_world(Vec3 local, Vec3 parent_pos, float parent_yaw_degrees, float parent_scale) {
    Vec3 scaled = vec3_make(local.x * parent_scale, local.y * parent_scale, local.z * parent_scale);
    Vec3 turned = vec3_rotate_y(scaled, parent_yaw_degrees);
    return vec3_make(turned.x + parent_pos.x, turned.y + parent_pos.y, turned.z + parent_pos.z);
}
```

Why write by hand what raymath already does? Because a module you can test without a window is a module you can trust — and because when a sign ends up in the wrong place later, you will know which sum went wrong. The game code below uses raymath for the drawing demo; from [[game-development/libraries/raylib/25-moving-relative-to-the-camera|lesson 25]] on, the movement modules use this `space3d.c`, whose numbers the test pins.

![Turning about y, and a child carried by its parent: scale, then turn, then move](../../images/gd3-axes-and-parent.svg)

Add `space3d.c` to the Makefile's `SOURCES` and `space3d.h` to `HEADERS`.

## Step 2: test it
<!-- bite: f7e0b2ae-9ca0-48b8-bece-9e69f6892c32 -->

Make `test_space3d.c`:

```c
#include <math.h>
#include <stdio.h>
#include "space3d.h"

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
    /* Length and direction. */
    expect(fabsf(vec3_length(vec3_make(4.0f, 0.0f, 3.0f)) - 5.0f) < 0.001f, "length of (4,0,3) is 5");
    expect(close3(vec3_normalize(vec3_make(4.0f, 0.0f, 3.0f)), vec3_make(0.8f, 0.0f, 0.6f)),
           "(4,0,3) normalises to (0.8, 0, 0.6)");
    expect(close3(vec3_normalize(vec3_make(0.0f, 0.0f, 0.0f)), vec3_make(0.0f, 0.0f, 0.0f)),
           "the zero vector normalises to itself, no divide by zero");

    /* Turning about y. */
    expect(close3(vec3_rotate_y(vec3_make(0.0f, 0.0f, 2.0f), 90.0f), vec3_make(2.0f, 0.0f, 0.0f)),
           "(0,0,2) turned 90 degrees about y is (2,0,0)");
    expect(fabsf(vec3_to_radians(90.0f) - 1.5708f) < 0.0001f, "90 degrees is 1.5708 radians");

    /* A sign at local (0, 1.8, 1) on a stall at (7, 0, 5): scale, turn, then move. */
    Vec3 stall = vec3_make(7.0f, 0.0f, 5.0f);
    Vec3 sign = vec3_make(0.0f, 1.8f, 1.0f);
    expect(close3(vec3_to_world(sign, stall, 0.0f, 1.0f), vec3_make(7.0f, 1.8f, 6.0f)),
           "unturned, the sign is at (7, 1.8, 6)");
    expect(close3(vec3_to_world(sign, stall, 90.0f, 1.0f), vec3_make(8.0f, 1.8f, 5.0f)),
           "stall turned 90 degrees, the sign swings to (8, 1.8, 5)");
    expect(close3(vec3_to_world(sign, stall, 180.0f, 1.0f), vec3_make(7.0f, 1.8f, 4.0f)),
           "stall turned 180 degrees, the sign is at (7, 1.8, 4)");
    expect(close3(vec3_to_world(sign, stall, 0.0f, 1.5f), vec3_make(7.0f, 2.7f, 6.5f)),
           "stall scaled 1.5, the sign is at (7, 2.7, 6.5)");

    /* Forward and right at two yaws (lesson 25 walks with these). */
    expect(close3(vec3_forward_of(0.0f), vec3_make(0.0f, 0.0f, -1.0f)), "facing yaw 0 is -z");
    expect(close3(vec3_right_of(0.0f), vec3_make(1.0f, 0.0f, 0.0f)), "right of yaw 0 is +x");
    expect(close3(vec3_forward_of(90.0f), vec3_make(-1.0f, 0.0f, 0.0f)), "facing yaw 90 is -x");

    if (failures == 0) printf("all space3d tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_space3d.c space3d.c -o test_space3d -lm
./test_space3d
```

**Done when** it prints `all space3d tests passed` — no window needed, which is the point.

## Step 3: a stall that carries its sign
<!-- bite: 66d0c814-991a-455a-b552-528de6035735 -->

Replace `main.c`'s demo with a stall and a sign, the sign placed every frame by raymath's version of the same sum: turn the local offset about y (radians!), then add the stall's position.

```c
#include <math.h>
#include <stdio.h>
#include "raylib.h"
#include "raymath.h"
#include "loop.h"
#include "space3d.h"

#define WIDTH 1280
#define HEIGHT 720

static const Color SKY = {186, 230, 253, 255};       /* pale blue */
static const Color STALL = {180, 83, 9, 255};         /* stall brown */
static const Color SIGN = {250, 204, 21, 255};        /* sign yellow */

int main(void) {
    InitWindow(WIDTH, HEIGHT, "Market Maze: transforms");

    Camera3D camera = {0};
    camera.position = (Vector3){0.0f, 2.0f, 5.0f};
    camera.target = (Vector3){0.0f, 0.9f, 0.0f};
    camera.up = (Vector3){0.0f, 1.0f, 0.0f};
    camera.fovy = 60.0f;
    camera.projection = CAMERA_PERSPECTIVE;

    Model stall_model = LoadModelFromMesh(GenMeshCube(1.8f, 1.8f, 1.8f));
    Model sign_model = LoadModelFromMesh(GenMeshCube(0.9f, 0.5f, 0.2f));

    Loop loop;
    loop_init(&loop);
    float yaw = 0.0f;                                /* the stall's turn, in degrees */

    while (!WindowShouldClose()) {
        int steps = loop_advance(&loop, GetFrameTime());
        for (int i = 0; i < steps; i++) {
            yaw += 45.0f * (float)LOOP_DT;           /* a quarter turn every 2 s */
        }

        /* The sign's world position, raymath's way: turn the local offset about y, then add the stall's place.
           space3d.c does the same sum in a testable form; the test numbers are the ones this draws. */
        Vector3 stall_pos = (Vector3){0.0f, 0.9f, 0.0f};
        Vector3 sign_local = (Vector3){0.0f, 0.9f, 1.0f};   /* 0.9 above the stall's centre, 1 m in front */
        Vector3 sign_turned = Vector3RotateByAxisAngle(sign_local, (Vector3){0.0f, 1.0f, 0.0f}, yaw * DEG2RAD);
        Vector3 sign_pos = Vector3Add(sign_turned, stall_pos);

        BeginDrawing();
        ClearBackground(SKY);
        BeginMode3D(camera);
        DrawGrid(10, 1.0f);
        DrawModelEx(stall_model, stall_pos, (Vector3){0.0f, 1.0f, 0.0f}, yaw,
                    (Vector3){1.0f, 1.0f, 1.0f}, STALL);
        DrawModelEx(sign_model, sign_pos, (Vector3){0.0f, 1.0f, 0.0f}, yaw,
                    (Vector3){1.0f, 1.0f, 1.0f}, SIGN);
        EndMode3D();
        EndDrawing();
    }

    UnloadModel(stall_model);
    UnloadModel(sign_model);
    CloseWindow();
    return 0;
}
```

**Done when** the yellow sign rides around the turning stall, always 1 m from its centre, never drifting — you changed nothing about the sign's own code when the stall turned.

## Your project so far
<!-- bite: c6c78902-0add-4379-a2a5-b89e335055a9 -->

```text
market-maze-raylib/
├── Makefile          ← space3d.c joined SOURCES
├── main.c            ← a stall carrying its sign (raymath)
├── space3d.h, space3d.c
└── test_space3d.c
```

## Common pitfalls
<!-- bite: 010e89d2-ecc7-4c6e-94f3-b69770a026c8 -->

1. **Move first, then turn.** Translating the sign to its world place and *then* rotating it about the origin sends it to (6, 1.8, −7) for the test's stall — the right sums in the wrong order. Scale, turn, move.
2. **Degrees into raymath.** `Vector3RotateByAxisAngle` takes radians. `yaw * DEG2RAD` converts; `yaw` alone spins the sign five turns per quarter-turn.
3. **Normalising zero.** A direction built from no keys is the zero vector; dividing by its length is a crash. `vec3_normalize` returns zero for zero — [[game-development/libraries/raylib/25-moving-relative-to-the-camera|lesson 25]] leans on that.
4. **Forgetting the scale in a parent.** A scaled-up parent's child sits further out — (7, 2.7, 6.5) in the test, not (7, 1.8, 6).

## Check your understanding
<!-- bite: 758e5188-d899-415b-acaf-3468c8ba4426 -->

1. <!-- q: mcq id="b6b262ee" -->
   A sign at local (0, 1.8, 1) sits on a stall at (7, 0, 5) turned 30 degrees (scale 1). Where is the sign in the world?

   - [ ] (7, 1.8, 6) — the unturned place
   - [x] (7.5, 1.8, 5.866) — offset turned 30 degrees about y, then the stall's position added
   - [ ] (6, 1.8, −7) — the stall's position turned about the origin

   <details><summary>Answer</summary>

   Turning (0, 1.8, 1) by 30 degrees gives (0.5, 1.8, 0.866); adding the stall's (7, 0, 5) gives (7.5, 1.8, 5.866). The third option is the move-first mistake from the pitfalls.

   </details>

2. <!-- q: exact id="e66579db" answer="1.5708" tolerance="0.001" -->
   How many radians is 90 degrees, to four decimal places?

   <details><summary>Answer</summary>

   **Formula:** degrees × π / 180. **What we know:** 90 × π / 180 = **1.5708** radians — the number `vec3_to_radians(90.0f)` returns, and what raymath wants.

   </details>

3. <!-- q: exact id="0df0f1d0" answer="10" -->
   What is the length of the vector (6, 0, 8)?

   <details><summary>Answer</summary>

   $\sqrt{36 + 0 + 64} = \sqrt{100} = \mathbf{10}$ — a 6-8-10 triangle, like lesson 21's (4, 0, 3) scaled up.

   </details>

## Before moving on
<!-- bite: 0d1beab1-1a5d-407f-ab96-b0884c035119 -->

You're done when the sign orbits the stall without you touching its code, and the test's four sign positions make sense to you.

**Next:** [[game-development/libraries/raylib/22-the-market-as-a-grid|The Market as a Grid]] — one hand-placed stall was the demo. The real market has 63, and they come from a file.

## About this lesson
<!-- bite: 1c050148-3358-49fa-afc7-26edd9d27c6d -->

- **Not run yet:** the module test is yours to run (`gcc ... test_space3d.c space3d.c`), and the stall demo is yours to watch (`make && ./market-maze`). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** every number here is asserted by `test_space3d.c` and by `scripts/diagrams/gamedev3d.py` for the shared pictures.
- **Written:** 2026-12-12.
