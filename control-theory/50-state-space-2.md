---
id: 2831bc93-97f7-4240-af2a-f85224686dcd
---

# State Space 2: Solution, Eigenvalues and Conversions

Lesson 49 wrote a system as matrices — but how do you actually solve those equations, and where do the poles you already know hide inside $A$?

## Before you start
<!-- bite: 2d26ce12-7745-459e-804b-eab58f5bd417 -->

You should have read [[control-theory/49-state-space-1|49 — State Space 1: States and the State Equation]], and be able to find the eigenvalues of a 2×2 matrix ([[mathematics/04-linear-algebra/index|linear algebra]]).

After this lesson you will be able to:

1. write the solution of $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$, and say what the matrix exponential does;
2. find a system's poles as the eigenvalues of $A$, and test stability with them;
3. convert a state-space model to a transfer function, and know why the reverse isn't unique;
4. discretise a model and state the discrete-time stability test.

## What solving the state equation is
<!-- bite: 98bcdf5e-0931-45d7-8e07-3a1f267c79e2 -->

Lesson 49 wrote the suspension as matrices. Now we solve those equations, and find the bridge back to everything in lessons 03 to 45: the eigenvalues of $A$ are the poles. Once that's clear, every classical idea (stability, damping, dominant poles) carries straight over to matrices.

## Think of it like this
<!-- bite: 88178609-96df-4764-b8dd-2aec8430fad3 -->

Imagine a ball rolling on a shaped floor. Wherever you put it, the floor's slopes say exactly which way it moves next. The matrix $A$ is the floor. Some directions are special: put the ball on one of those lines and it rolls straight along it, speeding up or slowing down at a fixed rate. Those special directions are eigenvectors, and their rates are eigenvalues.

**Where the analogy stops working.** A real ball has momentum and friction you can feel. Here everything is in the matrix, including the "momentum", which is just one more state, and the special rates can be complex numbers, which means spinning rather than rolling.

## Terms used in eigenvalues and discretisation
<!-- bite: e3cfe25d-deef-490c-aec8-050557406a2b -->

1. **Eigenvalue**: This is also known as a **characteristic value**. It is a rate at which one special direction in state space grows or decays on its own. For the suspension it is $-4 \pm 6.93j$.
2. **Eigenvector**: This is a direction in state space that the system moves along without mixing into other directions. Put the state on an eigenvector and it stays on that line, shrinking or growing at the eigenvalue rate.
3. **Matrix exponential**: This is the matrix $e^{At}$, also known as the **state transition matrix**. It carries a state forward $t$ seconds with no input.
4. **Zero-order hold**: This is the assumption that a computer holds each input value flat between samples. It is what makes $A_d = e^{AT}$ exact rather than an approximation.
5. **Realisation**: This is also known as a **realization**. It is any state-space model that gives the same input–output behaviour as a given transfer function. There are infinitely many.
6. **Direct-current (DC) gain**: This is the steady output for a steady input, the transfer function evaluated at $s = 0$.
## The solution
<!-- bite: e3ae1611-cd80-4862-b7df-c232145dadc7 -->

The state at any time is the sum of two parts:

$$\mathbf{x}(t) = \underbrace{e^{At}\mathbf{x}(0)}_{\text{natural response}} + \underbrace{\int_0^t e^{A(t-\tau)}B\mathbf{u}(\tau)\,d\tau}_{\text{forced response}}$$

In words: what the starting state does by itself, plus the effect of every input push since, each one carried forward to now.

The **matrix exponential** $e^{At}$ is called the **state transition matrix**: multiply the state now by it, and you get the state $t$ seconds later (with no input). It's defined by the same series as $e^x$:

$$e^{At} = I + At + \frac{A^2t^2}{2!} + \cdots$$

But **don't compute it that way**; the series behaves badly. Software uses eigenvalues or a "scaling and squaring" method. It's a famously delicate problem: a classic paper on it is titled *"Nineteen Dubious Ways to Compute the Exponential of a Matrix"*.

## Seeing the two parts
<!-- bite: 70ee33bc-2183-43bd-af38-7eb4da717928 -->

![The suspension released from 5 cm below rest while a steady 400 N push is applied. Grey dashed: the natural response, from -5 cm dying to 0. Orange: the forced response from rest, rising to 400/16000 = 2.5 cm. Purple: the actual motion, equal to the sum of the other two at every instant.](images/sweep-ss-two-parts.svg)

The suspension, let go from 5 cm below rest while a motor pushes up with a steady 400 N. The grey dashed curve is the natural response, $e^{At}\mathbf{x}(0)$: the starting 5 cm dying away by itself. The orange curve is the forced response: the 400 N acting from rest, settling at $400/16000 = 2.5$ cm. The purple curve is what really happens. Add grey and orange at any instant and you land exactly on purple.

That is the whole formula: two separate jobs, done separately, then added.

## Eigenvalues are the poles
<!-- bite: 78a8f812-0326-480c-ac8c-9620bb98033d -->

Here is the bridge to classical control:

$$\boxed{\text{eigenvalues of } A = \text{poles of the transfer function}}$$

Why: the eigenvalues solve $\det(sI - A) = 0$, and that determinant *is* the characteristic polynomial. So stability becomes a linear-algebra statement: **stable exactly when every eigenvalue of $A$ has a negative real part.**

Check it on the suspension. With $A = \begin{bmatrix}0 & 1 \\ -64 & -8\end{bmatrix}$:

$$\det(sI - A) = s(s + 8) + 64 = s^2 + 8s + 64 = 0 \quad\Rightarrow\quad s = -4 \pm 6.93j$$

Compare with lesson 20: $\omega_n = \sqrt{64} = 8$, $\zeta = 8/16 = 0.5$, and poles at $-\zeta\omega_n \pm j\omega_d = -4 \pm 6.93j$. The same numbers, found with matrices.

## Seeing eigenvalues as poles
<!-- bite: 6887d28d-6184-42ca-92e5-3d0019b688c0 -->

![Left: A = [0 1; -64 -8], det(sI - A) = s² + 8s + 64, eigenvalues -4 ± 6.93j. Middle: on the s plane the two poles sit 8 from the origin, at 60 degrees from the negative real axis, so the natural frequency is 8 and the damping ratio cos 60° = 0.5. Right: the bounce after release from 5 cm, inside the dying envelope e^(-4t), one swing every 2π/6.93 = 0.91 s](images/sweep-eig-poles.svg)

The two eigenvalues of the suspension's $A$, $-4 \pm 6.93j$, plotted as poles. Their distance from the origin is $\omega_n = 8$, and the angle they make with the negative real axis is $60°$, so $\zeta = \cos 60° = 0.5$.

On the right is what each part of the eigenvalue does to the bounce. The real part, $-4$, sets how fast it dies: the bounce stays inside the orange envelope $e^{-4t}$. The imaginary part, $6.93$, sets how fast it swings: one full swing every $2\pi/6.93 = 0.91$ s.

## Eigenvectors and modes
<!-- bite: d530489e-86e6-4074-9c35-42fbd42276f8 -->

**Eigenvectors are the mode shapes**: the direction in state space along which each mode acts. In a model of a building, an eigenvalue gives a vibration's frequency and damping; its eigenvector shows what the building looks like while doing it (top floor swaying one way, middle floors the other). → [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]]

Change coordinates so that $A$ becomes diagonal, with the eigenvalues on the diagonal, and the modes separate completely into $n$ independent first-order systems. This **modal form** is the clearest way to see what a system is doing.

## Converting to a transfer function
<!-- bite: 8a76f5f5-2d6e-442d-a531-0a1125bfb53a -->

From state space to transfer function is one formula, and it always gives the same answer:

$$G(s) = C(sI - A)^{-1}B + D$$

For the suspension, $(sI - A)^{-1}$ has $s^2 + 8s + 64$ underneath, and multiplying by $C$ and $B$ picks out one entry:

$$G(s) = \frac{0.004}{s^2 + 8s + 64}$$

Its DC gain is $0.004/64 = 1/16000$ m per newton: one over the spring stiffness, as it should be.

## Seeing the conversion agree
<!-- bite: 24088aeb-7134-4ea1-86b1-7f6b1e1aad04 -->

![Left: A, B and C turn into the transfer function 0.004/(s² + 8s + 64) through C(sI - A)^-1 B. Right: the suspension pushed with a steady 1000 N. The line from the transfer function and the dots simulated from the matrices agree, settling at 6.25 cm, which is 1000/16000.](images/sweep-ss-to-tf.svg)

The same 1000 N push, worked out two ways. The blue line comes from the transfer function $0.004/(s^2 + 8s + 64)$. The orange dots come from stepping the state equations forward with $A$, $B$ and $C$. They agree at every point.

Both settle at $1000/16000 = 6.25$ cm. That is the push divided by the spring stiffness, which is exactly what the DC gain $1/16000$ said.

## Converting back: many answers
<!-- bite: 9531086f-dd78-4a6a-ae07-a8935c78fb00 -->

From transfer function to state space there are **infinitely many** correct answers, called **realisations**. Three standard ones:

1. **Controllable canonical form**: the denominator's coefficients sit in the bottom row of $A$. It's always controllable, which makes pole placement easy (lesson 55).
2. **Observable canonical form**: its mirror image. Always observable.
3. **Modal form**: $A$ diagonal. Best numerically and clearest physically.

Remember this one: **the conversion can lose information.** If the transfer function has a pole–zero cancellation, the smallest realisation has fewer states than the real system, and the cancelled mode still exists in the hardware. The transfer function genuinely can't see it. That's the sharpest argument for state space: the hidden mode is real, and it can grow while the output looks perfect.

## Discrete time
<!-- bite: 1371ecbf-a7b0-4aa8-a9a8-d114fbdb63fb -->

A computer updates its controller every $T$ seconds, so it needs a model that steps from sample to sample:

$$\mathbf{x}[k+1] = A_d\mathbf{x}[k] + B_d\mathbf{u}[k]$$

If the input is held constant between samples (a **zero-order hold**), the exact conversion is

$$A_d = e^{AT}, \qquad B_d = A^{-1}(A_d - I)B \quad \text{(when } A \text{ is invertible)}$$

The car makes it concrete. Its one-state model is $\dot{v} = -0.05v + 0.001u$. With $T = 0.1$ s: $A_d = e^{-0.005} = 0.99501$ and $B_d = (0.99501 - 1)/(-0.05) \times 0.001 = 9.98 \times 10^{-5}$.

## Seeing the sampled car
<!-- bite: 2b57daf7-b96b-4933-8af1-40bbf4918b8e -->

![Top: the push, held constant between samples, 1000 N then 400 N from 40 s. Bottom: the car's true speed as a line, and the discrete model x[k+1] = 0.7788 x[k] + 0.004424 u[k] as dots every 5 s. Every dot lands exactly on the line, 17.29 m/s at 40 s, heading down towards 8 m/s after the drop](images/sweep-car-sampled.svg)

The car again, but sampled every $T = 5$ s instead of 0.1 s so the dots are far enough apart to see. With $T = 5$: $A_d = e^{-0.05 \times 5} = 0.7788$ and $B_d = 0.004424$.

The push is held flat between samples, 1000 N and then 400 N from 40 s, as a zero-order hold does. The blue line is the true continuous speed. The orange dots come from $x[k+1] = 0.7788\,x[k] + 0.004424\,u[k]$, one multiply and one add per step. Every dot sits on the line. That is what "exact" means here: as long as the input really is flat between samples, the discrete model loses nothing at the sample times.

## Discrete-time stability
<!-- bite: 2bf586bb-707e-4459-a15b-7927a758531f -->

**Stability moves from the left half plane to the unit disc**: a discrete system is stable when every eigenvalue of $A_d$ has size less than 1, $|\lambda_i| < 1$.

The reason is the mapping $z = e^{sT}$. A continuous pole with negative real part maps to a $z$ inside the unit circle; the imaginary axis maps onto the circle itself. The car's pole at $-0.05$ maps to $e^{-0.005} = 0.995$, just inside. → [[control-theory/64-digital-control-1|64 — Digital Control 1: Sampling and the z-Transform]]

## Practical notes
<!-- bite: 54445f06-999c-4e05-9f54-ee723177c0bd -->

1. **Scale your states.** A model mixing metres and microradians gives a badly conditioned $A$, and every later calculation suffers.
2. **Check the eigenvalues first.** `eig(A)` tells you stability, natural frequencies and time constants at once.
3. **Check the rank of $B$ and $C$.** If they're rank-deficient, an actuator or sensor is redundant, often a modelling mistake.
4. **Watch stiffness.** Eigenvalues many orders of magnitude apart make simulation slow. A mode 1000 times faster than your loop is just a constant to the controller; remove it.
5. **Balanced truncation** is the principled way to shrink a model: it ranks states by how much they matter between input and output, and drops the rest.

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
- **Repeated and defective cases need care.** A repeated eigenvalue with too few eigenvectors cannot be diagonalised; Jordan form takes over (lesson 52).

## Check your understanding
<!-- bite: 8dc81c9e-04a2-44bf-a60e-ab1ca7f2aae4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d0a7e4b2" -->
   $A = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$. What are its eigenvalues?

   - [x] $-2$ and $-3$
   - [ ] $2$ and $3$
   - [ ] $-1$ and $-6$
   - [ ] $-2.5 \pm 1.9j$

   <details><summary>Answer</summary>

   $\det(sI - A) = s^2 + 5s + 6 = (s+2)(s+3)$, so $-2$ and $-3$. Stable.

   </details>

2. <!-- q: mcq id="7f3e1c08" -->
   A model has $A = \begin{bmatrix}0 & 1 \\ 4 & 0\end{bmatrix}$. Is it stable?

   - [ ] Yes, both eigenvalues are negative
   - [x] No, one eigenvalue is $+2$
   - [ ] Marginally, the eigenvalues are $\pm 2j$
   - [ ] It can't be decided without $B$

   <details><summary>Answer</summary>

   $\det(sI - A) = s^2 - 4$, so $s = \pm 2$. The $+2$ is unstable: an inverted-pendulum-like system.

   </details>

3. <!-- q: exact id="2e5c8b71" answer="0.5" accept="1/2" -->
   A model has $A = -2$, $B = 1$, $C = 1$, $D = 0$. What is the DC gain of $G(s) = C(sI - A)^{-1}B$?

   <details><summary>Answer</summary>

   $G(s) = 1/(s + 2)$, so $G(0) = 0.5$.

   </details>

4. <!-- q: exact id="c9b6f2e3" answer="0.9048" sigfigs="3" -->
   A continuous model $\dot{x} = -x$ is sampled every $T = 0.1$ s. What is $A_d$?

   <details><summary>Answer</summary>

   $A_d = e^{-0.1} = 0.905$.

   </details>

5. <!-- q: mcq id="5d1a9e46" -->
   A discrete system has eigenvalues $0.5$ and $-1.2$. Is it stable?

   - [ ] Yes, one eigenvalue is negative
   - [x] No, $|-1.2| > 1$
   - [ ] Yes, both are real
   - [ ] Marginally

   <details><summary>Answer</summary>

   Discrete stability needs every $|\lambda| < 1$. $|-1.2| = 1.2$, so it is unstable.

   </details>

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
<!-- bite: 0f7eaabd-0a7d-4788-98e0-63c909b7ddc8 -->

You can solve the state equation, find poles as eigenvalues, convert to and from transfer functions, and discretise. **Next:** [[control-theory/51-state-space-3|51 — State Space 3: From Transfer Function to State Space]], which goes the other way: from a transfer function to a state-space model.

## Related
<!-- bite: c3c2557f-3029-408e-8299-14a95fcb9308 -->

- Previous: [[control-theory/49-state-space-1|49 — State Space 1: States and the State Equation]] — the model this lesson solves.
- [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]]: poles from the other side.
- [[control-theory/73-lyapunov-stability-1|73 — Lyapunov Stability 1: What Stable Means]]: eigenvalue stability tests, made rigorous.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: c1b8386e-2a02-4273-8953-376d1e2e47ea -->

**Level:** Advanced. **Covers:** the solution of the state equation, the matrix exponential, eigenvalues as poles, modal form, converting to and from transfer functions, and discretisation and discrete stability.

**Where it sits:** lesson 50 of 88, part 2 of 4 on state space.

**Source:** `[reference]`, assembled from standard control texts. Numbers checked in `scripts/diagrams/control_theory.py`.
