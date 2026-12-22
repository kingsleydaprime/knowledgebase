---
id: c39580fe-1ca3-4075-a819-639a5236269b
---

# Digital Control 4: Discretising a Controller, Worked

**Discretising a controller is turning a continuous controller into a difference equation a computer can run every sample.**

## Before you start
<!-- bite: 7df9bede-195d-404e-84db-1ba91716062a -->

You should have read [[control-theory/84-digital-control-3|84 — Digital Control 3: Discretising and Implementing a Controller]], which covered turning a controller into safe code, and what goes wrong on real hardware. This lesson carries straight on from it.

## What discretising a controller is
<!-- bite: 3e46f01d-802b-4bf0-abe1-ac69ceb0f846 -->

Digital Control 3 gave you the discretising methods and the difference equation. What do they give when you step a real controller through them by hand?

## Worked example 1: ZOH-exact plant, by hand
<!-- bite: 5d6498ed-769c-4f45-a84e-4b3f1bad376a -->

In words first: a first-order plant behind a hold has an exact discrete model — pole $e^{-2T}$, gain set by the step it settles to.

**Formula.** For $1/(s+a)$ with a zero-order hold: pole $z = e^{-aT}$, and $Y/U = \dfrac{(1 - e^{-aT})/a}{z - e^{-aT}}$ in $z$ form, steady gain $1/a$.

**Knowns:** plant $1/(s+2)$, $T = 0.1$ s, unit step input.

**Want:** the discrete pole, gain and the first few step values $= ?$

## Worked example 1 continued: ZOH-exact plant, by hand
<!-- bite: 658c1da9-9a03-49d0-9e7d-8cd36cf7d733 -->

**Put in the values:** pole $e^{-0.2} = \mathbf{0.819}$; gain $(1 - 0.819)/2 = \mathbf{0.0906}$. Stepping $y[k+1] = 0.819y[k] + 0.0906$ from 0: $0$, $0.091$, $0.165$, $0.226$, $\ldots$ heading for the steady $0.5$ — the dots sit on the continuous curve $0.5(1 - e^{-2t})$, because ZOH is *exact* for this plant, not an approximation.

![Discrete step response dots for pole 0.819 and gain 0.0906 settling at 0.5 against the dashed continuous response.](images/ct-w33-49-we1-zoh-plant.svg)

## Worked example 2: four methods, one pole
<!-- bite: cbc0f6a5-f319-45c5-856d-0b8d50bd8c5b -->

In words first: swap $s$ four ways and the same pole lands in four places — close here, but forward Euler is the one that can leave the unit circle entirely.

**Formula.** Forward Euler $z = 1 + sT$; backward Euler $z = 1/(1 - sT)$; Tustin $z = (1 + sT/2)/(1 - sT/2)$; exact $z = e^{sT}$.

**Knowns:** pole $s = -8$, $T = 0.05$ s (so $sT = -0.4$).

**Want:** $z$ by each method, with a stability verdict $= ?$

## Worked example 2 continued: four methods, one pole
<!-- bite: ec892955-ed1a-4937-983a-87d7d64f6185 -->

**Put in the values:** exact $e^{-0.4} = \mathbf{0.670}$; forward Euler $1 - 0.4 = \mathbf{0.600}$; backward Euler $1/1.4 = \mathbf{0.714}$; Tustin $(1-0.2)/(1+0.2) = \mathbf{0.667}$. All four are inside the unit circle here — $|sT| = 0.4$ is tame. The main text's $sT = -3$ case is where forward Euler lands at $-2$, outside, and the controller goes unstable on paper before it ever reaches hardware.

![Number line style plot of discrete pole locations 0.670 exact, 0.600 forward Euler, 0.714 backward Euler and 0.667 Tustin inside the unit circle.](images/ct-w33-49-we2-pole-methods.svg)

## Worked example 3: a Tustin PI, stepped by hand
<!-- bite: 5b6a4078-b75f-4155-8b4b-6d568e32e666 -->

In words first: Tustin turns the integrator into a one-step memory, and the velocity form needs no separate integral state.

**Formula.** $u[k] = u[k-1] + (K_p + K_iT/2)e[k] + (-K_p + K_iT/2)e[k-1]$.

**Knowns:** $K_p = 120$, $K_i = 30$, $T = 0.05$ s; errors $e = 2, 1.5, 1, 1$ with $u[-1] = e[-1] = 0$.

**Want:** the two coefficients and $u[0]$ to $u[3] = ?$

## Worked example 3 continued: a Tustin PI, stepped by hand
<!-- bite: 26a476bb-65e5-4de2-a6d2-2f129d87708d -->

**Put in the values:** $K_iT/2 = 30 \times 0.05/2 = 0.75$, so the coefficients are $120.75$ and $119.25$. Stepping: $u[0] = 120.75 \times 2 = \mathbf{241.5}$; $u[1] = 241.5 + 120.75(1.5) - 119.25(2) = \mathbf{184.1}$; $u[2] = \mathbf{126.0}$; $u[3] = \mathbf{127.5}$. The first kick is the raw $K_p$ term acting on the full error — in a real loop the actuator clamp, applied to $u[k]$ itself, is the anti-windup.

![Bar chart of PI outputs 241.5, 184.1, 126 and 127.5 for errors 2, 1.5, 1 and 1.](images/ct-w33-49-we3-tustin-pi.svg)

## Worked example 4: prewarping, priced
<!-- bite: 7f1c76b1-65b0-4ec8-af18-b945b6426a95 -->

In words first: Tustin bends frequencies near Nyquist; prewarping unbends them at the one frequency you care about.

**Formula.** Plain Tustin maps intended $\omega$ to actual $\frac{2}{T}\tan(\omega T/2)$. Prewarping replaces $2/T$ by $\omega_0/\tan(\omega_0T/2)$ so $\omega_0$ maps exactly.

**Knowns:** design frequency $\omega_0 = 10$ rad/s, $T = 0.05$ s.

**Want:** the warped frequency under plain Tustin, and the prewarp factor $= ?$

## Worked example 4 continued: prewarping, priced
<!-- bite: edc22a97-cb9c-4629-bf47-3de4d5ddc908 -->

**Put in the values:** plain Tustin sends 10 rad/s to $40\tan(0.25) = \mathbf{10.21}$ rad/s — 2% sharp, growing worse towards Nyquist. The prewarp factor is $10/\tan(0.25) = \mathbf{39.16}$ instead of $40$: use $39.16$ in place of $2/T$ and 10 rad/s lands on 10 exactly, at the price of slightly more error elsewhere. Prewarp at the crossover or notch frequency, never at DC, where there is nothing to fix.

![Frequency warping curve bending above the dashed identity line with the 10 rad/s point mapped to 10.21 rad/s.](images/ct-w33-49-we4-prewarp.svg)

## Runnable check: the velocity-form PI as code
<!-- bite: f271443b-d14e-421b-8f77-1e035ca62809 -->

Worked example 3 as the loop it becomes in firmware: two stored values, one line of arithmetic. Save as `pi_velocity.py` and run `python3 pi_velocity.py` from the folder containing it:

```python
# Tustin PI of WE3 as a difference equation: u[k]=u[k-1]+120.75 e[k]-119.25 e[k-1]
u_prev, e_prev = 0.0, 0.0
for k, e in enumerate([2.0, 1.5, 1.0, 1.0]):
    u = u_prev + 120.75*e - 119.25*e_prev
    print(f"k={k} e={e} u={u:.1f}")
    u_prev, e_prev = u, e
```

You should see:

```text
k=0 e=2.0 u=241.5
k=1 e=1.5 u=184.1
k=2 e=1.0 u=126.0
k=3 e=1.0 u=127.5
```

The outputs match the hand stepping (241.5, 184.1, 126.0, 127.5) — the difference equation *is* the controller.

## Common pitfalls
<!-- bite: 58d7eac7-578a-4fce-b331-73312049d95a -->

1. **Forward Euler at a low sample rate.** It can make a stable controller unstable.
2. **One big high-order difference equation.** Split into second-order sections.
3. **Integer overflow that wraps.** Always saturate.
4. **Discretising the plant with Tustin.** Use ZOH for the plant.

## Common pitfalls continued: warping and networks
<!-- bite: 439acf05-2eb1-4b41-9e9e-f5f7f30d848f -->

5. **Skipping prewarping near Nyquist.** A notch or crossover near $f_s/2$ lands at the wrong frequency by percent, not permille (worked example 4) — prewarp at that frequency.
6. **Designing networked loops for average delay.** Packets and jitter make the delay a distribution; design for the worst case you will actually meet, and fail safe when packets stop.

## Limits: conversions are approximations with edges
<!-- bite: bae66068-d3a3-4038-b5ec-5f491e10f216 -->

- **Euler methods are high-rate approximations.** Forward Euler is only safe when $|sT| \ll 1$ for every pole that matters; backward Euler and Tustin keep stability but distort fast dynamics.
- **Tustin warps what it preserves.** Stability is exact, frequencies are not — check the mapped frequency at crossover (worked example 4) whenever it is a sizeable fraction of Nyquist.
- **Fixed point punishes long sums.** The velocity form helps (no separate integrator state), but coefficients near $z = 1$ still bunch up at high sample rates; use wider accumulators or floats where available.

## Check your understanding: worked problems
<!-- bite: ca269a3d-5547-469f-a90f-2cc812fb7826 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="e9d47804" answer="0.0787" sigfigs="3" -->
   A plant $1/(s+5)$ is driven through a zero-order hold with $T = 0.1$ s. Its discrete form is $Y/U = g/(z - p)$ with $p = e^{-0.5}$. What is the gain $g = (1-p)/5$?

   <details><summary>Answer</summary>

   $p = 0.607$, so $g = (1 - 0.607)/5 = \mathbf{0.0787}$.

   </details>

2. <!-- q: exact id="e850be3b" answer="-1.5" accept="−1.5" -->
   A pole at $s = -25$ is discretised by forward Euler with $T = 0.1$ s, $z = 1 + sT$. Where does it land, and is it stable?

   <details><summary>Answer</summary>

   $z = 1 - 2.5 = \mathbf{-1.5}$: outside the unit circle, so forward Euler has made a stable pole unstable.

   </details>

3. <!-- q: gap id="efb2373f" answers="81;79" -->
   A PI controller with $K_p = 80$, $K_i = 20$ is discretised by Tustin at $T = 0.1$ s: $u[k] = u[k-1] + $ ___ $e[k] - $ ___ $e[k-1]$. Fill in the two coefficients.

   <details><summary>Answer</summary>

   $K_iT/2 = 1$, so the coefficients are $80 + 1 = \mathbf{81}$ and $80 - 1 = \mathbf{79}$.

   </details>

4. <!-- q: exact id="88338c3d" answer="0.5" -->
   The same pole $s = -10$ with $T = 0.1$ s, by backward Euler: $z = 1/(1 - sT)$. Where does it land?

   <details><summary>Answer</summary>

   $z = 1/(1 + 1) = \mathbf{0.5}$: stable, though the exact $e^{-1} = 0.368$ has moved.

   </details>

5. <!-- q: exact id="213b32f4" answer="98.66" sigfigs="3" -->
   Prewarp a Tustin design at $\omega_0 = 20$ rad/s with $T = 0.02$ s. The factor replacing $2/T$ is $\omega_0/\tan(\omega_0T/2)$. What is it?

   <details><summary>Answer</summary>

   $20/\tan(0.2) = 20/0.2027 = \mathbf{98.7}$, instead of the plain $2/T = 100$.

   </details>

## Before moving on
<!-- bite: 349d5dac-72a9-477b-ade5-a23a7552ef59 -->

You can discretise safely, write the difference equation, and debug a real loop. That completes the linear subject. **Next:** [[control-theory/86-nonlinear-systems|86 — Nonlinear Systems]], about what happens when the plant stops being linear.

## Related
<!-- bite: 012dbace-4456-45b7-bbcd-2f0a67749ecc -->
- Previous: [[control-theory/84-digital-control-3|84 — Digital Control 3: Discretising and Implementing a Controller]] — turning a controller into safe code, and what goes wrong on real hardware.


- [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]: the car program this controller runs in.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 44dba8c6-f914-4c6b-a136-3584d7e41481 -->

**Level:** Intermediate to advanced. **Covers:** A ZOH-exact plant by hand, four discretising methods on one pole, a Tustin PI stepped by hand, and prewarping priced.

It carries four formula-first worked examples (ZOH-exact plant, four pole mappings, a hand-stepped Tustin PI and prewarping), each pictured, plus a runnable velocity-form PI check.

**Where it sits:** lesson 85 of 121, part 4 of 4 on digital control.

**Source:** `[reference]`, assembled from standard control texts. Numbers checked in `scripts/diagrams/control_theory.py`.
