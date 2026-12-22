---
id: 337ed242-6f2b-4ae2-b355-481ba4e11818
---

# Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method

**You can prove that a two-state linear system settles by solving three small equations, with no eigenvalues at all.**

## Before you start
<!-- bite: 6f4b8320-42ee-4148-98ac-135fcf65a6c7 -->

Read these first, in this order:

1. [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]], for the product rule and the chain rule.
2. [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]], for the gradient.
3. [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]], for multiplying matrices, the transpose and the determinant.
4. [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], for eigenvalues.
5. [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]], for the Jacobian.

The whole story of energy functions starts at [[control-theory/99-lyapunov-stability-1|lesson 99]]. The part you need is explained here.

By the end of this lesson you can:

1. solve the Lyapunov equation $PA + A^TP = -Q$ for a two-state system by hand;
2. use it to test a linear system's stability without finding eigenvalues;
3. state Lyapunov's indirect method and explain why it works;
4. explain why gradient systems and gradient descent settle.

## What the Lyapunov equation is
<!-- bite: 8f9498d1-4654-4e5f-a253-a8cbaee477cf -->

How do you know a swinging pendulum will stop? One way is to work out its whole motion. An easier way is to watch its energy. If the energy keeps falling until none is left, it must stop.

Aleksandr Lyapunov, a Russian mathematician, turned that into a method. Find something that behaves like energy, show that it always falls, and you have proved that the system settles. You never have to solve for the motion.

But who gives you the energy? For most systems you have to guess it, and that is hard.

For a **linear** system, $\dot{x} = Ax$, you don't guess. You solve one equation, $PA + A^TP = -Q$, and it hands you the energy. That is the **Lyapunov equation**. $A$ is your system. $Q$ is how fast you want the energy to fall, and you choose it. $P$ is the answer: it holds the shape of the energy.

## Think of it like this
<!-- bite: 66d7527c-b01e-4341-86af-aa10ee585001 -->

You want to show that a ball always ends up at one spot on the floor. So you look for a bowl that fits its motion, one where the ball is always rolling down. Carving bowls by trial and error takes all day.

The Lyapunov equation is a machine that makes the bowl. You put in the system and how fast the ball should come down. It gives you the exact bowl, or it tells you that no such bowl exists.

**Where the picture stops working.** The machine only makes a perfect bowl for a linear system. For a curved one, you can still use the bowl it makes, but only close to the resting point. That is the indirect method, later in this lesson.

## Energy that only falls
<!-- bite: 6e6e0320-1a3b-4125-a888-6e068439c168 -->
Call the energy $V$. It is a number you work out from the state $x$. To prove that a system settles at the origin, $V$ must do two things:

1. **It is a bowl.** $V = 0$ at the origin, and $V > 0$ everywhere else. This is called **positive definite**.
2. **It always falls.** Its rate of change along the motion, $\dot{V}$ (read "V dot"), is negative everywhere except at the origin. This is called **negative definite**.

![On the left, a ball rolls down inside a bowl, where V is the height and V is 0 at the bottom. On the right, V against time starts at 6 and only goes down, so its slope, V dot, is always negative.](images/ssg531-energy-bowl.svg)

If both are true, the state has to reach the origin. We say the origin is **asymptotically stable**: start close, stay close, and end up exactly there.

## The definition, and what it means
<!-- bite: 6b5fc3bb-5200-4c2a-b93a-e2e9bef6f0ef -->
> **The continuous Lyapunov equation for a linear system $\dot{x} = Ax$ is $PA + A^TP = -Q$, where $Q$ is a chosen symmetric positive definite matrix and $P$ is an unknown symmetric matrix.**

Easy, easy. It's only letters standing in a line. Let's meet them:

1. **Continuous**: This means time flows smoothly, not in steps.
2. **$A^T$**: This is the **transpose** of $A$: its rows become its columns.
3. **Symmetric**: This means the matrix equals its own transpose. So the two corners off the diagonal are the same: $P = \begin{bmatrix}p_1 & p_2 \\ p_2 & p_3\end{bmatrix}$.
4. **Positive definite matrix**: This is a matrix whose energy $V = x^TPx$ is a bowl. For two states, multiplying it out gives $V = p_1x_1^2 + 2p_2x_1x_2 + p_3x_2^2$.

To check that a 2×2 $P$ is positive definite, make sure two numbers are positive: the top-left number, $p_1$, and the determinant, $p_1p_3 - p_2^2$.

## Terms used in the Lyapunov equation
<!-- bite: e102fad7-9b14-4739-af8d-d138489ee0c8 -->

1. **Lyapunov function**: This is an energy $V$ that is a bowl and never goes up along the motion.
2. **Radially unbounded**: This is a bowl that keeps rising for ever in every direction, so there is no rim to fall over. With a bowl like that, *every* start reaches the origin, and the origin is **globally** asymptotically stable.
3. **Quadratic form**, $x^TPx$: This is an energy made only of squares and products of the states, such as $1.25x_1^2 + 0.5x_1x_2 + 0.25x_2^2$.
4. **Weighting matrix $Q$**: This is the matrix you choose. It says how fast the energy must fall at each state: $\dot{V} = -x^TQx$. We often choose $Q = I$, the identity matrix, so that $\dot{V} = -(x_1^2 + x_2^2)$.
5. **Discrete Lyapunov equation**: This is the version for a system that moves in steps: $A^TPA - P = -Q$.
6. **Indirect method**: This is also known as **Lyapunov's first method**. It decides whether a nonlinear resting point is stable by looking at its linearisation.

## Where the equation comes from
<!-- bite: a8ab7148-446a-43d0-8947-f19074a7c747 -->
Start with one state, $\dot{x} = ax$, and try the energy $V = Px^2$.

$$\begin{aligned}
\dot{V} &= 2Px\dot{x} &&\text{the chain rule} \\
\dot{V} &= 2Px(ax) &&\text{put } \dot{x} = ax \text{ in} \\
\dot{V} &= 2aPx^2 &&\text{multiply}
\end{aligned}$$

We want $\dot{V} = -Qx^2$, so we need $2aP = -Q$. That is the Lyapunov equation for one state.

With more states, the steps are the same, but the order of the matrices matters. Start from $V = x^TPx$.

$$\begin{aligned}
\dot{V} &= \dot{x}^TPx + x^TP\dot{x} &&\text{the product rule} \\
\dot{V} &= (Ax)^TPx + x^TP\dot{x} &&\text{put } \dot{x} = Ax \text{ in the first part} \\
\dot{V} &= (Ax)^TPx + x^TPAx &&\text{and in the second part} \\
\dot{V} &= x^TA^TPx + x^TPAx &&\text{since } (Ax)^T = x^TA^T \\
\dot{V} &= x^T(A^TP + PA)x &&\text{take out } x^T \text{ and } x
\end{aligned}$$

We want $\dot{V} = -x^TQx$. That happens when $A^TP + PA = -Q$, and there is our equation.

## Seeing a quadratic V
<!-- bite: 74f43296-209f-4275-8e31-824546a222e9 -->

Take $A = \begin{bmatrix}0 & 1 \\ -1 & -1\end{bmatrix}$ and $Q = I$. The equation gives $P = \begin{bmatrix}1.5 & 0.5 \\ 0.5 & 1\end{bmatrix}$, so $V = 1.5x_1^2 + x_1x_2 + x_2^2$.

![Blue ellipses join points of equal energy V, nested around the origin. The purple path from (2, 0) crosses every ellipse inwards and ends at the origin, because V dot is negative everywhere else.](images/sweep-lyap-bowl.svg)

You are looking straight down into the bowl. Each blue ellipse joins points of the same height.

The path crosses every ellipse inwards. It never crosses one going out, because $\dot{V} = -(x_1^2 + x_2^2)$ is negative everywhere except the origin.

## The theorem, both ways
<!-- bite: 86f3b9c4-01c7-402e-82a3-4fa645f18b1b -->

> **The linear system $\dot{x} = Ax$ is asymptotically stable if and only if, for any symmetric positive definite $Q$, the equation $PA + A^TP = -Q$ has a symmetric positive definite solution $P$.**

"If and only if" means it works in both directions:

1. **Found a bowl, so it settles.** If $P$ is positive definite, then $V = x^TPx$ is a bowl with no rim, and $\dot{V} = -x^TQx$ is always negative. So the origin is globally asymptotically stable, and every eigenvalue of $A$ has a negative real part.
2. **It settles, so there is a bowl.** If the system is asymptotically stable, this formula gives the bowl, and it is the only solution:

$$P = \int_0^\infty e^{A^Tt}Qe^{At}\,dt$$

$\int_0^\infty$ means "add up over all time". $e^{At}$ is the matrix that carries the state from the start to time $t$: $x(t) = e^{At}x(0)$ ([[control-theory/57-state-space-2|lesson 57]]).

## Seeing P built up
<!-- bite: bb40d28b-9482-41e2-ae7d-38abd4eb5c2c -->

![Three running totals, one for each number in P, for A with rows (0, 1) and (-1, -1). Each one rises and then levels off: p11 at 1.5, p12 at 0.5 and p22 at 1.0.](images/sweep-lyap-integral.svg)

Add up $e^{A^Tt}Qe^{At}$ as time passes, and each number levels off at the $P$ we had before: 1.5, 0.5 and 1. It levels off because the system settles. For an unstable system the totals would grow for ever.

Why does this sum solve the equation? Call the thing we add up $G = e^{A^Tt}Qe^{At}$. Its rate of change is $\dot{G} = A^TG + GA$.

$$\begin{aligned}
A^TP + PA &= \int_0^\infty (A^TG + GA)\,dt &&\text{put } P = \textstyle\int G\,dt \text{ in} \\
A^TP + PA &= \int_0^\infty \dot{G}\,dt &&\text{since } \dot{G} = A^TG + GA \\
A^TP + PA &= G(\infty) - G(0) &&\text{adding up changes gives end} - \text{start} \\
A^TP + PA &= 0 - G(0) &&\text{the system settles, so } G(\infty) = 0 \\
A^TP + PA &= -Q &&\text{at } t = 0,\ e^{0} = I, \text{ so } G(0) = Q
\end{aligned}$$

## Solving one by hand
<!-- bite: 83ce07dd-4c69-4d95-9f04-6be6d3596e52 -->

**The formula.** $PA + A^TP = -Q$

**What we know:** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$ and $Q = I = \begin{bmatrix}1 & 0 \\ 0 & 1\end{bmatrix}$. **What we want:** $P = \begin{bmatrix}p_1 & p_2 \\ p_2 & p_3\end{bmatrix} = \ ?$

**Step 1: find $PA$.** Row times column, one corner at a time:

$$\begin{aligned}
\text{top left} &= p_1(0) + p_2(-2) = -2p_2 \\
\text{top right} &= p_1(1) + p_2(-3) = p_1 - 3p_2 \\
\text{bottom left} &= p_2(0) + p_3(-2) = -2p_3 \\
\text{bottom right} &= p_2(1) + p_3(-3) = p_2 - 3p_3
\end{aligned}$$

**Step 2: find $A^TP$.** It is the transpose of $PA$, so turn the rows into columns:

$$PA = \begin{bmatrix}-2p_2 & p_1 - 3p_2 \\ -2p_3 & p_2 - 3p_3\end{bmatrix}, \qquad A^TP = \begin{bmatrix}-2p_2 & -2p_3 \\ p_1 - 3p_2 & p_2 - 3p_3\end{bmatrix}$$

**Step 3: add them, and set the sum equal to $-Q$.**

$$\begin{bmatrix}-4p_2 & p_1 - 3p_2 - 2p_3 \\ p_1 - 3p_2 - 2p_3 & 2p_2 - 6p_3\end{bmatrix} = \begin{bmatrix}-1 & 0 \\ 0 & -1\end{bmatrix}$$

Two corners are the same, so there are three equations for three unknowns.

**Step 4: the top-left corner gives $p_2$.**

$$\begin{aligned}
-4p_2 &= -1 &&\text{the top-left corner} \\
p_2 &= 0.25 &&\text{divide both sides by } -4
\end{aligned}$$

**Step 5: the bottom-right corner gives $p_3$.**

$$\begin{aligned}
2p_2 - 6p_3 &= -1 &&\text{the bottom-right corner} \\
2(0.25) - 6p_3 &= -1 &&\text{put } p_2 \text{ in} \\
0.5 - 6p_3 &= -1 &&\text{multiply} \\
-6p_3 &= -1.5 &&\text{subtract 0.5 from both sides} \\
p_3 &= 0.25 &&\text{divide both sides by } -6
\end{aligned}$$

**Step 6: the top-right corner gives $p_1$.**

$$\begin{aligned}
p_1 - 3p_2 - 2p_3 &= 0 &&\text{the top-right corner} \\
p_1 - 3(0.25) - 2p_3 &= 0 &&\text{put } p_2 \text{ in} \\
p_1 - 3(0.25) - 2(0.25) &= 0 &&\text{put } p_3 \text{ in} \\
p_1 - 0.75 - 2(0.25) &= 0 &&\text{multiply the first pair} \\
p_1 - 0.75 - 0.5 &= 0 &&\text{multiply the second pair} \\
p_1 - 1.25 &= 0 &&\text{collect the numbers} \\
p_1 &= 1.25 &&\text{add 1.25 to both sides}
\end{aligned}$$

$$P = \begin{bmatrix}\mathbf{1.25} & \mathbf{0.25} \\ \mathbf{0.25} & \mathbf{0.25}\end{bmatrix}$$

**Step 7: is $P$ positive definite?** The top-left number is $1.25$, which is positive. Now the determinant:

$$\begin{aligned}
\det P &= p_1p_3 - p_2^2 &&\text{the formula} \\
\det P &= (1.25)(0.25) - (0.25)^2 &&\text{put the values in} \\
\det P &= 0.3125 - (0.25)^2 &&\text{multiply} \\
\det P &= 0.3125 - 0.0625 &&\text{square} \\
\det P &= 0.25 &&\text{subtract}
\end{aligned}$$

Both are positive, so the system is **asymptotically stable**. The eigenvalues of $A$ are $-1$ and $-2$, so they agree, but we never needed them.

## Seeing the solution checked
<!-- bite: 7582ab81-5e70-4a2a-b10e-199f8f32a4e5 -->

Did we get $P$ right? Our energy is $V = 1.25x_1^2 + 0.5x_1x_2 + 0.25x_2^2$. Start at $(1, 1)$, where $V = 1.25 + 0.5 + 0.25 = 2$, and let the system run.

![The purple curve is the energy V, starting at 2 and falling to 0. The orange dots are its slope, measured from the curve. They sit exactly on the grey line, minus (x1 squared + x2 squared).](images/sweep-lyap-hand-check.svg)

The equation promised that $\dot{V} = -(x_1^2 + x_2^2)$. At the start that is $-(1 + 1) = -2$, and the first dot is at $-2$. Every other dot sits on the line too, so our $P$ is right.

## The discrete version
<!-- bite: fafb202e-c914-408c-8d3c-f709aa545c59 -->

A computer moves in steps: $x(k+1) = Ax(k)$. There is no $\dot{V}$ now. Instead we ask how much the energy changes in one step, $\Delta V$ (read "delta V").

$$\begin{aligned}
\Delta V &= x(k+1)^TPx(k+1) - x(k)^TPx(k) &&\text{new energy minus old energy} \\
\Delta V &= (Ax)^TP(Ax) - x^TPx &&\text{put } x(k+1) = Ax \text{ in} \\
\Delta V &= x^TA^TPAx - x^TPx &&\text{since } (Ax)^T = x^TA^T \\
\Delta V &= x^T(A^TPA - P)x &&\text{take out } x^T \text{ and } x
\end{aligned}$$

We want $\Delta V = -x^TQx$, and that gives the **discrete Lyapunov equation**:

$$A^TPA - P = -Q$$

It has a positive definite solution exactly when every eigenvalue of $A$ has a size less than 1. [[control-theory/74-optimal-control-5|Lesson 74]] uses the same equation to find the cost of a controller.

## Seeing ΔV = -Q
<!-- bite: b67b8721-ffae-40c2-8b01-dc5b17b9d105 -->

Take $x(k+1) = 0.5x(k)$ with $Q = 1$. **What we want:** $P = \ ?$ With one state, $A^TPA$ is just $a^2P$.

$$\begin{aligned}
a^2P - P &= -Q &&\text{the formula} \\
(0.5)^2P - P &= -1 &&\text{put the values in} \\
0.25P - P &= -1 &&\text{square} \\
-0.75P &= -1 &&\text{subtract} \\
P &= \mathbf{1.333} &&\text{divide both sides by } -0.75
\end{aligned}$$

That is $\frac{4}{3}$. It is positive, so the system is stable. Now watch its energy:

![The energy V at each step, for x halving every time. It goes 1.333, 0.333, 0.083 and on towards 0. The red marks show the drops: 1, then 0.25, then 0.0625.](images/sweep-dt-lyap-scalar.svg)

From $x = 1$, the energy $V = \frac{4}{3}x^2$ goes 1.333, 0.333, 0.083. The drops are 1, then 0.25, then 0.0625. Each one is exactly $x(k)^2$. That is the $-Q$ in the equation, doing its job.

## The indirect method
<!-- bite: a3bfad30-c2f1-4621-b856-9351b8769453 -->

> **Lyapunov's indirect method: if the linearisation of a nonlinear system at an equilibrium is asymptotically stable, then that equilibrium of the nonlinear system is asymptotically stable.**

In simple words: zoom in on the resting point, study the straight-line system you see, and its good news is true for the real one too, close to that point.

[[control-theory/91-phase-plane-5|Lesson 91]] used this without proving it. To prove it, split the real system in two:

$$\dot{x} = Ax + h(x)$$

$A$ is the Jacobian. $h(x)$ is the **leftover**, the part linearising throws away, with terms like $x_1^2$ and $x_1x_2$.

Write $\|x\|$ for the distance from the origin. At $x_1 = 0.1$, the leftover $x_1^2$ is $0.01$, one tenth of $x_1$. At $x_1 = 0.01$, it is $0.0001$, one hundredth. So $\frac{\|h(x)\|}{\|x\|}$ goes to 0 as you get closer.

## The indirect method: why it works
<!-- bite: 4064aa06-56a6-48ae-b669-4489cc941baa -->
Since $A$ is stable, we can solve $PA + A^TP = -I$. Use that bowl, $V = x^TPx$, on the real system.

$$\begin{aligned}
\dot{V} &= \dot{x}^TPx + x^TP\dot{x} &&\text{the product rule} \\
\dot{V} &= (Ax + h)^TPx + x^TP(Ax + h) &&\text{put } \dot{x} = Ax + h \text{ in} \\
\dot{V} &= x^TA^TPx + h^TPx + x^TP(Ax + h) &&\text{open the first bracket} \\
\dot{V} &= x^TA^TPx + h^TPx + x^TPAx + x^TPh &&\text{open the second bracket} \\
\dot{V} &= x^TA^TPx + x^TPAx + 2x^TPh &&h^TPx \text{ and } x^TPh \text{ are the same number} \\
\dot{V} &= x^T(A^TP + PA)x + 2x^TPh &&\text{take out } x^T \text{ and } x \\
\dot{V} &= -x^Tx + 2x^TPh &&\text{since } A^TP + PA = -I \\
\dot{V} &= -\|x\|^2 + 2x^TPh &&x^Tx \text{ is the distance squared} \\
\dot{V} &\le -\|x\|^2 + 2\|P\|\,\|h\|\,\|x\| &&\text{the most the last part can be}
\end{aligned}$$

$\|P\|$ is the most that $P$ can stretch an arrow, which is its largest eigenvalue.

The first part pulls the energy down. The second part could push it up. When does the first part win?

$$\begin{aligned}
2\|P\|\,\|h\|\,\|x\| &< \|x\|^2 &&\text{the push is smaller than the pull} \\
2\|P\|\,\|h\| &< \|x\| &&\text{divide both sides by } \|x\| \\
2\|P\|\,\frac{\|h\|}{\|x\|} &< 1 &&\text{divide both sides by } \|x\| \text{ again} \\
\frac{\|h\|}{\|x\|} &< \frac{1}{2\|P\|} &&\text{divide both sides by } 2\|P\|
\end{aligned}$$

The left side goes to 0 near the origin, so close enough in, this is always true. Then $\dot{V} < 0$, and the origin is asymptotically stable.

![Two curves against the distance r from the origin. Blue, r squared, is the part that pulls the energy down. Red, 2.618 r cubed, is the most the leftover can push it up. Below r = 0.38 blue is higher, so the energy must fall.](images/ssg531-leftover-shrinks.svg)

This picture is for the example in the next part.

## Seeing the guaranteed region
<!-- bite: 5177d4f5-1909-4dfa-a249-8801bec1c318 -->

How close is "close enough"? Take the $A$ and $P$ we solved by hand, with the leftover $h = (0, x_1^2)$.

**The formula.** $\frac{\|h\|}{\|x\|} < \frac{1}{2\|P\|}$. **What we want:** $\|P\| = \ ?$, the largest eigenvalue of $P$. From $P$, $a + d = 1.25 + 0.25 = 1.5$ and $ad - bc = 0.25$.

$$\begin{aligned}
\lambda &= \frac{1.5 + \sqrt{1.5^2 - 4(0.25)}}{2} &&\text{the quadratic formula, larger answer} \\
\lambda &= \frac{1.5 + \sqrt{2.25 - 4(0.25)}}{2} &&\text{square} \\
\lambda &= \frac{1.5 + \sqrt{2.25 - 1}}{2} &&\text{multiply} \\
\lambda &= \frac{1.5 + \sqrt{1.25}}{2} &&\text{subtract} \\
\lambda &= \frac{1.5 + 1.118}{2} &&\text{take the square root} \\
\lambda &= \frac{2.618}{2} &&\text{add} \\
\lambda &= 1.309 &&\text{divide}
\end{aligned}$$

So the limit is $\frac{1}{2(1.309)} = \frac{1}{2.618} = \mathbf{0.38}$. Here $\frac{\|h\|}{\|x\|}$ is never more than $|x_1|$, so inside a circle of radius 0.38 the proof holds.

![The green disc of radius 0.38 is where the proof guarantees that the energy falls. Real paths from its edge all settle at the origin. The blue area, where the energy really falls, is much bigger.](images/sweep-indirect-disc.svg)

The blue area is much bigger than the disc. The proof is careful, not wrong. It promises a safe region, and it never says that is all of it.

## What the indirect method says, in full
<!-- bite: 5fbdb5e6-2b9d-470d-93d8-82134d6f52b5 -->

Find the eigenvalues of the Jacobian at the resting point, and look at their real parts:

1. **All negative**: the resting point is asymptotically stable, close to it (**locally**).
2. **At least one positive**: it is unstable.
3. **None positive, but at least one exactly 0**: **no conclusion**.

You may see these written as "in the open left half plane", "in the right half plane" and "on the imaginary axis". They mean the same three things. On a map of complex numbers, the real part says how far left or right you are.

Case 3 is the centre from [[control-theory/91-phase-plane-5|lesson 91]]. There, $\dot{r} = -\mu r^3$ could go either way, and the Jacobian couldn't tell. When this happens, use the **direct method**: find an energy for the real system yourself ([[control-theory/101-lyapunov-stability-3|lesson 101]]).

So this one method is the reason linearising works, in [[control-theory/10-modelling-8|lesson 10]] and in [[control-theory/91-phase-plane-5|lesson 91]]. It also tells you when to stop trusting it.

## Gradient systems and gradient descent
<!-- bite: 4b5afdf5-d4ee-4c9b-8d4f-b75963f6a1a3 -->

Some systems come with their own bowl. Pour water on a hill, and it runs straight downhill.

> **A gradient system is a system of the form $\dot{x} = -\nabla P(x)$, where $P$ is a function called the potential.**

Here $P$ is a height, not the matrix from before. $\nabla P$ (read "grad P") is the **gradient**: the arrow of slopes, and it points straight uphill. The minus sign turns it downhill.

![Paths on the valley P = x1 squared + 2 x2 squared. Blue ellipses join points of equal height. Every purple path runs straight downhill to the lowest point.](images/ssg531-downhill.svg)

Say $x^*$ is a lowest point of the valley, and no other point near it is flat. Use the height above it as the energy: $V = P(x) - P(x^*)$.

$$\begin{aligned}
\dot{V} &= \frac{\partial P}{\partial x_1}\dot{x}_1 + \frac{\partial P}{\partial x_2}\dot{x}_2 &&\text{the chain rule} \\
\dot{V} &= \frac{\partial P}{\partial x_1}\left(-\frac{\partial P}{\partial x_1}\right) + \frac{\partial P}{\partial x_2}\left(-\frac{\partial P}{\partial x_2}\right) &&\text{put } \dot{x} = -\nabla P \text{ in} \\
\dot{V} &= -\left(\frac{\partial P}{\partial x_1}\right)^2 - \left(\frac{\partial P}{\partial x_2}\right)^2 &&\text{multiply} \\
\dot{V} &= -\|\nabla P\|^2 &&\text{the length of the gradient, squared}
\end{aligned}$$

That is negative wherever the ground isn't flat. So $x^*$ is **asymptotically stable**.

[[control-theory/107-gradient-system-decomposition|Lesson 107]] finds a gradient system hiding inside systems that also turn.

## Seeing the step-size limit
<!-- bite: b39fc8c2-d6f7-467a-bbb1-36a3671a230d -->

A computer can't flow downhill; it takes steps. That is **gradient descent**, and it is how most [[machine-learning/index|machine learning]] models learn: $x(k+1) = x(k) - \alpha\nabla f(x(k))$, where $\alpha$ (read "alpha") is the step size.

Take $f = \frac{1}{2}(x_1^2 + 10x_2^2)$. Its slope in the $x_2$ direction is $10x_2$, so each step does this:

$$\begin{aligned}
x_2(k+1) &= x_2 - \alpha(10x_2) &&\text{put the slope in} \\
x_2(k+1) &= (1 - 10\alpha)x_2 &&\text{take out } x_2
\end{aligned}$$

It shrinks only if $1 - 10\alpha$ is between $-1$ and $1$. Any $\alpha > 0$ keeps it below 1. The other side gives the limit:

$$\begin{aligned}
1 - 10\alpha &> -1 &&\text{stay above } -1 \\
-10\alpha &> -2 &&\text{subtract 1 from both sides} \\
\alpha &< 0.2 &&\text{divide by } -10, \text{ which flips the sign}
\end{aligned}$$

![Gradient descent from (2, 1) with three step sizes. Green, 0.05, creeps straight in. Orange, 0.18, zig-zags but gets there. Red, 0.21, overshoots further each time and never arrives.](images/sweep-gd-steps.svg)

The three steps multiply $x_2$ by $0.5$, $-0.8$ and $-1.1$. Only the last one has a size above 1, so it runs away.

In general, for $f = \frac{1}{2}x^TQx$, the rule is $0 < \alpha < \frac{2}{\lambda_{max}}$, where $\lambda_{max}$ is the largest eigenvalue of $Q$. Here it is 10, the steepest direction.

## Check your understanding
<!-- bite: c1d61ed9-2f52-48e4-b802-e68acd79b296 -->

Try each one before you open the answer.

1. <!-- q: exact id="9c4f1a62" answer="0.16667" accept="1/6" sigfigs="3" -->
   For the scalar system $\dot{x} = -3x$, solve the Lyapunov equation $2aP = -1$ (with $a = -3$, $Q = 1$). What is $P$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   2aP &= -1 &&\text{the formula} \\
   2(-3)P &= -1 &&\text{put } a \text{ in} \\
   -6P &= -1 &&\text{multiply} \\
   P &= \tfrac{1}{6} &&\text{divide both sides by } -6
   \end{aligned}$$

   That is about 0.167. It is positive, so the system is stable.

   </details>

2. <!-- q: exact id="e2a85b03" answer="1.3333" accept="4/3" sigfigs="3" -->
   For the discrete scalar system $x(k+1) = 0.5x(k)$, solve $a^2P - P = -1$. What is $P$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   a^2P - P &= -1 &&\text{the formula} \\
   (0.5)^2P - P &= -1 &&\text{put } a \text{ in} \\
   0.25P - P &= -1 &&\text{square} \\
   -0.75P &= -1 &&\text{subtract} \\
   P &= \tfrac{4}{3} &&\text{divide both sides by } -0.75
   \end{aligned}$$

   That is about 1.33.

   </details>

3. <!-- q: mcq id="6b0d3e98" -->
   A nonlinear system's Jacobian at an equilibrium has eigenvalues $-2$ and $0$. What does the indirect method conclude?

   - [ ] Asymptotically stable
   - [ ] Unstable
   - [x] Nothing: an eigenvalue is on the imaginary axis
   - [ ] Marginally stable

   <details><summary>Answer</summary>

   No eigenvalue is positive, but one has a real part of exactly 0. That is case 3: no conclusion. The leftover terms decide, so use the direct method.

   </details>

4. <!-- q: exact id="3f7c9a20" answer="0.5" accept="1/2" -->
   Gradient descent on $f = \tfrac12x^TQx$ with $Q$ having eigenvalues 1 and 4. What is the largest step size $\alpha$ for which it converges (the bound $2/\lambda_{max}$)?

   <details><summary>Answer</summary>

   The largest eigenvalue is 4, so the limit is $\frac{2}{\lambda_{max}} = \frac{2}{4} = 0.5$. Any step size between 0 and 0.5 converges.

   </details>

5. <!-- q: open id="a81e6c47" -->
   Explain in your own words why a stable linearisation guarantees local stability of the nonlinear system.

   <details><summary>Answer</summary>

   Model answer: Because the linearisation is stable, the Lyapunov equation gives a bowl $V = x^TPx$ whose rate of change along the linear system is $-\|x\|^2$. The leftover terms of the nonlinear system add something to $\dot{V}$, but it shrinks faster than $\|x\|^2$ near the origin. So close enough in, $-\|x\|^2$ wins, $\dot{V}$ stays negative, and the state must settle at the equilibrium.

   </details>

## Before moving on
<!-- bite: d2c3d305-42c2-439b-ba82-3964b5ed8e9b -->

Choose $Q = I$, multiply out $PA + A^TP$, solve the three small equations, then check that $p_1$ and the determinant are positive.

**Done when** you can do that for a 2×2 system without looking, and explain why the leftover loses near the origin.

**Next:** [[control-theory/106-lyapunov-stability-8|106 — Lyapunov Stability 8: The Lyapunov Equation, Worked]], where you solve a new one by hand and put numbers on the safe region again.

## Related
<!-- bite: ae0f13ed-b879-4753-a39f-1e53e9dc7362 -->

- Previous: [[control-theory/103-lyapunov-stability-5|103 — Lyapunov Stability 5: Global Stability, LaSalle and Discrete Time]], where the energy has to be found by hand.
- [[control-theory/74-optimal-control-5|74 — Optimal Control 5: The Discrete Riccati Equation]], where the discrete equation finds the cost of a controller.
- [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]], where resting points are named from their linearisation.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: f50c6f3c-aa9a-4b22-9407-a030cb77f3bf -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** finding an energy function for a linear system, and why linearisation works.

**Where it sits:** lesson 105 of 122, part 7 of 8 on Lyapunov stability. More worked examples are in part 8.

**Source:** Dahleh, Dahleh and Verghese, *Lectures on Dynamic Systems and Control*, chapter 13 (exercises 13.3, 13.4, 13.6, 13.7 and 13.8), MIT OpenCourseWare 6.241J. Pictures and numbers are checked in `scripts/diagrams/control_sweep.py` and `control_ssg531.py`.
