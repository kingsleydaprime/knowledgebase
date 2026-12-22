---
id: 4ca2ea53-ff87-4f08-94ee-7bf12097890c
---

# State Space 4: From Transfer Function to State Space

[[control-theory/57-state-space-2|Lesson 57]] turned matrices into transfer functions — so how do you go the other way and build matrices from a transfer function you were handed?

## Before you start
<!-- bite: 4760d6a9-9a02-467f-b64f-24b8727e9515 -->

You should have read [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]], and know what a companion (controllable canonical) form looks like.

After this lesson you will be able to:

1. write a state-space model for an electrical network from its loop or node equations;
2. decompose a transfer function with a constant numerator into phase-variable form;
3. handle a numerator polynomial, putting its coefficients into $C$;
4. find the characteristic equation from a differential equation, a transfer function or a state equation, and check they agree.

## What decomposition is
<!-- bite: afbb4570-14f0-4b3b-b80c-c00be1319c03 -->

Lesson State Space 2 went from state space to a transfer function with $G(s) = C(sI - A)^{-1}B + D$. Much of the work goes the other way: **decomposition**, turning a transfer function (or a differential equation) into state equations. You'll need it whenever a design method, like pole placement or a Kalman filter, wants state space but the plant came to you as a transfer function.

## Think of it like this
<!-- bite: 7f7ec643-8344-44fa-a12a-220448f78f51 -->

A recipe written as one long sentence is hard to follow. Breaking it into numbered steps, each using the result of the step before, makes it easy to run one step at a time. Decomposition breaks one high-order equation into a chain of first-order steps, each state being the derivative of the one before.

**Where the analogy stops working.** A recipe's steps are unique. A system can be broken into steps in infinitely many ways; phase-variable form is just the most mechanical one.

## Terms used in decomposition
<!-- bite: 856caa3d-49e7-44d4-9512-322a2531044c -->

1. **Decomposition**: This is breaking one high-order equation into a chain of first-order equations, one per state. Phase-variable form is the mechanical version.
2. **Phase variables**: These are also known as **phase-variable states**. They are the output and its successive derivatives, $x_1 = y$, $x_2 = \dot{y}$, and so on.
3. **Controllable canonical form**: This is the phase-variable form under its other common name. The denominator coefficients sit in the bottom row of $A$.
4. **Characteristic equation**: This is the polynomial set to zero that gives the poles. It can be read from the differential equation, the denominator, or $\det(sI - A)$ — all three agree.
5. **Kirchhoff's laws**: These say voltages around a loop sum to zero and currents into a node sum to zero. For circuits they supply the component relations between states and inputs.
## Phase variables
<!-- bite: 4ea1c0ff-307f-44c6-aa81-769847d8a961 -->

For a differential equation $\dddot{y} + a_2\ddot{y} + a_1\dot{y} + a_0y = b_0u$, choose the output and its derivatives as states, the **phase variables**:

$$x_1 = y, \quad x_2 = \dot{y}, \quad x_3 = \ddot{y}$$

Then each state's derivative is the next state, and the last comes from the equation itself:

$$\dot{x}_1 = x_2, \qquad \dot{x}_2 = x_3, \qquad \dot{x}_3 = -a_0x_1 - a_1x_2 - a_2x_3 + b_0u$$

$$A = \begin{bmatrix}0 & 1 & 0 \\ 0 & 0 & 1 \\ -a_0 & -a_1 & -a_2\end{bmatrix}, \quad B = \begin{bmatrix}0 \\ 0 \\ b_0\end{bmatrix}, \quad C = \begin{bmatrix}1 & 0 & 0\end{bmatrix}$$

Ones above the diagonal, the negated denominator coefficients along the bottom row (in reverse order), the input into the last state.

## Seeing the integrator chain
<!-- bite: 3abdfd60-ad9d-4645-8541-337145eb43d8 -->

![Phase variables as a chain of three integrators. The input, scaled by b0, joins a sum whose output is the third derivative of y. The integrators turn it into x3 = y double dot, then x2 = y dot, then x1 = y. Each state is tapped and fed back through a2, a1 and a0 with a minus sign.](images/sweep-phase-chain.svg)

Phase variables as a picture: three integrators in a row. Whatever goes into an integrator is the derivative of what comes out. So the sum on the left makes $\dddot{y}$. One integration gives $x_3 = \ddot{y}$, the next gives $x_2 = \dot{y}$, and the last gives $x_1 = y$.

The chain itself gives the plain rows, $\dot{x}_1 = x_2$ and $\dot{x}_2 = x_3$. The three feedback taps through $a_2$, $a_1$ and $a_0$, each with a minus sign, give the bottom row.

## Worked: a constant numerator
<!-- bite: 416b2ce0-b88c-47ea-b008-7fba82e69316 -->

$\dfrac{C(s)}{R(s)} = \dfrac{24}{s^3 + 9s^2 + 26s + 24}$. Predict the bottom row of $A$ before reading on.

The differential equation is $\dddot{c} + 9\ddot{c} + 26\dot{c} + 24c = 24r$, so

$$A = \begin{bmatrix}0 & 1 & 0 \\ 0 & 0 & 1 \\ -24 & -26 & -9\end{bmatrix}, \qquad B = \begin{bmatrix}0 \\ 0 \\ 24\end{bmatrix}, \qquad C = \begin{bmatrix}1 & 0 & 0\end{bmatrix}$$

The bottom row is $-24, -26, -9$: the denominator, constant term first, with signs flipped.

## Seeing the worked model
<!-- bite: cac60780-c659-4db9-b07d-c38a591302a6 -->

![The three phase variables of 24/(s³ + 9s² + 26s + 24) after a unit step. x1, the output, rises smoothly to 1 with no overshoot, since the poles -2, -3 and -4 are all real. x2, its slope, peaks at 0.75. x3, the slope of x2, peaks at 1.86, then goes negative as the rise slows.](images/sweep-pv-worked.svg)

The model you just built, given a unit step. Purple is $x_1 = y$: it climbs smoothly to 1 with no overshoot, because the poles $-2$, $-3$ and $-4$ (the roots of $s^3 + 9s^2 + 26s + 24$) are all real.

Green is $x_2$, the slope of the purple curve. It peaks at 0.75, at the moment $y$ is climbing fastest. Orange is $x_3$, the slope of the green curve. It crosses zero right where green peaks, and goes negative as the climb slows. Each state really is the derivative of the one before.

## A numerator polynomial
<!-- bite: 1763a0b0-055a-491b-8fd8-1640b13d34c1 -->

When the numerator has $s$ terms, $\dfrac{b_2s^2 + b_1s + b_0}{s^3 + a_2s^2 + a_1s + a_0}$, split the transfer function into two blocks in series:

1. $\dfrac{1}{s^3 + a_2s^2 + a_1s + a_0}$, from $R$ to an internal signal $X_1$: this is phase-variable form with $B = [0, 0, 1]^T$.
2. $b_2s^2 + b_1s + b_0$, from $X_1$ to $C$: the output is $b_0x_1 + b_1\dot{x}_1 + b_2\ddot{x}_1 = b_0x_1 + b_1x_2 + b_2x_3$.

So $A$ is unchanged, $B = [0, 0, 1]^T$, and **the numerator's coefficients go into $C$**: $C = [b_0, b_1, b_2]$.

Worked: $\dfrac{s^2 + 7s + 2}{s^3 + 9s^2 + 26s + 24}$ has the same $A$ as before, $B = [0, 0, 1]^T$, and $C = [2,\ 7,\ 1]$. Checking with $C(sI - A)^{-1}B$ at a couple of test values of $s$ gives back exactly this transfer function.

## An electrical network
<!-- bite: f8ad0e7c-c9ce-438b-b927-3d742438d86b -->

For a circuit, use the energy-storage variables (capacitor voltages, inductor currents) as states, as [[control-theory/56-state-space-1|lesson 56]] said. Write each component law so that the derivative of a state is alone on the left:

1. Inductor: $L\,\dfrac{di_L}{dt} = v_L$, so $\dfrac{di_L}{dt} = \dfrac{v_L}{L}$.
2. Capacitor: $C\,\dfrac{dv_C}{dt} = i_C$, so $\dfrac{dv_C}{dt} = \dfrac{i_C}{C}$.

Then use Kirchhoff's laws to write $v_L$ and $i_C$ in terms of the states and the input. For the series RLC circuit with states $x_1 = v_C$ and $x_2 = i$:

$$\dot{x}_1 = \frac{1}{C}x_2, \qquad \dot{x}_2 = \frac{1}{L}\big(v - x_1 - Rx_2\big)$$

## Seeing the circuit's states
<!-- bite: df8d3a8b-698a-4512-ae78-1343e3ac9d52 -->

![The series RLC circuit of lesson 05, R = 1 ohm, L = 1 H, C = 0.25 F, with states x1 = the capacitor voltage and x2 = the current. With a 1 V step the current surges to 0.36 A at 0.68 s and rings down to 0, while the capacitor voltage overshoots to 1.44 V at 1.62 s and settles at 1 V.](images/sweep-rlc-states.svg)

The series RLC circuit from [[control-theory/05-modelling-3|lesson 05]], with $R = 1$ Ω, $L = 1$ H and $C = 0.25$ F. The state equations become $\dot{x}_1 = 4x_2$ and $\dot{x}_2 = v - x_1 - x_2$.

Switch on 1 V. The current (orange) surges first, to 0.36 A at 0.68 s, and then rings down to zero as the capacitor fills. The capacitor voltage (purple) follows behind, overshoots to 1.44 V, and settles at 1 V. [[control-theory/05-modelling-3|Lesson 05]] only showed the purple curve. State space gives you both energy stores at once.

## Characteristic equations agree
<!-- bite: bc0a8796-96e8-406d-9bd3-46eb91fc0a18 -->

The characteristic equation can be read three ways, and they must agree:

1. **From the differential equation**: replace each derivative by a power of $s$ on the left side. For $\dddot{y} + 9\ddot{y} + 26\dot{y} + 24y$: $s^3 + 9s^2 + 26s + 24 = 0$.
2. **From the transfer function**: its denominator set to zero.
3. **From the state equation**: $\det(sI - A) = 0$.

For the phase-variable $A$ above, expanding $\det(sI - A)$ along its last row gives $s^3 + 9s^2 + 26s + 24$ directly: the companion form is built so that this works.

## Worked example 1: a second-order transfer function with a constant numerator
<!-- bite: cc831f18-00f9-4e1a-9d3a-549bcb3197b6 -->

**Formula.** Denominator $s^2 + a_1s + a_0$ gives $A = \begin{bmatrix}0 & 1 \\ -a_0 & -a_1\end{bmatrix}$, $B = \begin{bmatrix}0 \\ b_0\end{bmatrix}$, $C = \begin{bmatrix}1 & 0\end{bmatrix}$.

**Knowns:** $G(s) = 12/(s^2 + 5s + 6)$, starting from rest, driven by a unit step.

**Want:** $A$, $B$, $C$, and the states at $t = 1$ s $= ?$

## Worked example 1 continued: a second-order transfer function with a constant numerator
<!-- bite: 9f85ab8e-0fce-4e27-97df-e0300e4ab6f9 -->

**Put in the values:** $A = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 12\end{bmatrix}$, $C = \begin{bmatrix}1 & 0\end{bmatrix}$. The step response is $x_1(t) = 2 - 6e^{-2t} + 4e^{-3t}$, so $x_1(1) = \mathbf{1.387}$ and its slope state is $x_2(1) = 12e^{-2} - 12e^{-3} = \mathbf{1.027}$. The output settles at $12/6 = \mathbf{2}$, the DC gain.

![Phase variables for 12 over (s squared plus 5s plus 6) under a unit step: output x1 rises to settle at 2 while its slope x2 rises then falls back to zero as the output settles.](images/ct-w32-35-second-order.svg)

## Worked example 2: the numerator polynomial moves to the output
<!-- bite: 170c16e3-a446-4995-a5ef-412ef38cde5c -->

**Formula.** Split off $1/(\text{denominator})$ with $B = [0,\ 1]^T$; the numerator coefficients then form $C$.

**Knowns:** $G(s) = (2s + 4)/(s^2 + 5s + 6)$, unit step from rest.

**Want:** $A$, $B$, $C$, the settled output, and $y(1) = ?$

## Worked example 2 continued: the numerator polynomial moves to the output
<!-- bite: f57cefd9-6952-4c2e-8407-fc972b8c6bfe -->

**Put in the values:** $A$ is unchanged, $\begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$; $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$ and $C = \begin{bmatrix}4 & 2\end{bmatrix}$ (constant term first). The settled output is $4/6 = \mathbf{0.667}$ and $y(t) = 2/3 - (2/3)e^{-3t}$, so $y(1) = \mathbf{0.633}$. The numerator went into $C$, not $B$: the input still enters only the last state equation.

![Output for (2s plus 4) over (s squared plus 5s plus 6) under a unit step, rising smoothly to settle at 0.667 with y at 1 second equal to 0.633.](images/ct-w32-35-numerator.svg)

## Worked example 3: a series RL circuit from its component laws
<!-- bite: ea934033-11a8-4639-b5be-0ae90421537d -->

**Formula.** Inductor: $\dot{i} = v_L/L$; write $v_L$ from Kirchhoff's voltage law, which says the source voltage equals the resistor drop plus the inductor drop.

**Knowns:** $R = 3\ \Omega$, $L = 2$ H in series, source stepped to $v = 6$ V, current starting at zero.

**Want:** the state equation, the settled current, and $i(1) = ?$

## Worked example 3 continued: a series RL circuit from its component laws
<!-- bite: ddc080e1-25d6-4782-b910-8a04e2e23b6f -->

**Put in the values:** $2\dot{i} = 6 - 3i$, so $\dot{i} = -1.5i + 0.5v$: $A = [-1.5]$, $B = [0.5]$. Settled current is $6/3 = \mathbf{2}$ A and $i(t) = 2(1 - e^{-1.5t})$, so $i(1) = \mathbf{1.554}$ A. One energy store, one state — the electrical twin of worked example 1's chain.

![Current in a series RL circuit with R equals 3 ohms and L equals 2 henrys after a 6 volt step, following 2 times (1 minus e to minus 1.5t), reaching 1.554 amperes at 1 second and settling at 2 amperes.](images/ct-w32-35-rl.svg)

## Common pitfalls
<!-- bite: ee5869d8-3c36-4595-b525-949a6f10a0f1 -->

1. **Reversing the bottom row.** It runs $-a_0, -a_1, -a_2$, constant term first.
2. **Putting the numerator into $B$.** With a polynomial numerator, $B = [0, 0, 1]^T$ and the numerator goes into $C$.
3. **Choosing non-energy states for a circuit.** Use capacitor voltages and inductor currents.
4. **Expecting decomposition to be unique.** Phase-variable form is one of infinitely many correct models.

5. **Using derivative states for a circuit.** Capacitor voltages and inductor currents are the states; output derivatives are not stored energy and mislead Kirchhoff's equations.
6. **Forgetting the step settles by DC gain.** Worked example 1 settles at $12/6 = 2$, not at $12$; the denominator constant is part of the answer.
## Limits: decomposition choices
<!-- bite: 27692ecb-d756-4c8f-8e7b-dc94f1a6d67a -->

- **Phase variables can be badly scaled.** If $y$ is metres, $\ddot{y}$ may be orders larger; badly balanced states degrade later numerics ([[control-theory/57-state-space-2|lesson 57]]).
- **A numerator zero at $s = 0$ hides steady output.** $C$ then has a zero constant entry and the DC gain is zero, however lively the transient looks.
- **Decomposition is not unique.** Modal and observable forms give the same transfer function; phase-variable form is chosen for hand work, not physical meaning.
- **Cancellations shrink the model.** A factor common to numerator and denominator disappears from the smallest realisation while the mode stays in the plant ([[control-theory/57-state-space-2|lesson 57]]).

## Check your understanding
<!-- bite: 4e0e00cb-5dab-4fd6-bb6a-9776d9b6a839 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6e0b3c98" -->
   What is the bottom row of the phase-variable $A$ for $\dfrac{10}{s^3 + 4s^2 + 7s + 5}$?

   - [x] $[-5,\ -7,\ -4]$
   - [ ] $[-4,\ -7,\ -5]$
   - [ ] $[5,\ 7,\ 4]$
   - [ ] $[0,\ 0,\ 10]$

   <details><summary>Answer</summary>

   The negated denominator coefficients, constant term first: $-5, -7, -4$.

   </details>

2. <!-- q: mcq id="1d8c4a70" -->
   In phase-variable form for $\dfrac{3s^2 + 5s + 2}{s^3 + 6s^2 + 11s + 6}$, what is $C$?

   - [ ] $[1,\ 0,\ 0]$
   - [x] $[2,\ 5,\ 3]$
   - [ ] $[3,\ 5,\ 2]$
   - [ ] $[6,\ 11,\ 6]$

   <details><summary>Answer</summary>

   The numerator's coefficients, constant first: $C = [2, 5, 3]$, with $B = [0, 0, 1]^T$.

   </details>

3. <!-- q: exact id="f7a29e3b" answer="3" -->
   A transfer function's denominator is $s^3 + 2s^2 + 3s + 4$. How many states does its phase-variable model have?

   <details><summary>Answer</summary>

   Three: one per order of the denominator.

   </details>

4. <!-- q: mcq id="8b5e1f26" -->
   $\ddot{y} + 5\dot{y} + 6y = u$. What is $\det(sI - A)$ for its phase-variable model?

   - [x] $s^2 + 5s + 6$
   - [ ] $s^2 - 5s - 6$
   - [ ] $s^2 + 6s + 5$
   - [ ] $5s + 6$

   <details><summary>Answer</summary>

   $A = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$, so $\det(sI - A) = s(s + 5) + 6 = s^2 + 5s + 6$: the same as the differential equation's characteristic equation.

   </details>

5. <!-- q: open id="c3f0e5a1" -->
   Why does a numerator polynomial end up in $C$, not $B$, in phase-variable form?

   <details><summary>Answer</summary>

   The transfer function is split into the denominator part, which drives the phase variables from the input with $B = [0, 0, 1]^T$, followed by the numerator part, which forms the output as a weighted sum of $x_1$ and its derivatives. Those derivatives are the other states, so the weights, the numerator's coefficients, become the output matrix $C$.

   </details>

## Check your understanding: worked problems
<!-- bite: ddb13f4c-a478-43f8-b862-77047c749a8f -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="13de739c" answer="-3" -->
   For $18/(s^2 + 4s + 3)$ in phase-variable form, what is the bottom-left entry of $A$?

   <details><summary>Answer</summary>

   The bottom row is the negated denominator coefficients, constant term first: $-a_0 = \mathbf{-3}$.

   </details>

2. <!-- q: exact id="aa505791" answer="4" -->
   A transfer function has denominator $s^4 + 3s^3 + 5s^2 + 2s + 1$. How many states does its phase-variable model have?

   <details><summary>Answer</summary>

   One state per order of the denominator: $\mathbf{4}$.

   </details>

3. <!-- q: mcq id="421742e0" -->
   For $(3s + 1)/(s^2 + 5s + 6)$ in phase-variable form, what is $C$?

   - [x] $[1,\ 3]$
   - [ ] $[1,\ 0]$
   - [ ] $[3,\ 1]$
   - [ ] $[6,\ 1]$

   <details><summary>Answer</summary>

   The numerator coefficients, constant term first, become $C = [1,\ 3]$; $B = [0,\ 1]^T$ carries the input.

   </details>

4. <!-- q: exact id="e1661692" answer="6" -->
   What is the DC gain of $18/(s^2 + 4s + 3)$?

   <details><summary>Answer</summary>

   **Formula.** DC gain is the $s = 0$ value: $18/3 = \mathbf{6}$.

   </details>


## Before moving on
<!-- bite: ff9028a0-2eab-43c4-8730-7bd4ad16667f -->

You can turn a transfer function or differential equation into state space. **Next:** [[control-theory/60-state-space-5|60 — State Space 5: Solving the State Equation with Laplace]], because [[control-theory/60-state-space-5|lesson 60]] solves the model you just built by hand.

## Related
<!-- bite: 15403219-7475-4cc4-97a4-2b13603eccf0 -->

- Previous: [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]] — converting the other way.
- [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]]: the circuit equations.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 352ba89e-a3b3-4c75-8a47-0999aa1dc488 -->

**Level:** Intermediate. **Covers:** phase variables, decomposition with a constant numerator and with a numerator polynomial, state equations of a circuit, and characteristic equations three ways.

**Where it sits:** lesson 59 of 122, part 4 of 5 on state space.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 5 (sections 2 to 6); examples after N. S. Nise. Checked numerically in `scripts/diagrams/control_theory.py`.
