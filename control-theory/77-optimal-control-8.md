---
id: d6537053-a92b-4713-9fbd-b07a58eed05e
---

# Optimal Control 8: Euler–Lagrange, Worked

**The Euler–Lagrange equations are the conditions an optimal trajectory must satisfy in continuous time.**

## Before you start
<!-- bite: 320e9139-54a6-405d-96fd-231295bb977c -->

You should have read [[control-theory/76-optimal-control-7|76 — Optimal Control 7: Continuous Time and the Euler–Lagrange Equations]], which covered the same recipe for continuous-time plants: the Euler–Lagrange equations, solved on an inductor. This lesson carries straight on from it.

## What the Euler–Lagrange equations are
<!-- bite: 4f5734bf-dbff-445f-8386-89507e6e3e6a -->

Optimal Control 7 solved the inductor with the Euler–Lagrange equations. How does the answer change when the plant leaks more, runs away, or the end is free?

## Worked example 1: a leakier plant, pushed later and harder
<!-- bite: ac6af8da-9da8-4d53-96f6-c427c7d723c2 -->

In words first: current pushed in early leaks away, so the cheapest voltage waits.

**Formula.** For $\dot{x} = ax + u$ with $J = \int_0^T u^2\,dt$ and both ends fixed, stationarity gives $u = Ce^{-at}$ with one unknown constant $C$.

**Knowns:** $a = -2$ (a leak twice as fast as [[control-theory/76-optimal-control-7|lesson 76]]'s inductor), $x(0) = 0$, $x(1) = 3$ A, $T = 1$ s.

**Want:** $C$, $u(0)$, $u(1)$ and $J = ?$

## Worked example 1 continued: a leakier plant, pushed later and harder
<!-- bite: fde6b483-2acd-4a32-bf05-8d9e6db7524a -->

**Put in the values:** with $u = Ce^{2t}$, the state equation $\dot{x} = -2x + Ce^{2t}$ from $x(0) = 0$ gives $x(t) = \frac{C}{2}(e^{2t} - e^{-2t}) = \frac{C}{2}\sinh 2t$. The end condition $x(1) = 3$ gives $C = 3/(0.5\sinh 2) = \mathbf{1.654}$, so $u$ rises from $1.65$ V to $1.654e^2 = \mathbf{12.22}$ V. The cost is $J = C^2(e^4 - 1)/4 = \mathbf{36.67}$.

![Optimal voltage rising exponentially from 1.65 to 12.22 volts and current rising to 3 amps over 1 second for the leakier plant with a equals minus 2.](images/ct-w33-45-we1-leaky.svg)

## Worked example 2: a free final state with a terminal penalty
<!-- bite: 42f41a65-fdb1-4d0b-94c3-f5f159d0b3b0 -->

In words first: when the end is not fixed, you balance effort spent against where you finish.

**Formula.** Free end: $\lambda(T) = \partial\phi/\partial x$ at $T$, with $\phi$ the terminal cost. Otherwise the same stationarity rule.

**Knowns:** $\dot{x} = -x + u$, $x(0) = 2$, $T = 1$, $J = \int_0^1 u^2\,dt + 2x(1)^2$ (so $\phi = 2x(1)^2$).

**Want:** the optimal $u(t) = Ce^t$ constant $C$ and the resulting $x(1) = ?$

## Worked example 2 continued: a free final state with a terminal penalty
<!-- bite: 29095820-4d07-4505-84ab-5885c9a662e3 -->

**Put in the values:** $x(t) = 2e^{-t} + C\sinh t$, so $x(1) = 0.736 + 1.175C$. The end condition $\lambda(1) = 4x(1)$ with $\lambda(1) = -2Ce$ gives $-5.437C = 4(0.736 + 1.175C)$, hence $C = \mathbf{-0.290}$. So $u$ goes from $-0.29$ to $-0.79$ V and $x(1) = \mathbf{0.395}$ A — pulled towards zero, but **not** forced there: the penalty, not a hard target, decided the end. Forcing $x(1) = 0$ instead would spend more effort for a cleaner finish than the trade-off asked for.

![Free-end optimum with voltage from minus 0.29 to minus 0.79 volts and current falling from 2 amps to 0.39 amps without being forced to zero.](images/ct-w33-45-we2-free-end.svg)

## Worked example 3: an unstable plant reverses the shape
<!-- bite: ca444704-d335-4950-b49a-c8d3655bd85c -->

In words first: if the plant grows on its own, effort is better spent early, when it can be grown for free.

**Formula.** Same fixed-end recipe: $u = Ce^{-at}$, now with $a = +1$.

**Knowns:** $\dot{x} = x + u$, $x(0) = 0$, $x(1) = 1$, $J = \int_0^1 u^2\,dt$.

**Want:** $C$, $u(1)$ and $J = ?$

## Worked example 3 continued: an unstable plant reverses the shape
<!-- bite: 2ad5a397-6e7c-4753-8457-814b13edd7a9 -->

**Put in the values:** $u = Ce^{-t}$ in $\dot{x} = x + u$ gives $x(t) = C\sinh t$, the same curve as the inductor, but now reached with $C = 1/\sinh 1 = \mathbf{0.851}$ and a **falling** voltage: $u(1) = 0.851e^{-1} = \mathbf{0.313}$ V. The cost is $J = \mathbf{0.313}$. The slip this case guards against: copying the inductor's rising shape. The sign of $a$ flips the exponential, and with it, when you should push.

![Unstable plant optimum with voltage falling from 0.85 to 0.31 volts while current rises to 1 amp.](images/ct-w33-45-we3-unstable.svg)

## Worked example 4: the suspension test, solved
<!-- bite: bea7edff-401e-430e-9423-3a8d0ace7664 -->

In words first: a resonant force pumps the body to its lift height and stops it there.

**Formula.** With $m = k = 1$ and $J = \tfrac12\int_0^T u^2\,dt$, stationarity gives $u = -\lambda_2$ with $\lambda_2 = a\cos t + b\sin t$; the two constants come from $y(T) = h$, $\dot{y}(T) = 0$.

**Knowns:** $\ddot{y} + y = u$, $y(0) = \dot{y}(0) = 0$, $T = 2$ s, $h = 2$ m.

**Want:** $u^*(t)$ and $J^* = ?$

## Worked example 4 continued: the suspension test, solved
<!-- bite: 8e71f9f4-0c59-4424-95e1-c23233e542b6 -->

**Put in the values:** solving the two end conditions (the runnable check below does the same by basis simulation) gives $a = -2.292$, $b = 0.097$, so $u^*(t) = \mathbf{2.292\cos t - 0.097\sin t}$ N. Check: $y(2) = \mathbf{2.00}$, $\dot{y}(2) = 0$. The cost is $J^* = \mathbf{2.04}$. Halving the height would quarter the cost (everything is linear, $J$ is quadratic) — the practice task's $h = -3$ answer, $J = 4.60$, obeys the same scaling.

![Suspension lift with force 2.292 cosine t minus 0.097 sine t and displacement reaching 2 metres at rest at 2 seconds.](images/ct-w33-45-we4-suspension.svg)

## Runnable check: solve the suspension test by simulation
<!-- bite: 07a91c7b-b200-4aff-be8a-149459741d9a -->

Basis responses: simulate $u = -\cos t$ and $u = -\sin t$ from rest, then combine them to meet $y(2) = 2$, $\dot{y}(2) = 0$ exactly. Save as `suspension_check.py` and run `python3 suspension_check.py` from the folder containing it:

```python
import math
# Suspension WE4 basis solve, then simulate. y''+y=u, u=-a cos t - b sin t.
def end_state(a, b, T=2.0, n=2000):
    h = T / n; y = v = 0.0; t = 0.0
    for _ in range(n):
        def f(tt, yy, vv): return vv, -a*math.cos(tt) - b*math.sin(tt) - yy
        k1 = f(t, y, v); k2 = f(t+h/2, y+h/2*k1[0], v+h/2*k1[1])
        k3 = f(t+h/2, y+h/2*k2[0], v+h/2*k2[1]); k4 = f(t+h, y+h*k3[0], v+h*k3[1])
        y += h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); v += h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); t += h
    return y, v
b1 = end_state(1, 0); b2 = end_state(0, 1)   # responses to u=-cos, u=-sin (a,b basis)
det = b1[0]*b2[1] - b2[0]*b1[1]
a = 2.0*b2[1]/det; b = -2.0*b1[1]/det        # meet y(2)=2, v(2)=0
print(f"a={a:.3f} b={b:.3f}  u* = {-a:.3f} cos t {-b:+.3f} sin t")
print("check y(2), v(2) =", [round(v, 3) for v in end_state(a, b)])
```

You should see:

```text
a=-2.292 b=0.097  u* = 2.292 cos t -0.097 sin t
check y(2), v(2) = [2.0, -0.0]
```

The coefficients match worked example 4, and the check line confirms the end conditions before the cost is ever computed.

## Common pitfalls
<!-- bite: 3692eafe-6a57-4742-8a99-c165b23d6f27 -->

1. **Dropping the minus sign in the costate equation.** It's $-\dot\lambda = \partial H/\partial x$.
2. **Applying the wrong end condition.** A fixed final state gives a condition on $x(T)$; a free one gives $\lambda(T) = \partial\phi/\partial x$.
3. **Forgetting a factor in stationarity.** With $L = u^2$ (no $\tfrac12$), $u = -\lambda/2$.
4. **Expecting a closed form for every problem.** Nonlinear ones usually need a numerical solver.

## Common pitfalls continued: ends and constraints
<!-- bite: 1990d964-47a4-4b07-adb7-26c4d74b92cd -->

5. **Dropping $x(0)$ in the free-end solution.** Worked example 2's $x(t) = 2e^{-t} + C\sinh t$ carries the start into $x(1)$; forgetting the $2e^{-1}$ term misprices every free-end trade-off.
6. **Using stationarity when the control is clamped.** $\partial H/\partial u = 0$ assumes an interior optimum. If the voltage saturates, the optimum sits on the limit and the exponential shape breaks there.

## Limits: interior optima and two-point problems
<!-- bite: 7bddc51d-8f99-486c-8ab0-4873489480e2 -->

- **Unconstrained controls only.** The stationarity shapes above assume $u$ can be any value. A clamped actuator changes the problem class (bang-bang or constrained arcs), not just the numbers.
- **Closed forms are the exception.** Every example here is linear with a quadratic cost, so the costate is a clean exponential. Nonlinear plants give coupled state–costate equations that need a numerical boundary-value solver, as the main text says.
- **Two-point sensitivity.** Fixed-end problems solve for constants from the far end, so a small error in $T$ or $h$ moves the whole early arc — check end conditions numerically (worked example 4) before trusting a hand solution.

## Practice: the suspension test
<!-- bite: 30f6e31f-d85a-41b8-977c-c4db2b936f42 -->

Do Lewis problem 3.2-3 in full with $m = k = 1$, $T = 2$, $h = -3$:

1. Write the costate solution in terms of the unknown $\lambda(0)$, and the state in terms of $\lambda(0)$ and $x(0) = 0$ (part c).
2. Use $x(2) = [-3,\ 0]^T$ to find $\lambda(0)$ (part d).
3. Write the optimal force and check that $x^*(2) = [-3,\ 0]^T$ (parts e and f), by hand or with a short simulation.

**Done when:** you get $\lambda(0) = [0.146,\ 3.439]^T$ and $u^*(t) = -3.439\cos t + 0.146\sin t$, with $J^* = 4.60$. If yours differ, check the sign in $-\dot\lambda = \partial H/\partial x$ first.

## Check your understanding: worked problems
<!-- bite: de162d6f-ee2c-4c17-9a52-ec4857af7826 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="75d39bcd" answer="3.4037" sigfigs="3" -->
   Charge the inductor ($\dot{x} = -x + u$) from $x(0) = 0$ to $x(1) = 4$ A over 1 s, minimising $\int_0^1 u^2\,dt$. The optimal input is $u = ce^t$ with $c = x(1)/\sinh 1$. What is $c$?

   <details><summary>Answer</summary>

   $c = 4/1.1752 = \mathbf{3.40}$.

   </details>

2. <!-- q: exact id="f216dc9c" answer="12" -->
   A free-final-state problem has terminal cost $\phi = 2x(T)^2$ and $x(T) = 3$. What is $\lambda(T) = \partial\phi/\partial x$?

   <details><summary>Answer</summary>

   $\lambda(T) = 4x(T) = 4 \times 3 = \mathbf{12}$.

   </details>

3. <!-- q: exact id="20cd213e" answer="0.2707" sigfigs="3" -->
   For the unstable plant $\dot{x} = 2x + u$ with a fixed end, stationarity gives $u = Ce^{-2t}$. If $C = 2$, what is $u(1)$?

   <details><summary>Answer</summary>

   $u(1) = 2e^{-2} = \mathbf{0.271}$ — the push falls, because the plant grows on its own.

   </details>

4. <!-- q: exact id="60047d58" answer="8.176" sigfigs="3" -->
   In worked example 4's suspension test ($T = 2$, cost $J = 2.04$ for a lift of $h = 2$), the lift is doubled to $h = 4$ at the same $T$. Everything is linear but the cost is quadratic. What is the new optimal cost?

   <details><summary>Answer</summary>

   Doubling $h$ doubles $u^*$ and quadruples $J$: $J = 4 \times 2.044 = \mathbf{8.18}$.

   </details>

## Before moving on
<!-- bite: 772a2874-77ba-435c-aa90-5bb80b55848c -->

You can write and solve the continuous Euler–Lagrange equations for linear plants. **Next:** [[control-theory/78-lqr-1|78 — LQR 1: The Riccati Solution and Choosing Weights]], where the continuous Riccati equation turns all this into the standard infinite-horizon controller.

## Related
<!-- bite: 48fb6e91-a3e5-4c8e-a6b0-656bc589f95a -->
- Previous: [[control-theory/76-optimal-control-7|76 — Optimal Control 7: Continuous Time and the Euler–Lagrange Equations]] — the same recipe for continuous-time plants: the Euler–Lagrange equations, solved on an inductor.


- [[control-theory/optimal-control-problem-bank|Optimal control problem bank]]: problems 3.2-2 to 3.2-6.
- [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]]: the suspension and circuit state equations.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 27442bb0-fd78-4a51-9c96-390551180b1a -->

**Level:** Advanced. **Covers:** A leakier plant, a free final state, an unstable plant, and the suspension test solved and simulated.

It carries four formula-first worked examples (a leakier plant, a free end, an unstable plant and the suspension test solved), each pictured, plus a runnable simulation check.

**Where it sits:** lesson 77 of 122, part 8 of 8 on optimal control.

**Source:** the author's optimal-control problem sheets, from F. L. Lewis, *Optimal Control*, section 3.2 (problems 3.2-2 to 3.2-6). Numbers and the figure are checked in `scripts/diagrams/control_theory.py`.
