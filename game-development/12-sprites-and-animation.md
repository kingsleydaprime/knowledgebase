---
id: 53bcdc60-490c-40db-a536-c94360e095f5
---

# Sprites and Animation

The camera follows a blue box. How does one image become a character who runs, jumps and breathes?

## Before you start
<!-- bite: a6fceb1f-8d3a-4e18-b524-4b76f05241fa -->

You've done [[game-development/11-cameras|Cameras]] and [[game-development/06-movement-and-gravity|Movement and Gravity]].

After this lesson you will be able to:

- cut one frame out of a sprite sheet with a source rectangle;
- pick the animation from what the character is doing;
- pick the frame from how long the animation has been playing;
- face left by mirroring instead of drawing a second set of frames.

## What a sprite sheet is
<!-- bite: 540de7ee-0523-4c90-9aa8-4afdd9e9caa6 -->

A **sprite** is a small 2D picture drawn in a game. A **sprite sheet** is many sprites packed into one image on a grid. Ada's sheet is 6 columns × 4 rows of 32 × 32 px frames: one row per animation.

Loading one image instead of twenty is faster, and drawing from one image is cheaper for the graphics card. To draw a frame you copy one 32 × 32 square of the sheet, called the **source rectangle**, onto the screen.

## Think of it like this
<!-- bite: 70c0d638-9c96-4a11-b40f-9d57cc62c631 -->

A flip book: each page is the same character a little further into a step, and flicking the pages makes it move. A sprite sheet is the whole flip book printed on one page in rows, and the game is the thumb deciding which picture to show now. Where the picture stops working: a flip book only plays one animation, front to back; the game jumps between rows whenever Ada starts running, jumping or falling.

## Terms used in this lesson
<!-- bite: 2bcf9bd3-19f5-404c-9099-fda271319581 -->

1. **Frame**: Here a frame is one picture in an animation. (It also means one redraw of the screen; the two are different things, and an animation frame usually lasts several screen frames.)
2. **Source rectangle**: The source rectangle is the part of the sprite sheet to copy, given by its top-left corner (sx, sy) and size.
3. **Frames per second of an animation**: An animation's fps is how many of its pictures it shows per second. Ada's run plays at 12, slower than the game's 60.
4. **State-driven animation**: This means choosing the animation from the character's state (on the ground, moving, rising, falling) rather than from which key is pressed.

## 1. The sheet
<!-- bite: da73df2d-19a5-4324-b438-3fbca9a7f135 -->

![Ada's sprite sheet as a grid of 32 px cells: rows are idle (2 frames at 2 fps), run (6 at 12 fps), jump (1) and fall (1); run at 0.30 s is frame 3, copied from sx = 96, sy = 32](images/gd-sprite-sheet.svg)

| Animation | Row | Frames | Speed |
|---|---|---|---|
| idle | 0 | 2 | 2 fps (a slow breath) |
| run | 1 | 6 | 12 fps |
| jump | 2 | 1 | — |
| fall | 3 | 1 | — |

## 2. Which animation
<!-- bite: f131c7e7-bbe3-4104-bce9-19de5f82d2fd -->

Ask, in order:

1. Not on the ground and going up (`vy` < 0)? **jump**.
2. Not on the ground otherwise? **fall**.
3. On the ground and moving faster than 10 px/s sideways? **run**.
4. Otherwise: **idle**.

The 10 px/s threshold stops one leftover frame of "run" while she slows to a stop. This reads her state, not the keyboard: if a goat knocks her sideways she still plays "run" or "fall" correctly, though no key was pressed.

## 3. Which frame
<!-- bite: 5b1abc37-5f7e-4ac3-9aac-3c9e797074b4 -->

Each animation remembers how long it's been playing. The frame is that time multiplied by the animation's speed, rounded down, and wrapped round by the number of frames:

```ts
frame = Math.floor(time * fps) % frames;
sx = frame * 32;
sy = row * 32;
```

When the animation changes, its time goes back to 0, so a jump always starts from its first frame.

## 4. Worked examples
<!-- bite: 804e3c3a-5541-42bc-9d81-b2876b565b9c -->

**Example 1: running for 0.30 s.** floor(0.30 × 12) = floor(3.6) = 3; 3 % 6 = 3. Frame 3: **sx = 96, sy = 32**.

**Example 2: running for 0.50 s.** floor(0.50 × 12) = 6; 6 % 6 = 0. Back to frame 0: **sx = 0, sy = 32**. The `%` is what makes it loop.

**Example 3: idle for 0.75 s.** floor(0.75 × 2) = floor(1.5) = 1; 1 % 2 = 1. **sx = 32, sy = 0**: the breath-out frame.

**Example 4: in the air going up.** `vy` = −300 and not on the ground: **jump**, row 2, the only frame: **sx = 0, sy = 64**.

## 5. Facing left
<!-- bite: 0150b09b-9dc3-4221-aa08-b87f31cd309b -->

There's no "run left" row. To face left, the game draws the same frame mirrored: flip the drawing horizontally around the middle of Ada. Every tool has this: the canvas's `scale(-1, 1)`, Pygame's `transform.flip`, raylib's negative source width, Godot's `flip_h`, Unity's `flipX`. Half the art for the same result.

The sprite is 32 × 32 but Ada's collision box is 20 × 28. Draw the frame centred on her box with its bottom at her feet, so the picture can be a little bigger than what collides.

## Common pitfalls
<!-- bite: 64a4effd-cce4-444c-90d8-1d2017deae9f -->

1. **Choosing animation from keys.** Holding right against a wall plays "run" on the spot. Use velocity.
2. **Not resetting time on a change.** A jump that starts from frame 3 of the last animation looks broken.
3. **Blurry pixel art.** Scaling a 32 px frame up with smoothing on blurs it. Turn image smoothing off and draw at whole pixels.
4. **Drawing the sprite at the box's corner.** The 32 px picture then sits 6 px off. Centre it and align the feet.

## Check your understanding
<!-- bite: 171ebf1d-1425-4f5b-9864-cec9bf63b1b7 -->

1. <!-- q: exact id="d5e6f7a9" answer="128" -->
   Frames are 32 px. A run animation is on frame 4. What is sx?

   <details><summary>Answer</summary>

   4 × 32 = 128.

   </details>

2. <!-- q: mcq id="b9c0d1e3" -->
   A character isn't on the ground and `vy` = +250 (moving down the screen). Which animation plays?

   - [ ] idle
   - [ ] run
   - [ ] jump
   - [x] fall

   <details><summary>Answer</summary>

   Fall: in the air and moving down (positive `vy` is downwards).

   </details>

3. <!-- q: open id="f3a4b5c7" -->
   Why choose the animation from the character's velocity instead of from which key is held?

   <details><summary>Answer</summary>

   The velocity says what she's really doing. Holding right against a wall would play "run" on the spot if we used keys; being knocked back by an enemy moves her with no key held. Reading her state always matches what the player sees.

   </details>

## Check your understanding: worked problems
<!-- bite: ae8a60a9-cca4-48ca-8aee-42dad08208f2 -->

1. <!-- q: exact id="d7e8f9a1" answer="2" -->
   An animation has 5 frames at 10 fps and has been playing for 1.2 s. Which frame number shows (counting from 0)?

   <details><summary>Answer</summary>

   floor(1.2 × 10) = 12; 12 % 5 = 2.

   </details>

2. <!-- q: exact id="b1c2d3e5" answer="(64, 96)" accept="64,96|64, 96" -->
   Frames are 32 px. The animation is on row 3, frame 2. What is the source rectangle's corner (sx, sy)?

   <details><summary>Answer</summary>

   sx = 2 × 32 = 64, sy = 3 × 32 = 96.

   </details>

3. <!-- q: exact id="f5a6b7c9" answer="1" -->
   An idle animation has 2 frames at 2 fps. After 2.6 s, which frame shows?

   <details><summary>Answer</summary>

   floor(2.6 × 2) = 5; 5 % 2 = 1.

   </details>

## Before moving on
<!-- bite: d6792e90-360a-4ba7-ad92-ceb2616504f9 -->

You can work out the source rectangle for any animation and time, and say how a character faces left without new art.

**Next:** [[game-development/13-enemy-state-machines|Enemy State Machines]]. Ada looks alive. The rooftops need someone guarding them.

## Do it in your tool
<!-- bite: 5ce7b00a-1ec6-4983-8dec-0eb6c0b8f720 -->

- [[game-development/libraries/canvas-threejs/11-sprites-and-animation/index|Canvas and Three.js: Sprites and Animation]]

## About this lesson
<!-- bite: 4275d9ec-109e-4278-9d21-3af60fa0a8d7 -->

- **Level:** beginner. Core lesson 12 of [[game-development/index|Game Development]].
- **Checked:** the source rectangles in the examples are asserted by `scripts/diagrams/gamedev.py`, which also draws the sprite sheet ([`game-development/data/ada-sheet.svg`](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/ada-sheet.svg)).
- **Written:** 2026-12-09.
