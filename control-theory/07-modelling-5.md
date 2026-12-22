---
id: 8a21710f-0ded-4cd6-9d07-63fd98c81782
---

# Modelling 5: Translational Mechanical Systems

A mechanical system moving in straight lines is built from masses, springs and dampers, and writing Newton's law at each moving point gives its transfer function.

## Before you start
<!-- bite: 0c06ea5a-e55d-462b-8ba8-7ec852350ed7 -->

You should have read [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]], including mesh analysis with Cramer's rule.

After this lesson you will be able to:

1. write the force law for a mass, a spring and a damper, and its $s$-domain "impedance";
2. draw a mechanical network and write the equation at each displacement;
3. find the transfer function of a two-mass system with Cramer's rule;
4. combine springs in parallel and in series, and use the force-voltage analogy.

## What this lesson covers
<!-- bite: d6c5efcd-066b-44c9-95d1-7a7ceeb1399c -->

[[control-theory/20-time-response-2|Lesson 20]] met the suspension as one mass on a spring and damper. Real machines have several masses joined by springs and dampers: a car body and its wheels, a train of carriages, a building's floors. This lesson gives the method that handles all of them: write Newton's law at every point that can move, transform, and solve, the same way mesh analysis handled loops.

## Think of it like this
<!-- bite: 13e06b46-2a2a-4fe4-9a0f-5d6d3baa749e -->

Picture two trolleys joined by a spring, the first also tied to a wall by another spring. Push the first: it moves, stretches the spring between them, and that spring tugs the second. Each trolley only "feels" the springs and dampers touching it. Write down what each one feels, and you've described the whole train.

**Where the analogy stops working.** Trolleys are easy to picture; a model of a building with twenty floors isn't. The method doesn't care: one equation per moving point, however many there are.

## The three elements
<!-- bite: 88a66f03-a5c2-40f0-95b2-c1146b7829ce -->

| Element | Force law | In $s$ |
| --- | --- | --- |
| Mass $M$ | $F = M\ddot{x}$ | $Ms^2$ |
| Spring $K$ | $F = K(x_1 - x_2)$ | $K$ |
| Damper $B$ | $F = B(\dot{x}_1 - \dot{x}_2)$ | $Bs$ |

A spring pulls in proportion to how much it's stretched, the **difference** of its two ends' positions; a damper (a dashpot: a piston in oil) resists the **difference** of their speeds. If one end is fixed to the ground, that end's position is zero. $K$ is in N/m and $B$ in N·s/m.

## Springs together
<!-- bite: fc168b20-216f-44f3-8be5-6ee8257a7bb2 -->

Two springs on the same mass, side by side (in **parallel**), both stretch by $x$: $F = k_1x + k_2x$, so they act like one spring of stiffness $k_1 + k_2$.

Two springs end to end (in **series**), with the join at position $y$ (the textbook's example 1): $F = k_2(x - y)$ and $0 = k_1y + k_2(y - x)$. Eliminate $y$ and $F = \dfrac{k_1k_2}{k_1 + k_2}x$: softer than either.

So springs combine like conductances, the opposite of resistors. With $k_1 = 300$ and $k_2 = 600$ N/m: parallel 900, series 200.

## The method: one equation per displacement
<!-- bite: c40bdf93-eda2-4952-b9ae-b94417204f91 -->

1. Draw the **mechanical network**: a node for each mass's displacement, with each spring and damper as a link between nodes (or to the ground).
2. At each node, write: **applied force = mass term + every spring and damper force pulling back**, each using the difference between its two ends.
3. Take the Laplace transform, starting from rest.
4. Solve the equations for the output, by substitution or Cramer's rule.

In $s$, the equation at a node always has the same shape: **(sum of everything connected to this node) × this displacement − (what's connected to each neighbour) × that displacement = applied force.** Exactly like mesh analysis.

## A two-mass system
<!-- bite: 18772c00-fd09-4c5f-ad5a-fecf1c00fe7b -->

The textbook's example 3: mass $m_1$ tied to the wall by $k_1$; mass $m_2$ tied to the other wall by $k_3$; between them a spring $k_2$ and a damper $b$. The force $f$ pushes $m_1$.

At $x_1$: $F = (m_1s^2 + bs + k_1 + k_2)X_1 - (bs + k_2)X_2$

At $x_2$: $0 = -(bs + k_2)X_1 + (m_2s^2 + bs + k_2 + k_3)X_2$

By Cramer's rule:

$$\frac{X_1}{F} = \frac{m_2s^2 + bs + k_2 + k_3}{(m_1s^2 + bs + k_1 + k_2)(m_2s^2 + bs + k_2 + k_3) - (bs + k_2)^2}$$

## Seeing the two-mass system
<!-- bite: d2ac1b2e-8ede-4372-b64c-f0ea1483f2c3 -->

![The two-mass system: m1 tied to the left wall by spring k1, m2 tied to the right wall by spring k3, and between them spring k2 beside damper b. Force f pushes m1; x1 and x2 are the two displacements. Below, the two node equations.](images/sweep-two-mass.svg)

The picture is the textbook's example 3. Each mass has its own displacement, so there are two equations. Look at what touches each mass: $m_1$ touches $k_1$, $k_2$ and $b$, and its equation's diagonal term collects all of them ($m_1s^2 + bs + k_1 + k_2$). $k_2$ and $b$ touch both masses, so they are the only things that appear off the diagonal, as $-(bs + k_2)$.

## The two-mass system with numbers
<!-- bite: 785cab20-9931-485b-b02c-afa15b78d1a2 -->

Set every value to 1. Then each diagonal term is $a = s^2 + s + 2$ and the shared term is $b = s + 1$, so the denominator is $a^2 - b^2 = (a - b)(a + b)$:

$$\frac{X_1}{F} = \frac{s^2 + s + 2}{(s^2 + 1)(s^2 + 2s + 3)}$$

Predict before reading on: why is there an undamped pair of poles at $\pm j$, when the system has a damper?

The poles at $\pm j$ are the mode where **both masses move together**, the same distance in the same direction. The spring and damper between them are never stretched, so the damper does nothing, and the masses bounce on the wall springs for ever. The other pair, $s^2 + 2s + 3$, is the mode where they move in opposite directions, which does work the damper, so it decays. A damper only damps the motions that move its two ends relative to each other.

## Seeing the two motions
<!-- bite: e8decc95-1feb-40e5-b85c-861f2f34ab59 -->

![With every value 1. Left: both masses start 0.1 m to the right and move together; the middle spring and damper never stretch, so they swing for ever at 1 rad/s, the poles at plus and minus j. Right: the masses start 0.1 m apart in opposite directions; that works the damper, and the motion dies away within about 5 s, the poles of s² + 2s + 3.](images/sweep-two-mass-modes.svg)

These are the two ways the masses can move on their own, simulated with every value set to 1.

Left: start both masses 0.1 m to the right. They move as one (the two curves lie on top of each other), the middle spring and damper never change length, and the swing at 1 rad/s never dies. That is $s^2 + 1$.

Right: start them 0.1 m apart, one each way. Now they move in opposite directions, the damper is worked hard, and the motion is gone within about 5 s. That is $s^2 + 2s + 3$, with poles at $-1 \pm 1.41j$.

## The force-voltage analogy
<!-- bite: 5fc5e3d8-89dc-4e98-98c5-dc8c6f33297d -->

Compare a node equation, $F = (Ms^2 + Bs + K)X$, with a series RLC loop, $V = (Ls + R + 1/(Cs))I$. Writing it with speed $sX$ instead of displacement, they match term by term:

1. **Force** ↔ voltage.
2. **Speed** ↔ current.
3. **Mass** ↔ inductance, **damper** ↔ resistance, **spring** ↔ 1/capacitance.

That's why the textbook can show (its example 13) a mechanical system and an electrical circuit with identical transfer functions. Engineers once built analogue computers on exactly this: model the machine as a circuit and measure the circuit.

## From the equations to state space
<!-- bite: a04ab873-ca42-4cca-8322-c4bbf799e24a -->

The same node equations give a state-space model ([[control-theory/56-state-space-1|lesson 56]]) with each mass's position and speed as states. The textbook's example 5 does this for two masses, with $x_2$ as the output, giving a 4-state model. That's the bridge from this lesson to the modern methods.

## Worked example 1: one mass, spring and damper, with numbers
<!-- bite: 19fc3a1f-4421-4eb6-9360-4e65e8521a6e -->

**Formula.** $F = (Ms^2 + Bs + K)X$ at the mass, so $X/F = 1/(Ms^2 + Bs + K)$; settled displacement under a steady $F$ is $F/K$ (put $s = 0$).

**Knowns:** $M = 3$ kg, $B = 12$ N·s/m, $K = 60$ N/m, all beside the mass, and a steady push $F = 120$ N applied at $t = 0$.

**Want:** the transfer function, its poles, and the settled displacement $= ?$

## Worked example 1 continued: one mass, spring and damper, with numbers
<!-- bite: 193398af-4a77-46af-bfcb-dc633a5657bf -->


**Put in the values:** $X/F = \mathbf{1/(3s^2 + 12s + 60)}$. Dividing by 3: $s^2 + 4s + 20 = 0$, poles $\mathbf{-2 \pm 4j}$ — a damped wobble ($\omega_n = \sqrt{20} \approx 4.47$, $\zeta \approx 0.45$). Settled displacement $= 120/60 = \mathbf{2}$ m. The picture shows the cost of the light damping: a peak of 2.42 m at about 0.79 s before it rings down to 2 m.

![A mass of 3 kilograms on a spring of 60 newtons per metre with damping 12, pushed by a steady 120 newtons. The transfer function is 1 over (3 s squared plus 12 s plus 60), poles at minus 2 plus or minus 4j. The displacement peaks at 2.42 metres at about 0.79 seconds and settles at 2 metres.](images/sweep-w29-05-single.svg)

## Worked example 2: springs in parallel, then in series
<!-- bite: ecf1d516-9ff5-43d3-8a43-c6cee5e94e86 -->

**Formula.** Parallel stiffnesses add: $k_{par} = k_1 + k_2$. Series stiffnesses combine as $k_{ser} = k_a k_b/(k_a + k_b)$.

**Knowns:** $k_1 = 200$ N/m and $k_2 = 500$ N/m side by side on one mass; that pair then joined end to end with $k_3 = 350$ N/m.

**Want:** the parallel stiffness, then the series combination $= ?$

## Worked example 2 continued: springs in parallel, then in series
<!-- bite: fe93d467-dfec-4191-8d2c-1bc87cfd977b -->


**Put in the values:** parallel $200 + 500 = \mathbf{700}$ N/m (both springs stretch by the same $x$, so their forces add). Series: $(700 \times 350)/(700 + 350) = 245000/1050 = \mathbf{233}$ N/m. The slip this guards against: adding series springs would claim $700 + 350 = 1050$ N/m, nearly five times too stiff. Series springs share one force, so the softest dominates — exactly the opposite of parallel.

![Springs combined. Top: 200 and 500 newtons per metre in parallel on one mass act as one spring of 700 newtons per metre. Bottom: that 700 combination in series with a 350 spring acts as one spring of 233 newtons per metre, softer than either part.](images/sweep-w29-05-springs.svg)

## Worked example 3: the two-mass system with real numbers
<!-- bite: ea379955-918e-40da-bca4-29a1bd818df9 -->

**Formula.** The node equations from "A two-mass system", with $X_1/F$ by Cramer's rule: numerator $=$ the far diagonal term $M_2s^2 + Bs + k_2 + k_3$, denominator $=$ (near diagonal)(far diagonal) $-$ (shared term)$^2$.

**Knowns:** $m_1 = 1$ kg, $m_2 = 2$ kg, $k_1 = 10$ N/m to the left wall, $k_3 = 30$ N/m to the right wall, and between the masses $k_2 = 20$ N/m with damper $b = 4$ N·s/m. Force $F$ pushes $m_1$.

**Want:** $X_1/F$, and the static deflections under a steady 100 N $= ?$

## Worked example 3 continued: the two-mass system with real numbers
<!-- bite: 5a86495d-79b0-4528-8ce5-265be9db72c7 -->


**Put in the values:** the diagonals are $s^2 + 4s + 30$ and $2s^2 + 4s + 50$, the shared term is $4s + 20$, so

$$\frac{X_1}{F} = \frac{2s^2 + 4s + 50}{2s^4 + 12s^3 + 110s^2 + 160s + 1100}$$

At DC the damper terms vanish and only the springs remain: $X_1/F = 50/1100$, so a steady 100 N gives $x_1 = \mathbf{4.55}$ m and, from the second row, $x_2 = \mathbf{1.82}$ m. Cross-check on the algebra: put $F = 100$ into the static springs, $10x_1 + 20(x_1 - x_2) = 100$ and $20(x_2 - x_1) + 30x_2 = 0$ — the second gives $x_1 = 2.5x_2$, and the first then gives $55x_2 = 100$. Same numbers, no transform needed.

![A two-mass system with m1 equals 1, m2 equals 2, wall springs k1 equals 10 and k3 equals 30, a middle spring k2 equals 20 and damper b equals 4. Force f pushes m1. The transfer function X1 over F has numerator 2 s squared plus 4 s plus 50 and denominator 2 s to the fourth plus 12 s cubed plus 110 s squared plus 160 s plus 1100. Under a steady 100 newtons the static deflections are x1 equals 4.55 metres and x2 equals 1.82 metres.](images/sweep-w29-05-two-mass-values.svg)

## Common pitfalls
<!-- bite: 03e19614-1d8b-4e74-b1be-44bf7bc9e076 -->

1. **Writing a spring force with one end's position only.** Use the difference, unless that end is fixed.
2. **Getting the off-diagonal sign wrong.** Coupling terms are always subtracted.
3. **Adding series springs.** Series springs combine as $k_1k_2/(k_1 + k_2)$.
4. **Expecting a damper to damp every mode.** It only damps motion that stretches it.
5. **Adding series springs.** Worked example 2: 700 in series with 350 is 233 N/m, not 1050. Series combine by $k_ak_b/(k_a + k_b)$.
6. **Forgetting the mass term vanishes at DC.** In worked example 3 the settled deflections come from the springs alone; $Ms^2$ and $Bs$ are zero at $s = 0$. A static calculation that keeps them has a spurious term.

## Check your understanding
<!-- bite: 5819140b-7d7f-4001-844b-4048fe7ea7ca -->

Try each one before you open the answer.

1. <!-- q: exact id="3c8e1d57" answer="240" -->
   Springs of 400 N/m and 600 N/m are joined end to end. What is their combined stiffness, in N/m?

   <details><summary>Answer</summary>

   $400 \times 600/(400 + 600) = 240$ N/m.

   </details>

2. <!-- q: mcq id="9a4f2b60" -->
   A mass $M$ is attached to a wall by a spring $K$ and a damper $B$ side by side, and pushed by force $f$. What is $X/F$?

   - [x] $1/(Ms^2 + Bs + K)$
   - [ ] $Ms^2 + Bs + K$
   - [ ] $1/(Ms^2 + K)$
   - [ ] $K/(Ms^2 + Bs)$

   <details><summary>Answer</summary>

   $F = (Ms^2 + Bs + K)X$, so $X/F = 1/(Ms^2 + Bs + K)$.

   </details>

3. <!-- q: mcq id="e6b30c84" -->
   In a two-mass system, the coupling spring $k_2$ and damper $b$ join $x_1$ and $x_2$. What is the coefficient of $X_2$ in the equation at $x_1$?

   - [ ] $+(bs + k_2)$
   - [x] $-(bs + k_2)$
   - [ ] $-k_2$ only
   - [ ] $m_2s^2$

   <details><summary>Answer</summary>

   The coupling elements appear with a minus sign: $-(bs + k_2)X_2$.

   </details>

4. <!-- q: gap id="1d7c5a38" answers="inductance;resistance" -->
   In the force-voltage analogy, mass corresponds to ___ and a damper corresponds to ___.

   <details><summary>Answer</summary>

   Inductance; resistance. (A spring corresponds to 1/capacitance.)

   </details>

5. <!-- q: open id="b52d9e07" -->
   Two equal masses are each tied to a wall by a spring, and joined to each other by a damper only. One mode of vibration never dies out. Which one, and why?

   <details><summary>Answer</summary>

   The mode where the masses move together, in step. The damper sits between them and only resists their relative motion; when they move together it isn't stretched, so it removes no energy, and that mode oscillates on the wall springs for ever.

   </details>

## Limits: linear springs and dampers only
<!-- bite: 72f902a1-2415-42c5-a2ba-60adffc07678 -->

- **Springs stiffen or soften with stretch** in real machines, and dampers are often quadratic in speed ([[control-theory/10-modelling-8|lesson 10]]). The node equations are exact only for the linear laws in the table.
- **The ground is assumed fixed.** A moving base changes every spring and damper force from a position to a _difference_ — the picture in worked example 3 has both ends of $k_2$ moving, which is precisely why differences, not absolutes, go in the equations.
- **Cramer's rule scales badly.** Fine for two masses; a twenty-floor building wants the state-space form of [[control-theory/56-state-space-1|lesson 56]], not a 20×20 determinant by hand.

## Check your understanding: worked problems
<!-- bite: 4b735d4c-7ac8-4654-975a-8b337693547e -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="8d496d6e" answer="0.25" sigfigs="2" -->
   A mass $M = 4$ kg has a damper $B = 2$ N·s/m and a spring $K = 16$ N/m beside it. What is the real part of the poles of $X/F$?

   <details><summary>Answer</summary>

   $X/F = 1/(4s^2 + 2s + 16)$; dividing by 4, $s^2 + 0.5s + 4 = 0$ gives $s = -0.25 \pm 1.98j$, so the real part is $\mathbf{-0.25}$.

   </details>

2. <!-- q: exact id="bafed9f3" answer="171.43" sigfigs="3" -->
   Springs of 300 N/m and 400 N/m are joined end to end. What is their combined stiffness, in N/m?

   <details><summary>Answer</summary>

   Series: $(300 \times 400)/(300 + 400) = 120000/700 = \mathbf{171}$ N/m.

   </details>

3. <!-- q: exact id="6cf79e33" answer="900" -->
   Springs of 250 N/m and 650 N/m are side by side on the same mass. What is their combined stiffness, in N/m?

   <details><summary>Answer</summary>

   Parallel: $250 + 650 = \mathbf{900}$ N/m.

   </details>

4. <!-- q: gap id="8d490a63" answers="1/60|0.016667" -->
   In the force–voltage analogy for a system with spring $K = 60$ N/m, the equivalent capacitance is $C = $ ___ F (the spring corresponds to $1/C$).

   <details><summary>Answer</summary>

   $C = 1/K = 1/60 \approx \mathbf{0.0167}$ F, with inductance $= M$ and resistance $= B$.

   </details>

5. <!-- q: exact id="4d4c245d" answer="2.5" sigfigs="2" -->
   A mass is held by a spring of 40 N/m. A steady force of 100 N is applied. What is the settled displacement, in metres?

   <details><summary>Answer</summary>

   $x = F/K = 100/40 = \mathbf{2.5}$ m, the $s = 0$ value with the mass and damper terms gone.

   </details>

## Before moving on
<!-- bite: dcff8a5c-1e3d-46f7-8323-4b29ea3acd1c -->

You can model translational mechanical systems with any number of masses. **Next:** [[control-theory/08-modelling-6|08 — Modelling 6: Rotational Systems, Gears and the DC Motor]].

## Related
<!-- bite: be464b80-a61e-4ad4-8772-7231eceb5a29 -->

- Previous: [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]] — mesh analysis there is node equations here.
- [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]]: the same equations as states.
- [[continuum-mechanics/index|Continuum Mechanics]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 225f609b-e12e-4b1d-b3aa-6df562876564 -->

**Level:** Intermediate. **Covers:** mass, spring and damper laws, springs in parallel and series, mechanical networks and node equations, a two-mass system by Cramer's rule, and the force-voltage analogy.

**Where it sits:** lesson 7 of 122, part 5 of 10 on modelling.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 6 (sections 2 to 4, examples 1 to 5 and 13). Numbers checked in `scripts/diagrams/control_theory.py`; new worked-example pictures and their numbers from `scripts/diagrams/control_sweep.py`.
