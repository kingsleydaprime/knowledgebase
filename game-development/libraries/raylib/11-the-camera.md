---
id: 93402c9d-4442-4e18-b2cf-7c35f359f9f3
---

# The Camera

**The camera is a 640 × 352 window sliding over the level: Ada's world position never changes, and drawing shifts everything by the camera's x.**

## Before you start
<!-- bite: 234a7ff7-39f3-4488-bf28-4150c75f6aee -->

You have [[game-development/libraries/raylib/10-jumping-that-feels-good|Jumping That Feels Good]]: Ada plays well on the left half of level 1, and the right half cannot be seen. Read [[game-development/11-cameras|Cameras]], which works the dead zone and the clamping through five examples.

After this lesson you will be able to:

- follow Ada with a dead zone using `camera.c`;
- draw the world through a raylib `Camera2D` with `BeginMode2D`;
- draw a HUD counter in screen coordinates with `DrawText`.

## What the camera is
<!-- bite: 72e2189b-7244-40e7-96c0-5e5bec05e149 -->

How does a level wider than the window fit on screen? raylib does that shifting for us with `Camera2D` — everything drawn between `BeginMode2D` and `EndMode2D` is drawn through the camera — while *where* the camera sits is our own dead-zone maths in `camera.c`, testable with no window. The HUD is drawn after `EndMode2D`, in screen coordinates. The flag is finally reachable.

## Terms used in this lesson
<!-- bite: a153c293-df72-42e3-aa19-dcee2966adf7 -->

1. **Camera**: The camera is the position of the window's top-left corner inside the level, in pixels. At `cam.x = 0` it shows tile columns 0–19; at 640 it shows the right half.
2. **Dead zone**: The dead zone is the strip in the middle of the screen — 64 px either side of centre here — inside which Ada can move without the camera moving at all.
3. **Screen coordinates**: Screen coordinates are pixels from the window's top-left, where the HUD lives. World coordinates are pixels from the level's top-left. `BeginMode2D` converts world to screen by subtracting the camera; drawing outside it is already screen coordinates.
4. **`Camera2D`**: `Camera2D` is raylib's own 2D camera struct: an `offset` (where on screen the pivot sits), a `target` (which world point sits there), a rotation and a zoom. Note the name clash this causes: raylib also typedefs a plain `Camera` (= `Camera3D`), so our own struct is called `FollowCam` — a struct named `Camera` in a file that includes `raylib.h` does not compile.

## Where we stopped
<!-- bite: 04901afe-5557-437e-bbf2-e0cbeb4383a8 -->

Ada runs, jumps and lands over the whole left half of the level. Run right and she leaves the window.

## Step 1: the module
<!-- bite: c149e230-a77e-4bd6-8e52-14cc2d458251 -->

Make `camera.h` and `camera.c`:

```c
#ifndef CAMERA_H
#define CAMERA_H

#include "collide.h"

/* The camera: which 640 x 352 window of the level is on screen. */

#define VIEW_W 640
#define VIEW_H 352
#define CAMERA_DEAD_ZONE 64.0f    /* Ada can move 64 px either side of the middle */

typedef struct {
    float x;                    /* the level x of the window's left edge */
    float y;                    /* stays 0: the level is exactly one window tall */
} FollowCam;

void camera_init(FollowCam *cam);
void camera_follow(FollowCam *cam, Box target, float level_width_px);

/* Where a point in the level appears on the screen. */
void camera_to_screen(const FollowCam *cam, float wx, float wy, int *sx, int *sy);

#endif
```

```c
#include <math.h>
#include "camera.h"

void camera_init(FollowCam *cam) {
    cam->x = 0.0f;
    cam->y = 0.0f;
}

void camera_follow(FollowCam *cam, Box target, float level_width_px) {
    float centre = target.x + target.w / 2.0f;
    float left = cam->x + VIEW_W / 2.0f - CAMERA_DEAD_ZONE;
    float right = cam->x + VIEW_W / 2.0f + CAMERA_DEAD_ZONE;
    if (centre < left) {
        cam->x -= left - centre;
    } else if (centre > right) {
        cam->x += centre - right;
    }
    float max_x = level_width_px - VIEW_W;      /* never show past the level's ends */
    if (cam->x < 0.0f) cam->x = 0.0f;
    if (cam->x > max_x) cam->x = max_x;
}

void camera_to_screen(const FollowCam *cam, float wx, float wy, int *sx, int *sy) {
    *sx = (int)lroundf(wx - cam->x);
    *sy = (int)lroundf(wy - cam->y);
}
```

`camera_follow` takes a `Box` — anything box-shaped works, Ada today, a goat later. There is no `y` following: the level is exactly one window tall (11 tiles × 32 = 352), so `cam.y` stays 0 for this whole game.

![The camera's dead zone: Ada's centre at 400 is 16 px past the zone's right edge at 384, so the camera moves 16 px](../../images/gd-dead-zone.svg)

## Step 2: follow, and draw through it
<!-- bite: 48988e4b-4f74-45bc-aaaf-cbbb5e9e47e8 -->

In `main.c`, add the camera and raylib's rig next to the other state, and an `INK` colour for the HUD text:

```c
static const Color INK = {17, 24, 39, 255};       /* HUD text */
```

```c
static FollowCam cam;
static Camera2D rig;            /* raylib's camera: target/offset from cam.x */
```

Initialise both once, in `main` where Ada spawns:

```c
    camera_init(&cam);
    rig.offset = (Vector2){WIDTH / 2.0f, HEIGHT / 2.0f};
    rig.rotation = 0.0f;
    rig.zoom = 1.0f;
```

In `update`, after Ada moves (and after the fall respawn from [[game-development/libraries/raylib/09-collisions-2|lesson 09]]), follow her:

```c
    camera_follow(&cam, (Box){ada.x, ada.y, ada.w, ada.h}, level.cols * TILE);
```

Then the draw code: set the rig's target from our `cam.x` — the window's centre in world coordinates — and draw the whole world between `BeginMode2D` and `EndMode2D`, at plain world coordinates, exactly as before:

```c
        rig.target = (Vector2){(float)((int)lroundf(cam.x) + WIDTH / 2),
                               HEIGHT / 2.0f};
        BeginDrawing();
        ClearBackground(SKY);
        BeginMode2D(rig);                       /* the world, through the camera */
        draw_level(&level);
```

```c
        EndMode2D();
```

(…with the puff-puff and Ada drawing where they were, still between the two calls. The `(int)lroundf(cam.x)` matters: a fractional camera offset makes every tile shimmer by a pixel at a time while scrolling. Round the offset when *drawing*, never in the physics.)

After `EndMode2D`, back in screen coordinates that never scroll, the HUD counter — `DrawText` draws raylib's built-in font, and `snprintf` makes the string:

```c
        int got = 0;
        for (int i = 0; i < puff_count; i++) if (puffs[i].got) got++;
        char hud[64];
        snprintf(hud, sizeof hud, "Puff-puff %d/%d", got, puff_count);
        DrawText(hud, 12, 10, 20, INK);         /* screen coordinates: never scrolls */
```

The Makefile recipe gains `camera.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c camera.c -o rooftop-runner $(LIBS)
```

**Done when** Ada can run the whole level, the view only scrolls once she's past the middle area, it stops scrolling at both ends (no sky past the level), and the puff-puff counter stays in the top-left corner while the world slides under it.

## Step 3: test it
<!-- bite: caee2fdc-9fa8-4060-a974-cabf3ee78a69 -->

Make `test_camera.c`:

```c
#include <stdio.h>
#include "camera.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static Box centre_box(float centre) {
    Box b = {centre - 10.0f, 0.0f, 20, 28};
    return b;
}

#define LEVEL_W (40 * 32)       /* 1280 */

int main(void) {
    FollowCam cam;
    camera_init(&cam);
    camera_follow(&cam, centre_box(400.0f), LEVEL_W);
    expect(cam.x == 16.0f, "centre 400 is 16 px past the zone's edge at 384");

    camera_init(&cam);
    camera_follow(&cam, centre_box(100.0f), LEVEL_W);
    expect(cam.x == 0.0f, "inside the zone, the camera stays");

    cam.x = 500.0f;
    camera_follow(&cam, centre_box(1260.0f), LEVEL_W);
    expect(cam.x == 640.0f, "clamped at the level's right end (1280 - 640)");

    cam.x = 100.0f;
    camera_follow(&cam, centre_box(380.0f), LEVEL_W);
    expect(cam.x == 100.0f, "inside the zone from 100, no move");

    cam.x = 300.0f;
    int sx, sy;
    camera_to_screen(&cam, 900.0f, 40.0f, &sx, &sy);
    expect(sx == 600 && sy == 40, "level x 900 is screen x 600 from camera 300");
    camera_to_screen(&cam, 512.4f, 0.0f, &sx, &sy);
    expect(sx == 212 && sy == 0, "512.4 rounds to screen x 212");

    if (failures == 0) printf("all camera tests passed\n");
    return failures != 0;
}
```

Compile and run it (no raylib flags: `camera.c` is pure maths over a `Box`):

```bash
gcc -Wall -Wextra -std=c99 test_camera.c camera.c collide.c level.c -o test_camera -lm
./test_camera
```

**Done when** it prints `all camera tests passed`: moving 16, staying inside the zone, clamping at 0 and 640, and a point at level x = 900 drawn at screen x = 600 when the camera is at 300.

## Your project so far
<!-- bite: 0e74fe5a-2dff-4ece-b8a7-d52fa6840c5e -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── Makefile          ← builds main.c and every module
├── main.c            ← follow() in update; world in BeginMode2D; HUD in screen coords
├── camera.h          ← VIEW_W, VIEW_H, the dead zone, FollowCam
├── camera.c          ← camera_follow, camera_to_screen
├── collide.h, collide.c
├── player.h, player.c
├── loop.h, loop.c
├── input.h, input.c
├── level.h, level.c
├── version.c
└── test_loop.c, test_input.c, test_player.c, test_level.c, test_collide.c, test_camera.c
```

## Common pitfalls
<!-- bite: 2531b4d9-068b-4623-a133-ab4a65acf71a -->

1. **Drawing the HUD inside `BeginMode2D`.** Everything drawn through the camera scrolls; the HUD is drawn *after* `EndMode2D`, at screen coordinates. Mixing the two sends the counter sliding off screen.
2. **Forgetting to round `cam.x` for the rig's target.** A fractional camera offset makes every tile shimmer by a pixel at a time while scrolling. Round the offset (and fractional positions) when drawing, never in the physics.
3. **Following in the draw code.** Follow in `update`, with the world, so the camera moves in fixed steps too and a paused game ([[game-development/libraries/raylib/16-screens-menus-and-the-hud|lesson 16]]) freezes the camera with everything else.
4. **Naming your struct `Camera`.** raylib typedefs `Camera` as `Camera3D`, so your own `Camera` conflicts the moment both headers meet. Ours is `FollowCam`, and the rig is a genuine raylib `Camera2D`.

## Check your understanding
<!-- bite: cc33b14f-8040-4a4a-ad5f-576d8d85076f -->

1. <!-- q: exact id="79e30d35" answer="66" -->
   The camera is at 0, the window is 640 wide, and the dead zone is 64 px either side of the middle. Ada's centre is at 450. Where does `camera_follow` put the camera?

   <details><summary>Answer</summary>

   **Formula:** zone edge $= cam.x + \text{VIEW\_W}/2 + \text{DEAD\_ZONE}$, then $cam.x += centre - \text{edge}$. **What we know:** the zone's right edge is $0 + 320 + 64 = 384$. $450 - 384 = \mathbf{66}$, so the camera moves to 66.

   </details>

2. <!-- q: exact id="99136fdd" answer="1360" -->
   A level is 2000 px wide and the window 640. What is the largest `cam.x` after clamping?

   <details><summary>Answer</summary>

   **Formula:** $\text{level width} - \text{VIEW\_W}$. $2000 - 640 = \mathbf{1360}$.

   </details>

3. <!-- q: exact id="06250ff5" answer="212" -->
   `camera_to_screen` rounds to whole pixels. The camera is at 300 and a puff-puff is at level $x = 512.4$. What $sx$ does it return?

   <details><summary>Answer</summary>

   **Formula:** $sx = \text{round}(x - cam.x)$. $\text{round}(512.4 - 300) = \text{round}(212.4) = \mathbf{212}$.

   </details>

## Before moving on
<!-- bite: de6ddb41-e201-449d-9833-4b8e7fb772f0 -->

You're done when the whole level scrolls into view as Ada runs, the view stops dead at both ends, the HUD stays put, and the tests pass.

**Next:** [[game-development/libraries/raylib/12-sprites-and-animation|Sprites and Animation]]. Ada is still a blue box. Time for her sprite sheet.

## About this lesson
<!-- bite: 741324c9-3f56-4b5c-a622-f4e1a3019920 -->

- **Not run yet:** the game hasn't been run by you, so the scrolling view is what the code should show, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/11-the-camera/index|Canvas and Three.js 10]] with the same dead zone and numbers. Read [[game-development/11-cameras|the core lesson]] alongside it.
- **Written:** 2026-12-12.
