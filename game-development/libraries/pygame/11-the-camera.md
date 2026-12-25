---
id: ee32b0e4-9270-4cd1-a9f6-76b2d709480e
---

# The Camera

**The camera is a 640 × 352 window sliding over the level: Ada's world position never changes, and drawing subtracts the camera's x from everything.**

## Before you start
<!-- bite: 5f0ec974-0d2f-43e9-8911-51df21d2a637 -->

You have [[game-development/libraries/pygame/10-jumping-that-feels-good|Jumping That Feels Good]]: Ada plays well on the left half of level 1, and the right half cannot be seen. Read [[game-development/11-cameras|Cameras]], which works the dead zone and the clamping through five examples.

After this lesson you will be able to:

- follow Ada with a dead zone using `camera.py`;
- draw the world through the camera by subtracting its offset;
- draw a HUD counter in screen coordinates with a Pygame font.

## What the camera is
<!-- bite: 89a8cc2f-9d59-44ae-8f22-7691a0e7d8ab -->

How does a level wider than the window fit on screen? Pygame has no canvas transform to do the shifting for us, so every world drawing call subtracts `round(cam.x)` — and the HUD, drawn in screen coordinates, does not. The flag is finally reachable.

## Terms used in this lesson
<!-- bite: b57d977e-b86a-4677-b596-6314f4c13384 -->

1. **Camera**: The camera is the position of the window's top-left corner inside the level, in pixels. At `cam.x = 0` it shows tile columns 0–19; at 640 it shows the right half.
2. **Dead zone**: The dead zone is the strip in the middle of the screen — 64 px either side of centre here — inside which Ada can move without the camera moving at all.
3. **Screen coordinates**: Screen coordinates are pixels from the window's top-left, where the HUD lives. World coordinates are pixels from the level's top-left. Drawing converts world to screen by subtracting the camera.

## Where we stopped
<!-- bite: f99c37c3-be38-4197-8d72-b7ddef9fdd62 -->

Ada runs, jumps and lands over the whole left half of the level. Run right and she leaves the window.

## Step 1: the module
<!-- bite: 42ee12bc-6d56-4a76-bb66-c605129db182 -->

Make `camera.py`:

```python
# The camera: which 640 x 352 window of the level is on screen.
from dataclasses import dataclass

VIEW_W = 640
VIEW_H = 352
DEAD_ZONE = 64    # Ada can move 64 px either side of the middle before the camera follows


@dataclass
class Camera:
    x: float = 0.0
    y: float = 0.0


def follow(cam: Camera, target, level_width: float) -> None:
    centre = target.x + target.w / 2
    left = cam.x + VIEW_W / 2 - DEAD_ZONE
    right = cam.x + VIEW_W / 2 + DEAD_ZONE
    if centre < left:
        cam.x -= left - centre
    elif centre > right:
        cam.x += centre - right
    cam.x = max(0.0, min(cam.x, level_width - VIEW_W))   # never show past the level's ends


# Where a point in the level appears on the screen.
def to_screen(cam: Camera, x: float, y: float) -> tuple[int, int]:
    return round(x - cam.x), round(y - cam.y)
```

![The camera's dead zone: Ada's centre at 400 is 16 px past the zone's right edge at 384, so the camera moves 16 px](../../images/gd-dead-zone.svg)

`follow` takes anything with `x` and `w` — Ada today, a goat later. There is no `y` following: the level is exactly one window tall (11 tiles × 32 = 352), so `cam.y` stays 0 for this whole course.

## Step 2: follow, and draw through it
<!-- bite: 6093b7f8-96a8-4490-9371-535a01049233 -->

Create the camera and font in `main.py` (the font after `set_mode`, since fonts need Pygame initialised):

```python
from camera import Camera, follow

cam = Camera()
font = pygame.font.Font(None, 20)      # Pygame's built-in font, 20 px

# in update(dt), after Ada moves (and after the fall respawn from lesson 09):
follow(cam, ada, level.cols * TILE)
```

Then every world drawing call subtracts the camera. The tile loop from [[game-development/libraries/pygame/07-the-level-as-a-grid|lesson 07]] becomes:

```python
cam_x = round(cam.x)
for ty in range(level.height):
    for tx in range(level.cols):
        if is_solid(level, tx, ty):
            pygame.draw.rect(screen, ROOF, (tx * TILE - cam_x, ty * TILE, TILE, TILE))
for puff in puffs:
    if not puff.got:
        pygame.draw.rect(screen, PUFF, (round(puff.x) - cam_x, round(puff.y), puff.w, puff.h))
pygame.draw.rect(screen, ADA, (round(ada.x) - cam_x, round(ada.y), ada.w, ada.h))
```

Read it as: *world position minus camera*. Tiles need no rounding — `tx * TILE` is whole — but Ada and the puff-puff move in fractions, so round them (and `cam.x`) or the pixels shimmer while scrolling. `to_screen()` from Step 1 is the same subtraction for a single point; the draw loop writes it inline because it reads faster there.

On top of the world, in screen coordinates that never scroll, the HUD counter — `font.render` makes a small Surface of text, and `blit` draws that Surface on the screen:

```python
got = sum(1 for puff in puffs if puff.got)
hud = font.render(f"Puff-puff {got}/{len(puffs)}", True, (17, 24, 39))
screen.blit(hud, (12, 10))
```

**Done when** Ada can run the whole level, the view only scrolls once she's past the middle area, it stops scrolling at both ends (no sky past the level), and the puff-puff counter stays in the top-left corner while the world slides under it.

## Step 3: test it
<!-- bite: 0211d201-1d84-4c4f-a5b5-88b23902cbf8 -->

Make `test_camera.py`:

```python
import unittest

from camera import Camera, follow, to_screen
from collide import Box

LEVEL_W = 40 * 32       # 1280


def centre_box(centre):
    return Box(centre - 10, 0, 20, 28)


class TestCamera(unittest.TestCase):
    def test_moves_only_past_the_dead_zone(self):
        cam = Camera()
        follow(cam, centre_box(400), LEVEL_W)
        self.assertEqual(cam.x, 16)            # centre 400 is 16 px past the edge at 384

    def test_stays_inside_the_zone(self):
        cam = Camera()
        follow(cam, centre_box(100), LEVEL_W)
        self.assertEqual(cam.x, 0)

    def test_clamps_to_the_level(self):
        cam = Camera(x=500)
        follow(cam, centre_box(1260), LEVEL_W)
        self.assertEqual(cam.x, 640)           # 1280 - 640
        cam = Camera(x=100)
        follow(cam, centre_box(380), LEVEL_W)
        self.assertEqual(cam.x, 100)           # inside the zone, no move

    def test_to_screen(self):
        cam = Camera(x=300)
        self.assertEqual(to_screen(cam, 900, 40), (600, 40))
        self.assertEqual(to_screen(cam, 512.4, 0), (212, 0))


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_camera -v`.

**Done when** the four tests pass: moving 16, staying inside the zone, clamping at 0 and 640, and a point at level x = 900 drawn at screen x = 600 when the camera is at 300.

## Your project so far
<!-- bite: 614ad68a-2ab4-47fb-97a9-7e28198dac49 -->

```text
rooftop-runner/
├── main.py             follow() in update; world drawn minus cam.x; HUD in screen coords
├── camera.py           Camera, follow, to_screen
├── player.py, collide.py, level.py, input.py, loop.py
└── test_*.py
```

## Common pitfalls
<!-- bite: b1817b72-360c-4fc4-bb15-05a644f0cdea -->

1. **Subtracting the camera from the HUD too.** Everything drawn through the world offset scrolls; the HUD is drawn *after*, at screen coordinates, with no subtraction. Mixing the two sends the counter sliding off screen.
2. **Forgetting to round `cam.x`.** A fractional camera offset makes every tile shimmer by a pixel at a time while scrolling. Round the offset (and fractional positions) when drawing, never in the physics.
3. **Following in `draw`.** Follow in `update`, with the world, so the camera moves in fixed steps too and a paused game ([[game-development/libraries/pygame/16-screens-menus-and-the-hud|lesson 16]]) freezes the camera with everything else.

## Check your understanding
<!-- bite: 7aa37ea6-e0ad-4e3d-8e3e-23cbb036706b -->

1. <!-- q: exact id="aefb192e" answer="66" -->
   The camera is at 0, the window is 640 wide, and the dead zone is 64 px either side of the middle. Ada's centre is at 450. Where does `follow` put the camera?

   <details><summary>Answer</summary>

   **Formula:** zone edge $= cam.x + \text{VIEW\_W}/2 + \text{DEAD\_ZONE}$, then $cam.x += centre - \text{edge}$. **What we know:** the zone's right edge is $0 + 320 + 64 = 384$. $450 - 384 = \mathbf{66}$, so the camera moves to 66.

   </details>

2. <!-- q: exact id="b7a9a64b" answer="1360" -->
   A level is 2000 px wide and the window 640. What is the largest `cam.x` after clamping?

   <details><summary>Answer</summary>

   **Formula:** $\text{level width} - \text{VIEW\_W}$. $2000 - 640 = \mathbf{1360}$.

   </details>

3. <!-- q: exact id="62ebae8d" answer="212" -->
   `to_screen` rounds to whole pixels. The camera is at 300 and a puff-puff is at level $x = 512.4$. What $sx$ does `to_screen` return?

   <details><summary>Answer</summary>

   **Formula:** $sx = \text{round}(x - cam.x)$. $\text{round}(512.4 - 300) = \text{round}(212.4) = \mathbf{212}$.

   </details>

## Before moving on
<!-- bite: 0daef4ad-44db-4aa6-a1cc-6f6e384b734c -->

You're done when the whole level scrolls into view as Ada runs, the view stops dead at both ends, the HUD stays put, and the tests pass.

**Next:** [[game-development/libraries/pygame/12-sprites-and-animation|Sprites and Animation]]. Ada is still a blue box. Time for her sprite sheet.

## About this lesson
<!-- bite: 24756079-90b1-4ac1-80b9-c84b49af5e93 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/11-the-camera/index|Canvas and Three.js 10]] with the same dead zone and numbers.
- **Written:** 2026-12-12.
