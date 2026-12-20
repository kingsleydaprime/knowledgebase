---
id: f3f94552-542c-463c-9980-d19d2809a34d
---

# LQR

Lesson 61 solved one optimal control problem at a time — what if the horizon never ends and the answer is a feedback rule?

## Before you start
<!-- bite: e43bf3dd-8fb9-4b3e-ab25-092a272e871f -->

You should have read [[control-theory/60-optimal-control-3|60 — Optimal Control 3: The Discrete Riccati Equation]] and [[control-theory/61-optimal-control-4|61 — Optimal Control 4: Continuous Time and the Euler–Lagrange Equations]], and know what pole placement does ([[control-theory/55-pole-placement|55 — Pole Placement]]).

After this lesson you will be able to:

1. write the infinite-horizon LQR cost and its solution, $K = R^{-1}B^TP$ with the algebraic Riccati equation;
2. solve a scalar LQR by hand;
3. choose $Q$ and $R$ with Bryson's rule and tune their ratio;
4. say why LQR beats pole placement, including its guaranteed margins.

## What LQR is
<!-- bite: 2c590a14-b012-4626-ba2f-a57392e90cd4 -->

Lessons 58 to 61 built optimal control from the ground up, over a fixed horizon. Now let the horizon go to infinity, keep the plant linear and the cost quadratic, and the answer becomes the most-used modern controller:

$$J = \int_0^\infty \left(\mathbf{x}^TQ\mathbf{x} + \mathbf{u}^TR\mathbf{u}\right)dt$$

1. $\mathbf{x}^TQ\mathbf{x}$ is a **penalty on state error**: "being off target is bad".
2. $\mathbf{u}^TR\mathbf{u}$ is a **penalty on effort**: "actuation costs fuel, wear and heat".

Pole placement asked "where do I want the poles?", which on a 12-state drone is twelve numbers to guess. LQR asks "what do I care about, and what will I pay?", and **$Q$ and $R$ mean something physical** in a way pole locations don't. "Position error matters ten times more than speed error, and I have limited torque" is a sentence an engineer can say with confidence.

## Seeing the two penalties
<!-- bite: cd24f3ec-dd5f-43b6-84ef-9ea9afc78e38 -->

![The car starting 1 m/s off target, controlled with the gain found below. Left: the speed error dies as e^-t, and Q x² summed over time is the shaded area, 0.499. Right: the force starts at 951 N and dies the same way, and R u² summed over time is 0.452. The total, 0.951, is the cost J.](images/sweep-lqr-areas.svg)

The two parts of $J$ as areas, for the car starting 1 m/s off target with the gain found below. On the left is the error penalty: $Qx^2$ over time, with area 0.499. On the right is the effort penalty: $Ru^2$ over time, with area 0.452. The force starts at 951 N.

$J$ is the two areas added, 0.951. A stronger controller would shrink the left area and grow the right one. LQR finds the split that makes the total smallest.

## Think of it like this
<!-- bite: 7f9fe591-334f-4a16-a045-848284ddcb71 -->

You're teaching someone to park a car. You could tell them exactly how far to turn the wheel at every moment (pole placement). Or you could just say "end up close to the kerb, but don't yank the wheel", and let them work out the moves. LQR is the second way: you state the priorities, and the maths finds the best steering rule.

**Where the analogy stops working.** A learner driver adapts as they go. LQR computes its rule once, from the model, so if the model is wrong the rule is wrong, faithfully.

## Terms used in LQR
<!-- bite: 00ba0926-b1f0-47bc-98ec-3546f347ca25 -->

1. **Linear Quadratic Regulator (LQR)**: This is the feedback controller $\mathbf{u} = -K\mathbf{x}$ that minimises a quadratic cost on state and effort over an infinite horizon, for a linear plant.
2. **Algebraic Riccati equation**: This is the steady-state equation $A^TP + PA - PBR^{-1}B^TP + Q = 0$ whose positive solution $P$ gives the gain $K = R^{-1}B^TP$. It is lesson 60's backward sweep, frozen.
3. **Bryson's rule**: This is the starting choice $q_i = 1/(\text{largest acceptable } x_i)^2$ and $r_j = 1/(\text{largest acceptable } u_j)^2$, so each variable at its acceptable limit contributes about 1 to the cost.
4. **Weight matrices $Q$ and $R$**: $Q$ prices state error and $R$ prices control effort. Only their ratio matters: doubling both changes nothing.

## The LQR solution
<!-- bite: 783a0038-5286-4f8f-8b44-9aee7fe31f01 -->

The answer is linear state feedback, the same structure as pole placement, with $K$ computed rather than chosen:

$$\mathbf{u} = -K\mathbf{x}, \qquad K = R^{-1}B^TP$$

where $P$ solves the **algebraic Riccati equation**:

$$A^TP + PA - PBR^{-1}B^TP + Q = 0$$

This is the continuous, steady-state version of lesson 60's backward sweep: with an infinite horizon, the sweep has settled, so $\dot{P} = 0$. And the minimum cost from state $\mathbf{x}_0$ is $\tfrac12\mathbf{x}_0^TP\mathbf{x}_0$ (or $\mathbf{x}_0^TP\mathbf{x}_0$ without the $\tfrac12$ in $J$).

In code it's one line, `K = lqr(A, B, Q, R)`, and the solver is reliable. **You don't solve it by hand** beyond one or two states; the effort goes into choosing the weights.

## Seeing where the algebraic equation comes from
<!-- bite: f425e258-9691-4fe8-87c6-43e567ef8d99 -->

![The continuous Riccati equation for the car run backwards from the end of a 10 s horizon, P = 0 at t = 10. Within about 2 s of the end it settles at 0.951 and stays flat back to the start. The flat value solves the algebraic equation, and the gain is K = 1000 P = 951.](images/sweep-lqr-sweep.svg)

Lesson 60's backward sweep, in continuous time, for the car. Give it a 10 s horizon with no end weight, so $P = 0$ at $t = 10$, and run the Riccati equation backwards. Within about 2 s of the end, $P$ has settled at 0.951, and it stays flat all the way back to the start.

An infinite horizon just means you're always on the flat part. There $\dot{P} = 0$, and the differential equation becomes the algebraic one above.

## A scalar LQR on the car
<!-- bite: 7ada4924-1b35-4e4d-a896-781cb5dd7e35 -->

One state, so the algebraic Riccati equation is a quadratic you can solve. The car is $\dot{v} = -0.05v + 0.001u$, so $A = -0.05$ and $B = 0.001$. Choose the weights with Bryson's rule (next section): 1 m/s of error is acceptable and so is 1000 N of force, giving $Q = 1/1^2 = 1$ and $R = 1/1000^2 = 10^{-6}$.

The Riccati equation becomes $2AP - P^2B^2/R + Q = 0$:

$$-0.1P - P^2 + 1 = 0 \quad\Rightarrow\quad P = \frac{-0.1 + \sqrt{0.01 + 4}}{2} = 0.951$$

(taking the positive root, since $P$ must be positive). Then $K = R^{-1}BP = 10^6 \times 0.001 \times 0.951 = 951$ N per m/s. The closed-loop pole is $A - BK = -0.05 - 0.951 = -1.00$ rad/s: the car now settles in about 4 s instead of 80, and a 1 m/s error asks for 951 N, right at the "acceptable" level we chose.

## Seeing the car under LQR
<!-- bite: 06a770df-a551-48ad-a987-a6b7aebeef45 -->

![The car starting 1 m/s off target. Left: on its own the error decays slowly, still 0.61 m/s after 10 s and within 2 percent only after 78 s; with LQR, pole at -1.00, it is within 2 percent in 3.9 s. Right: the force starts at 951 N and fades with the error.](images/sweep-lqr-car-response.svg)

The design on the car, starting 1 m/s off. On its own (grey), the error fades with a 20 s time constant: still 0.61 m/s after 10 s, and within 2% only after 78 s. With LQR (purple), the pole at $-1.00$ gets it within 2% in 3.9 s.

On the right is the price: 951 N at the start, fading as the error does. That's the "1000 N is acceptable" from Bryson's rule, spent where it was budgeted.

## Choosing Q and R
<!-- bite: 51d877bb-ebc6-4e87-b5d4-ff4990781d65 -->

The actual design work. **Start diagonal**: $Q = \text{diag}(q_1, \ldots, q_n)$, $R = \text{diag}(r_1, \ldots, r_m)$. Cross terms are rarely needed.

**Bryson's rule** is the standard starting point, and it fixes the units problem:

$$q_i = \frac{1}{(\text{largest acceptable } x_i)^2}, \qquad r_j = \frac{1}{(\text{largest acceptable } u_j)^2}$$

Each term then contributes about 1 when its variable is at its acceptable limit, so states in radians and states in metres become comparable. Without it, a badly scaled $Q$ silently ignores whichever state has small numbers.

**Then tune the ratio.** Only $Q$ relative to $R$ matters; scaling both by the same number changes nothing.

1. **$Q$ up relative to $R$**: tighter, faster, more effort, more noise passed to the actuator.
2. **$R$ up relative to $Q$**: gentler, slower, less effort, more robust.

## Seeing the ratio knob
<!-- bite: 47d2539d-0bdf-474c-8a4d-458875a2627d -->

![The car starting 1 m/s off, with Q = 1 and three values of R. R = 10^-5: gain 270, pole -0.32, slow and gentle. R = 10^-6, Bryson: gain 951, pole -1.00. R = 10^-7: gain 3113, pole -3.16, fast but asking for 3113 N at once.](images/sweep-lqr-tradeoff.svg)

Keep $Q = 1$ and turn $R$. At $R = 10^{-5}$ (blue) effort is expensive: the gain is 270 and the error takes about 12 s to settle. At $R = 10^{-7}$ (red) effort is cheap: the gain is 3113, the error is gone in about 1.3 s, and the motor is asked for 3113 N at once.

Each tenfold cut in $R$ buys about three times the speed, for about three times the force. Bryson's rule ($R = 10^{-6}$, purple) is just a sensible place to start.

## The tuning loop
<!-- bite: f8179454-3f5c-4d56-bd2e-2832928f95b2 -->

The workflow that works: Bryson's rule, simulate, then ask. Is the actuator saturating? Raise $R$. Too slow? Raise $Q$. Repeat.

Remember this one: **always check the control signal**, not just the state. An LQR design that looks perfect while demanding three times the available torque is not a design.

Two facts people miss:

1. **LQR is stable by construction** whenever $(A, B)$ is stabilisable and $(A, Q^{1/2})$ is detectable (lesson 54). For any positive weights, you can't accidentally design an unstable LQR.
2. **"Optimal" means optimal for that cost.** If the response is bad, the cost is wrong, not the solver. LQR faithfully turns a statement of priorities into a controller; bad priorities give a bad controller.

## Why it beats pole placement
<!-- bite: e464db93-af83-4e1e-af15-786116d5f43b -->

| | Pole placement | LQR |
| --- | --- | --- |
| Tuning knobs | $n$ pole locations | $Q$, $R$, physically meaningful |
| Many inputs | $K$ not unique, awkward | natural, one answer |
| Control effort | ignored | explicitly penalised |
| Stability | yours to ensure | guaranteed |
| Margins | none promised | GM ∞ upward, 0.5 downward, PM ≥ 60° |

That last row is the striking result. **Every LQR state-feedback design has an infinite upward gain margin, can lose half its gain, and has at least 60° of phase margin**, automatically (lesson 43). That's exactly what pole placement fails to provide. It's why LQR is usually the better way to *do* pole placement: tune $Q$ and $R$, and the poles land somewhere sensible on their own.

## Worked example 1: an unstable scalar plant
<!-- bite: 7cef45f9-781b-40ee-acce-b14cd77fa2cf -->

In words first: the plant runs away on its own, so the gain must first bring it back, then settle it.

**Formula.** Scalar CARE: $2AP - P^2B^2/R + Q = 0$, positive root. Then $K = BP/R$ and the closed-loop pole is $A - BK$.

**Knowns:** $\dot{x} = 2x + u$ ($A = 2$, $B = 1$), $Q = 3$, $R = 1$.

**Want:** $P$, $K$ and the closed-loop pole $= ?$

## Worked example 1 continued: an unstable scalar plant
<!-- bite: 2c4102f9-2b27-414c-af2c-90c09399652c -->

**Put in the values:** $4P - P^2 + 3 = 0$, so $P = 2 + \sqrt{7} = \mathbf{4.646}$ (positive root). $K = \mathbf{4.646}$ and the pole is $2 - 4.646 = \mathbf{-2.646}$. From $x_0 = 1$ the control starts at $u = -4.65$ and the error decays like $e^{-2.646t}$ — the unstable plant is now the fastest-decaying thing in the lesson.

![Unstable scalar plant starting at 1 with LQR gain 4.646, pole minus 2.646, state decaying and control starting at minus 4.65.](images/ct-w33-46-we1-unstable-scalar.svg)

## Worked example 2: the double integrator, solved exactly
<!-- bite: 673279aa-66e3-48bc-bbf4-598825212b10 -->

In words first: position and velocity errors both priced equally, effort priced at 1 — the answer turns out to have a closed form.

**Formula.** $K = R^{-1}B^TP$ with $P$ from the matrix CARE; for the double integrator the solution is worth deriving once.

**Knowns:** $A = \begin{bmatrix}0 & 1\\0 & 0\end{bmatrix}$, $B = \begin{bmatrix}0\\1\end{bmatrix}$, $Q = I$, $R = 1$.

**Want:** $P$, $K$ and the closed-loop poles $= ?$

## Worked example 2 continued: the double integrator, solved exactly
<!-- bite: afd22862-3d0f-4f0e-aa01-7235041e0feb -->

**Put in the values:** $P = \begin{bmatrix}\sqrt{3} & 1\\1 & \sqrt{3}\end{bmatrix}$, so $K = [1,\ \mathbf{1.732}]$ and $\mathbf{u} = -x_1 - 1.732x_2$: push against both the position error and the velocity error. The closed-loop matrix $\begin{bmatrix}0 & 1\\-1 & -1.732\end{bmatrix}$ has poles $\mathbf{-0.866 \pm 0.5j}$ — a damped spiral, which is exactly the sweet spot between sluggish and oscillatory.

![Double integrator phase portrait under LQR with gain vector (1, 1.732) and trajectories spiralling into the origin.](images/ct-w33-46-we2-double-integrator.svg)

## Worked example 3: pricing three candidate gains
<!-- bite: deb90d48-fa80-47bc-a86c-79b8a0315056 -->

In words first: LQR does not just find a gain, it proves every other gain costs more.

**Formula.** For $\dot{x} = -Kx$ from $x_0$ with cost $\int_0^\infty (x^2 + RK^2x^2)\,dt$: $J(K) = \dfrac{(Q + RK^2)x_0^2}{2K}$ for the integrator below.

**Knowns:** integrator $\dot{x} = u$, $Q = R = 1$, $x_0 = 1$. Candidates $K = 1, 2, 4$.

**Want:** $J$ for each candidate $= ?$

## Worked example 3 continued: pricing three candidate gains
<!-- bite: 2b5a0332-cd67-43d7-b684-77d72b7f9550 -->

**Put in the values:** $J(1) = (1+1)/2 = \mathbf{1.00}$; $J(2) = (1+4)/4 = \mathbf{1.25}$; $J(4) = (1+16)/8 = \mathbf{2.125}$. The optimal $K = 1$ (from $P = \sqrt{Q/R} = 1$) is cheapest, but the lesson is the shape: timid and greedy both pay. $K = 4$ finishes four times faster and pays more than double.

![Bar chart of costs 1.00, 1.25 and 2.125 for candidate gains 1, 2 and 4, with gain 1 cheapest.](images/ct-w33-46-we3-candidate-costs.svg)

## Worked example 4: cheap effort against dear effort
<!-- bite: b9f8b7e5-1886-411a-a889-194752aaa32d -->

In words first: the same plant, the same starting error — only the price of effort changes.

**Formula.** Integrator CARE: $-P^2/R + Q = 0$, so $K = \sqrt{Q/R}$ and the pole is $-K$.

**Knowns:** $\dot{x} = u$, $Q = 1$, $x_0 = 2$. Case A: $R = 0.25$. Case B: $R = 4$.

**Want:** both gains, poles and initial controls $= ?$

## Worked example 4 continued: cheap effort against dear effort
<!-- bite: 5ae89e59-c183-4b66-9d8b-798735acb1ed -->

**Put in the values:** Case A: $K = \sqrt{1/0.25} = \mathbf{2}$, pole $-2$, $u(0) = -2 \times 2 = \mathbf{-4}$. Case B: $K = \sqrt{1/4} = \mathbf{0.5}$, pole $-0.5$, $u(0) = \mathbf{-1}$. Sixteen times the effort price buys a quarter of the speed and a quarter of the first push. That trade, not the algebra, is the design.

![Two decays from 2 metres per second error with pole minus 2 under cheap effort and pole minus 0.5 under dear effort.](images/ct-w33-46-we4-ratio.svg)

## Runnable check: the unstable scalar LQR, simulated
<!-- bite: 303c9bf6-2c1d-42ae-8891-d854bf882b75 -->

Worked example 1 solved exactly, then stepped forward half a second at a time. Save as `lqr_scalar.py` and run `python3 lqr_scalar.py` from the folder containing it:

```python
import math
# Scalar unstable LQR (WE1: A=2, B=1, Q=3, R=1) solved and simulated.
P = 2 + math.sqrt(7)          # positive root of 4P - P^2 + 3 = 0
K = P                         # K = B*P/R
print(f"P={P:.3f} K={K:.3f} pole={2-K:.3f}")
x = 1.0
for k in range(6):
    print(f"t={k*0.5:.1f} x={x:.3f} u={-K*x:.3f}")
    x *= math.exp((2-K)*0.5)  # exact decay over half a second
```

You should see:

```text
P=4.646 K=4.646 pole=-2.646
t=0.0 x=1.000 u=-4.646
t=0.5 x=0.266 u=-1.237
t=1.0 x=0.071 u=-0.330
t=1.5 x=0.019 u=-0.088
t=2.0 x=0.005 u=-0.023
t=2.5 x=0.001 u=-0.006
```

The decay matches $e^{-2.646t}$ and the first push is the $u(0) = -4.65$ of the picture — hand algebra and simulation agree.

## Common pitfalls
<!-- bite: f779bcfc-2119-47f4-9174-e229e4b3919f -->

1. **Taking the negative root of the Riccati equation.** $P$ must be positive (definite).
2. **Unscaled weights.** Use Bryson's rule, or small-valued states get ignored.
3. **Tuning $Q$ and $R$ both upward.** Only their ratio matters.
4. **Ignoring the control signal.** Check it every time.

## Common pitfalls continued: scales and costs
<!-- bite: e21d9a5d-4a68-4613-8087-43395507ed34 -->

5. **Scaling $Q$ and $R$ together.** Multiplying both by 10 changes nothing (the gain is a ratio), yet it is the commonest first "fix" when a design feels wrong.
6. **Forgetting the half.** Some texts write $J$ with a $\tfrac12$ in front. The gain $K$ is unchanged, but $P$ and the quoted minimum cost halve — compare conventions before comparing numbers.

## Limits: optimal for the stated cost, blind to limits
<!-- bite: 1cec11aa-e836-4c8e-b744-5d0f69f18728 -->

- **The actuator must be able to deliver $u$.** LQR penalises effort but never forbids it; a design asking for more than the motor has is a wish, not a controller (lesson 63's MPC exists for this).
- **Margins belong to full-state feedback.** The guaranteed margins hold for the loop $\mathbf{u} = -K\mathbf{x}$ with true state; insert an observer and they can vanish (next lesson).
- **Weights are judgement.** Bryson's rule starts the tuning; it cannot tell you what error is actually worth. A faithful optimum of the wrong cost is still the wrong controller.

## Check your understanding
<!-- bite: 77bcef9c-64d5-47c4-9bae-2763ce06d127 -->

Try each one before you open the answer.

1. <!-- q: exact id="9a2c7e14" answer="0.0004" accept="4e-4|4×10^-4" -->
   By Bryson's rule, a state that may be off by at most 50 should get what weight $q$?

   <details><summary>Answer</summary>

   $q = 1/50^2 = 1/2500 = 0.0004$.

   </details>

2. <!-- q: exact id="d3f6b081" answer="1.4142" sigfigs="3" -->
   A scalar plant $\dot{x} = u$ ($A = 0$, $B = 1$) has $Q = 2$, $R = 1$. The algebraic Riccati equation is $-P^2 + 2 = 0$. What is the LQR gain $K = BP/R$?

   <details><summary>Answer</summary>

   $P = \sqrt2 = 1.414$ (positive root), so $K = 1.414$.

   </details>

3. <!-- q: exact id="4e81c5a9" answer="-2.236" accept="−2.236" sigfigs="3" -->
   A scalar plant $\dot{x} = x + u$ ($A = 1$, $B = 1$) has $Q = 4$, $R = 1$. The algebraic Riccati equation $2P - P^2 + 4 = 0$ gives $P = 1 + \sqrt5$. Where is the closed-loop pole $A - BK$?

   <details><summary>Answer</summary>

   $K = P = 3.236$, so $A - K = 1 - 3.236 = -2.236$. The unstable plant is now stable, as LQR guarantees.

   </details>

4. <!-- q: mcq id="7b0e3d62" -->
   An LQR design keeps saturating the motor. What should you change first?

   - [x] Increase $R$ relative to $Q$
   - [ ] Increase $Q$ relative to $R$
   - [ ] Multiply both $Q$ and $R$ by 10
   - [ ] Switch to pole placement

   <details><summary>Answer</summary>

   Raising $R$ makes effort more expensive, so the controller asks for less. Scaling both changes nothing.

   </details>

5. <!-- q: open id="c61f8a27" -->
   Give two advantages of LQR over pole placement for a drone with four motors and twelve states.

   <details><summary>Answer</summary>

   You tune a few physically meaningful weights instead of guessing twelve pole locations, and with four inputs the gain matrix comes out unique instead of needing extra choices. It also penalises motor effort, is stable by construction, and comes with guaranteed margins (infinite upward gain margin, at least 60° phase margin).

   </details>

## Check your understanding: worked problems
<!-- bite: 967f0b55-df63-4c25-bb68-82889bd37937 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="9b7c8549" answer="2" -->
   A scalar plant $\dot{x} = 2u$ ($A = 0$, $B = 2$) has $Q = 8$, $R = 2$. The CARE is $-2P^2 + 8 = 0$. What is the LQR gain $K = BP/R$?

   <details><summary>Answer</summary>

   $P = 2$ (positive root), so $K = 2 \times 2/2 = \mathbf{2}$.

   </details>

2. <!-- q: exact id="8ab40662" answer="-2" -->
   A scalar plant $\dot{x} = -x + u$ ($A = -1$, $B = 1$) has $Q = 3$, $R = 1$. The CARE $-2P - P^2 + 3 = 0$ gives $P = 1$. Where is the closed-loop pole $A - BK$?

   <details><summary>Answer</summary>

   $K = 1$, so the pole is $-1 - 1 = \mathbf{-2}$.

   </details>

3. <!-- q: exact id="e49c3523" answer="0.000025" accept="2.5e-5" -->
   By Bryson's rule, an actuator that may deliver at most 200 N should get what weight $r$?

   <details><summary>Answer</summary>

   $r = 1/200^2 = 1/40000 = \mathbf{2.5 \times 10^{-5}}$.

   </details>

4. <!-- q: exact id="f66bb5ef" answer="6.667" sigfigs="3" -->
   For the integrator $\dot{x} = u$ with $Q = R = 1$ and gain $K = 3$ (not optimal), the cost from $x_0 = 2$ is $J = (1 + K^2)x_0^2/(2K)$. What is $J$?

   <details><summary>Answer</summary>

   $J = (1 + 9) \times 4/6 = \mathbf{6.67}$ — dearer than the optimal gain would charge.

   </details>

5. <!-- q: mcq id="91d3c307" -->
   You double both $Q$ and $R$ in an LQR design. What happens to $K$?

   - [ ] It doubles
   - [x] Nothing: only the ratio $Q/R$ matters
   - [ ] It halves
   - [ ] The stable design goes unstable

   <details><summary>Answer</summary>

   $K = R^{-1}B^TP$ depends on $Q$ and $R$ only through their ratio; scaling both leaves the CARE solution scaled and $K$ unchanged.

   </details>

## Before moving on
<!-- bite: d4d8ff2e-c97d-4ea3-aebf-b3b692bf34d6 -->

You can solve a scalar LQR, choose weights with Bryson's rule, and explain the guaranteed margins. **Next:** [[control-theory/63-lqg-and-mpc|63 — LQG and MPC]], where adding a Kalman filter quietly destroys those margins, and model predictive control adds the one thing LQR can't handle: limits.

## Related
<!-- bite: c3f6ffad-fcb4-4623-9760-dafa25052c91 -->
- Previous: [[control-theory/61-optimal-control-4|61 — Optimal Control 4: Continuous Time and the Euler–Lagrange Equations]] — worked example 4 here is its suspension test priced by the steady-state equation.


- [[control-theory/55-pole-placement|55 — Pole Placement]]: the alternative way to choose $K$.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 5e1c3d3c-af5e-4e9a-b4d3-a7a52dd1cbec -->

**Level:** Advanced. **Covers:** the infinite-horizon LQR, the algebraic Riccati equation, a scalar LQR on the car, Bryson's rule and tuning, stability by construction, and the guaranteed margins.

It carries four formula-first worked examples (an unstable scalar plant, the double integrator solved exactly, three candidate gains priced, and the effort-price trade), each pictured, plus a runnable simulation check.

**Where it sits:** lesson 62 of 88, the first of two on modern optimal controllers, after the four optimal-control lessons.

**Source:** `[reference]`, assembled from standard control texts. Numbers checked in `scripts/diagrams/control_theory.py`.
