---
id: 2e4bc6b0-6c02-48a3-b93e-2a498a56a7dd
---

# State Space 1: States and the State Equation

[[control-theory/36-root-locus-1|Lesson 36]] to [[control-theory/55-inverse-nyquist-plots-2|lesson 55]] judged one loop at a time through one transfer function. What if a system has four motors and six ways to move — how do you write a model that holds all of it at once?

## Before you start
<!-- bite: 6e4bf2b0-52c4-4bc3-a25f-fe9fb8c7e4e4 -->

You should have read [[control-theory/52-nyquist-4|52 — Nyquist 4: Uncertainty and Fundamental Limits]] (or at least [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]]), and be able to multiply a matrix by a vector ([[mathematics/04-linear-algebra/index|linear algebra]]).

After this lesson you will be able to:

1. say what a state is, and choose states for a mechanical or electrical system;
2. write a system in the form $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$, $\mathbf{y} = C\mathbf{x} + D\mathbf{u}$, and say what each matrix means;
3. turn a second-order differential equation into two first-order ones;
4. give the reasons state space handles many inputs and outputs better than transfer functions.

## What state space is
<!-- bite: 1179eeed-7506-4d49-8428-76f99b970cab -->

Up to now we've described each plant by one transfer function: one input in, one output out. That works beautifully for a car's speed. But a drone has four motors and six ways to move, and they all affect each other. Writing that as transfer functions becomes a matrix of fractions, and the algebra turns ugly fast.

**State space** takes a different route. Instead of one high-order equation, write several first-order ones, one for each quantity that stores energy, and stack them into a vector:

$$\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}, \qquad \mathbf{y} = C\mathbf{x} + D\mathbf{u}$$

Bold letters are vectors, capital letters are matrices. The next sections say what each one is.

## Seeing the state-space form
<!-- bite: f865844b-0bba-489f-b9e4-77c901fb4313 -->

![The state-space form as a loop: the input u goes through B into a sum, the sum is the state's rate of change, an integrator turns it into the state x, A feeds the state back into the sum, C turns the state into the output y, and D carries u straight across to y. For the suspension, B has entries 0 and 0.004, A has rows 0 1 and -64 -8, C picks x1, and D = 0.](images/sweep-ss-block.svg)

Read the loop from left to right. The input $\mathbf{u}$ goes through $B$ and lands on the state's rate of change, $\dot{\mathbf{x}}$. The integrator adds that rate up over time, which gives the state $\mathbf{x}$ itself. The state comes back round through $A$, because how fast it changes depends on where it is now. Finally $C$ picks out what the sensors read, and $D$ is a shortcut from input to output that almost every real plant leaves at zero.

Every state-space model is this one picture. Only the numbers in the four boxes change.

## Think of it like this
<!-- bite: 4bd55800-1ef1-4e47-a49f-65c55b1ee759 -->

A doctor checking a patient doesn't need their whole life story. A handful of numbers, temperature, pulse, blood pressure, breathing rate, tell the doctor where the patient is *right now* and roughly where they're heading. That handful is the patient's state. State space describes a machine the same way: a short list of numbers, and rules for how each number changes.

**Where the analogy stops working.** A patient's vital signs are a rough summary. A system's state is exact: with it and the future inputs, you can predict *everything* that will happen, with no need for any of the past.

## Terms used in state space
<!-- bite: 7c46e3ff-a3b6-4837-9037-c1516f5a1a37 -->

1. **State**: This is the vector $\mathbf{x}$ of $n$ numbers, the smallest set that, together with the future inputs, decides all future behaviour.
2. **Input**: This is the vector $\mathbf{u}$ of the $m$ things you command.
3. **Output**: This is the vector $\mathbf{y}$ of the $p$ things you measure.
4. **System matrix $A$**: This is the $n \times n$ matrix saying how the state changes on its own.
5. **Input matrix $B$**: This is the $n \times m$ matrix saying how each input pushes each state.
6. **Output matrix $C$**: This is the $p \times n$ matrix saying what the sensors see.
7. **Feedthrough $D$**: This is the $p \times m$ matrix linking inputs straight to outputs. It is zero for almost every physical plant, because a real plant can't respond instantly.

## What "state" really means
<!-- bite: 7457d720-bf82-43b6-abba-34266e9945e5 -->

The definition to hold onto: **the state is the smallest set of variables such that, knowing $\mathbf{x}$ now and the inputs from now on, you can work out all future behaviour.**

So the state is a complete summary of the past. Nothing that happened before matters beyond what's in $\mathbf{x}$ now. That's the same "memoryless" idea (the Markov property) that appears in [[ai-engineering/index|reinforcement learning]] and queueing theory, for the same reason.

How to choose states: pick the things that **store energy**, because energy can't change instantly.

1. **Mechanical**: positions (spring energy) and speeds (kinetic energy).
2. **Electrical**: capacitor voltages and inductor currents.
3. **Thermal**: temperatures. **Chemical**: concentrations.

The number of states is the system's order: the number of independent energy stores. The car has one (its speed), so it is first order.

## The suspension in state space
<!-- bite: 7c97c8d0-3f11-4571-a10e-ce7de0072b20 -->

Take the suspension, $m\ddot{x} + c\dot{x} + kx = F$, with $m = 250$, $c = 2000$, $k = 16000$. It stores energy in two places, the spring and the moving mass, so pick two states: position $x_1 = x$ and speed $x_2 = \dot{x}$.

Now write one first-order equation for each:

1. Position changes at the speed: $\dot{x}_1 = x_2$.
2. Speed changes by Newton's law, $\dot{x}_2 = (F - kx_1 - cx_2)/m = -64x_1 - 8x_2 + 0.004F$.

Stack them:

$$\begin{bmatrix}\dot{x}_1 \\ \dot{x}_2\end{bmatrix} = \begin{bmatrix}0 & 1 \\ -64 & -8\end{bmatrix}\begin{bmatrix}x_1 \\ x_2\end{bmatrix} + \begin{bmatrix}0 \\ 0.004\end{bmatrix}F, \qquad y = \begin{bmatrix}1 & 0\end{bmatrix}\mathbf{x}$$

The first row is bookkeeping (the derivative of position *is* speed); **the second row is the physics**. That pattern, plain rows plus one real row, is what every mechanical state-space model looks like.

## Watching the state move
<!-- bite: 037bb0aa-60b8-4fea-b77c-6a25a5842e1f -->

Because the state is a point $(x_1, x_2)$, you can draw it moving. Push the suspension down 5 cm and let go: the point starts at $(-0.05, 0)$ and spirals into the origin as the bounce dies away.

![The suspension's state plotted as position against speed after being released from 5 centimetres below rest: the point spirals clockwise into the origin; on the first swing the speed peaks at 0.22 metres per second and the body overshoots rest by 8 millimetres, and each turn is smaller.](images/ct-suspension-state.svg)

That picture is a **trajectory** in the **state plane**. [[control-theory/87-phase-plane-1|Lesson 87]] turns this one picture into a whole method for nonlinear systems.

## Many coordinate choices, one system
<!-- bite: 7cf0f4bf-e8a4-4e7d-925d-af72fe5ac259 -->

State representations aren't unique. We could have used position and *momentum*, or any mix of the two. Any invertible matrix $T$ gives new states $\mathbf{z} = T\mathbf{x}$ and new matrices

$$\bar{A} = TAT^{-1}, \quad \bar{B} = TB, \quad \bar{C} = CT^{-1}$$

Different coordinates, same system. The **eigenvalues of $A$ don't change** under this swap, which is the first hint that they, not the matrix entries, carry the physical meaning. [[control-theory/57-state-space-2|Lesson 57]] shows they are exactly the poles.

## Why bother
<!-- bite: 9bd60953-9255-4697-aeb9-fc344914f1a1 -->

Transfer functions work fine for one input and one output. The case for state space:

1. **Many inputs and outputs are natural.** $B$ just gets wider and $C$ taller.
2. **Hidden behaviour is visible.** A transfer function only sees input to output. State space shows states that run away inside while the output looks fine: [[control-theory/36-root-locus-1|lesson 36]]'s cancellation trap, now something you can write down.
3. **Time-varying and nonlinear systems fit.** $A(t)$ is no harder to write, and $\dot{\mathbf{x}} = f(\mathbf{x}, \mathbf{u})$ covers nonlinear plants.
4. **Starting conditions are built in.** Transfer functions assume everything starts at rest.
5. **Better numbers.** Matrix calculations are far more reliable than finding roots of high-order polynomials. Beyond about ten states, transfer-function methods become numerically untrustworthy.
6. **It's what the algorithms use.** LQR, the Kalman filter and MPC are all written in state space.

## Many inputs and outputs
<!-- bite: 22b11dd6-f64a-4fc9-ba2b-133b3200a2f5 -->

Here's where state space pays for itself. Nothing in the notation changes: $B$ has one column per actuator, $C$ one row per sensor, and all the analysis applies as it is.

**Coupling** is what makes many-input systems hard classically: input 1 moves outputs 1 *and* 2, so two separate PID loops fight. Classical fixes exist (decoupling networks, closing loops one at a time) but they're painful. **State-space methods don't have the problem**: a state-feedback gain is a matrix, and it handles all the coupling at once.

A drone is the standard example: 12 states (three positions, three speeds, three angles, three spin rates), 4 inputs, and the couplings, tilt moves you sideways and thrust affects everything, are the whole difficulty.

## Worked example 1: a fresh mass, spring and damper in matrices
<!-- bite: d13f36b2-09f6-4c94-b588-ccfed6805ad2 -->

**Formula.** Choose states $x_1 = x$ (position) and $x_2 = \dot{x}$ (speed). Then $\dot{x}_1 = x_2$ and $\dot{x}_2 = (F - kx_1 - cx_2)/m$, stacked as $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$ with $\mathbf{y} = C\mathbf{x} + D\mathbf{u}$.

**Knowns:** $m = 4$ kg, $c = 8$ N·s/m, $k = 32$ N/m, input force $F$, output position $y = x$.

**Want:** $A$, $B$, $C$, $D$, and the state derivative at $x = 0.1$ m, $\dot{x} = -0.2$ m/s, $F = 8$ N $= ?$

## Worked example 1 continued: a fresh mass, spring and damper in matrices
<!-- bite: f404c629-96d3-4319-a2f0-3696128a2834 -->

**Put in the values:** $\dot{x}_2 = F/4 - 8x_1 - 2x_2$, so $A = \begin{bmatrix} 0 & 1 \\ -8 & -2 \end{bmatrix}$, $B = \begin{bmatrix} 0 \\ 0.25 \end{bmatrix}$, $C = \begin{bmatrix} 1 & 0 \end{bmatrix}$ and $D = 0$. At the given state, $\dot{x}_1 = -0.2$ and $\dot{x}_2 = -8(0.1) - 2(-0.2) + 0.25(8) = \mathbf{1.6}$ m/s². The first row is bookkeeping, the second row is Newton's law — the same pattern as the suspension above, with fresh numbers.

![State-space loop for m = 4, c = 8, k = 32: matrix A with rows 0 1 and -8 -2 feeds two integrators for x1 and x2, C picks y = x1, and F enters through B with entries 0 and 0.25 into the second integrator only..](images/ct-w31-33-we1-block.svg)

## Worked example 2: a series RLC circuit in states
<!-- bite: e64058f4-2bac-4901-a2fd-c5bb3a517497 -->

**Formula.** States are the inductor current $i$ and the capacitor voltage $v_C$, the two energy stores. Kirchhoff around the loop gives $L\,di/dt = u - Ri - v_C$ and $C\,dv_C/dt = i$.

**Knowns:** source $u$, $R = 3\ \Omega$, $L = 1$ H, $C = 0.5$ F, with state order $\mathbf{x} = [i,\ v_C]^T$ and output $y = v_C$ (the capacitor voltage).

**Want:** $A$, $B$, $C$, and the derivative at $i = 0.5$ A, $v_C = 2$ V, $u = 10$ V $= ?$

## Worked example 2 continued: a series RLC circuit in states
<!-- bite: 3d8002ac-b470-49c8-a2f1-26250297e6ab -->

**Put in the values:** $di/dt = -3i - v_C + u$ (dividing by $L = 1$) and $dv_C/dt = i/C = 2i$, so $A = \begin{bmatrix} -3 & -1 \\ 2 & 0 \end{bmatrix}$, $B = \begin{bmatrix} 1 \\ 0 \end{bmatrix}$, $C = \begin{bmatrix} 0 & 1 \end{bmatrix}$, $D = 0$. At the given state: $di/dt = -3(0.5) - 2 + 10 = \mathbf{6.5}$ A/s and $dv_C/dt = 2(0.5) = \mathbf{1.0}$ V/s. Note the input enters the **first** row here, because the source pushes the inductor current directly — which row carries the input depends on the physics, not on habit.

![Series RLC circuit with R = 3, L = 1 and C = 0.5: the states are the inductor current i and the capacitor voltage vC, with di/dt = -3i - vC + u and dvC/dt = 2i labelled on the loop.](images/ct-w31-33-we2-rlc.svg)

## Worked example 3: changing coordinates, changing nothing else
<!-- bite: bcfb62da-c39a-49bd-9ae3-cd6f14b71d21 -->

**Formula.** With new states $\mathbf{z} = T\mathbf{x}$, the matrices become $\bar{A} = TAT^{-1}$, $\bar{B} = TB$, $\bar{C} = CT^{-1}$ (lesson text above). Trace and determinant of $A$ are unchanged by the swap.

**Knowns:** the suspension of this lesson, $A = \begin{bmatrix} 0 & 1 \\ -64 & -8 \end{bmatrix}$, $B = \begin{bmatrix} 0 \\ 0.004 \end{bmatrix}$, $C = \begin{bmatrix} 1 & 0 \end{bmatrix}$. Change coordinates with $T = \begin{bmatrix} 1 & 0 \\ 1 & 1 \end{bmatrix}$, so $z_1 = x_1$ and $z_2 = x_1 + x_2$, and $T^{-1} = \begin{bmatrix} 1 & 0 \\ -1 & 1 \end{bmatrix}$.

**Want:** $\bar{A}$, $\bar{B}$, $\bar{C}$, and a check that nothing physical changed $= ?$

## Worked example 3 continued: changing coordinates, changing nothing else
<!-- bite: 8ad395fd-d9fe-4558-8892-8f842cd2cdff -->

**Put in the values:** $\bar{A} = TAT^{-1} = \begin{bmatrix} -1 & 1 \\ -57 & -7 \end{bmatrix}$, $\bar{B} = TB = \begin{bmatrix} 0.004 \\ 0.004 \end{bmatrix}$ and $\bar{C} = CT^{-1} = \begin{bmatrix} 1 & 0 \end{bmatrix}$. Check: trace $= -1 - 7 = \mathbf{-8}$ and determinant $= (-1)(-7) - (1)(-57) = \mathbf{64}$, exactly as for $A$, so the characteristic polynomial $s^2 + 8s + 64$ and its roots $-4 \pm 6.928j$ are unchanged. The input now enters **both** equations, because $z_2$ mixes position (which the force does not push directly) with speed (which it does) — the matrices changed, the system did not.

![Coordinate change z = Tx with T having rows 1 0 and 1 1, drawn as sheared axes on the state plane: the point (0.5, -0.2) becomes z = (0.5, 0.3), while A becomes the matrix with rows -1 1 and -57 -7, trace -8 and determinant 64 unchanged..](images/ct-w31-33-we3-coordinate.svg)

## Runnable check: step the state equation
<!-- bite: 544b714b-3972-4e26-aa07-ffc5ada00c2e -->

Worked example 1 stepped forward with Euler steps of $0.05$ s under a constant force. Save as `state_step.py` and run `python3 state_step.py` — no imports needed:

```python
# Euler steps for WE1: x1dot = x2, x2dot = -8*x1 - 2*x2 + 0.25*F, F = 8 from rest at (0.1, -0.2)
x1, x2, dt = 0.1, -0.2, 0.05
for step in range(41):
    if step % 10 == 0:
        print(f"t={step * dt:.2f} s: x1={x1:.3f}, x2={x2:.3f}")
    x1, x2 = x1 + dt * x2, x2 + dt * (-8 * x1 - 2 * x2 + 0.25 * 8)
print("first-step derivative check at t=0: x2dot = -0.8 + 0.4 + 2.0 = 1.6")
```

You should see:

```text
t=0.00 s: x1=0.100, x2=-0.200
t=0.50 s: x1=0.146, x2=0.318
t=1.00 s: x1=0.290, x2=0.165
t=1.50 s: x1=0.305, x2=-0.098
t=2.00 s: x1=0.246, x2=-0.096
first-step derivative check at t=0: x2dot = -0.8 + 0.4 + 2.0 = 1.6
```

The state starts at $(0.1, -0.2)$, accelerates as worked example 1's derivative says, and oscillates around the forced equilibrium $x_1 = F/k = 8/32 = 0.25$ m: the matrices, stepped, reproduce the mechanics.

## Common pitfalls
<!-- bite: 30b79eca-f94c-4cac-ab5d-9ae724ea2a5d -->

1. **Choosing states that aren't independent.** Position and twice position are one state, not two.
2. **Too few states.** Every independent energy store needs one.
3. **Putting the physics in the wrong row.** In the mechanical pattern, the bookkeeping row is $\dot{x}_1 = x_2$.
4. **Thinking the matrices are unique.** Many correct models exist; their eigenvalues agree.
5. **Putting the input in the wrong row by habit.** In worked example 2 the source enters the current equation, not the voltage one; follow the physics of each state, as worked example 1's bookkeeping row shows.
6. **Expecting a coordinate change to move the poles.** Worked example 3 shears the axes and $\bar{A}$ looks nothing like $A$, yet trace, determinant and roots are identical. If your change moved a pole, the algebra is wrong.

## Limits: states are a modelling choice
<!-- bite: 606de645-42ce-4e98-a7b5-b62a88cf1170 -->

- **Realizations are not unique, and some are fragile.** Worked example 3's mixed coordinates are correct but harder to read; a badly chosen pair can hide a mode ([[control-theory/62-controllability-and-observability-1|lesson 62]]'s unobservable trap) even in a correct-looking model.
- **Numerical trust has a size limit.** The lesson's claim that roots of high-order polynomials go unreliable beyond about ten states is why the matrix form is preferred for large systems; the state form itself is exact only for the linear model written down.
- **Initial conditions are part of the model.** A state-space model must be given $\mathbf{x}(0)$; left at zero by default, every simulation starts from rest whether the machine did or not.

## Check your understanding
<!-- bite: 4e676a53-e28a-42e3-a5f8-24b87c56cb35 -->

Try each one before you open the answer.

1. <!-- q: exact id="6c2f0e91" answer="3" -->
   A circuit has two capacitors and one inductor, all independent. How many states does it need?

   <details><summary>Answer</summary>

   Three: one per independent energy store (two capacitor voltages and one inductor current).

   </details>

2. <!-- q: mcq id="e1b8d3a4" -->
   A car body is modelled as $m\ddot{y} + ky = u$ with state $\mathbf{x} = [y,\ \dot{y}]^T$. What is the matrix $A$?

   - [ ] $\begin{bmatrix}0 & 1 \\ k/m & 0\end{bmatrix}$
   - [x] $\begin{bmatrix}0 & 1 \\ -k/m & 0\end{bmatrix}$
   - [ ] $\begin{bmatrix}1 & 0 \\ 0 & -k/m\end{bmatrix}$
   - [ ] $\begin{bmatrix}0 & -k/m \\ 1 & 0\end{bmatrix}$

   <details><summary>Answer</summary>

   $\dot{x}_1 = x_2$ and $\dot{x}_2 = (u - ky)/m = -(k/m)x_1 + u/m$. So $A = \begin{bmatrix}0 & 1 \\ -k/m & 0\end{bmatrix}$ and $B = \begin{bmatrix}0 \\ 1/m\end{bmatrix}$.

   </details>

3. <!-- q: exact id="8a4d2f60" answer="-1" accept="−1" -->
   A source drives a 1 Ω resistor and a 1 H inductor in series. With the inductor current $x$ as the state, the voltage balance is $u = 1 \cdot x + 1 \cdot \dot{x}$. In $\dot{x} = ax + bu$, what is $a$?

   <details><summary>Answer</summary>

   $\dot{x} = -x + u$, so $a = -1$ (and $b = 1$).

   </details>

4. <!-- q: gap id="b7e0c5d2" answers="0|zero;instantly|instantaneously|immediately" -->
   For almost every physical plant $D$ is ___, because a real plant can't respond to its input ___.

   <details><summary>Answer</summary>

   Zero; instantly. Every output takes some time to react.

   </details>

5. <!-- q: open id="f04c9a18" -->
   Why do engineers choose energy-storing quantities as states?

   <details><summary>Answer</summary>

   Stored energy can't change instantly, so those quantities are continuous and summarise the system's past. Knowing them now, plus the future inputs, is enough to predict everything, which is the definition of a state.

   </details>

## Check your understanding: worked problems
<!-- bite: e3263b0d-91a3-42cc-9748-7cdcf8fd2a29 -->

Work each one on paper first, then check.

1. <!-- q: exact id="ba8062ee-e0b3-4dbc-bef3-4cab50f28ad9" answer="-0.1" sigfigs="2" -->
   A mass-spring-damper has $m = 2$ kg, $c = 6$ N·s/m and $k = 18$ N/m, with states $[x, \dot{x}]^T$ and input $F$. At $x = 0.2$ m and $\dot{x} = 0.1$ m/s with $F = 4$ N, what is $\ddot{x}$?

   <details><summary>Answer</summary>

   $\dot{x}_2 = -(k/m)x - (c/m)\dot{x} + F/m = -9(0.2) - 3(0.1) + 0.5(4) = \mathbf{-0.1}$ m/s².

   </details>

2. <!-- q: exact id="b5015c26-faa8-43e8-8f45-88a09013b198" answer="-0.0833" sigfigs="2" accept="-0.0833|-1/12" -->
   A tank has area $A = 3$ m² and linear outlet resistance $R_f = 4$ s/m² ([[control-theory/12-modelling-10|lesson 12]]), with state $h$ and inflow $q_i$. In $\dot{h} = ah + bq_i$, what is $a$?

   <details><summary>Answer</summary>

   $a = -1/(AR_f) = -1/12 = \mathbf{-0.0833}$ per second (and $b = 1/A = 0.333$).

   </details>

3. <!-- q: mcq id="5bdf1032-3891-4483-a387-1ab91feb97c8" -->
   A system has $A = \begin{bmatrix} 0 & 1 \\ -20 & -6 \end{bmatrix}$. A coordinate change gives $\bar{A}$ with trace $-6$ and determinant $20$. What stayed the same?

   - [ ] The matrices themselves
   - [x] The characteristic polynomial $s^2 + 6s + 20$, hence the poles
   - [ ] The input matrix $B$
   - [ ] The state $\mathbf{x}$

   <details><summary>Answer</summary>

   Trace $=-6$ and determinant $=20$ fix $s^2 + 6s + 20$ for both matrices: the poles are physical, the coordinates are bookkeeping (worked example 3).

   </details>

4. <!-- q: gap id="a2ebf70f-563b-4c50-8e77-7e7a229ae638" answers="energy|stores;eigenvalues" -->
   States are chosen as quantities that store ___, so they cannot jump. Under a coordinate change the matrix entries change but the ___ of $A$ do not.

   <details><summary>Answer</summary>

   Energy stores (continuous, summarising the past); eigenvalues, which are the poles of [[control-theory/57-state-space-2|lesson 57]].

   </details>

5. <!-- q: exact id="1d421b76-4b0a-4c13-a105-3e27a90c3808" answer="2" -->
   A circuit has one independent capacitor and one independent inductor. How many states does it need, and what is the dimension of $A$?

   <details><summary>Answer</summary>

   Two states (the capacitor voltage and the inductor current), so $A$ is $\mathbf{2 \times 2}$.

   </details>

## Before moving on
<!-- bite: e75f4452-cff0-4aad-baff-f334ed30c662 -->

You can choose states and write a system as $A$, $B$, $C$, $D$. **Next:** [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]], which solves the state equation and shows that the eigenvalues of $A$ are the poles you already know.

## Related
<!-- bite: 6856d7f1-e67a-4912-803a-d58b53bbbfa5 -->

- Previous: [[control-theory/55-inverse-nyquist-plots-2|55 — Inverse Nyquist Plots 2: The Inverse Plot, Worked]] — the last classical lesson before this change of language.
- [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]]: the state plane, used for nonlinear systems.
- [[mathematics/04-linear-algebra/index|Linear algebra]]: matrices and vectors.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: d141f04d-0c6d-48d9-9ded-69a53912a067 -->

**Level:** Advanced. **Covers:** the state-space form, what a state is and how to choose one, the suspension as a state-space model, changes of coordinates, why state space, and many-input systems.

**Where it sits:** lesson 56 of 122, part 1 of 5 on state space, and the first lesson of modern control.

**Source:** `[reference]`, assembled from standard control texts. Questions 2 and 3 are based on problems 3.2-3 and 3.2-4 of the author's optimal-control problem sheets (see the [[control-theory/optimal-control-problem-bank|problem bank]]). The trajectory comes from `scripts/diagrams/control_theory.py`.
