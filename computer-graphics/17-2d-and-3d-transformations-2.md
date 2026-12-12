---
id: bd70e1e2-e039-4df7-9339-41dd98c22d6b
---

# 2D and 3D Transformations 2: Matrices in 3D

3D transformations are the 2D ones with one more coordinate: 4 × 4 matrices instead of 3 × 3.

## Before you start
<!-- bite: e36af743-1cf8-4926-8d2c-d8ae41aa0a29 -->

You can write and compose 2D transforms as 3 × 3 homogeneous matrices and rotate about a pivot ([[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]]), you know $\cos 90° = 0$, $\sin 90° = 1$, and you can find the length of the vector between two points ([[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]]).

This lesson teaches each basic 3D transform the same way as Transformations 1 did in 2D: the matrix, one point worked through by hand, then a picture. Work through the examples with a pen — they are the method the exam asks for.

**After this lesson you will be able to:**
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
2. **Right-handed axes**: This is the usual way of placing $x$, $y$ and $z$: point your right-hand's fingers along $x$ and curl them towards $y$, and your thumb points along $z$.
3. **Homogeneous coordinates in 3D**: This is writing a 3D point $(x, y, z)$ as $(x, y, z, 1)$, so translation becomes a matrix multiplication too. A direction gets a $0$ instead of the $1$, as in [[computer-graphics/11-vectors-in-graphics-1|Vectors in Graphics 1]].

## More terms used in 3D transformations: directions and features
<!-- bite: e0b547d8-2ff9-47c9-900c-5aa9e9003586 -->

4. **Point at infinity**: This is a homogeneous point whose last coordinate $W$ is 0. It has no position, only a direction. A direction is written the same way, with $W = 0$, so the two words name the same thing.
5. **Affine transformation**: This is a transformation whose bottom row is $(0, 0, 0, 1)$. It keeps straight lines straight and parallel lines parallel, and it never needs dividing by $W$.
6. **Key features**: These are the few points and sizes that pin down where an object is, like a cone's apex, base centre and radius.

## 1. Translation and scaling in 3D (4 × 4)
<!-- bite: 2a05423a-0636-44d0-8582-785cd6a084b2 -->

This lesson uses **column vectors**, $p' = Mp$, the main form from [[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]]. A chain $M_3M_2M_1$ applies $M_1$ first — read it right to left.

**Translation by $(t_x, t_y, t_z)$** slides every point by the same shift. The shift sits in the right-hand column, because a point's last coordinate is $1$, so each shift gets picked up exactly once:

$$T(t_x, t_y, t_z) = \begin{pmatrix} 1 & 0 & 0 & t_x \\ 0 & 1 & 0 & t_y \\ 0 & 0 & 1 & t_z \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

## 1. Translation and scaling in 3D: scaling
<!-- bite: 6deedbef-fc61-44c3-81bf-e89f9b5a4ab3 -->

**Scaling by $(s_x, s_y, s_z)$ about the origin** multiplies each coordinate by its own factor — only the diagonal changes:

$$S(s_x, s_y, s_z) = \begin{pmatrix} s_x & 0 & 0 & 0 \\ 0 & s_y & 0 & 0 \\ 0 & 0 & s_z & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

Now push one point through both, so the extra row and column stop looking like decoration.

## Worked example 1: translation and scaling, the plain case
<!-- bite: 5064f64b-4428-4c10-9eae-fe3692a50d35 -->

**Formula.** With column vectors, $p' = Mp$, where $p = (x, y, z, 1)$. Translation adds $(t_x, t_y, t_z)$; scaling multiplies $(x, y, z)$ by $(s_x, s_y, s_z)$.

**Knowns:** the point $(1, 3, 1)$; $T(2, -1, 2)$ adds $(2, -1, 2)$; $S(3, 1, 2)$ multiplies $x$ by $3$, leaves $y$ alone, and doubles $z$.

**Unknowns:** the image under $T(2, -1, 2) = ?$, and under $S(3, 1, 2) = ?$

## Worked example 1 continued: both images
<!-- bite: 59fdcd45-f9d9-4b28-b0b6-8077670953d7 -->

**Put in the values.** First the translation, multiplying the matrix out in full:

$$\begin{pmatrix} 1 & 0 & 0 & 2 \\ 0 & 1 & 0 & -1 \\ 0 & 0 & 1 & 2 \\ 0 & 0 & 0 & 1 \end{pmatrix}\begin{pmatrix} 1 \\ 3 \\ 1 \\ 1 \end{pmatrix} = \begin{pmatrix} 3 \\ 2 \\ 3 \\ 1 \end{pmatrix} \quad\text{so } (1,3,1) \to (3,2,3)$$

The $2$, $-1$ and $2$ in the right-hand column are picked up because the point's last coordinate is $1$. The scaling goes the same way, each diagonal entry meeting its own coordinate:

| Point | After $T(2, -1, 2)$ | After $S(3, 1, 2)$ |
|---|---|---|
| (1, 3, 1) | $1+2,\ 3-1,\ 1+2$ → **(3, 2, 3)** | $3 \times 1,\ 1 \times 3,\ 2 \times 1$ → **(3, 3, 2)** |

The point just slides under the translation — same shape, same size, new place. Under the scaling it also *moves*, stretched away from the origin, because scaling is about $(0, 0, 0)$. That is the whole difference between the two easy matrices.

## Seeing worked example 1
<!-- bite: 1f72891a-b2ed-4e09-8b6a-d0b65f850984 -->

![A point (1, 3, 1) in 3D with oblique axes. Translation by (2, -1, 2) slides it to (3, 2, 3), shown by the blue arrow. Scaling by (3, 1, 2) about the origin stretches it away from the origin to (3, 3, 2), shown by the orange arrow. Grey dashed lines run from the origin to each point.](images/sweep-3d-translate-scale.svg)

Follow the blue arrow first: a slide only *adds*, so the journey from $(1, 3, 1)$ to $(3, 2, 3)$ is exactly the shift $(2, -1, 2)$. The orange journey is longer and points away from the origin — stretching about the origin always carries a point outward in the coordinates that grow.

Moving and resizing are the easy two. Turning in 3D is where a new choice appears: a turn needs an *axis*, and there are three to choose from. That is the next section.

## 2. Rotations about the three axes
<!-- bite: 313bc51f-a0b5-4bc4-afd8-a0e9787e1e73 -->

**A rotation about one axis leaves that axis's coordinate untouched and turns the other two, anticlockwise when looking from the tip of the axis back toward the origin** — right-handed, as in the terms list. With $c = \cos\theta$ and $s = \sin\theta$:

$$R_x = \begin{pmatrix} 1&0&0&0 \\ 0&c&-s&0 \\ 0&s&c&0 \\ 0&0&0&1 \end{pmatrix}\quad R_y = \begin{pmatrix} c&0&s&0 \\ 0&1&0&0 \\ -s&0&c&0 \\ 0&0&0&1 \end{pmatrix}\quad R_z = \begin{pmatrix} c&-s&0&0 \\ s&c&0&0 \\ 0&0&1&0 \\ 0&0&0&1 \end{pmatrix}$$

**A rotation about one axis leaves that axis's row and column as the identity** and puts cos and sin in the other two. (Note $R_y$'s signs are swapped relative to the others — because going $z \to x$ is the positive direction about $y$.) Remember the cycle from the picture below: the positive turn always goes $x \to y \to z \to x$.

## Seeing the three rotations
<!-- bite: 00d00d41-7900-43a1-bf9a-eed30cb0ec27 -->

![The three 3D rotations, each by 90 degrees. Rotating about z turns the x direction into y. Rotating about x turns y into z. Rotating about y turns z into x. The positive direction always follows the cycle x, y, z, x, which is why the y-rotation matrix has its sine signs swapped compared with the other two](images/sweep-3d-rotations.svg)

Each rotation turns one axis into the next in the cycle $x \to y \to z \to x$ and leaves its own axis fixed. For $R_y$ the turn is $z \to x$, which is why its $\sin$ signs sit the other way round.

Now push one point through $R_z$ first — it should feel like the 2D rotation from [[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]], with $z$ simply watching.

## Worked example 2: rotation about z by 90°
<!-- bite: 942e9d46-8b6e-4fd6-b6b4-2b652904e3ca -->

**Formula.** $R_z(\theta)$ sends $(x, y, z)$ to $(x\cos\theta - y\sin\theta,\; x\sin\theta + y\cos\theta,\; z)$. The $z$ coordinate is unchanged, because the turn is about $z$.

**Knowns:** the point $(2, 3, 4)$, and $\theta = 90°$, so $\cos 90° = 0$ and $\sin 90° = 1$.

**Unknown:** the rotated point $= ?$

## Worked example 2 continued: the z coordinate does not move
<!-- bite: 2da2c9c9-8fbc-4408-b7a3-9ff26f96e517 -->

**Put in the values:**

$$x' = 2 \times 0 - 3 \times 1 = \mathbf{-3} \qquad y' = 2 \times 1 + 3 \times 0 = \mathbf{2} \qquad z' = \mathbf{4}$$

So $(2, 3, 4)$ rotated $90°$ about $z$ lands at **$(-3, 2, 4)$**. Notice $x$ and $y$ did exactly what the 2D rotation did to $(2, 3)$ — the point swung from the $x$-side to the $y$-side, anticlockwise — while $z = 4$ sat the turn out.

## Seeing worked example 2
<!-- bite: 623fe5eb-e9b0-4cb6-80ba-d3f89ab58db5 -->

![The point (2, 3, 4) rotated 90 degrees about the z axis to (-3, 2, 4). The orange arc is its path in the plane z = 4, centred on (0, 0, 4), the red dot on the dashed z-axis. The z coordinate stays 4 the whole way round.](images/sweep-3d-rotz-point.svg)

Look at the red dot: the centre of the turn is $(0, 0, 4)$, *not* the origin. A point at height $z = 4$ turns about the axis at its own height, in the plane $z = 4$. That is why $z$ never changes — every point of the journey has the same $z$.

The $x$ and $y$ rotations work the same way, except — and this is the slip the exam is waiting for — $R_y$'s signs are swapped. The next example does both, slowly.

## Worked example 3: rotations about x and y by 90° — the $R_y$ trap
<!-- bite: 7a15f9a6-c008-4a87-ab99-a12db4a0d80b -->

**Formula.** $R_x(\theta)$ sends $(x, y, z)$ to $(x,\; y\cos\theta - z\sin\theta,\; y\sin\theta + z\cos\theta)$: $x$ unchanged, $y$ and $z$ turn. $R_y(\theta)$ sends $(x, y, z)$ to $(x\cos\theta + z\sin\theta,\; y,\; -x\sin\theta + z\cos\theta)$: $y$ unchanged, and the $\sin$ terms sit on the opposite corners from $R_x$, because the positive turn about $y$ is $z \to x$.

**Knowns:** the same point $(2, 3, 4)$ as worked example 2, and $\theta = 90°$ for both turns, so $\cos 90° = 0$ and $\sin 90° = 1$.

**Unknowns:** the image under $R_x(90°) = ?$, and under $R_y(90°) = ?$

## Worked example 3 continued: both images, and the wrong $R_y$
<!-- bite: 0200d3f3-8f9e-4361-a18c-58f7dc96561b -->

**Put in the values:**

| Turn | Working | Image |
|---|---|---|
| $R_x(90°)$ | $x' = 2$; $y' = 3 \times 0 - 4 \times 1 = -4$; $z' = 3 \times 1 + 4 \times 0 = 3$ | **(2, −4, 3)** |
| $R_y(90°)$ | $x' = 2 \times 0 + 4 \times 1 = 4$; $y' = 3$; $z' = -2 \times 1 + 4 \times 0 = -2$ | **(4, 3, −2)** |

Check each against its axis: about $x$, the $x$ coordinate stayed $2$; about $y$, the $y$ coordinate stayed $3$. Now the trap — if you copied $R_z$'s pattern into the $x$–$z$ plane you would compute $x' = -z = -4$ and $z' = x = 2$, landing at $(-4, 3, 2)$. That is not a careless slip, it is a real rotation: $R_y(-90°)$, the turn the *other* way. The cycle $x \to y \to z \to x$ is the only thing standing between the right answer and its mirror, so say the cycle out loud before you write $R_y$ down.

## Seeing worked example 3
<!-- bite: e8acf40b-b520-4ee6-88fb-f6276b2b3530 -->

![The point (2, 3, 4) rotated 90 degrees about x to (2, -4, 3), the orange arc dropping in the plane x = 2, and about y to (4, 3, -2), the blue arc swinging in the plane y = 3. Each image keeps its own axis coordinate unchanged.](images/sweep-3d-rotxy-point.svg)

Two arcs, two planes: orange stays in $x = 2$, blue stays in $y = 3$. If your $R_y$ image landed on the other side, you turned it clockwise — the sign swap is exactly the difference between the blue arc going up to $(4, 3, -2)$ and a mirror arc going down to $(-4, 3, 2)$.

Three axes, three matrices, done. But every matrix so far assumed the point already *is* $(x, y, z, 1)$. The next section is about getting in and out of that form — and about reading a 4 × 4 matrix you have never seen before.

## 3. Homogeneous coordinates in 3D
<!-- bite: 68b6db4c-a775-4ac2-9e9a-e38af83b4f1e -->

**Conversion:** $(x, y, z)$ becomes $(x, y, z, 1)$. Any $(wx, wy, wz, w)$ with $w \ne 0$ is the same point. **To go back, divide by the last coordinate**: $(X, Y, Z, W) \to (X/W,\; Y/W,\; Z/W)$, which needs $W \ne 0$. **A point with $W = 0$ is a point at infinity — a direction.**

## 3. Homogeneous coordinates in 3D: the four blocks
<!-- bite: edc37c18-aa80-40f6-8d21-dcd628e9d0c4 -->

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

Now do a conversion by hand, including the case you must *not* divide.

## Worked example 4: back from homogeneous coordinates, and a direction that will not divide
<!-- bite: e20a02b4-b077-4eec-83ea-3a778d03aec4 -->

**Formula.** To go back: $(X, Y, Z, W) \to (X/W,\; Y/W,\; Z/W)$, needing $W \ne 0$. A direction has $W = 0$, so there is nothing to divide by — and a translation matrix multiplies its shift by that $0$, leaving the direction alone.

**Knowns:** the homogeneous point $(8, -12, 16, 4)$; the direction $(3, 0, 1, 0)$; the translation $T(5, 5, 5)$.

**Unknowns:** the 3D point $= ?$, and the direction after $T(5, 5, 5) = ?$

## Worked example 4 continued: divide the point, leave the direction
<!-- bite: dead4992-a023-4a13-aa57-0f9e59a5c27c -->

**Put in the values.** For the point, $W = 4$:

$$\left(\frac{8}{4},\; \frac{-12}{4},\; \frac{16}{4}\right) = \mathbf{(2, -3, 4)}$$

Any multiple would do as well: $(2, -3, 4, 1)$, $(4, -6, 8, 2)$ and $(8, -12, 16, 4)$ are all the same point wearing different $W$s — dividing is how you check.

For the direction, there is no division to do. Multiplying by $T(5, 5, 5)$, every shift is multiplied by the last coordinate $0$: $x' = 3 + 5 \times 0 = 3$, and likewise $y' = 0$, $z' = 1$. **The direction comes out $(3, 0, 1, 0)$ — unchanged, exactly as a direction should.** Writing "$3/0$" here would not be a shortcut; it would be claiming a direction has a position.

## Seeing worked example 4
<!-- bite: 2ffacf95-8590-4e22-af67-7be5a52773d1 -->

![Three homogeneous spellings of one point, (2, -3, 4, 1), (4, -6, 8, 2) and (8, -12, 16, 4), all dividing by the last number to the same blue dot (2, -3, 4). The purple arrow is the direction (3, 0, 1, 0): last number 0, so it is drawn as an arrow from the origin and never divided.](images/sweep-homogeneous-point.svg)

One dot, three spellings, one arrow. The dot is a place; the arrow is only a pointing. Everything in this lesson so far moves points about the origin — but real questions turn things about axes that miss the origin. That is next.

## 4. Rotation about an axis that misses the origin
<!-- bite: 827b2d3a-4000-45f2-a84a-397005d82970 -->

**Move the axis to the origin, rotate, move it back.** If the axis is the line through a point $A$ parallel to a coordinate axis, the recipe is:

1. **Translate by $-A$**, so the axis line passes through the origin.
2. **Rotate** about the coordinate axis the line is now parallel to.
3. **Translate back by $A$.**

As one column-vector product, with $A$ written as its coordinates: $M = T(A)\;R\;T(-A)$, read right to left — the rightmost matrix is applied first.

**The pattern works for any axis.** For an axis not parallel to a coordinate axis, first rotate the axis onto a coordinate axis, rotate about it, then undo that alignment — the same move-to-origin idea, turned once more. This lesson's worked example uses an axis parallel to $z$, so $R_z$ does the turning.

## Worked example 5: rotation about an offset axis, then scaling
<!-- bite: 1b568cae-073b-4bba-a44c-7d142e64ffac -->

**Formula.** The three steps above, then scale by 2 about the origin. As one column-vector product:

$$M = S(2, 2, 2)\; T(2, 1, 0)\; R_z(90°)\; T(-2, -1, 0)$$

read right to left: $T(-2, -1, 0)$ is applied first.

**Knowns:** the point $(3, 1, 2)$; the axis is the line through $(2, 1, 0)$ parallel to the $z$-axis; the turn is $90°$ anticlockwise about that line; then a scaling by $2$ about the origin.

**Unknown:** the final point $= ?$

## Worked example 5 continued: four steps
<!-- bite: 0c624314-0065-4751-9860-39b0e32d5b05 -->

**Put in the values:**

| Step | Working | Point |
|---|---|---|
| 1. Axis to the origin | $(3, 1, 2) - (2, 1, 0)$ | $(1, 0, 2)$ |
| 2. Rotate about $z$ | $(x, y) \to (-y, x)$: $(1, 0) \to (0, 1)$, $z$ stays $2$ | $(0, 1, 2)$ |
| 3. Axis back | $(0, 1, 2) + (2, 1, 0)$ | $(2, 2, 2)$ |
| 4. Scale by 2 | $(2 \times 2, 2 \times 2, 2 \times 2)$ | **(4, 4, 4)** |

Check the axis itself before you trust step 2: a point on the axis, say $(2, 1, 7)$, becomes $(0, 0, 7)$ after step 1, and $(0, 0, 7)$ rotated about $z$ is still $(0, 0, 7)$ — points on the axis do not move, as the terms list promised. Only step 4, the scaling about the *origin*, moves them.

## Seeing worked example 5
<!-- bite: 0492101d-c34b-4ecb-8e18-c17c2b4475d7 -->

![Top view, the x, y plane at z = 2, of rotating (3, 1, 2) by 90 degrees about the line through (2, 1, 0) parallel to z, then scaling by 2. The red axis point (2, 1) never moves during the turn; the point swings a quarter circle from (3, 1) to (2, 2), and scaling by 2 then sends it to (4, 4), with z doubled from 2 to 4.](images/sweep-axis-offset.svg)

Seen from above, the axis is just the red point $(2, 1)$ and the turn is the orange quarter circle around it — the same move-to-origin trick as the 2D pivot in [[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]], now with a $z$ riding along unchanged until the scaling.

One point through a chain is the exam's warm-up. The real 3D exam question hands you a whole object — a cone — described only by a few features, and asks for the transformation that carries it to a new place. That planning method is next, and it is the one worth the most marks.

## 5. The "make these features end up there" method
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

## Worked example 6: the SSG 511 cone (Q4, in full)
<!-- bite: a277bc41-703a-4b9a-bda9-4c5fe1138d72 -->

**Formula.** The method above, in order: scale in the object's own axes while it sits at the origin, then rotate its axis onto the new direction, then translate. With column vectors the product is $M = T\,R_z\,S$, read right to left.

**Knowns:** original cone — apex $(0, 1, 0)$, base centre $(0, 0, 0)$, height $1$ (the distance from base centre to apex), base diameter $1$, so radius $0.5$; its axis points along $+y$, from base centre to apex. Target cone — apex $(-1, 2, -3)$, base centre $(1, 4, -3)$, base diameter $2$, so radius $1$.

**Unknowns:** the new height $= ?$; the scaling $S = ?$; the rotation $= ?$; the translation $= ?$; the product $M = ?$

## Worked example 6 continued: scale, rotate, translate
<!-- bite: 2627be0e-fd85-47c3-af14-863c6a5bb83d -->

**Put in the values.** First the new height — the length of the target axis, from base centre $(1, 4, -3)$ to apex $(-1, 2, -3)$:

$$|(-1, 2, -3) - (1, 4, -3)| = |(-2, -2, 0)| = \sqrt{4 + 4 + 0} = \mathbf{2\sqrt{2}} \approx 2.83$$

Now track the two features — apex and base centre — through the three steps:

| Step | Apex $(0, 1, 0)$ becomes | Base centre $(0, 0, 0)$ becomes |
|---|---|---|
| 1. Scale $S(2,\ 2\sqrt{2},\ 2)$ | $(0,\ 2\sqrt{2},\ 0)$ | $(0, 0, 0)$ — scaling about the origin leaves it |
| 2. Rotate $R_z(135°)$ | $(-2, -2, 0)$ | $(0, 0, 0)$ |
| 3. Translate $T(1, 4, -3)$ | **$(-1, 2, -3)$** ✓ | **$(1, 4, -3)$** ✓ |

## Worked example 6 continued: why those numbers
<!-- bite: 4cc4465a-b8f6-462a-a4b7-8ffa459d0b33 -->

Why those numbers, step by step:

- **Scale.** Across the axis ($x$ and $z$) the radius grows $0.5 \to 1$, a factor of $2$. Along the axis ($y$, while the cone still points along $y$) the height grows $1 \to 2\sqrt{2}$, a factor of $2\sqrt{2}$. So $S(2, 2\sqrt{2}, 2)$ — and the apex, sitting on the $y$-axis at height $1$, lands at $(0, 2\sqrt{2}, 0)$.
- **Rotate.** The new axis direction is $(-2, -2, 0)$ normalised, $(-1, -1, 0)/\sqrt{2} = (-0.707, -0.707, 0)$. $R_z(\theta)$ sends the $y$-direction $(0, 1, 0)$ to $(-\sin\theta, \cos\theta, 0)$, so we need $\sin\theta = 0.707$ and $\cos\theta = -0.707$: $\theta = 135°$, in the second quadrant. Applied to the scaled apex: $(-\sin 135° \times 2\sqrt{2},\ \cos 135° \times 2\sqrt{2},\ 0) = (-2, -2, 0)$.
- **Translate.** The base centre is still at the origin, so the translation is exactly where the base centre must end up: $T(1, 4, -3)$. The apex follows to $(-1, 2, -3)$.

## Worked example 6 continued: the product and the feature check
<!-- bite: faf3b9b4-6798-4189-977c-2f5d283bfcc5 -->

The product, with $\sqrt{2} \approx 1.414$:

$$M = T(1, 4, -3)\; R_z(135°)\; S(2,\ 2\sqrt{2},\ 2) = \begin{pmatrix} -1.414 & -2 & 0 & 1 \\ 1.414 & -2 & 0 & 4 \\ 0 & 0 & 2 & -3 \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

**Feature check.** $M$ sends the apex $(0, 1, 0, 1)$ to $(-1, 2, -3, 1)$ and the base centre $(0, 0, 0, 1)$ to $(1, 4, -3, 1)$ — both targets hit. A rim point, say $(0.5, 0, 0)$, goes to $(0.293, 4.707, -3)$, which is $1$ unit from the new base centre: the new radius. Apex, base centre, height and radius all check out, so the plan is right — and no step ever scaled a cone that had already been moved away.

## Seeing worked example 6
<!-- bite: 391b6923-52a9-4f8e-87da-a1958a19ecb2 -->

![The SSG 511 cone before and after. Grey: apex (0, 1, 0), base centred at the origin with radius 0.5. Blue: apex (-1, 2, -3), base centred at (1, 4, -3) with radius 1. The height grew from 1 to 2 square roots of 2, and the axis turned from pointing along y to pointing along (-1, -1, 0).](images/sweep-3d-cone.svg)

The grey cone is small because the target really is bigger and taller — radius doubled, height multiplied by $2\sqrt{2}$. Notice the order the picture forces on you: the stretching happened while the cone pointed along $y$ (its own axes), the turning happened next, and the long move to $(1, 4, -3)$ happened last, when nothing was left that could be dragged along by accident.

By hand, that is the whole exam method. The next section runs the same arithmetic in code, so you can check your hand work the way the [[computer-graphics/16-clipping-2|Clipping 2]] runnable check verified the clipping.

## Runnable check
<!-- bite: 73fecd60-875b-4243-8b07-dd94a57dc43c -->

```python
# transforms_3d.py — run: python3 transforms_3d.py
import math

def matvec(M, v):
    return tuple(sum(M[i][j] * v[j] for j in range(4)) for i in range(4))

def matmul(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)) for i in range(4))

def T(tx, ty, tz):
    return ((1, 0, 0, tx), (0, 1, 0, ty), (0, 0, 1, tz), (0, 0, 0, 1))

def S(sx, sy, sz):
    return ((sx, 0, 0, 0), (0, sy, 0, 0), (0, 0, sz, 0), (0, 0, 0, 1))

def R(axis, deg):
    c, s = round(math.cos(math.radians(deg)), 10), round(math.sin(math.radians(deg)), 10)
    return {'x': ((1, 0, 0, 0), (0, c, -s, 0), (0, s, c, 0), (0, 0, 0, 1)),
            'y': ((c, 0, s, 0), (0, 1, 0, 0), (-s, 0, c, 0), (0, 0, 0, 1)),
            'z': ((c, -s, 0, 0), (s, c, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))}[axis]

def show(name, v):
    print(name, tuple(round(x, 3) for x in v))

P = (2, 3, 4, 1)
show('P under Rz(90):', matvec(R('z', 90), P)[:3])
show('P under Rx(90):', matvec(R('x', 90), P)[:3])
show('P under Ry(90):', matvec(R('y', 90), P)[:3])

M5 = matmul(S(2, 2, 2), matmul(T(2, 1, 0), matmul(R('z', 90), T(-2, -1, 0))))
show('offset-axis point (3, 1, 2):', matvec(M5, (3, 1, 2, 1))[:3])

M6 = matmul(T(1, 4, -3), matmul(R('z', 135), S(2, 2 * math.sqrt(2), 2)))
show('cone apex:', matvec(M6, (0, 1, 0, 1))[:3])
show('cone base centre:', matvec(M6, (0, 0, 0, 1))[:3])
show('cone rim point (0.5, 0, 0):', matvec(M6, (0.5, 0, 0, 1))[:3])
```

Save it as `transforms_3d.py` and run `python3 transforms_3d.py`. You should see:

```
P under Rz(90): (-3.0, 2.0, 4)
P under Rx(90): (2, -4.0, 3.0)
P under Ry(90): (4.0, 3, -2.0)
offset-axis point (3, 1, 2): (4.0, 4.0, 4.0)
cone apex: (-1.0, 2.0, -3.0)
cone base centre: (1.0, 4.0, -3.0)
cone rim point (0.5, 0, 0): (0.293, 4.707, -3.0)
```

Worked examples 2 and 3, 5 and 6, all checking out — including the cone's rim point landing exactly $1$ unit from its new base centre.

## Common pitfalls
<!-- bite: a324e925-ef6c-406e-a0d8-954d4aba0f7c -->

1. **Forgetting that $R_y$'s sine signs are swapped.** Copying $R_z$'s pattern gives $R_y(-90°)$ instead of $R_y(90°)$ — worked example 3's $(-4, 3, 2)$ instead of $(4, 3, -2)$. Say the cycle $x \to y \to z \to x$ before writing $R_y$.
2. **Rotating about a coordinate axis when the question names a different axis.** Move the axis to the origin first, then move it back (worked example 5). Rotating about the origin swings the whole offset axis round with the point.
3. **Dividing by $W$ when $W = 0$.** That point is a direction, not a position (worked example 4). Draw it, transform it — it picks up no translation — but never divide by it.

## Common pitfalls: order, conventions and blocks
<!-- bite: ea1bd709-6fcb-4881-8b51-30f8a15a5b4b -->

4. **Translating first** in a feature-matching problem, then scaling — the scale then moves (and stretches away from the origin) the object you just carefully placed. Scale in the object's own axes, rotate, translate last (worked example 6).
5. **Reading a column-vector chain left to right.** $M = T\,R\,S$ applies $S$ first. Writing the steps in the order they happen and then multiplying them left-to-right as written gives the transpose-flavoured wrong answer — the same trap as in [[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]]. Name the convention, then read against it.
6. **Forgetting to divide after a projection.** If the bottom row is not $(0, 0, 0, 1)$, the last coordinate changes, and $(X, Y, Z, W)$ is only the point $(X/W, Y/W, Z/W)$ after dividing. Skipping the division leaves every coordinate scaled by a $W$ that depends on depth.

## Check your understanding
<!-- bite: 7e139168-feeb-4f39-a316-97f7ffa0ef39 -->

Try each one before you open the answer.

1. <!-- q: gap id="b03de4c3" answers="2;-1;3" -->
   Fill in the gaps. A direction $(2, -1, 3, 0)$ is translated by $(10, 10, 10)$ using a translation matrix $T$. It lands at (___, ___, ___, 0).

   <details><summary>Answer</summary>

   (2, −1, 3, 0) — unchanged. Every shift in the right-hand column is multiplied by the last coordinate $0$, so a direction picks up no translation. A point $(2, -1, 3, 1)$ would land at $(12, 9, 13)$.

   </details>

2. <!-- q: mcq id="8f2f31c4" -->
   A 4 × 4 matrix has bottom row (0, 0, 1, 0). What kind of transform is it?

   - [ ] A translation
   - [ ] A rotation about z
   - [x] A projection (perspective)

   <details><summary>Answer</summary>

   A projection: W becomes z, so dividing by W divides by depth — perspective.

   </details>

3. <!-- q: mcq id="4d81befb" -->
   Rotating by $+90°$ about the $y$-axis sends the $+z$ direction to:

   - [x] $+x$
   - [ ] $-x$
   - [ ] $+y$

   <details><summary>Answer</summary>

   $+x$. The positive turn about $y$ follows the cycle $x \to y \to z \to x$, so $z$ turns onto $x$ — that is the third column of $R_y$, $(\sin 90°, 0, \cos 90°) = (1, 0, 0)$. Answering $-x$ is the $R_y$ sign trap from worked example 3.

   </details>

4. <!-- q: open id="c909510e" -->
   Why must the translation come last in "scale, rotate, then place"?

   <details><summary>Answer</summary>

   Scaling and rotation are about the origin; once the object is moved away, they would also move (and swing) it. Scaling first, while the object still sits at the origin in its own axes, changes only its size; the rotation then aims its axis; the translation finally carries the finished object to its place without disturbing anything else (worked example 6).

   </details>

## Check your understanding: worked problems
<!-- bite: 59a5a19c-a213-4f5a-a0c9-97263ea95074 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="5b80d3f6" answers="2;4;-1" -->
   Fill in the gaps. Rotate the point $(1, 4, 2)$ by $90°$ about the $y$-axis with $R_y$. It lands at (___, ___, ___).

   <details><summary>Answer</summary>

   (2, 4, −1). With $c = 0$ and $s = 1$: $x' = 0 \times 1 + 1 \times 2 = 2$, $y$ is unchanged because the rotation is about $y$, and $z' = -1 \times 1 + 0 \times 2 = -1$. Mind the swapped signs — $R_z$'s pattern would give $(-2, 4, 1)$.

   </details>

2. <!-- q: gap id="a9e27c15" answers="5;-1;2" -->
   Fill in the gaps. Rotate the point $(5, 2, 1)$ by $90°$ about the $x$-axis with $R_x$. It lands at (___, ___, ___).

   <details><summary>Answer</summary>

   (5, −1, 2). With $c = 0$ and $s = 1$: $x$ is unchanged, $y' = 0 \times 2 - 1 \times 1 = -1$, and $z' = 1 \times 2 + 0 \times 1 = 2$.

   </details>

3. <!-- q: gap id="e16c4a97" answers="2;-3;4" -->
   Fill in the gaps. The homogeneous point $(6, -9, 12, 3)$ is the 3D point (___, ___, ___).

   <details><summary>Answer</summary>

   (2, −3, 4). Divide the first three coordinates by the last one, $W = 3$: $6/3 = 2$, $-9/3 = -3$, $12/3 = 4$.

   </details>

4. <!-- q: gap id="51350ba7" answers="1;5;5" -->
   Fill in the gaps. Rotate the point $(4, 2, 5)$ by $90°$ about the line through $(1, 2, 0)$ parallel to the $z$-axis, then stop (no scaling). It lands at (___, ___, ___).

   <details><summary>Answer</summary>

   (1, 5, 5). Translate by $(-1, -2, 0)$ to get $(3, 0, 5)$, rotate about $z$ — $(x, y) \to (-y, x)$ — to get $(0, 3, 5)$, then translate back by $(1, 2, 0)$. The $z$ coordinate never changes during the turn.

   </details>

5. <!-- q: gap id="cde53403" answers="4;3;4" -->
   Fill in the gaps. A cone's axis points along $+y$. It has height $1$ and base diameter $1$. A scaling $S(s_x, s_y, s_z)$, applied first while the cone still sits at the origin pointing along $y$, must make the height $3$ and the diameter $4$, without turning the axis. $s_x$ = ___, $s_y$ = ___, $s_z$ = ___.

   <details><summary>Answer</summary>

   $s_x = 4$, $s_y = 3$, $s_z = 4$. Across the axis ($x$ and $z$) the radius grows $0.5 \to 2$, a factor of $4$; along the axis ($y$, the cone's own direction right now) the height grows $1 \to 3$, a factor of $3$. Doing the scaling in the object's own axes first is what keeps $s_y$ the "along the cone" factor.

   </details>

6. <!-- q: sketch id="408e6e9f" -->
   A cone has apex $(0, 1, 0)$, base centred at the origin, and base diameter $1$. Sketch it and its image after scaling by $(2, 2, 2)$, rotating by $-90°$ about $z$, then translating by $(2, 0, 0)$: the image cone has apex $(4, 0, 0)$, base centred at $(2, 0, 0)$ and diameter $2$. Draw both cones in oblique projection on the same axes and label each apex and base centre.

   <details><summary>Answer</summary>

   ![Grey cone apex (0, 1, 0), base centred at the origin with radius 0.5; blue cone apex (4, 0, 0), base centred at (2, 0, 0) with radius 1, axis along x. Reached by scaling by 2, rotating about z by -90 degrees, then translating by (2, 0, 0).](images/sweep-3d-cone-practice.svg)

   What to check:
   - The blue cone's axis runs from its base centre $(2, 0, 0)$ to its apex $(4, 0, 0)$ — along $+x$, twice the grey cone's height of $1$.
   - The blue base is a circle of radius $1$ in the plane $x = 2$ (diameter $2$), twice the grey radius $0.5$.
   - The $-90°$ turn about $z$ carried $+y$ onto $+x$ (clockwise looking down $z$), landing the scaled apex $(0, 2, 0)$ at $(2, 0, 0)$ before the translation.
   - Every apex and base centre is labelled with its coordinates.

   </details>

## Practice — independent task
<!-- bite: 39312da4-680f-4be6-b65c-4dbff114b0e5 -->

1. **A fresh cone** — same start as worked example 6, new target: apex $(0, 1, 0)$, base of diameter $1$ centred at the origin, to apex $(1, 1, 5)$, base centred at $(1, 1, 2)$, diameter $2$. Name the transforms, their order, and the product. (Worked example 6 is Q4 itself; this one you do closed-book.)
2. **Assignment B-4** — homogeneous coordinates in 3D: how to convert $(x, y, z)$ to homogeneous coordinates and back, and what transformation each of the four blocks provides. → [[computer-graphics/37-ssg-511-question-bank|question bank]]

**Done when** your cone sequence passes the feature check: the apex and base centre land on their targets, the distance between them is the new height, and a rim point lands $1$ unit from the new base centre. And when B-4's four blocks can be named without looking.

## Limits: what these matrices cannot do
<!-- bite: d73c5658-6587-4a69-88cd-edcf0e9fa6fa -->

- **The bottom row $(0, 0, 0, 1)$ is the affine promise.** Everything in the worked examples keeps straight lines straight, parallels parallel, and never divides by a changing $W$. Break the bottom row and you have left affine transforms for projection: every point must then be divided by its new $W$, and points where $W$ crosses $0$ have no finite image at all. That is the perspective matrix of [[computer-graphics/28-the-transform-pipeline|note 28]], not a mistake — but it is a different tool, and it needs the division to mean anything.
- **Order is part of the answer, especially scale against rotation.** Scaling by $(2, 3, 2)$ stretches along the *world* axes; rotate first and the same three numbers stretch along different directions of the object. In a feature problem the scaling is planned in the object's own axes while it still sits at the origin — that is what fixes the order before any matrix is written.

## Limits: what these matrices cannot do: general axes and directions
<!-- bite: ea13ab1d-a93b-4486-86e3-8f11e64bb9e6 -->

- **One coordinate rotation only turns about a coordinate-parallel axis.** For an axis in a general direction, $R_x$, $R_y$ or $R_z$ alone cannot do it: you align the axis onto a coordinate axis first, rotate, then undo the alignment — move-to-origin, turned once more. The cross-product angle from the method gives you the angle, but the axis still has to be brought to where a matrix can turn about it.
- **Directions are not points, and non-uniform scaling punishes confusing them.** A direction $(x, y, z, 0)$ never picks up a translation, but a non-uniform scale stretches it axis by axis, so a normal transformed by the same matrix as the points stops being perpendicular to the surface it started on. Rendering fixes this with the normal matrix (the inverse transpose) — see [[computer-graphics/28-the-transform-pipeline|note 28]].

That is the by-hand 3D toolkit complete: matrices, blocks, offset axes, and planning from features. Curves are next.

## Before moving on
<!-- bite: cd2decbf-69d6-4e1a-ae3a-c627dc2a3f16 -->

You can write 4 × 4 matrices for 3D moves, read the blocks of a 4 × 4 matrix, rotate about any axis parallel to a coordinate axis (and say how the pattern extends), divide back from homogeneous coordinates — and refuse to divide a direction — and plan a transform from an object's features, scaled in its own axes, rotated, then translated last. **Next:** [[computer-graphics/18-chaikins-algorithm|Chaikin's Algorithm: Corner Cutting]]. Every shape so far has had straight edges. Curves start by cutting corners off a polygon, using the line formula from [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]].

## Related
<!-- bite: 48dd116e-a57f-47ba-9a7b-9e8edef88f27 -->
- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] — model/view/projection, the normal matrix
- [[robotics/05-rigid-body-transforms|Rigid Body Transforms]] — rotations and quaternions in depth
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 49ca644a-7dc0-48cc-b1bf-8e19cc01d6cb -->

**Level:** Intermediate. **Covers:** 3D translation, scaling and rotation as 4 × 4 homogeneous matrices (six worked examples, each pictured: translation and scaling; rotations about $z$, $x$ and $y$ at $90°$ including the $R_y$ sign trap; converting back from homogeneous coordinates and a direction that cannot be divided; rotation about an offset axis then scaling; and the SSG 511 cone planned from its features in full), what each block of a 4 × 4 matrix does, and a runnable check of the hand arithmetic.

Part 1 of the course. [[computer-graphics/28-the-transform-pipeline|Note 28]] uses these matrices in the camera pipeline; [[robotics/05-rigid-body-transforms|Rigid Body Transforms]] goes deeper on rotations. **This note is the by-hand, exam version.**
