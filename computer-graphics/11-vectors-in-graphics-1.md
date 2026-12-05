---
id: 2624171f-c76c-4e6a-ae26-47942b23dede
---

# Vectors in Graphics 1: Points, Directions and w

Graphics stores almost everything as vectors, and it adds a fourth number, $w$, so the computer can tell a point from a direction.

## Before you start
<!-- bite: 6edcc4f6-bfcc-4b8d-b4ce-5f953f439853 -->

This lesson uses vectors without teaching them again. You need [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]] from the maths subject: a point versus a vector, $B - A$ as head minus tail, start + journey = destination, length and unit vectors.

**After this lesson you will be able to:**
1. Name what vectors hold in a graphics program.
2. Say why graphics stores a fourth number $w$, and which value a point and a direction get.
3. Tell the two meanings of "vector graphics" apart.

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

This is exactly the point-versus-vector idea from [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]], stored as one number. These four-number vectors $(x, y, z, w)$ are called **homogeneous coordinates**, and lesson 14 does the matrix side.

## Worked: what moves and what doesn't
<!-- bite: 0cf55222-1031-4682-b1c6-51647ab79089 -->

A scene holds a corner at $(2, 3, 0)$ and a light direction $(0, -1, 0)$. Stored with $w$:

$$\text{corner} = (2, 3, 0, 1), \qquad \text{light} = (0, -1, 0, 0)$$

Move the scene by $(4, 1, 0)$. Each one picks up the move $w$ times:

$$\text{corner: } (2, 3, 0) + 1 \times (4, 1, 0) = (6, 4, 0), \qquad \text{light: } (0, -1, 0) + 0 \times (4, 1, 0) = (0, -1, 0)$$

The corner moves; the light still points straight down. That's the picture above, with new numbers.

## "Vector graphics" means something else
<!-- bite: f608338e-8c96-4e52-acb8-d816a7c96e4a -->

Careful: you'll also hear "vector graphics", and that is a different meaning. A **vector graphics** image (an SVG file, a PDF drawing, a font) stores shapes as maths: lines, curves and fills. A **raster** image (a photo, a PNG) stores a grid of pixels.

Vector graphics can be scaled to any size without going blocky, because the computer redraws the shapes at the new size. The curves inside them are Bézier curves, which you'll build in the curves lessons. Both meanings come from the same root: describing things with directions and coordinates instead of pixels.

## Common pitfalls
<!-- bite: 65b9d780-657f-426f-a2eb-0638513c1481 -->

1. **Giving a direction $w = 1$.** It then picks up every move, so a light or a normal drifts when the scene moves.
2. **Giving a point $w = 0$.** It ignores every move, so a corner stays behind when its shape moves.
3. **Mixing up the two meanings of "vector graphics".** An SVG logo is vector graphics; the vectors in this lesson are the maths inside every kind of picture.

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

## Before moving on
<!-- bite: eddd6626-6188-4042-b165-ae5707733af9 -->

You can list what vectors hold in graphics, store a point with $w = 1$ and a direction with $w = 0$, say why, and tell vector graphics from the vectors inside every picture. **Next:** [[computer-graphics/12-vectors-in-graphics-2|Vectors in Graphics 2: Lerp, Rays and Triangles]], which takes the line formula from maths Vectors 2 and uses it to blend colours, aim rays and fill triangles.

## Related
<!-- bite: 8f522393-4cb7-4726-9e51-64f9300fb9c1 -->

- [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1 (maths)]]: points, vectors and $B - A$
- [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]]: moving vectors with matrices, and $w$ in full
- [[computer-graphics/40-ssg-511-formula-sheet|Formula sheet]]
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 2d82f44d-7791-4533-b3c8-8be4fdf27c42 -->

**Level:** Beginner. **Covers:** what vectors hold in graphics; $w = 1$ for points and $w = 0$ for directions (homogeneous coordinates); the other meaning of "vector graphics".

Part 1 of 3 on vectors in graphics, in Part 1 of the course, after [[computer-graphics/10-polygon-filling|note 10]]. Until 2026-12-01 this was "Vectors 1" and taught vectors from scratch; the plain vector maths now lives in [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|maths Vectors 1]], and this lesson keeps only what graphics adds.
