---
id: 7ddca832-eb95-4c2d-9b65-9aaea5cd1c3b
---

# Gradient System Decomposition

**Many motions are two simple motions added together: falling downhill, and turning.**

## Before you start
<!-- bite: 0c99f630-909f-4822-867b-add148e29e3b -->

Read these first, in this order:

1. [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]], for changing one input at a time, and for the gradient.
2. [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]], for adding matrices, the transpose and the determinant.
3. [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], for eigenvalues, nodes and saddles.
4. [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], for $r$, $\theta$ and limit cycles.
5. [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], for energy that only falls, and for gradient systems.

By the end of this lesson you can:

1. test whether a system is a pure gradient system, and find its potential;
2. split a linear system into its downhill part and its turning part;
3. split a system with a limit cycle, and read the cycle off the potential;
4. say when the split proves stability and when it proves nothing.

## What gradient system decomposition is
<!-- bite: 071d2634-ccf7-43ae-8424-5754ddae2fad -->

In [[control-theory/105-lyapunov-stability-7|lesson 105]], a gradient system always ran straight downhill. But a pendulum swings, and an oscillator goes round and round. Is there still a hill hidden in their motion? Often, yes. We take the downhill part out, and see what is left.

![At a point on a hill, the green arrow points downhill, the orange arrow points along the slope, and the blue arrow, the real motion, is the two together.](images/ssg531-split-idea.svg)

> **Gradient system decomposition is writing a system as $\dot{x} = -\nabla P(x) + h(x)$, where $-\nabla P(x)$ is a gradient part that runs downhill on a potential $P$, and $h(x)$ is the remainder.**

Big grammar for a small idea. **Decomposition** means taking apart. $P$ is a height. $\nabla P$ (read "grad P") is the arrow that points straight uphill, so $-\nabla P$ points straight downhill. $h$ is whatever is left.

## Think of it like this
<!-- bite: 196894b7-5478-47b5-aea4-3658a0e5664d -->

Pull the plug in a sink full of water. The water does two things at once: it falls towards the drain, and it swirls around. The falling is the gradient part. The swirling is the remainder. The swirl makes the path long and curly, but it doesn't lift the water back up. So the water still ends at the drain.

**Where the picture stops working.** In a sink, the swirl never pushes water uphill. In other systems the remainder can push uphill, and then the split alone proves nothing. Checking for that is most of the work.

## Terms used in gradient system decomposition
<!-- bite: 89ac62bf-4765-4df8-8acd-fd909242e458 -->

1. **Potential**, $P(x)$: This is also known as the **potential function**. It is the height of the hill at each state: one number for each point.
2. **Gradient part**: This is the piece $-\nabla P(x)$. It points the way $P$ falls fastest.
3. **Remainder**, $h(x)$: This is what is left when you take the gradient part out: $h = \dot{x} + \nabla P$. Often it only turns the state.
4. **Transpose**, $A^T$: This is the matrix $A$ with its rows written as columns.
5. **Symmetric part**, $S$: This is $\frac{1}{2}(A + A^T)$. It gives the downhill part of a linear system. A **symmetric** matrix is equal to its own transpose.
6. **Skew-symmetric part**, $K$: This is also known as the **antisymmetric part**. It is $\frac{1}{2}(A - A^T)$, and it gives the turning part.

## What the split tells you about P
<!-- bite: 8578b16d-3bc7-494e-aeba-1d653da61758 -->

As the state moves, does its height $P$ fall? The chain rule says $\dot{P} = \nabla P \cdot \dot{x}$. The dot is the **dot product**: multiply matching parts, then add.

$$\begin{aligned}
\dot{P} &= \nabla P \cdot \dot{x} &&\text{the chain rule} \\
\dot{P} &= \nabla P \cdot (-\nabla P + h) &&\text{put the split in} \\
\dot{P} &= -\nabla P \cdot \nabla P + \nabla P \cdot h &&\text{open the bracket} \\
\dot{P} &= -\|\nabla P\|^2 + \nabla P \cdot h &&\text{an arrow dotted with itself is its length squared}
\end{aligned}$$

![Left: the remainder runs along the line of equal height, so it is safe. Right: part of the remainder points uphill, so it must be checked.](images/ssg531-remainder-cases.svg)

1. **If $\nabla P \cdot h = 0$ everywhere**, the remainder is at a right angle to uphill. Then $\dot{P} = -\|\nabla P\|^2$, which is never positive, so $P$ never rises.
2. **If $\nabla P \cdot h$ can be positive**, the remainder can push uphill. Check whether $\|\nabla P\|^2$ is big enough to win.

So the good split is the one where $h$ is at a right angle to $\nabla P$.

## Testing for a pure gradient system
<!-- bite: 50f67954-1611-4977-8b10-33935e027e5c -->

First ask: is there any remainder at all? If there isn't, the system is a **pure gradient system**. Take $\dot{x}_1 = f_1$ and $\dot{x}_2 = f_2$. It is a pure gradient system on the whole plane exactly when

$$\frac{\partial f_1}{\partial x_2} = \frac{\partial f_2}{\partial x_1}$$

![Left: the two slopes are equal, and every path runs downhill to the bottom. Right: the slopes are 1 and minus 1, and the paths spiral.](images/ssg531-gradient-or-not.svg)

**Why?** If there is a hill, then $f_1 = -\frac{\partial P}{\partial x_1}$ and $f_2 = -\frac{\partial P}{\partial x_2}$. Take the slope of the first in $x_2$, and of the second in $x_1$. Both are $-\frac{\partial^2 P}{\partial x_1 \partial x_2}$, because the order of taking slopes doesn't matter.

If the test passes, find $P$ by going backwards from its slopes, $\frac{\partial P}{\partial x_1} = -f_1$ and $\frac{\partial P}{\partial x_2} = -f_2$.

## What a pure gradient system can never do
<!-- bite: 4d99fd23-d8eb-4d7b-a661-469a76ee4516 -->

Look again at the left side of the last picture. Nothing goes round. That is always true:

1. **It has no closed orbits.** One trip round a loop brings you back to the same place, so back to the same height. But $P$ falls all the way (except at a resting point). You can't walk only downhill and end where you started. So there are no limit cycles and no centres.
2. **It has no spirals at its resting points.** The test says its Jacobian (the table of slopes) is symmetric, and a symmetric matrix has only real eigenvalues. A focus needs complex ones. So, when no eigenvalue is 0, a resting point is a node or a saddle, never a focus.

So if a system spirals or goes round, it has a remainder.

## Worked example 1: is it a gradient system?
<!-- bite: 76b1956f-72f1-498d-885e-b00f8cdf9cb8 -->

**The question.** Is $\dot{x}_1 = -x_1^3 + x_1 + x_2$, $\dot{x}_2 = x_1 - x_2$ a pure gradient system? If it is, find $P$.

**The formula.** Test $\frac{\partial f_1}{\partial x_2} = \frac{\partial f_2}{\partial x_1}$. Then use $\frac{\partial P}{\partial x_1} = -f_1$ and $\frac{\partial P}{\partial x_2} = -f_2$.

**Step 1: the test.** In $f_1$, only the last term has $x_2$, so $\frac{\partial f_1}{\partial x_2} = 1$. In $f_2$, only the first term has $x_1$, so $\frac{\partial f_2}{\partial x_1} = 1$. They are equal, so **yes, it is a pure gradient system**.

**Step 2: go backwards from the first slope.**

$$\begin{aligned}
\frac{\partial P}{\partial x_1} &= -f_1 &&\text{the formula} \\
\frac{\partial P}{\partial x_1} &= -(-x_1^3 + x_1 + x_2) &&\text{put } f_1 \text{ in} \\
\frac{\partial P}{\partial x_1} &= x_1^3 - x_1 - x_2 &&\text{open the bracket}
\end{aligned}$$

Which function has this slope in $x_1$? Take it term by term: $\frac{1}{4}x_1^4$ has slope $x_1^3$, $\frac{1}{2}x_1^2$ has slope $x_1$, and $x_1x_2$ has slope $x_2$. So:

$$P = \frac{1}{4}x_1^4 - \frac{1}{2}x_1^2 - x_1x_2 + c(x_2)$$

$c(x_2)$ is a piece made only of $x_2$. Its slope in $x_1$ is 0, so the first slope can't see it.

**Step 3: use the second slope to find $c$.** From the $P$ above, $\frac{\partial P}{\partial x_2} = -x_1 + c'(x_2)$. It must equal $-f_2$:

$$\begin{aligned}
-x_1 + c'(x_2) &= -f_2 &&\text{the formula} \\
-x_1 + c'(x_2) &= -(x_1 - x_2) &&\text{put } f_2 \text{ in} \\
-x_1 + c'(x_2) &= -x_1 + x_2 &&\text{open the bracket} \\
c'(x_2) &= x_2 &&\text{add } x_1 \text{ to both sides}
\end{aligned}$$

The function with slope $x_2$ is $c = \frac{1}{2}x_2^2$. So:

$$P = \mathbf{\frac{1}{4}x_1^4 - \frac{1}{2}x_1^2 - x_1x_2 + \frac{1}{2}x_2^2}$$

## Seeing the two valleys
<!-- bite: 01bce18c-4dc9-4e69-b273-7197861cf340 -->

Here is that $P$, drawn like a map of hills.

![Grey lines of equal height with two valleys, at (1.41, 1.41) and (minus 1.41, minus 1.41), where P is minus 1, and a saddle at the origin. Six blue paths run downhill and end in one valley or the other.](images/ct-decomp-valleys.svg)

Each grey line joins points of equal height. Every blue path crosses them at a right angle, going down, and ends in one of the two green valleys. Nothing goes round.

The red dot in the middle is a pass between the valleys, like a road between two hills. Next, we find those three points by calculation.

## Worked example 1 continued: reading the hill
<!-- bite: e16c80c5-e2ea-40b0-a017-2a4982f29ed0 -->

**What we want:** the resting points of $\dot{x}_1 = -x_1^3 + x_1 + x_2$, $\dot{x}_2 = x_1 - x_2$, and what kind each one is.

**Step 1: find them.** Both rules must give 0. The second, $x_1 - x_2 = 0$, gives $x_2 = x_1$. Put that in the first:

$$\begin{aligned}
-x_1^3 + x_1 + x_1 &= 0 &&\text{put } x_2 = x_1 \text{ in} \\
-x_1^3 + 2x_1 &= 0 &&\text{add the like terms} \\
x_1(-x_1^2 + 2) &= 0 &&\text{take } x_1 \text{ out}
\end{aligned}$$

So $x_1 = 0$, or $x_1^2 = 2$, which gives $x_1 = \pm\sqrt{2} = \pm 1.41$. The resting points are $(0, 0)$, $(1.41, 1.41)$ and $(-1.41, -1.41)$.

**Step 2: the Jacobian**, the table of slopes, is $\begin{bmatrix}1 - 3x_1^2 & 1 \\ 1 & -1\end{bmatrix}$.

**Step 3: the two outer points.** There $x_1^2 = 2$, so the top-left number is $1 - 3(2) = 1 - 6 = -5$. Then $a + d = -5 + (-1) = -6$ and $ad - bc = (-5)(-1) - (1)(1) = 5 - 1 = 4$.

$$\begin{aligned}
\lambda^2 + 6\lambda + 4 &= 0 &&\lambda^2 - (a + d)\lambda + (ad - bc) = 0 \\
\lambda &= \frac{-6 \pm \sqrt{6^2 - 4(4)}}{2} &&\text{the quadratic formula} \\
\lambda &= \frac{-6 \pm \sqrt{36 - 4(4)}}{2} &&\text{square} \\
\lambda &= \frac{-6 \pm \sqrt{36 - 16}}{2} &&\text{multiply} \\
\lambda &= \frac{-6 \pm \sqrt{20}}{2} &&\text{subtract} \\
\lambda &= \frac{-6 \pm 4.472}{2} &&\text{take the square root} \\
\lambda &= \mathbf{-0.764} \text{ or } \mathbf{-5.236} &&\text{add or subtract, then divide by 2}
\end{aligned}$$

Both are real and negative: **stable nodes**, the two valleys. How deep? With $x_1 = x_2 = \sqrt{2}$, we have $x_1^4 = 4$ and $x_1^2 = x_1x_2 = x_2^2 = 2$:

$$\begin{aligned}
P &= \frac{1}{4}(4) - \frac{1}{2}(2) - 2 + \frac{1}{2}(2) &&\text{put the values in} \\
P &= 1 - 1 - 2 + 1 &&\text{multiply} \\
P &= \mathbf{-1} &&\text{add and subtract from left to right}
\end{aligned}$$

**Step 4: the origin.** The table is $\begin{bmatrix}1 & 1 \\ 1 & -1\end{bmatrix}$. Then $a + d = 1 - 1 = 0$ and $ad - bc = (1)(-1) - (1)(1) = -1 - 1 = -2$.

$$\begin{aligned}
\lambda^2 - 2 &= 0 &&\text{put } a + d = 0 \text{ and } ad - bc = -2 \text{ in} \\
\lambda^2 &= 2 &&\text{add 2 to both sides} \\
\lambda &= \mathbf{\pm 1.414} &&\text{take the square root}
\end{aligned}$$

One positive and one negative: a **saddle**, the pass between the valleys, where $P = 0$. Every eigenvalue is real, as promised.

## Splitting a linear system
<!-- bite: 71887993-77b0-4f95-ae6c-9f524ebd263e -->

For a linear system, $\dot{x} = Ax$, you can always split. Add the two parts and you get $A$ back:

$$A = S + K, \qquad S = \frac{1}{2}(A + A^T), \qquad K = \frac{1}{2}(A - A^T)$$

![Left: arrows Kx run along the circle. Right: arrows Sx point inside it.](images/ssg531-s-and-k.svg)

1. **$Sx$ is the gradient part.** Its potential is $P = -\frac{1}{2}x^TSx$.
2. **$Kx$ is the turning part.** With two states, $K = \begin{bmatrix}0 & k \\ -k & 0\end{bmatrix}$, so $Kx = (kx_2, -kx_1)$. Then $x \cdot Kx = kx_1x_2 - kx_1x_2 = 0$: always at a right angle to $x$, so it never changes your distance from the origin.

Now use $V = \frac{1}{2}\|x\|^2$, half the squared distance, as the energy. The chain rule gives $\dot{V} = x \cdot \dot{x}$:

$$\begin{aligned}
\dot{V} &= x \cdot Sx + x \cdot Kx &&\text{put } \dot{x} = Sx + Kx \text{ in} \\
\dot{V} &= x \cdot Sx &&\text{the turning part is 0}
\end{aligned}$$

In matrix writing, $\dot{V} = x^TSx$. If this is negative for every $x$ except 0, $S$ is called **negative definite**. Then **the origin is globally asymptotically stable**: every start ends there, whatever $K$ is.

## Worked example 2: splitting a 2×2 matrix
<!-- bite: deaefd57-0135-4354-b5cf-b08f08cf74b7 -->

**The formula.** $S = \frac{1}{2}(A + A^T)$ and $K = \frac{1}{2}(A - A^T)$.

**What we know:** $A = \begin{bmatrix}-2 & 3 \\ -1 & -4\end{bmatrix}$. **What we want:** $S = \ ?$, $K = \ ?$, $P = \ ?$ and the verdict.

**Step 1: the transpose.** Write the rows as columns: $A^T = \begin{bmatrix}-2 & -1 \\ 3 & -4\end{bmatrix}$.

**Step 2: find $S$.**

$$\begin{aligned}
S &= \frac{1}{2}\left(\begin{bmatrix}-2 & 3 \\ -1 & -4\end{bmatrix} + \begin{bmatrix}-2 & -1 \\ 3 & -4\end{bmatrix}\right) &&\text{put the values in} \\
S &= \frac{1}{2}\begin{bmatrix}-4 & 2 \\ 2 & -8\end{bmatrix} &&\text{add matching numbers} \\
S &= \begin{bmatrix}\mathbf{-2} & \mathbf{1} \\ \mathbf{1} & \mathbf{-4}\end{bmatrix} &&\text{halve every number}
\end{aligned}$$

**Step 3: find $K$.**

$$\begin{aligned}
K &= \frac{1}{2}\left(\begin{bmatrix}-2 & 3 \\ -1 & -4\end{bmatrix} - \begin{bmatrix}-2 & -1 \\ 3 & -4\end{bmatrix}\right) &&\text{put the values in} \\
K &= \frac{1}{2}\begin{bmatrix}0 & 4 \\ -4 & 0\end{bmatrix} &&\text{subtract matching numbers} \\
K &= \begin{bmatrix}\mathbf{0} & \mathbf{2} \\ \mathbf{-2} & \mathbf{0}\end{bmatrix} &&\text{halve every number}
\end{aligned}$$

**Step 4: find $P$.** The corner numbers of $S$ go with $x_1^2$ and $x_2^2$. The other two are equal, and both go with $x_1x_2$:

$$\begin{aligned}
P &= -\frac{1}{2}x^TSx &&\text{the formula} \\
P &= -\frac{1}{2}(-2x_1^2 + x_1x_2 + x_1x_2 - 4x_2^2) &&\text{put } S \text{ in} \\
P &= -\frac{1}{2}(-2x_1^2 + 2x_1x_2 - 4x_2^2) &&\text{add the like terms} \\
P &= \mathbf{x_1^2 - x_1x_2 + 2x_2^2} &&\text{multiply every term by } -\tfrac{1}{2}
\end{aligned}$$

**Step 5: the verdict.** A symmetric 2×2 matrix is negative definite when its top-left number is negative and its determinant is positive. Here the top-left number is $-2$, and:

$$\begin{aligned}
\det S &= (-2)(-4) - (1)(1) &&ad - bc \\
\det S &= 8 - (1)(1) &&\text{multiply the first pair} \\
\det S &= 8 - 1 &&\text{multiply the second pair} \\
\det S &= 7 &&\text{subtract}
\end{aligned}$$

So $S$ is negative definite. (Its eigenvalues are $-1.586$ and $-4.414$, both negative.) **The origin is globally asymptotically stable.**

## Worked example 2 continued: the split at one point
<!-- bite: e5e2893d-4081-4b40-b14d-a0ea45352521 -->

Now watch the two parts at $x = (2, 1)$. Row times column gives:

- $Sx = (-2(2) + 1(1),\ 1(2) - 4(1)) = (-4 + 1,\ 2 - 4) = (-3, -2)$
- $Kx = (0(2) + 2(1),\ -2(2) + 0(1)) = (2, -4)$
- Together: $Ax = (-3 + 2,\ -2 - 4) = (-1, -6)$

![At the point (2, 1), the green arrow Sx points inside the dashed circle, the orange arrow Kx leaves along it, and the blue arrow Ax is their sum.](images/ct-decomp-linear.svg)

**The energy rate.** Turning: $x \cdot Kx = 2(2) + 1(-4) = 4 - 4 = \mathbf{0}$, so it adds nothing. Downhill: $x \cdot Sx = 2(-3) + 1(-2) = -6 - 2 = \mathbf{-8}$. So $\dot{V} = -8$, and the state is getting closer to the origin.

## Worked example 3: a limit cycle hidden in a potential
<!-- bite: 0e2dffc5-ec13-4c5d-b4b0-8e18505d5fc1 -->

**The question.** Write $r^2$ for $x_1^2 + x_2^2$. Split this system, and say how it moves:

$$\dot{x}_1 = x_1(9 - r^2) - 2x_2, \qquad \dot{x}_2 = x_2(9 - r^2) + 2x_1$$

**The formulas**, from [[control-theory/93-limit-cycles-1|lesson 93]]: $r\dot{r} = x_1\dot{x}_1 + x_2\dot{x}_2$ and $\dot\theta = \frac{x_1\dot{x}_2 - x_2\dot{x}_1}{r^2}$. When $\dot{r} = g(r)$, the potential is $P(r) = -\int_0^r g(s)\,ds$, because downhill means $\dot{r} = -P'(r)$.

**Step 1: find $\dot{r}$.**

$$\begin{aligned}
r\dot{r} &= x_1\dot{x}_1 + x_2\dot{x}_2 &&\text{the formula} \\
r\dot{r} &= x_1^2(9 - r^2) - 2x_1x_2 + x_2\dot{x}_2 &&\text{put } \dot{x}_1 \text{ in} \\
r\dot{r} &= x_1^2(9 - r^2) - 2x_1x_2 + x_2^2(9 - r^2) + 2x_1x_2 &&\text{put } \dot{x}_2 \text{ in} \\
r\dot{r} &= x_1^2(9 - r^2) + x_2^2(9 - r^2) &&\text{the } 2x_1x_2 \text{ terms cancel} \\
r\dot{r} &= (x_1^2 + x_2^2)(9 - r^2) &&\text{take } (9 - r^2) \text{ out} \\
r\dot{r} &= r^2(9 - r^2) &&\text{since } x_1^2 + x_2^2 = r^2 \\
\dot{r} &= r(9 - r^2) &&\text{divide both sides by } r
\end{aligned}$$

**Step 2: find $\dot\theta$.**

$$\begin{aligned}
x_1\dot{x}_2 - x_2\dot{x}_1 &= x_1x_2(9 - r^2) + 2x_1^2 - x_2\dot{x}_1 &&\text{put } \dot{x}_2 \text{ in} \\
&= x_1x_2(9 - r^2) + 2x_1^2 - x_1x_2(9 - r^2) + 2x_2^2 &&\text{put } \dot{x}_1 \text{ in} \\
&= 2x_1^2 + 2x_2^2 &&\text{the } (9 - r^2) \text{ terms cancel} \\
&= 2r^2 &&\text{since } x_1^2 + x_2^2 = r^2
\end{aligned}$$

Divide by $r^2$: $\dot\theta = 2$. It turns at a steady 2 radians per second.

**Step 3: find $P$.** Open the bracket: $\dot{r} = 9r - r^3$. The function with slope $9r$ is $\frac{9}{2}r^2$, and the one with slope $r^3$ is $\frac{1}{4}r^4$. With the minus in front:

$$P = \mathbf{-\frac{9}{2}r^2 + \frac{1}{4}r^4}, \qquad h(x) = \mathbf{(-2x_2,\ 2x_1)}$$

**Step 4: is it the good split?** The gradient part is $(9 - r^2)$ times $(x_1, x_2)$, so $\nabla P$ is $(r^2 - 9)$ times $(x_1, x_2)$.

$$\begin{aligned}
\nabla P \cdot h &= (r^2 - 9)\big(x_1(-2x_2) + x_2(2x_1)\big) &&\text{the dot product} \\
\nabla P \cdot h &= (r^2 - 9)(-2x_1x_2 + 2x_1x_2) &&\text{multiply} \\
\nabla P \cdot h &= 0 &&\text{the bracket is 0}
\end{aligned}$$

**Yes.** The remainder never pushes uphill, so $P$ can only fall.

## Worked example 3 continued: the ring at the bottom
<!-- bite: 65269e3b-5f70-499e-aa3c-86a22afed20d -->

Where is $P$ lowest? Where its slope is 0:

$$\begin{aligned}
-9r + r^3 &= 0 &&\text{the slope of } -\tfrac{9}{2}r^2 + \tfrac{1}{4}r^4 \\
r(-9 + r^2) &= 0 &&\text{take } r \text{ out}
\end{aligned}$$

So $r = 0$, where $P = 0$, or $r^2 = 9$, which gives $r = 3$. There:

$$\begin{aligned}
P(3) &= -\frac{9}{2}(9) + \frac{1}{4}(81) &&\text{put } r = 3 \text{ in: } r^2 = 9,\ r^4 = 81 \\
P(3) &= -40.5 + 20.25 &&\text{multiply} \\
P(3) &= \mathbf{-20.25} &&\text{add}
\end{aligned}$$

![P against the distance from the origin: a hilltop at r = 0, falling to its lowest, minus 20.25, at r = 3, then rising steeply. Points on both sides roll towards r = 3.](images/ct-decomp-ring.svg)

So there is a hilltop in the middle, and round it a valley in the shape of a ring, with radius 3. From inside, the state rolls outwards. From outside, it rolls inwards.

## Seeing the state circle the valley
<!-- bite: f41d5cb9-da20-45ee-a840-9de2a2208654 -->

![Four paths, two starting next to the origin and two at distance 4.2, all bend onto the circle of radius 3 and go round it.](images/ct-decomp-cycle.svg)

At the bottom of the ring, $\nabla P = 0$, so the downhill part has nothing left to do. But the turning part is still running, at 2 radians per second. It carries the state round and round. That is a **stable limit cycle** of radius 3. One trip is $2\pi$ radians, so it takes $\frac{2\pi}{2} = \pi = 3.14$ s.

Remember this one: **the gradient part chooses the orbit, and the remainder drives the state round it.**

## Worked example 4: a split that decides nothing
<!-- bite: 8a74a0f3-f5a6-466b-a9bf-435d0943f304 -->

**The question.** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$ has eigenvalues $-1$ and $-2$, so we already know it is stable. Does the split prove it?

**The formula.** $S = \frac{1}{2}(A + A^T)$. The proof needs $S$ to be negative definite.

**Step 1: find $S$.**

$$\begin{aligned}
S &= \frac{1}{2}\left(\begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix} + \begin{bmatrix}0 & -2 \\ 1 & -3\end{bmatrix}\right) &&\text{put the values in} \\
S &= \frac{1}{2}\begin{bmatrix}0 & -1 \\ -1 & -6\end{bmatrix} &&\text{add matching numbers} \\
S &= \begin{bmatrix}0 & -0.5 \\ -0.5 & -3\end{bmatrix} &&\text{halve every number}
\end{aligned}$$

**Step 2: test it.** The top-left number is 0, not negative. And the determinant is:

$$\begin{aligned}
\det S &= (0)(-3) - (-0.5)(-0.5) &&ad - bc \\
\det S &= 0 - (-0.5)(-0.5) &&\text{multiply the first pair} \\
\det S &= 0 - 0.25 &&\text{multiply the second pair} \\
\det S &= \mathbf{-0.25} &&\text{subtract}
\end{aligned}$$

It is negative, so $S$ is **not** negative definite. (Its eigenvalues are $0.081$ and $-3.081$: one of each sign.)

**Step 3: see it fail at one point.** Take $x = (1, -0.1)$:

$$\begin{aligned}
\dot{V} &= x^TSx &&\text{the formula} \\
\dot{V} &= -x_1x_2 - 3x_2^2 &&\text{put } S \text{ in} \\
\dot{V} &= -(1)(-0.1) - 3(-0.1)^2 &&\text{put the point in} \\
\dot{V} &= 0.1 - 3(-0.1)^2 &&\text{multiply the first term} \\
\dot{V} &= 0.1 - 3(0.01) &&\text{square} \\
\dot{V} &= 0.1 - 0.03 &&\text{multiply} \\
\dot{V} &= \mathbf{+0.07} &&\text{subtract}
\end{aligned}$$

The state is moving *away* from the origin there, in a stable system.

**The verdict: none.** The split didn't prove stability, and it didn't disprove it. It is a **sufficient** test: passing proves stability, failing proves nothing.

## Worked example 4 continued: a better energy
<!-- bite: 5c68036c-5a90-4983-97d2-7c38b0357396 -->

![Two energies along the motion from (1, minus 0.1). The red one, half the squared distance, rises from 0.505 to 0.515 before falling. The green one, from the Lyapunov equation, falls from 1.20 all the way.](images/ct-decomp-fails.svg)

The red curve is half the squared distance, $\frac{1}{2}\|x\|^2$. It rises a little, from $0.505$ to $0.515$, before it falls.

The green curve is the energy that [[control-theory/105-lyapunov-stability-7|lesson 105]] found for this same $A$ by solving the Lyapunov equation: $1.25x_1^2 + 0.5x_1x_2 + 0.25x_2^2$. It falls all the way.

So when $S$ fails, don't say "unstable". Solve the Lyapunov equation instead. It finds the tilted bowl that plain distance misses.

## Common pitfalls
<!-- bite: 69f6cb8c-f487-4b63-b270-2a3ab62215f4 -->

1. **Reading "S is not negative definite" as "unstable".** Worked example 4 is stable. The test simply gave no answer.
2. **Forgetting the minus sign.** The gradient part is $-\nabla P$. So for a linear system, $P = -\frac{1}{2}x^TSx$, not $+\frac{1}{2}x^TSx$.
3. **Assuming the remainder is harmless.** It is harmless only when $\nabla P \cdot h = 0$. Work it out.
4. **Thinking there is only one split.** You can move a piece from $-\nabla P$ into $h$ and the equation is still true. Choose the split where $h$ is at a right angle to $\nabla P$, if there is one.

## Limits: finding the split is the hard part
<!-- bite: 0a60e044-460e-471a-81b2-b8abb7dbea42 -->

- **Linear systems always split by formula. Nonlinear ones don't.** You look for the parts by eye, such as the "in or out" terms and the turning terms in worked example 3. A split with a right angle may be hard to find.
- **A right angle to $x$ is not a right angle to $\nabla P$.** In worked example 2, $Kx$ is at a right angle to $x$. So the energy to use there is $\frac{1}{2}\|x\|^2$, not $P$.
- **Downhill doesn't mean at rest.** In worked example 3, $P$ never rises, and the state still goes round for ever.

## Check your understanding
<!-- bite: 2f8d4b63-27e6-484e-bd33-85deba6815f1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4be1c730" -->
   Which of these is a pure gradient system?

   - [ ] $\dot{x}_1 = -2x_1 + 3x_2$, $\dot{x}_2 = -3x_1 - x_2$
   - [x] $\dot{x}_1 = -2x_1 + 3x_2$, $\dot{x}_2 = 3x_1 - x_2^3$
   - [ ] $\dot{x}_1 = x_2$, $\dot{x}_2 = -4x_1$
   - [ ] $\dot{x}_1 = -x_1 + x_2$, $\dot{x}_2 = 2x_1 - x_2$

   <details><summary>Answer</summary>

   Compare the slope of $f_1$ in $x_2$ with the slope of $f_2$ in $x_1$. In order, the pairs are:

   - $3$ and $-3$: not equal.
   - $3$ and $3$: **equal**.
   - $1$ and $-4$: not equal.
   - $1$ and $2$: not equal.

   </details>

2. <!-- q: exact id="d05a92f6" answer="4" -->
   For $A = \begin{bmatrix}-1 & 6 \\ 2 & -8\end{bmatrix}$, what is the top-right number of the symmetric part, $S = \frac{1}{2}(A + A^T)$?

   <details><summary>Answer</summary>

   The top-right number of $A$ is 6. The top-right number of $A^T$ is 2, because rows become columns.

   $$\begin{aligned}
   s &= \frac{1}{2}(6 + 2) &&\text{put the values in} \\
   s &= \frac{1}{2}(8) &&\text{add} \\
   s &= \mathbf{4} &&\text{halve}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="71c8e3ab" answer="-2" -->
   For $A = \begin{bmatrix}-3 & 1 \\ 5 & -7\end{bmatrix}$, what is the top-right number of the skew-symmetric part, $K = \frac{1}{2}(A - A^T)$?

   <details><summary>Answer</summary>

   The top-right number of $A$ is 1. The top-right number of $A^T$ is 5.

   $$\begin{aligned}
   k &= \frac{1}{2}(1 - 5) &&\text{put the values in} \\
   k &= \frac{1}{2}(-4) &&\text{subtract} \\
   k &= \mathbf{-2} &&\text{halve}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="a93f06d4" answer="-156.25" -->
   A system has $\dot{r} = r(25 - r^2)$ and $\dot\theta = 1$. Its potential is $P(r) = -\frac{25}{2}r^2 + \frac{1}{4}r^4$. What is $P$ on its limit cycle?

   <details><summary>Answer</summary>

   The cycle is at the lowest place of $P$, where the slope is 0:

   $$\begin{aligned}
   -25r + r^3 &= 0 &&\text{the slope of } P \\
   -25 + r^2 &= 0 &&\text{divide both sides by } r, \text{ which is not 0} \\
   r^2 &= 25 &&\text{add 25 to both sides} \\
   r &= 5 &&\text{take the square root}
   \end{aligned}$$

   Now put $r = 5$ in, with $r^2 = 25$ and $r^4 = 625$:

   $$\begin{aligned}
   P &= -\frac{25}{2}(25) + \frac{1}{4}(625) &&\text{put the values in} \\
   P &= -312.5 + 156.25 &&\text{multiply} \\
   P &= \mathbf{-156.25} &&\text{add}
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="5e27bd18" -->
   The symmetric part of a matrix $A$ has eigenvalues $-4$ and $0.3$. What does the split tell you about $\dot{x} = Ax$?

   - [ ] It is unstable
   - [ ] It is asymptotically stable
   - [x] Nothing: check the eigenvalues of $A$ or solve the Lyapunov equation
   - [ ] It has a limit cycle

   <details><summary>Answer</summary>

   If both eigenvalues of $S$ were negative, the system would be stable. Here one is positive, so the test fails, and a failed test proves nothing either way.

   </details>

6. <!-- q: open id="c6410f9e" -->
   Explain in your own words why a pure gradient system can never have a limit cycle, and what extra piece a system needs to have one.

   <details><summary>Answer</summary>

   Model answer: in a pure gradient system, the height $P$ falls at every point that isn't a resting point. One trip round a loop would bring the state back to the same height, and that can't happen if it only went down. To have a limit cycle, the system needs a remainder that keeps the state moving where $\nabla P = 0$, such as a turning part that carries it round the bottom of a ring-shaped valley.

   </details>

## Before moving on
<!-- bite: 6c88e1f4-03f3-41a1-b48b-832e42e4b1f3 -->

Compare two slopes to test for a pure gradient system. Use $S$ and $K$ to split a linear one. And check $\nabla P \cdot h$ before you trust a split.

**Done when** you can do worked example 2 without looking, and explain why a limit cycle needs a turning part.

**Next:** [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]], where part of the system is unknown, and all you have are two limits on it.

## Related
<!-- bite: 9e912ce1-8e4e-45e1-9dc4-34722d75119c -->

- Previous: [[control-theory/106-lyapunov-stability-8|106 — Lyapunov Stability 8: The Lyapunov Equation, Worked]], where you solve for the energy when plain distance isn't enough.
- [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], with pure gradient systems and gradient descent.
- [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]], with Bendixson's criterion, another way to rule out closed orbits.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 408e248e-bfcb-4fb1-b5d7-0ab8b5ec75b7 -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** the test for a pure gradient system, finding a potential, the symmetric and skew-symmetric split of a linear system, a limit cycle at the bottom of a potential, and when the split gives no verdict.

**Where it sits:** lesson 107 of 122, after the Lyapunov lessons and before absolute stability.

**Source:** written for the SSG 531 outline topic "gradient system decomposition" in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. The outline gives only the name, so this lesson takes the standard meaning: a gradient part plus a remainder. Pictures and numbers are checked in `scripts/diagrams/control_wave34.py` and `control_ssg531.py`.
