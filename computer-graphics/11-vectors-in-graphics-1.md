---
id: 2624171f-c76c-4e6a-ae26-47942b23dede
---

# Vectors in Graphics 1: Points, Directions and w

**Graphics stores almost everything as vectors, and it adds a fourth number, $w$, so the computer can tell a point from a direction.**

## Before you start
<!-- bite: 6edcc4f6-bfcc-4b8d-b4ce-5f953f439853 -->

This lesson uses vectors without teaching them again. You need [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]] from the maths subject: a point versus a vector, $B - A$ as head minus tail, start + journey = destination, length and unit vectors.

**After this lesson you will be able to:**
1. Name what vectors hold in a graphics program.
2. Say why graphics stores a fourth number $w$, and which value a point and a direction get.
3. Work out what $w$ comes out as when you move, subtract or add points and directions, and use it to check your answer.
4. Tell the two meanings of "vector graphics" apart.

## What this lesson is
<!-- bite: d14696b2-1638-4ab1-9c6a-f1d7dead748f -->

Vectors are maths, and the maths subject teaches them. A graphics lecturer expects you to know them already and moves straight on to what graphics does with them. This lesson and the next two do the same: each one starts from a maths vectors lesson and adds only what graphics needs.

This first part covers what vectors hold in a picture, and the one extra number graphics stores with each of them.

## What vectors hold in graphics
<!-- bite: bd2db549-a78d-464e-87fc-19d35da395e0 -->

Graphics stores almost everything as vectors:

1. **Points and positions**: the $(x, y, z)$ corners (vertices) of every shape.
2. **Directions**: the way a surface faces (its **normal**), the way the light shines, the way the camera looks.
3. **Movements**: how far an object moves between two frames, and its speed (velocity).
4. **Colours**: red, green and blue as three numbers, (R, G, B), with a fourth for transparency in RGBA. Treating a colour as a vector means you can blend colours with the same maths.

A position and a direction are both three numbers, but they behave differently when you move a shape. The next section shows how the computer keeps them apart.

## Points and directions in the computer: w
<!-- bite: 3d04530e-78b7-45f8-837f-b5b397d218aa -->

Move a whole scene 5 to the right. Every corner should move. But the direction a light shines should not change at all: "straight up" is still straight up.

So graphics adds a fourth number, $w$. **A point gets $w = 1$; a direction gets $w = 0$.** When a [[computer-graphics/14-2d-and-3d-transformations-1|transformation]] matrix moves things, the move is multiplied by $w$: a point picks it up once, a direction picks it up zero times.

![Translating by (5, 0): the point (1, 2) with w = 1 moves to (6, 2), while the direction (0, 1) with w = 0, drawn as an arrow, still points straight up after the move.](images/vec-point-vs-direction-w.svg)

This is exactly the point-versus-vector idea from [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]], stored as one number. These four-number vectors $(x, y, z, w)$ are called **homogeneous coordinates**, and [[computer-graphics/14-2d-and-3d-transformations-1|lesson 14]] does the matrix side.

## Worked: what moves and what doesn't
<!-- bite: 0cf55222-1031-4682-b1c6-51647ab79089 -->

A scene holds a corner at $(2, 3, 0)$ and a light direction $(0, -1, 0)$. Stored with $w$:

$$\text{corner} = (2, 3, 0, 1), \qquad \text{light} = (0, -1, 0, 0)$$

Move the scene by $(4, 1, 0)$. Each one picks up the move $w$ times:

$$\text{corner: } (2, 3, 0) + 1 \times (4, 1, 0) = (6, 4, 0), \qquad \text{light: } (0, -1, 0) + 0 \times (4, 1, 0) = (0, -1, 0)$$

The corner moves; the light still points straight down. That's the picture above, with new numbers.

## Worked: point minus point
<!-- bite: e4bcd2bf-5453-4f01-aec0-2c83bc80ac43 -->

A camera sits at $C = (1, 1, 0)$ and looks at a target $T = (7, 9, 0)$. Which way does it look?

**Formula.** The way from $C$ to $T$ is head minus tail, $\vec{d} = T - C$ ([[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]]). In the computer, you subtract all four numbers, $w$ included.

**Knowns:** $C = (1, 1, 0, 1)$, $T = (7, 9, 0, 1)$. Both are points, so both have $w = 1$.

**Unknown:** $\vec{d} = ?$

**Put in the values:**

$$\vec{d} = (7 - 1,\ 9 - 1,\ 0 - 0,\ 1 - 1) = (6, 8, 0, 0)$$

The $w$ came out as $1 - 1 = 0$ on its own: a point minus a point is a direction. Its length is $\sqrt{6^2 + 8^2 + 0^2} = 10$.

## Point minus point: checking with w
<!-- bite: 8fb476f5-baa9-4fc8-92e7-cd0a4d2c1b5a -->

Go back the other way. Start at $C$ and travel along $\vec{d}$:

$$C + \vec{d} = (1 + 6,\ 1 + 8,\ 0 + 0,\ 1 + 0) = (7, 9, 0, 1) = T$$

A point plus a direction lands on a point, and $w = 1 + 0 = 1$ says so. That's start + journey = destination, with $w$ keeping count.

Now add the two points: $C + T = (8, 10, 0, 2)$. The $w$ is 2, which is neither a point nor a direction. Adding two places means nothing, and $w$ catches it.

| Sum | $w$ | What you get |
|---|---|---|
| point − point | $1 - 1 = 0$ | a direction |
| point + direction | $1 + 0 = 1$ | a point |
| direction + direction | $0 + 0 = 0$ | a direction |
| point + point | $1 + 1 = 2$ | not a point |

## Seeing point minus point
<!-- bite: 6c938a24-a5e4-488c-bd9f-1aff5d832e8d -->

![The camera C at (1, 1) and the target T at (7, 9), both with w = 1. An arrow from C to T is d = T − C = (6, 8, 0) with w = 0, length 10. Beside it, a table of what w comes out as for each kind of sum.](images/vec-w-point-minus-point.svg)

## Worked: a bullet when the level shifts
<!-- bite: 7ce42471-9594-47a1-b789-90f9667e6dd7 -->

A bullet is at $P = (10, 2, 0)$ and flies with velocity $\vec{v} = (3, 4, 0)$ per second. The game shifts the whole level by $(-5, 2, 0)$. Where is the bullet after the shift, which way is it flying, and where is it 2 seconds later?

**Formula.** A move adds itself $w$ times: $(x, y, z) + w \times \text{move}$, and $w$ stays the same.

**Knowns:** $P = (10, 2, 0, 1)$, $\vec{v} = (3, 4, 0, 0)$, move $= (-5, 2, 0)$.

**Unknowns:** $P$ after the shift $= ?$, $\vec{v}$ after the shift $= ?$, $P$ after 2 seconds $= ?$

**Put in the values:**

$$P: (10, 2, 0) + 1 \times (-5, 2, 0) = (5, 4, 0) \quad\Rightarrow\quad (5, 4, 0, 1)$$

$$\vec{v}: (3, 4, 0) + 0 \times (-5, 2, 0) = (3, 4, 0) \quad\Rightarrow\quad (3, 4, 0, 0)$$

## Bullet: 2 seconds later
<!-- bite: 3f98c92d-47bd-4893-a9fd-dbcf7b287447 -->

The bullet still flies the same way at the same speed, $\sqrt{3^2 + 4^2} = 5$ units per second. Each second it adds $\vec{v}$ once more:

$$P + 2\vec{v} = (5 + 2 \times 3,\ 4 + 2 \times 4,\ 0 + 0,\ 1 + 2 \times 0) = (11, 12, 0, 1)$$

The $w$ is still 1, so the answer is a point, as a bullet's place should be. If the velocity had $w = 1$ by mistake, the shift would have changed it to $(-2, 6, 0)$, and the bullet would suddenly fly the wrong way.

![The bullet before the shift at (10, 2) with its velocity arrow, shown in grey. A dashed arrow shows the shift (−5, 2, 0) to (5, 4). From there the same velocity (3, 4, 0) carries it to (8, 8) after 1 second and (11, 12) after 2 seconds.](images/vec-w-bullet-level-shift.svg)

## Worked: the bug when a normal gets w = 1
<!-- bite: 8a29e304-1e21-4b66-b5dc-33a97ba5fc9a -->

A floor faces straight up, so its normal is $\vec{n} = (0, 1, 0)$. The scene is moved by $(4, -3, 0)$. What should the normal be, and what goes wrong if someone stored it with $w = 1$?

**Formula.** As before: $(x, y, z) + w \times \text{move}$.

**Right, $w = 0$:**

$$(0, 1, 0) + 0 \times (4, -3, 0) = (0, 1, 0)$$

**Wrong, $w = 1$:**

$$(0, 1, 0) + 1 \times (4, -3, 0) = (4, -2, 0)$$

The floor still faces up, but the wrong normal now points down and to the right. A quick check catches it: a normal should have length 1, and this one has $\sqrt{4^2 + (-2)^2 + 0^2} = \sqrt{20} \approx 4.47$. When a normal's length changes after a plain move, look for a wrong $w$.

## Seeing the normal bug
<!-- bite: 9ac38f4c-9c95-4aae-a62a-67bbcd636933 -->

![The floor and its normal (0, 1, 0) before the move, in grey. After the move by (4, −3, 0) the floor sits lower and to the right. With w = 0 its normal is still (0, 1, 0), straight up. With w = 1 it becomes (4, −2, 0), length about 4.47, pointing down and to the right.](images/vec-w-normal-bug.svg)

## "Vector graphics" means something else
<!-- bite: f608338e-8c96-4e52-acb8-d816a7c96e4a -->

Careful: you'll also hear "vector graphics", and that is a different meaning. A **vector graphics** image (an SVG file, a PDF drawing, a font) stores shapes as maths: lines, curves and fills. A **raster** image (a photo, a PNG) stores a grid of pixels.

Vector graphics can be scaled to any size without going blocky, because the computer redraws the shapes at the new size. The curves inside them are Bézier curves, which you'll build in the curves lessons. Both meanings come from the same root: describing things with directions and coordinates instead of pixels.

## Common pitfalls
<!-- bite: 65b9d780-657f-426f-a2eb-0638513c1481 -->

1. **Giving a direction $w = 1$.** It then picks up every move, so a light or a normal drifts when the scene moves.
2. **Giving a point $w = 0$.** It ignores every move, so a corner stays behind when its shape moves.
3. **Adding two points.** Their $w$'s add up to 2, which is neither a point nor a direction. You wanted point minus point (a direction) or point plus direction (a point).
4. **Leaving $w$ out of the subtraction.** Do $B - A$ on all four numbers. The $w$ coming out as 0 is your check that you got a direction.
5. **Mixing up the two meanings of "vector graphics".** An SVG logo is vector graphics; the vectors in this lesson are the maths inside every kind of picture.

## Check your understanding
<!-- bite: ca49cf6d-d47d-4c19-a1ba-ec51ae47e8d8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7e59ce1a" -->
   A scene is moved 10 units to the right. Which of these changes?

   - [x] A vertex stored as (2, 3, 0, 1)
   - [ ] A light direction stored as (0, −1, 0, 0)
   - [ ] Both
   - [ ] Neither

   <details><summary>Answer</summary>

   Only the vertex. It has w = 1, so it picks up the move. The light direction has w = 0, so it ignores the move and still points straight down.

   </details>

2. <!-- q: mcq id="5954b14c" -->
   A game stores a bullet's velocity as a homogeneous vector. Which $w$ should it get?

   - [x] 0
   - [ ] 1

   <details><summary>Answer</summary>

   0. A velocity is a direction and a speed, not a place. Moving the whole level shouldn't change which way the bullet is flying.

   </details>

3. <!-- q: gap id="1e822a68" answers="6;6;1" -->
   Fill in the gaps. The point (4, 1, 0, 1) is moved by (2, 5, 0). In homogeneous form it becomes (___, ___, 0, ___).

   <details><summary>Answer</summary>

   (6, 6, 0, 1). With w = 1 the point picks up the whole move: (4 + 2, 1 + 5, 0). Its w stays 1, because it's still a point.

   </details>

4. <!-- q: mcq id="75509c64" -->
   A logo has to be printed on a business card and on a billboard without going blocky. Which kind of image should it be?

   - [x] Vector graphics, such as an SVG
   - [ ] Raster, such as a PNG

   <details><summary>Answer</summary>

   Vector graphics. It stores the shapes as maths, so the computer redraws them sharply at any size. A PNG is a fixed grid of pixels, which goes blocky when it's blown up.

   </details>

5. <!-- q: gap id="faada321" answers="3;8;6;1" -->
   Fill in the gaps. A vertex stored as (7, 2, 5, 1) is moved by (−4, 6, 1). It becomes (___, ___, ___, ___).

   <details><summary>Answer</summary>

   (3, 8, 6, 1). The w is 1, so the move is added once: (7 − 4, 2 + 6, 5 + 1) = (3, 8, 6). The w stays 1, because it's still a point.

   </details>

6. <!-- q: gap id="534eb05c" answers="4;4;0" -->
   Fill in the gaps. A wall's normal (1, 0, 0) was stored by mistake with w = 1. The scene is moved by (3, 4, 0). The normal wrongly becomes (___, ___, ___).

   <details><summary>Answer</summary>

   (4, 4, 0). With w = 1 it picks up the move: (1 + 3, 0 + 4, 0 + 0). It should have stayed (1, 0, 0). The length check shows the bug: √(4² + 4²) = √32 ≈ 5.66, not 1.

   </details>

7. <!-- q: gap id="925f4255" answers="6;8;0;0" -->
   Fill in the gaps. A = (2, 5, 1, 1) and B = (8, 13, 1, 1). Then B − A = (___, ___, ___, ___).

   <details><summary>Answer</summary>

   (6, 8, 0, 0). Subtract all four numbers: (8 − 2, 13 − 5, 1 − 1, 1 − 1). The w came out as 0, so the answer is a direction, the way from A to B.

   </details>

8. <!-- q: exact id="5af2f692" answer="7" accept="seven" -->
   A light sits at the point (1, 2, 3) and shines at the point (3, 5, 9). How long is the direction from the light to that point?

   <details><summary>Answer</summary>

   7. The direction is (3 − 1, 5 − 2, 9 − 3) = (2, 3, 6), with w = 1 − 1 = 0. Its length is √(2² + 3² + 6²) = √(4 + 9 + 36) = √49 = 7.

   </details>

9. <!-- q: mcq id="db9ece2a" -->
   A program prints the homogeneous vector (4, 1, 0, 2). What sum most likely made it?

   - [x] Two points added together
   - [ ] A point plus a direction
   - [ ] Two directions added together
   - [ ] A point minus a point

   <details><summary>Answer</summary>

   Two points added. Each point brings w = 1, so the w's add to 2. A point plus a direction gives w = 1, two directions give 0, and point minus point gives 0. A w of 2 means the sum was a mistake.

   </details>

10. <!-- q: gap id="5e9ee980" answers="9;13;0;1" -->
    Fill in the gaps. A ball is at (1, 1, 0, 1) and moves with velocity (2, 3, 0, 0) per second. After 4 seconds it is at (___, ___, ___, ___).

    <details><summary>Answer</summary>

    (9, 13, 0, 1). Add the velocity 4 times: (1 + 4 × 2, 1 + 4 × 3, 0 + 0, 1 + 4 × 0). The w is still 1, so the answer is a point.

    </details>

## Before moving on
<!-- bite: eddd6626-6188-4042-b165-ae5707733af9 -->

You can list what vectors hold in graphics, store a point with $w = 1$ and a direction with $w = 0$, say why, use $w$ to check a move or a subtraction, and tell vector graphics from the vectors inside every picture. **Next:** [[computer-graphics/12-vectors-in-graphics-2|Vectors in Graphics 2: Lerp, Rays and Triangles]], which takes the line formula from maths Vectors 2 and uses it to blend colours, aim rays and fill triangles.

## Related
<!-- bite: 8f522393-4cb7-4726-9e51-64f9300fb9c1 -->

- [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1 (maths)]]: points, vectors and $B - A$
- [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]]: moving vectors with matrices, and $w$ in full
- [[computer-graphics/41-ssg-511-formula-sheet|Formula sheet]]
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 2d82f44d-7791-4533-b3c8-8be4fdf27c42 -->

**Level:** Beginner. **Covers:** what vectors hold in graphics; $w = 1$ for points and $w = 0$ for directions (homogeneous coordinates); what $w$ comes out as when you move, subtract and add them (four worked examples); the other meaning of "vector graphics".

Part 1 of 3 on vectors in graphics, in Part 1 of the course, after [[computer-graphics/10-polygon-filling|note 10]]. Until 2026-12-01 this was "Vectors 1" and taught vectors from scratch; the plain vector maths now lives in [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|maths Vectors 1]], and this lesson keeps only what graphics adds.
