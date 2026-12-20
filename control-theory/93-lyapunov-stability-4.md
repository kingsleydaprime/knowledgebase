---
id: 337ed242-6f2b-4ae2-b355-481ba4e11818
---

# Lyapunov Stability 4: The Lyapunov Equation and the Indirect Method

Finding $V$ by trial was the hard part of lessons 91–92. For linear systems a machine builds it from one matrix equation — and that machine proves why linearisation works.

## Before you start
<!-- bite: 6f4b8320-42ee-4148-98ac-135fcf65a6c7 -->

You should have read [[control-theory/92-lyapunov-stability-3|92 — Lyapunov Stability 3: Global Stability, LaSalle and Discrete Time]], and know what a symmetric positive definite matrix is ([[mathematics/04-linear-algebra/index|linear algebra]]).

After this lesson you will be able to:

1. write and solve the Lyapunov equation $PA + A^TP = -Q$ for a 2×2 system;
2. use it to test a linear system's stability without finding its eigenvalues;
3. state Lyapunov's indirect method and explain why it works;
4. apply the direct method to gradient systems and to gradient descent.

## What the Lyapunov equation is
<!-- bite: 8f9498d1-4654-4e5f-a253-a8cbaee477cf -->

Finding $V$ was the hard part of lessons 91 and 92. For a **linear** system $\dot{x} = Ax$ it isn't hard at all. Try a quadratic, $V(x) = x^TPx$ with $P$ symmetric. Then

$$\dot{V} = \dot{x}^TPx + x^TP\dot{x} = x^T(A^TP + PA)x$$

So if we can find a positive definite $P$ with

$$PA + A^TP = -Q$$

for some positive definite $Q$ (often $Q = I$), then $V$ is positive definite, radially unbounded, and $\dot{V} = -x^TQx$ is negative definite. The system is globally asymptotically stable. This is the **continuous Lyapunov equation**, and it's linear in the entries of $P$.

## Seeing a quadratic V
<!-- bite: 74f43296-209f-4275-8e31-824546a222e9 -->

![For A = [0 1; -1 -1], solving PA + A-transposed P = -I gives P = [1.5 0.5; 0.5 1]. Its level curves are ellipses, and the trajectory from (2, 0) crosses every one inwards, because V dot = -x-transposed x is negative everywhere except the origin](images/sweep-lyap-bowl.svg)

A quadratic $V$ for $A = \begin{bmatrix}0 & 1 \\ -1 & -1\end{bmatrix}$. Solving $PA + A^TP = -I$ gives $P = \begin{bmatrix}1.5 & 0.5 \\ 0.5 & 1\end{bmatrix}$. The level curves of $V = x^TPx$ are tilted ellipses (blue), nested around the origin.

The trajectory from $(2, 0)$ crosses every ellipse inwards. That's $\dot{V} = -x^Tx$ at work: negative at every point except the origin, so $V$ can only fall.

## Think of it like this
<!-- bite: 66d7527c-b01e-4341-86af-aa10ee585001 -->

Lessons 91 and 92 were like searching for a bowl that fits a ball's motion by trial and error. For linear systems there's a machine that *makes* the bowl for you: you feed in the system and the rate you want the energy to drain, and it returns the bowl's exact shape, or tells you no bowl exists.

**Where the analogy stops working.** The machine only works for linear systems. For nonlinear ones you can still use the bowl it makes, but only close to the equilibrium, which is the indirect method.

## Terms used in the Lyapunov equation
<!-- bite: e102fad7-9b14-4739-af8d-d138489ee0c8 -->

1. **Continuous Lyapunov equation**: This is also known as **Lyapunov's equation** in its continuous form. It is $PA + A^TP = -Q$, linear in the entries of the unknown symmetric matrix $P$.
2. **Weighting matrix $Q$**: This is the symmetric positive definite matrix you choose on the right-hand side (often $Q = I$). It fixes how fast the energy $V = x^TPx$ must drain at each state: $\dot{V} = -x^TQx$.
3. **Discrete Lyapunov equation**: This is the one-step version $A^TPA - P = -Q$ for $x(k+1) = Ax(k)$, where the energy drop is measured per step: $\Delta V = -x^TQx$.
4. **Indirect method**: This is also known as **Lyapunov's indirect method**. It transfers the linear system's $V$ to a nonlinear system near an equilibrium, where the higher-order terms are too small to spoil $\dot{V} < 0$.

## The theorem, both ways
<!-- bite: 86f3b9c4-01c7-402e-82a3-4fa645f18b1b -->

The MIT notes (exercise 13.6) prove both directions:

1. **If** $PA + A^TP = -Q$ has a symmetric positive definite solution $P$ (with $Q$ positive definite), then $\dot{x} = Ax$ is asymptotically stable: every eigenvalue of $A$ is in the open left half plane.
2. **Conversely**, if the system is asymptotically stable, then

$$P = \int_0^\infty e^{A^Tt}Qe^{At}\,dt$$

exists (the integrand decays exponentially), is symmetric and positive definite, and is the **unique** solution.

So a linear system is asymptotically stable **exactly when** the Lyapunov equation has a positive definite solution. That decides stability by solving a linear system of equations, with no eigenvalues needed.

## Seeing P built up
<!-- bite: bb40d28b-9482-41e2-ae7d-38abd4eb5c2c -->

![P as the running integral of e to the A-transposed t times e to the At for A = [0 1; -1 -1], Q = I. Each entry rises and levels off as e^(At) dies away: p11 at 1.5, p12 at 0.5, p22 at 1.0](images/sweep-lyap-integral.svg)

The converse for the same $A$. Instead of solving the equation, add up $e^{A^Tt}Qe^{At}$ over time and watch the running total. Each entry rises and then levels off, because $e^{At}$ dies away: $p_{11}$ at 1.5, $p_{12}$ at 0.5, $p_{22}$ at 1.0.

Those are the entries of the $P$ found by solving $PA + A^TP = -I$. The integral exists only because the system is stable. For an unstable $A$ the running totals would grow without limit.

## Solving one by hand
<!-- bite: 83ce07dd-4c69-4d95-9f04-6be6d3596e52 -->

Take $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$ (eigenvalues $-1$ and $-2$) and $Q = I$. Write $P = \begin{bmatrix}p_1 & p_2 \\ p_2 & p_3\end{bmatrix}$ and multiply out $A^TP + PA$:

$$A^TP + PA = \begin{bmatrix}-4p_2 & p_1 - 3p_2 - 2p_3 \\ p_1 - 3p_2 - 2p_3 & 2p_2 - 6p_3\end{bmatrix} = \begin{bmatrix}-1 & 0 \\ 0 & -1\end{bmatrix}$$

Three equations, three unknowns. Predict, then solve:

1. $-4p_2 = -1$, so $p_2 = 0.25$.
2. $2(0.25) - 6p_3 = -1$, so $p_3 = 0.25$.
3. $p_1 = 3(0.25) + 2(0.25) = 1.25$.

$$P = \begin{bmatrix}1.25 & 0.25 \\ 0.25 & 0.25\end{bmatrix}$$

Positive definite? $p_1 = 1.25 > 0$ and $\det P = 0.3125 - 0.0625 = 0.25 > 0$. Yes: the system is asymptotically stable, as its eigenvalues said.

## Seeing the solution checked
<!-- bite: 7582ab81-5e70-4a2a-b10e-199f8f32a4e5 -->

![With P = [1.25 0.25; 0.25 0.25] and A = [0 1; -2 -3], from (1, 1) where V = 2: V along the motion falls to 0, and its measured slope, dots, matches -x-transposed x, line](images/sweep-lyap-hand-check.svg)

A check on the answer. Start at $(1, 1)$, where $V = x^TPx = 1.25 + 0.5 + 0.25 = 2$, and run the system. The purple curve is $V$ along the motion, falling to 0. The dots are its slope, measured from the curve. The grey line is $-x^Tx$ at each state.

They match all the way. $\dot{V} = -x^Tx$ is exactly what $PA + A^TP = -I$ promised, so the hand solution is right.

## The discrete version
<!-- bite: fafb202e-c914-408c-8d3c-f709aa545c59 -->

For $x(k+1) = Ax(k)$ and $V = x^TPx$, the one-step change is $\Delta V = x^T(A^TPA - P)x$. So the **discrete Lyapunov equation** is

$$A^TPA - P = -Q$$

and a positive definite solution exists exactly when every eigenvalue of $A$ has size less than 1 (MIT exercise 13.8). It's the same equation lesson 73 used to price a fixed feedback gain, and the one in Lewis problem 2.2-2.

For a scalar $x(k+1) = 0.5x(k)$ with $Q = 1$: $0.25P - P = -1$, so $P = 4/3 > 0$: stable.

## Seeing ΔV = -Q
<!-- bite: b67b8721-ffae-40c2-8b01-dc5b17b9d105 -->

![x(k+1) = 0.5 x(k) with Q = 1 and P = 4/3, where from x = 1 the energy V = (4/3)x² goes 1.333, 0.333, 0.083 and each step drops V by exactly x(k)² (1, then 0.25, then 0.0625).](images/sweep-dt-lyap-scalar.svg)

The scalar example step by step. From $x = 1$, $V = \tfrac43x^2$ goes 1.333, 0.333, 0.083, and so on. The red brackets are the drops: 1, then 0.25, then 0.0625. Each is exactly $x(k)^2$, the $-Q$ term, just as the equation says.

## The indirect method
<!-- bite: a3bfad30-c2f1-4621-b856-9351b8769453 -->

Now the big payoff. **Lyapunov's indirect method**: if the linearisation of a nonlinear system at an equilibrium is asymptotically stable, then the equilibrium of the **nonlinear** system is asymptotically stable too.

Here's why (MIT exercise 13.7). Write the system as

$$\dot{x} = Ax + h(x), \qquad \frac{\|h(x)\|}{\|x\|} \to 0 \text{ as } \|x\| \to 0$$

where $A$ is the Jacobian and $h$ holds the higher-order terms. Since $A$ is stable, solve $PA + A^TP = -I$ and use $V = x^TPx$:

$$\dot{V} = -x^Tx + 2x^TPh(x) \le -\|x\|^2 + 2\|P\|\,\|h(x)\|\,\|x\|$$

That's negative whenever $\|h(x)\|/\|x\| < 1/(2\|P\|)$, and near enough to the origin the higher-order terms are that small. So $\dot{V} < 0$ in a small neighbourhood: asymptotically stable.

For the matrix above, $\|P\| = 1.309$ (its largest eigenvalue), so any nonlinear terms smaller than $0.38\|x\|$ can't spoil stability.

## Seeing the guaranteed region
<!-- bite: 5177d4f5-1909-4dfa-a249-8801bec1c318 -->

![The indirect method on x dot = Ax + h(x), A = [0 1; -2 -3], h = [0, x1²]. Shaded: where V dot < 0 for V = x-transposed P x. Green disc, radius 0.38: where the proof guarantees it. Trajectories from the disc's edge all settle at the origin](images/sweep-indirect-disc.svg)

The proof on a real nonlinear system, $\dot{x} = Ax + h(x)$ with the matrix above and $h = [0,\ x_1^2]^T$. Here $\|h\|/\|x\| \le |x_1|$, so inside a disc of radius $0.38$ the nonlinear term is smaller than the proof needs. The green disc is that guaranteed region, and every trajectory started on its edge settles at the origin.

The blue shading is where $\dot{V} < 0$ really holds. It is much bigger than the disc. The proof is cautious, not wrong: it guarantees a region, and doesn't claim that's all of it.

## What the indirect method says, in full
<!-- bite: 5fbdb5e6-2b9d-470d-93d8-82134d6f52b5 -->

1. **All eigenvalues of the Jacobian in the open left half plane**: locally asymptotically stable.
2. **Any eigenvalue in the open right half plane**: unstable.
3. **Eigenvalues on the imaginary axis, none on the right**: **no conclusion**. This is lesson 86's centre: $\dot{r} = -\mu r^3$ could go either way. Use the direct method instead.

So the indirect method justifies everything we did with linearisation in lessons 10 and 58, and also marks its limit.

## Gradient systems and gradient descent
<!-- bite: 4b5afdf5-d4ee-4c9b-8d4f-b75963f6a1a3 -->

One last family, which links control to machine learning. A **gradient system** moves straight downhill on a potential $P(x)$:

$$\dot{x} = -\nabla P(x)$$

If $x^*$ is an isolated local minimum of $P$, take $V(x) = P(x) - P(x^*)$, which is lpd around $x^*$. Then $\dot{V} = \nabla P \cdot \dot{x} = -\|\nabla P(x)\|^2 \le 0$, and it's zero only where the gradient vanishes, which near an isolated minimum is only at $x^*$. So $x^*$ is **asymptotically stable** (MIT exercise 13.3).

That's why continuous **gradient descent** converges to a local minimum from nearby. The discrete version, $x(k+1) = x(k) - \alpha\nabla f(x(k))$, needs a step size $\alpha$ that's not too big. For $f = \tfrac12x^TQx$, the step is $x(k+1) = (I - \alpha Q)x(k)$, which converges exactly when $0 < \alpha < 2/\lambda_{max}(Q)$ (MIT exercise 13.4). → [[machine-learning/index|Machine learning]]

## Seeing the step-size limit
<!-- bite: b39fc8c2-d6f7-467a-bbb1-36a3671a230d -->

![Gradient descent on f = (x1² + 10 x2²)/2 with largest curvature 10, so steps converge only for alpha < 0.2, shown from (2, 1) with alpha = 0.05 creeping in, alpha = 0.18 zig-zagging but converging, and alpha = 0.21 overshooting further each time and diverging.](images/sweep-gd-steps.svg)

Gradient descent on $f = \tfrac12(x_1^2 + 10x_2^2)$, from $(2, 1)$. The largest curvature is 10, so the limit is $\alpha < 2/10 = 0.2$. In the steep $x_2$ direction, each step multiplies $x_2$ by $1 - 10\alpha$.

With $\alpha = 0.05$ that factor is 0.5, and the path creeps steadily in (green). With $\alpha = 0.18$ it's $-0.8$: the path zig-zags across the valley, but each zig is smaller (orange). With $\alpha = 0.21$ it's $-1.1$: each zig is bigger, and it diverges (red). This is the discrete Lyapunov condition $|\lambda| < 1$, seen as a path.

## Worked example 1: solving a fresh 2x2 system by hand
<!-- bite: 80ce312f-80a3-4c7c-9413-324ab257ccac -->

**Formula.** $PA + A^TP = -Q$ with $P = \begin{bmatrix}p_1 & p_2 \\ p_2 & p_3\end{bmatrix}$ symmetric, $Q = I$; then check $P$ positive definite.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -3 & -4\end{bmatrix}$ (eigenvalues $-1, -3$).

**Want:** $P$, a positive-definiteness check, and $V$ at $(2, 0)$ $= ?$

## Worked example 1 continued: P from three small equations
<!-- bite: 444e30e7-32d2-4323-bffb-4a4fa3a3de99 -->

**Put in the values:** multiplying out, $A^TP + PA = \begin{bmatrix}-6p_2 & p_1 - 4p_2 - 3p_3 \\ p_1 - 4p_2 - 3p_3 & 2p_2 - 8p_3\end{bmatrix} = \begin{bmatrix}-1 & 0 \\ 0 & -1\end{bmatrix}$. So $-6p_2 = -1$ gives $p_2 = 1/6$; $2p_2 - 8p_3 = -1$ gives $p_3 = 1/6$; then $p_1 = 4p_2 + 3p_3 = 7/6$. Thus $P = \begin{bmatrix}7/6 & 1/6 \\ 1/6 & 1/6\end{bmatrix}$, with $p_1 > 0$ and $\det P = 7/36 - 1/36 = \mathbf{1/6} > 0$: positive definite, confirming stability. At $(2,0)$, $V = (7/6)(4) = \mathbf{4.67}$, and the simulated motion crosses the $V$ ellipses inwards.

![Level ellipses of V for the hand-solved P, with the trajectory from (2, 0) crossing them inwards as V falls from 4.67.](images/ct-w34-60-lyap-solve.svg)

## Worked example 2: both scalar equations
<!-- bite: c82e3a4c-615c-44d3-b2b2-8084a078aabf -->

**Formula.** Continuous scalar $\dot{x} = ax$: $2aP = -Q$. Discrete scalar $x(k+1) = ax(k)$: $(a^2 - 1)P = -Q$.

**Knowns:** continuous $a = -2$, $Q = 1$; discrete $a = 0.25$, $Q = 1$.

**Want:** both $P$ values $= ?$

## Worked example 2 continued: a quarter, and sixteen fifteenths
<!-- bite: fc1f390c-8e5b-4227-994b-a4c31e6443e6 -->

**Put in the values:** continuous, $-4P = -1$ so $P = \mathbf{1/4}$. Discrete, $(0.0625 - 1)P = -1$ so $P = 1/0.9375 = 16/15 = \mathbf{1.067}$. Both positive, matching $ |a| < 1 $ (discrete) and $a < 0$ (continuous). From $x = 1$ the discrete energy $V = (16/15)x^2$ steps $1.067, 0.0667, 0.00417, \ldots$ — each drop exactly $x(k)^2$, the $-Q$ term.

![Bars of the discrete scalar energy V equals P x squared with P equals 16/15 at steps 0 to 5 from x equals 1, dropping by x(k) squared each step.](images/ct-w34-60-scalar-p.svg)

## Worked example 3: the indirect bound with numbers
<!-- bite: 8a571629-9163-471c-92dd-d98f24baeaa6 -->

**Formula.** $\dot{V} = -\|x\|^2 + 2x^TPh(x)$ for $\dot{x} = Ax + h(x)$; negative while $\|h(x)\|/\|x\| < 1/(2\|P\|)$.

**Knowns:** $A = \mathrm{diag}(-1, -2)$ and $h = [0,\ 2x_1^2]^T$, $Q = I$. The Lyapunov equation gives $P = \mathrm{diag}(1/2, 1/4)$, so $\|P\| = 0.5$.

**Want:** $\dot{V}$ at $(1,1)$, $(2,2)$, $(3,3)$, and the guaranteed radius $= ?$

## Worked example 3 continued: negative at (1, 1), positive at (3, 3)
<!-- bite: cf09418b-2640-446b-a0da-e372a3f85ffd -->

**Put in the values:** $\dot{V} = -(x_1^2 + x_2^2) + x_1^2 x_2$. At $(1,1)$: $-2 + 1 = \mathbf{-1}$. At $(2,2)$: $-8 + 8 = \mathbf{0}$. At $(3,3)$: $-18 + 27 = \mathbf{+9}$ — the nonlinear term has won, out at radius $≈ 4.24$. The proof's guarantee: $\|h\|/\|x\| \le 2|x_1| \le 2\|x\|$, which is below $1/(2\|P\|) = 1$ when $\|x\| < \mathbf{0.5}$. So $\dot{V} < 0$ is _proved_ inside radius 0.5, _true_ on a far larger region (the picture's green), and false at $(3,3)$ — all three facts at once, which is exactly the indirect method's character.

![A grid coloured by the sign of V dot for the indirect example: green where V dot is negative, red at the upper corners, with the black guaranteed disc of radius 0.5 around the origin.](images/ct-w34-60-indirect.svg)

## Common pitfalls
<!-- bite: 1a4575de-58d3-44ea-ae6e-c0b546400176 -->

1. **Solving for a non-symmetric $P$.** Take $P$ symmetric; for a stable $A$ the solution is unique and symmetric.
2. **Checking only that $P$ exists.** It must be positive definite.
3. **Using the indirect method at a centre.** Eigenvalues on the axis give no conclusion.
4. **Mixing up the two equations.** Continuous: $PA + A^TP = -Q$. Discrete: $A^TPA - P = -Q$.

## Common pitfalls continued: using the machine
<!-- bite: f5251f49-b10d-4031-97ea-c5810a07f491 -->

5. **Choosing an indefinite or singular $Q$.** The theorem needs $Q$ positive definite; with $Q$ merely semidefinite the same algebra can "solve" for unstable systems into false certificates.
6. **Reading the guaranteed disc as the true basin.** Worked example 3's radius 0.5 is what the _proof_ reaches; $\dot{V}$ really stays negative much farther out. The disc is a floor on knowledge, not a fence around the truth.

## Limits: exact for linear, local for nonlinear
<!-- bite: c4dea6fb-11dc-49e6-a9e8-723161cf720f -->

- **The equation is a linear-systems tool.** For $\dot{x} = Ax$ the test is exact (both directions); for nonlinear systems the same $P$ certifies only a neighbourhood, via the indirect method's bound.
- **Centres stay undecided.** Eigenvalues on the imaginary axis give no indirect verdict, however clean the linear $P$ looks; higher-order terms decide (lesson 86).
- **Conditioning is a practical limit.** For large or stiff $A$, hand and even numerical solutions of $PA + A^TP = -Q$ can lose the positive-definiteness accuracy the verdict rests on; the 2x2 hand method of worked example 1 does not scale by hand.

## Check your understanding
<!-- bite: c1d61ed9-2f52-48e4-b802-e68acd79b296 -->

Try each one before you open the answer.

1. <!-- q: exact id="9c4f1a62" answer="0.16667" accept="1/6" sigfigs="3" -->
   For the scalar system $\dot{x} = -3x$, solve the Lyapunov equation $2aP = -1$ (with $a = -3$, $Q = 1$). What is $P$?

   <details><summary>Answer</summary>

   $-6P = -1$, so $P = 1/6 \approx 0.167$. Positive, so stable.

   </details>

2. <!-- q: exact id="e2a85b03" answer="1.3333" accept="4/3" sigfigs="3" -->
   For the discrete scalar system $x(k+1) = 0.5x(k)$, solve $a^2P - P = -1$. What is $P$?

   <details><summary>Answer</summary>

   $0.25P - P = -1$, so $P = 4/3 \approx 1.33$.

   </details>

3. <!-- q: mcq id="6b0d3e98" -->
   A nonlinear system's Jacobian at an equilibrium has eigenvalues $-2$ and $0$. What does the indirect method conclude?

   - [ ] Asymptotically stable
   - [ ] Unstable
   - [x] Nothing: an eigenvalue is on the imaginary axis
   - [ ] Marginally stable

   <details><summary>Answer</summary>

   An eigenvalue at 0 is on the imaginary axis, so the linearisation can't decide. The higher-order terms do; use the direct method.

   </details>

4. <!-- q: exact id="3f7c9a20" answer="0.5" accept="1/2" -->
   Gradient descent on $f = \tfrac12x^TQx$ with $Q$ having eigenvalues 1 and 4. What is the largest step size $\alpha$ for which it converges (the bound $2/\lambda_{max}$)?

   <details><summary>Answer</summary>

   $2/4 = 0.5$. Any $0 < \alpha < 0.5$ converges.

   </details>

5. <!-- q: open id="a81e6c47" -->
   Explain in your own words why a stable linearisation guarantees local stability of the nonlinear system.

   <details><summary>Answer</summary>

   Because the linearisation is stable, the Lyapunov equation gives a quadratic $V$ whose derivative along the linear system is $-\|x\|^2$. The nonlinear terms add something to $\dot{V}$ that shrinks faster than $\|x\|^2$ near the origin, so close enough in, the $-\|x\|^2$ term wins and $\dot{V}$ stays negative. That makes $V$ a Lyapunov function for the nonlinear system near the equilibrium.

   </details>

## Check your understanding: worked problems
<!-- bite: 460455de-deb2-430a-9501-1afdfdf5276f -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="53d7a9d2" answer="0.125" -->
   For $\dot{x} = -4x$ with $Q = 1$, solve $2aP = -1$ ($a = -4$). What is $P$?

   <details><summary>Answer</summary>

   $-8P = -1$, so $P = \mathbf{1/8} = 0.125$.

   </details>

2. <!-- q: exact id="126ec6f8" answer="1.0417" accept="25/24" sigfigs="3" -->
   For $x(k+1) = 0.2x(k)$ with $Q = 1$, solve $(a^2-1)P = -1$. What is $P$?

   <details><summary>Answer</summary>

   $(0.04 - 1)P = -1$, so $P = 1/0.96 = 25/24 \approx \mathbf{1.04}$.

   </details>

3. <!-- q: exact id="8c3e99f8" answer="0.4" -->
   Gradient descent on $f = \tfrac12 x^TQx$ with $Q$ eigenvalues 2 and 5: what is the largest convergent step bound $2/\lambda_{max}$?

   <details><summary>Answer</summary>

   $2/5 = \mathbf{0.4}$. Any $0 < \alpha < 0.4$ converges.

   </details>

4. <!-- q: mcq id="8291cd0f" -->
   A Jacobian has eigenvalues $-1$ and $\pm 2j$. The indirect method concludes:

   - [ ] Locally asymptotically stable
   - [ ] Unstable
   - [x] Nothing: eigenvalues on the imaginary axis
   - [ ] Marginally stable

   <details><summary>Answer</summary>

   Any axis eigenvalue blocks the indirect verdict; the higher-order terms decide via the direct method.

   </details>

## Before moving on
<!-- bite: d2c3d305-42c2-439b-ba82-3964b5ed8e9b -->

You can solve the Lyapunov equation, use it as a stability test, and explain the indirect method. That completes stability analysis. **Next:** [[control-theory/94-absolute-stability-1|94 — Absolute Stability 1: The Circle Criterion]], which drops the assumption that the nonlinearity is known and asks what sector bounds alone can guarantee.

## Related
<!-- bite: ae0f13ed-b879-4753-a39f-1e53e9dc7362 -->

- Previous: [[control-theory/92-lyapunov-stability-3|92 — Lyapunov Stability 3: Global Stability, LaSalle and Discrete Time]] — the direct method this machinery automates.
- [[control-theory/73-optimal-control-5|73 — Optimal Control 5: The Discrete Riccati Equation]]: the discrete Lyapunov equation pricing a gain.
- [[control-theory/86-phase-plane-3|86 — Phase Plane 3: Linearising Around an Equilibrium]]: classifying equilibria by linearisation.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: f50c6f3c-aa9a-4b22-9407-a030cb77f3bf -->

**Level:** Advanced. **Covers:** the continuous and discrete Lyapunov equations, solving one by hand, the stability test both ways, the indirect method and its proof, and gradient systems and gradient descent.

**Where it sits:** lesson 93 of 105, part 4 of 4 on lyapunov stability.

**Source:** the author's notes from Dahleh, Dahleh and Verghese, *Lectures on Dynamic Systems and Control*, chapter 13 (exercises 13.3, 13.4, 13.6, 13.7 and 13.8), MIT OpenCourseWare 6.241J. Numbers checked in `scripts/diagrams/control_theory.py`.
