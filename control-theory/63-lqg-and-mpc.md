---
id: e10703ee-2de1-4556-9c1d-287b346c5259
---

# LQG and MPC

Lesson 62 assumed the full state is known and the actuator unlimited — what breaks when you must estimate the state and respect limits?

## Before you start
<!-- bite: 41161cc2-5db6-49dc-b773-b58cab4b0157 -->

You should have read [[control-theory/62-lqr|62 — LQR]] and [[control-theory/57-kalman-filter|57 — The Kalman Filter]].

After this lesson you will be able to:

1. say what LQG is and why its margins aren't guaranteed;
2. name the main LQR variants and when each is used;
3. explain receding-horizon control and why constraints are MPC's whole point;
4. decide between PID, LQR and MPC for a given problem.

## What LQG and MPC are
<!-- bite: 8e7ff2d9-9d34-457c-8064-6d480f029aac -->

LQR needs the full state, and lesson 56 showed how to estimate it. Put the best controller and the best estimator together and you'd expect the best of both. You get something subtler, and the story of finding that out launched a whole field. Then we meet the modern workhorse, model predictive control, which does what LQR can't: respect the actuator's limits on purpose.

## Think of it like this
<!-- bite: 5a058d00-a517-429f-bb57-780e8896a203 -->

Planning a long walk by phone map: you plan the next kilometre, take *one* step, look up, and plan again from where you actually are. You never follow the old plan blindly, and you always plan around the river you know you can't cross. That's MPC: plan ahead a little, act a little, re-plan.

**Where the analogy stops working.** Re-planning a walk takes you a moment. MPC must solve an optimisation problem every sample, maybe hundreds of times a second, and if the computer can't finish in time, the plan is late.

## Terms used in LQG and MPC
<!-- bite: cf083e8d-bb6b-4764-8c7a-fd1291011668 -->

1. **Linear Quadratic Gaussian (LQG)**: This is LQR plus a Kalman filter — optimal control applied to the estimated state $\hat{\mathbf{x}}$, designed independently thanks to the separation principle.
2. **Loop transfer recovery (LTR)**: This is the trick of detuning the Kalman filter so the LQG loop gain approaches the LQR loop gain, buying back margins at the price of a noisier estimate.
3. **Model Predictive Control (MPC)**: This is the controller that re-solves a finite-horizon optimal-control problem at every sample, respects hard input and state limits, and applies only the first move.
4. **Receding horizon**: This is the discipline of planning $N$ steps ahead but acting on only the first, then re-planning from the fresh measurement.
5. **Quadratic program (QP)**: This is an optimisation with a quadratic cost and linear constraints — what MPC becomes for a linear model, and fast enough to run every sample.

## LQG and the loss of margins
<!-- bite: 44e65512-e784-44b5-af27-5bddeb691663 -->

Combine LQR with a Kalman filter and you get **LQG**, linear quadratic Gaussian: optimal control with optimal estimation, the classic modern-control package. The separation principle (lesson 56) lets you design the two gains independently.

But here's the shock. **LQG has no guaranteed stability margins.** In 1978 John Doyle published a paper titled *"Guaranteed Margins for LQG Regulators"*. Its abstract is three words: **"There are none."**

LQR's beautiful margins (lesson 62) **do not survive adding the observer.** An LQG design can be arbitrarily fragile. That result started robust control as a field (lesson 47).

## What to do about LQG
<!-- bite: 8a09edf0-8be5-4158-a1d1-ab56a4d9d289 -->

1. **Loop transfer recovery (LTR).** Deliberately detune the Kalman filter (inflate its $Q$) so the loop gain approaches LQR's and the margins come back. It works, at the cost of a noisier estimate: a real trade, not a free fix.
2. **Or just check.** Compute the actual margins and $M_s$ of the combined design.

Remember this one: **never assume LQG is robust because LQR is.** It's the single most important practical lesson of the pair.

## LQR variants
<!-- bite: f377c4a7-75e6-47b5-9664-ddc10dc8856e -->

1. **LQR with integral action.** Add $\dot{x}_I = r - y$ as an extra state and run LQR on the bigger system: zero steady-state error, and the integrator gets its own weight (lesson 55).
2. **Finite-horizon LQR.** Cost over $[0, T]$ instead of forever. $P$ varies in time and solves a differential Riccati equation backwards from the end, exactly lesson 60's sweep in continuous time. Used when the task genuinely ends, like tracking a trajectory.
3. **LQR tracking.** To follow a reference instead of regulating to zero, add a feedforward term so the steady state is right.
4. **Discrete LQR.** The same thing for $\mathbf{x}_{k+1} = A_d\mathbf{x}_k + B_d\mathbf{u}_k$, and what you actually run on a computer (lessons 60 and 64).

## Model predictive control
<!-- bite: b91bccce-de59-4490-9554-2f9756069200 -->

The most important practical development in modern control. At every sample:

1. Measure (or estimate) the current state.
2. Solve a finite-horizon optimal-control problem over the next $N$ steps, **including the limits**.
3. Apply only the **first** input.
4. Next sample, start again from the new measurement.

That's **receding-horizon** control. The problem solved each time is

$$\min_{\mathbf{u}_0 \ldots \mathbf{u}_{N-1}} \sum_{k=0}^{N-1}\left(\mathbf{x}_k^TQ\mathbf{x}_k + \mathbf{u}_k^TR\mathbf{u}_k\right) + \mathbf{x}_N^TP_f\mathbf{x}_N$$

subject to the dynamics **and the constraints**:

$$\mathbf{u}_{min} \le \mathbf{u}_k \le \mathbf{u}_{max}, \qquad \mathbf{x}_{min} \le \mathbf{x}_k \le \mathbf{x}_{max}$$

## Seeing receding horizon
<!-- bite: 3f8ade18-4f42-4891-ad2e-46af8347511a -->

![A model x(k+1) = x(k) + u(k) from 10, pushes limited to |u| ≤ 2, 5-step plans; the real plant also drifts up 0.3 a step, which the model doesn't know. Top: plans at steps 0, 2 and 4 (dashed) and the real path (solid). Bottom: the applied pushes sit on the -2 limit for 5 steps, then ease off to -0.3, holding the state at 0.33.](images/sweep-mpc-receding.svg)

A small MPC: the model is $x_{k+1} = x_k + u_k$ from 10, pushes are limited to $|u| \le 2$, and each plan looks 5 steps ahead. The real plant also drifts up 0.3 a step, which the model doesn't know.

Each dashed plan stays inside the limit and expects to reach about 0, but only its first push is used. The real state (solid) falls more slowly than planned, and re-planning from each measurement absorbs the difference. The pushes sit on $-2$ for five steps, then ease to $-0.3$, cancelling the drift. The state settles at 0.33, not 0: with no integral state, an unknown constant leaves an offset, as in lesson 55.

## Constraints are the whole point
<!-- bite: 9daabf90-98cd-44e7-b4a5-5b846683c28b -->

No other method handles hard limits on states and inputs properly. LQR pretends the actuator is unlimited, then you saturate and hope; lesson 35's car overshot to 27.8 m/s for exactly that reason. MPC knows the engine stops at 3000 N and plans around it from the start.

What MPC buys:

1. **Hard limits respected by construction**, on states as well as inputs.
2. **Many coupled inputs and outputs**, handled naturally.
3. **Preview**: if you know the future reference (a planned path, a forecast load), MPC uses it.
4. **Nonlinear plants**, if you can afford nonlinear optimisation.

## What MPC costs
<!-- bite: 2b89a618-81b1-4691-bd16-8bc36c7ace83 -->

1. **An optimisation every sample.** With a linear model and quadratic cost it's a quadratic program (QP): fast and reliable. Nonlinear makes it slow and possibly unreliable.
2. **A good model is mandatory.** MPC is only as good as its predictions.
3. **More knobs**: horizon length, terminal cost $P_f$, terminal constraints, sample rate.
4. **Stability isn't automatic**, unlike LQR. It's guaranteed by the right terminal cost and terminal set, and getting those right is real work.

Where it's used: born in refineries in the 1980s (slow processes, costly limit violations, plenty of computing time). Fast QP solvers moved it to millisecond-rate embedded control: rocket landing guidance, car driver-assistance, data-centre cooling and grid battery dispatch.

The unifying idea: **LQR is MPC with an infinite horizon and no constraints. MPC is LQR that re-plans and respects limits.**

## Practical guidance
<!-- bite: 5ddd61c8-6bc4-47bf-8283-4672f148d3ea -->

1. **Start with LQR.** Bryson's rule, tune the ratio, simulate. It's fast to try and usually works.
2. **Check the control signal.** Every time.
3. **Check the margins**, especially with an observer in the loop.
4. **Reach for MPC when constraints bind.** If the design keeps saturating, or you have state limits you must respect, that's the signal, not "MPC is more advanced".
5. **Don't skip the model.** Both methods are model-based and fail quietly when the model is wrong. A well-tuned PID on a plant you understand beats an LQR on a plant you don't (lesson 34).

## Worked example 1: three plans priced by hand
<!-- bite: 484eb580-da8b-4f9f-b4c8-bad6bc96cd62 -->

In words first: the unconstrained best plan is illegal, so the real problem is choosing the best legal one.

**Formula.** For a candidate sequence $u_0, u_1, u_2$: step the model $x_{k+1} = x_k + u_k$, and add up $\sum_{k=0}^{2}(x_k^2 + 0.5u_k^2) + x_3^2$.

**Knowns:** $x_0 = 6$, horizon $N = 3$, limit $|u_k| \le 2$.

**Want:** the costs of the unconstrained plan, the all-clipped plan $[-2, -2, -2]$ and $[-2, -2, -1.3] = ?$

## Worked example 1 continued: three plans priced by hand
<!-- bite: 639e4f1b-c0c6-4655-a873-8e6c9923a829 -->

**Put in the values:** solving the unconstrained quadratic gives $u = [-4.39, -1.17, -0.29]$, states $6 \to 1.61 \to 0.44 \to 0.15$, cost **49.17** — but the first move breaks $|u| \le 2$, so it cannot be applied. The clipped plan $[-2, -2, -2]$ gives states $6, 4, 2, 0$ and cost **62.0**. Easing the last move to $[-2, -2, -1.3]$ gives states $6, 4, 2, 0.7$ and cost **61.34**: spending less effort on a move nobody will ever apply (only the first is used) is cheaper. That is the MPC trade in miniature.

![Three predicted state sequences from 6 over 3 steps showing the unconstrained illegal plan fast and two legal clipped plans slower.](images/ct-w33-47-we1-mpc-candidates.svg)

## Worked example 2: re-planning, step by step
<!-- bite: c91a99cb-e642-40db-a3e7-e72d0b9a8db9 -->

In words first: apply one move, re-measure, re-plan — the applied moves are the first moves of successive plans.

**Formula.** Each sample, solve the same 3-step problem from the current $x$ (unconstrained first move $-0.732x$, clipped to $\pm2$), apply $u_0$, repeat.

**Knowns:** same model and limit as worked example 1, starting at $x = 6$.

**Want:** the applied sequence of states and moves $= ?$

## Worked example 2 continued: re-planning, step by step
<!-- bite: e49ef25a-10e4-4371-9dc6-f693d05632bc -->

**Put in the values:** from 6, the unconstrained first move is $-4.39$, clipped to $-2$: state $4$. From 4: again clipped, $-2$: state $2$. From 2: unconstrained $-1.46$ is legal now: state $0.54$. Then $-0.39$: state $0.14$, and so on. The limit binds exactly twice, then the loop breathes out exponentially — the same $-2, -2, -1.46$ the main text's picture shows, here stepped by hand.

![Bar chart of states 6, 4, 2, 0.54, 0.14 and 0.04 under re-planned MPC first moves minus 2, minus 2, minus 1.46 and minus 0.39.](images/ct-w33-47-we2-mpc-replan.svg)

## Worked example 3: LQG acts on the estimate
<!-- bite: 78e8d061-1b00-46ec-8cd1-68e9126bea47 -->

In words first: the controller never sees the true state, only the filter's best guess — early moves are sized by the guess.

**Formula.** Estimator step $\hat{x} \leftarrow \hat{x} + L(y - \hat{x})$; control $u = -K\hat{x}$.

**Knowns:** true state fixed at $x = 4$ (so $y = 4$), $\hat{x}_0 = 0$, estimator gain $L = 0.4$, controller gain $K = 1.5$.

**Want:** $\hat{x}_1$, $\hat{x}_3$ and the first two control moves $= ?$

## Worked example 3 continued: LQG acts on the estimate
<!-- bite: d7a95937-9091-425c-8b61-77b7893937b5 -->

**Put in the values:** $\hat{x}_1 = 0 + 0.4(4 - 0) = \mathbf{1.60}$; $\hat{x}_2 = 2.56$; $\hat{x}_3 = \mathbf{3.14}$, closing on 4 by a factor $0.6$ each sample. The control moves are $u = -1.5\hat{x}$: **$-2.4$**, then $-3.84$, heading for the ideal $-6.0$ only once the estimate arrives. LQR designed for the truth; LQG flies on the estimate, and the first seconds are flown partially blind — one more reason its margins need checking, not assuming.

![True state fixed at 4 with estimate climbing 0, 1.60, 2.56, 3.14 toward it and control minus 1.5 times estimate lagging the ideal minus 6.](images/ct-w33-47-we3-lqg-estimate.svg)

## Runnable check: price candidate first moves
<!-- bite: d75c8d37-8c5a-4873-8912-5f37f82e3aec -->

The worked example 1 model, with three candidate first moves scored over the same 3-step horizon. Save as `mpc_candidates.py` and run `python3 mpc_candidates.py` from the folder containing it:

```python
# MPC by brute force over candidate first moves (WE1 model, |u| <= 2).
def cost(us):
    x = 6.0; total = 0.0
    for u in us:
        total += x*x + 0.5*u*u; x += u
    return total + x*x, x
best = None
for u0 in (-2, -1.5, -1):
    c, x3 = cost([u0, -2, -1.3])
    print(f"u0={u0}: cost={c:.2f} ends at {x3:.1f}")
    if best is None or c < best[0]: best = (c, u0)
print("best first move among these:", best)
```

You should see:

```text
u0=-2: cost=61.34 ends at 0.7
u0=-1.5: cost=67.91 ends at 1.2
u0=-1: cost=76.23 ends at 1.7
best first move among these: (61.335, -2)
```

The legal first move $-2$ wins among these candidates, exactly as the hand costs said — the brute force is the QP in miniature.

## Common pitfalls
<!-- bite: ce87e77e-a097-4fd5-8253-3d1991ca6a25 -->

1. **Assuming LQG inherits LQR's margins.** It doesn't; check.
2. **Using MPC without a terminal cost.** A short horizon with no terminal cost can be unstable.
3. **Choosing MPC for prestige.** If nothing saturates and there are no state limits, LQR or PID is simpler.
4. **Forgetting computation time.** The QP must finish within one sample.

## Common pitfalls continued: models and horizons
<!-- bite: 1cb4e4a1-82e0-49b6-a3ab-97363e7e1759 -->

5. **Trusting MPC constraints under a wrong model.** Limits are respected for the *predicted* trajectory. If the model drifts (worked example 2's plant, or the main text's), the true state can still cross a limit — keep a safety margin.
6. **An offset with no integral state.** Worked example 2's unknown drift leaves a steady error, because MPC optimises to zero with the model it has. Add an integral/disturbance state when the plant insists on lying.

## Limits: computation, models and missed margins
<!-- bite: ae385d3f-969b-4783-abc8-26b586e42175 -->

- **The optimisation must finish inside one sample.** A QP that solves in 2 ms is fine at 100 Hz and useless at 2 kHz; fast plants may need the horizon shortened or the problem pre-structured.
- **MPC is only as good as its model.** Predictions, constraints and terminal cost all come from the model; mismatch shows up as offset or limit violations, not as an error message.
- **LQG margins are not inherited.** Doyle's result stands: check the combined loop's margins and $M_s$ explicitly, or use loop transfer recovery and accept the noisier estimate.

## Check your understanding
<!-- bite: 86245f6a-264a-41c4-a966-373a6cc24701 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2d7f9b30" -->
   What are LQG's guaranteed stability margins?

   - [ ] The same as LQR's: infinite gain margin, at least 60° phase margin
   - [ ] At least 6 dB and 45°
   - [x] None: it can be arbitrarily fragile
   - [ ] Twice LQR's

   <details><summary>Answer</summary>

   None. Doyle's 1978 paper showed that adding the Kalman filter removes LQR's guarantees.

   </details>

2. <!-- q: mcq id="a5c81e46" -->
   In receding-horizon control, how much of each solved plan is applied?

   - [ ] All $N$ inputs, then re-plan
   - [ ] Half of them
   - [x] Only the first input; then re-plan from the new measurement
   - [ ] None; it only predicts

   <details><summary>Answer</summary>

   Only the first, so every action is based on the latest measurement.

   </details>

3. <!-- q: gap id="e0b74c19" answers="infinite;constraints|limits" -->
   LQR is MPC with an ___ horizon and no ___.

   <details><summary>Answer</summary>

   Infinite; constraints (limits).

   </details>

4. <!-- q: mcq id="6f3a2d85" -->
   A tank level loop must never let the level exceed 2 m, and the inflow valve often hits fully open. Which controller fits best?

   - [ ] PID with a higher gain
   - [ ] LQR
   - [x] MPC
   - [ ] Pole placement

   <details><summary>Answer</summary>

   MPC: it handles both the input limit and the hard state limit by construction.

   </details>

5. <!-- q: open id="38e1c0b7" -->
   What is loop transfer recovery, and what does it cost?

   <details><summary>Answer</summary>

   It detunes the Kalman filter, raising its process-noise weight, so the LQG loop gain approaches the LQR loop gain and the LQR margins return. The cost is a noisier state estimate, because the filter now trusts measurements more.

   </details>

## Check your understanding: worked problems
<!-- bite: 758679b8-bb0c-412e-9e95-0bdd85311713 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="5b9444aa" answer="-2" -->
   One-step MPC: $x_1 = x_0 + u_0$ with $x_0 = 4$, cost $x_1^2 + 0.5u_0^2$, limit $|u_0| \le 2$. The unconstrained minimiser is $u_0 = -8/3$. What move is actually applied?

   <details><summary>Answer</summary>

   The unconstrained $-2.67$ is illegal, so the applied move is clipped to $\mathbf{-2}$, leaving $x_1 = 2$.

   </details>

2. <!-- q: exact id="3d90ec72" answer="-3" -->
   An LQG controller has gain $K = 2$ and the filter currently estimates $\hat{x} = 1.5$ (true state $4$). What control does it apply, $u = -K\hat{x}$?

   <details><summary>Answer</summary>

   $u = -2 \times 1.5 = \mathbf{-3}$, not the ideal $-8$: it acts on the estimate.

   </details>

3. <!-- q: exact id="ff9aae49" answer="-1" -->
   Model $x_{k+1} = 0.5x_k + u_k$ starts at $x_0 = 8$. Apply $u_0 = u_1 = -2$. What is $x_2$?

   <details><summary>Answer</summary>

   $x_1 = 0.5(8) - 2 = 2$; $x_2 = 0.5(2) - 2 = \mathbf{-1}$.

   </details>

4. <!-- q: mcq id="4acfede6" -->
   Why does a short-horizon MPC usually carry a terminal cost $x_N^TP_fx_N$?

   - [ ] To make the QP smaller
   - [x] To stand in for the infinite tail, so stability is not left to chance
   - [ ] To count the first move twice
   - [ ] To remove the need for a model

   <details><summary>Answer</summary>

   Without it, a short horizon can be cheaper to destabilise than to stabilise. The terminal cost (with a terminal set) is what makes the receding loop provably stable.

   </details>

## Before moving on
<!-- bite: 8b46a873-19fd-485b-b97e-6178fb344a1b -->

You can explain why LQG needs checking and when MPC earns its cost. **Next:** [[control-theory/64-digital-control-1|64 — Digital Control 1: Sampling and the z-Transform]], which turns any of these designs into code running on a real processor.

## Related
<!-- bite: 4fa8ba9e-6885-4720-af54-f1a133b34374 -->
- Previous: [[control-theory/62-lqr|62 — LQR]] — this lesson adds the Kalman filter (losing the margins) and hard limits (gaining MPC).


- [[control-theory/47-nyquist-3|47 — Nyquist 3: Uncertainty and Fundamental Limits]]: robust control, which LQG's failure launched.
- [[control-theory/projects|Projects]]: MPC on a constrained system.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 0490ea1a-bab7-4a5b-81c9-8365997bfccb -->

**Level:** Advanced. **Covers:** LQG and its missing margins, loop transfer recovery, LQR variants, model predictive control, its costs, and practical guidance on choosing a controller.

It carries three hand-worked examples (candidate MPC plans priced, re-planning stepped sample by sample, and an LQG estimate catching up), each pictured, plus a runnable candidate-scoring check.

**Where it sits:** lesson 63 of 88, the second of two on modern optimal controllers.

**Source:** `[reference]`, assembled from standard control texts.
