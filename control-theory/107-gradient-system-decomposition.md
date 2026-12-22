---
id: 7ddca832-eb95-4c2d-9b65-9aaea5cd1c3b
---

---
---

# Gradient System Decomposition

**Gradient system decomposition is splitting a system's motion into a part that runs straight downhill on a potential $P$ and a remainder that is left over: $\dot{x} = -\nabla P(x) + r(x)$.**

## Before you start
<!-- bite: 0c99f630-909f-4822-867b-add148e29e3b -->

You should have read [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]] (gradient systems and the Lyapunov equation) and [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]].

After this lesson you will be able to:

1. test whether a system is a pure gradient system, and find its potential;
2. split a linear system into its downhill part and its turning part;
3. split a system with a limit cycle, and read the cycle off the potential;
4. say when the split proves stability and when it proves nothing.

## What gradient system decomposition is
<!-- bite: 071d2634-ccf7-43ae-8424-5754ddae2fad -->

[[control-theory/105-lyapunov-stability-7|Lesson 105]]'s gradient system, $\dot{x} = -\nabla P$, was the easy one: it always runs downhill, so $P$ is its Lyapunov function for free. But a pendulum swings and an oscillator goes round and round. Neither runs straight downhill. Is there still a hill hidden inside their motion?

Often there is. We pull the downhill part out and look at what remains:

$$\dot{x} = \underbrace{-\nabla P(x)}_{\text{downhill}} + \underbrace{r(x)}_{\text{the rest}}$$

The downhill part settles things. The rest usually turns them. Once the two are apart, you can see which one decides the stability.

## Think of it like this
<!-- bite: 196894b7-5478-47b5-aea4-3658a0e5664d -->

Pour water into a sink. It does two things at once: it falls towards the drain, and it swirls around. The falling is the gradient part. The swirling is the remainder. The swirl makes the path long and curly, but it doesn't lift the water back up, so the water still ends at the drain.

**Where the analogy stops working.** In a sink the swirl never pushes water uphill. In a general system the remainder can push uphill, and then the split alone proves nothing. Checking for that is most of the work.

## Terms used in gradient system decomposition
<!-- bite: 89ac62bf-4765-4df8-8acd-fd909242e458 -->

1. **Potential $P(x)$**: This is also known as the **potential function**. It is the height of the hill at each state, one number per point.
2. **Gradient part**: This is the piece $-\nabla P(x)$. It points in the direction where $P$ falls fastest.
3. **Remainder $r(x)$**: This is whatever is left, $r = \dot{x} + \nabla P$. In many systems it only turns the state.
4. **Symmetric part $S$**: For a matrix $A$, this is $S = \tfrac12(A + A^T)$. It gives the gradient part of a linear system.
5. **Skew-symmetric part $K$**: This is also known as the **antisymmetric part**. It is $K = \tfrac12(A - A^T)$, and it gives the turning part.

## What the split tells you about P
<!-- bite: 8578b16d-3bc7-494e-aeba-1d653da61758 -->

Follow $P$ along the motion. By the chain rule,

$$\dot{P} = \nabla P \cdot \dot{x} = -\|\nabla P\|^2 + \nabla P \cdot r$$

1. **If $\nabla P \cdot r = 0$ everywhere**, the remainder runs along the level curves of $P$ and never up or down. Then $\dot{P} = -\|\nabla P\|^2 \le 0$, and $P$ falls all the time, exactly as if the remainder weren't there.
2. **If $\nabla P \cdot r$ can be positive**, the remainder can push uphill, and you must check whether $\|\nabla P\|^2$ is big enough to win.

So the good split is the one whose remainder is at right angles to $\nabla P$.

## Testing for a pure gradient system
<!-- bite: 50f67954-1611-4977-8b10-33935e027e5c -->

Before splitting, ask whether there's any remainder at all. In two dimensions, $\dot{x}_1 = f_1$, $\dot{x}_2 = f_2$ is a pure gradient system on the whole plane exactly when

$$\frac{\partial f_1}{\partial x_2} = \frac{\partial f_2}{\partial x_1}$$

In words: the Jacobian is symmetric. That's because the Jacobian of $-\nabla P$ is minus the matrix of second derivatives of $P$, and the order of differentiating doesn't matter.

If it passes, find $P$ by integrating: $\partial P/\partial x_1 = -f_1$ and $\partial P/\partial x_2 = -f_2$.

## What a pure gradient system can never do
<!-- bite: 4d99fd23-d8eb-4d7b-a661-469a76ee4516 -->

Two facts follow, and both are quick checks in an exam.

1. **It has no closed orbits.** Going once round a closed orbit brings you back to the same $P$. But $P$ falls at every point that isn't an equilibrium, so you can't come back to the height you started from. No limit cycles, no centres.
2. **It has no spirals at its equilibria.** Its Jacobian is symmetric, and a symmetric matrix has only real eigenvalues. So a hyperbolic equilibrium is a node or a saddle, never a focus.

So if a system spirals or oscillates, it has a remainder.

## Worked example 1: is it a gradient system?
<!-- bite: 76b1956f-72f1-498d-885e-b00f8cdf9cb8 -->

**Formula.** Test $\partial f_1/\partial x_2 = \partial f_2/\partial x_1$, then integrate $-f_1$ and $-f_2$ to get $P$.

**Knowns:** $\dot{x}_1 = -x_1^3 + x_1 + x_2$, $\dot{x}_2 = x_1 - x_2$.

**Want:** the verdict, and $P = ?$

**The test:** $\partial f_1/\partial x_2 = 1$ and $\partial f_2/\partial x_1 = 1$. Equal, so it is a pure gradient system.

**Finding $P$:** integrate $-f_1 = x_1^3 - x_1 - x_2$ with respect to $x_1$:

$$P = \tfrac14x_1^4 - \tfrac12x_1^2 - x_1x_2 + c(x_2)$$

Then $\partial P/\partial x_2 = -x_1 + c'(x_2)$ must equal $-f_2 = -x_1 + x_2$. So $c'(x_2) = x_2$ and $c = \tfrac12x_2^2$:

$$P = \tfrac14x_1^4 - \tfrac12x_1^2 - x_1x_2 + \tfrac12x_2^2$$

## Worked example 1 continued: reading the hill
<!-- bite: e16c80c5-e2ea-40b0-a017-2a4982f29ed0 -->

**Equilibria.** $\dot{x}_2 = 0$ gives $x_2 = x_1$. Then $-x_1^3 + 2x_1 = 0$, so $x_1 = 0$ or $\pm\sqrt2$.

**Classifying.** The Jacobian is $\begin{bmatrix}1 - 3x_1^2 & 1 \\ 1 & -1\end{bmatrix}$.

- At $(\pm\sqrt2, \pm\sqrt2)$: $\begin{bmatrix}-5 & 1 \\ 1 & -1\end{bmatrix}$, eigenvalues $-0.764$ and $-5.236$. **Stable nodes**, the two valley floors, where $P = 1 - 1 - 2 + 1 = \mathbf{-1}$.
- At $(0,0)$: $\begin{bmatrix}1 & 1 \\ 1 & -1\end{bmatrix}$, eigenvalues $\pm1.414$. A **saddle**, the pass between the valleys, where $P = 0$.

All the eigenvalues are real, as promised.

## Seeing the two valleys
<!-- bite: 01bce18c-4dc9-4e69-b273-7197861cf340 -->

![Level curves of P in grey with two valleys, at (1.41, 1.41) and (-1.41, -1.41) where P is -1, and a saddle at the origin. Six blue trajectories cross the level curves downhill and end in one valley or the other](images/ct-decomp-valleys.svg)

The grey curves join points of equal $P$, like the contours on a map. Every blue trajectory crosses them at right angles, going down, and ends in one of the two valleys. Nothing circles.

## Splitting a linear system
<!-- bite: 71887993-77b0-4f95-ae6c-9f524ebd263e -->

For $\dot{x} = Ax$ the split is always possible, and it takes one line. Any matrix is its symmetric part plus its skew-symmetric part:

$$A = S + K, \qquad S = \tfrac12(A + A^T), \qquad K = \tfrac12(A - A^T)$$

1. **$Sx$ is the gradient part.** Its potential is $P = -\tfrac12x^TSx$.
2. **$Kx$ is the turning part.** $x^TKx = 0$ for every $x$, so $Kx$ is always at right angles to $x$. It moves the state round a circle and never changes its distance from the origin.

Use half the squared distance, $V = \tfrac12\|x\|^2$, as the energy. The turning part drops out:

$$\dot{V} = x^TAx = x^TSx$$

So **if $S$ is negative definite, the origin is globally asymptotically stable**, whatever $K$ is.

## Worked example 2: splitting a 2×2 matrix
<!-- bite: deaefd57-0135-4354-b5cf-b08f08cf74b7 -->

**Formula.** $S = \tfrac12(A + A^T)$, $K = \tfrac12(A - A^T)$, $\dot{V} = x^TSx$.

**Knowns:** $A = \begin{bmatrix}-2 & 3 \\ -1 & -4\end{bmatrix}$, and the state $x = (2, 1)$.

**Want:** $S$, $K$, $P$, the verdict, and $\dot{V}$ at $x$.

**Put in the values:** the off-diagonal entries of $S$ are $\tfrac12(3 - 1) = 1$, and those of $K$ are $\pm\tfrac12(3 + 1) = \pm2$:

$$S = \begin{bmatrix}-2 & 1 \\ 1 & -4\end{bmatrix}, \qquad K = \begin{bmatrix}0 & 2 \\ -2 & 0\end{bmatrix}$$

$$P = -\tfrac12x^TSx = x_1^2 - x_1x_2 + 2x_2^2$$

**Verdict:** $S$ has $-2 < 0$ and $\det S = 8 - 1 = 7 > 0$, so it's negative definite (eigenvalues $-1.586$ and $-4.414$). **Globally asymptotically stable.**

## Worked example 2 continued: the split at one point
<!-- bite: e5e2893d-4081-4b40-b14d-a0ea45352521 -->

**At $x = (2, 1)$:** $Sx = (-3, -2)$ and $Kx = (2, -4)$. Together they make $Ax = (-1, -6)$, as they should.

**The energy rate:** $x \cdot Kx = 2(2) + 1(-4) = \mathbf{0}$, so turning adds nothing, and $\dot{V} = x \cdot Sx = 2(-3) + 1(-2) = \mathbf{-8}$.

![At the point (2, 1), the green arrow Sx = (-3, -2) points inwards, the orange arrow Kx = (2, -4) runs along the dashed circle through the point, and the blue arrow Ax = (-1, -6) is their sum](images/ct-decomp-linear.svg)

The orange arrow runs along the circle and the green one points inside. The blue arrow, the real motion, is their sum.

## Worked example 3: a limit cycle hidden in a potential
<!-- bite: 0e2dffc5-ec13-4c5d-b4b0-8e18505d5fc1 -->

**Formula.** For $\dot{r} = g(r)$ with constant turning, the potential is $P(r) = -\int_0^r g$.

**Knowns:** with $r^2 = x_1^2 + x_2^2$,

$$\dot{x}_1 = x_1(9 - r^2) - 2x_2, \qquad \dot{x}_2 = x_2(9 - r^2) + 2x_1$$

**Want:** the split, and what it says about the motion.

**The split:** the terms with $(9 - r^2)$ point straight in or out. The other two, $(-2x_2, 2x_1)$, turn the state at 2 rad/s. In polar form $\dot{r} = r(9 - r^2)$, so

$$P = -\tfrac92r^2 + \tfrac14r^4, \qquad r(x) = (-2x_2,\ 2x_1)$$

$\nabla P$ points along the radius and the remainder points across it, so $\nabla P \cdot r(x) = 0$. This is the good split: $P$ must fall.

## Worked example 3 continued: the ring at the bottom
<!-- bite: 65269e3b-5f70-499e-aa3c-86a22afed20d -->

**The lowest point of $P$:** $P'(r) = -9r + r^3 = 0$ gives $r = 0$ (where $P = 0$) and $r = 3$, where $P = -40.5 + 20.25 = \mathbf{-20.25}$.

![P against distance from the origin: a hilltop at r = 0, falling to its floor of -20.25 at r = 3, then rising steeply. Points at r = 1.5, 2.2 and 4 all roll towards r = 3](images/ct-decomp-ring.svg)

So the hill has a peak in the middle and a circular valley, a ring of radius 3, around it. Inside the ring the state rolls outwards. Outside, it rolls inwards.

## Seeing the state circle the valley
<!-- bite: f41d5cb9-da20-45ee-a840-9de2a2208654 -->

![Four trajectories in the plane, two starting next to the origin and two at distance 4.2, all bending onto the circle of radius 3 and going round it](images/ct-decomp-cycle.svg)

On the floor of the ring $\nabla P = 0$, so the gradient part has nothing left to do. But the turning part is still running, and it carries the state round and round the ring. That is the **stable limit cycle** of radius 3, with period $2\pi/2 = 3.14$ s.

This is the most useful picture in the lesson: **the gradient part chooses the orbit, and the remainder drives the state round it.**

## Worked example 4: a split that decides nothing
<!-- bite: 8a74a0f3-f5a6-466b-a9bf-435d0943f304 -->

**Formula.** $S = \tfrac12(A + A^T)$; the test needs $S$ negative definite.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, with eigenvalues $-1$ and $-2$, so it is stable.

**Want:** does the split prove it?

**Put in the values:** $S = \begin{bmatrix}0 & -0.5 \\ -0.5 & -3\end{bmatrix}$, and $\det S = 0 - 0.25 = -0.25 < 0$. Its eigenvalues are $0.081$ and $-3.081$, so $S$ is **not** negative definite.

At $x = (1, -0.1)$, $\dot{V} = x^TSx = -x_1x_2 - 3x_2^2 = 0.1 - 0.03 = \mathbf{+0.07}$. The distance from the origin is growing there, in a stable system.

So the split gives **no verdict**. It's a sufficient test, not a necessary one.

## Worked example 4 continued: a better energy
<!-- bite: 5c68036c-5a90-4983-97d2-7c38b0357396 -->

![Two energies along the motion from (1, -0.1). The red one, half the squared distance, rises from 0.505 to 0.515 before falling. The green one, x-transposed P x with P from the Lyapunov equation, falls from 1.20 all the way](images/ct-decomp-fails.svg)

The red curve is $\tfrac12\|x\|^2$. It rises a little, from $0.505$ to $0.515$, before it falls. The green curve is $x^TPx$ with [[control-theory/105-lyapunov-stability-7|lesson 105]]'s $P = \begin{bmatrix}1.25 & 0.25 \\ 0.25 & 0.25\end{bmatrix}$ for this same $A$. It falls all the way.

So when $S$ fails, don't conclude "unstable". Solve the Lyapunov equation instead. It finds the tilted bowl that plain distance misses.

## Common pitfalls
<!-- bite: 69f6cb8c-f487-4b63-b270-2a3ab62215f4 -->

1. **Reading "S is not negative definite" as unstable.** Worked example 4 is stable. The test simply gave no answer.
2. **Forgetting the minus sign.** The gradient part is $-\nabla P$, so for a linear system $P = -\tfrac12x^TSx$, not $+\tfrac12x^TSx$.
3. **Assuming the remainder is harmless.** It is harmless only when $\nabla P \cdot r = 0$. Compute it.
4. **Thinking the split is unique.** You can move a piece from $-\nabla P$ to $r$ and still have a true equation. Choose the split whose remainder is at right angles to $\nabla P$, if there is one.

## Limits: finding the split is the hard part
<!-- bite: 0a60e044-460e-471a-81b2-b8abb7dbea42 -->

- **Linear systems always split by formula. Nonlinear ones don't.** You look for the parts by eye (radial and turning terms, as in worked example 3), and a right-angled split may be hard to find.
- **Right angles to $x$ is not right angles to $\nabla P$.** In worked example 2, $Kx$ is at right angles to $x$, so the energy to use is $\tfrac12\|x\|^2$, not $P$.
- **Downhill is not the same as settled.** Worked example 3's $P$ falls all the way, and the state still circles for ever.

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

   Compare $\partial f_1/\partial x_2$ with $\partial f_2/\partial x_1$. Only the second has them equal ($3 = 3$). The others give $3$ and $-3$, $1$ and $-4$, $1$ and $2$.

   </details>

2. <!-- q: exact id="d05a92f6" answer="4" -->
   For $A = \begin{bmatrix}-1 & 6 \\ 2 & -8\end{bmatrix}$, what is the off-diagonal entry of the symmetric part $S$?

   <details><summary>Answer</summary>

   $S = \tfrac12(A + A^T)$, so the entry is $\tfrac12(6 + 2) = \mathbf{4}$.

   </details>

3. <!-- q: exact id="71c8e3ab" answer="-2" -->
   For $A = \begin{bmatrix}-3 & 1 \\ 5 & -7\end{bmatrix}$, what is the top-right entry of the skew-symmetric part $K$?

   <details><summary>Answer</summary>

   $K = \tfrac12(A - A^T)$, so the entry is $\tfrac12(1 - 5) = \mathbf{-2}$.

   </details>

4. <!-- q: exact id="a93f06d4" answer="-156.25" -->
   A system has $\dot{r} = r(25 - r^2)$ and $\dot\theta = 1$. Its potential is $P(r) = -\tfrac{25}{2}r^2 + \tfrac14r^4$. What is $P$ on its limit cycle?

   <details><summary>Answer</summary>

   The cycle is the floor of $P$: $-25r + r^3 = 0$ gives $r = 5$. Then $P = -312.5 + 156.25 = \mathbf{-156.25}$.

   </details>

5. <!-- q: mcq id="5e27bd18" -->
   The symmetric part of a matrix $A$ has eigenvalues $-4$ and $0.3$. What does the split tell you about $\dot{x} = Ax$?

   - [ ] It is unstable
   - [ ] It is asymptotically stable
   - [x] Nothing: check the eigenvalues of $A$ or solve the Lyapunov equation
   - [ ] It has a limit cycle

   <details><summary>Answer</summary>

   A negative definite $S$ proves stability. An indefinite $S$ proves nothing either way.

   </details>

6. <!-- q: open id="c6410f9e" -->
   Explain in your own words why a pure gradient system can never have a limit cycle, and what extra piece a system needs to have one.

   <details><summary>Answer</summary>

   In a pure gradient system $P$ falls at every point that isn't an equilibrium. Going once round a closed orbit would bring the state back to the same $P$, which can't happen if $P$ fell all the way round. To have a limit cycle the system needs a remainder that keeps the state moving where $\nabla P = 0$, for example a turning part that carries it round the floor of a ring-shaped valley.

   </details>

## Before moving on
<!-- bite: 6c88e1f4-03f3-41a1-b48b-832e42e4b1f3 -->

You can test for a gradient system, split a linear system into $S$ and $K$, and find a limit cycle on the floor of a potential. **Next:** [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]]. So far you knew the system's equations exactly. Next, part of the loop is unknown, and all you have are two bounds on it.

## Related
<!-- bite: 9e912ce1-8e4e-45e1-9dc4-34722d75119c -->

- Previous: [[control-theory/106-lyapunov-stability-8|106 — Lyapunov Stability 8: The Lyapunov Equation, Worked]]: solving for the energy when plain distance isn't enough.
- [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]]: pure gradient systems and gradient descent.
- [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]]: Bendixson's criterion, another way to rule out closed orbits.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 408e248e-bfcb-4fb1-b5d7-0ab8b5ec75b7 -->

**Level:** Advanced. **Covers:** the test for a pure gradient system, finding a potential, the symmetric and skew-symmetric split of a linear system, a limit cycle as the floor of a potential, and when the split gives no verdict.

**Where it sits:** lesson 107 of 122, after the Lyapunov lessons and before absolute stability.

**Source:** written for the SSG 531 outline topic "gradient system decomposition" in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. The outline gives only the name, so this lesson takes the standard meaning: a gradient part plus a remainder. Numbers checked in `scripts/diagrams/control_wave34.py`.
