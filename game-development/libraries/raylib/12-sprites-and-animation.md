---
id: e00f2965-94d9-4f1d-bdf7-c45bcee53864
---

# Sprites and Animation

**A sprite sheet is one image holding many 32 × 32 pictures; animation is choosing which picture to draw, and copying that square out of the sheet with a source rectangle.**

## Before you start
<!-- bite: ee8a2d4c-69c8-4384-a98c-f93092b9a131 -->

You have [[game-development/libraries/raylib/11-the-camera|The Camera]]: the whole level scrolls and Ada is a 20 × 28 blue rectangle. Read [[game-development/12-sprites-and-animation|Sprites and Animation]], which works the source rectangles through four examples.

After this lesson you will be able to:

- turn Ada's SVG sheet into the PNG raylib loads, and draw frames from it with `DrawTextureRec`;
- pick the animation and frame with `anim.c`;
- face Ada left by negating the source width.

## What a sprite sheet is
<!-- bite: 4e75059a-c2e0-4275-8b44-5b26e0b20766 -->

How does Ada look like she's running? Ada's sheet has a row per animation — idle, run, jump, fall — and `anim.c` picks the row from what Ada is doing and the column from how long she has been doing it. Facing left is a negative source width in raylib: no flipped copies to make at all.

## Terms used in this lesson
<!-- bite: a553f673-e766-48a6-bb9a-1c1bc3edf761 -->

1. **Sprite sheet**: A sprite sheet is one image containing every picture of a character, laid out in a grid: here 6 columns × 4 rows of 32 × 32 px frames.
2. **Frame**: A frame is one picture in the sheet — one pose. Animation is showing frames in sequence, 12 per second for the run.
3. **Source rectangle**: A source rectangle is the part of the sheet to copy: `DrawTextureRec(sheet, src, dest, tint)` copies the `src` square of the sheet to `dest` on screen. A negative `src.width` mirrors it horizontally.

## Where we stopped
<!-- bite: 15f3f2b1-d8c9-4f11-ba2d-2c90d2220a60 -->

Ada is a blue rectangle that faces nowhere. `ada.facing` ([[game-development/libraries/raylib/10-jumping-that-feels-good|lesson 10]]) already remembers which way she last ran; nothing draws it yet.

## Step 1: the sheet, as a PNG
<!-- bite: 0df08516-1736-4ce2-ac29-bbd0ca10e743 -->

Download Ada's sheet into the project folder with the other assets:

```bash
curl -o ada-sheet.svg https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/ada-sheet.svg
```

raylib loads PNG, JPG and a few raster formats — not SVG — so convert the sheet once, at its native size (6 × 32 = 192 wide, 4 × 32 = 128 tall). With **rsvg-convert** (Linux: `sudo apt install librsvg2-bin`; macOS: `brew install librsvg`):

```bash
rsvg-convert -w 192 -h 128 ada-sheet.svg -o ada-sheet.png
```

No rsvg-convert? ImageMagick does the same job: `magick ada-sheet.svg ada-sheet.png`. On Windows, open the SVG in Inkscape and use *File → Export PNG*, setting the width to 192 and height to 128. Whichever tool, check the result is 192 × 128 — every source rectangle in this lesson is counted in those pixels.

![Ada's sprite sheet: rows idle, run, jump and fall; run at 0.30 s is frame 3, at sx = 96, sy = 32](../../images/gd-sprite-sheet.svg)

## Step 2: the module
<!-- bite: 9dd25e0e-bec5-4641-ba2b-eaac0065ddd0 -->

Make `anim.h` and `anim.c` — pure logic, no raylib, so the tests need no window:

```c
#ifndef ANIM_H
#define ANIM_H

#include <stdbool.h>

/* Which picture of Ada to draw: pick the animation from what she's doing,
   then the frame from how long she's been doing it. */

#define FRAME 32                /* each picture in the sheet is 32 x 32 px */

typedef enum {
    ANIM_IDLE = 0,
    ANIM_RUN,
    ANIM_JUMP,
    ANIM_FALL,
    ANIM_COUNT
} AnimName;

typedef struct {
    AnimName name;
    float time;                 /* seconds spent in this animation */
} Animator;

void animator_init(Animator *anim);
AnimName anim_pick(float vx, float vy, bool on_ground);

/* Call once per step. Switching animation starts the new one from its first frame. */
void animator_tick(Animator *anim, AnimName name, float dt);

/* The top-left corner of the part of the sheet to copy for the current frame. */
void animator_source(const Animator *anim, int *sx, int *sy);

#endif
```

```c
#include <math.h>
#include "anim.h"

/* name -> row in the sheet, frame count, frames per second */
typedef struct { int row; int frames; int fps; } AnimDef;
static const AnimDef ANIMS[ANIM_COUNT] = {
    {0, 2, 2},                  /* idle */
    {1, 6, 12},                 /* run */
    {2, 1, 1},                  /* jump */
    {3, 1, 1},                  /* fall */
};

void animator_init(Animator *anim) {
    anim->name = ANIM_IDLE;
    anim->time = 0.0f;
}

AnimName anim_pick(float vx, float vy, bool on_ground) {
    if (!on_ground) return vy < 0.0f ? ANIM_JUMP : ANIM_FALL;
    return fabsf(vx) > 10.0f ? ANIM_RUN : ANIM_IDLE;
}

void animator_tick(Animator *anim, AnimName name, float dt) {
    if (name != anim->name) {
        anim->name = name;
        anim->time = 0.0f;
    } else {
        anim->time += dt;
    }
}

void animator_source(const Animator *anim, int *sx, int *sy) {
    const AnimDef *def = &ANIMS[anim->name];
    int frame = (int)(anim->time * def->fps) % def->frames;
    *sx = frame * FRAME;
    *sy = def->row * FRAME;
}
```

## Step 3: draw her
<!-- bite: 235cc381-0d37-44d8-943c-5eecd03a4989 -->

In `main.c`, load the sheet once the window exists (textures live on the GPU the window created), keep an `Animator` next to the camera, and tick it in `update`, after Ada moves and the camera follows:

```c
static Animator anim;
static Texture2D ada_sheet;
```

```c
    ada_sheet = LoadTexture("ada-sheet.png");
    animator_init(&anim);
```

```c
    animator_tick(&anim, anim_pick(ada.vx, ada.vy, ada.on_ground), dt);
```

and unload it beside `CloseWindow` at the end, as with every GPU resource in this game:

```c
    UnloadTexture(ada_sheet);
```

In the draw code, replacing Ada's rectangle — centred on her box, standing on her feet, in world coordinates inside `BeginMode2D` like everything else. The flip is the negative width: raylib mirrors the copy for free, so unlike a flipped-copy approach there is nothing to pre-make:

```c
        int sx, sy;
        animator_source(&anim, &sx, &sy);
        Rectangle src = {(float)sx, (float)sy,
                         ada.facing >= 0 ? FRAME : -FRAME, FRAME};
        Vector2 dest = {ada.x + ada.w / 2.0f - FRAME / 2.0f,
                        ada.y + ada.h - FRAME};
        DrawTextureRec(ada_sheet, src, dest, WHITE);
```

(Delete Ada's blue `ADA` colour constant too — nothing draws with it now, and an unused constant is a warning waiting to happen.) The Makefile recipe gains `anim.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c camera.c anim.c -o rooftop-runner $(LIBS)
```

**Done when** Ada breathes slowly standing still (idle, 2 frames at 2 fps), her legs cycle when she runs (6 frames at 12 fps), she shows the jump pose going up and the fall pose coming down — and she faces whichever way she last ran.

## Step 4: test it
<!-- bite: 17ef71bc-a812-4e45-a258-3c7bde7e8246 -->

Make `test_anim.c`:

```c
#include <math.h>
#include <stdio.h>
#include "anim.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static Animator make_animator(AnimName name, float time) {
    Animator a;
    a.name = name;
    a.time = time;
    return a;
}

int main(void) {
    expect(anim_pick(0.0f, 0.0f, true) == ANIM_IDLE, "standing still is idle");
    expect(anim_pick(200.0f, 0.0f, true) == ANIM_RUN, "moving on the ground is run");
    expect(anim_pick(0.0f, -100.0f, false) == ANIM_JUMP, "rising is jump");
    expect(anim_pick(0.0f, 100.0f, false) == ANIM_FALL, "falling is fall");

    int sx, sy;
    Animator a = make_animator(ANIM_RUN, 0.30f);
    animator_source(&a, &sx, &sy);
    expect(sx == 96 && sy == 32, "run at 0.30 s is (96, 32)");
    a = make_animator(ANIM_IDLE, 0.75f);
    animator_source(&a, &sx, &sy);
    expect(sx == 32 && sy == 0, "idle at 0.75 s is (32, 0)");
    a = make_animator(ANIM_RUN, 0.5f);
    animator_source(&a, &sx, &sy);
    expect(sx == 0 && sy == 32, "run at 0.5 s wraps to (0, 32)");
    a = make_animator(ANIM_JUMP, 0.0f);
    animator_source(&a, &sx, &sy);
    expect(sx == 0 && sy == 64, "jump is (0, 64)");

    Animator b = make_animator(ANIM_IDLE, 0.75f);
    animator_tick(&b, ANIM_RUN, 1.0f / 60.0f);
    expect(b.name == ANIM_RUN && b.time == 0.0f, "switching restarts time at 0");
    animator_tick(&b, ANIM_RUN, 1.0f / 60.0f);
    expect(fabsf(b.time - 1.0f / 60.0f) < 0.0001f, "same animation accumulates time");

    if (failures == 0) printf("all anim tests passed\n");
    return failures != 0;
}
```

Compile and run it (no raylib flags this time — `anim.c` never heard of raylib):

```bash
gcc -Wall -Wextra -std=c99 test_anim.c anim.c -o test_anim -lm
./test_anim
```

**Done when** it prints `all anim tests passed`: the four animations from her state, the four source rectangles, and a change restarting time at 0.

## Your project so far
<!-- bite: 3054452b-4762-41f2-996e-0560374b3db8 -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── ada-sheet.svg     ← the sheet as downloaded
├── ada-sheet.png     ← the same sheet, converted: what raylib loads
├── Makefile          ← builds main.c and every module
├── main.c            ← tick() in update; DrawTextureRec in draw
├── anim.h, anim.c    ← the animation table, pick_anim, tick, source rect
├── camera.h, camera.c
├── collide.h, collide.c
├── player.h, player.c
├── loop.h, loop.c
├── input.h, input.c
├── level.h, level.c
├── version.c
└── test_loop.c, test_input.c, test_player.c, test_level.c, test_collide.c, test_camera.c, test_anim.c
```

## Common pitfalls
<!-- bite: 56e5fcdf-bdb0-4af0-b78c-da97cd544c13 -->

1. **Drawing the frame at her box's top-left.** Her frame is 32 × 32, her box 20 × 28. Centre the frame on the box and stand its bottom on her feet, or she floats 4 px above every roof.
2. **Ticking in the draw code.** Animation time belongs to the world: tick in `update`, in fixed steps, so a stuttery frame doesn't skip poses.
3. **Loading the sheet before `InitWindow`.** Textures are GPU objects; the GPU context doesn't exist yet. Load after the window opens, unload before it closes.
4. **A PNG at the wrong size.** `-w 192 -h 128` is not decoration: at any other size every source rectangle in `anim.c` points at the wrong pictures.

## Check your understanding
<!-- bite: 4f64ba4f-29e3-4d57-a41a-48e8ac78fd10 -->

1. <!-- q: exact id="0af8fdf2" answer="128" -->
   The run animation has 6 frames at 12 fps, 32 px wide each. It has been playing for 0.9 s. What is $sx$?

   <details><summary>Answer</summary>

   **Formula:** $\text{frame} = \lfloor t \times fps \rfloor \bmod \text{frames}$, $sx = \text{frame} \times 32$. **What we know:** $\lfloor 0.9 \times 12 \rfloor = \lfloor 10.8 \rfloor = 10$; $10 \bmod 6 = 4$; $sx = 4 \times 32 = \mathbf{128}$.

   </details>

2. <!-- q: exact id="7c7a7a19" answer="0" -->
   The idle animation has 2 frames at 2 fps, 32 px wide. It has been playing for 1.2 s. What is $sx$?

   <details><summary>Answer</summary>

   **Formula:** as above. $\lfloor 1.2 \times 2 \rfloor = 2$; $2 \bmod 2 = 0$; $sx = 0 \times 32 = \mathbf{0}$ — back to the first frame.

   </details>

3. <!-- q: mcq id="67e7c9f0" -->
   Ada's box is 20 × 28 and her frame is 32 × 32. Where should the frame be drawn?

   - [x] centred on her box, with its bottom at her feet
   - [ ] at her box's top-left corner
   - [ ] centred on her box, with its top at her head

   <details><summary>Answer</summary>

   Centred across her and standing on the same line as her feet, so she looks like she's on the roof. The extra height goes above her box, where her head and hair are drawn anyway.

   </details>

## Before moving on
<!-- bite: 0cd0c435-51e0-44cc-bcb7-8e4e2b643d76 -->

You're done when Ada animates and faces both ways, the tests pass, and you can say where frame (96, 32) sits in the sheet and which animation it belongs to.

**Next:** [[game-development/libraries/raylib/13-goats-1|Goats 1: Patrol]]. Ada looks alive. The roofs need a guard.

## About this lesson
<!-- bite: 80cb880d-2717-4671-9417-3faf76850e95 -->

- **Not run yet:** the game hasn't been run by you, so Ada's animation is what the code should show, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/12-sprites-and-animation/index|Canvas and Three.js 11]] with the same sheet and numbers. Read [[game-development/12-sprites-and-animation|the core lesson]] alongside it.
- **Written:** 2026-12-12.
