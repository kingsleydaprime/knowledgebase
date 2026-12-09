---
id: e4f8571e-863f-486b-8c4c-afd34fe86fa6
---

# Cameras

The level is 1280 px wide and the screen 640. Which half does the player see, and how does the view follow Ada?

## Before you start
<!-- bite: c22aff91-6237-468a-8d89-735af420c734 -->

You've done [[game-development/07-tile-maps|Tile Maps]] and [[game-development/10-game-feel|Game Feel]].

After this lesson you will be able to:

- keep the world in level coordinates and draw it through a camera offset;
- follow a character with a dead zone, so small moves don't move the view;
- clamp the camera so it never shows past the level's ends;
- convert a point between level and screen coordinates.

## What a camera is in a 2D game
<!-- bite: 41295ebf-cc14-49b0-a272-e1837d52bae9 -->

A **camera** in a 2D game is just a position: the level coordinate of the screen's top-left corner. Nothing in the world moves when the camera moves. The game draws everything shifted by the camera's position, so the window looks at a different part of the level.

```ts
screenX = levelX - camera.x;
```

If the camera is at x = 500, a puff-puff at level x = 700 is drawn at screen x = 200.

## Think of it like this
<!-- bite: fbb7b709-ee6a-495e-9ece-19cc1191bfdd -->

Hold a phone up to film a football match from the stand. The players run around the pitch; you pan the phone to keep the ball in shot. The pitch never moves, only your phone does. And a good camera person doesn't jerk the phone at every touch of the ball: they let it move about in the middle of the frame and only pan when it heads for the edge. Where the picture stops working: a phone can zoom and tilt; Rooftop Runner's camera only slides left and right.

## Terms used in this lesson
<!-- bite: 0cead442-6841-4c8e-8c22-cb13fdf808f4 -->

1. **Level coordinates**: Level coordinates are positions in the whole level, from (0, 0) to (1280, 352). All game logic uses these.
2. **Screen coordinates**: Screen coordinates are positions on the 640 × 352 canvas. Only drawing uses these.
3. **Dead zone**: The dead zone is a region in the middle of the screen where the character can move freely without the camera following.
4. **Clamp**: To clamp a number is to keep it between a lowest and a highest value.

## 1. The dead zone
<!-- bite: 7f463deb-5b4e-4172-9f9d-ffccea71a4d7 -->

Rooftop Runner's dead zone is 64 px either side of the screen's middle: from 320 − 64 = 256 to 320 + 64 = 384, in screen terms. While Ada's centre is inside it, the camera stays still. When she goes past an edge, the camera moves by exactly how far past she went.

![The camera with a dead zone: Ada's centre at 400 is 16 px past the dead zone's right edge at 384, so the camera moves 16 px](images/gd-dead-zone.svg)

## 2. Worked examples
<!-- bite: 2a65aab1-16e0-4ad6-833b-f7308ae3b9ca -->

All on level 1 (1280 px wide), screen 640 px, dead zone ±64 px.

**Example 1: past the right edge.** Camera at 0, Ada's centre at 400.

- Zone in level coordinates: 0 + 256 = 256 to 0 + 384 = 384.
- 400 > 384, past by 16. Camera moves to **16**.

**Example 2: inside the zone.** Camera at 100, Ada's centre at 380.

- Zone: 356 to 484. 380 is inside. Camera stays at **100**.

## 2. Worked examples: clamping and converting
<!-- bite: 65c241c5-a59c-4053-a385-83a36cf920e7 -->

**Example 3: clamped at the start.** Camera at 0, Ada's centre at 100 (she's near the left end).

- Zone: 256 to 384. 100 < 256, so the camera would move left by 156, to −156.
- Clamp to between 0 and 1280 − 640 = 640: camera stays at **0**. The level's left end is on screen; there's nothing further left to show.

**Example 4: clamped at the end.** Camera at 500, Ada's centre at 1260 (near the flag).

- Zone: 756 to 884. 1260 − 884 = 376 past, so the camera would go to 876.
- Clamp: the highest it may go is 640. Camera at **640**, showing level x 640 to 1280.

**Example 5: level to screen.** Camera at 640, a goat at level x = 900. On screen: 900 − 640 = **260**.

## 3. Drawing through the camera
<!-- bite: 0fd31ff2-f379-43ae-a5cb-2b0ddfab7b03 -->

Every tool has a way to shift all drawing at once:

1. Shift by −camera.x.
2. Draw the world in level coordinates.
3. Undo the shift and draw the HUD (lives, score, time) in screen coordinates, so it stays put.

Round the camera to whole pixels when you shift. Drawing at x = 103.7 makes pixel art blur and shimmer as it slides between pixels.

## Common pitfalls
<!-- bite: cb810514-5a41-458e-8418-ef365763509b -->

1. **Moving the world instead of the camera.** Changing every object's position to scroll breaks the game's logic. Positions stay in level coordinates; only drawing shifts.
2. **Following exactly.** A camera locked to Ada's centre jitters with every small step and makes some players feel sick. Use a dead zone (or smooth following).
3. **No clamp.** The view slides past the level's edge and shows empty sky beyond it.
4. **Drawing the HUD through the camera.** Then the lives counter scrolls off the screen.

## Check your understanding
<!-- bite: f6a9fe87-4e61-4aa9-91a1-77dbab78d539 -->

1. <!-- q: exact id="b1a2c3d4" answer="300" -->
   The camera is at x = 900. A puff-puff is at level x = 1200. At what screen x is it drawn?

   <details><summary>Answer</summary>

   1200 − 900 = 300.

   </details>

2. <!-- q: mcq id="e5d6f7a8" -->
   Which of these should be drawn in screen coordinates, not through the camera?

   - [ ] the rooftops
   - [ ] the goats
   - [x] the lives counter
   - [ ] the flag

   <details><summary>Answer</summary>

   The lives counter is part of the HUD and must stay in the same place on screen.

   </details>

3. <!-- q: open id="c9b0d1e2" -->
   Why does a dead zone make a platformer more comfortable to watch?

   <details><summary>Answer</summary>

   Small moves, like stepping back and forth or landing, don't move the view, so the screen only scrolls when the player is really heading somewhere. A camera locked to the character jitters with every step.

   </details>

## Check your understanding: worked problems
<!-- bite: abf4f484-aa57-414b-9257-539030d91a72 -->

1. <!-- q: exact id="a3f4e5d6" answer="40" -->
   Screen 640 px wide, dead zone ±64 px around the middle (256 to 384 on screen). The camera is at 0 and the character's centre is at 424. Where does the camera move to?

   <details><summary>Answer</summary>

   The zone's right edge is at 384; 424 − 384 = 40. Camera to 40.

   </details>

2. <!-- q: exact id="b7c8a9f0" answer="960" -->
   A level is 1600 px wide and the screen is 640. What is the largest x the camera may have?

   <details><summary>Answer</summary>

   1600 − 640 = 960.

   </details>

3. <!-- q: exact id="d1e2c3b4" answer="200" -->
   Screen 640, dead zone 256 to 384 on screen. The camera is at 200 and the character's centre is at 500. Where is the camera after following?

   <details><summary>Answer</summary>

   The zone in level coordinates is 456 to 584. 500 is inside, so the camera stays at 200.

   </details>

## Before moving on
<!-- bite: 1c3d1bdc-5a2d-4784-9138-e76f6f090545 -->

You can follow a character through a dead zone by hand, clamp the result, and convert between level and screen coordinates.

**Next:** [[game-development/12-sprites-and-animation|Sprites and Animation]]. The camera shows Ada as a blue box. Time she looked like Ada.

## Do it in your tool
<!-- bite: 4ba97fca-c3ca-4745-bd63-eb9265085917 -->

- [[game-development/libraries/canvas-threejs/10-the-camera/index|Canvas and Three.js: The Camera]]

## About this lesson
<!-- bite: 3189ff37-7c3e-4481-aa7e-a3838644e58f -->

- **Level:** beginner. Core lesson 11 of [[game-development/index|Game Development]].
- **Checked:** the follow results (16, 0, 640, staying at 100) are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
