---
id: ebe408e4-b3a6-4e74-bc99-68c21ec7e752
---

# LQG and MPC 2: LQG and MPC, Worked

**LQG combines an LQR controller with a Kalman filter; MPC solves a small optimal-control problem at every step and applies only its first move.**

## Before you start
<!-- bite: fcef65bf-926e-475a-b27d-6fcb992deb8c -->

You should have read [[control-theory/79-lqg-and-mpc-1|79 — LQG and MPC 1: Lost Margins and Receding Horizons]], which covered adding a Kalman filter to LQR, and model predictive control for systems with limits. This lesson carries straight on from it.

## What LQG and MPC are
<!-- bite: aa604f72-3a60-480c-b9f7-f509d351140c -->

LQG and MPC 1 explained LQG's lost margins and MPC's receding horizon. What does one MPC step look like when you price the plans yourself?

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
<!-- bite: 8f5c6875-0f5b-428b-8417-13a72f2edf79 -->

You can explain why LQG needs checking and when MPC earns its cost. **Next:** [[control-theory/81-digital-control-1|81 — Digital Control 1: Sampling and the z-Transform]], which turns any of these designs into code running on a real processor.

## Related
<!-- bite: c50c5df7-d433-42d3-9f16-5b25fb74bd6a -->
- Previous: [[control-theory/79-lqg-and-mpc-1|79 — LQG and MPC 1: Lost Margins and Receding Horizons]] — adding a Kalman filter to LQR, and model predictive control for systems with limits.


- [[control-theory/51-nyquist-4|51 — Nyquist 4: Uncertainty and Fundamental Limits]]: robust control, which LQG's failure launched.
- [[control-theory/projects|Projects]]: MPC on a constrained system.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 9798b6c7-025e-4e92-89e8-63776763a182 -->

**Level:** Advanced. **Covers:** Three plans priced by hand, re-planning step by step, and LQG acting on its estimate.

It carries three hand-worked examples (candidate MPC plans priced, re-planning stepped sample by sample, and an LQG estimate catching up), each pictured, plus a runnable candidate-scoring check.

**Where it sits:** lesson 80 of 119, part 2 of 2 on LQG and MPC, the second of two on modern optimal controllers.

**Source:** `[reference]`, assembled from standard control texts.
