---
id: 358c5a6c-f621-4c0f-847b-e80d4dd807d3
---

# Collision Detection

**Collision detection is answering "are these two things touching?".**

## Before you start
<!-- bite: cf83ffaa-8700-41c2-8081-5f93bb6e6ac0 -->

You've done [[game-development/07-tile-maps|Tile Maps]]: you can turn pixels into tiles.

After this lesson you will be able to:

- test whether two axis-aligned boxes overlap, with four comparisons;
- work out by how much they overlap on each axis;
- tell overlapping from just touching.

## What collision detection is
<!-- bite: 18666734-32c2-4568-986a-2a7c9e5f0de0 -->

The map knows what's solid, and Ada is a box. How does a game tell, 60 times a second, whether two boxes touch? Collision detection says nothing about what to do next; that's **collision response**, the next lesson. Games split the two because detection is a yes-or-no question asked thousands of times a frame, and response is a decision about the game.

Almost every 2D game checks collisions with **boxes**, not with the exact shape of the character. A box around Ada is slightly wrong at the corners, nobody notices at full speed, and the test is very cheap.

## Think of it like this
<!-- bite: b2dc1da1-e7db-4076-b980-d5ac0d0146a7 -->

Two people stand in a queue. Their shadows on the floor overlap only if they overlap left-to-right **and** front-to-back. Stand side by side but one a metre ahead: left-to-right they overlap, front-to-back they don't, so the shadows don't touch. A box test is exactly that, done on x and on y. Where the picture stops working: shadows have soft edges; boxes have exact ones, so "just touching" needs a rule.

## Terms used in this lesson
<!-- bite: 9a5b2730-38c9-44fd-b9ca-f118c6b26995 -->

1. **Axis-aligned bounding box (AABB)**: This is a rectangle whose sides run straight across and straight up and down, never tilted. It's stored as its top-left corner (x, y), its width w and its height h.
2. **Overlap on an axis**: Two boxes overlap on x if their left-to-right ranges share some length, and likewise on y.
3. **Penetration**: Penetration is how far two boxes overlap on each axis: `dx` across, `dy` up and down.

## 1. The test, in words first
<!-- bite: b4744bf3-773c-459f-8bf5-0e8bbe5a713c -->

Two boxes overlap when **each one starts before the other one ends, on both axes**. On x: A's left is less than B's right, **and** B's left is less than A's right. Then the same on y. All four must be true.

```ts
function overlaps(a: Box, b: Box): boolean {
  return a.x < b.x + b.w && b.x < a.x + a.w &&    // overlap on x
         a.y < b.y + b.h && b.y < a.y + a.h;      // overlap on y
}
```

The comparisons are strict (`<`, not `<=`), so two boxes that only **touch** at an edge don't count as overlapping. Ada standing exactly on a rooftop, feet at y = 256 and roof top at y = 256, is touching, not overlapping, which is exactly what we want.

## 2. Three cases
<!-- bite: 3473230f-9cfa-451a-a3fd-bd12303581a2 -->

![Three pairs of boxes: overlapping by 20 by 20; touching at an edge, which is not overlapping; and overlapping on x but not on y](images/gd-aabb-cases.svg)

**Case 1: overlapping.** A is at (40, 40), 60 × 50. B is at (80, 70), 60 × 50.

- On x: A covers 40 to 100, B covers 80 to 140. 40 < 140 and 80 < 100: yes.
- On y: A covers 40 to 90, B covers 70 to 120. 40 < 120 and 70 < 90: yes.
- Both axes: **overlapping.**

## 2. Three cases: touching, and one axis only
<!-- bite: e7966b49-ae1d-4393-ab92-b2deb114b3b3 -->

**Case 2: touching edges.** A is at (40, 40), 60 × 50. B is at (100, 60), 60 × 50.

- On x: A covers 40 to 100, B covers 100 to 160. Is 100 < 100? No.
- One comparison fails: **not overlapping.** They share an edge at x = 100.

**Case 3: overlap on x only.** A is at (40, 40), 60 × 50. B is at (70, 110), 60 × 40.

- On x: 40 to 100 against 70 to 130: yes.
- On y: 40 to 90 against 110 to 150. Is 110 < 90? No.
- **Not overlapping**: one above the other, like the two people in the queue.

## 3. How much they overlap
<!-- bite: 0f7727a3-9306-4e90-b191-89df7a7f46d3 -->

The overlap on x is the smaller right edge minus the larger left edge; if that's negative, they don't overlap on x, so it's 0.

```ts
dx = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
dy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
```

**Case 1:** dx = min(100, 140) − max(40, 80) = 100 − 80 = **20**; dy = min(90, 120) − max(40, 70) = 90 − 70 = **20**.

**Case 2:** dx = min(100, 160) − max(40, 100) = 100 − 100 = **0** (touching); dy = min(90, 110) − max(40, 60) = **30**.

**Case 3:** dx = min(100, 130) − max(40, 70) = **30**; dy = min(90, 150) − max(40, 110) = −20, so **0**.

Penetration says how far to push things apart. It's tempting to push along whichever axis overlaps less, and some games do; the next lesson shows a simpler way that never guesses wrong for tiles.

## Common pitfalls
<!-- bite: 028e0559-2195-4ebc-9606-72af7fb4940e -->

1. **Using `<=`.** Then a box standing on the floor counts as inside it every step, and the response code pushes it around forever.
2. **Checking only one axis.** Overlap on x alone means nothing: the boxes might be far apart vertically.
3. **Storing the centre in one place and the corner in another.** Pick one meaning for (x, y), here the top-left, and use it everywhere.
4. **Box too big.** A collision box the size of the whole sprite, including hair and arms, makes players die when nothing visibly touched them. Make it a little smaller than the picture.

## Check your understanding
<!-- bite: 648a7a18-af31-4738-bb2a-c5e2baecdd73 -->

1. <!-- q: mcq id="e1f2a3b4" -->
   Box A is at (0, 0), 50 × 50. Box B is at (50, 10), 20 × 20. Using the strict test, do they overlap?

   - [ ] yes
   - [x] no, they only touch

   <details><summary>Answer</summary>

   A's right edge is 50 and B's left edge is 50. 50 < 50 is false, so they touch but don't overlap.

   </details>

2. <!-- q: exact id="c5d6e7f8" answer="15" -->
   Box A is at (10, 10), 40 × 40. Box B is at (35, 0), 40 × 30. By how much do they overlap on x?

   <details><summary>Answer</summary>

   min(50, 75) − max(10, 35) = 50 − 35 = 15.

   </details>

3. <!-- q: exact id="a9b0c1d2" answer="20" -->
   Same boxes: A at (10, 10), 40 × 40; B at (35, 0), 40 × 30. By how much do they overlap on y?

   <details><summary>Answer</summary>

   min(50, 30) − max(10, 0) = 30 − 10 = 20.

   </details>

4. <!-- q: open id="e3f4a5b6" -->
   Why do games test collisions with boxes instead of the character's exact outline?

   <details><summary>Answer</summary>

   A box test is four comparisons, cheap enough to do thousands of times a frame, and at game speed the small error at the corners isn't visible. The exact outline would cost far more for a difference players don't notice.

   </details>

## Check your understanding: worked problems
<!-- bite: 9dd23238-e2e8-449d-a39e-459df1cbf6b0 -->

1. <!-- q: mcq id="c7d8e9f0" -->
   Box A is at (100, 200), 20 × 28. Box B is at (110, 226), 32 × 32. Do they overlap?

   - [x] yes
   - [ ] no

   <details><summary>Answer</summary>

   x: 100 < 142 and 110 < 120, yes. y: 200 < 258 and 226 < 228, yes. Both axes overlap (by 10 on x and 2 on y).

   </details>

2. <!-- q: exact id="a1b2c3d5" answer="2" -->
   Same boxes: A at (100, 200), 20 × 28; B at (110, 226), 32 × 32. What is dy?

   <details><summary>Answer</summary>

   min(228, 258) − max(200, 226) = 228 − 226 = 2.

   </details>

## Before moving on
<!-- bite: 3294af27-cbb8-408a-8f9b-c710d0e33e2f -->

You can run the four comparisons by hand, work out dx and dy, and say why touching isn't overlapping.

**Next:** [[game-development/09-collision-response|Collision Response]]. We can see that Ada is inside a rooftop. Now push her out to the right place, and know whether she's standing on it.

## Do it in your tool
<!-- bite: 04f278c2-2974-444f-a988-d35a924412b3 -->

- [[game-development/libraries/canvas-threejs/08-collisions-1/index|Canvas and Three.js: Collisions 1]]

## Related
<!-- bite: 493456d9-57c6-41f5-a9c1-c5c9ef26591e -->

- [[computer-graphics/index|Computer Graphics]]: clipping uses the same edge comparisons.
- [[game-development/25-game-physics|Game Physics]]: broad phase and narrow phase, for when there are thousands of boxes.

## About this lesson
<!-- bite: 7c57fb1d-9bea-48ba-a663-bb05adea980b -->

- **Level:** beginner. A core lesson of [[game-development/index|Game Development]].
- **Checked:** the three cases and their dx, dy are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
