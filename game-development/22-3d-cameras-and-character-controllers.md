---
id: 6ed5d2e5-14a4-437c-ad00-c6ce4bf2e657
---

# 3D Cameras and Character Controllers

**A character controller is the code that turns the player's input into the character's movement: how fast, which way, and what stops it.**

## Before you start
<!-- bite: 078e79b9-0064-4ce0-b556-495bfa8816ff -->

You've done [[game-development/20-space-and-transforms|Space and Transforms]] and [[game-development/21-the-3d-rendering-pipeline|The 3D Rendering Pipeline]]. [[game-development/11-cameras|Cameras]] did the 2D version of following.

After this lesson you will be able to:

- place a third-person camera behind a character from a distance, a pitch and a yaw;
- smooth the camera's movement the same way at any frame rate;
- turn key presses into a movement direction relative to the camera;
- stop a round character walking through a box-shaped stall, and let it slide along walls.

## What a character controller is
<!-- bite: 43829b91-a0a6-49c6-ac6b-250090bf8b9c -->

In Rooftop Runner the camera slid left and right, and → always meant right. In 3D the camera swings round behind Ada. So which way should W move her: north, or "away from the camera"? In 3D it comes paired with a **camera rig**, the code that decides where the camera sits and what it looks at, because "forward" means "the way the camera looks".

Market Maze uses the most common pair in 3D games: a **third-person** camera that follows Ada from behind and above, and a controller where W always walks away from the camera.

## Think of it like this
<!-- bite: 6ffe6ff1-1ab4-4755-81e0-1a50d72da3ba -->

Think of a person filming a friend walking through the market on a phone, from a few steps behind. When the friend turns down a new aisle, the filmer swings round behind them again, smoothly, not in a jerk. And if you shout "go forward!" at your friend while watching the phone, you mean "forward on the screen", whichever way that is in the market.

Where the picture stops working: a real filmer bumps into stalls. Our camera, for now, passes through them.

## Terms used in this lesson
<!-- bite: 5351df89-b8ee-41ef-b586-97aacdd6a1bb -->

1. **Third-person camera**: A third-person camera shows the player's character from outside, usually behind and above.
2. **Pitch**: Pitch is how far the camera tilts down (or up), as an angle.
3. **Camera-relative movement**: Camera-relative movement means the keys move the character in directions measured from the camera's facing, not the world's.
4. **Damping**: Damping is moving a value part of the way towards its target each step, so it eases in instead of jumping.
5. **Capsule**: A capsule is a cylinder with rounded ends, the usual collision shape for a walking character. Seen from above it's a circle.

## 1. Forward and right from a yaw
<!-- bite: 099da863-49e9-41d7-9522-9cd1df9df463 -->

The camera's yaw $\psi$ is how far it has turned about y. At yaw 0 it looks along −z. Turning by $\psi$ (the rule from [[game-development/20-space-and-transforms|lesson 20]]) gives:

$$\text{forward} = (-\sin\psi,\; 0,\; -\cos\psi), \qquad \text{right} = (\cos\psi,\; 0,\; -\sin\psi)$$

In words: at yaw 0, forward is −z and right is +x. As the camera turns, both turn with it. Both stay flat (y = 0), so looking down doesn't make Ada walk into the floor.

![Seen from above: at camera yaw 0, forward is -z and right is +x, so W and D together move along (0.7071, 0, -0.7071); at yaw 90, W moves along -x](images/gd3-camera-relative.svg)

## 2. Where the camera sits
<!-- bite: d516080c-5767-47e0-a8df-7fe48600d38e -->

The camera aims at a **look point** 1 m above Ada's feet and sits a distance $d$ behind it, tilted down by pitch $p$:

$$\text{camera} = \text{look} + d\,(\sin\psi\cos p,\;\; \sin p,\;\; \cos\psi\cos p)$$

In words: go back along the camera's own forward direction (that's the $+\sin\psi$, $+\cos\psi$), shortened by $\cos p$, and up by $d \sin p$.

![The follow camera seen from the side: 6 m from Ada at a 30 degree pitch, so 5.196 m back and 3 m up from a point 1 m above her feet](images/gd3-follow-camera.svg)

## 3. Worked examples: the camera
<!-- bite: ed9ccb7a-538b-44ed-a1a1-390031bbf02d -->

Market Maze: $d = 6$ m, $p = 30°$. So back $6\cos 30° = 5.196$ m and up $6\sin 30° = 3$ m.

**Example 1: yaw 0.** Ada at (3, 0, 3), look point (3, 1, 3). Camera = (3 + 0, 1 + 3, 3 + 5.196) = **(3, 4, 8.196)**: behind her on the +z side, looking towards −z.

**Example 2: yaw 90°.** $\sin 90° = 1$, $\cos 90° = 0$. Camera = (3 + 5.196, 4, 3) = **(8.196, 4, 3)**: now behind her on the +x side, looking along −x.

**Example 3: yaw 180°, Ada at the origin.** Camera = (0, 4, −5.196). It's in front of where it was, looking along +z.

## 4. Smoothing the camera
<!-- bite: 0570cecc-b02d-46c5-b874-5b2e50fb44a5 -->

Snapping the camera to its spot every step looks stiff. Instead, each step move it a fraction $t$ of the way:

$$\text{cam} \leftarrow \text{cam} + t\,(\text{target} - \text{cam}), \qquad t = 1 - e^{-k\,\Delta t}$$

In words: close the same *share* of the gap each second, whatever the frame rate. $k$ says how stiff: bigger is snappier.

**Example 4.** $k = 10$, $\Delta t = 1/60$: $t = 1 - e^{-1/6} = 0.1535$. The camera is 2 m from where it wants to be; after one step the gap is $2 \times (1 - 0.1535) = $ **1.693 m**. After one second (60 steps) it's $2e^{-10} = 0.00009$ m: arrived.

Why not just $t = 0.15$? At 144 Hz that runs 144 times a second instead of 60, and the camera gets snappier on a faster screen: the frame-rate bug from [[game-development/03-frame-time-and-delta-time|Frame Time and Delta Time]] again. With $1 - e^{-k\Delta t}$, 144 small steps close exactly the same gap as 60 bigger ones.

## 5. Moving relative to the camera
<!-- bite: ce1779be-5888-415a-b4bc-e53013c1bbe7 -->

Read the keys as two numbers: $i_x$ (D is +1, A is −1) and $i_z$ (W is +1, S is −1). Then

$$\text{move} = \text{normalise}(i_x\,\text{right} + i_z\,\text{forward})$$

and Ada's velocity is move × speed (4 m/s).

**Example 5: W + D at yaw 0.** right (1, 0, 0) + forward (0, 0, −1) = (1, 0, −1). Length $\sqrt 2$, so normalised **(0.7071, 0, −0.7071)**. One step of 1/60 s moves $0.7071 \times 4 / 60 = 0.0471$ m along each axis.

Without normalising, diagonal is $\sqrt 2 = 1.41$ times faster than straight, and every player finds out.

**Example 6: W at yaw 90°.** forward = (−1, 0, 0): Ada walks along **−x**, away from the camera, which is on her +x side.

**Facing.** Ada turns to face her movement: yaw = atan2(−move.x, −move.z). Moving (1, 0, 0) gives atan2(−1, 0) = **−90°**.

## 6. Bumping into stalls
<!-- bite: 59ccc99e-79ef-4430-9836-5adbdb5b31dd -->

Seen from above, Ada is a circle of radius 0.4 m and a stall is a box. To push the circle out:

1. Find the box's **nearest point** to the circle's centre: clamp the centre's x into the box's x range and its z into the z range.
2. If that point is closer than the radius, push the centre straight away from it until the distance is exactly the radius.

![A circle of radius 0.4 against a stall box from x 4 to 6: at (3.7, 3) it overlaps by 0.1 and is pushed to (3.6, 3); at the corner it is pushed out diagonally](images/gd3-push-out.svg)

## 7. Worked examples: pushing out
<!-- bite: 6ffdde79-9ac6-4b79-b05e-0495ecdd20c0 -->

The stall covers x 4 to 6 and z 2 to 4.

**Example 7: the side.** Ada at (3.7, 3.0). Nearest point (4, 3), distance 0.3, overlap 0.1. Push 0.1 along −x: **(3.6, 3.0)**.

**Example 8: the corner.** Ada at (3.8, 1.8). Nearest point (4, 2), the corner. Distance $\sqrt{0.04 + 0.04} = 0.2828$. Push $0.4 - 0.2828 = 0.1172$ along (−0.7071, −0.7071): **(3.7172, 1.7172)**. She slides round the corner instead of catching on it, the 3D answer to the corner snag from [[game-development/09-collision-response|Collision Response]].

**Example 9: clear.** Ada at (3.5, 3.0): distance 0.5 ≥ 0.4, no push.

**Sliding along a wall comes free.** Walk diagonally into the stall's side: the push undoes only the part of the step that went into the wall, and the part along the wall stays.

## Common pitfalls
<!-- bite: 6e181f0c-9d33-4f2b-9e86-9958cc969b6e -->

1. **Moving in world directions.** W walks along −z whatever the camera does, and the controls feel broken the moment the camera turns.
2. **Forgetting to normalise.** Diagonals are 41% faster.
3. **A fixed lerp share.** `cam += 0.1 * gap` depends on the frame rate. Use $1 - e^{-k\Delta t}$.
4. **A box for the character.** A box catches on every corner it scrapes. A circle (a capsule in 3D) slides.

## Check your understanding
<!-- bite: 834df3e0-177e-4e0e-ac29-45e0415e632b -->

1. <!-- q: exact id="55825d19" answer="(10, 4, 9.196)" accept="10,4,9.196|10, 4, 9.196" -->
   Camera distance 6 m, pitch 30°, look point 1 m above Ada. Ada is at (10, 0, 4) and the yaw is 0. Where is the camera?

   <details><summary>Answer</summary>

   Look point (10, 1, 4). Back 5.196 along +z and up 3: (10, 4, 9.196).

   </details>

2. <!-- q: mcq id="6321a37f" -->
   The camera's yaw is 90°. The player presses S (back). Which way does the character move?

   - [ ] −x
   - [x] +x
   - [ ] −z
   - [ ] +z

   <details><summary>Answer</summary>

   At yaw 90° forward is (−1, 0, 0), so back is (1, 0, 0): +x, towards the camera.

   </details>

3. <!-- q: open id="f597ce2d" -->
   Why is the camera's smoothing share worked out as $1 - e^{-k\Delta t}$ instead of a fixed number like 0.15?

   <details><summary>Answer</summary>

   A fixed share applied every frame closes more of the gap per second on a faster screen, so the camera behaves differently at 60 Hz and 144 Hz. $1 - e^{-k\Delta t}$ closes the same share per second whatever the step size.

   </details>

## Check your understanding: worked problems
<!-- bite: 6ada88d4-dbeb-42fc-b866-c2c1f895f6d7 -->

1. <!-- q: exact id="9c282b59" answer="0.080" accept="0.08" tolerance="0.001" -->
   $k = 5$ and $\Delta t = 1/60$. What share of the gap does the camera close in one step?

   <details><summary>Answer</summary>

   $1 - e^{-5/60} = 1 - e^{-0.0833} = 0.080$.

   </details>

2. <!-- q: exact id="be144fbc" answer="(6.4, 3)" accept="6.4,3|6.4, 3|(6.4, 3.0)" -->
   A stall covers x 4 to 6 and z 2 to 4. A circle of radius 0.4 has its centre at (6.2, 3.0). Where is it pushed to?

   <details><summary>Answer</summary>

   Nearest point (6, 3), distance 0.2, overlap 0.2. Push along +x: (6.4, 3.0).

   </details>

3. <!-- q: exact id="730370e3" answer="0.0667" tolerance="0.0001" -->
   Speed 4 m/s, one step of 1/60 s, holding W only. How far does Ada move in that step?

   <details><summary>Answer</summary>

   4 / 60 = 0.0667 m. Only one key, so the direction already has length 1.

   </details>

## Before moving on
<!-- bite: 2c8af292-a818-4f17-a07d-56898b1a2cf3 -->

You can place and smooth a follow camera, turn keys into camera-relative movement with the right speed on diagonals, and push a round character out of a box so it slides.

**Next:** [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games 1: The 3D Frame Budget]]. The market draws and Ada walks it. Now fit all of that into 16.67 ms.

## Do it in your tool
<!-- bite: b57a85d2-151b-40ae-b5bc-b2c0c9b93d18 -->

- [[game-development/libraries/canvas-threejs/24-a-third-person-camera/index|Canvas and Three.js: A Third-Person Camera]]
- [[game-development/libraries/canvas-threejs/25-moving-relative-to-the-camera/index|Canvas and Three.js: Moving Relative to the Camera]]
- [[game-development/libraries/canvas-threejs/26-colliding-with-stalls/index|Canvas and Three.js: Colliding with Stalls]]

## About this lesson
<!-- bite: a76a07f3-8977-409c-90ad-8a4cb6395781 -->

- **Level:** intermediate. A core lesson of [[game-development/index|Game Development]].
- **Checked:** the camera positions, the 0.1535 and 0.080 shares, the move vectors and the three push-outs are asserted by `scripts/diagrams/gamedev3d.py`, which also checks that 144 small steps and 60 big ones close the same gap.
- **Written:** 2026-12-09.
