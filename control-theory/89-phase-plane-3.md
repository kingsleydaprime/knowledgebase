---
id: d6a8a1da-ea85-4cfd-8232-a553be10fd51
---

# Phase Plane 3: The Equilibria of Linear Systems

**A linear system with two states can only move in a few shapes, and two numbers called eigenvalues tell you which one.**

## Before you start
<!-- bite: ce10980b-3c56-4381-bcb2-2a31128177fe -->

Read these first, in this order:

1. [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]], for powers.
2. [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]], for $j$, the number whose square is $-1$, and for describing a point by a distance and an angle. That lesson may write it as $i$. Engineers write $j$.
3. [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]], for multiplying by a matrix.
4. [[mathematics/04-linear-algebra/06-eigenvalues/01-eigenvalues-and-eigenvectors|Eigenvalues and Eigenvectors]].
5. [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]], for the product rule and the chain rule.
6. [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]].
7. [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]].

By the end of this lesson you can:

1. find the eigenvalues of a 2×2 matrix and name the equilibrium from them;
2. sketch each portrait, and say which line the paths finish along;
3. handle repeated eigenvalues and zero eigenvalues;
4. say why these results cover the whole plane for a linear system, but only a small area for a nonlinear one.

## What classifying linear equilibria is
<!-- bite: 9dfaa8c1-1a21-46a0-8bd3-64defe0ffe80 -->

In [[control-theory/87-phase-plane-1|lesson 87]], we drew the curves arrow by arrow. The pendulum made loops, then a spiral. What other shapes are there? And can we know the shape *before* drawing anything?

For a linear system, yes. A **linear** system is one whose rules only multiply the states by numbers and add them up, like $\dot{x}_1 = -3x_1 + 2x_2$. No squares, no sines.

Every linear system rests at the origin, where both states are 0. To **classify** the origin is to say which shape the paths make around it. There are six main shapes, and we will learn each one with its name.

Why learn them if real systems are not linear? Because close to a resting point, most real systems look like a linear one. So these shapes become the names we use everywhere.

## Think of it like this
<!-- bite: ec418f24-3c87-409c-bee6-62c1ccbf1ef1 -->

Think of water around the plughole in a sink.

- It can run straight into the hole. That is a **node**.
- It can go round and round as it drains. That is a **focus**.
- It can circle for ever and never go in. That is a **centre**.

Now think of rain falling on a ridge between two valleys. It comes towards the ridge, then runs off to one side or the other. That is a **saddle**.

Turn all the arrows round, and draining becomes gushing out: an unstable node or an unstable focus.

**Where the picture stops working.** Real water always drains in the end. In a centre it never does. And at a saddle, almost every path leaves.

## Seeing a system look like its linearisation
<!-- bite: e5fa11f8-ad88-4cfb-8f35-f834459119e3 -->

Close to 0, $\sin x_1$ is almost equal to $x_1$. Swap one for the other, and the pendulum becomes linear. That simple version is called its **linearisation**.

![The pendulum with friction, purple, and its linear version, grey dashes, from the same starts. Close in, on the left, the two can't be told apart. Far out, on the right, they part ways and one purple path goes over the top.](images/sweep-near-equilibrium.svg)

On the left we start close to the resting point, and the two curves lie on top of each other. On the right we start far away, and they separate. One real path even goes over the top, which the linear version can never do.

So near the resting point, you can trust the linear shape.

## The definition, and what it means
<!-- bite: 1810808e-8e32-40b4-90f1-d11fd4456b57 -->

We write both rules at once as $\dot{x} = Ax$, where $A$ is a 2×2 matrix that holds the four numbers. This is the definition for an exam:

> **The equilibrium of a second-order linear system $\dot{x} = Ax$ is classified as a node, a saddle point, a focus or a centre according to the eigenvalues of the matrix $A$.**

It's not as wicked as it sounds.

1. **Equilibrium**: This is the resting point, where nothing changes.
2. **Second-order**: This means two states, $x_1$ and $x_2$.
3. **Matrix $A$**: This is the box of four numbers from the two rules. For $\dot{x}_1 = -3x_1 + 2x_2$ and $\dot{x}_2 = 2x_1 - 3x_2$, it is $A = \begin{bmatrix}-3 & 2 \\ 2 & -3\end{bmatrix}$.
4. **Eigenvalues**: These are two numbers hidden inside $A$. They say how fast the state shrinks or grows. We find them next.

## Terms used in linear equilibria
<!-- bite: 5e6db1a5-3de5-443c-8c07-908bdf14ebc2 -->

1. **Node**: This is an equilibrium with two real eigenvalues of the same sign. All paths go in, or all paths go out, without circling.
2. **Saddle point**: This is an equilibrium with two real eigenvalues of opposite signs. Paths come in along one line and leave along another. It is always unstable.
3. **Focus**: This is also known as a **spiral point**. It has complex eigenvalues whose real part is not zero, so paths spiral in or out.
4. **Centre**: This is an equilibrium whose eigenvalues have a real part of exactly zero, like $\pm 2j$. Paths are closed loops.

**Real** means an ordinary number. **Complex** means it has a $j$ in it. In $-1 + 2j$, the **real part** is $-1$.

## Eigenvectors: the special directions
<!-- bite: 09c64e60-d16b-42a7-b176-d74450b793b4 -->

Multiply a point by $A$ and you get the arrow at that point. Usually the arrow points off to the side. But for a few special lines, the arrow stays on the same line. A direction like that is an **eigenvector** $v$, and the number that multiplies it is the **eigenvalue** $\lambda$ (read "lambda"):

$$Av = \lambda v$$

![The matrix (-3 2; 2 -3) at three points. At (1, 1) it gives (-1, -1), back along the same line, eigenvalue minus 1. At (1, -1) it gives (-5, 5), the same line, eigenvalue minus 5. At (1, 0) it gives (-3, 2), off the line, so that is not an eigenvector.](images/ssg531-eigen-arrows.svg)

At $(1, 1)$ the arrow is $(-1, -1)$: straight back to the origin. At $(1, -1)$ it is $(-5, 5)$: also straight back, but five times as strong. So start on one of these lines and you stay on it. A negative eigenvalue pulls you in. A positive one pushes you out.

## Finding the two eigenvalues
<!-- bite: 6787061c-0b74-4815-a7b5-70218886a38e -->

**The formula.** For $A = \begin{bmatrix}a & b \\ c & d\end{bmatrix}$, the eigenvalues are the two answers of $\det(A - \lambda I) = 0$. For a 2×2 matrix that opens up to:

$$\lambda^2 - (a + d)\lambda + (ad - bc) = 0$$

**What we know:** $a = -3$, $b = 2$, $c = 2$, $d = -3$. **What we want:** $\lambda = \ ?$

$$\begin{aligned}
a + d &= -3 + (-3) &&\text{put } a \text{ and } d \text{ in} \\
a + d &= -6 &&\text{add} \\
ad - bc &= (-3)(-3) - (2)(2) &&\text{put the four numbers in} \\
ad - bc &= 9 - (2)(2) &&\text{multiply the first pair} \\
ad - bc &= 9 - 4 &&\text{multiply the second pair} \\
ad - bc &= 5 &&\text{subtract} \\
\lambda^2 - (-6)\lambda + 5 &= 0 &&\text{put them in the formula} \\
\lambda^2 + 6\lambda + 5 &= 0 &&\text{minus a minus is plus} \\
(\lambda + 1)(\lambda + 5) &= 0 &&\text{factorise: } 1 \times 5 = 5,\ 1 + 5 = 6 \\
\lambda + 1 = 0 \ &\text{ or }\ \lambda + 5 = 0 &&\text{one bracket must be 0} \\
\lambda = \mathbf{-1} \ &\text{ or }\ \lambda = \mathbf{-5} &&\text{subtract 1, or subtract 5}
\end{aligned}$$

These match the two arrows we just saw. When it won't factorise, use the quadratic formula. For $\lambda^2 + p\lambda + q = 0$:

$$\lambda = \frac{-p \pm \sqrt{p^2 - 4q}}{2}$$

If $p^2 - 4q$ is negative, its square root has a $j$ in it, and the eigenvalues are complex.

## The three forms a matrix can take
<!-- bite: 7070d553-4fb2-4af0-99f0-f09534c0f851 -->

A trick makes this easier: measure along the eigenvectors instead of along $x_1$ and $x_2$. Put the eigenvectors in the columns of a matrix $M$, and call the new states $z = M^{-1}x$. In these states, the matrix becomes one of three simple forms:

$$\begin{bmatrix}\lambda_1 & 0 \\ 0 & \lambda_2\end{bmatrix}, \qquad \begin{bmatrix}\lambda & k \\ 0 & \lambda\end{bmatrix}, \qquad \begin{bmatrix}\alpha & -\beta \\ \beta & \alpha\end{bmatrix}$$

The first is for two different real eigenvalues. The second is for one that comes twice, and $k$ is 0 or 1. The third is for complex ones, $\alpha \pm j\beta$ ("alpha plus or minus j beta"), and its $M$ uses the real and imaginary parts of the eigenvector.

This simple form is the **real Jordan form**, $J_r$. With it, the path from any start $x_0$ is:

$$x(t) = Me^{J_rt}M^{-1}x_0$$

Read it from the right: change to $z$, let time pass, change back to $x$. That may tilt or stretch the shape, but its kind stays the same.

## Case 1: two different real eigenvalues
<!-- bite: 4a6f6957-f6f2-45eb-b557-6d9b6167bad4 -->

In the first form, each state follows its own rule:

$$\dot{z}_1 = \lambda_1z_1, \qquad \dot{z}_2 = \lambda_2z_2$$

Speed is $\lambda$ times position. That gives an exponential curve, with $e = 2.718\ldots$:

$$z_1 = z_{10}e^{\lambda_1t}, \qquad z_2 = z_{20}e^{\lambda_2t}$$

$z_{10}$ and $z_{20}$ are the starting values. If $\lambda$ is negative, that state dies away. If it is positive, it grows without end.

![Two parts that both start at 1. The slow part, with eigenvalue minus 1, is still 0.37 after 1 second. The fast part, with eigenvalue minus 5, is already down to 0.01.](images/ssg531-fast-and-slow.svg)

## Case 1: the curve each path follows
<!-- bite: 843eb2fe-a09d-4390-a5ad-a6506214272e -->

To draw the path, we need $z_2$ in terms of $z_1$, with no $t$. So we remove $t$:

$$\begin{aligned}
z_1 &= z_{10}e^{\lambda_1t} &&\text{the first state} \\
\frac{z_1}{z_{10}} &= e^{\lambda_1t} &&\text{divide both sides by } z_{10} \\
\left(\frac{z_1}{z_{10}}\right)^{\lambda_2/\lambda_1} &= \left(e^{\lambda_1t}\right)^{\lambda_2/\lambda_1} &&\text{raise both sides to the power } \lambda_2/\lambda_1 \\
\left(\frac{z_1}{z_{10}}\right)^{\lambda_2/\lambda_1} &= e^{\lambda_2t} &&\text{multiply the powers: } \lambda_1 \text{ cancels} \\
z_2 &= z_{20}e^{\lambda_2t} &&\text{the second state} \\
z_2 &= z_{20}\left(\frac{z_1}{z_{10}}\right)^{\lambda_2/\lambda_1} &&\text{put the line above it in} \\
z_2 &= Cz_1^{\lambda_2/\lambda_1} &&\text{call all the fixed numbers } C
\end{aligned}$$

(This is for $z_1$ and $z_{10}$ positive. The other sides are mirror copies.) So every path is a power curve. With $\lambda_1 = -1$ and $\lambda_2 = -5$, the power is 5, and the curve is $z_2 = Cz_1^5$.

## Case 1: stable and unstable nodes
<!-- bite: fd6f514b-c006-482b-a170-3d113bbb15fe -->

**Stable node: both eigenvalues are negative**, $\lambda_2 < \lambda_1 < 0$. Both states die away, so every path goes to the origin.

But they don't die at the same speed. Take $-1$ and $-5$. The $-5$ part dies much faster, so $-5$ is the **fast** eigenvalue and $-1$ is the **slow** one. This gives you two rules for sketching:

1. **Near the origin**, the fast part is already gone. Paths finish along the **slow eigenvector** $v_1$. We say they are tangent to it.
2. **Far away**, the fast part is big and changing quickly. Paths run beside the **fast eigenvector** $v_2$. We say they are parallel to it.

**Unstable node: both eigenvalues are positive**, $\lambda_2 > \lambda_1 > 0$. The curves are the same, but every arrow points outwards.

## Seeing a stable node
<!-- bite: c9a4479f-56c9-4942-95db-a3840c4910c2 -->

This is our matrix $A = \begin{bmatrix}-3 & 2 \\ 2 & -3\end{bmatrix}$, with eigenvalues $-1$ and $-5$.

![A stable node. The slow eigenvector (1, 1) with eigenvalue minus 1 is the blue dashed line, and the fast eigenvector (1, -1) with eigenvalue minus 5 is the orange dashed line. Far out, the purple paths run beside the orange line. Close in, they all finish along the blue line.](images/sweep-stable-node.svg)

Put your finger on any purple path near the edge and follow it in. At first it runs beside the orange line, the fast one. Then it bends, and it enters the origin along the blue line, the slow one.

To sketch a node by hand, draw the two eigenvector lines first. Then draw curves that start beside the fast line and finish along the slow line.

## Case 1: the saddle
<!-- bite: cba9f3e7-759a-4061-806b-50db5332e779 -->

**Saddle point: one eigenvalue is negative and the other is positive**, $\lambda_2 < 0 < \lambda_1$. One state dies away while the other grows.

So a path comes in along the **stable eigenvector** $v_2$ (the negative one), bends, and leaves along the **unstable eigenvector** $v_1$ (the positive one).

Four paths are special, because they are perfectly straight:

- two on the $v_2$ line, going **into** the origin (the stable trajectories);
- two on the $v_1$ line, going **out** of it (the unstable trajectories).

Start anywhere off the $v_2$ line, even by a hair, and in the end you are carried away. So a saddle is **always unstable**. The picture is in "The six portraits" below, at the top right.

## Case 2: complex eigenvalues
<!-- bite: eafc2f20-e778-4610-a7aa-7dd14dfcf2e5 -->

For $\alpha \pm j\beta$, the path turns. So we use its distance $r$ from the origin and its angle $\theta$ ("theta"):

![A point on an inward spiral. r is its distance from the origin and theta is the angle it has turned. Here alpha is minus 0.2 and beta is 1, so r shrinks while theta grows.](images/ssg531-polar-spiral.svg)

$$\dot{r} = \alpha r, \qquad \dot\theta = \beta$$

So $r(t) = r_0e^{\alpha t}$ and $\theta(t) = \theta_0 + \beta t$: the angle turns steadily.

- **$\alpha < 0$, stable focus**: it spirals in. **$\alpha > 0$, unstable focus**: it spirals out.
- **$\alpha = 0$, centre**: $r$ never changes, so it loops for ever.

## Case 2: where the two rules come from
<!-- bite: cf0c195d-d915-4601-a586-5e7b8149bda0 -->

The third form gives $\dot{z}_1 = \alpha z_1 - \beta z_2$ and $\dot{z}_2 = \beta z_1 + \alpha z_2$.

**The distance.** Pythagoras gives $r^2 = z_1^2 + z_2^2$.

$$\begin{aligned}
2r\dot{r} &= 2z_1\dot{z}_1 + 2z_2\dot{z}_2 &&\text{rate of change of both sides} \\
r\dot{r} &= z_1\dot{z}_1 + z_2\dot{z}_2 &&\text{divide by 2} \\
r\dot{r} &= z_1(\alpha z_1 - \beta z_2) + z_2(\beta z_1 + \alpha z_2) &&\text{put the two rules in} \\
r\dot{r} &= \alpha z_1^2 - \beta z_1z_2 + z_2(\beta z_1 + \alpha z_2) &&\text{open the first bracket} \\
r\dot{r} &= \alpha z_1^2 - \beta z_1z_2 + \beta z_1z_2 + \alpha z_2^2 &&\text{open the second bracket} \\
r\dot{r} &= \alpha z_1^2 + \alpha z_2^2 &&\text{the } \beta z_1z_2 \text{ terms cancel} \\
r\dot{r} &= \alpha(z_1^2 + z_2^2) &&\text{take out } \alpha \\
r\dot{r} &= \alpha r^2 &&\text{since } z_1^2 + z_2^2 = r^2 \\
\dot{r} &= \alpha r &&\text{divide by } r
\end{aligned}$$

**The angle.** Since $\tan\theta = \frac{z_2}{z_1}$, calculus gives $\dot\theta = \frac{z_1\dot{z}_2 - z_2\dot{z}_1}{r^2}$.

$$\begin{aligned}
\dot\theta &= \frac{z_1(\beta z_1 + \alpha z_2) - z_2(\alpha z_1 - \beta z_2)}{r^2} &&\text{put the two rules in} \\
\dot\theta &= \frac{\beta z_1^2 + \alpha z_1z_2 - z_2(\alpha z_1 - \beta z_2)}{r^2} &&\text{open the first bracket} \\
\dot\theta &= \frac{\beta z_1^2 + \alpha z_1z_2 - \alpha z_1z_2 + \beta z_2^2}{r^2} &&\text{open the second bracket} \\
\dot\theta &= \frac{\beta z_1^2 + \beta z_2^2}{r^2} &&\text{the } \alpha z_1z_2 \text{ terms cancel} \\
\dot\theta &= \frac{\beta(z_1^2 + z_2^2)}{r^2} &&\text{take out } \beta \\
\dot\theta &= \frac{\beta r^2}{r^2} &&\text{since } z_1^2 + z_2^2 = r^2 \\
\dot\theta &= \beta &&\text{cancel } r^2
\end{aligned}$$

## The six portraits
<!-- bite: d8109e08-b830-4873-849f-c0df21450fd1 -->

Here are all six on one page. Learn to draw these from memory, with the arrows.

![Six portraits. Top row: a stable node, with paths curving into the origin; an unstable node, the same curves going out; a saddle, with paths coming in along the upright line and leaving along the flat line. Bottom row: a stable focus spiralling in; an unstable focus spiralling out; and a centre of closed loops.](images/ct-pp-six-types.svg)

Look at the nodes and the saddle first. They have straight lines in them, because their eigenvalues are real. Then look at the bottom row. Nothing is straight there, because the eigenvalues are complex.

## Case 3: repeated eigenvalues
<!-- bite: 759ce50e-fd14-46c8-abcf-0b464e479935 -->

Sometimes the same eigenvalue comes twice, $\lambda_1 = \lambda_2 = \lambda$, and it isn't 0. Then it depends on $k$ in the second form:

![Two stable nodes with a repeated eigenvalue of minus 1. Left, k = 0: every path is a straight line into the origin, a star node. Right, k = 1: every path bends and enters along the one eigenvector, the flat axis, a degenerate node.](images/ssg531-repeated-eigenvalues.svg)

1. **$k = 0$, star node.** Both states die at the same speed, so there is no fast or slow line. Every path is straight.
2. **$k = 1$, degenerate node.** There is only one eigenvector, and every path bends to finish along it. Here $z_1 = e^{\lambda t}(z_{10} + kz_{20}t)$ and $z_2 = z_{20}e^{\lambda t}$.

Both are stable if $\lambda < 0$ and unstable if $\lambda > 0$.

## Case 4: zero eigenvalues
<!-- bite: 53e53728-3728-4f44-b059-8e7afbe81c51 -->

If an eigenvalue is 0, there isn't just one resting point. There is **a whole line of them**: every point where $Ax = 0$. This line is called the **null space** of $A$.

![Left: eigenvalues 0 and minus 1, with every path going straight to the green line of resting points. Right: both eigenvalues 0, with every path off the green line sliding along beside it for ever.](images/ssg531-zero-eigenvalues.svg)

1. **One zero** ($\lambda_1 = 0$, $\lambda_2 \ne 0$): $z_1$ never changes and $z_2 = z_{20}e^{\lambda_2t}$. Paths go straight **to** the line if $\lambda_2 < 0$, and straight **away** if $\lambda_2 > 0$.
2. **Both zero, with $k = 1$** ($\dot{z}_1 = z_2$, $\dot{z}_2 = 0$): $z_2$ never changes and $z_1 = z_{10} + z_{20}t$. Paths slide **beside** the line at a steady speed.

(If $A$ is all zeros, nothing moves at all.)

## The summary
<!-- bite: a3e00277-6535-44bb-a289-1ac5c3abd666 -->

| Eigenvalues | Name |
|---|---|
| both real, both negative | stable node |
| both real, both positive | unstable node |
| real, opposite signs | saddle |
| complex, real part negative | stable focus |
| complex, real part positive | unstable focus |
| complex, real part zero | centre |

**Any eigenvalue with a positive real part means unstable. All real parts negative means stable.**

Remember this one: for a **linear** system, the result is true **globally**, all over the plane. For a **nonlinear** system, it is only true **locally**, close to the resting point.

## Check your understanding
<!-- bite: 19c03f6c-ba4b-4746-b5f4-dd3623226b49 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1c8a4e59" -->
   $A = \begin{bmatrix}1 & 2 \\ 3 & 0\end{bmatrix}$ has eigenvalues 3 and −2. What is the equilibrium?

   - [ ] Stable node
   - [ ] Unstable node
   - [x] Saddle point
   - [ ] Centre

   <details><summary>Answer</summary>

   Both are real, one is positive and one is negative, so it is a saddle.

   A quick check: the two eigenvalues multiply to give $ad - bc = (1)(0) - (2)(3) = -6$. When this is negative, the signs are opposite, so it is always a saddle.

   </details>

2. <!-- q: mcq id="7e2f0b36" -->
   $A = \begin{bmatrix}-1 & 2 \\ -2 & -1\end{bmatrix}$. What is the equilibrium?

   - [x] Stable focus
   - [ ] Unstable focus
   - [ ] Centre
   - [ ] Stable node

   <details><summary>Answer</summary>

   The formula: $\lambda^2 - (a + d)\lambda + (ad - bc) = 0$.

   $$\begin{aligned}
   a + d &= -1 + (-1) = -2 &&\text{add the diagonal} \\
   ad - bc &= 1 - (-4) = 5 &&\text{subtract} \\
   \lambda^2 + 2\lambda + 5 &= 0 &&\text{put them in} \\
   \lambda &= \frac{-2 \pm \sqrt{2^2 - 4(5)}}{2} &&\text{the quadratic formula} \\
   \lambda &= \frac{-2 \pm \sqrt{4 - 20}}{2} &&\text{square and multiply} \\
   \lambda &= \frac{-2 \pm \sqrt{-16}}{2} &&\text{subtract} \\
   \lambda &= \frac{-2 \pm 4j}{2} &&\text{the square root of } {-16} \text{ is } 4j \\
   \lambda &= -1 \pm 2j &&\text{divide by 2}
   \end{aligned}$$

   Complex, with a negative real part: a stable focus.

   </details>

3. <!-- q: mcq id="d40b9c72" -->
   $A = \begin{bmatrix}-1 & 0 \\ 0 & -3\end{bmatrix}$. Near the origin, trajectories are tangent to which axis?

   - [x] The $x_1$ axis, the slow eigenvector (eigenvalue −1)
   - [ ] The $x_2$ axis, the fast eigenvector (eigenvalue −3)
   - [ ] Neither; they spiral
   - [ ] The line $x_1 = x_2$

   <details><summary>Answer</summary>

   The $x_2$ part goes with $e^{-3t}$, so it dies faster. Near the origin, only the $x_1$ part is left. So the paths finish along the slow eigenvector, which is the $x_1$ axis.

   </details>

4. <!-- q: gap id="a3e57c18" answers="centre|center;0" -->
   $A = \begin{bmatrix}0 & 1 \\ -4 & 0\end{bmatrix}$ has eigenvalues $\pm 2j$, so the origin is a ___, and the real part of the eigenvalues is ___.

   <details><summary>Answer</summary>

   A centre, and the real part is 0. The paths are closed loops, shaped like ovals (ellipses).

   </details>

5. <!-- q: open id="6f9d2e04" -->
   $A = \begin{bmatrix}0 & 0 \\ 0 & -2\end{bmatrix}$. Describe its equilibria and its trajectories.

   <details><summary>Answer</summary>

   Model answer: The eigenvalues are 0 and −2. Since $\dot{x}_1 = 0$ and $\dot{x}_2 = -2x_2$, nothing changes when $x_2 = 0$. So the whole $x_1$ axis is a line of equilibria (the null space of $A$). On every other path, $x_1$ stays the same and $x_2 = x_{20}e^{-2t}$ dies away, so the path goes straight up or down onto the $x_1$ axis.

   </details>

## Before moving on
<!-- bite: 5069af22-4ebe-415f-bf1c-5cdfd7cd6db1 -->

Find the two eigenvalues, look at their signs and check whether they are complex, and you know the shape. Real ones give nodes and saddles. Complex ones give foci and centres.

**Done when** you can take a 2×2 matrix, find its eigenvalues, name the equilibrium and sketch it with arrows.

**Next:** [[control-theory/90-phase-plane-4|90 — Phase Plane 4: Linear Equilibria, Worked]], where you find the eigenvectors too and sketch a node, a saddle and a focus you haven't seen.

## Related
<!-- bite: b6ee4c71-f860-44e5-8c46-13b5260df02b -->

- Previous: [[control-theory/88-phase-plane-2|88 — Phase Plane 2: Vector Fields and Isoclines, Worked]], where you drew these shapes by hand before you knew their names.
- [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]], where these names are used on real, nonlinear systems.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 405cc412-04fb-4976-9d64-df04a9bf4a02 -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** the shapes a two-state linear system can make, and how the eigenvalues decide them.

**Where it sits:** lesson 89 of 122, part 3 of 6 on the phase plane. More worked examples are in part 4.

**Source:** F. Abdollahi, *Nonlinear Control*, lecture 2, slides 12 to 25. Pictures and numbers are checked in `scripts/diagrams/control_theory.py`, `control_sweep.py` and `control_ssg531.py`.
