---
id: dfe59854-4dfd-43ec-a2de-beeed1978784
---

# Nonlinear Systems

**A nonlinear system is one where doubling the input doesn't simply double the output.**

## Before you start
<!-- bite: 37d9f3f6-26a4-4400-96ef-e0f59cfe330e -->

You should have read [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]] (linearisation) and [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]] (writing a system as first-order equations).

After this lesson you will be able to:

1. say what makes a system nonlinear, and name five hard nonlinearities found in real hardware;
2. find the equilibrium points of a nonlinear system;
3. describe five behaviours that have no linear equivalent;
4. explain why stability becomes a local property with a region of attraction.

## What a nonlinear system is
<!-- bite: b8974bce-52f1-4fa1-8f56-400b9763dc70 -->

What happens when doubling the input no longer doubles the output? Everything from [[control-theory/03-modelling-1|lesson 03]] to [[control-theory/85-digital-control-4|lesson 85]] assumed linearity: double the input, double the output; add two inputs, add their outputs. That's called **superposition**, and every tool so far (transfer functions, Bode plots, eigenvalues) depends on it.

Real systems aren't linear. [[control-theory/10-modelling-8|Lesson 10]] already met the fix for *smooth* curves: linearise around an operating point, $\sin\theta \approx \theta$ for small angles. This part of the subject is about what that fix misses: nonlinearities you can't linearise away, and behaviours that only nonlinear systems have.

The running example from here on is the **pendulum**: with angle $x_1$ and angular speed $x_2$,

$$\dot{x}_1 = x_2, \qquad \dot{x}_2 = -10\sin x_1$$

where 10 is $g/L$ for a pendulum about a metre long.

## Seeing superposition fail
<!-- bite: 3a3d82d2-6730-46f7-ada4-4b0c9ab361de -->

![The pendulum against its linearisation. From 0.3 rad the curves almost coincide, periods 2.00 s and 1.99 s. From 2.5 rad the real pendulum hangs near the top and swings with a period of 3.26 s, while the linear model still says 1.99 s.](images/sweep-pendulum-nonlinear.svg)

The pendulum (purple) against its linearisation, $\dot{x}_2 = -10x_1$ (grey dashed). Released from 0.3 rad, the two curves almost coincide: periods of 2.00 s and 1.99 s. Released from 2.5 rad, the real pendulum lingers near the top, and its period stretches to 3.26 s. The linear model still says 1.99 s.

In a linear system, a bigger start just gives a bigger copy of the same motion. Here the shape and the timing change with the size of the start. That's what losing superposition looks like.

## Think of it like this
<!-- bite: bd787aa8-b1ad-4644-a8fc-8024888019df -->

Push a child on a swing gently and they swing back and forth, a little further for a little more push. Push really hard and they go over the top, all the way round: a completely different kind of motion, not just "more swinging". That's nonlinearity: big pushes don't just give bigger answers, they give different ones.

**Where the analogy stops working.** A swing's nonlinearity is smooth and easy to see. Many machine nonlinearities are sudden, a valve that does nothing until pushed past 5%, a gear with play in it, and they hide inside the hardware until they cause an oscillation.

## Terms used in nonlinear systems
<!-- bite: 4a310858-6ddf-4686-9882-b99f88d2ec55 -->

1. **Nonlinear system**: This is a system that fails superposition — doubling the input does not double the output, and two inputs together do not give the sum of their separate outputs.
2. **Equilibrium point**: This is a state where every derivative is zero for $\dot{\mathbf{x}} = f(\mathbf{x})$, found by solving $f(\mathbf{x}) = 0$. A nonlinear system can have several, with different stabilities.
3. **Hard nonlinearity**: This is a sharp-cornered effect — saturation, dead zone, backlash, Coulomb friction, hysteresis — that no Taylor series smooths away and no tangent line represents.
4. **Region of attraction**: This is the set of starting states that end up at a given equilibrium. For nonlinear systems, "stable" is incomplete until the region is stated.

## Hard nonlinearities
<!-- bite: 7b358961-1811-4eaa-a387-a89ce5ae98d6 -->

Some nonlinearities are sharp corners that no Taylor series can smooth away:

1. **Saturation**: every actuator has a limit. [[control-theory/32-pid-control-1|Lesson 32]]'s windup came from this.
2. **Dead zone**: a valve that doesn't move for the first 5% of its command.
3. **Backlash**: play in a gearbox; the output doesn't move until the slack is taken up, and it depends on which way you were going.
4. **Coulomb friction**: a constant force opposing motion that flips sign at zero speed. It's why a position loop can hunt around its setpoint for ever.
5. **Hysteresis**: the output depends on history, as in magnets and piezo actuators.

![Input-output curves of three hard nonlinearities: saturation, a straight line that flattens at plus and minus a limit; a dead zone, flat around zero and then straight; and backlash, a parallelogram where the output only moves once the input has crossed the gap, with a different path going up and going down.](images/ct-hard-nonlinearities.svg)

## Equilibrium points
<!-- bite: 15b3eefe-d943-4edd-b7a1-84baffb2f266 -->

An **equilibrium point** is a state where, once there, the system stays for ever: all the derivatives are zero. For $\dot{\mathbf{x}} = f(\mathbf{x})$, solve $f(\mathbf{x}) = 0$.

For the pendulum: $x_2 = 0$ and $-10\sin x_1 = 0$, so $x_1 = 0, \pm\pi, \pm2\pi, \ldots$ Physically there are just two: **hanging straight down** ($x_1 = 0$) and **balanced straight up** ($x_1 = \pi$). Before reading on: which is stable?

Hanging down: nudge it and it swings back. Balanced up: nudge it and it falls. A linear system has exactly one equilibrium (or a whole line of them); **a nonlinear system can have several isolated ones, with different stability.** [[control-theory/91-phase-plane-5|Lesson 91]] shows how to classify each from its linearisation.

## Behaviours with no linear equivalent
<!-- bite: d7d5f0ec-869e-4f67-bea1-d80cf86e2c79 -->

1. **Multiple equilibria**: the pendulum's two, a switch with two stable states ([[control-theory/91-phase-plane-5|lesson 91]]'s tunnel-diode circuit).
2. **Limit cycles**: a self-sustaining oscillation at a fixed size, whatever the starting point. A linear oscillator's size depends on how you started it; a limit cycle's doesn't ([[control-theory/93-limit-cycles-1|lesson 93]] and [[control-theory/95-limit-cycles-3|lesson 95]]).
3. **Finite escape time**: blowing up to infinity in a *finite* time, not just growing exponentially. $\dot{x} = x^2$ from $x(0) = 1$ has solution $x = 1/(1 - t)$, which reaches infinity at $t = 1$.
4. **Chaos**: bounded, perfectly deterministic, yet unpredictable in practice, as in the Lorenz weather model ([[control-theory/103-lyapunov-stability-5|lesson 103]]).
5. **Amplitude-dependent behaviour**: small and large inputs give different *kinds* of response, like the swing going over the top.

## Stability becomes local
<!-- bite: b745f743-ae7f-438b-99e0-fca7cdf4cc34 -->

That last behaviour breaks the mental model most. For a linear system, stability is a yes-or-no fact about the whole system. For a nonlinear one, **a system can be stable for small disturbances and unstable for large ones.**

The pendulum shows it: from hanging down, a small nudge just swings and settles (with friction), but a big enough shove sends it over the top. So stability becomes a property of an equilibrium **plus a region around it**: the **region of attraction**, the set of starting states that end up there.

Remember this one: for nonlinear systems, "is it stable?" becomes "**stable for which starting states?**" The next nine lessons give the tools: the phase plane, which draws the answer for two-state systems ([[control-theory/87-phase-plane-1|lesson 87]] to [[control-theory/92-phase-plane-6|lesson 92]]), and Lyapunov's method, which proves it for any number of states ([[control-theory/99-lyapunov-stability-1|lesson 99]] to [[control-theory/106-lyapunov-stability-8|lesson 106]]).

## Worked example 1: three equilibria, classified
<!-- bite: bac5b44f-5bf6-4f0a-90b2-5021700fcaa0 -->

In words first: a cubic restoring term creates three resting states — the middle one throws you off, the outer two hold you.

**Formula.** Equilibria from $f(\mathbf{x}) = 0$; types from the Jacobian eigenvalues at each ([[control-theory/91-phase-plane-5|lesson 91]]'s recipe, previewed here): all real parts negative is stable, any positive is unstable.

**Knowns:** $\dot{x}_1 = x_2$, $\dot{x}_2 = 2x_1 - x_1^3 - 0.5x_2$.

**Want:** all equilibria and the Jacobian type at each $= ?$

## Worked example 1 continued: three equilibria, classified
<!-- bite: b03332a4-0b17-4e1e-91eb-b498608417c5 -->

**Put in the values:** $x_2 = 0$ and $x_1(2 - x_1^2) = 0$ give $(0,0)$ and $(\pm\sqrt{2}, 0) = \mathbf{(\pm1.41, 0)}$. The Jacobian is $\begin{bmatrix}0 & 1\\2 - 3x_1^2 & -0.5\end{bmatrix}$: at $\pm1.41$ the entry is $-4$, eigenvalues $\mathbf{-0.25 \pm 1.98j}$ (stable foci); at the origin it is $+2$, eigenvalues $\mathbf{1.19, -1.69}$ (a saddle). One equation, three rest states, two behaviours — impossible for any linear system.

![Phase portrait with saddle at the origin and stable foci at plus and minus 1.41, trajectories spiralling into the foci.](images/ct-w33-50-we1-equilibria-jacobian.svg)

## Worked example 2: escaping in finite time
<!-- bite: 46ae0c5e-56ba-4c9d-8d07-112839e7077a -->

In words first: a quadratic growth term does not merely grow fast — it reaches infinity at a calculable moment.

**Formula.** $\dot{x} = x^2$ with $x(0) = x_0$ solves to $x(t) = 1/(1/x_0 - t)$; escape when the denominator vanishes, at $t = 1/x_0$.

**Knowns:** (a) $\dot{x} = x^2$, $x_0 = 0.5$. (b) $\dot{x} = 2x^2$, $x_0 = 1$.

**Want:** both escape times $= ?$

## Worked example 2 continued: escaping in finite time
<!-- bite: c15c7f3b-6c55-4750-9b15-3d9ce8e3fabe -->

**Put in the values:** (a) $t_{esc} = 1/0.5 = \mathbf{2}$ s. (b) With the factor 2, $x = 1/(1 - 2t)$, escape at $\mathbf{0.5}$ s. No linear system does this: $e^{+\infty}$ is never reached in finite time. In hardware the "escape" is the model leaving its region of validity — a blow-up in the equations is nature telling you the model stopped describing the plant.

![Two blow-up curves reaching infinity at times 2 seconds and 0.5 seconds.](images/ct-w33-50-we2-escape.svg)

## Worked example 3: doubling the input quadruples the output
<!-- bite: 1f2006b9-f6ce-43c4-a257-8ef35d16899e -->

In words first: the cheapest superposition test there is — double the input and watch the output refuse to follow.

**Formula.** Steady state of $\dot{x} = -x + u^2$ is $x = u^2$; superposition would predict $x$ proportional to $u$.

**Knowns:** inputs $u = 1$ and $u = 2$, starting from rest.

**Want:** both steady outputs, against the linear prediction $= ?$

## Worked example 3 continued: doubling the input quadruples the output
<!-- bite: 9569bcba-3899-443c-8395-04bd6cb8cdcc -->

**Put in the values:** $u = 1$ settles at $x = \mathbf{1}$; $u = 2$ settles at $x = \mathbf{4}$, where a linear system (calibrated at $u = 1$) predicts $2$. The output grew by four where superposition promised two — the system's *character*, not just its size, depends on the signal level. That is why transfer functions, fitted at one level, quietly expire at another.

![Bars showing steady output 1 at input 1 and output 4 at input 2, against the linear guess of 2.](images/ct-w33-50-we3-superposition.svg)

## Runnable check: classify the three equilibria
<!-- bite: 0882de46-1e1f-4b7e-85f8-03f587023d6f -->

Worked example 1 as the quadratic formula applied at each equilibrium. Save as `equilibria_check.py` and run `python3 equilibria_check.py` from the folder containing it:

```python
import cmath, math
# Cubic system (WE1): equilibria and Jacobian eigenvalues at each.
def eig(a, b, c, d):
    tr, det = a+d, a*d-b*c; disc = cmath.sqrt(tr*tr-4*det)
    return (tr+disc)/2, (tr-disc)/2
for x1 in (-math.sqrt(2), 0.0, math.sqrt(2)):
    e = eig(0, 1, 2-3*x1*x1, -0.5)
    print(f"x1={x1:+.2f}: eig {e[0]:.2f}, {e[1]:.2f}")
```

You should see:

```text
x1=-1.41: eig -0.25+1.98j, -0.25-1.98j
x1=+0.00: eig 1.19+0.00j, -1.69-0.00j
x1=+1.41: eig -0.25+1.98j, -0.25-1.98j
```

Two stable foci ($\pm1.41$) and one saddle (origin), matching the picture — and a reminder that the classification is per-equilibrium, never global.

## Common pitfalls
<!-- bite: 63579fec-4d8b-44d5-ac58-2e8fc47aff2e -->

1. **Linearising a hard nonlinearity.** Saturation and backlash have corners; a tangent line says nothing useful about them.
2. **Assuming one equilibrium.** Solve $f(\mathbf{x}) = 0$ fully; there may be several.
3. **Calling a nonlinear system "stable" without saying where.** State the equilibrium and the region.
4. **Expecting bigger inputs to give proportionally bigger outputs.** Check large signals separately.

## Common pitfalls continued: points and tangency
<!-- bite: b339ee99-8d9b-42ca-a0a9-db97b35d5748 -->

5. **Linearising away from an equilibrium.** A Jacobian evaluated mid-flight describes no rest state and classifies nothing. Solve $f(\mathbf{x}) = 0$ first, then differentiate there.
6. **Reading a centre from the Jacobian alone.** Eigenvalues on the imaginary axis decide nothing by themselves ([[control-theory/91-phase-plane-5|lesson 91]]); the cubic terms you dropped are the tie-breakers.

## Limits: local truth, global surprises
<!-- bite: decd6586-45a3-4517-90b7-5926c2d3777e -->

- **Stability statements are local.** "Stable" without an equilibrium and a region of attraction is half a sentence (worked example 1 has all three kinds in one system).
- **Hard nonlinearities defeat smooth tools.** Saturation, backlash and friction have corners, so linearisation, describing functions and phase portraits must be chosen per nonlinearity, not by habit.
- **Finite escape ends the model.** When a solution blows up in finite time (worked example 2), the equations have stopped describing hardware — treat it as the boundary of validity, not a prediction of infinity.

## Check your understanding
<!-- bite: 9662d4d2-c129-41c4-b0ff-456a189183e8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4f1d8b26" -->
   A motor's driver ignores commands smaller than 0.3 V and responds normally above. Which nonlinearity is this?

   - [ ] Saturation
   - [x] Dead zone
   - [ ] Backlash
   - [ ] Hysteresis

   <details><summary>Answer</summary>

   A dead zone: no output for small inputs, then normal behaviour.

   </details>

2. <!-- q: mcq id="9b3c0e71" -->
   What are the equilibrium points of $\dot{x}_1 = x_2$, $\dot{x}_2 = x_1 - x_1^3$?

   - [ ] Only $(0, 0)$
   - [x] $(0, 0)$, $(1, 0)$ and $(-1, 0)$
   - [ ] $(1, 1)$ and $(-1, -1)$
   - [ ] None

   <details><summary>Answer</summary>

   $x_2 = 0$ and $x_1(1 - x_1^2) = 0$, so $x_1 = 0, 1, -1$.

   </details>

3. <!-- q: exact id="c6e2a058" answer="0.5" accept="1/2" -->
   $\dot{x} = x^2$ starts at $x(0) = 2$. Its solution is $x = 1/(1/x_0 - t)$. At what time does it escape to infinity?

   <details><summary>Answer</summary>

   When $1/2 - t = 0$, at $t = 0.5$: a finite escape time.

   </details>

4. <!-- q: mcq id="1a7f5d93" -->
   Which behaviour can a linear system show?

   - [ ] A limit cycle whose size doesn't depend on the starting point
   - [ ] Two separate stable equilibrium points
   - [x] A sustained oscillation whose size depends on the starting point
   - [ ] Escaping to infinity in finite time

   <details><summary>Answer</summary>

   A linear system with poles on the imaginary axis oscillates for ever, at a size set by its starting state. The other three need nonlinearity.

   </details>

5. <!-- q: open id="e3d70b4c" -->
   Explain, using the pendulum, why "is it stable?" isn't enough of a question for a nonlinear system.

   <details><summary>Answer</summary>

   Hanging down, a damped pendulum returns after a small nudge, but a big enough shove sends it over the top to another equilibrium. So its stability depends on how big the disturbance is. The useful question is which starting states return, its region of attraction.

   </details>

## Check your understanding: worked problems
<!-- bite: 1383c9c9-a740-4eca-91b3-4688782fdac2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="06fab690" answer="3" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = 4x_1 - x_1^3$, how many equilibrium points are there in the plane (counting each $(\pm2, 0)$ and $(0,0)$ once)?

   <details><summary>Answer</summary>

   $x_2 = 0$ and $x_1(4 - x_1^2) = 0$: $x_1 = 0, \pm2$, so $\mathbf{3}$ equilibria.

   </details>

2. <!-- q: exact id="fbdfc25c" answer="0.1667" sigfigs="3" -->
   $\dot{x} = 3x^2$ starts at $x(0) = 2$. Its solution reaches infinity when $1/(3x_0) - t = 0$ in the scaled form $x = 1/(3(1/(3x_0) - t))$... in short, escape time $= 1/(3x_0)$. At what time does it escape?

   <details><summary>Answer</summary>

   $t_{esc} = 1/(3 \times 2) = \mathbf{0.167}$ s — finite, as no linear system allows.

   </details>

3. <!-- q: exact id="64786c14" answer="9" -->
   $\dot{x} = -x + u^2$ settles where $x = u^2$. What is the steady output for $u = 3$?

   <details><summary>Answer</summary>

   $x = 9$: tripling the input multiplies the output by nine, not three.

   </details>

4. <!-- q: mcq id="1ec5a2de" -->
   A valve command must exceed 5% before the valve moves at all, then responds normally. Which hard nonlinearity is this?

   - [ ] Saturation
   - [x] Dead zone
   - [ ] Backlash
   - [ ] Coulomb friction

   <details><summary>Answer</summary>

   A dead zone: no output inside the band, normal behaviour outside it — and no tangent line describes either part honestly.

   </details>

## Before moving on
<!-- bite: a4f1a7df-a5ca-4ea1-860f-6e89b92feaa0 -->

You can find equilibria, name hard nonlinearities and say why stability is local. **Next:** [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]], a way of *seeing* every possible motion of a two-state system in one picture.

## Related
<!-- bite: 2432212e-4328-45a2-bb27-b61ff0bcfe9f -->
- Previous: [[control-theory/85-digital-control-4|85 — Digital Control 4: Discretising a Controller, Worked]] — the last of the linear story; this lesson leaves superposition behind.


- [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]]: linearisation and its limits.
- [[robotics/index|Robotics]]: where most nonlinear control gets applied.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: daab857a-eb87-47e0-956a-639e7dd09e61 -->

**Level:** Advanced. **Covers:** superposition and why it fails, hard nonlinearities, equilibrium points, behaviours with no linear equivalent, and local stability with a region of attraction.

It carries three formula-first worked examples (three equilibria classified, finite escape times, and a failed superposition test), each pictured, plus a runnable equilibrium-classification check.

**Where it sits:** lesson 86 of 122, the opening of the nonlinear part ([[control-theory/86-nonlinear-systems|lesson 86]] to [[control-theory/115-adaptive-control-mrac-and-self-tuning-regulators|lesson 115]]).

**Source:** `[reference]`, assembled from standard control texts, with the pendulum example from the author's nonlinear-control lecture notes (F. Abdollahi, *Nonlinear Control*, lecture 2, Amirkabir University of Technology). Diagram from `scripts/diagrams/control_theory.py`.
