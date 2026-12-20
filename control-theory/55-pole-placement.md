---
id: 0f642ee7-2cb1-4465-992e-b8ff77839e57
---

# Pole Placement

Lesson 54 told you which modes you can move — so if you can move them, how do you put the closed-loop poles exactly where a specification wants them?

## Before you start
<!-- bite: 4e5e9c59-091d-4ec1-bf71-03a676ef4005 -->

You should have read [[control-theory/54-controllability-and-observability|54 — Controllability and Observability]], and be able to turn an overshoot and settling-time specification into a target pole ([[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]]).

After this lesson you will be able to:

1. write the closed-loop matrix $A - BK$ under state feedback;
2. compute $K$ by hand by matching coefficients;
3. choose pole locations from a specification, and name three standard patterns;
4. add integral action, and explain why pole placement needs the full state.

## What pole placement is
<!-- bite: 85223954-ca7a-4aae-9627-9fbba08ebab7 -->

With a PID, you turn three knobs and the poles go wherever they go. Pole placement flips that around: **decide where the poles should be, then compute the gains that put them there.**

The controller multiplies every state by a gain and adds them up:

$$\mathbf{u} = -K\mathbf{x}$$

Substitute into $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$:

$$\dot{\mathbf{x}} = (A - BK)\mathbf{x}$$

So the closed-loop poles are the eigenvalues of $A - BK$. And the remarkable result: **if $(A, B)$ is controllable, you can put the eigenvalues of $A - BK$ anywhere you want.** Not "improve the response": place every pole exactly. Controllability is precisely the condition for it.

## Seeing state feedback
<!-- bite: c2c301da-ec36-44b6-8176-27e6d6647737 -->

![State feedback. The plant is lesson 49's loop: u through B, the state moved by A. Each state is tapped and fed back through the gain -K to make the input, u = -Kx. Around the whole loop ẋ = Ax - BKx = (A - BK)x, so the closed-loop poles are the eigenvalues of A - BK.](images/sweep-state-feedback.svg)

Lesson 49's loop with one wire added. The whole state is tapped at $\mathbf{x}$, passed through $-K$, and used as the input. There's no reference yet: the controller only tries to bring every state back to zero.

Follow the signal round and the input disappears: $B\mathbf{u}$ becomes $-BK\mathbf{x}$, which joins $A\mathbf{x}$ at the sum. So the loop behaves like a new $A$, equal to $A - BK$, and choosing $K$ means choosing that matrix's eigenvalues.

## Think of it like this
<!-- bite: 2a2755d1-59ad-40af-ad8d-83343af8b9e3 -->

A sound engineer has a mixing desk with one slider per instrument. With enough sliders, they can make the band sound exactly how they want. State feedback gives you one slider per state, and with them you can set the system's natural behaviour to anything.

**Where the analogy stops working.** A mixing desk doesn't cost more when you push the sliders up. Here, every pole you move far costs actuator effort and amplifies sensor noise, so "anything" is limited by what the hardware can take.

## Terms used in pole placement
<!-- bite: eeb6abd0-1033-4a20-9a44-668c5b71b1c8 -->

1. **State feedback**: This is also known as **full-state feedback**. It is the control law $\mathbf{u} = -K\mathbf{x}$ using every state.
2. **Desired characteristic polynomial**: This is the target $\det(sI - A + BK)$ written out before solving. Matching coefficients to it is the hand method.
3. **Ackermann's formula**: This is a closed-form route to $K$, $K = e_n^T\mathcal{C}^{-1}\phi(A)$. It is exact but numerically poor for larger systems.
4. **Coefficient matching**: This is equating the expanded target polynomial with $\det(sI - A + BK)$ coefficient by coefficient and solving the resulting equations for $K$. It is the hand method for two or three states.
5. **Dominant poles**: These are the poles closest to the imaginary axis. They set the visible response while faster poles fade first.
## Placing the suspension's poles
<!-- bite: 5658ded1-a644-4392-8083-db445328eef5 -->

The passive suspension has poles at $-4 \pm 6.93j$: $\zeta = 0.5$, 16% overshoot. Suppose we build an **active suspension**, with a motor that pushes on the body, and we want $\zeta = 0.707$ (under 5% overshoot) and to settle in half a second. Settling in 0.5 s needs $\zeta\omega_n = 4/0.5 = 8$, and $\zeta = 0.707$ puts the poles at 45°: **$-8 \pm 8j$**. The target polynomial is

$$(s + 8)^2 + 64 = s^2 + 16s + 128$$

Now the closed loop. With $K = \begin{bmatrix}k_1 & k_2\end{bmatrix}$:

$$A - BK = \begin{bmatrix}0 & 1 \\ -64 - 0.004k_1 & -8 - 0.004k_2\end{bmatrix}$$

Its characteristic polynomial is $s^2 + (8 + 0.004k_2)s + (64 + 0.004k_1)$. Before reading on, match the coefficients and predict $K$.

## Seeing where the poles go
<!-- bite: 77624806-0c50-4bad-a976-b174626d835f -->

![The s plane. Grey crosses: the passive poles -4 ± 6.93j on the dashed circle of radius 8. Green dots: the target -8 ± 8j, on the 45 degree lines where the damping ratio is 0.707 and on the line Re s = -8 that gives settling in 0.5 s. Purple arrows: the move.](images/sweep-poles-move.svg)

The move we're asking for. The grey crosses are the passive poles, on the dashed circle of radius 8. The green dots are the target, sitting where two lines cross. One line is the 45° line, which gives $\zeta = 0.707$. The other is the vertical line at $-8$, which gives settling in $4/8 = 0.5$ s.

The target pair multiplies out to $s^2 + 16s + 128$. Matching that to the closed loop's polynomial is the next step.

## The gains, and what they mean
<!-- bite: 32cff28e-ee29-4d0d-97e9-5c162d885069 -->

Matching: $8 + 0.004k_2 = 16$ gives $k_2 = 2000$; $64 + 0.004k_1 = 128$ gives $k_1 = 16000$. So

$$K = \begin{bmatrix}16000 & 2000\end{bmatrix}$$

Read it physically: the motor pushes back with 16000 N per metre of displacement and 2000 N per m/s of speed. That's an *extra* spring and damper, exactly doubling the passive ones. State feedback can always be read like that.

## Passive against placed poles
<!-- bite: 272a2f80-f041-4c0f-bffc-e00534196326 -->

Released from 5 cm down, here is the difference the extra spring and damper make.

![The suspension released from 5 centimetres down, passive against pole placement: the passive suspension overshoots rest by 8 millimetres and settles in about a second; with poles placed at minus 8 plus or minus 8j it overshoots by 2 millimetres and settles in about half a second.](images/ct-pole-placement.svg)

The cost is effort: released from 5 cm down, the motor's first push is $16000 \times 0.05 = 800$ N.

## Computing K in general
<!-- bite: 164014fb-b861-41c2-946d-b5b941c4797f -->

Three ways:

1. **By hand**: match the coefficients of $\det(sI - A + BK)$ to the target polynomial, as above. Fine for two or three states.
2. **Ackermann's formula**: a closed form. Fine for teaching, but numerically poor above about five states.
3. **`place()`** in a control library: what you should use. With several inputs $K$ isn't unique, and this uses the spare freedom to make the poles as insensitive as possible to model error.

## Choosing where to put them
<!-- bite: 1b44da91-e1f8-4d28-bbff-ae65fa6c8c83 -->

Placing is mechanical; choosing *where* is the design.

1. **Start from the specification**: $\zeta$ from the overshoot, $\zeta\omega_n$ from the settling time, as we just did. Put the dominant pair there and the rest 5 to 10 times further left (lesson 21).
2. **Butterworth**: poles evenly spaced on a semicircle. A good all-round response with no single dominant mode.
3. **Bessel**: chosen for the least overshoot. Good when overshoot is the binding limit.
4. **ITAE**: tabulated poles that minimise the time-weighted error, a good compromise.

## Three warnings
<!-- bite: 86990bd5-e661-4000-a155-c84e3769942c -->

Where beginners come unstuck:

1. **Fast poles cost effort.** Effort grows with how far you move a pole. Ask for ten times the natural speed and you'll demand force the motor doesn't have, and once it saturates, all your careful placement is gone.
2. **Fast poles amplify noise.** High gain on a noisy measurement gives a jittery actuator that wears out and can excite modes you didn't model.
3. **Pole placement says nothing about robustness.** You can place poles beautifully and still have terrible margins, because margins aren't part of the calculation. This is the main criticism of the method, and why LQR (lesson 62) is usually preferred: same structure, but the gains come from an optimisation with guaranteed margins.

## Integral action
<!-- bite: b752d5a6-6de8-4b0e-aef6-65c6de117131 -->

State feedback alone has the same flaw as proportional control: a **steady-state error**. $\mathbf{u} = -K\mathbf{x}$ drives the state to zero, which isn't the same as following a reference, and a constant load (passengers in the car) leaves an offset.

The fix is the same as PID's: **add an integrator as an extra state**, the running total of the error:

$$\dot{x}_I = r - y$$

Stack it onto the system:

$$\begin{bmatrix}\dot{\mathbf{x}} \\ \dot{x}_I\end{bmatrix} = \begin{bmatrix}A & 0 \\ -C & 0\end{bmatrix}\begin{bmatrix}\mathbf{x} \\ x_I\end{bmatrix} + \begin{bmatrix}B \\ 0\end{bmatrix}\mathbf{u} + \begin{bmatrix}0 \\ 1\end{bmatrix}r$$

then place all $n + 1$ poles of this bigger system. The result has zero steady-state error and shrugs off constant disturbances and gain errors. And it needs anti-windup, for exactly the reason PID does (lesson 32).

## Seeing integral action
<!-- bite: f7bad27f-b0dd-41d4-847e-348372327958 -->

![The active suspension takes an 800 N load at 0.2 s. Orange: state feedback alone, K = [16000 2000], sags and stays 2.5 cm low, which is 800/32000. Purple: with an integrator added and three poles placed at -8 ± 8j and -8, the body dips 1.0 cm and is pushed back to exactly 0](images/sweep-integral-action.svg)

At 0.2 s an 800 N load (passengers) lands on the active suspension. In orange is the state feedback from before. It sags and then stays 2.5 cm low for ever: the motor's virtual spring and the real one together give $16000 + 16000 = 32000$ N/m, and $800/32000 = 2.5$ cm.

In purple an integrator has been added, and all three poles placed: $-8 \pm 8j$ as before, plus one more at $-8$. Matching $s^3 + 24s^2 + 256s + 1024$ gives $u = -48000x_1 - 4000x_2 + 256000x_I$. The body dips 1.0 cm and is then pushed all the way back to zero, because the integrator keeps adding force for as long as any error is left.

## The catch: you need every state
<!-- bite: 247c390d-1b3b-44b5-a1d9-ba89c34e7ef9 -->

$\mathbf{u} = -K\mathbf{x}$ needs **the full state**, and you rarely have it. You have $\mathbf{y} = C\mathbf{x}$: a few sensors, not every state. The suspension might measure position but not speed; a furnace one temperature out of five.

Two options:

1. **Add sensors.** Sometimes right, often expensive, and some states can't be measured directly at all.
2. **Estimate the state from what you can measure.** That needs observability, and it's the next lesson.

## Worked example 1: placing a scalar pole
<!-- bite: 51bba2db-e353-4eb8-95c8-edda42951182 -->

**Formula.** For $\dot{x} = ax + u$ with $u = -kx$ the closed-loop pole is $a - k$; set it equal to the target.

**Knowns:** $a = 3$ (unstable), target pole $-2$, starting state $x(0) = 2$.

**Want:** $k$, the closed-loop equation, and $x(1) = ?$

## Worked example 1 continued: placing a scalar pole
<!-- bite: 4c30722e-1f47-4adb-9ef0-974e8eec99c4 -->

**Put in the values:** $3 - k = -2$ gives $k = \mathbf{5}$. The closed loop is $\dot{x} = -2x$, so $x(1) = 2e^{-2} = \mathbf{0.271}$. One gain, one pole, set exactly — the scalar case is coefficient matching with a single coefficient.

![State from 2 decaying as 2 e to minus 2t under a placed pole at minus 2, reaching 0.271 at 1 second, replacing the open-loop growth of the unstable scalar plant.](images/ct-w32-39-scalar-place.svg)

## Worked example 2: placing two poles by matching coefficients
<!-- bite: 23582573-8272-4289-8a28-749bb52229f0 -->

**Formula.** Match $\det(sI - A + BK)$ to the target polynomial $(s - s_1)(s - s_2)$ expanded.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$, target poles $-3 \pm j$, so the target is $s^2 + 6s + 10$.

**Want:** $K = [k_1,\ k_2]$, and the first input from $\mathbf{x} = [0.1,\ 0]^T$ $= ?$

## Worked example 2 continued: placing two poles by matching coefficients
<!-- bite: 1492fb41-8f6f-46a4-8c24-c0a0d6bb857c -->

**Put in the values:** the closed-loop polynomial is $s^2 + (3 + k_2)s + (2 + k_1)$. Matching: $k_2 = 3$ and $k_1 = 8$, so $K = \mathbf{[8,\ 3]}$. First input: $u = -K\mathbf{x} = -8 \times 0.1 = \mathbf{-0.8}$. Small state, small push — gains only bite as hard as the state asks.

![Complex plane showing open-loop poles at minus 1 and minus 2 as grey crosses moving to the blue target poles at minus 3 plus or minus j chosen by coefficient matching.](images/ct-w32-39-match-coeffs.svg)

## Worked example 3: Ackermann's formula by hand on a small case
<!-- bite: 0f1a794a-93db-4a13-920b-81ec726a5864 -->

**Formula.** Ackermann: $K = e_n^T\mathcal{C}^{-1}\phi(A)$, where $\mathcal{C}$ is the controllability matrix, $e_n^T = [0,\ \ldots,\ 1]$, and $\phi$ is the desired characteristic polynomial.

**Knowns:** same $A$ and $B$ as worked example 2, target $\phi(s) = s^2 + 8s + 15$ (poles $-3$, $-5$).

**Want:** $K$ from Ackermann's formula, checked against coefficient matching $= ?$

## Worked example 3 continued: Ackermann's formula by hand on a small case
<!-- bite: 991f7d85-553c-42fe-b7cc-2cfec272cc23 -->

**Put in the values:** $\mathcal{C} = \begin{bmatrix}0 & 1 \\ 1 & -3\end{bmatrix}$, $\mathcal{C}^{-1} = \begin{bmatrix}3 & 1 \\ 1 & 0\end{bmatrix}$, and $\phi(A) = A^2 + 8A + 15I = \begin{bmatrix}13 & 5 \\ -10 & -14\end{bmatrix}$. Then $K = [1,\ 0]\,\phi(A) = \mathbf{[13,\ 5]}$. Matching instead: $3 + k_2 = 8$ and $2 + k_1 = 15$ give the same $\mathbf{[13,\ 5]}$. Two routes, one gain — Ackermann earns its keep when matching by hand gets messy.

![Complex plane with open-loop poles at minus 1 and minus 2 as grey crosses and the Ackermann target poles at minus 3 and minus 5 as blue dots on the real axis.](images/ct-w32-39-ackermann.svg)

## Common pitfalls
<!-- bite: 5b8b3483-78a6-4b38-95db-4978ebc318f0 -->

1. **Placing poles without checking controllability.** If it fails on an unstable mode, no $K$ exists.
2. **Placing poles very far left.** The gains, the effort and the noise all grow; check the actuator command.
3. **Forgetting the offset.** Plain state feedback doesn't track; add an integrator.
4. **Assuming good poles mean good margins.** Check the margins separately.

5. **Placing poles you cannot afford.** Worked example 2's gentle $-0.8$ becomes a saturating push if the poles are moved ten times further; always compute the first input.
6. **Using $S_k$-style indexing from memory.** Plain state feedback has no time index: $K$ is one matrix, and $A - BK$ either has the target eigenvalues or it does not — verify by $\det(sI - A + BK)$.
## Limits: what placement does not promise
<!-- bite: dbac8cfb-1cbd-4bdf-8217-f6839aceb9b0 -->

- **Placement is model-exact.** Gains computed from $A$ place the poles of that $A$; model error moves them, with no margin guarantee.
- **Effort and noise grow with distance moved.** Saturation voids the placement entirely.
- **Margins are not part of the method.** Check them separately, which is why LQR (lesson 62) is usually preferred.
- **Full state is required.** Without every state measured, an observer must supply estimates (lesson 56).

## Check your understanding
<!-- bite: 6fffb165-3d43-434a-a3dd-3768b8657861 -->

Try each one before you open the answer.

1. <!-- q: exact id="0b3d7e92" answer="-5" accept="−5" -->
   A plant $\dot{x} = 2x + u$ (unstable) gets state feedback $u = -kx$ with $k = 7$. Where is the closed-loop pole?

   <details><summary>Answer</summary>

   $\dot{x} = (2 - 7)x = -5x$, so the pole is at $-5$. Stable.

   </details>

2. <!-- q: exact id="8c5f1a06" answer="6" -->
   Same plant, $\dot{x} = 2x + u$. What gain $k$ puts the closed-loop pole at $-4$?

   <details><summary>Answer</summary>

   $2 - k = -4$, so $k = 6$.

   </details>

3. <!-- q: gap id="d7a2e4c9" answers="10;7" -->
   $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$. To get the closed-loop polynomial $s^2 + 10s + 12$, you need $k_1 = $ ___ and $k_2 = $ ___.

   <details><summary>Answer</summary>

   $A - BK$ has polynomial $s^2 + (3 + k_2)s + (2 + k_1)$. Matching: $k_2 = 7$, $k_1 = 10$.

   </details>

4. <!-- q: mcq id="1e6b9f43" -->
   Why is LQR usually preferred to pole placement for the same structure $u = -Kx$?

   - [ ] It needs fewer sensors
   - [ ] It doesn't need a model
   - [x] Its gains come from an optimisation that guarantees good margins and weighs effort
   - [ ] It always gives faster poles

   <details><summary>Answer</summary>

   LQR chooses $K$ by trading state error against effort, and the result has guaranteed margins. Pole placement ignores both.

   </details>

5. <!-- q: open id="5a8c3d71" -->
   An engineer places a motor's poles ten times further left than its natural poles. In simulation it's perfect; on the real motor it buzzes and barely follows. Give two likely reasons.

   <details><summary>Answer</summary>

   The large gains demand more torque than the motor can give, so it saturates and the placed poles no longer apply. And the high gains amplify sensor noise, making the actuator buzz and possibly exciting unmodelled modes.

   </details>

## Check your understanding: worked problems
<!-- bite: 68199d0e-e6b4-4ba4-83fb-146ea7eca1e2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="28ee796a" answer="0" -->
   Plant $\dot{x} = -x + u$. What gain $k$ in $u = -kx$ puts the pole at $-1$?

   <details><summary>Answer</summary>

   $-1 - k = -1$ gives $k = \mathbf{0}$: the pole is already there, so the correct feedback is none.

   </details>

2. <!-- q: exact id="ad417f70" answer="18" -->
   $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$. To place $s^2 + 9s + 20$, what is $k_1$?

   <details><summary>Answer</summary>

   Closed-loop constant term: $2 + k_1 = 20$, so $k_1 = \mathbf{18}$ (and $k_2 = 6$).

   </details>

3. <!-- q: exact id="7d9858d8" answer="-5" -->
   Plant $\dot{x} = x + 2u$ with $u = -kx$, $k = 3$. Where is the closed-loop pole?

   <details><summary>Answer</summary>

   Pole $= 1 - 2 \times 3 = \mathbf{-5}$.

   </details>

4. <!-- q: mcq id="a8477324" -->
   Why not place every pole fifty times faster than the plant's natural poles?

   - [ ] The characteristic polynomial stops existing
   - [x] Effort, saturation and noise amplification grow with the gains
   - [ ] Poles must stay on the unit circle
   - [ ] Ackermann's formula forbids it

   <details><summary>Answer</summary>

   Fast poles demand large gains: the actuator saturates and measurement noise is amplified, so the placed poles no longer describe the real loop.

   </details>

5. <!-- q: sketch id="9c5d4abd" -->
   Sketch target poles for a specification of damping ratio 0.707 and settling in about 1 second (real part $-4$), and mark where they sit.

   <details><summary>Answer</summary>

   ![Sketch answer: complex plane with target poles at minus 4 plus 4j and minus 4 minus 4j, on the 45 degree lines for damping ratio 0.707 and on the vertical line at real part minus 4 for settling near 1 second.](images/ct-w32-39-sketch-answer.svg)

   What to check:
   - $\zeta = 0.707$ puts the poles on 45 degree lines from the origin.
   - Settling near 1 s needs $\zeta\omega_n = 4$, so the real part is $-4$.
   - Together: $-4 \pm 4j$, that is $s^2 + 8s + 32$.

   </details>


## Before moving on
<!-- bite: 82cbac99-2eeb-43db-9f90-aae0f9c986f3 -->

You can place poles by hand, choose where to put them, and add integral action. **Next:** [[control-theory/56-observers|56 — Observers]], which estimates the states you can't measure so that state feedback works with real sensors.

## Related
<!-- bite: cdff4695-edd7-48f4-9836-81f64d12800c -->

- Previous: [[control-theory/54-controllability-and-observability|54 — Controllability and Observability]] — controllability is the licence to place.
- [[control-theory/62-lqr|62 — LQR]]: choosing $K$ by optimisation instead.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: a48e2e7a-a2d8-4d59-9d30-cdef7fb81db6 -->

**Level:** Advanced. **Covers:** state feedback, placing poles by coefficient matching, the active suspension example, choosing pole locations, the costs of fast poles, integral action, and the need for the full state.

**Where it sits:** lesson 55 of 88, the second of two on what state feedback can do.

**Source:** `[reference]`, assembled from standard control texts. The simulation and gains are checked in `scripts/diagrams/control_theory.py`.
