---
id: c88db868-0547-4adb-9460-2373252641e6
---

# 2D and 3D Transformations 1: Matrices in 2D

A transformation moves, resizes, turns, slants or flips a shape, written as a matrix.

## Before you start
<!-- bite: 6f698ca3-b8d0-498c-8417-faa14923f3a3 -->

You can add and scale vectors and you know a point has $w = 1$ and a direction $w = 0$ ([[computer-graphics/11-vectors-in-graphics-1|Vectors in Graphics 1]]), you can multiply a matrix by a vector and two matrices together ([[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]]), and you know $\cos 60° = 0.5$, $\sin 60° = \sqrt3/2 \approx 0.866$.

This lesson teaches each basic transform the same way: the matrix, one point worked through by hand, then a shape. Work through the examples with a pen — they are the method the exam asks for.

**After this lesson you will be able to:**
1. Write the 3 × 3 homogeneous matrix for any basic 2D transform — translation, scaling, rotation, shear and reflection — and say why the extra coordinate is needed.
2. Identify a given matrix by its pattern, and work out what it does to a point, including a shear combined with a scaling.
3. Compose transforms about an arbitrary pivot, in either vector convention, and check the result with the pivot.

## What a transformation is
<!-- bite: c06be02c-93cc-4df9-9810-c37c08f862c2 -->

A transformation is a way of moving, resizing, turning, slanting or flipping a shape, and in graphics each one is written as a matrix, a small table of numbers. Every time you pinch to zoom a photo or a game character turns around, the computer is applying transformations. This lesson does it in 2D; [[computer-graphics/17-2d-and-3d-transformations-2|Transformations 2]] adds the third dimension.

Remember [[computer-graphics/11-vectors-in-graphics-1|Vectors in Graphics 1]]? There, $w = 1$ marked a point and $w = 0$ marked a direction, so a move picked up a point and left a direction alone. That same extra number is about to become a whole third coordinate — and it is what lets a move be written as a matrix at all.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: 2437ad4f-2163-4100-a4ad-e6fb542c3f24 -->

Picture a shape cut out of paper on a table. You can slide it (translate), stretch it (scale), spin it (rotate), or push its top sideways like a deck of cards (shear). Each move can be written as a little grid of numbers, and doing two moves one after another is the same as multiplying their grids. **The order matters**: spin-then-slide puts the shape somewhere different from slide-then-spin.

**Where the analogy stops working.** Sliding cannot be done by multiplying the ordinary 2-number position by a 2 × 2 grid at all. That is the whole reason for the extra "1" coordinate below — it is a trick, not something the paper "has".

## Terms used in transformations
<!-- bite: a1d5227d-154d-494d-b40b-14b843e71058 -->

1. **Affine transformation**: This is a transformation that keeps straight lines straight and parallel lines parallel. Translation, rotation, scaling, shear and reflection are all affine.
2. **Homogeneous coordinates**: This is writing a 2D point $(x, y)$ as $(x, y, 1)$, or a 3D point as $(x, y, z, 1)$, so that translation becomes a matrix multiplication too. A direction gets a $0$ instead of the $1$, as in [[computer-graphics/11-vectors-in-graphics-1|Vectors in Graphics 1]].
3. **Translation**: This is sliding every point by the same shift $(t_x, t_y)$, so the shape and size do not change. The point $(1, 2)$ translated by $(3, 1)$ lands at $(4, 3)$.
## The basic transforms, in words
<!-- bite: e33d12dd-e6b8-4a3b-80ea-3e106fae90ce -->

Three of the moves keep coming back in every question:

4. **Scaling**: This is multiplying each coordinate by its own factor, $s_x$ for $x$ and $s_y$ for $y$. Scaling by $(2, 0.5)$ sends $(2, 3)$ to $(4, 1.5)$: wider, flatter. About the origin, unless a pivot point is named.
5. **Rotation**: This is turning a shape about a pivot point by an angle. Anticlockwise is positive, so rotating $(1, 0)$ by $90°$ about the origin gives $(0, 1)$.
6. **Reflection**: This is flipping a shape over, like a mirror image. Reflecting in the $y$-axis flips the sign of $x$, so $(-2, 3)$ becomes $(2, 3)$.

## More terms used in transformations
<!-- bite: 71ff60f2-c5fd-45b7-8bc8-cbfb8387bb3a -->

7. **Shear**: This is a transform that slides each point parallel to an axis by an amount proportional to its other coordinate, turning a square into a parallelogram.
8. **Pivot**: This is also known as the **fixed point**. This is the point a rotation or scaling happens about; it does not move.
9. **Composition**: This is combining several transformations into one matrix by multiplying their matrices.
10. **Column-vector convention**: This is writing the point as a column and the new point as $p' = Mp$. A chain $M_3M_2M_1$ applies $M_1$ first (read right to left).
11. **Row-vector convention**: This is writing the point as a row and the new point as $p' = pM$. The matrices are the transposes of the column versions, and a chain reads left to right.

## 1. Why homogeneous coordinates
<!-- bite: b9f1568b-9eeb-49ea-adeb-81347718e0b0 -->

**Rotation and scaling are matrix multiplications in ordinary 2D coordinates, but translation (adding a shift) is not** — no 2 × 2 matrix adds a constant. **Adding a third coordinate makes every transformation a multiplication**, so a whole chain combines into one matrix by multiplying.

> "Easier to use a 3 × 3 than a 2 × 2" is the usual half-answer. **The real reason is that translation cannot be written as a 2 × 2 multiplication**; with 3 × 3 homogeneous matrices, everything (translation included) is one, and chains combine.

A homogeneous 2D point is $(x_h, y_h, h)$ with $x = x_h/h$ and $y = y_h/h$; usually $h = 1$.

> **Convention warning.** With **column vectors**, $p' = Mp$ and $M_3M_2M_1$ applies $M_1$ first. With **row vectors**, $p' = pM$, every matrix is transposed, and the chain reads left to right. **Always check which convention the question uses** — SSG 511's assignment uses row vectors.

## 1. Why homogeneous coordinates: points move, directions turn
<!-- bite: 90093d78-668b-4f7c-b839-1e27178df7a6 -->

One more thing the extra coordinate does for free: a point $(x, y, 1)$ picks up a translation, but a direction $(x, y, 0)$ does not, because its last number multiplies the shift by $0$. That is lesson 11's $w$, now sitting in the matrix — slide a whole shape and its corners move while its arrows (light directions, normals) still point the same way. Points move, directions only turn and stretch.

With that settled, here are the matrices themselves — translation and scaling first, because everything else is built the same way.

## 2. The 2D matrices (column-vector convention)
<!-- bite: cf0c8600-f80f-45aa-81ce-9e1a0acb88c0 -->

**Translation by $(t_x, t_y)$** — the shift sits in the right-hand column:

$$T(t_x, t_y) = \begin{pmatrix} 1 & 0 & t_x \\ 0 & 1 & t_y \\ 0 & 0 & 1 \end{pmatrix}$$

**Scaling by $(s_x, s_y)$ about the origin** — only the diagonal changes:

$$S(s_x, s_y) = \begin{pmatrix} s_x & 0 & 0 \\ 0 & s_y & 0 \\ 0 & 0 & 1 \end{pmatrix}$$

## Worked example 1: one square, translated then scaled
<!-- bite: 808fa805-188e-4cd1-b23e-7682df54ca31 -->

Let us actually push the square $(1,1)$, $(2,1)$, $(2,2)$, $(1,2)$ through the two matrices above, one corner at a time.

**Formula.** With column vectors, $p' = Mp$, where $p = (x, y, 1)$.

**Knowns:** $T(3, 1)$ adds $(3, 1)$; $S(2, 0.5)$ multiplies $x$ by $2$ and $y$ by $0.5$.

**Unknowns:** the image of every corner under $T(3, 1) = ?$, and under $S(2, 0.5) = ?$

## Worked example 1 continued: translated
<!-- bite: 9c77ecbd-d65d-49ba-b724-f0fd5ef17d0b -->

**Put in the values.** First corner under the translation, multiplying the matrices out in full:

$$\begin{pmatrix} 1 & 0 & 3 \\ 0 & 1 & 1 \\ 0 & 0 & 1 \end{pmatrix}\begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix} = \begin{pmatrix} 4 \\ 2 \\ 1 \end{pmatrix} \quad\text{so } (1,1) \to (4,2)$$

The $3$ and the $1$ in the right-hand column are picked up because the point's last coordinate is $1$. The other corners go the same way, each gaining the same $(3, 1)$:

| Point | After $T(3, 1)$ |
|---|---|
| (1, 1) | **(4, 2)** |
| (2, 1) | **(5, 2)** |
| (2, 2) | **(5, 3)** |
| (1, 2) | **(4, 3)** |

The square just moves — same shape, same size, new place.

## Worked example 1 continued: scaled
<!-- bite: 9565851e-7ee3-4455-86aa-31f5b425d6d6 -->

Now the same square under $S(2, 0.5)$ about the origin. The first corner goes through the matrix as:

$$\begin{pmatrix} 2 & 0 & 0 \\ 0 & 0.5 & 0 \\ 0 & 0 & 1 \end{pmatrix}\begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix} = \begin{pmatrix} 2 \\ 0.5 \\ 1 \end{pmatrix} \quad\text{so } (1,1) \to (2, 0.5)$$

| Point | After $S(2, 0.5)$ |
|---|---|
| (1, 1) | **(2, 0.5)** |
| (2, 1) | **(4, 0.5)** |
| (2, 2) | **(4, 1)** |
| (1, 2) | **(2, 1)** |

Now the square is twice as wide and half as tall — and it moved too, because scaling about the origin stretches it away from $(0, 0)$. Same four corners, two very different journeys: that is the whole difference between sliding and stretching.

## Seeing translation and scaling
<!-- bite: 3c7cf021-39fa-43b0-9112-71512ec6f85d -->

![Translation and scaling on the square (1, 1), (2, 1), (2, 2), (1, 2). Left: T(3, 1) adds 3 to every x and 1 to every y, so the square moves to (4, 2) to (5, 3) without changing shape. Right: S(2, 0.5) multiplies every x by 2 and every y by 0.5. The square becomes a 2 by 0.5 rectangle from (2, 0.5) to (4, 1), and because scaling is about the origin, it also moves](images/sweep-translate-scale.svg)

$T(3, 1)$ adds the same $(3, 1)$ to every corner, so the square moves without changing shape. $S(2, 0.5)$ multiplies each coordinate by its own factor, so the square becomes a $2 \times 0.5$ rectangle, and because scaling is about the origin, it moves too.

Moving and resizing are the easy two. Turning is where the matrix entries start carrying a picture of their own — the next bite.

## The 2D rotation matrix
<!-- bite: b8f49475-7070-44c0-badd-0c11009fea5f -->

**Rotation by $\theta$ anticlockwise about the origin.** In words: the new $x$ is $x\cos\theta - y\sin\theta$ and the new $y$ is $x\sin\theta + y\cos\theta$; anticlockwise is positive.

$$R(\theta) = \begin{pmatrix} \cos\theta & -\sin\theta & 0 \\ \sin\theta & \cos\theta & 0 \\ 0 & 0 & 1 \end{pmatrix}$$

## Worked example 2: rotating one point by 30°
<!-- bite: b74d9064-e4f7-47db-bafb-7fa74a415a15 -->

Before the picture, push one point through the rotation matrix by hand.

**Formula.** $x' = x\cos\theta - y\sin\theta$ and $y' = x\sin\theta + y\cos\theta$, with $\theta$ anticlockwise from the $x$-axis.

**Knowns:** the point $(2, 1)$, and $\theta = 30°$, so $\cos 30° \approx 0.866$ and $\sin 30° = 0.5$.

**Unknown:** the rotated point $(x', y') = ?$

**Put in the values:**

$$x' = 2 \times 0.866 - 1 \times 0.5 = 1.732 - 0.5 = \mathbf{1.232}$$

$$y' = 2 \times 0.5 + 1 \times 0.866 = 1 + 0.866 = \mathbf{1.866}$$

So $(2, 1)$ rotated $30°$ anticlockwise about the origin lands at **$(1.23, 1.87)$** to two decimals. Notice $x$ went down and $y$ went up: the point swung towards the $y$-axis, which is the anticlockwise way.

## Seeing where the rotation matrix comes from
<!-- bite: c47108aa-588f-46b6-824d-ee638360e4fd -->

![Where the rotation matrix comes from, for 30 degrees. The x direction (1, 0) turns to (cos 30, sin 30) = (0.87, 0.5), the first column. The y direction (0, 1) turns to (-sin 30, cos 30) = (-0.5, 0.87), the second column. The point (2, 1) is 2 of the first plus 1 of the second, so it lands at (1.23, 1.87)](images/sweep-rotation-columns.svg)

Read the matrix by its columns: the first column is where $(1, 0)$ lands, the second is where $(0, 1)$ lands. Every point is a mix of those two, so $(2, 1)$ lands at $2 \times$ column 1 $+ 1 \times$ column 2 $= (1.23, 1.87)$.

## Shear, reflection and the row-vector form
<!-- bite: cfd87fa4-a4d7-4a1f-a568-3697bdf4c6aa -->

**Shear in $x$ by $k$** ($x' = x + ky$) and **shear in $y$ by $k$** ($y' = y + kx$):

$$\begin{pmatrix} 1 & k & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix}\qquad \begin{pmatrix} 1 & 0 & 0 \\ k & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix}$$

**Reflection** about the $x$-axis flips the sign of $y$: diagonal $(1, -1, 1)$. About the $y$-axis it flips $x$: diagonal $(-1, 1, 1)$.

**Row-vector form** ($P' = PT$): transpose each. For rotation

$$R(\theta)^{T} = \begin{pmatrix} \cos\theta & \sin\theta & 0 \\ -\sin\theta & \cos\theta & 0 \\ 0 & 0 & 1 \end{pmatrix}$$

Transposing the translation matrix moves the shift from the right-hand column to the **bottom row**: $\begin{pmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ t_x & t_y & 1 \end{pmatrix}$. Scaling is unchanged — it is already diagonal. You will need that bottom row when we build a composite matrix in row vectors below: in row form, the shift always lives in the bottom row, never the right column.

## Worked example 3: a shear
<!-- bite: 752eeb7d-983e-4261-a618-7acd602fb263 -->

Two more basics, pushed through by hand so the matrices stop being decoration.

**Shear.** **Formula.** Shear in $x$ by $k$: $x' = x + ky$, and $y' = y$.

**Knowns:** the square $(0,0)$, $(2,0)$, $(2,1)$, $(0,1)$, and $k = 1$.

**Unknown:** the image of every corner $= ?$

**Put in the values.** Only $x$ moves, and it moves by $y$ itself:

| Point | $x' = x + y$ | Image |
|---|---|---|
| (0, 0) | $0 + 0$ | **(0, 0)** |
| (2, 0) | $2 + 0$ | **(2, 0)** |
| (2, 1) | $2 + 1$ | **(3, 1)** |
| (0, 1) | $0 + 1$ | **(1, 1)** |

The bottom edge ($y = 0$) does not move at all; the top edge slides a whole unit right. That lean is the shear — a square becomes a parallelogram, straight lines stay straight.

## Worked example 3 continued: a reflection
<!-- bite: f37450b5-eb2c-4bcb-bc5b-03b7de98857a -->

**Reflection.** **Formula.** Reflecting in the $y$-axis flips the sign of $x$: $x' = -x$, and $y' = y$.

**Knowns:** the point $(-2, 3)$. **Unknown:** its mirror image $= ?$ **Put in the values:** $x' = -(-2) = \mathbf{2}$, $y' = 3$, so $(-2, 3) \to$ **$(2, 3)$**. The negative $x$ becomes positive: the point crossed the axis to the other side, same height. Reflecting in the $x$-axis does the same job to $y$ instead.

## Seeing the basic transforms
<!-- bite: aa2f5564-1bb5-4279-8ea3-bb979a9e9bea -->

Each panel applies one matrix from the last two bites to the same little house. Grey is before, blue is after.

![Five panels showing a small house shape before (grey) and after (blue): translated by (2, 1), scaled by (1.5, 0.5), rotated 45 degrees, sheared in x by 0.5, and reflected in the y-axis.](images/basic-transforms.svg)

## 3. Recognising a matrix by its pattern
<!-- bite: 0fcd670c-2785-4cb8-9615-c641f62d6d4b -->

| What you see | What it is |
|---|---|
| Non-zero numbers in the right-hand column (top two rows) — or, with row vectors, the bottom row | **Translation** |
| Only the diagonal differs from the identity | **Scaling** (a negative entry is a reflection) |
| A 2 × 2 block of cos and sin | **Rotation.** If the minus sign on sin is on the other row from the standard matrix, the direction reverses (clockwise with column vectors — or it is the row-vector form of anticlockwise) |
| Non-zero off-diagonal entries in the top-left 2 × 2 that are not cos/sin | **Shear.** If the diagonal is also not 1, shear combined with scaling |
| Bottom row $(0, 0, 1)$ | Any 2D affine transformation |

**How to draw the image of a shape:** transform each corner by multiplying its homogeneous coordinates by the matrix, then join the new corners in the same order. **This works because affine transforms keep straight lines straight.** For a square divided into four smaller squares, also transform the edge midpoints and the centre, so the inner lines can be drawn.

## Worked example 4: recognising a shear with a scaling (row vectors)
<!-- bite: fc59b23e-6efc-406f-9645-422168957820 -->

Here is the pattern table earning its keep. Part (ii) of the square question below gives, in row vectors,

$$T = \begin{pmatrix} 1 & 0 & 0 \\ 1 & 2 & 0 \\ 0 & 0 & 1 \end{pmatrix}$$

to apply to the same square $A(-1,1)$, $B(1,1)$, $C(1,-1)$, $D(-1,-1)$.

**Formula.** With row vectors $p' = pM$. Multiplying a row $(x, y, 1)$ by this $M$ gives $x' = x + y$ (the $y$ lands in $x'$ through the $1$ under the diagonal) and $y' = 2y$.

**Knowns:** $x' = x + y$, $y' = 2y$, and the four corners. **Unknowns:** $A', B', C', D' = ?$

## Worked example 4 continued: the four corners
<!-- bite: e524e71d-13bf-4143-8ea1-d1dd9c670b03 -->

Now push each corner through those two rules.

**Put in the values:**

| Point | $x' = x + y$ | $y' = 2y$ | Image |
|---|---|---|---|
| A(−1, 1) | $-1 + 1 = 0$ | $2$ | **(0, 2)** |
| B(1, 1) | $1 + 1 = 2$ | $2$ | **(2, 2)** |
| C(1, −1) | $1 - 1 = 0$ | $-2$ | **(0, −2)** |
| D(−1, −1) | $-1 - 1 = -2$ | $-2$ | **(−2, −2)** |

So the matrix is a **shear in $x$ combined with a scaling by $2$ in $y$**, about the origin: the off-diagonal $1$ leans the square, the $2$ stretches it taller, and the bottom row $(0, 0, 1)$ says nothing was translated. Join $A'B'C'D'$ in the same order and draw.

## Seeing the sheared, stretched square
<!-- bite: c8dee50e-a08d-43fd-9f3f-b22ac16f033a -->

![Square A(-1, 1), B(1, 1), C(1, -1), D(-1, -1) in grey, and in blue after x' = x + y, y' = 2y: A' (0, 2), B' (2, 2), C' (0, -2), D' (-2, -2), a tall leaning parallelogram.](images/square-sheared-scaled.svg)

The lean is the shear, the doubled height is the scaling in $y$. Both came from one matrix — which is exactly why the next section, putting several transforms into one matrix, is worth the effort.

## 4. Composing transformations
<!-- bite: f9009bc5-120d-4a0d-b585-a9f5ea545f35 -->

**Matrix multiplication is not commutative, so order matters.**

**To rotate (or scale) about a point $(p_x, p_y)$ other than the origin: translate it to the origin, rotate, translate back.** With column vectors:

$$M = T(p_x, p_y)\; R(\theta)\; T(-p_x, -p_y)$$

## Seeing the three steps of $M$
<!-- bite: 529c04f0-7b3f-483e-b2b6-ee4b1354e962 -->

![Rotating the triangle (3, 2), (5, 2), (3, 5) by 60 degrees about the pivot (3, 2), one matrix at a time, reading M = T(3, 2) R(60) T(-3, -2) from right to left. Step 1, T(-3, -2): the pivot moves to the origin, giving (0, 0), (2, 0), (0, 3). Step 2, R(60): rotate about the origin, giving (0, 0), (1, 1.73), (-2.6, 1.5). Step 3, T(3, 2): move back, giving (3, 2), (4, 3.73), (0.4, 3.5). The pivot never moves](images/sweep-compose-steps.svg)

$M$ is read from right to left. The pivot $(3, 2)$ (red) goes to the origin, the triangle turns 60° there, and then everything moves back, so the pivot ends where it started.

## Seeing the first step: rotation about the pivot
<!-- bite: 3d019a8d-d0c4-4500-89c0-6e09f2852399 -->

This is just the first step of the example below: the triangle turned 60° anticlockwise about (3, 2). The pivot does not move, and every other corner swings round it on a circle, like (5, 2) going to (4, 3.73).

![Triangle (3,2), (5,2), (3,5) in grey, and in blue after rotating 60 degrees anticlockwise about the pivot (3,2), which stays fixed.](images/rotate-about-pivot.svg)

## Worked example 5: rotate, then scale, then translate (row vectors)
<!-- bite: 384b9dee-2648-4385-b033-5201315020c3 -->

Triangle $(3,2)$, $(5,2)$, $(3,5)$. In order: **rotate 60° anticlockwise about $(3,2)$, then scale by 2 in $x$ and 0.5 in $y$ about the same point, then translate by $(4, -1)$.**

**Formula.** Work relative to the pivot $(3, 2)$ the whole time: subtract the pivot, rotate, scale, add the pivot back, then translate. With row vectors the first operation is written first, so the combined matrix is $M = T(-3,-2)\; R(60°)\; S(2, 0.5)\; T(3,2)\; T(4,-1)$, remembering that a row-vector $T$ carries its shift in the bottom row.

**Knowns:** the triangle, the pivot $(3, 2)$, $\cos 60° = 0.5$, $\sin 60° \approx 0.866$.

**Unknown:** the image of $(5, 2) = ?$ — work this corner first, because it sits on the horizontal line through the pivot, so its journey is easy to follow.

## Worked example 5: the five steps for (5, 2)
<!-- bite: 212d38cd-1a50-44e7-ad3f-fd5799dd89cc -->

Here is that corner through all five operations, one at a time.

**Put in the values:**

| Step | Working | Point |
|---|---|---|
| Relative to the pivot | $(5, 2) - (3, 2)$ | $(2, 0)$ |
| Rotate 60° | $x' = 2 \times 0.5 - 0 \times 0.866$, $y' = 2 \times 0.866 + 0 \times 0.5$ | $(1, 1.732)$ |
| Scale by $(2, 0.5)$ | $(1 \times 2,\ 1.732 \times 0.5)$ | $(2, 0.866)$ |
| Add the pivot back | $(2, 0.866) + (3, 2)$ | $(5, 2.866)$ |
| Translate by $(4, -1)$ | $(5, 2.866) + (4, -1)$ | **(9, 1.866)** |

## Worked example 5 continued: every corner, and the pivot check
<!-- bite: 51a4efa6-3757-4086-bf92-0d5c777685e4 -->

Multiplying the five row matrices out gives the one combined matrix (with each $T$ in its row-vector, bottom-row form):

$$M = \begin{pmatrix} 1 & 0.433 & 0 \\ -1.732 & 0.25 & 0 \\ 7.464 & -0.799 & 1 \end{pmatrix}$$

The other two corners take the same five steps:

| Point | Image |
|---|---|
| (3, 2) | **(7, 1)** |
| (5, 2) | **(9, 1.866)** |
| (3, 5) | **(1.804, 1.75)** |

> **Always use the pivot check.** The pivot itself must land at $(3,2) + (4,-1) = (7,1)$ — and it does. If your pivot moves, your order is wrong. This one check catches a reversed chain faster than re-multiplying anything.

## Seeing the composite finished
<!-- bite: a80089a2-638c-449a-bd22-527419e532fd -->

![Triangle (3, 2), (5, 2), (3, 5) in grey dashed, and in blue after rotating 60 degrees about (3, 2), scaling by (2, 0.5) about (3, 2), then translating by (4, -1): the corners land at (7, 1), (9, 1.87) and (1.8, 1.75).](images/sweep-compose-final.svg)

The triangle ends up squashed flat and wide — the rotation swung it, the scaling flattened it, and the translation carried it right. Only the pivot's own journey is short: $(3, 2)$ to $(7, 1)$ is just the final $(4, -1)$ shift, because everything else happened *about* it.

## Worked example 6: the square under a 30° rotation (row vectors)
<!-- bite: 45b73ffe-5dda-43e7-a1b2-9a269178ae80 -->

Square $A(-1,1)$, $B(1,1)$, $C(1,-1)$, $D(-1,-1)$, and

$$T = \begin{pmatrix} \cos30° & \sin30° & 0 \\ -\sin30° & \cos30° & 0 \\ 0 & 0 & 1\end{pmatrix} = \begin{pmatrix} 0.866 & 0.5 & 0 \\ -0.5 & 0.866 & 0 \\ 0 & 0 & 1\end{pmatrix}$$

**Formula.** With row vectors this is **a 30° anticlockwise rotation about the origin**: $x' = 0.866x - 0.5y$ and $y' = 0.5x + 0.866y$.

**Knowns:** $\cos 30° \approx 0.866$, $\sin 30° = 0.5$, and the four corners. **Unknowns:** $A', B', C', D' = ?$

## Worked example 6 continued: corner by corner
<!-- bite: d62fc0c9-f7ce-4511-a3b4-757b8c5c97fd -->

Write the substitution out for every corner — this is where sign slips hide.

**Put in the values:**

| Point | $x' = 0.866x - 0.5y$ | $y' = 0.5x + 0.866y$ | Image |
|---|---|---|---|
| A(−1, 1) | $-0.866 - 0.5 = -1.366$ | $-0.5 + 0.866 = 0.366$ | **(−1.366, 0.366)** |
| B(1, 1) | $0.866 - 0.5 = 0.366$ | $0.5 + 0.866 = 1.366$ | **(0.366, 1.366)** |
| C(1, −1) | $0.866 + 0.5 = 1.366$ | $0.5 - 0.866 = -0.366$ | **(1.366, −0.366)** |
| D(−1, −1) | $-0.866 + 0.5 = -0.366$ | $-0.5 - 0.866 = -1.366$ | **(−0.366, −1.366)** |

## Seeing the rotated square
<!-- bite: a536c3fe-8785-4df7-99b5-0b86be33d184 -->

![Square A(-1, 1), B(1, 1), C(1, -1), D(-1, -1) in grey, and in blue after a 30 degree anticlockwise rotation about the origin, corners A' (-1.37, 0.37), B' (0.37, 1.37), C' (1.37, -0.37), D' (-0.37, -1.37).](images/square-rotated-30.svg)

Still a square, still centred on the origin, just turned — $B(1, 1)$ went up and to the left, the anticlockwise way. If your $B'$ went down and to the right instead, you read a row-vector matrix with column-vector eyes.

## Keep the question's labels
<!-- bite: 54e8b73a-2789-4375-bbd7-9d93ae7b138f -->

**Keep the question's labels.** Shifting the letters (writing $A = [-1\ {-1}\ 1]$ when the question's A is $(-1, 1)$) gives the right numbers on the wrong corners. Part (ii) of this same exam question — the shear with a scaling — is worked example 4 above: same square, same letters, do the four points the same way, then draw.

## Common pitfalls
<!-- bite: 1c132d6e-1153-4e5b-ae2b-6d15a8348184 -->

1. **Mixing conventions** — a row-vector question answered with column-vector matrices gives the transpose, which for rotation means the wrong direction.
2. **Rotating about the origin when the question says about a point.** Translate–rotate–translate back.
3. **Relabelling corners.**
4. **Skipping the pivot check.** The pivot must end up exactly where the last translation puts it.
5. **Giving a direction $w = 1$.** In 2D homogeneous coordinates a direction is $(x, y, 0)$; stored as $(x, y, 1)$ it picks up every translation, and light directions and normals drift when the shape moves — lesson 11's trap, now inside a matrix.

## Check your understanding
<!-- bite: 21aa6e1a-cad4-44b3-a700-bd659a02196d -->

Try each one before you open the answer.

1. <!-- q: mcq id="76242a5c" -->
   Why does graphics use 3 × 3 homogeneous matrices for 2D transforms?

   - [ ] They are easier to type than 2 × 2 matrices
   - [x] Translation can't be written as a 2 × 2 multiplication; with the extra coordinate, every transform is a multiplication and chains combine
   - [ ] They make rotation faster

   <details><summary>Answer</summary>

   No 2 × 2 matrix adds a constant, so translation needs the extra coordinate. Then a whole chain becomes one matrix.

   </details>

2. <!-- q: mcq id="84082ac1" -->
   To rotate a shape about the point (px, py), which column-vector product is right?

   - [x] T(px, py) · R(θ) · T(−px, −py)
   - [ ] R(θ) · T(px, py)
   - [ ] T(−px, −py) · R(θ) · T(px, py)

   <details><summary>Answer</summary>

   Translate the pivot to the origin, rotate, translate back. With column vectors the rightmost matrix is applied first.

   </details>

3. <!-- q: open id="cdc38a9a" -->
   What does the matrix $\begin{pmatrix} 1 & 0 & 0.5 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix}$ do to a point in the column-vector convention? And in the row-vector convention?

   <details><summary>Answer</summary>

   Column vectors: translation by 0.5 in x. Row vectors: x' = x, y' = y, w' = 0.5x + 1 — the 0.5 sits where a perspective term lives, so after dividing by w' it is a projective transform, not a translation. Which convention the question uses changes the answer, so say which you assumed.

   </details>

## Check your understanding: worked problems
<!-- bite: f76c7fe5-5c1a-47fe-9457-a41be733302b -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="6ed0778a" answers="0;1" -->
   Fill in the gaps. Rotating (1, 0) by 90° anticlockwise about the origin gives (___, ___).

   <details><summary>Answer</summary>

   (0, 1). x' = x cos 90° − y sin 90° = 0, and y' = x sin 90° + y cos 90° = 1.

   </details>

2. <!-- q: exact id="840955b9" answer="1.73205080757" accept="√3|sqrt(3)" sigfigs="3" -->
   Rotate (2, 0) by 30° anticlockwise about the origin. What is the new x?

   <details><summary>Answer</summary>

   About 1.73. x' = 2 cos 30° = √3 ≈ 1.732 (and y' = 2 sin 30° = 1).

   </details>

3. <!-- q: gap id="6805a654" answers="4;6" -->
   Fill in the gaps. Scale the point (3, 4) by 2 about the pivot (2, 2). It lands at (___, ___).

   <details><summary>Answer</summary>

   (4, 6). Relative to the pivot it is (1, 2). Scaled: (2, 4). Add the pivot back: (4, 6).

   </details>

4. <!-- q: gap id="4ca58e02" answers="7;3" -->
   Fill in the gaps. Shear in x by k = 2 (x' = x + 2y) moves the point (1, 3) to (___, ___).

   <details><summary>Answer</summary>

   (7, 3). x' = 1 + 2 × 3 = 7, and y is unchanged.

   </details>

5. <!-- q: sketch id="df387f96" -->
   The square A(−1, 1), B(1, 1), C(1, −1), D(−1, −1) is rotated 30° anticlockwise about the origin. Sketch the square and its image on the same axes, and label every new corner with the question's letters.

   <details><summary>Answer</summary>

   ![Grey square from (-1,-1) to (1,1), and the blue square after a 30 degree anticlockwise rotation, with corners A' (-1.37, 0.37), B' (0.37, 1.37), C' (1.37, -0.37), D' (-0.37, -1.37).](images/square-rotated-30.svg)

   What to check:
   - B(1, 1) went to (0.37, 1.37): up and to the left, the anticlockwise way.
   - It is still a square of the same size, centred at the origin.
   - Each new corner carries its old letter (A', B', C', D'), not a relabelled one.

   </details>

6. <!-- q: points id="9e3e780c" xmin="-1" xmax="5" ymin="0" ymax="4" step="1" snap="0.5" answer="2,1 2,3 0,1" labels="A',B',C'" tolerance="0.2" ghost="1,1 3,1 1,2" polygon="true" -->
   The triangle A(1, 1), B(3, 1), C(1, 2) is shown faintly. Rotate it 90° anticlockwise about A, then scale by 2 in x about A, then translate by (1, 0). Place A', B' and C'.

   <details><summary>Answer</summary>

   A'(2, 1), B'(2, 3), C'(0, 1). Work relative to A. B is (2, 0); rotating 90° gives (0, 2), and scaling x by 2 leaves it (0, 2), so it lands at (1, 3), then (2, 3) after the translation. C is (0, 1); it becomes (−1, 0), then (−2, 0), then (−1, 1), then (0, 1). A is the pivot, so it only moves by the translation, to (2, 1).

   </details>

7. <!-- q: gap id="4a210d7a" answers="-2;3" -->
   Fill in the gaps. In column vectors, the matrix $\begin{pmatrix} 0 & -1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{pmatrix}$ sends the point $(3, 2)$ to (___, ___).

   <details><summary>Answer</summary>

   $(-2, 3)$. Read the pattern first: the $2 \times 2$ block is $\cos 90°$ and $\sin 90°$, so this is a rotation of $90°$ anticlockwise about the origin. Then $x' = 3\cos 90° - 2\sin 90° = -2$ and $y' = 3\sin 90° + 2\cos 90° = 3$.

   </details>

## Practice: independent tasks
<!-- bite: 13d731c6-802d-4c94-8efa-087d4137fc11 -->

From SSG 511 (see the [[computer-graphics/37-ssg-511-question-bank|question bank]] for the full wording):

1. **Exam Q2** — draw the subdivided square's image under the 60° rotation, the matrix $\begin{pmatrix}1&0&0\\1&3&0\\0&0&1\end{pmatrix}$, and $\begin{pmatrix}1&0&0.5\\0&1&0\\0&0&1\end{pmatrix}$. Transform the midpoints too.
2. **Assignment B-3** — translate, rotate, rotate-about-a-point, and **recover an affine matrix from three point pairs** (six unknowns, six equations).
3. **Supplementary 2** — translate triangle $A(0,0)$, $B(5,0)$, $C(5,5)$ by $(2,3)$.

**Done when** each answer passes the pivot check.

## Limits: what these matrices cannot do
<!-- bite: 74a8139a-c3db-4246-a055-fd7b8fec0424 -->

- **Angles and lengths are not preserved in general.** Affine matrices keep straight lines straight and parallels parallel, but a shear leans right angles and a non-uniform scaling stretches one axis more than the other. Rotation and translation are the ones that keep shape and size; check which you have before claiming a shape is unchanged.
- **Order is part of the answer.** Spin-then-slide and slide-then-spin land in different places, because matrix multiplication does not commute. In a composite, name the order in words before multiplying anything.
- **The bottom row $(0, 0, 1)$ is the affine promise.** If a matrix breaks it (as in the quiz question above, read in the wrong convention), dividing by the new $w$ becomes necessary and you have left affine transforms for projective ones — a different topic, usually flagged in the question.
- **Rounding is part of hand work.** Keeping $\sin 60°$ as $0.866$ instead of $\sqrt3/2$ moves answers in the third decimal. Exam answers to two or three decimals are fine; keep extra digits through a chain and round only at the end.

## Before moving on
<!-- bite: f178c63e-97f4-4b36-857e-4504fb83721a -->

You can write any basic 2D transform as a 3 × 3 matrix, push points through translation, scaling, rotation, shear and reflection by hand, read a matrix by its pattern, and compose transforms about a pivot in either convention — checking the pivot every time. **Next:** [[computer-graphics/15-clipping-1|Clipping 1: Region Codes and Cohen–Sutherland]]. Once you move, turn or zoom a shape, parts of it can end up outside the window you're looking through. Clipping cuts those parts away before any time is spent drawing them.

## Related
<!-- bite: 8ba7aa39-7696-4ef6-959e-c7b74efd4959 -->
- [[computer-graphics/17-2d-and-3d-transformations-2|2D and 3D Transformations 2]] — the 3D version
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]]
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: e94895f4-4b20-4b21-bbc9-560b4926ae76 -->

**Level:** Intermediate. **Covers:** Translation, scaling, rotation, shear and reflection as 3 × 3 homogeneous matrices, each worked through by hand (six worked examples); reading a matrix by its pattern; composing transforms (and why order matters); row- versus column-vector conventions; and the limits of affine matrices.

Part 1 of the course, after the three vectors-in-graphics lessons and before clipping. **This note is the by-hand, exam version** for 2D; [[computer-graphics/17-2d-and-3d-transformations-2|Transformations 2]] does 3D.
