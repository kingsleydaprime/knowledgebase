---
id: e7024ec0-e2e3-4e67-b864-f98b7e41e4ec
---

# Optimal Control 7: Continuous Time and the Euler–Lagrange Equations

**Continuous-time optimal control chooses the input at every instant, instead of once per step.**

## Before you start
<!-- bite: 6db92618-1fcd-4c52-88f6-a19264640b79 -->

You should have read [[control-theory/74-optimal-control-5|74 — Optimal Control 5: The Discrete Riccati Equation]], and be able to solve first-order linear differential equations such as $\dot{x} = -x + e^{t}$ ([[mathematics/06-calculus/05-ode/02-first-order-odes-1|First-Order ODEs 1]]).

After this lesson you will be able to:

1. write the continuous Hamiltonian and the state, costate and stationarity equations;
2. state the boundary conditions for a fixed or free final state;
3. solve a minimum-energy problem on a first-order circuit by hand;
4. set up the same problem for a second-order plant, and say when the equations need a computer.

## What continuous-time optimal control is
<!-- bite: 398c4cea-302a-47cf-a2d2-25faf1c09a4f -->

What changes when the steps melt into continuous time? [[control-theory/70-optimal-control-1|Lesson 70]] to [[control-theory/75-optimal-control-6|lesson 75]] stepped from $k$ to $k+1$. Most physical plants are continuous: the suspension, the circuit, the car. The problem becomes

$$\dot{x} = f(x, u, t), \qquad J = \phi(x(T), T) + \int_0^T L(x, u, t)\,dt$$

The idea is identical: attach a multiplier $\lambda(t)$ to the dynamics at every instant, and set every variation of the cost to zero. What changes is only the form: sums become integrals, and the backward costate *step* becomes a backward costate *differential equation*.

## Seeing a sum become an integral
<!-- bite: 6de6e58b-4f7f-45e6-8c7e-544b92bee99a -->

![The running cost L(t) = e^(-2t) over 2 seconds. Charged every 0.5 s, the bars sum to 0.777; every 0.1 s, 0.542; charged at every instant, the area under the curve is 0.491.](images/sweep-sum-to-integral.svg)

One running cost, $L(t) = e^{-2t}$ over 2 seconds, charged three ways. Every 0.5 s, the bars add to 0.777. Every 0.1 s, they add to 0.542. Charged at every instant, the total is the area under the curve, $\int_0^2 e^{-2t}\,dt = 0.491$.

That's the whole change from [[control-theory/70-optimal-control-1|lesson 70]]: the $\sum$ of bars becomes the $\int$ of an area. Everything else in the recipe carries over.

## Think of it like this
<!-- bite: f95aa0b5-8fd4-4b85-a005-0d874d42d7dc -->

[[control-theory/70-optimal-control-1|Lesson 70]]'s driver checked prices at every junction. Now the road has no junctions: you can adjust the pedal at every instant. The price tags still exist, but they slide smoothly along the road, and they still have to be worked out backwards from where you're going.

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

**The classical form.** When there is no machine to obey, you choose the path itself, so $u = \dot x$ and the three equations fold into one:

$$\frac{\partial L}{\partial x} - \frac{d}{dt}\left(\frac{\partial L}{\partial \dot x}\right) = 0$$

If $t$ doesn't appear in $L$ by itself, there is a shorter one: $L - \dot x\,\dfrac{\partial L}{\partial \dot x}$ is constant. Both are taught, with worked examples, in [[mathematics/06-calculus/04-calculus-3/08-calculus-of-variations|The Calculus of Variations]].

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

Numerical **boundary-value solvers** handle it. Lewis's book used a Fortran routine; today `scipy.integrate.solve_bvp` takes the Euler–Lagrange equations and the boundary conditions directly (problem 3.2-6). And for linear plants with quadratic costs, the continuous Riccati equation does the job, which is [[control-theory/78-lqr-1|lesson 78]].

Sometimes an approximation works instead. Lewis problem 3.2-2 has $\dot{x} = -x^3 + u$, where for small $x$ the costate is approximately $\lambda = x - x^3$, giving the simple closed loop $\dot{x} = -x$. The [[control-theory/optimal-control-problem-bank|problem bank]] walks through it.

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

## Before moving on
<!-- bite: c5b78b70-c95c-4397-b033-5411da93dc78 -->

You can write and solve the continuous Euler–Lagrange equations for linear plants. **Next:** [[control-theory/77-optimal-control-8|77 — Optimal Control 8: Euler–Lagrange, Worked]], which changes the plant and the ends and solves the suspension test.

## Related
<!-- bite: f25928ad-ea42-415f-b59c-e2cdaa79547a -->
- Previous: [[control-theory/75-optimal-control-6|75 — Optimal Control 6: The Riccati Equation, Worked]] — [[control-theory/75-optimal-control-6|lesson 75]] swept prices step by step; this lesson lets the steps melt into continuous time.


- [[control-theory/optimal-control-problem-bank|Optimal control problem bank]]: problems 3.2-2 to 3.2-6.
- [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]]: the suspension and circuit state equations.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 55766f81-0915-4662-ab91-b5c7a70dfb5b -->

**Level:** Advanced. **Covers:** The same recipe for continuous-time plants: the Euler–Lagrange equations, solved on an inductor.

It carries four formula-first worked examples (a leakier plant, a free end, an unstable plant and the suspension test solved), each pictured, plus a runnable simulation check.

**Where it sits:** part 7 of 8 on optimal control.

**Source:** the author's optimal-control problem sheets, from F. L. Lewis, *Optimal Control*, section 3.2 (problems 3.2-2 to 3.2-6). Numbers and the figure are checked in `scripts/diagrams/control_theory.py`.
