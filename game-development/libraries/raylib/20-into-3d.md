---
id: c1164099-1b56-4552-bc92-2f7febe9302e
---

# Into 3D: Camera3D

**A 3D game describes a world of models in space and a camera looking at it, and the graphics card works out what the camera sees.**

## Before you start
<!-- bite: a263f792-e197-4e13-8d01-6820967b64ad -->

You have [[game-development/libraries/raylib/19-shipping-rooftop-runner|Shipping Rooftop Runner]]: a shipped 2D game. Read [[game-development/20-space-and-transforms|Space and Transforms]] and [[game-development/21-the-3d-rendering-pipeline|The 3D Rendering Pipeline]] in the core subject — where things are in 3D, and how a camera turns them into pixels.

After this lesson you will be able to:

- set up a `Camera3D` and draw inside `BeginMode3D`/`EndMode3D`;
- turn a box on the same fixed-timestep loop Rooftop Runner used;
- say why a point twice as far looks half as big.

## What changes in 3D
<!-- bite: 6cf05e88-07ea-4deb-943b-5787f3a4ec0b -->

In Rooftop Runner you told raylib exactly what to draw, pixel by pixel. In 3D the camera sees the world for you — so what is left for the game to decide?

## Terms used in this lesson
<!-- bite: e93b481f-8bec-4543-81c9-2f0de28af0cd -->

1. **Camera3D**: A `Camera3D` is raylib's 3D camera: where it sits (`position`), what it looks at (`target`), which way is up (`up`), how wide it sees (`fovy`, in degrees from top to bottom), and `projection` — `CAMERA_PERSPECTIVE` here, the way an eye sees.
2. **BeginMode3D**: The bracket, like the 2D camera's, inside which everything is drawn in 3D world space: `BeginMode3D(camera)` … `EndMode3D()`. Draw calls outside it draw on the flat screen.
3. **Model**: A model is a mesh (the shape) with a material (the look). `GenMeshCube` generates a mesh; `LoadModelFromMesh` wraps it as a model you can draw, turned, with `DrawModelEx`.
4. **Perspective**: Perspective means further away looks smaller, the way an eye sees. A tile in Rooftop Runner was 32 pixels at any depth; a 1 m box is not.

## Where we stopped
<!-- bite: 020af1c8-5eb3-4074-b8ea-6ac42fe548ad -->

Rooftop Runner is shipped: `make`, `make release` and `make web` all build it. Nothing in it has depth yet.

## Step 1: a new project, reusing the loop
<!-- bite: 05e95496-ada0-4ad9-b854-2da9d7374d61 -->

Market Maze gets its own folder, beside Rooftop Runner's — the same way the other subjects keep the two games side by side:

```bash
mkdir market-maze-raylib
cd market-maze-raylib
cp ../rooftop-runner-raylib/loop.h ../rooftop-runner-raylib/loop.c .
```

The fixed timestep doesn't care whether the world is flat or not, so `loop.c` comes across unchanged. Make the `Makefile` the same shape as Rooftop Runner's, with this project's two sources:

```text
CFLAGS = -Wall -Wextra -std=c99 $(shell pkg-config --cflags raylib)
LIBS   = $(shell pkg-config --libs raylib) -lm

SOURCES = main.c loop.c
HEADERS = loop.h

market-maze: $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o market-maze $(LIBS)

.PHONY: clean
clean:
	rm -f market-maze
```

(recipe lines start with a **tab**, as always).

**Done when** the folder holds `loop.h`, `loop.c`, `Makefile` — and nothing else yet.

## Step 2: a camera, a grid and a turning box
<!-- bite: 0bdd93b8-124b-4471-8333-39b44aba81d7 -->

Make `main.c`. There is no `DrawCubeEx` in raylib 5.5, so a turning box is a *model*: one mesh made once, drawn turned each frame. The camera does the seeing; the game still decides the loop, the turn, and where things stand.

```c
#include <math.h>
#include <stdio.h>
#include "raylib.h"
#include "loop.h"

#define WIDTH 1280
#define HEIGHT 720

static const Color SKY = {186, 230, 253, 255};      /* pale blue */
static const Color BOX_COLOUR = {249, 115, 22, 255}; /* orange */

int main(void) {
    InitWindow(WIDTH, HEIGHT, "Market Maze: into 3D");

    Camera3D camera = {0};
    camera.position = (Vector3){0.0f, 2.0f, 5.0f};   /* 2 m up, 5 m back */
    camera.target = (Vector3){0.0f, 0.0f, 0.0f};     /* looking at the origin */
    camera.up = (Vector3){0.0f, 1.0f, 0.0f};         /* +y is up */
    camera.fovy = 60.0f;                             /* 60 degrees, top to bottom */
    camera.projection = CAMERA_PERSPECTIVE;

    /* One mesh, made once: a 1.6 m by 1 m by 1 m box. Lesson 23 makes meshes properly. */
    Model box = LoadModelFromMesh(GenMeshCube(1.6f, 1.0f, 1.0f));

    Loop loop;
    loop_init(&loop);
    float angle = 0.0f;                              /* the box's turn, in degrees */

    while (!WindowShouldClose()) {
        /* The same fixed loop as Rooftop Runner: simulation in 1/60 s steps. */
        int steps = loop_advance(&loop, GetFrameTime());
        for (int i = 0; i < steps; i++) {
            angle += 68.75f * (float)LOOP_DT;        /* about 1.2 radians a second */
        }

        BeginDrawing();
        ClearBackground(SKY);
        BeginMode3D(camera);
        DrawGrid(10, 1.0f);                          /* 1 m squares, so depth is visible */
        DrawModelEx(box, (Vector3){0.0f, 0.5f, 0.0f}, (Vector3){0.0f, 1.0f, 0.0f},
                    angle, (Vector3){1.0f, 1.0f, 1.0f}, BOX_COLOUR);
        EndMode3D();
        EndDrawing();
    }

    UnloadModel(box);
    CloseWindow();
    return 0;
}
```

`DrawModelEx` takes the turn in **degrees** about the axis you name — `(0, 1, 0)` here, the upright y axis. (raymath, next lesson, takes radians; raylib's draw calls take degrees. Know which one you're holding.)

Run it:

```bash
make && ./market-maze
```

**Done when** an orange box turns slowly on a 1 m grid, at the same speed on a 60 Hz screen and a 144 Hz one — the step does the turning, not the frame.

## Seeing the camera
<!-- bite: 6c729b07-6712-4b1b-a0aa-55f1c5962a86 -->

![Seen from the side: points (1, 0, -5) and (2, 0, -10) lie on the same line through the camera, so both land at screen x 764.7](../../images/gd3-perspective.svg)

A point twice as far away has to be twice as far to the side to land on the same pixel. Try it live: move `camera.position` from z = 5 to z = 10 and the box looks half as tall. Rooftop Runner never did this: there, a tile was 32 pixels wherever it was.

## Your project so far
<!-- bite: 7dd607cf-01ff-416d-9769-c41b4a625747 -->

```text
market-maze-raylib/
├── Makefile
├── main.c       ← a Camera3D, a grid, one turning box
└── loop.h, loop.c   copied from Rooftop Runner, unchanged
```

## Common pitfalls
<!-- bite: 72bdfb99-406b-463d-b512-56472a654150 -->

1. **Drawing outside `BeginMode3D`.** A `DrawModel` before it draws on the flat screen, huge and wrong. Everything 3D goes between the two calls.
2. **Turning in `frame`, not in the step.** Then the box spins faster on a faster screen — the [[game-development/libraries/raylib/03-the-game-loop-1|lesson 03]] bug, in 3D dress.
3. **An `up` parallel to the view.** Looking straight down with `up = (0, 1, 0)` leaves "up" undefined. [[game-development/libraries/raylib/24-a-third-person-camera|Lesson 24]]'s camera never looks straight down for exactly this reason.
4. **Degrees where radians belong (and the reverse).** `DrawModelEx` turns in degrees; raymath's `Vector3RotateByAxisAngle` takes radians. A 90 that should be degrees becomes five full turns.

## Check your understanding
<!-- bite: 69bf1b55-f8d7-46bb-b3ba-7a4914df26d3 -->

1. <!-- q: exact id="a0446e95" answer="1.78" tolerance="0.01" -->
   The window is 1280 × 720. What aspect ratio does its camera need, to two decimal places?

   <details><summary>Answer</summary>

   1280 / 720 = 1.78. (`fovy` is the vertical angle; the width follows from the aspect ratio.)

   </details>

2. <!-- q: mcq id="6d0c5d68" -->
   In the picture, the points (1, 0, −5) and (2, 0, −10) are different points in the world. Why do they land on the same pixel?

   - [ ] the camera is orthographic, so depth never matters
   - [x] they lie on the same line through the camera, so they are in the same direction from it — the second is simply twice as far along it
   - [ ] the far point is hidden behind the near one and not drawn

   <details><summary>Answer</summary>

   Perspective keeps only direction: doubling a point's distance and its sideways offset keeps the same direction, hence the same pixel (764.7 here). That is why things shrink as they recede, and why `fovy` plus aspect ratio describe the whole view.

   </details>

3. <!-- q: exact id="972f635f" answer="137.5" tolerance="0.1" -->
   The box turns 68.75 degrees a second, in 1/60 s steps. How many degrees has it turned after 120 steps?

   <details><summary>Answer</summary>

   **Formula:** steps × turn per step. **What we know:** 120 steps × 1/60 s = 2 s, and 68.75 × 2 = **137.5** degrees.

   </details>

## Before moving on
<!-- bite: 3dd86745-213e-4dd5-9a9e-0e1125fd27dc -->

You're done when the box turns at the same speed on any screen, and you can say what you changed to see it half as tall.

**Next:** [[game-development/libraries/raylib/21-transforms-with-raymath|Transforms with raymath]] — one box turning on the spot is easy. A stall with a sign on it needs a child that follows its parent's turn.

## About this lesson
<!-- bite: 03ceea1f-7603-4e54-badd-77030b33c908 -->

- **Not run yet:** written from the raylib 5.5 headers and compiled here, but not run by you — `make && ./market-maze` in `market-maze-raylib/` is yours to do. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. The first on Market Maze, in [[game-development/libraries/raylib/index|raylib]].
- **Checked:** the quiz numbers are the ones `scripts/diagrams/gamedev3d.py` asserts for the shared perspective picture.
- **Written:** 2026-12-12.
