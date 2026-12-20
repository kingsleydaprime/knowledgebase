---
id: e7024ec0-e2e3-4e67-b864-f98b7e41e4ec
---

# Optimal Control 4: Continuous Time and the Euler–Lagrange Equations

Lesson 60 stepped the Riccati equation backwards in discrete time — what changes when the steps melt into continuous time?

## Before you start
<!-- bite: 6db92618-1fcd-4c52-88f6-a19264640b79 -->

You should have read [[control-theory/60-optimal-control-3|60 — Optimal Control 3: The Discrete Riccati Equation]], and be able to solve first-order linear differential equations such as $\dot{x} = -x + e^{t}$ ([[mathematics/06-calculus/05-ode|ODEs]]).

After this lesson you will be able to:

1. write the continuous Hamiltonian and the state, costate and stationarity equations;
2. state the boundary conditions for a fixed or free final state;
3. solve a minimum-energy problem on a first-order circuit by hand;
4. set up the same problem for a second-order plant, and say when the equations need a computer.

## What continuous-time optimal control is
<!-- bite: 398c4cea-302a-47cf-a2d2-25faf1c09a4f -->

Lessons 58 to 60 stepped from $k$ to $k+1$. Most physical plants are continuous: the suspension, the circuit, the car. The problem becomes

$$\dot{x} = f(x, u, t), \qquad J = \phi(x(T), T) + \int_0^T L(x, u, t)\,dt$$

The idea is identical: attach a multiplier $\lambda(t)$ to the dynamics at every instant, and set every variation of the cost to zero. What changes is only the form: sums become integrals, and the backward costate *step* becomes a backward costate *differential equation*.

## Seeing a sum become an integral
<!-- bite: 6de6e58b-4f7f-45e6-8c7e-544b92bee99a -->

![The running cost L(t) = e^(-2t) over 2 seconds. Charged every 0.5 s, the bars sum to 0.777; every 0.1 s, 0.542; charged at every instant, the area under the curve is 0.491.](images/sweep-sum-to-integral.svg)

One running cost, $L(t) = e^{-2t}$ over 2 seconds, charged three ways. Every 0.5 s, the bars add to 0.777. Every 0.1 s, they add to 0.542. Charged at every instant, the total is the area under the curve, $\int_0^2 e^{-2t}\,dt = 0.491$.

That's the whole change from lesson 58: the $\sum$ of bars becomes the $\int$ of an area. Everything else in the recipe carries over.

## Think of it like this
<!-- bite: f95aa0b5-8fd4-4b85-a005-0d874d42d7dc -->

Lesson 58's driver checked prices at every junction. Now the road has no junctions: you can adjust the pedal at every instant. The price tags still exist, but they slide smoothly along the road, and they still have to be worked out backwards from where you're going.

**Where the analogy stops working.** With smooth time you can't list the prices in a table any more; you have to solve an equation for them. That's why most continuous problems beyond the simplest end up on a computer.

## Terms used in continuous-time optimal control
<!-- bite: 401a550b-e815-49c9-9b6d-75bc69999fd0 -->

1. **Hamiltonian $H$**: This is also known as the **costate-weighted running cost**. It is the running cost plus the costate times the dynamics, $H = L + \lambda^T f$, in words: what you pay now plus the future price of moving the state.
2. **Costate $\lambda(t)$**: This is also known as the **adjoint variable**. It is the price, at each instant, of having one more unit of state, and it runs backwards from the final time.
3. **Stationarity condition**: This is the rule that the derivative of the Hamiltonian with respect to the control is zero at the optimum, $\partial H/\partial u = 0$, for an interior (unconstrained) control.
4. **Boundary-value problem**: This is a pair of differential equations with conditions at both ends — the state known at the start, the costate (or state) pinned at the end — so neither end can be solved first on its own.

## The Euler–Lagrange equations
<!-- bite: 232587f9-714b-4568-b305-82bca087a6bd -->

With the Hamiltonian $H = L + \lambda^Tf$:

1. **State equation**: $\dot{x} = \dfrac{\partial H}{\partial \lambda} = f$.
2. **Costate equation**: $-\dot{\lambda} = \dfrac{\partial H}{\partial x}$. Note the minus sign: the costate runs backwards.
3. **Stationarity**: $0 = \dfrac{\partial H}{\partial u}$.

Together these are called the **Euler–Lagrange equations**, after the calculus of variations they come from.

Boundary conditions, as in discrete time:

1. **At the start**: $x(0)$ given.
2. **Final state fixed**, $x(T) = r$: that is the condition, and $\lambda(T)$ is free.
3. **Final state free**: $\lambda(T) = \dfrac{\partial\phi}{\partial x}\Big|_T$.

## The worked problem: charging an inductor
<!-- bite: ddacc95f-c131-420c-a004-8703aa98b0e8 -->

Lewis problem 3.2-4. A voltage source $u$ drives a 1 Ω resistor and a 1 H inductor in series. The current $x$ obeys (part a)

$$\dot{x} = -x + u$$

Part b: charge the inductor from $x(0) = 0$ to $x(1) = 2$ A while minimising $J = \int_0^1 u^2\,dt$, the energy the source puts in.

Form the Hamiltonian, $H = u^2 + \lambda(-x + u)$:

1. **Costate**: $-\dot{\lambda} = \partial H/\partial x = -\lambda$, so $\dot\lambda = \lambda$ and $\lambda(t) = \lambda(0)e^{t}$.
2. **Stationarity**: $0 = 2u + \lambda$, so $u = -\lambda/2$.

So the optimal voltage has the shape $u(t) = ce^{t}$, rising exponentially, with one number $c = -\lambda(0)/2$ still unknown.

## Seeing the circuit and its leak
<!-- bite: 6a93f781-249b-4b9b-9b97-d4864288fbec -->

![Left: a source u drives a 1 ohm resistor and a 1 H inductor in series, with current x, so x dot = -x + u. Right: a current of 2 A left alone leaks away to 0.74 A in 1 second; the best voltage has the shape e^t, which ends 2.72 times higher than it starts.](images/sweep-inductor-leak.svg)

The circuit, and the reason for the answer's shape. Left alone, the resistor drains the current: 2 A falls to 0.74 A in one second (purple). Current pushed in early has the whole second to leak away. Current pushed in late barely leaks at all.

So the cheapest voltage saves its effort for the end. The recipe says its shape is $e^t$ (red), which finishes 2.72 times higher than it starts. The next step finds how big it is.

## The worked problem: finding c
<!-- bite: ae00b767-a683-4476-8353-160d08abb674 -->

Put $u = ce^{t}$ into the state equation, $\dot{x} = -x + ce^{t}$, starting from $x(0) = 0$. Its solution is

$$x(t) = \frac{c}{2}\big(e^{t} - e^{-t}\big) = c\sinh t$$

The final condition $x(1) = 2$ gives $c = 2/\sinh 1 = 2/1.1752 = 1.702$. So (parts b and c):

$$u^*(t) = 1.702\,e^{t}, \qquad x^*(t) = 1.702\sinh t$$

The energy used is $J = c^2\int_0^1e^{2t}dt = c^2(e^2 - 1)/2 = 9.25$.

## Why the voltage rises
<!-- bite: fc52ca1b-f6ca-43ee-bd24-63253f22bf57 -->

Why rising? Current leaks away through the resistor, so charge pushed in early has time to leak; voltage applied late does more good. Predict: what would a constant voltage cost? Holding $u$ constant needs $u(1 - e^{-1}) = 2$, so $u = 3.16$ and $J = 10.01$. The optimal shape saves about 8%.

![Charging the inductor from 0 to 2 amps in 1 second: the optimal source voltage rises from 1.70 to 4.63 volts, and the current follows 1.702 sinh t up to 2. A constant 3.16 volt input, shown dashed for comparison, also reaches 2 amps but uses 10.01 units of energy against 9.25.](images/ct-oc-rl.svg)

## A second-order plant: the suspension test
<!-- bite: 3e7608b1-6490-403e-a18c-1605b78c3fe0 -->

Lewis problem 3.2-3 uses a car body on its spring, $m\ddot{y} + ky = u$, with state $x = [y,\ \dot{y}]^T$:

$$\dot{x}_1 = x_2, \qquad \dot{x}_2 = -\frac{k}{m}x_1 + \frac{u}{m}$$

A durability test lifts it from rest to $y(T) = h$, $\dot{y}(T) = 0$, minimising $J = \tfrac12\int_0^Tu^2\,dt$. With $m = k = 1$:

1. $H = \tfrac12u^2 + \lambda_1x_2 + \lambda_2(-x_1 + u)$.
2. Costate: $\dot\lambda_1 = \lambda_2$ and $\dot\lambda_2 = -\lambda_1$, so the costate oscillates: $\lambda_2 = a\cos t + b\sin t$.
3. Stationarity: $u = -\lambda_2$.

So the best force is a sine wave at the body's own natural frequency, pumping it like a child on a swing. The two numbers $a$ and $b$ come from the two final conditions. With $T = 2$ and $h = -3$, they give $u^*(t) = -3.439\cos t + 0.146\sin t$, with cost 4.60. The full working is the practice task below.

## When you need a computer
<!-- bite: d331cb59-9766-4a84-b6da-4118db22eddc -->

Both examples were linear, so the state and costate equations could be solved by hand. In general they can't, for two reasons:

1. **Nonlinear plants** give nonlinear state and costate equations. Lewis problem 3.2-5 (a bilinear plant) shows the optimal control is $u = -(Dx + b)^T\lambda/r$, a product of state and costate, and the resulting cubic equations are "very hard to solve".
2. **Even when solvable, it's a two-point problem**: $x$ known at the start, $\lambda$ (or $x$) at the end.

Numerical **boundary-value solvers** handle it. Lewis's book used a Fortran routine; today `scipy.integrate.solve_bvp` takes the Euler–Lagrange equations and the boundary conditions directly (problem 3.2-6). And for linear plants with quadratic costs, the continuous Riccati equation does the job, which is lesson 62.

Sometimes an approximation works instead. Lewis problem 3.2-2 has $\dot{x} = -x^3 + u$, where for small $x$ the costate is approximately $\lambda = x - x^3$, giving the simple closed loop $\dot{x} = -x$. The [[control-theory/optimal-control-problem-bank|problem bank]] walks through it.

## Worked example 1: a leakier plant, pushed later and harder
<!-- bite: ac6af8da-9da8-4d53-96f6-c427c7d723c2 -->

In words first: current pushed in early leaks away, so the cheapest voltage waits.

**Formula.** For $\dot{x} = ax + u$ with $J = \int_0^T u^2\,dt$ and both ends fixed, stationarity gives $u = Ce^{-at}$ with one unknown constant $C$.

**Knowns:** $a = -2$ (a leak twice as fast as lesson 61's inductor), $x(0) = 0$, $x(1) = 3$ A, $T = 1$ s.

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

## Check your understanding
<!-- bite: 193b8f0c-c827-44a2-96ac-b1407c97985b -->

Try each one before you open the answer.

1. <!-- q: mcq id="a7e3c901" -->
   For $\dot{x} = ax + bu$ and $L = \tfrac12(qx^2 + ru^2)$, what is the costate equation?

   - [x] $-\dot\lambda = qx + a\lambda$
   - [ ] $\dot\lambda = qx + a\lambda$
   - [ ] $-\dot\lambda = ru + b\lambda$
   - [ ] $\dot\lambda = -a\lambda$

   <details><summary>Answer</summary>

   $H = \tfrac12(qx^2 + ru^2) + \lambda(ax + bu)$, and $-\dot\lambda = \partial H/\partial x = qx + a\lambda$.

   </details>

2. <!-- q: mcq id="3c6f0b28" -->
   Same problem. What does stationarity give?

   - [ ] $u = -a\lambda/r$
   - [x] $u = -b\lambda/r$
   - [ ] $u = -\lambda/(2r)$
   - [ ] $u = b\lambda r$

   <details><summary>Answer</summary>

   $\partial H/\partial u = ru + b\lambda = 0$.

   </details>

3. <!-- q: exact id="e9b5d147" answer="6" -->
   A free-final-state problem has terminal cost $\phi = \tfrac32x(T)^2$, and $x(T) = 2$. What is $\lambda(T)$?

   <details><summary>Answer</summary>

   $\lambda(T) = \partial\phi/\partial x = 3x(T) = 6$.

   </details>

4. <!-- q: exact id="58d2a6f3" answer="0.8509" sigfigs="3" -->
   Charge the same inductor ($\dot{x} = -x + u$) from $x(0) = 0$ to $x(1) = 1$ A, minimising $\int_0^1u^2dt$. The optimal input is $u = ce^{t}$ with $c = x(1)/\sinh 1$. What is $c$?

   <details><summary>Answer</summary>

   $c = 1/1.1752 = 0.851$. Half the 2 A answer, because the problem is linear.

   </details>

5. <!-- q: open id="16c4e8d2" -->
   In the inductor problem, why does the optimal voltage rise over time instead of staying constant?

   <details><summary>Answer</summary>

   Current leaks away through the resistor at a rate proportional to itself. Charge pushed in early has longer to leak before the deadline, so it's worth less; voltage applied near the end counts almost fully. Since energy is charged by the square of the voltage, the cheapest plan puts more voltage where it does more good: late.

   </details>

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
<!-- bite: c5b78b70-c95c-4397-b033-5411da93dc78 -->

You can write and solve the continuous Euler–Lagrange equations for linear plants. **Next:** [[control-theory/62-lqr|62 — LQR]], where the continuous Riccati equation turns all this into the standard infinite-horizon controller.

## Related
<!-- bite: f25928ad-ea42-415f-b59c-e2cdaa79547a -->
- Previous: [[control-theory/60-optimal-control-3|60 — Optimal Control 3: The Discrete Riccati Equation]] — lesson 60 swept prices step by step; this lesson lets the steps melt into continuous time.


- [[control-theory/optimal-control-problem-bank|Optimal control problem bank]]: problems 3.2-2 to 3.2-6.
- [[control-theory/49-state-space-1|49 — State Space 1: States and the State Equation]]: the suspension and circuit state equations.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 55766f81-0915-4662-ab91-b5c7a70dfb5b -->

**Level:** Advanced. **Covers:** the continuous Hamiltonian, the Euler–Lagrange equations and boundary conditions, Lewis problem 3.2-4 solved, problem 3.2-3 set up, and when to reach for a numerical solver.

It carries four formula-first worked examples (a leakier plant, a free end, an unstable plant and the suspension test solved), each pictured, plus a runnable simulation check.

**Where it sits:** lesson 61 of 88, part 4 of 4 on optimal control.

**Source:** the author's optimal-control problem sheets, from F. L. Lewis, *Optimal Control*, section 3.2 (problems 3.2-2 to 3.2-6). Numbers and the figure are checked in `scripts/diagrams/control_theory.py`.
