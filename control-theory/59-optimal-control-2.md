---
id: ace6889c-23c6-41cd-8300-e46d1a15bc2f
---

# Optimal Control 2: Minimum-Energy Control and Deadbeat

Lesson 58 wrote the recipe for the best inputs — what does it actually give when the goal is least effort to a fixed target, and how does that differ from getting there fastest?

## Before you start
<!-- bite: 1b64e95f-4ddb-4eb0-b99e-a433df3b1db1 -->

You should have read [[control-theory/58-optimal-control-1|58 — Optimal Control 1: The Performance Index and the Discrete Recipe]], and be able to write the Hamiltonian and the three equations.

After this lesson you will be able to:

1. solve the minimum-energy, fixed-final-state problem for a scalar plant by hand;
2. explain why the optimal inputs grow towards the start, and what the reachability Gramian is;
3. design a deadbeat controller by putting every closed-loop pole at the origin;
4. compare the effort of minimum-energy and deadbeat control on the same plant.

## What minimum-energy control is
<!-- bite: c2a9c7e3-bda5-4d8c-bbf9-c3b84dd73a28 -->

Lesson 58's recipe works for any plant, but a nonlinear one left us with a quartic. For a **linear** plant with an effort cost, the recipe solves in closed form, and the answer is worth knowing because it shows the costate doing exactly the "price tag" job the everyday picture promised.

The problem, in words: **get from where you are to exactly where you want to be in $N$ steps, using as little total effort as possible.**

$$x_{k+1} = Ax_k + Bu_k, \qquad J = \tfrac12\sum_{k=0}^{N-1}u_k^TRu_k, \qquad x_N = r_N \text{ fixed}$$

## Seeing why effort spreads
<!-- bite: 60df1ef9-2e08-4269-a12b-a852ec92e5df -->

![A cart at 0 must reach 5 in 5 steps, x(k+1) = x(k) + u(k), with cost J = sum of u²/2. One shove of 5 costs 12.5; two pushes of 2.5 cost 6.25; five equal pushes of 1 cost 2.5. Same total push, a fifth of the cost.](images/sweep-me-effort-spread.svg)

The cart from the everyday picture, as a plant that just adds the push: $x_{k+1} = x_k + u_k$, from 0 to 5 in 5 steps. Every plan pushes 5 in total. Because the cost squares each push, one shove of 5 costs $\tfrac12 \times 25 = 12.5$, but five pushes of 1 cost only $5 \times \tfrac12 = 2.5$.

Spreading is always cheaper under a squared cost. A cart that only adds the push spreads it evenly. The runaway plant below doesn't, and the next pictures show why.

## Think of it like this
<!-- bite: 0aad5784-01e6-4ec7-8d48-11bfbdc96b98 -->

You need to push a heavy cart to a mark 5 metres away in 5 seconds, and your arms tire with the *square* of how hard you push. One huge shove at the start is exhausting. Many gentle pushes spread out are much easier, and the cheapest plan of all is the one that spreads the effort exactly right.

**Where the analogy stops working.** A cart on its own coasts. Our plant actively *runs away*: left alone, its state doubles every step. So an early push is worth more than a late one, because it stops the runaway before it grows, and the best plan pushes hardest at the start.

## Terms used in minimum-energy and deadbeat control
<!-- bite: 15c977f5-edfc-4c14-803b-b593ae4d18e6 -->

1. **Minimum-energy control**: This is reaching a fixed final state with the least $\tfrac12\sum u_k^TRu_k$. The final state is a constraint, not a penalty.
2. **Reachability Gramian**: This is also known as the **controllability Gramian**, $G$. It sums how strongly inputs at each step move the final state; it must be invertible.
3. **Homogeneous solution**: This is the no-input evolution, $A^kx_0$. The inputs only have to cancel what it would do.
4. **Deadbeat control**: This is also known as **dead-beat control**. It puts every closed-loop pole at the origin so the state is exactly zero within $n$ steps (discrete time only).
5. **Nilpotent**: A matrix $M$ with $M^n = 0$ is nilpotent. Deadbeat feedback makes $A - BK$ nilpotent.
## The plant: it runs away on its own
<!-- bite: 9c69810b-a129-4ae8-af14-9e410efcf79b -->

Lewis problem 2.2-4 uses the scalar plant

$$x_{k+1} = 2x_k + u_k, \qquad x_0 = 3$$

Part a: the **homogeneous solution**, with no input. Each step doubles the state, so $x_k = 3 \cdot 2^k$:

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| $x_k$ | 3 | 6 | 12 | 24 | 48 | 96 |

The plant is unstable (its pole is at 2, outside the unit circle). Left alone, it reaches 96 by step 5. We want $x_5 = 0$.

## Seeing early pushes count more
<!-- bite: d84cf42c-8bc7-410c-871c-87c6a664d42e -->

![Left: x(k+1) = 2x(k) left alone from 3, doubling to 96 by step 5. Right: how much a push of 1 at step k moves x5: 16 at step 0, then 8, 4, 2 and 1 at step 4.](images/sweep-runaway-push.svg)

On the left is the runaway, 3 doubling to 96. On the right is the same doubling seen from the input's side. A push of 1 at step 0 gets doubled four times before step 5, so it moves $x_5$ by 16. The same push at step 4 moves it by only 1.

So an early push is worth sixteen late ones. A plan that wants the least effort should lean on the early steps, and that's what the recipe will find.

## The recipe on this plant
<!-- bite: 4effa588-e3b1-4c34-b11f-6298db56a699 -->

Part b: minimise $J = \tfrac12\sum_{k=0}^{4}u_k^2$ with $x_5 = 0$. The Hamiltonian is $H^k = \tfrac12u_k^2 + \lambda_{k+1}(2x_k + u_k)$.

1. **Costate**: $\lambda_k = \partial H/\partial x_k = 2\lambda_{k+1}$. So the price doubles going backwards: $\lambda_{k+1} = 2^{4-k}\lambda_5$.
2. **Stationarity**: $0 = u_k + \lambda_{k+1}$, so $u_k = -\lambda_{k+1} = -2^{4-k}\lambda_5$.

So the inputs are already known up to one number, $\lambda_5$. Each one is half the one before: the plan pushes hardest first, exactly as the everyday picture predicted.

## Finding the last unknown
<!-- bite: 6d44d805-7d6d-4455-aef6-99206559921e -->

Now use the final condition. Running the plant forward, the start contributes $2^5x_0 = 96$ and each input $u_k$ is doubled $4 - k$ times on the way:

$$x_5 = 96 + \sum_{k=0}^{4}2^{4-k}u_k = 96 - \lambda_5\sum_{k=0}^{4}4^{4-k} = 96 - 341\lambda_5$$

Setting $x_5 = 0$ gives $\lambda_5 = 96/341 = 0.2815$. Before reading on, predict $u_0$.

$$u_k = -0.2815 \times 2^{4-k}$$

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| $u_k$ | −4.504 | −2.252 | −1.126 | −0.563 | −0.282 | |
| $x_k$ | 3 | 1.496 | 0.739 | 0.352 | 0.141 | 0.000 |

The check the problem asks for: the trajectory really does end at zero. The cost is $J = \tfrac12 \times 96^2/341 = 13.51$.

## Seeing the plan
<!-- bite: df326628-7f32-4114-bf2d-3b738002e1ad -->

![The minimum-energy plan from 3 to 0 in 5 steps. Orange bars: the inputs -4.504, -2.252, -1.126, -0.563, -0.282, each half the one before. Purple: the state, 3, 1.496, 0.739, 0.352, 0.141 and exactly 0 at step 5. Total cost 13.51.](images/sweep-me-inputs.svg)

The table as a picture. Each orange bar is half the one before, $u_k = -0.2815 \times 2^{4-k}$. The state, in purple, roughly halves too, and lands on exactly 0 at step 5. The halving matches the doubling on the right of the last picture: each input is weighted by how much it can move the end.

## The general formula
<!-- bite: 31fd7a92-a535-49f4-ab5a-ec2aaff6a779 -->

The number 341 wasn't luck. For any linear plant, the same steps give

$$u_k = R^{-1}B^T(A^T)^{N-k-1}G^{-1}(r_N - A^Nx_0), \qquad G = \sum_{i=0}^{N-1}A^{N-1-i}BR^{-1}B^T(A^T)^{N-1-i}$$

$G$ is the **reachability Gramian**. In words, it measures how easily the inputs can move the state, summed over the horizon. For our plant $G = 1 + 4 + 16 + 64 + 256 = 341$, and $r_N - A^Nx_0 = 0 - 96$.

$G$ must be invertible, which is exactly controllability (lesson 54). And the minimum cost is $\tfrac12(r_N - A^Nx_0)^TG^{-1}(r_N - A^Nx_0)$: directions that are hard to reach (small $G$) are expensive.

## Seeing the cost against the horizon
<!-- bite: e0307ee5-f39a-415b-8f92-a70aade4c222 -->

![The minimum cost to reach 0 from 3 on x(k+1) = 2x(k) + u(k), against the number of steps N: 18 for one step, 14.4 for two, then 13.71, 13.55, 13.51, 13.50. The cost never falls below 13.5.](images/sweep-me-cost-vs-n.svg)

The formula lets you ask a new question: how does the cost change if you allow more steps? With $N$ steps the start has grown to $3 \times 2^N$ and $G = 1 + 4 + \cdots + 4^{N-1}$. The cost $\tfrac12(3 \times 2^N)^2/G$ falls from 18 for one step to 13.51 for five.

It levels off at 13.5 and never goes below. Extra steps come at the end, where pushes are worth almost nothing, so they barely help. The one-step cost, 18, will come back below as deadbeat control.

## Deadbeat control
<!-- bite: 556ee4ad-fd6a-4436-803d-946bb8b740d9 -->

A different goal: **reach zero in as few steps as possible, and stay there.** Use state feedback $u_k = -Kx_k$, and put **every closed-loop pole at the origin**. For an $n$-state system, $(A - BK)^n = 0$, so the state is exactly zero after at most $n$ steps. That's **deadbeat** control, and it only exists in discrete time.

Our scalar plant has $n = 1$: we want $A - K = 2 - K = 0$, so $K = 2$. Then $u_0 = -2 \times 3 = -6$ and $x_1 = 2 \times 3 - 6 = 0$. Done in one step.

## Deadbeat against minimum energy
<!-- bite: 5e81fd72-d97b-46c1-9163-8bf583eaf6b2 -->

Same plant, same start, two goals:

![The state of x(k+1) = 2x(k) + u(k) starting from 3: with no input it doubles to 96 by step 5; deadbeat control drops it to zero at step 1; minimum-energy control halves it every step, reaching zero exactly at step 5.](images/ct-oc-min-energy.svg)

1. **Deadbeat**: one push of $-6$, cost $\tfrac12 \times 36 = 18$, finished in 1 step.
2. **Minimum energy**: five pushes starting at $-4.5$, cost 13.51, finished in 5 steps.

## Speed costs effort
<!-- bite: ba125749-ceb9-4b3f-9eb7-b4f02ddea863 -->

Remember this one: **speed costs effort.** Deadbeat is the fastest possible discrete controller, and its big first push makes it noisy and quick to saturate. In practice it's used where the plant is well known and the actuator has room, such as some digital motor drives.

For a two-state system, deadbeat needs $\text{trace}(A - BK) = 0$ and $\det(A - BK) = 0$. Lewis problem 2.2-5b does exactly this for a two-input plant, with the feedback going into input one only; the [[control-theory/optimal-control-problem-bank|problem bank]] has the answer.

## Worked example 1: spreading effort on a cart that only adds
<!-- bite: 496b03f7-f4b0-4a18-a02a-83370e63c01f -->

**Formula.** $J = \tfrac12\sum_{k=0}^{2} u_k^2$ for $x_{k+1} = x_k + u_k$, $x_0 = 0$, target $x_3 = 6$.

**Knowns:** candidates $(2,2,2)$, $(6,0,0)$ and $(3,2,1)$ — each sums to 6.

**Want:** $J$ for each candidate $= ?$

## Worked example 1 continued: spreading effort on a cart that only adds
<!-- bite: b8bdf96a-f940-4208-bfb2-81e500ef2f3e -->

**Put in the values:** equal pushes: $\tfrac12(4+4+4) = \mathbf{6}$. One shove: $\tfrac12 \times 36 = \mathbf{18}$. Decreasing $(3,2,1)$: $\tfrac12(9+4+1) = \mathbf{7}$. Same total push, triple the cost for the shove — squared cost always rewards spreading when every push counts equally.

![Bar chart of costs to move a cart from 0 to 6 in 3 steps: equal pushes of 2 cost 6 in blue, one shove of 6 costs 18 in red, and pushes 3 2 1 cost 7 in orange.](images/ct-w32-43-spread.svg)

## Worked example 2: minimum energy on a stable plant pushes late
<!-- bite: 2122c0f1-8fac-45d9-b224-322d8dba3410 -->

**Formula.** $u_k = -\lambda_{k+1}$, $\lambda_k = 0.5\lambda_{k+1}$, so $u_k = -\lambda_3(0.5)^{2-k}$; substitute into the forward run to find $\lambda_3$.

**Knowns:** $x_{k+1} = 0.5x_k + u_k$, $x_0 = 4$, $N = 3$, target $x_3 = 0$, cost $\tfrac12\sum u_k^2$.

**Want:** $\lambda_3$, the three inputs, and $J$ $= ?$

## Worked example 2 continued: minimum energy on a stable plant pushes late
<!-- bite: 5c9c8f6f-a4ff-4c1e-9bbd-67df63d4df6b -->

**Put in the values:** $x_3 = 0.5 - 1.3125\lambda_3 = 0$ gives $\lambda_3 = \mathbf{0.381}$. Inputs: $(-0.25\lambda_3, -0.5\lambda_3, -\lambda_3) = \mathbf{(-0.095,\ -0.190,\ -0.381)}$, growing towards the end because early pushes decay away on this stable plant — the mirror image of the runaway plant. Cost $J = \tfrac12\sum u_k^2 = \mathbf{0.0952}$, and the forward run $4 \to 1.905 \to 0.762 \to 0$ checks it.

![Bar chart of minimum-energy input magnitudes for a stable plant from 4 to 0 in 3 steps: 0.095, 0.190 and 0.381 increasing towards the end because early pushes decay on their own.](images/ct-w32-43-stable-minenergy.svg)

## Worked example 3: two-state deadbeat in two steps at most
<!-- bite: d9a445f3-ed5b-44ec-a02b-a3a456a74400 -->

**Formula.** Deadbeat: every closed-loop pole at the origin, so $\det(sI - A + BK) = s^2$ for two states.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$ (as a discrete-time system); start $\mathbf{x}_0 = [1,\ 1]^T$.

**Want:** $K$, then the state after one and two steps $= ?$

## Worked example 3 continued: two-state deadbeat in two steps at most
<!-- bite: 7534fb73-f91f-4617-9931-7671d099f5b6 -->

**Put in the values:** $s^2 + (3 + k_2)s + (2 + k_1) = s^2$ gives $k_1 = -2$, $k_2 = -3$, so $K = \mathbf{[-2,\ -3]}$ and $u = -K\mathbf{x} = 2x_1 + 3x_2$. Step 1: $u_0 = 5$, $\mathbf{x}_1 = [1,\ 0]^T$. Step 2: $u_1 = 2$, $\mathbf{x}_2 = \mathbf{[0,\ 0]^T}$. Exactly zero in at most two steps, as promised.

![Bar chart of deadbeat states from [1, 1]: step 0 both states at 1, step 1 first state 1 and second 0, step 2 both zero, blue for the first state and orange for the second.](images/ct-w32-43-deadbeat2.svg)

## Common pitfalls
<!-- bite: 1f565c52-2816-4da4-a493-20c74b5f9eb1 -->

1. **Forgetting that the costate runs backwards.** Here $\lambda$ doubles going *back* in time, which is why the early inputs are big.
2. **Dropping the $\tfrac12$.** It changes the cost's value, not the optimal inputs.
3. **Expecting deadbeat to be cheap.** It's the fastest, not the cheapest.
4. **Using the Gramian formula on an uncontrollable plant.** $G$ is singular, and some targets can't be reached.

5. **Assuming minimum-energy always pushes early.** Worked example 2 pushes late on a stable plant; direction follows the plant's amplification, not a rule of thumb.
6. **Calling deadbeat cheap.** Worked example 3 is fast, not cheap: compare its first push 5 with the minimum-energy plan's gentler start on the same plant in lesson 58.
## Limits: minimum energy and deadbeat
<!-- bite: 4b50ab23-6023-4e74-802e-94297a6b86fd -->

- **Gramian singular means unreachable.** Minimum-energy formulas need controllability on the horizon (lesson 54).
- **Deadbeat is discrete-time only.** Continuous poles cannot sit at the origin in finite time the same way.
- **Speed costs effort and noise.** Deadbeat's first push is usually the largest demand in the comparison.
- **Fixed-end plans are open loop.** A disturbance after planning invalidates them — lesson 60's feedback fix.

## Check your understanding
<!-- bite: c5730ab6-7beb-424d-a646-d96154dc8c8c -->

Try each one before you open the answer.

1. <!-- q: exact id="4b9d1e70" answer="40" -->
   A plant $x_{k+1} = 2x_k + u_k$ starts at $x_0 = 5$ with no input. What is $x_3$?

   <details><summary>Answer</summary>

   $5 \times 2^3 = 40$.

   </details>

2. <!-- q: exact id="e2a7c493" answer="21" -->
   For $x_{k+1} = 2x_k + u_k$ with $B = R = 1$ and $N = 3$, what is the reachability Gramian $G = \sum_{i=0}^{2}4^{i}$?

   <details><summary>Answer</summary>

   $1 + 4 + 16 = 21$.

   </details>

3. <!-- q: exact id="8c0f5d16" answer="-6.0952" accept="−6.0952" sigfigs="3" -->
   Drive $x_{k+1} = 2x_k + u_k$ from $x_0 = 4$ to $x_3 = 0$ with minimum $\tfrac12\sum u_k^2$. The inputs are $u_k = -\lambda_3 2^{2-k}$ with $\lambda_3 = 2^3x_0/21$. What is $u_0$?

   <details><summary>Answer</summary>

   $\lambda_3 = 32/21 = 1.524$, and $u_0 = -2^2\lambda_3 = -6.10$. The other inputs are $-3.05$ and $-1.52$, and they bring the state from 4 to 1.90, 0.76 and exactly 0.

   </details>

4. <!-- q: exact id="1d6a2f85" answer="0.5" accept="1/2" -->
   A scalar plant is $x_{k+1} = 0.5x_k + u_k$. What feedback gain $K$ in $u_k = -Kx_k$ makes it deadbeat?

   <details><summary>Answer</summary>

   $0.5 - K = 0$, so $K = 0.5$.

   </details>

5. <!-- q: open id="7e3b0c58" -->
   In the minimum-energy solution for $x_{k+1} = 2x_k + u_k$, each input is half the size of the one before. Explain why, in terms of the plant.

   <details><summary>Answer</summary>

   The plant doubles whatever it holds each step, so a push at step $k$ is magnified by $2^{N-1-k}$ by the end. An early push is worth more per unit of effort, and since effort is charged by its square, the cheapest plan uses inputs in proportion to their effect: each one half the one before.

   </details>

## Check your understanding: worked problems
<!-- bite: 593a0836-5a92-45ea-92c9-2415524a36a3 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="19c400d5" answer="1" -->
   $x_{k+1} = 0.5x_k + u_k$ with no input, $x_0 = 8$. What is $x_3$?

   <details><summary>Answer</summary>

   $8 \times 0.5^3 = \mathbf{1}$.

   </details>

2. <!-- q: exact id="be5b2a7b" answer="1.3125" sigfigs="4" -->
   For $x_{k+1} = 0.5x_k + u_k$, $B = R = 1$, $N = 3$: what is $G = 1 + 0.25 + 0.0625$?

   <details><summary>Answer</summary>

   $G = \mathbf{1.3125}$ — the same Gramian sum as worked example 2.

   </details>

3. <!-- q: exact id="ad9feeea" answer="3" -->
   Scalar plant $x_{k+1} = 3x_k + u_k$, deadbeat gain $u_k = -Kx_k$. What is $K$?

   <details><summary>Answer</summary>

   $3 - K = 0$ gives $K = \mathbf{3}$.

   </details>

4. <!-- q: exact id="f0c9b828" answer="18" -->
   $x_{k+1} = 2x_k + u_k$ from $x_0 = 3$ to $x_1 = 0$ in one step, cost $\tfrac12 u_0^2$. What is the cost?

   <details><summary>Answer</summary>

   $u_0 = -6$, so $J = \tfrac12 \times 36 = \mathbf{18}$ — the one-step (deadbeat) cost.

   </details>

5. <!-- q: mcq id="4ba95e8c" -->
   On the runaway plant $x_{k+1} = 2x_k + u_k$, minimum-energy inputs shrink towards the end. Why?

   - [ ] The costate is forgotten
   - [x] Early pushes are amplified by the plant, so they are worth more per unit effort
   - [ ] The Gramian is singular
   - [ ] Deadbeat forbids late pushes

   <details><summary>Answer</summary>

   Each early push is doubled repeatedly before the horizon; squared cost then favours loading the effective early steps.

   </details>


## Before moving on
<!-- bite: 9a01c8e9-ea41-4434-b9cb-677b29b21c6f -->

You can solve a minimum-energy problem with the recipe or the Gramian, and design a deadbeat gain. **Next:** [[control-theory/60-optimal-control-3|60 — Optimal Control 3: The Discrete Riccati Equation]], which turns the open-loop plan into feedback, by solving for the costate as a gain times the state.

## Related
<!-- bite: e514b9b8-08ec-4591-9a3a-ff04fc7038a7 -->

- Previous: [[control-theory/58-optimal-control-1|58 — Optimal Control 1: The Performance Index and the Discrete Recipe]] — the recipe used here.
- [[control-theory/54-controllability-and-observability|54 — Controllability and Observability]]: why $G$ must be invertible.
- [[control-theory/optimal-control-problem-bank|Optimal control problem bank]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 0abea22d-9ddc-4a54-bb84-6c85534dc7ef -->

**Level:** Advanced. **Covers:** the fixed-final-state minimum-energy problem, Lewis problem 2.2-4a and b solved, the reachability Gramian, deadbeat control, and the trade between speed and effort.

**Where it sits:** lesson 59 of 88, part 2 of 4 on optimal control.

**Source:** the author's optimal-control problem sheets, from F. L. Lewis, *Optimal Control*, section 2.2 (problems 2.2-4 and 2.2-5). Numbers checked in `scripts/diagrams/control_theory.py`.
