---
id: 92fbee37-0bbb-4eb4-83e8-62f861b94ca5
---

# Collision Response

Ada is inside a rooftop. Where exactly do we put her back, and how does she know she's standing?

## Before you start
<!-- bite: db93c690-91df-4f3d-8ae5-8c4fb5e8c192 -->

You've done [[game-development/08-collision-detection|Collision Detection]] and [[game-development/07-tile-maps|Tile Maps]].

After this lesson you will be able to:

- move a box through a tile map one axis at a time, pushing it back to the edge of any solid tile;
- set "on the ground" when a fall is stopped by a tile;
- explain why one axis at a time avoids getting stuck on corners;
- check that nothing can move fast enough to pass through a tile.

## What collision response is
<!-- bite: 6a7a87dc-680f-4f60-83cb-757273f53986 -->

**Collision response** is deciding what happens when two things overlap. For a character and the level, the answer is almost always the same: put the character back at the edge of what it hit, and stop its velocity in that direction. If the edge was below it, it's now standing on the ground.

The method most 2D platformers use is simple and reliable: **move on x and resolve, then move on y and resolve.** Never both at once.

## Think of it like this
<!-- bite: 7687b1b1-dd49-4f15-9e8d-197a9868b4e5 -->

Walk into a dark room towards a wall. You step forward; your hand touches the wall; you step back until you're just touching it. Now step down off a stair: your foot moves down, meets the floor, and stops there. You did the sideways part and the downward part separately, and each one only ever had one thing to fix. Where the picture stops working: you feel the wall before going into it, but a game finds out only after it has moved the box inside, and then backs it out.

## Terms used in this lesson
<!-- bite: 41e9fd4c-b9cd-4d8a-acea-97abc7088d8e -->

1. **Resolve**: To resolve a collision is to move a box out of what it overlaps, back to the edge it crossed.
2. **On the ground**: A box is on the ground in a step when moving it down was stopped by a solid tile. Jumping is only allowed from the ground.
3. **Tunnelling**: Tunnelling is a fast object moving so far in one step that it ends up on the far side of a thin wall, without ever overlapping it.
4. **Epsilon**: An epsilon is a tiny number, here 0.001 px, subtracted from a right or bottom edge so that a box exactly touching a tile isn't counted as inside it.

## 1. Moving on x
<!-- bite: 4682e532-b4c9-4a95-add5-51d65825f77c -->

1. Add `dx` to x.
2. Find the column the box's leading edge is now in: its right edge if moving right, its left edge if moving left.
3. Check every row the box covers, top to bottom. If any of those tiles is solid, put the box flush against that tile and set `vx` to 0.

## 1. Moving on x: a worked push-back
<!-- bite: 25779024-dca8-4425-8d6b-d6b719a156d0 -->

Worked: a wall fills tile column 5, which covers x = 160 to 192. Ada is at x = 138, 20 px wide, so her right edge is at 158. She runs right at 220 px/s.

![Moving right into a wall: the box moves 3.67 px, its right edge 161.67 is inside column 5, so it is pushed back to x = 140](images/gd-resolve-x.svg)

- This step, dx = 220 × 1/60 = 3.67 px. Her right edge moves to 158 + 3.67 = 161.67.
- 161.67 ÷ 32 = 5.05, so the right edge is in column 5, which is solid.
- Push back: x = 5 × 32 − 20 = **140**. Her right edge is now exactly 160, touching the wall. `vx` = 0.

## 2. Moving on y, and landing
<!-- bite: 0c6e8ede-49a1-4543-96f7-5b20b0a1d04f -->

The same three steps on y. When the box was moving **down** and is stopped, that's a landing: set "on the ground" to true.

Worked: the floor's top is at y = 64 (row 2). Ada is falling at the top speed, 900 px/s, with her top at y = 34 (feet at 62).

- dy = 900 × 1/60 = 15 px. Her feet move to 62 + 15 = 77.
- 77 ÷ 32 = 2.4, row 2, solid.
- Push back: y = 2 × 32 − 28 = **36**. Feet at 64, exactly on the floor. `vy` = 0, on the ground = true.

Standing still works the same way. Each step gravity adds 30 px/s to `vy`, she sinks 0.5 px into the floor, gets pushed back, and "on the ground" is set again. That tiny push every step is what tells the game she can jump.

## 3. Why one axis at a time
<!-- bite: 81e2a508-5431-47ee-bfa4-e00db2eaafea -->

![Moving x then y: a box resting on the floor slides along it, because checking x first never finds the floor beside it](images/gd-why-axis.svg)

Picture Ada running right along the floor. If we moved her on x **and** y at once, she'd end up a little inside the floor **and** a little further right. Is she inside the floor because she fell, or because she ran into a step? The overlap alone can't say, and the wrong guess snags her on the seams between floor tiles.

Doing x first, her box moves right but her feet are still exactly on the floor line, touching, not overlapping, so x finds nothing. Then y moves her down 0.5 px, finds the floor, and pushes her up. Each axis only ever has one thing to fix.

## 4. No tunnelling
<!-- bite: 1f28e317-08f9-4947-9a3f-a6a2b3120af9 -->

The method checks where the box **ends up**. A box that moves more than a whole tile in one step could jump from one side of a tile to the other and never overlap it. So check the fastest anything can move:

- Falling: at most 900 px/s, so 900 ÷ 60 = **15 px** a step.
- Running: at most 220 px/s, so **3.67 px** a step.

Both are well under 32 px, so nothing tunnels. That's the real reason Rooftop Runner caps the falling speed. A game with bullets or very thin walls needs other tools (smaller steps, or sweeping the box along its path), covered in [[game-development/24-game-physics|Game Physics]].

## Common pitfalls
<!-- bite: 32a55add-eae6-4614-820d-fcbcc88ee76e -->

1. **Forgetting the epsilon.** A box at x = 140 with width 20 has its right edge at exactly 160, the first pixel of column 5. Without subtracting 0.001, it's counted as inside the wall while standing still against it.
2. **Checking only one row.** Ada is 28 px tall and can cover two rows. Check every row (or column) the box spans.
3. **Not clearing "on the ground" before moving.** Set it to false, then let the y move set it to true. Otherwise she can jump in mid-air after walking off a ledge.
4. **Resolving both axes from one overlap.** Snags on tile seams, the classic bug.

## Check your understanding
<!-- bite: 9d9211a4-23bd-4518-8367-720445b6d6c1 -->

1. <!-- q: mcq id="f1e2d3c4" -->
   Why does a platformer move and resolve x first, then y, instead of both together?

   - [ ] it's faster to compute
   - [x] each move then has only one direction to fix, so the box never snags on tile seams
   - [ ] it uses less memory
   - [ ] it stops tunnelling

   <details><summary>Answer</summary>

   One axis at a time means an overlap after an x move can only be a wall, and after a y move only a floor or ceiling, so the push-back is always in the right direction.

   </details>

2. <!-- q: exact id="b5a6f7e8" answer="104" -->
   Tiles are 32 px. A box 24 px wide moves right and its right edge ends up inside solid column 4. Where is the box's x after it's pushed back?

   <details><summary>Answer</summary>

   x = 4 × 32 − 24 = 128 − 24 = 104.

   </details>

3. <!-- q: exact id="d9c0b1a2" answer="96" -->
   Tiles are 32 px. A box moving left ends up with its left edge inside solid column 2. Where is its x after the push back?

   <details><summary>Answer</summary>

   It goes to the right edge of column 2: x = (2 + 1) × 32 = 96.

   </details>

4. <!-- q: exact id="f3e4d5c6" answer="20" -->
   A game caps falling speed at 1200 px/s and steps at 1/60 s. How many pixels can a falling box move in one step?

   <details><summary>Answer</summary>

   1200 ÷ 60 = 20 px, less than a 32 px tile, so it can't tunnel through one.

   </details>

5. <!-- q: open id="b7a8f9e0" -->
   A standing character is pushed up out of the floor every single step. Why is that useful rather than wasteful?

   <details><summary>Answer</summary>

   Gravity pulls her slightly into the floor each step and the y move pushes her back. That push is what sets "on the ground" for this step, which is what allows a jump. It also means walking off a ledge is detected straight away: the step she's over nothing, nothing pushes her back, and she starts to fall.

   </details>

## Check your understanding: worked problems
<!-- bite: ebea18f3-a95c-4acd-9416-43a4cbca523f -->

1. <!-- q: exact id="d1c2b3a4" answer="132" -->
   Tiles are 32 px. A box 28 px tall falls and its bottom edge ends up inside solid row 5. Where is its y (top edge) after the push back?

   <details><summary>Answer</summary>

   y = 5 × 32 − 28 = 160 − 28 = 132.

   </details>

2. <!-- q: mcq id="f5e6d7c8" -->
   Tiles are 32 px and column 2 is solid. A box at x = 40, 20 px wide, moves right by 6 px. What happens?

   - [x] it's pushed back to x = 44
   - [ ] it's pushed back to x = 40
   - [ ] nothing: it doesn't reach the wall

   <details><summary>Answer</summary>

   Its right edge goes from 60 to 66. Column 2 starts at 2 × 32 = 64, so 66 is inside it. Push back: x = 64 − 20 = 44, right edge exactly at 64.

   </details>

## Before moving on
<!-- bite: a68fcbf0-9859-468c-b241-adada8b289d8 -->

You can move a box into a tile by hand, push it back to the right edge, and say when it's on the ground.

**Next:** [[game-development/10-game-feel|Game Feel]]. Ada now runs and lands properly, and the jump is honest but harsh: miss the ledge by one frame and nothing happens. Next we make it feel fair.

## Do it in your tool
<!-- bite: f60928c1-7f2f-4874-bb78-2b1b7901df85 -->

- [[game-development/libraries/canvas-threejs/08-collisions-2/index|Canvas and Three.js: Collisions 2]]

## About this lesson
<!-- bite: 8988667e-b02f-4ea4-8e11-b6729ee3c349 -->

- **Level:** intermediate. Core lesson 9 of [[game-development/index|Game Development]].
- **Checked:** the wall push to x = 140, the landing at y = 36 and the 15 px and 3.67 px per-step limits are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
