---
id: c9f823ea-3c80-44b4-b0cd-073f244b7b00
---

# Phase Plane 6: Linearising, Worked

**Linearising is replacing a nonlinear system near an equilibrium with the linear system given by its Jacobian.**

## Before you start
<!-- bite: ebc24bcc-64ea-4c72-890c-875c941b4899 -->

You should have read [[control-theory/90-phase-plane-5|90 — Phase Plane 5: Linearising Around an Equilibrium]], which covered classifying a nonlinear system's equilibria from its linearisation, and when that fails. This lesson carries straight on from it.

## What linearising is
<!-- bite: cd8388d8-93aa-46d7-9a51-b480a1d14e67 -->

Phase Plane 5 classified nonlinear equilibria through the Jacobian. What happens on systems with several equilibria, and one the Jacobian can't decide?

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
<!-- bite: 9ec71c95-d8d0-483d-bbd4-cb7280b664d3 -->

You can classify a nonlinear system's equilibria and know when the method fails. **Next:** [[control-theory/92-limit-cycles-1|92 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], about the closed orbits only nonlinear systems can have.

## Related
<!-- bite: 450ae6b7-88a4-4fff-9374-74a11980d820 -->
- Previous: [[control-theory/90-phase-plane-5|90 — Phase Plane 5: Linearising Around an Equilibrium]] — classifying a nonlinear system's equilibria from its linearisation, and when that fails.


- [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]]: linearisation for control design.
- [[control-theory/104-lyapunov-stability-7|104 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]]: the indirect method, the same idea made rigorous.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 30363c59-d55f-42a3-820e-de8c371ee7dc -->

**Level:** Advanced. **Covers:** A pendulum variant, three equilibria in a cubic oscillator, and the centre the Jacobian can't judge.

It carries three formula-first worked examples (a pendulum variant at both equilibria, a three-equilibrium cubic oscillator, and the inconclusive centre), each pictured, plus a runnable Jacobian check and a pictured sketch question.

**Where it sits:** lesson 91 of 119, part 6 of 6 on phase plane.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2, slides 26 to 34. The sign of the Jacobian's first entry is corrected here. The portrait and eigenvalues are computed in `scripts/diagrams/control_theory.py`.
