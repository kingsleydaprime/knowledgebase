---
id: e7237aac-3ea7-4240-aba5-664147ba2043
kind: checkpoint
minutes: 60
---

# SSG 511 Checkpoint 2: Circles, Clipping, Vectors and Transformations

A 1-hour test on [[computer-graphics/01-introduction-to-computer-graphics|lesson 01]] to [[computer-graphics/17-2d-and-3d-transformations-2|lesson 17]], leaning on the newest ones: circles and polygon filling, clipping, vectors, and 2D transformations. Take it when you've finished [[computer-graphics/17-2d-and-3d-transformations-2|lesson 17]], before curves.

**Instructions:** answer **all 20 questions**. The paper is out of 58 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen, a calculator and graph paper ready. The short questions, the pixel grid and the point plot are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: mcq id="69fe0c96" marks="2" -->

Bresenham's algorithm is drawing a line from $(3,1)$ to $(6,12)$. Which coordinate goes up by exactly 1 at every step? (2 marks)

- [ ] $x$, because lines always step in $x$
- [x] $y$, because the line is steep ($m > 1$)
- [ ] Both, alternately
- [ ] Neither: both are decided by $p$

<details><summary>Solution</summary>

**$y$.** $dx = 3$ and $dy = 11$, so the slope is greater than 1. The algorithm steps along the longer direction, $y$, one row at a time, and uses $p$ to decide when $x$ moves. Stepping in $x$ would leave gaps.

**Revise:** [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4: Bresenham for Steep Slopes and Every Direction]].

</details>

## Question 2
<!-- q: exact id="bc816bb5" marks="2" answer="8294400" accept="8,294,400" -->

A $1920 \times 1080$ screen stores 32 bits for each pixel. How many bytes does its frame buffer need? (2 marks)

<details><summary>Solution</summary>

$1920 \times 1080 = 2{,}073{,}600$ pixels, each 4 bytes: $8{,}294{,}400$ bytes, about 7.9 MiB.

**Revise:** [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]].

</details>

## Question 3

The midpoint circle algorithm is used to draw a circle of radius $r = 6$ about the origin.

### (a) The start value
<!-- q: exact id="5ad0eb9e" marks="1" answer="-5" -->

What is the starting decision parameter $p_0$? (1 mark)

<details><summary>Solution</summary>

$p_0 = 1 - r = 1 - 6 = -5$.

**Revise:** [[computer-graphics/09-circle-drawing|Circle Drawing]].

</details>

### (b) The first octant
<!-- q: grid id="21a36322" marks="4" cols="7" rows="7" axes="true" answer="0,6 1,6 2,6 3,5 4,4" given="0,6" -->

Draw the first octant of the circle of radius 6 about the origin with the midpoint circle algorithm, from $(0,6)$ until $x \ge y$. Light every pixel; $(0,6)$ is already lit. (4 marks)

<details><summary>Solution</summary>

| $k$ | $p_k$ | Choice | Next $(x, y)$ | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (0, 6) | |
| 0 | −5 | E | (1, 6) | −5 + 2(1) + 1 = −2 |
| 1 | −2 | E | (2, 6) | −2 + 2(2) + 1 = 3 |
| 2 | 3 | SE | (3, 5) | 3 + 2(3) + 1 − 2(5) = 0 |
| 3 | 0 | SE | (4, 4) | 0 + 2(4) + 1 − 2(4) = 1 |

Stop at $(4, 4)$, where $x = y$. The octant is $(0,6), (1,6), (2,6), (3,5), (4,4)$.

**Revise:** [[computer-graphics/09-circle-drawing|Circle Drawing]].

</details>

## Question 4
<!-- q: open id="6adb0f9c" marks="3" -->

A circle is centred at $(10, 10)$. The algorithm has just computed the octant point $(2, 6)$, relative to the centre. List the eight screen pixels that eight-way symmetry plots from it, and say why the centre is added only after the mirroring. (3 marks)

<details><summary>Solution</summary>

**The eight (2 marks).** Mirror about the origin: $(\pm2, \pm6)$ and $(\pm6, \pm2)$. Add the centre: $(12,16), (8,16), (12,4), (8,4), (16,12), (4,12), (16,8), (4,8)$.

**Why (1 mark).** The symmetry (swap $x$ and $y$, change signs) only holds for a circle centred at the origin. So you mirror first, about the origin, and then move every point to the real centre.

**Revise:** [[computer-graphics/09-circle-drawing|Circle Drawing]] (eight-way symmetry).

</details>

## Question 5
<!-- q: exact id="a79d813a" marks="1" answer="-15" -->

Bresenham's circle algorithm is used for a circle of radius 9. What is its starting decision value $d_0$? (1 mark)

<details><summary>Solution</summary>

$d_0 = 3 - 2r = 3 - 18 = -15$.

**Revise:** [[computer-graphics/09-circle-drawing|Circle Drawing]] (Bresenham's circle algorithm).

</details>

## Question 6
<!-- q: gap id="ad3405ab" marks="3" answers="2;4;6" -->

A polygon edge runs from $(2,1)$ up to $(8,4)$. The scan-line algorithm keeps the edge's inverse slope $dx/dy$ in its edge table, so that it can add it from one scan line to the next. Fill in the inverse slope, and where the edge crosses the scan lines $y = 2$ and $y = 3$. (3 marks)

The inverse slope is ___. The edge crosses $y = 2$ at $x =$ ___ and $y = 3$ at $x =$ ___.

<details><summary>Solution</summary>

$dx/dy = (8 - 2)/(4 - 1) = 2$. Starting from $x = 2$ at $y = 1$, each scan line up adds 2: $x = 4$ at $y = 2$ and $x = 6$ at $y = 3$. Adding the inverse slope, instead of solving for the crossing again, is the coherence that makes scan-line filling fast.

**Revise:** [[computer-graphics/10-polygon-filling|Polygon Filling]] (scan-line details).

</details>

## Question 7
<!-- q: mcq id="875cdf07" marks="2" -->

A scan line crosses a polygon's edges at $x = 3$, $x = 7$, $x = 11$ and $x = 15$. Using the odd–even rule, which pixels are filled? (2 marks)

- [ ] From 3 to 15
- [x] From 3 to 7 and from 11 to 15
- [ ] From 7 to 11
- [ ] From 3 to 11

<details><summary>Solution</summary>

**3 to 7 and 11 to 15.** Sort the crossings and pair them, 1st with 2nd and 3rd with 4th. You're inside between crossings 1 and 2, outside between 2 and 3, and inside again between 3 and 4.

**Revise:** [[computer-graphics/10-polygon-filling|Polygon Filling]] (scan-line algorithm).

</details>

## Question 8
<!-- q: mcq id="2e82b0af" marks="2" -->

A shape's outline is drawn in pixels, and two of its sides touch only at one corner, diagonally. A fill is started inside one side. Which fill spills through the diagonal gap into the other side? (2 marks)

- [ ] A 4-connected fill
- [x] An 8-connected fill
- [ ] Both
- [ ] Neither

<details><summary>Solution</summary>

**The 8-connected fill.** It spreads to the four diagonal neighbours as well as the four side neighbours, so it slips through a gap where two pixels meet only at a corner. A 4-connected fill only spreads up, down, left and right, so a diagonal touch stops it.

**Revise:** [[computer-graphics/10-polygon-filling|Polygon Filling]] (4-connected versus 8-connected).

</details>

## Question 9
<!-- q: gap id="12172330" marks="4" answers="1001;0010;0100;0000" -->

A clipping window runs from $(10, 10)$ to $(40, 30)$. Give the Cohen–Sutherland region code, in Top, Bottom, Right, Left order, of each point. (4 marks)

$(5, 35)$: ___ . $(45, 20)$: ___ . $(20, 5)$: ___ . $(25, 20)$: ___ .

<details><summary>Solution</summary>

- $(5, 35)$: above ($35 > 30$) and left ($5 < 10$): **1001**.
- $(45, 20)$: right ($45 > 40$) only: **0010**.
- $(20, 5)$: below ($5 < 10$) only: **0100**.
- $(25, 20)$: inside: **0000**.

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]].

</details>

## Question 10
<!-- q: mcq id="3b971539" marks="2" -->

A line's end points have Cohen–Sutherland codes 0101 and 0110. What happens to the line? (2 marks)

- [ ] It is accepted whole.
- [x] It is rejected straight away.
- [ ] It must be cut at an edge and tested again.
- [ ] It is clipped against the right edge only.

<details><summary>Solution</summary>

**It is rejected straight away.** $0101 \text{ AND } 0110 = 0100$, which isn't zero: both ends are below the window (the Bottom bit), so the line can't cross it.

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]].

</details>

## Question 11
<!-- q: open id="4406f909" marks="5" -->

Use Cohen–Sutherland to clip the line from $(2,3)$ to $(12,9)$ against the window $4 \le x \le 10$, $2 \le y \le 8$. Show the codes and each cut. (5 marks)

<details><summary>Solution</summary>

**Codes (1 mark).** $(2,3)$ is left: 0001. $(12,9)$ is above and right: 1010. AND = 0000, so it isn't rejected; clip.

**Cut 1, the start (1 mark).** Left edge $x = 4$: $y = 3 + 6 \times \frac{4 - 2}{10} = 4.2$. The start becomes $(4, 4.2)$, code 0000.

**Cut 2, the end, top bit first (1 mark).** Top edge $y = 8$: $x = 2 + 10 \times \frac{8 - 3}{6} \approx 10.33$. The end becomes $(10.33, 8)$, but that's still right of the window: code 0010.

**Cut 3 (1 mark).** Right edge $x = 10$: $y = 3 + 6 \times \frac{10 - 2}{10} = 7.8$. The end becomes $(10, 7.8)$, code 0000.

**Result (1 mark).** Both codes are 0000: the visible part runs from **$(4, 4.2)$ to $(10, 7.8)$**. Cut 2 is why a "maybe" isn't a "yes": one cut can leave a point that's still outside.

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]].

</details>

## Question 12
<!-- q: gap id="d43bc568" marks="4" answers="0.2|1/5;0.8|4/5;(3,3);(9,6)" -->

Use Liang–Barsky to clip the line from $(1,2)$ to $(11,7)$ against the window $3 \le x \le 9$, $1 \le y \le 6$. (4 marks)

$t_E =$ ___ and $t_L =$ ___, so the visible part runs from ___ to ___ (write points as $(x,y)$).

<details><summary>Solution</summary>

$dx = 10$, $dy = 5$.

| $k$ | $p_k$ | $q_k$ | $q_k/p_k$ | Kind |
|---|---|---|---|---|
| 1 (left) | −10 | −2 | 0.2 | entering |
| 2 (right) | 10 | 8 | 0.8 | leaving |
| 3 (bottom) | −5 | 1 | −0.2 | entering |
| 4 (top) | 5 | 4 | 0.8 | leaving |

$t_E = \max(0, 0.2, -0.2) = 0.2$ and $t_L = \min(1, 0.8, 0.8) = 0.8$. At $t = 0.2$: $(1 + 2,\ 2 + 1) = (3, 3)$. At $t = 0.8$: $(1 + 8,\ 2 + 4) = (9, 6)$, the top-right corner.

**Revise:** [[computer-graphics/16-clipping-2|Clipping 2]] (Liang–Barsky).

</details>

## Question 13
<!-- q: gap id="c9dc4f52" marks="3" answers="5;4;6.40312" sigfigs="3" -->

A drone flies from $A(2, -1)$ to $B(7, 3)$. Find the vector $\vec{AB}$ and its length. (3 marks)

$\vec{AB} = ($ ___ , ___ $)$, and its length is ___.

<details><summary>Solution</summary>

$\vec{AB} = B - A = (7 - 2,\ 3 - (-1)) = (5, 4)$. Length: $\sqrt{5^2 + 4^2} = \sqrt{41} \approx 6.403$.

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1 (maths): Points, Vectors and the Journey from A to B]].

</details>

## Question 14
<!-- q: exact id="a3bb672c" marks="2" answer="(6, 6)" accept="6,6|6, 6" -->

A ball moves in a straight line from $(4, 8)$ to $(12, 0)$. Using $P(t) = A + t(B - A)$, where is it at $t = \tfrac14$? Write it as $(x, y)$. (2 marks)

<details><summary>Solution</summary>

$B - A = (8, -8)$. $P(\tfrac14) = (4, 8) + \tfrac14(8, -8) = (4 + 2,\ 8 - 2) = (6, 6)$.

**Revise:** [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|Vectors 2 (maths): The Line Between Two Points]].

</details>

## Question 15
<!-- q: exact id="6c3188cf" marks="3" answer="53.3985" sigfigs="3" -->

Find the angle, in degrees, between the vectors $a = (1, 2, 2)$ and $b = (2, 0, 1)$. (3 marks)

<details><summary>Solution</summary>

$a \cdot b = 2 + 0 + 2 = 4$. $|a| = \sqrt{1 + 4 + 4} = 3$ and $|b| = \sqrt{4 + 0 + 1} = \sqrt5$. So $\cos\theta = \frac{4}{3\sqrt5} \approx 0.596$, and $\theta \approx 53.4°$.

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3 (maths): The Dot and Cross Products]].

</details>

## Question 16
<!-- q: exact id="b25c9667" marks="2" answer="0.707107" sigfigs="3" -->

A floor's normal is $N = (0, 1, 0)$, straight up. The light is in the direction $(1, 1, 0)$ from the floor. Normalise the light direction and use Lambert's law, brightness $= \max(0, N \cdot L)$, to find how brightly the floor is lit, as a fraction of full. (2 marks)

<details><summary>Solution</summary>

$L = \frac{(1, 1, 0)}{\sqrt2} \approx (0.707, 0.707, 0)$. $N \cdot L \approx 0.707$: the light comes in at 45°, so the floor gets about 71% of full brightness. Forgetting to normalise would give 1, which is wrong.

**Revise:** [[computer-graphics/13-vectors-in-graphics-3|Vectors in Graphics 3]] (Lambert lighting).

</details>

## Question 17
<!-- q: exact id="6460da56" marks="3" answer="(6, 3, 2)" accept="6,3,2|(6,3,2)" -->

A triangle has corners $A(1,0,0)$, $B(0,2,0)$ and $C(0,0,3)$. Find a normal to it by working out $\vec{AB} \times \vec{AC}$. Write it as $(x, y, z)$. (3 marks)

<details><summary>Solution</summary>

$\vec{AB} = (-1, 2, 0)$ and $\vec{AC} = (-1, 0, 3)$.

$$\vec{AB} \times \vec{AC} = (2 \cdot 3 - 0 \cdot 0,\ 0 \cdot (-1) - (-1) \cdot 3,\ (-1) \cdot 0 - 2 \cdot (-1)) = (6, 3, 2).$$

Check: $(6,3,2) \cdot (-1,2,0) = 0$ and $(6,3,2) \cdot (-1,0,3) = 0$, so it is at right angles to both sides.

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3 (maths): The Dot and Cross Products]].

</details>

## Question 18
<!-- q: points id="90de880a" marks="3" xmin="0" xmax="8" ymin="0" ymax="6" step="1" snap="1" answer="1,1 7,1 1,5" labels="P',Q',R'" ghost="1,1 4,1 1,3" polygon="true" -->

The triangle $P(1,1)$, $Q(4,1)$, $R(1,3)$ (shown faintly) is scaled by 2 in both directions **about the point $(1,1)$**. Place its image $P'$, $Q'$, $R'$. (3 marks)

<details><summary>Solution</summary>

Translate $(1,1)$ to the origin, scale, translate back: each point goes to $(1,1) + 2\big((x,y) - (1,1)\big)$.

- $P' = (1,1)$: the fixed point doesn't move.
- $Q' = (1,1) + 2(3, 0) = (7, 1)$.
- $R' = (1,1) + 2(0, 2) = (1, 5)$.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

## Question 19
<!-- q: exact id="5d40728e" marks="2" answer="(8, 5)" accept="8,5|(8,5)" -->

Points are row vectors $[x\ y\ 1]$, multiplied on the right by
$$\begin{pmatrix}1&0&0\\0&1&0\\3&-2&1\end{pmatrix}.$$
Where does $(5, 7)$ go? Write it as $(x, y)$. (2 marks)

<details><summary>Solution</summary>

$[5\ 7\ 1]$ times the matrix is $(5 + 3,\ 7 - 2,\ 1)$, so $(8, 5)$. With row vectors a translation sits in the bottom row; this one moves every point 3 right and 2 down.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

## Question 20
<!-- q: open id="ef35495d" marks="5" -->

Using row vectors $[x\ y\ 1]$, find the single matrix that rotates a shape by 90° anticlockwise about the point $(2, 1)$. Use it to find where $(4, 1)$ goes, and check your answer with the pivot. (5 marks)

<details><summary>Solution</summary>

**The order (1 mark).** With row vectors the first step is written first: $M = T(-2,-1)\,R(90°)\,T(2,1)$.

**The matrices (1 mark).** $T(-2,-1) = \begin{pmatrix}1&0&0\\0&1&0\\-2&-1&1\end{pmatrix}$, $R(90°) = \begin{pmatrix}0&1&0\\-1&0&0\\0&0&1\end{pmatrix}$, $T(2,1) = \begin{pmatrix}1&0&0\\0&1&0\\2&1&1\end{pmatrix}$.

**The product (2 marks).**
$$M = \begin{pmatrix}0&1&0\\-1&0&0\\3&-1&1\end{pmatrix}$$

**The point (1 mark).** $[4\ 1\ 1]M = (0 - 1 + 3,\ 4 + 0 - 1) = (2, 3)$. By hand: $(4,1)$ is 2 to the right of the pivot; a quarter turn anticlockwise puts it 2 above, at $(2, 3)$. The pivot $[2\ 1\ 1]M = (-1 + 3,\ 2 - 1) = (2, 1)$ stays put, so the order is right.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]] (rotation about a pivot).

</details>

## About this checkpoint

New questions on [[computer-graphics/01-introduction-to-computer-graphics|lesson 01]] to [[computer-graphics/17-2d-and-3d-transformations-2|lesson 17]], two from the line-drawing lessons and the rest from circles, filling, clipping, vectors and transformations, with fresh numbers rather than the lessons' own. Every number is computed and checked by `scripts/diagrams/cg_papers.py` (its `checkpoints()` function).
