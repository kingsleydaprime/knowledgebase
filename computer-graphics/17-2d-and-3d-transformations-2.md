---
id: bd70e1e2-e039-4df7-9339-41dd98c22d6b
---

# 2D and 3D Transformations 2: Matrices in 3D

3D transformations are the 2D ones with one more coordinate: 4 × 4 matrices instead of 3 × 3.

## Before you start
<!-- bite: e36af743-1cf8-4926-8d2c-d8ae41aa0a29 -->

You can write and compose 2D transforms as 3 × 3 homogeneous matrices and rotate about a pivot ([[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]]), and you know $\cos 90° = 0$, $\sin 90° = 1$.

**After this note you will be able to:**
1. Write the 4 × 4 matrices for 3D translation, scaling, and rotation about $x$, $y$ and $z$.
2. Convert between 3D points and homogeneous coordinates, and say what each block of a 4 × 4 matrix does.
3. Rotate a point about an axis that does not pass through the origin.
4. Plan a 3D transform from features (apex, base centre, size) and write it as a product.

## What a 3D transformation is
<!-- bite: b1bd1387-e108-4f8a-be9b-a6af97d2f719 -->

A 3D transformation moves, resizes or turns an object in space, written as a 4 × 4 matrix. It is the same idea as in 2D: the extra coordinate makes translation a multiplication, so a whole chain of moves becomes one matrix. Every 3D game moves every object, every frame, this way.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: 3972bc24-164a-42aa-acee-5f1225ada885 -->

The paper shape from the last lesson is now a toy in your hand. You can still slide it and stretch it, but now you can turn it three different ways: tip it forward like a nod, spin it like a top, or roll it sideways. Each of those is its own grid of numbers, and order still matters: nod-then-spin ends differently from spin-then-nod.

**Where the analogy stops working.** You turn a toy about its own middle. The matrices turn everything about the origin, so a toy sitting away from the origin swings round in a wide circle unless you first move it to the origin.

## Terms used in 3D transformations
<!-- bite: 1d0bd39d-26dc-414a-9415-ee1a8cf3f33e -->

1. **Rotation axis**: This is the line a 3D rotation turns about. Points on it do not move.
2. **Right-handed axes**: This is the usual way of placing $x$, $y$ and $z$: point your right hand's fingers along $x$ and curl them towards $y$, and your thumb points along $z$.
3. **Point at infinity**: This is a homogeneous point whose last coordinate $W$ is 0. It has no position, only a direction.
4. **Key features**: These are the few points and sizes that pin down where an object is, like a cone's apex, base centre and radius.

## 1. 3D transformations (4 × 4)
<!-- bite: 2a05423a-0636-44d0-8582-785cd6a084b2 -->

**Translation** has $t_x, t_y, t_z$ in the right-hand column. **Scaling** has the diagonal $(s_x, s_y, s_z, 1)$. **Rotations** about the axes (right-handed, anticlockwise looking toward the origin), with $c = \cos\theta$, $s = \sin\theta$:

$$R_x = \begin{pmatrix} 1&0&0&0 \\ 0&c&-s&0 \\ 0&s&c&0 \\ 0&0&0&1 \end{pmatrix}\quad R_y = \begin{pmatrix} c&0&s&0 \\ 0&1&0&0 \\ -s&0&c&0 \\ 0&0&0&1 \end{pmatrix}\quad R_z = \begin{pmatrix} c&-s&0&0 \\ s&c&0&0 \\ 0&0&1&0 \\ 0&0&0&1 \end{pmatrix}$$

**A rotation about one axis leaves that axis's row and column as the identity** and puts cos and sin in the other two. (Note $R_y$'s signs are swapped relative to the others — because going $z \to x$ is the positive direction about $y$.)

## Seeing the three rotations
<!-- bite: 00d00d41-7900-43a1-bf9a-eed30cb0ec27 -->

![The three 3D rotations, each by 90 degrees. Rotating about z turns the x direction into y. Rotating about x turns y into z. Rotating about y turns z into x. The positive direction always follows the cycle x, y, z, x, which is why the y-rotation matrix has its sine signs swapped compared with the other two](images/sweep-3d-rotations.svg)

Each rotation turns one axis into the next in the cycle $x \to y \to z \to x$ and leaves its own axis fixed. For $R_y$ the turn is $z \to x$, which is why its $\sin$ signs sit the other way round.

## Homogeneous coordinates in 3D
<!-- bite: 68b6db4c-a775-4ac2-9e9a-e38af83b4f1e -->

**Conversion:** $(x, y, z)$ becomes $(x, y, z, 1)$. Any $(wx, wy, wz, w)$ with $w \ne 0$ is the same point. **To go back, divide by the last coordinate**: $(X, Y, Z, W) \to (X/W,\; Y/W,\; Z/W)$, which needs $W \ne 0$. **A point with $W = 0$ is a point at infinity — a direction.**

**The four blocks of a general 4 × 4 matrix** (the usual layout):

$$\begin{pmatrix} a_{11} & a_{12} & a_{13} & b_1 \\ a_{21} & a_{22} & a_{23} & b_2 \\ a_{31} & a_{32} & a_{33} & b_3 \\ c_1 & c_2 & c_3 & d \end{pmatrix}$$

| Block | Coefficients | What it does |
|---|---|---|
| Top-left 3 × 3 | $a_{11}$ … $a_{33}$ | **Linear transforms**: rotation, scaling, shear, reflection |
| Right-hand column | $b_1$ … $b_3$ | **Translation** |
| Bottom row | $c_1$ … $c_3$ | **Perspective (projection)** |
| Bottom-right | $d$ | **Overall uniform scaling** via $W$; 1 for an ordinary matrix |

**A projection shows up as a bottom row that is not $(0, 0, 0, 1)$** — exactly the $-1$ in [[computer-graphics/28-the-transform-pipeline|note 28]]'s perspective matrix.

## Seeing the four blocks
<!-- bite: 25c6ebd3-daca-4fed-932e-ddb6e60b3b09 -->

![The four blocks of a 4 by 4 transformation matrix: the top-left 3 by 3 does rotation, scaling, shear and reflection; the right-hand column is translation; the bottom row is perspective; the bottom-right number is overall scale. To return from homogeneous coordinates, divide by the last one: (4, 6, 8, 2) is the point (2, 3, 4). With a last coordinate of 0, (1, 0, 0, 0) is a direction, not a point](images/sweep-homogeneous-blocks.svg)

The colours match the table: blue for the linear part, orange for translation, purple for perspective, green for overall scale. Dividing by the last coordinate turns $(4, 6, 8, 2)$ back into the point $(2, 3, 4)$.

## Worked: rotation about an arbitrary axis
<!-- bite: 1b568cae-073b-4bba-a44c-7d142e64ffac -->

Rotate $(3,1,2)$ by 90° anticlockwise about **the line through $(2,1,0)$ parallel to the $z$-axis**, then scale by 2 about the origin.

1. Translate by $(-2,-1,0)$: $(1, 0, 2)$.
2. Rotate about $z$ ($(x, y) \to (-y, x)$): $(0, 1, 2)$.
3. Translate back by $(2,1,0)$: $(2, 2, 2)$.
4. Scale by 2: **$(4, 4, 4)$**.

As a product with row vectors: $T(-2,-1,0)\,R_z(90°)\,T(2,1,0)\,S(2,2,2)$. **The pattern — move the axis to the origin, rotate, move back — works for any axis.** For an axis not parallel to a coordinate axis, first rotate the axis onto a coordinate axis, rotate about it, then undo that alignment.

## 2. The "make these features end up there" method
<!-- bite: fe7e113e-ab73-4946-9375-61108de85e77 -->

For questions like the cone in SSG 511 Q4:

1. **Describe the object by a few key features.** For a cone: the apex, the centre of the base, the height, and the base radius.
2. **Work out where the same features must end up.**

## The method, step 3: compare old and new
<!-- bite: 6ceedd02-bbff-468c-996e-19172d827b96 -->

3. **Compare old and new:**
   - **A change of size is a scaling.** If it differs along different directions (say along the cone's axis and across it), do it in the object's own axes first, while the object still sits at the origin.
   - **A change in the direction of an axis is a rotation.** The rotation axis is the cross product of the old and new directions, and the angle comes from $\cos\theta = \frac{\mathbf a\cdot\mathbf b}{|\mathbf a||\mathbf b|}$. Or use a sequence of rotations about $x$, $y$ and $z$.
   - **A change of position is a translation, done last.**
4. **Write each matrix, then multiply them in order.** With column vectors $M = T\,R\,S$, so the scaling is applied first.

> **Sanity-check the plan on the features before writing any matrix.** Apply your sequence to the apex and the base centre in your head — both must land on their targets, and the distance between them must be the new height.

## Common pitfalls
<!-- bite: a324e925-ef6c-406e-a0d8-954d4aba0f7c -->

1. **Translating first** in a feature-matching problem, then scaling — the scale then moves the object.
2. **Forgetting that $R_y$'s sine signs are swapped.**
3. **Rotating about a coordinate axis when the question names a different axis.** Move the axis to the origin first, then move it back.
4. **Dividing by $W$ when $W = 0$.** That point is a direction, not a position.

## Check your understanding
<!-- bite: 7e139168-feeb-4f39-a316-97f7ffa0ef39 -->

Try each one before you open the answer.

1. <!-- q: gap id="b03de4c3" answers="2|2.0;2|2.0;2|2.0" -->
   Fill in the gaps. Rotate (3, 1, 2) by 90° about the line through (2, 1, 0) parallel to the z-axis. The point lands at (___, ___, ___).

   <details><summary>Answer</summary>

   (2, 2, 2). Translate by (−2, −1, 0) to get (1, 0, 2), rotate about z to get (0, 1, 2), then translate back.

   </details>

2. <!-- q: mcq id="8f2f31c4" -->
   A 4 × 4 matrix has bottom row (0, 0, 1, 0). What kind of transform is it?

   - [ ] A translation
   - [ ] A rotation about z
   - [x] A projection (perspective)

   <details><summary>Answer</summary>

   A projection: W becomes z, so dividing by W divides by depth — perspective.

   </details>

3. <!-- q: open id="c909510e" -->
   Why must the translation come last in "scale, rotate, then place"?

   <details><summary>Answer</summary>

   Scaling and rotation are about the origin; once the object is moved away, they would also move (and swing) it.

   </details>

## Check your understanding: worked problems
<!-- bite: 59a5a19c-a213-4f5a-a0c9-97263ea95074 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="5b80d3f6" answers="0;2;5" -->
   Fill in the gaps. Rotate the point (2, 0, 5) by 90° about the z-axis with $R_z$. It lands at (___, ___, ___).

   <details><summary>Answer</summary>

   (0, 2, 5). With c = 0 and s = 1: x' = 0 × 2 − 1 × 0 = 0, y' = 1 × 2 + 0 × 0 = 2, and z is unchanged because the rotation is about z.

   </details>

2. <!-- q: gap id="e16c4a97" answers="2;1;3" -->
   Fill in the gaps. The homogeneous point (6, 3, 9, 3) is the 3D point (___, ___, ___).

   <details><summary>Answer</summary>

   (2, 1, 3). Divide the first three coordinates by the last one, W = 3.

   </details>

3. <!-- q: gap id="a9e27c15" answers="0;0;1" -->
   Fill in the gaps. Rotate the point (0, 1, 0) by 90° about the x-axis with $R_x$. It lands at (___, ___, ___).

   <details><summary>Answer</summary>

   (0, 0, 1). With c = 0 and s = 1: x is unchanged, y' = 0 × 1 − 1 × 0 = 0, and z' = 1 × 1 + 0 × 0 = 1. The y-axis turns onto the z-axis.

   </details>

## Practice — independent task
<!-- bite: 39312da4-680f-4be6-b65c-4dbff114b0e5 -->

**Exam Q4** (see the [[computer-graphics/37-ssg-511-question-bank|question bank]] for the full wording) — the cone: apex $(0,1,0)$, base of diameter 1 centred at the origin, to apex $(-1,2,-3)$, base centred at $(1,4,-3)$, diameter 2. Name the transforms, their order, and the product.

**Done when** your sequence passes the feature check: the apex and base centre land on their targets, and the distance between them is the new height.

## Before moving on
<!-- bite: cd2decbf-69d6-4e1a-ae3a-c627dc2a3f16 -->

You can write 4 × 4 matrices for 3D moves, read the blocks of a 4 × 4 matrix, rotate about any axis, and plan a transform from an object's features. **Next:** [[computer-graphics/18-chaikins-algorithm|Chaikin's Algorithm: Corner Cutting]]. Every shape so far has had straight edges. Curves start by cutting corners off a polygon, using the line formula from [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]].

## Related
<!-- bite: 48dd116e-a57f-47ba-9a7b-9e8edef88f27 -->
- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] — model/view/projection, the normal matrix
- [[robotics/05-rigid-body-transforms|Rigid Body Transforms]] — rotations and quaternions in depth
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 49ca644a-7dc0-48cc-b1bf-8e19cc01d6cb -->

**Level:** Intermediate. **Covers:** 3D translation, scaling and rotation as 4 × 4 homogeneous matrices; what each block of a 4 × 4 matrix does; rotation about an arbitrary axis; and the "move this object so its features end up there" method for 3D questions.

Part 1 of the course. [[computer-graphics/28-the-transform-pipeline|Note 28]] uses these matrices in the camera pipeline; [[robotics/05-rigid-body-transforms|Rigid Body Transforms]] goes deeper on rotations. **This note is the by-hand, exam version.**
