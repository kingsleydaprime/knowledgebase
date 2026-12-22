---
id: 218a5574-1ddf-4be7-a272-36d7e868682d
---

# State Space 3: Solution and Eigenvalues, Worked

**The solution of the state equation gives the state at any time from its start and the input, and the eigenvalues of $A$ are the system's poles.**

## Before you start
<!-- bite: 9eb6fa64-f262-4c31-8264-fff52addd318 -->

You should have read [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]], which covered solving the state equation, why the eigenvalues are the poles, converting to transfer functions, and discretising. This lesson carries straight on from it.

## What the state solution and eigenvalues are
<!-- bite: 9c39637d-708f-49bb-a84d-847a1846a813 -->

State Space 2 solved the state equation and read the poles as eigenvalues. What happens when you work real models through it, slips included?

## Worked example 1: a repeated pole from a mechanics model
<!-- bite: ec32f8d0-14ae-4bb4-a087-1019841b1e9a -->

**Formula.** The eigenvalues solve $\det(sI - A) = 0$. For $A = \begin{bmatrix}0 & 1 \\ -9 & -6\end{bmatrix}$ that determinant is $s^2 + 6s + 9$.

**Knowns:** a mass–spring–damper with $k/m = 9$ and $c/m = 6$, so $A$ is as above, starting from $\mathbf{x}(0) = [1,\ 0]^T$.

**Want:** the two eigenvalues, whether the system is stable, and $x_1(0.5) = ?$

## Worked example 1 continued: a repeated pole from a mechanics model
<!-- bite: 5afab5c8-eb8d-4bcd-b602-4a03177484d1 -->

**Put in the values:** $s^2 + 6s + 9 = (s + 3)^2$, so both eigenvalues are $\mathbf{-3}$: a repeated pole in the left half plane, hence **stable**, with no oscillation. From $[1,\ 0]^T$ the first state is $x_1(t) = (1 + 3t)e^{-3t}$, and at $t = 0.5$ s that is $2.5e^{-1.5} = \mathbf{0.558}$. The repeated pole is the slip case here: two equal eigenvalues, one decay rate, and a $t$-times-the-exponential term because the two modes coincide.

![First state for the repeated-pole model with eigenvalues both at minus 3, starting from 1 with zero initial slope following (1 plus 3t) times e to minus 3t, passing 0.558 at half a second and decaying to zero.](images/ct-w32-34-repeated-run.svg)

## Worked example 2: the sign slip that makes a model unstable
<!-- bite: 1c6a216a-302f-4142-aa59-fc17e6f3adcf -->

**Formula.** Again $\det(sI - A) = s^2 - (\mathrm{tr}\,A)s + \det A = 0$.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ 4 & -1\end{bmatrix}$ — the spring term has the wrong sign, $+4$ where $-k/m$ should be.

**Want:** the eigenvalues and the stability verdict $= ?$

## Worked example 2 continued: the sign slip that makes a model unstable
<!-- bite: 7ad40934-ce5a-4ec7-9c83-e10f2894f6dd -->

**Put in the values:** $\det(sI - A) = s^2 + s - 4 = 0$, so $s = (-1 \pm \sqrt{17})/2$, giving $\mathbf{+1.56}$ and $\mathbf{-2.56}$. One eigenvalue is in the right half plane, so the system is **unstable**, however damped it looks. The lesson: check the sign of the spring entry before trusting the eigenvalues; a single flipped sign moved a pole across the axis.

![Complex plane with two real poles for the sign-slipped model, one at plus 1.56 in the right half plane in red and one at minus 2.56 in the left half plane in blue, so the system is unstable.](images/ct-w32-34-unstable-slip.svg)

## Worked example 3: matrix exponential series terms
<!-- bite: 0f5dded2-b5c6-42a9-8bc2-89e66fbc5a64 -->

**Formula.** $e^{At} = I + At + A^2t^2/2! + \cdots$; for a diagonal $A = \mathrm{diag}(\lambda_1, \lambda_2)$ this is $\mathrm{diag}(e^{\lambda_1 t}, e^{\lambda_2 t})$ exactly.

**Knowns:** $A = \mathrm{diag}(-1, -3)$, evaluated at $t = 0.5$ s using only the first three series terms.

**Want:** the three-term estimate and the exact value for each diagonal entry $= ?$

## Worked example 3 continued: matrix exponential series terms
<!-- bite: 870a6908-277a-40f8-8f1f-cf8bd0eafc82 -->

**Put in the values:** for $\lambda = -1$: $1 - 0.5 + 0.125 = \mathbf{0.625}$, against the exact $e^{-0.5} = \mathbf{0.607}$ — close. For $\lambda = -3$: $1 - 1.5 + 1.125 = \mathbf{0.625}$ again, against the exact $e^{-1.5} = \mathbf{0.223}$ — more than double. The first three terms are only trustworthy while $|\lambda t|$ is small; the fast mode is exactly where the series misleads, which is why the lesson above warns against computing $e^{At}$ this way.

![Bar chart at t equals 0.5 seconds comparing exact exponentials with three-term series estimates: the slow mode 0.607 exact against 0.625 series, and the fast mode 0.223 exact against 0.625 series.](images/ct-w32-34-exp-series.svg)

## Worked example 4: discretising a scalar model
<!-- bite: 39e399af-d53f-4d40-a9e5-2369e33d74d5 -->

**Formula.** With a zero-order hold, $A_d = e^{AT}$ and $B_d = A^{-1}(A_d - I)B$.

**Knowns:** $\dot{x} = -0.5x + u$ with sampling period $T = 0.2$ s, starting at $x = 2$ with $u = 0$ held between samples.

**Want:** $A_d$, $B_d$, and the state after one sample $= ?$

## Worked example 4 continued: discretising a scalar model
<!-- bite: e671262d-9509-4321-bf85-61bd2bb7d930 -->

**Put in the values:** $A_d = e^{-0.1} = \mathbf{0.9048}$ and $B_d = (0.9048 - 1)/(-0.5) \times 1 = \mathbf{0.1903}$. One step with $u = 0$: $x[1] = 0.9048 \times 2 = \mathbf{1.810}$, exactly the continuous value $2e^{-0.1}$ at $t = 0.2$ s. $B_d$ is unused only because this step has no input; with a held input it would be added before the next sample.

![The scalar decay e to minus 0.5t drawn as a continuous curve with sampled values every 0.2 seconds joined, the discrete model with Ad equals 0.9048 landing on the curve at every sample.](images/ct-w32-34-discretise.svg)

## Common pitfalls
<!-- bite: fdf9569d-956f-4f0d-8597-9bf09b612009 -->

1. **Computing $e^{At}$ from the series.** Use a proper routine.
2. **Using the left-half-plane test on a discrete model.** Discrete stability is $|\lambda| < 1$.
3. **Assuming the realisation is unique.** Any similar $A$ is just as correct.
4. **Trusting a transfer function to show every mode.** A cancelled mode is invisible there but real.

5. **Reading repeated eigenvalues as two different poles.** $(s + 3)^2$ is one pole location counted twice, with a $t e^{-3t}$ term in the response; it is not two poles at $-3$ and somewhere else.
6. **Trusting three series terms for a fast mode.** Worked example 3: at $t = 0.5$ s the $\lambda = -3$ estimate is $0.625$ against an exact $0.223$.

## Limits: eigenvalues, series, and exactness
<!-- bite: f2677acf-6d19-4c2e-9814-284942a184f7 -->

- **Eigenvalues are exact for the model, not the machine.** They inherit every modelling error in $A$; a pole computed at $-3$ is only as good as $A$.
- **The series is a definition, not a method.** It converges, but slowly when $|At|$ is large; production code uses scaling-and-squaring or eigen-decomposition.
- **Discretisation is exact only at sample times** and only while the input really is held flat. Between samples, or with a varying input, the discrete model is an approximation.
- **Repeated and defective cases need care.** A repeated eigenvalue with too few eigenvectors cannot be diagonalised; Jordan form takes over ([[control-theory/60-state-space-5|lesson 60]]).

## Check your understanding: worked problems
<!-- bite: d45fce3e-df76-4ce9-84c1-80c464351734 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="c3f03312" answer="-3" -->
   $A = \begin{bmatrix}0 & 1 \\ -12 & -7\end{bmatrix}$. Its characteristic polynomial is $s^2 + 7s + 12$. What is one eigenvalue?

   <details><summary>Answer</summary>

   **Formula.** $s^2 + 7s + 12 = (s + 3)(s + 4)$, so the eigenvalues are $\mathbf{-3}$ and $-4$.

   </details>

2. <!-- q: mcq id="6bbbeedd" -->
   A discrete model has eigenvalues $0.9$ and $-0.8$. Is it stable?

   - [x] Yes, every $|\lambda| < 1$
   - [ ] No, negative eigenvalues are unstable
   - [ ] Only if $B = 0$
   - [ ] Marginally, because one is near 1

   <details><summary>Answer</summary>

   Yes. Discrete stability needs every eigenvalue inside the unit disc, and $|0.9| < 1$ and $|-0.8| < 1$.

   </details>

3. <!-- q: exact id="be004778" answer="0.6667" sigfigs="3" -->
   $A = -3$, $B = 2$, $C = 1$, $D = 0$. What is the direct-current (DC) gain $C(0 \cdot I - A)^{-1}B$?

   <details><summary>Answer</summary>

   $G(s) = 2/(s + 3)$, so the DC gain is $2/3 = \mathbf{0.667}$.

   </details>

4. <!-- q: exact id="c2914dde" answer="0.3679" sigfigs="3" -->
   A scalar model $\dot{x} = -4x$ is sampled every $T = 0.25$ s. What is $A_d = e^{AT}$?

   <details><summary>Answer</summary>

   $A_d = e^{-4 \times 0.25} = e^{-1} = \mathbf{0.368}$.

   </details>

5. <!-- q: sketch id="aa01fe06" -->
   Draw the poles for a companion system with bottom row -5, -6 on the complex plane, and say whether the system is stable.

   <details><summary>Answer</summary>

   ![Sketch answer: poles at minus 1 and minus 5 on the real axis, both in the left half plane, so the system is stable with the pole at minus 1 dominant.](images/ct-w32-34-sketch-answer.svg)

   What to check:
   - $\det(sI - A) = s^2 + 6s + 5 = (s + 1)(s + 5)$.
   - Both poles sit on the negative real axis, so the system is stable.
   - The pole at $-1$ is closest to the axis, so it dominates the long-term decay.

   </details>

## Before moving on
<!-- bite: 47f18f33-a564-4b14-ae65-fc21ba90db5c -->

You can solve the state equation, find poles as eigenvalues, convert to and from transfer functions, and discretise. **Next:** [[control-theory/59-state-space-4|59 — State Space 4: From Transfer Function to State Space]], which goes the other way: from a transfer function to a state-space model.

## Related
<!-- bite: d99db016-6b5f-4572-a01e-52bed8bb0eef -->

- Previous: [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]] — solving the state equation, why the eigenvalues are the poles, converting to transfer functions, and discretising.
- [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]]: poles from the other side.
- [[control-theory/99-lyapunov-stability-1|99 — Lyapunov Stability 1: What Stable Means]]: eigenvalue stability tests, made rigorous.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 28668950-886b-430a-88a0-30c040a72583 -->

**Level:** Advanced. **Covers:** A repeated pole from a mechanics model, a sign slip that makes a model unstable, the matrix exponential series, and discretising.

**Where it sits:** lesson 58 of 122, part 3 of 5 on state space.

**Source:** `[reference]`, assembled from standard control texts. Numbers checked in `scripts/diagrams/control_theory.py`.
