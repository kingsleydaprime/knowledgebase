---
id: 1cdb9566-ae05-482f-9374-f7aa944933fe
---

# Optimal Control 3: The Discrete Riccati Equation

Lesson 59 planned inputs in advance, open loop — how do you turn that plan into feedback that still works when the state is knocked off course?

## Before you start
<!-- bite: ef6d0e42-fa87-4429-896d-8a8ac2ec09f3 -->

You should have read [[control-theory/59-optimal-control-2|59 — Optimal Control 2: Minimum-Energy Control and Deadbeat]], and be comfortable with the state, costate and stationarity equations.

After this lesson you will be able to:

1. explain the sweep idea, $\lambda_k = S_kx_k$, and why it turns a two-point problem into a one-way calculation;
2. run the discrete Riccati equation backwards by hand for a scalar plant;
3. compute the optimal gains, the trajectory and the cost-to-go at every step;
4. find the steady-state gain, and use the Lyapunov equation to price a fixed gain.

## What the Riccati equation does
<!-- bite: 7a9cbc7d-15eb-4231-babb-c3bd05f25179 -->

Lesson 59 produced an **open-loop** plan: a list of inputs worked out in advance. If a gust of wind knocks the state off course at step 2, the plan doesn't notice. We want **feedback**: the best input as a function of where the state actually is.

The problem is the **linear quadratic regulator** over a finite horizon:

$$x_{k+1} = Ax_k + Bu_k, \qquad J = \tfrac12x_N^TS_Nx_N + \tfrac12\sum_{k=0}^{N-1}\big(x_k^TQx_k + u_k^TRu_k\big)$$

The final state is free, but penalised by $S_N$. The recipe gives the costate equation $\lambda_k = Qx_k + A^T\lambda_{k+1}$, stationarity $u_k = -R^{-1}B^T\lambda_{k+1}$, and the end condition $\lambda_N = S_Nx_N$.

## Seeing plan against feedback
<!-- bite: f8d43899-8d87-449a-aa87-f8b954ac823c -->

![The runaway plant from 3, with a gust adding 1 to the state at step 3. Grey dashed: the undisturbed plan reaching 0. Red: lesson 59's list of inputs played back after the gust, ending at 4. Green: the best input worked out from wherever the state actually is, absorbing the gust and ending at exactly 0.](images/sweep-plan-vs-feedback.svg)

Lesson 59's plant and plan, with a gust that adds 1 to the state at step 3. In red, the original list of inputs is played back as planned. They don't know about the gust, so the extra 1 doubles twice and the state ends at 4 instead of 0.

In green, the input is worked out fresh at each step from where the state really is. With no gust it gives exactly the same inputs as the plan. With the gust it absorbs the extra 1 and still finishes at 0. That's what feedback buys, and the Riccati equation is how to get it cheaply.

## Think of it like this
<!-- bite: 675b745b-317a-441d-9efe-e582a5634b19 -->

A satnav doesn't store one route from your house. It stores, for *every* junction, which way to turn from there. Get lost, take a wrong turn, and it still knows what to do, because the answer depends only on where you are now. The Riccati equation builds that "from here, do this" table, starting from the destination and working back.

**Where the analogy stops working.** A satnav's table is huge. For a linear plant with a quadratic cost, the whole table collapses to one gain matrix per step, because the best input is always just a multiple of the state.

## Terms used in the Riccati equation
<!-- bite: 666d763f-23a2-4c87-91e3-42b7547cc717 -->

1. **Linear quadratic regulator**: This is also known as **LQR**. It is the finite-horizon quadratic-cost problem whose solution is $u_k = -K_kx_k$.
2. **Riccati equation**: This is the backward recursion for $S_k$. It starts at $S_N$ and needs no state.
3. **Cost-to-go**: This is $J_k^* = \tfrac12x_k^TS_kx_k$, the best cost still to pay from step $k$. $S_k$ is its price matrix.
4. **Algebraic Riccati equation**: This is the steady discrete equation $S$ satisfies on a long horizon, giving the constant infinite-horizon gain.
5. **Lyapunov equation**: This prices a fixed gain: $S_k = A_c^TS_{k+1}A_c + Q + K^TRK$ with no optimisation inside.
## The sweep: guess the costate
<!-- bite: d6cff5ea-26db-4104-8ee5-d08d27fae9ac -->

Look at the end condition: $\lambda_N = S_Nx_N$, a matrix times the state. Guess that this holds at *every* step:

$$\lambda_k = S_kx_k$$

Put the guess into the equations. Stationarity gives $u_k = -R^{-1}B^TS_{k+1}x_{k+1}$, and with $x_{k+1} = Ax_k + Bu_k$, solving for $u_k$:

$$u_k = -K_kx_k, \qquad K_k = (B^TS_{k+1}B + R)^{-1}B^TS_{k+1}A$$

Then the costate equation, $S_kx_k = Qx_k + A^TS_{k+1}x_{k+1}$, holds for every $x_k$ only if

$$S_k = A^T\big[S_{k+1} - S_{k+1}B(B^TS_{k+1}B + R)^{-1}B^TS_{k+1}\big]A + Q$$

That's the **discrete Riccati equation**. It starts at $S_N$ and runs **backwards**, using no state at all. So the two-point problem splits in two one-way jobs: sweep $S$ and $K$ backwards once, offline; then run the plant forwards with $u_k = -K_kx_k$.

## Seeing the two one-way jobs
<!-- bite: 643ed593-0858-4b55-b2ea-e6437fcb311c -->

![Two rows. Top, offline and backwards: S_N, then S4 down to S0, from the Riccati equation, giving a gain K_k at every step and needing no state. Bottom, live and forwards: x0 to x_N, each step using u_k = -K_k x_k.](images/sweep-riccati-sweep.svg)

The trick, drawn as two rows. Before the guess, $x$ ran forwards and $\lambda$ ran backwards, and each needed the other. After it, the backward job (top row) needs no state at all. Start at $S_N$, step the Riccati equation back to $S_0$, and keep the gain $K_k$ from each step.

The forward job (bottom row) then just runs the plant, using the stored gain at each step. The hard two-way problem has become two easy one-way passes.

## The cost-to-go
<!-- bite: 4d047548-63f8-4c46-93f0-cf0673004211 -->

The matrix $S_k$ has a meaning of its own: the best cost still to pay, from step $k$ onwards, starting at $x_k$, is

$$J_k^* = \tfrac12x_k^TS_kx_k$$

So $S_k$ is the price of being at a given state with $N - k$ steps left. The everyday picture's price tags, made exact.

## Seeing the cost-to-go
<!-- bite: 778c59ba-2df8-4742-a4cf-66fae998523f -->

![For x(k+1) = x(k) + u(k) with Q = R = 1 and no end weight, each parabola is S x²/2, the best cost still to pay from state x. With 0 steps left it is 0, then S = 1, 1.5, 1.6 and 1.615 as more steps remain. Dots: the cost actually paid from x = 2 using the gains, landing on the parabolas.](images/sweep-cost-to-go.svg)

A simple plant, $x_{k+1} = x_k + u_k$ with $Q = R = 1$ and no end weight, to show what $S_k$ means. Each parabola is $\tfrac12S_kx^2$, the best cost still to pay from state $x$. With no steps left there's nothing more to pay. With one step left $S = 1$, then 1.5, 1.6 and 1.615.

The dots check it. Start at $x = 2$, play the gains to the end and add up what you actually pay: the total lands on the parabola every time. Far from the end the parabolas stop changing, which the worked problem below shows too.

## The worked problem: the setup
<!-- bite: ca31efa4-e57b-4ab6-9d10-8eaaf40dfde1 -->

Lewis problem 2.2-4c, on the same runaway plant as lesson 59:

$$x_{k+1} = 2x_k + u_k, \qquad J_0 = 5x_5^2 + \tfrac12\sum_{k=0}^{4}\big(x_k^2 + u_k^2\big)$$

Match the form: $A = 2$, $B = 1$, $Q = 1$, $R = 1$, and $\tfrac12S_5x_5^2 = 5x_5^2$ gives $S_5 = 10$. For one state, the Riccati equation and gain simplify to

$$S_k = \frac{4S_{k+1}}{S_{k+1} + 1} + 1, \qquad K_k = \frac{2S_{k+1}}{S_{k+1} + 1}$$

## Seeing the sweep settle
<!-- bite: 88172efa-ed24-4429-b3c1-270725545364 -->

![The Riccati step S -> 4S/(S + 1) + 1 as a curve, with the line S(k) = S(k+1). Starting at S5 = 10, the orange staircase goes to the curve, across to the line and up again: 4.636, 4.290, closing in on the crossing at 2 + sqrt 5 = 4.236.](images/sweep-riccati-cobweb.svg)

The scalar Riccati step drawn as a curve, $S_k$ against $S_{k+1}$, with the line $S_k = S_{k+1}$. Start at $S_5 = 10$. Go up to the curve to get $S_4 = 4.636$, across to the line to reuse it, then up again for $S_3 = 4.290$. The staircase closes in on the crossing at 4.236, where the step gives back the same $S$.

## The worked problem: the backward sweep
<!-- bite: 37133d70-99c8-42ac-ace3-0185d938890f -->

Start at $S_5 = 10$:

1. $K_4 = 20/11 = 1.818$, and $S_4 = 40/11 + 1 = 4.636$.
2. $K_3 = 9.273/5.636 = 1.645$, and $S_3 = 4.290$.
3. $K_2 = 1.622$, $S_2 = 4.244$.
4. $K_1 = 1.619$, $S_1 = 4.237$.
5. $K_0 = 1.618$, $S_0 = 4.236$.

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| $S_k$ | 4.236 | 4.237 | 4.244 | 4.290 | 4.636 | 10 |
| $K_k$ | 1.618 | 1.619 | 1.622 | 1.645 | 1.818 | |

$S$ shrinks from the heavy end weight and settles almost at once. Far from the end, the problem looks the same at every step, so the gain stops changing.

## The worked problem: running it forwards
<!-- bite: 20b26a0c-ac72-4c1d-bea7-11c9c2612067 -->

Now run the plant from $x_0 = 3$ with $u_k = -K_kx_k$, so $x_{k+1} = (2 - K_k)x_k$:

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| $x_k$ | 3 | 1.146 | 0.437 | 0.165 | 0.059 | 0.011 |
| $u_k$ | −4.854 | −1.854 | −0.709 | −0.272 | −0.107 | |
| $J_k^*$ | 19.06 | 2.78 | 0.405 | 0.059 | 0.008 | 0.0006 |

Check: adding up $5x_5^2 + \tfrac12\sum(x_k^2 + u_k^2)$ directly gives 19.063, the same as $J_0^* = \tfrac12 \times 4.236 \times 3^2$. The Riccati price was right.

![The worked LQ problem: the Riccati value S(k) falls from 10 at step 5 to about 4.24 and stays flat going back, while the state, controlled with the gains K(k), falls from 3 to 1.15, 0.44, 0.17, 0.06 and 0.01.](images/ct-oc-riccati.svg)

## The steady state, and a surprise
<!-- bite: af7d5e99-4397-4e40-8334-9ebf6a583c12 -->

If $S$ stops changing, then $S = 4S/(S+1) + 1$, which rearranges to $S^2 - 4S - 1 = 0$:

$$S = 2 + \sqrt5 = 4.236, \qquad K = \frac{2S}{S+1} = \frac{1 + \sqrt5}{2} = 1.618$$

The steady gain is the **golden ratio**. It's a coincidence of these particular numbers, but a memorable one. The closed-loop pole is $2 - 1.618 = 0.382$, well inside the unit circle: the feedback has tamed a plant that doubled every step. This steady equation is the **algebraic Riccati equation**, and it gives the infinite-horizon LQR of lesson 62.

## Pricing a fixed gain: the Lyapunov equation
<!-- bite: be17d99d-29a0-48c6-94ec-3a367f497831 -->

Sometimes the gain is fixed, say a constant $K$ you already chose, and you just want its cost. With $u_k = -Kx_k$ the closed loop is $A_c = A - BK$, and the cost-to-go matrix obeys

$$S_k = A_c^TS_{k+1}A_c + Q + K^TRK$$

That's the discrete **Lyapunov equation**: the Riccati equation with no optimisation in it. Its steady version, $S = A_c^TSA_c + Q'$, has a unique solution exactly when $A_c$ is stable. Lesson 76 meets its continuous-time twin as a stability test. Lewis problem 2.2-2 asks you to solve one by hand; see the [[control-theory/optimal-control-problem-bank|problem bank]].

The Riccati update can also be written in the **Joseph-stabilised** form, which keeps $S$ symmetric and positive despite rounding (Lewis problem 2.2-3). The same trick appears in the Kalman filter (lesson 57), because the filter's covariance obeys the dual Riccati equation.

## Seeing fixed gains priced
<!-- bite: 8e5d1cea-037e-41f8-b863-954ca0ff58e6 -->

![For x(k+1) = 2x(k) + u(k) with Q = R = 1, the cost of each constant gain K between 1 and 3, S = (1 + K²)/(1 - (2 - K)²) from the Lyapunov equation. Deadbeat, K = 2, costs 5; K = 1.5 costs 4.33; the lowest point is K = 1.618, S = 4.236, the Riccati answer.](images/sweep-lyap-price.svg)

The Lyapunov equation applied to every constant gain on the worked plant. For one state, the steady equation solves to $S = (1 + K^2)/\big(1 - (2 - K)^2\big)$. It only makes sense for $1 < K < 3$, where the closed-loop pole $2 - K$ is inside the unit circle.

Deadbeat, $K = 2$, costs 5. $K = 1.5$ costs 4.33. The bottom of the curve is at $K = 1.618$ with $S = 4.236$, exactly what the Riccati equation found. Riccati gives you the lowest point directly; Lyapunov prices any other gain.

## Worked example 1: one Riccati step on a stable plant
<!-- bite: 8cb3ce1f-f485-4d03-8d01-e3b03e19dc42 -->

**Formula.** Scalar: $K_k = AS_{k+1}/(S_{k+1} + R)$ and $S_k = Q + A^2\big[S_{k+1} - S_{k+1}^2/(S_{k+1} + R)\big]$.

**Knowns:** $A = 0.5$, $Q = 2$, $R = 1$, $S_{k+1} = 3$.

**Want:** $K_k$ and $S_k$ $= ?$

## Worked example 1 continued: one Riccati step on a stable plant
<!-- bite: 38049feb-1651-412a-a027-30fd1139be0e -->

**Put in the values:** $K_k = 0.5 \times 3/4 = \mathbf{0.375}$. Then $S_k = 2 + 0.25(3 - 9/4) = 2 + 0.1875 = \mathbf{2.1875}$. One backward step, no state needed — exactly the offline sweep.

![Bar chart of one Riccati step with A equals 0.5, Q equals 2, R equals 1 and S next equals 3: S next 3 in grey, Q 2 in orange, and computed S k equals 2.1875 in blue with gain 0.375.](images/ct-w32-44-one-step.svg)

## Worked example 2: pricing a state with the cost-to-go
<!-- bite: 35726d26-c5ea-47d3-a631-0bfe1329115f -->

**Formula.** Best remaining cost from step $k$ is $J_k^* = \tfrac12 x_k^T S_k x_k$; scalar: $\tfrac12 S_k x_k^2$.

**Knowns:** $S_k = 2.1875$ from worked example 1, state $x_k = 4$.

**Want:** $J_k^*$ $= ?$

## Worked example 2 continued: pricing a state with the cost-to-go
<!-- bite: 2c0592da-6380-4ff9-bc4f-a68b1045f559 -->

**Put in the values:** $J_k^* = 0.5 \times 2.1875 \times 16 = \mathbf{17.5}$. That is the exact bill for being at 4 with this many steps left — not an estimate, because $S_k$ was built by the sweep to make it so.

![Cost-to-go parabola one half times 2.1875 times x squared: at x equals 4 the price marked in orange is 17.5, and the curve is symmetric about the origin.](images/ct-w32-44-cost-to-go.svg)

## Worked example 3: the steady sweep on a stable plant
<!-- bite: 9a505712-3fb3-4171-bf6d-886df81d2dee -->

**Formula.** Steady state: $S = Q + A^2 S/(S + R)$ (scalar, $B = 1$).

**Knowns:** $A = 0.5$, $Q = 1$, $R = 1$, long horizon.

**Want:** steady $S$, the gain $K$, and the closed-loop pole $= ?$

## Worked example 3 continued: the steady sweep on a stable plant
<!-- bite: 63f823ca-5d4a-459c-a0b1-ac65bda30ae3 -->

**Put in the values:** $S = 1 + 0.25S/(S + 1)$ rearranges to $S^2 - 0.25S - 1 = 0$, so $S = \mathbf{1.133}$. Gain $K = 0.5S/(S + 1) = \mathbf{0.266}$, closed-loop pole $0.5 - 0.266 = \mathbf{0.234}$, inside the unit circle. On this stable plant the steady gain is gentle — no golden-ratio drama needed.

![Cobweb picture of the steady Riccati step 1 plus 0.25 S over (S plus 1) for a stable plant: the curve crosses the diagonal at S equals 1.133, giving gain 0.266.](images/ct-w32-44-steady.svg)

## Worked example 4: pricing an over-aggressive fixed gain with Lyapunov
<!-- bite: ebb9e2b5-6852-4b5f-b5e9-7888a8f95db7 -->

**Formula.** Fixed gain $K$ on $x_{k+1} = 2x_k + u_k$, $Q = R = 1$: steady price $S = (1 + K^2)/(1 - (2 - K)^2)$ from $S = A_c^2S + 1 + K^2$.

**Knowns:** candidate gains $K = 1.618$ (optimal), $K = 2$ (deadbeat) and $K = 2.5$ (over-aggressive).

**Want:** the price of each, and the lesson $= ?$

## Worked example 4 continued: pricing an over-aggressive fixed gain with Lyapunov
<!-- bite: 0f0bce34-604a-4566-8b07-1806b3ccef19 -->

**Put in the values:** $K = 1.618$: $S = 4.236/1 = \mathbf{4.236}$ (the Riccati optimum). $K = 2$: $S = 5/1 = \mathbf{5}$. $K = 2.5$: $S = 7.25/0.75 = \mathbf{9.667}$. Pushing past deadbeat towards the stability edge ($K = 3$) makes the price explode, because the closed-loop pole $-0.5$ rings longer and effort is charged every step.

![Lyapunov price curve S equals (1 plus K squared) over (1 minus (2 minus K) squared) for fixed gains between 1 and 3: minimum 4.236 at K equals 1.618, deadbeat K equals 2 costs 5, and K equals 2.5 costs 9.67.](images/ct-w32-44-lyapunov-price.svg)

## Common pitfalls
<!-- bite: 0a2d4fea-3e34-40de-beb2-3dcde8df629b -->

1. **Forgetting the $\tfrac12$ in $S_N$.** A terminal cost $5x_N^2$ means $S_N = 10$.
2. **Sweeping forwards.** $S$ starts at $N$ and runs back to 0.
3. **Using $K_k$ with $S_k$.** The gain at step $k$ uses $S_{k+1}$.
4. **Thinking feedback and the open-loop plan differ in cost.** With no disturbance they give the same inputs; feedback just also copes when things go wrong.

5. **Using $S_k$ in the gain at step $k$.** Worked example 1: $K_k$ uses $S_{k+1} = 3$, giving 0.375; $S_k$ is the output, not the input, of the step.
6. **Forgetting the half in $S_N$.** A terminal $5x_N^2$ means $S_N = 10$; halving errors here poison every gain downstream.
## Limits: Riccati sweeps
<!-- bite: 623766c3-5cfc-4dd9-8dbf-86d4459b51df -->

- **The sweep is for linear plants with quadratic costs.** Nonlinear or non-quadratic problems need other methods (dynamic programming, lesson 60's relatives).
- **Steady gains need a long horizon.** Near the end, gains change each step (lesson 59's tables show this).
- **Pricing is not tuning.** Lyapunov prices a gain you chose; Riccati chooses the best one for the given weights — weights remain your judgement.
- **Continuous time has its own Riccati equation**, lesson 61, with different algebra.

## Check your understanding
<!-- bite: dfde9020-9cdc-44d6-b1b2-d4bdae568669 -->

Try each one before you open the answer.

1. <!-- q: exact id="3f8a6c21" answer="20" -->
   A finite-horizon problem has terminal cost $10x_N^2$ in a cost written as $\tfrac12x_N^TS_Nx_N + \ldots$. What is $S_N$?

   <details><summary>Answer</summary>

   $\tfrac12S_N = 10$, so $S_N = 20$.

   </details>

2. <!-- q: exact id="b5d01e94" answer="0.6667" sigfigs="3" -->
   Plant $x_{k+1} = x_k + u_k$ with $Q = R = 1$ and $S_{k+1} = 2$. What is the gain $K_k = S_{k+1}/(S_{k+1} + 1)$?

   <details><summary>Answer</summary>

   $2/3 = 0.667$.

   </details>

3. <!-- q: exact id="6e9c2a73" answer="1.6667" sigfigs="3" -->
   Same plant and weights, $S_{k+1} = 2$. What is $S_k = S_{k+1} - S_{k+1}^2/(S_{k+1}+1) + 1$?

   <details><summary>Answer</summary>

   $2 - 4/3 + 1 = 1.667$.

   </details>

4. <!-- q: exact id="0a4e7d58" answer="1.618" sigfigs="3" -->
   Same plant, $x_{k+1} = x_k + u_k$, $Q = R = 1$. Its steady Riccati value solves $S^2 - S - 1 = 0$. What is $S$?

   <details><summary>Answer</summary>

   $S = (1 + \sqrt5)/2 = 1.618$, the golden ratio again, with gain $K = S/(S+1) = 0.618$.

   </details>

5. <!-- q: open id="d82b6f19" -->
   Why does guessing $\lambda_k = S_kx_k$ turn a hard two-point boundary-value problem into an easy one?

   <details><summary>Answer</summary>

   The guess makes the costate a known matrix times the state. The matrices $S_k$ satisfy their own equation, the Riccati equation, which starts from the known $S_N$ and needs no state, so it can be run backwards once, offline. Then the input is $u_k = -K_kx_k$, which only needs the current state, so the plant runs forwards with no unknown left at either end.

   </details>

## Check your understanding: worked problems
<!-- bite: ba09a93e-5189-46bf-b179-4f0c68c64834 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="4d456216" answer="10" -->
   Terminal cost is $5x_N^2$ written as $\tfrac12 x_N^T S_N x_N$. What is $S_N$?

   <details><summary>Answer</summary>

   $\tfrac12 S_N = 5$, so $S_N = \mathbf{10}$.

   </details>

2. <!-- q: exact id="c596d8a5" answer="0.5" -->
   Plant $x_{k+1} = x_k + u_k$, $Q = R = 1$, $S_{k+1} = 1$. What is $K_k = S_{k+1}/(S_{k+1} + 1)$?

   <details><summary>Answer</summary>

   $K_k = 1/2 = \mathbf{0.5}$.

   </details>

3. <!-- q: exact id="43196dd9" answer="1.5" -->
   Same plant and weights, $S_{k+1} = 1$. What is $S_k = 1 + S_{k+1} - S_{k+1}^2/(S_{k+1} + 1)$?

   <details><summary>Answer</summary>

   $S_k = 1 + 1 - 1/2 = \mathbf{1.5}$.

   </details>

4. <!-- q: mcq id="cc39e448" -->
   In which direction does the Riccati sweep run?

   - [ ] Forwards, with the state
   - [x] Backwards from $S_N$, needing no state
   - [ ] From both ends meet in the middle
   - [ ] It does not run; $S$ is guessed

   <details><summary>Answer</summary>

   Backwards from the known $S_N$: the offline half of the solution, after which the plant runs forwards with $u_k = -K_kx_k$.

   </details>


## Before moving on
<!-- bite: d73d1b1c-1f59-4b22-83f7-565a1a8bd49f -->

You can sweep the Riccati equation, build the feedback, and price any gain. **Next:** [[control-theory/61-optimal-control-4|61 — Optimal Control 4: Continuous Time and the Euler–Lagrange Equations]], the same recipe for continuous-time plants, because real plants evolve continuously and the discrete sums become integrals there.

## Related
<!-- bite: d8a729a5-20c5-422f-9644-29237667d415 -->

- Previous: [[control-theory/59-optimal-control-2|59 — Optimal Control 2: Minimum-Energy Control and Deadbeat]] — the open-loop plan this lesson turns into feedback.
- [[control-theory/57-kalman-filter|57 — The Kalman Filter]]: the dual Riccati equation.
- [[operations-research/08-dynamic-programming|Dynamic Programming]]: the cost-to-go is Bellman's value function.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: cc4fbbce-158a-4271-b5cc-f0ca3878d12a -->

**Level:** Advanced. **Covers:** the sweep method, the discrete Riccati equation, the optimal gains and cost-to-go, Lewis problem 2.2-4c worked in full, the steady-state solution, and the Lyapunov equation for a fixed gain.

**Where it sits:** lesson 60 of 88, part 3 of 4 on optimal control.

**Source:** the author's optimal-control problem sheets, from F. L. Lewis, *Optimal Control*, section 2.2 (problems 2.2-2, 2.2-3 and 2.2-4c). Numbers checked in `scripts/diagrams/control_theory.py`.
