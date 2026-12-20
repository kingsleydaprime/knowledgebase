---
id: e7410d4a-4abf-4df9-a4ae-28db59f070b0
---

# Phase Plane 3: Linearising Around an Equilibrium

Lesson 85 catalogued linear portraits — how do you classify the several equilibria of a nonlinear system?

## Before you start
<!-- bite: 7ea01b82-7634-470d-976a-e6d70c0648b9 -->

You should have read [[control-theory/85-phase-plane-2|85 — Phase Plane 2: The Equilibria of Linear Systems]], and be able to take partial derivatives.

After this lesson you will be able to:

1. find a nonlinear system's equilibria and compute its Jacobian at each one;
2. classify each equilibrium as a node, focus or saddle from the Jacobian's eigenvalues;
3. explain why that works for nodes, foci and saddles but not for centres;
4. describe a bistable system and its separatrix.

## What linearising around an equilibrium means
<!-- bite: b92d9eab-97ff-4955-8bb3-b66c643a93dd -->

Lesson 85 catalogued every linear equilibrium. A nonlinear system can have several equilibria (lesson 83), and we'd like to classify each without drawing the whole portrait. The idea: **zoom in close enough to an equilibrium and the nonlinear system looks linear.** So linearise there, read off the type from lesson 85, and you know the local behaviour.

There are two ways to get the qualitative picture of a second-order nonlinear system:

1. generate the global phase portrait by computer;
2. linearise about each equilibrium and study the behaviour near each one, without drawing anything.

This lesson is the second way, and it explains what the first way shows.

## Think of it like this
<!-- bite: 3ce460d5-b522-4d16-95d9-c2203bde77dc -->

The Earth is round, but your street looks flat. Zoomed in close enough, a curved surface looks like a flat one, and a map of your street drawn as if the Earth were flat works fine. Linearising is drawing that flat street map around each equilibrium.

**Where the analogy stops working.** On a street the flat map is always good enough. Around an equilibrium where the linear picture is "on the fence" (a centre, circling for ever), the tiny curvature you ignored decides whether the real system spirals in or out, and the flat map can't tell you.

## Terms used in linearising around equilibria
<!-- bite: e8e09182-8acf-4453-a619-d0167d1e4bf8 -->

1. **Jacobian matrix**: This is the matrix of partial derivatives $\partial f_i/\partial x_j$ evaluated *at one equilibrium*. Its eigenvalues classify that equilibrium exactly as in lesson 85.
2. **Linearisation (local model)**: This is the linear system $\dot{y} = Ay$ for perturbations $y$ about the equilibrium. It is honest only near the point it was taken at.
3. **Separatrix**: This is a curve in the portrait — usually a trajectory into a saddle — that divides starts by where they end up.
4. **Bistable**: This describes a system with two stable equilibria (and a saddle between them), used as a one-bit memory: which stable state you are in is the stored bit.

## The Jacobian
<!-- bite: 503967ef-4734-44e1-ba1c-f13f2abb6617 -->

Let $(x_{10}, x_{20})$ be an equilibrium of $\dot{x}_1 = f_1(x_1, x_2)$, $\dot{x}_2 = f_2(x_1, x_2)$, with $f_1$ and $f_2$ smooth there. Write the state as the equilibrium plus a small perturbation, $x_1 = x_{10} + y_1$, $x_2 = x_{20} + y_2$, and expand in a Taylor series. The constant terms are zero (it's an equilibrium), and dropping the higher-order terms leaves

$$\dot{y} = Ay, \qquad A = \frac{\partial f}{\partial x}\bigg|_{x_0} = \begin{bmatrix}\partial f_1/\partial x_1 & \partial f_1/\partial x_2 \\ \partial f_2/\partial x_1 & \partial f_2/\partial x_2\end{bmatrix}_{x_0}$$

That matrix of partial derivatives is the **Jacobian**. The rule, in words: **if the origin of the linearised system is a stable or unstable node, a stable or unstable focus, or a saddle, then near the equilibrium the nonlinear system behaves the same way.**

## Seeing the Jacobian as a slope
<!-- bite: 28650c66-4f43-4add-8f9f-81d3b6cd7e42 -->

![The pendulum's restoring acceleration -10 sin x1. At the bottom, x1 = 0, the tangent has slope -10: pulled back, stable. At the top, x1 = pi, the tangent has slope +10: pushed away, unstable.](images/sweep-jacobian-slopes.svg)

For the pendulum, the entry of the Jacobian that matters is $\partial f_2/\partial x_1$, the slope of $-10\sin x_1$. At the bottom, the tangent (green) has slope $-10$: move the angle a little and the acceleration pulls it back. At the top, the tangent (red) has slope $+10$: move it a little and the acceleration pushes it further away.

Near each point, the curve and its tangent line agree. Linearisation replaces the curve by that line, and the sign of the slope already tells you which equilibrium is stable.

## The pendulum's two equilibria
<!-- bite: a16039e5-bc6f-4dcf-ba14-5e764eb9c52f -->

For the pendulum with friction, $\dot{x}_1 = x_2$, $\dot{x}_2 = -10\sin x_1 - 0.5x_2$, the Jacobian is

$$A = \begin{bmatrix}0 & 1 \\ -10\cos x_1 & -0.5\end{bmatrix}$$

Predict the types before reading on.

1. **Hanging down**, $(0, 0)$: $A = \begin{bmatrix}0 & 1 \\ -10 & -0.5\end{bmatrix}$, eigenvalues $-0.25 \pm 3.15j$. A **stable focus**: it swings and settles.
2. **Upright**, $(\pi, 0)$: $A = \begin{bmatrix}0 & 1 \\ 10 & -0.5\end{bmatrix}$, eigenvalues $2.92$ and $-3.42$. A **saddle**: unstable.

## Seeing the two equilibria
<!-- bite: b2f49071-f79e-4a40-afe7-cf00d55f89de -->

![The damped pendulum near its equilibria. Around the bottom the trajectories spiral in: a stable focus, eigenvalues -0.25 ± 3.15j. Around the top they form a saddle: only starts on the incoming line, slope -3.42, reach the top; the rest are thrown off along the outgoing line, slope 2.92.](images/sweep-pendulum-two-eq.svg)

Both predictions, drawn from the real nonlinear equations. At the bottom (left), every trajectory spirals in: a stable focus. At the top (right), it's a saddle. Only a start exactly on the green line, which has slope $-3.42$ (the eigenvector of $-3.42$), coasts up to balance at the top. Everything else is thrown off along the red line, which has slope $2.92$.

In practice that means a pendulum can in principle be swung up to balance at the top, but the slightest error lets it fall away.

## The tunnel-diode circuit: the model
<!-- bite: 0140814d-df52-409d-947c-83ef125368fd -->

The main example is a circuit with a **tunnel diode**, a component whose current $h(v)$ rises, falls and rises again as the voltage grows. With the capacitor voltage $x_1$ and inductor current $x_2$ as states, and the given component values ($u = 1.2$ V, $R = 1.5$ kΩ, $C = 2$ pF, $L = 5$ μH, time in nanoseconds, current in mA):

$$\dot{x}_1 = 0.5\big[-h(x_1) + x_2\big], \qquad \dot{x}_2 = 0.2\big[-x_1 - 1.5x_2 + 1.2\big]$$

$$h(x_1) = 17.76x_1 - 103.79x_1^2 + 229.62x_1^3 - 226.31x_1^4 + 83.72x_1^5$$

Setting both derivatives to zero gives three equilibria: $Q_1 = (0.063, 0.758)$, $Q_2 = (0.285, 0.610)$ and $Q_3 = (0.884, 0.210)$.

## Seeing the three equilibria
<!-- bite: 73ba1c25-4b27-4e68-b457-b9a1e7339951 -->

![The tunnel-diode circuit's equilibria. Purple: the diode current h(x1), rising, falling and rising again. Orange: the line x2 = (1.2 - x1)/1.5. The three crossings are Q1 = (0.063, 0.758), Q2 = (0.285, 0.610) and Q3 = (0.884, 0.210).](images/sweep-tunnel-load.svg)

An equilibrium needs both derivatives to be zero. $\dot{x}_1 = 0$ means $x_2 = h(x_1)$, the purple curve. $\dot{x}_2 = 0$ means $x_2 = (1.2 - x_1)/1.5$, the orange line. Equilibria are where they cross.

Because the diode's curve rises, falls and rises again, the straight line cuts it three times: $Q_1$, $Q_2$ and $Q_3$. A linear circuit could only give one crossing.

## The tunnel-diode circuit: classifying
<!-- bite: 8dc3ac4e-e63d-4476-b515-016bba1d18dc -->

The Jacobian is

$$A = \begin{bmatrix}-0.5h'(x_1) & 0.5 \\ -0.2 & -0.3\end{bmatrix}$$

(You may see the top-left entry printed as $0.5h'$; the minus sign comes from $-h(x_1)$, and the numbers only work with it.) Evaluate at each equilibrium (rounding the equilibria first changes the second decimal place):

| Equilibrium | Top-left entry | Eigenvalues | Type |
| --- | --- | --- | --- |
| $Q_1 = (0.063, 0.758)$ | −3.62 | −3.59, −0.33 | stable node |
| $Q_2 = (0.285, 0.610)$ | 1.82 | 1.77, −0.25 | saddle |
| $Q_3 = (0.884, 0.210)$ | −1.44 | −1.34, −0.40 | stable node |

## The global picture: a bistable circuit
<!-- bite: bafbe312-bb14-43c9-a9bb-639315361a06 -->

The computer-drawn portrait agrees. Every trajectory heads to $Q_1$ or $Q_3$, except two special ones that run into the saddle $Q_2$.

![The phase portrait of the tunnel-diode circuit, x1 from minus 0.4 to 1.6 and x2 from minus 0.4 to 1.6. Trajectories flow to the stable nodes Q1 at (0.063, 0.758) and Q3 at (0.884, 0.210). The saddle Q2 at (0.285, 0.610) sits between them, and the two trajectories that run into it form the separatrix, a curve dividing the plane into the part that ends at Q1 and the part that ends at Q3.](images/ct-pp-tunnel-diode.svg)

Those two special trajectories form a **separatrix**: a curve that splits the plane in two. Start on one side and you end at $Q_1$; start on the other and you end at $Q_3$.

In practice only $Q_1$ and $Q_3$ are ever seen. Even if you set the exact starting conditions of $Q_2$, ever-present electrical noise pushes the state off it. A circuit with two steady operating points is called **bistable**, and you switch it between $Q_1$ and $Q_3$ by briefly changing the supply. That's a memory cell.

## When linearisation fails: the centre
<!-- bite: aa826944-3644-451a-a466-55680eabe772 -->

Why does the rule exclude centres? Think of a small change in the matrix, $A \to A + \Delta A$. Eigenvalues move continuously, so one with a clearly positive or negative real part keeps its sign under a small nudge: nodes, foci and saddles survive. But an eigenvalue **on the imaginary axis** can be pushed either way by the tiniest nudge, and the higher-order terms we dropped are exactly such a nudge.

An example:

$$\dot{x}_1 = -x_2 - \mu x_1(x_1^2 + x_2^2), \qquad \dot{x}_2 = x_1 - \mu x_2(x_1^2 + x_2^2)$$

At the origin, $A = \begin{bmatrix}0 & -1 \\ 1 & 0\end{bmatrix}$, eigenvalues $\pm j$: a centre. But in polar coordinates the system is exactly

$$\dot{r} = -\mu r^3, \qquad \dot\theta = 1$$

So for $\mu > 0$ it's **stable** (spirals in), and for $\mu < 0$ it's **unstable** (spirals out). The linearisation is the same for both and can't tell them apart. Remember this one: **when the Jacobian has eigenvalues on the imaginary axis, linearisation tells you nothing about stability.** Lesson 93 meets the same rule as Lyapunov's indirect method.

## Worked example 1: a pendulum variant, both equilibria
<!-- bite: 4355ec81-4937-4178-8d12-575da4b81e57 -->

In words first: the same Jacobian formula, evaluated twice, gives a settling focus at the bottom and a saddle at the top.

**Formula.** $A = \begin{bmatrix}0 & 1\\ \partial f_2/\partial x_1 & \partial f_2/\partial x_2\end{bmatrix}$ at the equilibrium; classify by its eigenvalues.

**Knowns:** $\dot{x}_1 = x_2$, $\dot{x}_2 = -4\sin x_1 - 0.2x_2$. Equilibria: $(0,0)$ and $(\pi, 0)$.

**Want:** both Jacobians, both eigenvalue pairs, both types $= ?$

## Worked example 1 continued: a pendulum variant, both equilibria
<!-- bite: aebb3a8d-be16-4cbc-a1aa-0ab0a84ec58d -->

**Put in the values:** $\partial f_2/\partial x_1 = -4\cos x_1$. At $(0,0)$: $A = \begin{bmatrix}0 & 1\\-4 & -0.2\end{bmatrix}$, eigenvalues $\mathbf{-0.1 \pm 2.00j}$ — a **stable focus**; nudges swing and settle. At $(\pi, 0)$: the entry flips to $+4$, eigenvalues $\mathbf{1.90}$ and $\mathbf{-2.10}$ — a **saddle**; only the exact incoming line balances. One sign flip in one Jacobian entry is the whole difference between a pendulum at rest and one balancing.

![Two panels showing a stable focus at the bottom equilibrium and a saddle at the top equilibrium of a pendulum variant.](images/ct-w33-53-we1-pendulum-variant.svg)

## Worked example 2: three equilibria in a cubic oscillator
<!-- bite: 9fcd3b5e-ca57-4375-9f0d-0c562245fc0c -->

In words first: a bistable spring-like system — two holding states separated by a thrown-off middle state.

**Formula.** Equilibria from $f = 0$; Jacobian $\begin{bmatrix}0 & 1\\3 - 3x_1^2 & -0.4\end{bmatrix}$ evaluated at each.

**Knowns:** $\dot{x}_1 = x_2$, $\dot{x}_2 = 3x_1 - x_1^3 - 0.4x_2$.

**Want:** all three equilibria, types, and the separatrix $= ?$

## Worked example 2 continued: three equilibria in a cubic oscillator
<!-- bite: 3a609b50-ca57-467f-9582-e63b21134085 -->

**Put in the values:** equilibria at $\mathbf{(\pm\sqrt{3}, 0) = (\pm1.73, 0)}$ and $(0,0)$. At $\pm1.73$ the Jacobian entry is $3 - 9 = -6$: eigenvalues $\mathbf{-0.2 \pm 2.44j}$, **stable foci**. At the origin the entry is $+3$: eigenvalues $\mathbf{1.54}$ and $\mathbf{-1.94}$, a **saddle**. The saddle's incoming trajectories form the separatrix: starts left of it end at $-1.73$, right of it at $+1.73$ — a mechanical memory bit.

![Cubic oscillator portrait with saddle at the origin between stable foci at plus and minus 1.73.](images/ct-w33-53-we2-cubic-three.svg)

## Worked example 3: the centre the Jacobian cannot judge
<!-- bite: eb9c69d6-4ce5-4a39-b285-cb577dcb5ad9 -->

In words first: identical linearisation, three different fates — the dropped cubic terms cast the deciding vote.

**Formula.** In polar form $\dot{r} = -\mu r^3$ solves to $r(t) = r_0/\sqrt{1 + 2\mu r_0^2t}$.

**Knowns:** $\dot{x}_1 = -x_2 - \mu x_1r^2$, $\dot{x}_2 = x_1 - \mu x_2r^2$ for $\mu = 2, 0, -2$; start at $r_0 = 1$.

**Want:** $r(1)$ (or escape time) for each $\mu$ $= ?$

## Worked example 3 continued: the centre the Jacobian cannot judge
<!-- bite: 262ae97a-918e-4fcc-9b36-dd2ae2f3ec4f -->

**Put in the values:** every $\mu$ has the same Jacobian $\begin{bmatrix}0 & -1\\1 & 0\end{bmatrix}$ at the origin, eigenvalues $\pm j$ — a centre, on which linearisation is silent. The radii say otherwise: $\mu = 2$: $r(1) = 1/\sqrt{5} = \mathbf{0.45}$ (spirals in); $\mu = 0$: $r = \mathbf{1}$ (true centre); $\mu = -2$: $r = 1/\sqrt{1 - 4t}$ escapes at $\mathbf{t = 0.25}$ s. Same tangent map, three systems. When eigenvalues sit on the imaginary axis, go to the nonlinear terms — or to energy — before pronouncing.

![Radius curves for positive, zero and negative cubic damping showing spiral in, circle and finite-time escape at 0.25 seconds.](images/ct-w33-53-we3-centre-mu.svg)

## Runnable check: Jacobian eigenvalues at fresh equilibria
<!-- bite: 6a3650cf-e760-45b4-b5d1-7f255faf19eb -->

Worked examples 1 and 2 as the quadratic formula on each Jacobian. Save as `jacobian_check.py` and run `python3 jacobian_check.py` from the folder containing it:

```python
import cmath, math
# Pendulum variant (WE1): Jacobian eigenvalues at bottom and top.
def eig(a, b, c, d):
    tr, det = a+d, a*d-b*c; disc = cmath.sqrt(tr*tr-4*det)
    return (tr+disc)/2, (tr-disc)/2
print("bottom (0,0):", [f"{v:.2f}" for v in eig(0, 1, -4, -0.2)])
print("top (pi,0):  ", [f"{v:.2f}" for v in eig(0, 1, 4, -0.2)])
# Cubic (WE2) at x1=sqrt(3):
print("cubic at sqrt3:", [f"{v:.2f}" for v in eig(0, 1, -6, -0.4)])
```

You should see:

```text
bottom (0,0): ['-0.10+2.00j', '-0.10-2.00j']
top (pi,0):   ['1.90+0.00j', '-2.10-0.00j']
cubic at sqrt3: ['-0.20+2.44j', '-0.20-2.44j']
```

Bottom focus $-0.10 \pm 2.00j$, top saddle $1.90, -2.10$, cubic foci $-0.20 \pm 2.44j$ — the classifications in the pictures, from six lines of arithmetic.

## Common pitfalls
<!-- bite: 83f0b49c-361e-4097-8f53-22f8df0eece8 -->

1. **Evaluating the Jacobian at the wrong point.** Use the equilibrium's coordinates, one equilibrium at a time.
2. **Trusting a linearised centre.** Higher-order terms decide; use energy or a Lyapunov function.
3. **Expecting to see a saddle in practice.** Noise always pushes the state off it.
4. **Applying local results far away.** The classification only holds near the equilibrium.

## Common pitfalls continued: signs and reach
<!-- bite: dca83be6-0b0c-4d37-98be-01ee19998d67 -->

5. **A sign slip in one Jacobian entry.** The tunnel-diode slide's $0.5h'$ versus $-0.5h'$ (main text) flips every classification. Differentiate $-h(x_1)$ as written, then sanity-check one entry against the slope picture.
6. **Hunting for the saddle in hardware.** Noise always pushes the state off a saddle's incoming line, so bistable circuits show two states and a threshold — the separatrix is inferred, never parked on.

## Limits: hyperbolic points only, nearby only
<!-- bite: 6383d1bc-2353-4139-be88-46c71ed9a2f4 -->

- **Imaginary-axis eigenvalues void the warranty.** Centres and zero eigenvalues are exactly where the dropped higher-order terms decide (worked example 3) — use energy, polar form or a Lyapunov function there.
- **Local neighbourhoods only.** The classification holds near the equilibrium; the separatrix and the fate of far starts need the global portrait (computer integration), as the tunnel-diode case shows.
- **Equilibria must be accurate.** Eigenvalues are continuous in the Jacobian, so a rounded equilibrium gives slightly rounded eigenvalues — fine for types away from the axis, dangerous near it.

## Check your understanding
<!-- bite: f596b26f-b758-4d0d-b3e8-7be687801e41 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8b0c2f47" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = x_1 - x_1^3$, what type is the equilibrium at $(1, 0)$? (The Jacobian there is $\begin{bmatrix}0 & 1 \\ -2 & 0\end{bmatrix}$.)

   - [ ] Stable node
   - [ ] Saddle
   - [x] A centre for the linearisation, so the linearisation can't decide
   - [ ] Unstable focus

   <details><summary>Answer</summary>

   $1 - 3x_1^2 = -2$ at $x_1 = 1$, giving eigenvalues $\pm j\sqrt2$: a linear centre. Linearisation is inconclusive. (This system conserves an energy, so in fact the orbits close.)

   </details>

2. <!-- q: mcq id="2e7a9d15" -->
   Same system, $\dot{x}_1 = x_2$, $\dot{x}_2 = x_1 - x_1^3$. What type is the equilibrium at $(0, 0)$?

   - [ ] Stable node
   - [x] Saddle
   - [ ] Centre
   - [ ] Stable focus

   <details><summary>Answer</summary>

   The Jacobian is $\begin{bmatrix}0 & 1 \\ 1 & 0\end{bmatrix}$, eigenvalues $\pm1$: a saddle, and since it's not on the imaginary axis, the nonlinear system is a saddle there too.

   </details>

3. <!-- q: exact id="f1c48a03" answer="-0.25" accept="−0.25" -->
   The damped pendulum $\dot{x}_1 = x_2$, $\dot{x}_2 = -10\sin x_1 - 0.5x_2$ is linearised at $(0, 0)$. What is the real part of its eigenvalues?

   <details><summary>Answer</summary>

   $s^2 + 0.5s + 10 = 0$, so the real part is $-0.25$: a stable focus.

   </details>

4. <!-- q: gap id="0d9e5b26" answers="separatrix;bistable" -->
   The curve that divides a portrait into regions flowing to different equilibria is a ___, and a circuit with two stable operating points is called ___.

   <details><summary>Answer</summary>

   Separatrix; bistable.

   </details>

5. <!-- q: open id="7c3f1a88" -->
   The system $\dot{x}_1 = -x_2 - \mu x_1(x_1^2 + x_2^2)$, $\dot{x}_2 = x_1 - \mu x_2(x_1^2 + x_2^2)$ has the same linearisation for every $\mu$. Why can't linearisation decide its stability, and what decides it?

   <details><summary>Answer</summary>

   The linearisation has eigenvalues $\pm j$, on the imaginary axis, where any small extra term can tip the behaviour either way. The cubic terms dropped by linearising decide it: in polar form $\dot{r} = -\mu r^3$, so it's stable for $\mu > 0$ and unstable for $\mu < 0$.

   </details>

## Check your understanding: worked problems
<!-- bite: a87119c9-d5be-4652-8c26-85f04151d370 -->

Work each one out on paper first, then type your answer. Draw the last one on paper before opening its answer picture.

1. <!-- q: exact id="3375c88d" answer="-6" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = -6\sin x_1 - 0.3x_2$, linearised at $(0,0)$, what is the $(2,1)$ entry of the Jacobian?

   <details><summary>Answer</summary>

   $\partial f_2/\partial x_1 = -6\cos x_1 = \mathbf{-6}$ at $x_1 = 0$.

   </details>

2. <!-- q: exact id="0310dba5" answer="-0.1" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = 5x_1 - x_1^3 - 0.2x_2$, the equilibrium at $(\sqrt{5}, 0)$ has Jacobian $\begin{bmatrix}0 & 1\\-10 & -0.2\end{bmatrix}$. What is the real part of its eigenvalues?

   <details><summary>Answer</summary>

   $s^2 + 0.2s + 10 = 0$ has roots with real part $-0.2/2 = \mathbf{-0.1}$: a stable focus.

   </details>

3. <!-- q: exact id="f356594f" answer="0.6667" sigfigs="3" -->
   In worked example 3's polar system with $\mu = 1$, starting at $r_0 = 2$: $r(t) = r_0/\sqrt{1 + 2\mu r_0^2t}$. What is $r(1)$?

   <details><summary>Answer</summary>

   $r(1) = 2/\sqrt{1 + 8} = 2/3 = \mathbf{0.667}$ — spiralling in, as $\mu > 0$ promises.

   </details>

4. <!-- q: sketch id="fe029bf8" -->
   Sketch the portraits near each equilibrium of $\dot{x}_1 = x_2$, $\dot{x}_2 = \sin x_1 - 0.5x_2$ (equilibria at $(0,0)$ and $(\pi, 0)$).

   <details><summary>Answer</summary>

   ![Sketch answer panels with a saddle at the origin and a stable focus at pi for the sine system.](images/ct-w33-53-sketch-answer.svg)

   What to check:

   - At $(0,0)$ the Jacobian entry is $+1$: eigenvalues $0.78, -1.28$, a saddle — trajectories arrive along one line, leave along another.
   - At $(\pi,0)$ the entry is $-1$: eigenvalues $-0.25 \pm 0.97j$, a stable focus — spirals in.
   - The same formula, two equilibria, opposite fates: classify per point.

   </details>

## Before moving on
<!-- bite: d53bbd18-911b-437b-82fd-93cff5d3ed2c -->

You can classify a nonlinear system's equilibria and know when the method fails. **Next:** [[control-theory/87-limit-cycles-1|87 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], about the closed orbits only nonlinear systems can have.

## Related
<!-- bite: 229ebaf9-10fa-4c8a-bc95-fadefe9b6e35 -->
- Previous: [[control-theory/85-phase-plane-2|85 — Phase Plane 2: The Equilibria of Linear Systems]] — its catalogue is applied here, one equilibrium at a time.


- [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]]: linearisation for control design.
- [[control-theory/93-lyapunov-stability-4|93 — Lyapunov Stability 4: The Lyapunov Equation and the Indirect Method]]: the indirect method, the same idea made rigorous.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: d213d2e1-ed23-4b2a-b7fb-d05a3e9a73b6 -->

**Level:** Advanced. **Covers:** the Jacobian, classifying equilibria by linearisation, the pendulum's two equilibria, the tunnel-diode circuit and its separatrix, and why linearisation fails at a centre.

It carries three formula-first worked examples (a pendulum variant at both equilibria, a three-equilibrium cubic oscillator, and the inconclusive centre), each pictured, plus a runnable Jacobian check and a pictured sketch question.

**Where it sits:** lesson 86 of 105, part 3 of 3 on phase plane.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2, slides 26 to 34. The sign of the Jacobian's first entry is corrected here. The portrait and eigenvalues are computed in `scripts/diagrams/control_theory.py`.
