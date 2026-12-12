---
id: 962c58a5-a077-41a9-8145-e9d45da085c7
---

# Sprites and Animation

**A sprite sheet is one image holding many 32 × 32 pictures; animation is choosing which picture to draw, and copying that square out of the sheet with `subsurface`.** Ada's sheet has a row per animation — idle, run, jump, fall — and `anim.py` picks the row from what Ada is doing and the column from how long she has been doing it. Facing is a flipped copy of the frame, made once at load, not every frame.

## Before you start
<!-- bite: 88820761-658f-4c18-8adb-aea2a6f6d1b2 -->

You have [[game-development/libraries/pygame/11-the-camera|The Camera]]: the whole level scrolls and Ada is a 20 × 28 blue rectangle. Read [[game-development/12-sprites-and-animation|Sprites and Animation]], which works the source rectangles through four examples.

After this lesson you will be able to:

- load Ada's sheet with `load_sized_svg` and cut frames from it with `subsurface`;
- pick the animation and frame with `anim.py`;
- mirror Ada to face left with a flipped copy, made once.

## Terms used in this lesson
<!-- bite: 691d61c6-2fe5-483c-b6d2-933dd76604fb -->

1. **Sprite sheet**: A sprite sheet is one image containing every picture of a character, laid out in a grid: here 6 columns × 4 rows of 32 × 32 px frames.
2. **Frame**: A frame is one picture in the sheet — one pose. Animation is showing frames in sequence, 12 per second for the run.
3. **Subsurface**: A subsurface is a Surface that is a copy-window into part of another Surface: `sheet.subsurface((sx, sy, 32, 32))` is the frame at that corner, drawn with `blit` like any image.

## Where we stopped
<!-- bite: d214b987-ad2d-4a18-94ff-7a86b2af6151 -->

Ada is a blue rectangle that faces nowhere. `player.facing` (lesson 10) already remembers which way she last ran; nothing draws it yet.

## Step 1: the sheet
<!-- bite: 9e0b87ec-d0f0-4e46-bffc-2955787c4477 -->

Download Ada's sheet into the project folder with the other assets:

```bash
curl -o ada-sheet.svg https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/ada-sheet.svg
```

Pygame-ce loads SVG directly: `pygame.image.load_sized_svg(path, (192, 128))` rasterises it at its native size (6 × 32 = 192 wide, 4 × 32 = 128 tall), and `convert_alpha()` puts it in the screen's pixel format with transparency kept. If your build is older than pygame-ce 2.4, `pygame.image.load(path)` does the same job at native size.

![Ada's sprite sheet: rows idle, run, jump and fall; run at 0.30 s is frame 3, at sx = 96, sy = 32](../../images/gd-sprite-sheet.svg)

## Step 2: the module
<!-- bite: 9613ae5f-4812-4e90-adda-32a4fe6f91b0 -->

Make `anim.py` — pure logic, no Pygame, so the tests need no window:

```python
# Which picture of Ada to draw: pick the animation from what she's doing,
# then the frame from how long she's been doing it.
from dataclasses import dataclass

FRAME = 32    # each picture in the sheet is 32 x 32 px

# name -> (row, frame count, frames per second)
ANIMS = {
    "idle": (0, 2, 2),
    "run": (1, 6, 12),
    "jump": (2, 1, 1),
    "fall": (3, 1, 1),
}


def pick_anim(p) -> str:
    if not p.on_ground:
        return "jump" if p.vy < 0 else "fall"
    return "run" if abs(p.vx) > 10 else "idle"


@dataclass
class Animator:
    name: str = "idle"
    time: float = 0.0


# Call once per step. Switching animation starts the new one from its first frame.
def tick(a: Animator, name: str, dt: float) -> None:
    if name != a.name:
        a.name = name
        a.time = 0.0
    else:
        a.time += dt


# The top-left corner of the part of the sheet to copy for the current frame
def source_rect(a: Animator) -> tuple[int, int]:
    row, frames, fps = ANIMS[a.name]
    frame = int(a.time * fps) % frames
    return frame * FRAME, row * FRAME
```

## Step 3: draw her
<!-- bite: e33daa68-4231-4bb6-bdc2-013da3379e76 -->

In `main.py`, load the sheet after `set_mode` and cut every frame once — including a horizontally flipped copy of each, so drawing never flips anything:

```python
from anim import FRAME, ANIMS, Animator, pick_anim, source_rect, tick

sheet = pygame.image.load_sized_svg(
    Path(__file__).parent / "ada-sheet.svg", (192, 128)).convert_alpha()
frames = {}
for name, (row, count, _fps) in ANIMS.items():
    pieces = []
    for i in range(count):
        frame = sheet.subsurface((i * FRAME, row * FRAME, FRAME, FRAME))
        pieces.append((frame, pygame.transform.flip(frame, True, False)))
    frames[name] = pieces
anim = Animator()
```

(`convert_alpha()` needs a display mode to exist, which is why the sheet loads after `set_mode`, not at import time. The frame is 32 × 32 but Ada's box is 20 × 28, so a flipped copy per frame is drawn for her 10-odd frames and then thrown away — made once here instead.)

In `update(dt)`, after Ada moves and the camera follows:

```python
tick(anim, pick_anim(ada), dt)
```

And in `draw()`, replacing Ada's rectangle — centred on her box, standing on her feet, minus the camera like everything else in the world:

```python
sx, _sy = source_rect(anim)
normal, flipped = frames[anim.name][sx // FRAME]
picture = normal if ada.facing >= 0 else flipped
screen.blit(picture, (round(ada.x + ada.w / 2) - FRAME // 2 - cam_x,
                      round(ada.y + ada.h - FRAME)))
```

**Done when** Ada breathes slowly standing still (idle, 2 frames at 2 fps), her legs cycle when she runs (6 frames at 12 fps), she shows the jump pose going up and the fall pose coming down — and she faces whichever way she last ran.

## Step 4: test it
<!-- bite: 320447ca-6a86-4020-8062-b7d1e5ae6fd9 -->

Make `test_anim.py`:

```python
import unittest

from anim import Animator, pick_anim, source_rect, tick


class FakeBody:
    def __init__(self, vx=0, vy=0, on_ground=True):
        self.vx = vx
        self.vy = vy
        self.on_ground = on_ground


class TestAnim(unittest.TestCase):
    def test_pick(self):
        self.assertEqual(pick_anim(FakeBody()), "idle")
        self.assertEqual(pick_anim(FakeBody(vx=200)), "run")
        self.assertEqual(pick_anim(FakeBody(vy=-100, on_ground=False)), "jump")
        self.assertEqual(pick_anim(FakeBody(vy=100, on_ground=False)), "fall")

    def test_source_rect(self):
        self.assertEqual(source_rect(Animator("run", 0.30)), (96, 32))
        self.assertEqual(source_rect(Animator("idle", 0.75)), (32, 0))
        self.assertEqual(source_rect(Animator("run", 0.5)), (0, 32))
        self.assertEqual(source_rect(Animator("jump", 0.0)), (0, 64))

    def test_switch_restarts_time(self):
        a = Animator("idle", 0.75)
        tick(a, "run", 1 / 60)
        self.assertEqual((a.name, a.time), ("run", 0.0))
        tick(a, "run", 1 / 60)
        self.assertAlmostEqual(a.time, 1 / 60)


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_anim -v`.

**Done when** the three tests pass: the four animations from her state, the four source rectangles, and a change restarting time at 0.

## Your project so far
<!-- bite: 59b1ca63-9a55-4dd0-a001-b4718218a445 -->

```text
rooftop-runner/
├── ada-sheet.svg       the sprite sheet (6 x 4 frames of 32 px)
├── main.py             tick() in update; blit the current frame in draw
├── anim.py             ANIMS, pick_anim, tick, source_rect
├── camera.py, player.py, collide.py, level.py, input.py, loop.py
└── test_*.py
```

## Common pitfalls
<!-- bite: dce117f9-5bee-4cfa-8009-ac05217786b9 -->

1. **Flipping a frame every draw.** `pygame.transform.flip` allocates a new Surface, and doing it 60 times a second spends the frame budget on copies. Make both orientations once at load, as above, and pick between them.
2. **Drawing the frame at her box's top-left.** Her frame is 32 × 32, her box 20 × 28. Centre the frame on the box and stand its bottom on her feet, or she floats 4 px above every roof.
3. **Ticking in `draw`.** Animation time belongs to the world: tick in `update`, in fixed steps, so a stuttery frame doesn't skip poses.
4. **Loading the sheet before `set_mode`.** `convert_alpha()` needs a display to convert *to*; load after the window exists.

## Check your understanding
<!-- bite: 794428e4-79c2-421d-9314-d66cd7f98c98 -->

1. <!-- q: exact id="a43fdde3" answer="128" -->
   The run animation has 6 frames at 12 fps, 32 px wide each. It has been playing for 0.9 s. What is $sx$?

   <details><summary>Answer</summary>

   **Formula:** $\text{frame} = \lfloor t \times fps \rfloor \bmod \text{frames}$, $sx = \text{frame} \times 32$. **What we know:** $\lfloor 0.9 \times 12 \rfloor = \lfloor 10.8 \rfloor = 10$; $10 \bmod 6 = 4$; $sx = 4 \times 32 = \mathbf{128}$.

   </details>

2. <!-- q: exact id="0123471b" answer="0" -->
   The idle animation has 2 frames at 2 fps, 32 px wide. It has been playing for 1.2 s. What is $sx$?

   <details><summary>Answer</summary>

   **Formula:** as above. $\lfloor 1.2 \times 2 \rfloor = 2$; $2 \bmod 2 = 0$; $sx = 0 \times 32 = \mathbf{0}$ — back to the first frame.

   </details>

3. <!-- q: mcq id="6c615bc0" -->
   Ada's box is 20 × 28 and her frame is 32 × 32. Where should the frame be drawn?

   - [x] centred on her box, with its bottom at her feet
   - [ ] at her box's top-left corner
   - [ ] centred on her box, with its top at her head

   <details><summary>Answer</summary>

   Centred across her and standing on the same line as her feet, so she looks like she's on the roof. The extra height goes above her box, where her head and hair are drawn anyway.

   </details>

## Before moving on
<!-- bite: abd927e3-bb82-43da-9bfe-ccc29f508e21 -->

You're done when Ada animates and faces both ways, the tests pass, and you can say where frame (96, 32) sits in the sheet and which animation it belongs to.

**Next:** [[game-development/libraries/pygame/13-goats-1|Goats 1: Patrol]]. Ada looks alive. The roofs need a guard.

## About this lesson
<!-- bite: 711ddaad-8327-4e98-8503-1438bba955ee -->

- **Not run by you yet:** every test here was run against the lesson code while writing it, but the lesson stays in labs/README.md, "Labs not run yet", until you have run it in your project and the tests pass there.
- **Level:** beginner. Lesson 12 of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/11-sprites-and-animation/index|Canvas and Three.js 11]] with the same sheet and numbers.
- **Written:** 2026-12-12.
