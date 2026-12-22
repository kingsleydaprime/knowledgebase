---
id: 36bf1d05-5190-419b-9a59-dfee468b30ce
---

# Robust Design with the Root Locus

A real plant never matches its model exactly. How do you check, on the root locus, that your design still works when the plant drifts?

## Before you start
<!-- bite: d5c69f84-6df2-4a30-be5a-aaf296618bf2 -->

You should have read [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]] and [[control-theory/41-root-locus-design-2|41 — Design by Root Locus 2: Lead and Lag, Worked]], and [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]]. You should be able to find where a locus crosses the imaginary axis ([[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]) and read $\zeta$ and $\sigma$ off a pole ([[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]]).

After this lesson you will be able to:

1. read a gain margin straight off the root locus;
2. draw a root contour for a plant parameter that is not the gain;
3. compute a pole's root sensitivity and say where on the locus poles are most sensitive;
4. pick a nominal gain that keeps every pole inside the specification over the whole plant range.

## What robust design with the root locus is
<!-- bite: a108fefe-eb0b-48d5-98a1-a7106cb90789 -->

**Robust design means choosing a controller so the loop stays stable, and still meets its specification, for every plant the real system might turn out to be.** A motor's gain drifts with temperature; a load's mass changes from job to job.

The root locus shows how the poles move when one number changes. So let the uncertain number run over its whole range, and check the poles never leave the allowed region.

![The allowed region in the s-plane for zeta at least 0.5 and sigma at least 4: a green 60-degree wedge about the negative real axis, cut off on the right by the vertical line Re(s) = -4. Two blue poles sit inside it; a pink pole near the imaginary axis is outside.](images/ct-25a-region.svg)

## Think of it like this
<!-- bite: 0eeae767-a947-4166-9e4d-c150ea536f30 -->

A bus driver plans a route for an empty bus. But the bus might carry 5 people or 60, and a full bus brakes and turns differently. A robust route is one that stays safe on every bend whether the bus is empty or full, not only for the load the driver pictured.

**Where the picture stops matching.** A bus's load changes one thing at a time, slowly. In a real loop several parameters can drift together, and this lesson only handles one at a time; the methods that handle many at once are named in "Limits".

## Terms used in robust design
<!-- bite: 008ee182-95d7-4252-97bf-173214f1301d -->

1. **Nominal plant**: the model with every parameter at its expected value. You design for it first.
2. **Uncertain parameter**: a plant number that may take any value in a known range, such as a gain between $0.5$ and $1.5$ times nominal.
3. **Robust stability**: the loop stays stable for every value in the range.
4. **Robust performance**: the loop also meets its specification (overshoot, settling time) for every value in the range.
5. **Gain margin**: how many times the loop gain can grow before the loop goes unstable, $GM = K_u / K_0$, where $K_u$ is the gain at the imaginary-axis crossing and $K_0$ is the nominal gain.
6. **Root contour**: a root locus drawn for a parameter other than the gain.
7. **Root sensitivity**: $S = \dfrac{K}{s}\dfrac{ds}{dK}$, the fractional change in a pole for a fractional change in $K$.

## Robust design on one page
<!-- bite: 3d2c2c0e-d17a-46da-b8e2-f245671605c3 -->

1. **Gain margin.** Find $K_u$ where the locus crosses the $j\omega$ axis (Routh or the locus). $GM = K_u/K_0$; in decibels, $20\log_{10} GM$.
2. **Any other parameter.** Rewrite the characteristic equation as $1 + a\,\dfrac{N(s)}{D(s)} = 0$, with the uncertain $a$ in the gain's place. Then draw it with the ordinary root-locus rules.
3. **Sensitivity of a pole.** Differentiate the characteristic equation to get $\dfrac{ds}{dK}$, then $S = \dfrac{K}{s}\dfrac{ds}{dK}$. The move is about $\Delta s \approx S \cdot s \cdot \dfrac{\Delta K}{K}$.
4. **Robust performance.** Draw the allowed region. Check the poles at both ends of the range; widen the region or move the nominal point until both ends are inside.

**Traps:** poles near a breakaway point are the most sensitive; a design that is stable at both ends can still be too oscillatory in the middle; a big gain margin does not mean good damping.

## Worked example 1: a gain margin read off the locus
<!-- bite: 3d86f8ac-764f-4ab3-9ecf-897a74ebd09e -->

**Formula.** $GM = \dfrac{K_u}{K_0}$, and in decibels $GM_{dB} = 20\log_{10} GM$.

**What we know:** $G(s) = \dfrac{K}{s(s+2)(s+6)}$, unity feedback, nominal $K_0 = 24$. The characteristic equation is $s^3 + 8s^2 + 12s + K = 0$.

**What we want:** $K_u = ?$, $GM = ?$, and the dominant poles at $K = 24$ and at a doubled $K = 48$.

**Find $K_u$.** In the Routh array, the $s^1$ row is $\dfrac{8 \cdot 12 - K}{8}$. It is zero when $K_u = 8 \times 12 = \mathbf{96}$, and the auxiliary equation $8s^2 + 96 = 0$ gives the crossing at $s = \pm j\sqrt{12} = \pm 3.46j$.

## Worked example 1 continued: what the margin does and doesn't promise
<!-- bite: bd689e6a-d3f4-445b-b74c-30619c91e9ca -->

**Put in the values:** $GM = \dfrac{96}{24} = \mathbf{4}$, or $20\log_{10} 4 = \mathbf{12.04}$ dB. The plant gain can grow fourfold before the loop goes unstable.

At $K = 24$ the poles are $-0.63 \pm 1.78j$ and $-6.75$, so $\zeta = 0.33$. Double the plant gain to $K = 48$ (still inside the margin) and the pair moves to $-0.37 \pm 2.54j$ with $\zeta = \mathbf{0.14}$: stable, but ringing badly. **Robust stability held; robust performance did not.**

![Root locus of K over s(s+2)(s+6). The nominal poles at K = 24 are blue, the doubled-gain poles at K = 48 are orange and closer to the imaginary axis, and the crossing at K = 96, plus or minus 3.46j, is pink.](images/ct-25a-we1-margin.svg)

## Worked example 2: a root contour for an uncertain damping term
<!-- bite: 452327e6-7c2c-4473-bc66-f85d749b758f -->

**Formula.** Put the uncertain parameter in the gain's place: $1 + a\,\dfrac{N(s)}{D(s)} = 0$.

**What we know:** $G(s) = \dfrac{10}{s(s+a)}$ with unity feedback, where the damping term $a$ can be anywhere from $1$ to $5$. The specification wants $\zeta \ge 0.4$.

**What we want:** the root contour as $a$ varies, $\zeta$ at both ends, and the smallest $a$ that meets the spec, $a_{\min} = ?$

**Rearrange.** The characteristic equation is $s^2 + as + 10 = 0$. Divide both sides by $s^2 + 10$:

$$1 + a\,\frac{s}{s^2 + 10} = 0$$

So the contour starts at the "poles" $\pm j\sqrt{10} = \pm 3.16j$ and ends at the "zero" at the origin.

## Worked example 2 continued: reading the contour
<!-- bite: c544d94c-164d-4a9c-ab02-24ab5a2910fa -->

**Put in the values.** Matching $s^2 + as + 10$ with $s^2 + 2\zeta\omega_n s + \omega_n^2$ gives $\omega_n = \sqrt{10} = 3.16$ for every $a$, so the poles ride a circle of radius $3.16$, and $\zeta = \dfrac{a}{2\sqrt{10}}$.

- $a = 1$: poles $-0.5 \pm 3.12j$, $\zeta = 0.16$.
- $a = 5$: poles $-2.5 \pm 1.94j$, $\zeta = 0.79$.
- $\zeta = 0.4$ needs $a = 2 \times 0.4 \times \sqrt{10} = \mathbf{2.53}$.

The loop is stable over the whole range, but for $1 \le a < 2.53$ it misses the spec. A controller must add damping.

![Root contour for s squared plus a s plus 10: the poles move on a circle of radius 3.16 from plus and minus 3.16j toward the real axis. The arc for a from 1 to 5 is blue; a = 2.53, where zeta is 0.4, is marked in pink.](images/ct-25a-we2-contour.svg)

## Your turn: a root contour
<!-- bite: c995316f-8945-4464-aa85-95d49f297a92 -->

$G(s) = \dfrac{20}{s(s+a)}$ with unity feedback, and $a$ may be anywhere from $2$ to $6$. Find $\zeta$ at both ends and the smallest $a$ that gives $\zeta \ge 0.5$.

<details><summary>Check</summary>

$\omega_n = \sqrt{20} = 4.47$ for every $a$, and $\zeta = \dfrac{a}{2\sqrt{20}}$. At $a = 2$, $\zeta = 0.22$; at $a = 6$, $\zeta = 0.67$. $\zeta = 0.5$ needs $a = 2 \times 0.5 \times \sqrt{20} = \mathbf{4.47}$.

</details>

## Worked example 3: the root sensitivity of a pole
<!-- bite: 2ac51a49-a062-4dbf-9863-d1eca9e1ebc1 -->

**Formula.** $S = \dfrac{K}{s}\dfrac{ds}{dK}$, and the move for a small change is $\Delta s \approx S \cdot s \cdot \dfrac{\Delta K}{K}$.

**What we know:** $G(s) = \dfrac{K}{s(s+10)}$, unity feedback, $K = 50$. The characteristic equation is $s^2 + 10s + K = 0$, so the upper pole is $s = -5 + 5j$.

**What we want:** $S = ?$, and the predicted pole after a $10\%$ rise in $K$.

**Rearrange.** Differentiate $s^2 + 10s + K = 0$ with respect to $K$: $2s\dfrac{ds}{dK} + 10\dfrac{ds}{dK} + 1 = 0$. Subtract $1$ from both sides and divide by $2s + 10$:

$$\frac{ds}{dK} = \frac{-1}{2s + 10}$$

## Worked example 3 continued: a 10% gain change
<!-- bite: 291e93c6-9f4e-4ba8-ac43-609ad984e160 -->

**Put in the values.** At $s = -5 + 5j$, $2s + 10 = 10j$, so $\dfrac{ds}{dK} = \dfrac{-1}{10j} = 0.1j$. Then $S = \dfrac{50}{-5 + 5j} \times 0.1j = \mathbf{0.5 - 0.5j}$, with $|S| = 0.707$.

A $10\%$ rise gives $\Delta s \approx (0.5 - 0.5j)(-5 + 5j)(0.1) = 0.5j$, so the pole is predicted at $-5 + 5.5j$. The exact pole at $K = 55$ is $-5 + 5.48j$: a close match, because the locus here is a straight line.

![The root locus of K over s(s+10): a vertical line through -5. At K = 50 the pole -5+5j is blue; an orange arrow shows the predicted move of 0.5j, and the exact pole at K = 55 sits just below its tip.](images/ct-25a-we3-sensitivity.svg)

## Worked example 4: sensitivity near the breakaway point
<!-- bite: 4e37e924-4fcf-440f-b33c-85b2802c1108 -->

**What we know:** the same loop, but now $K = 26$, just past the breakaway point at $s = -5$ (which is reached at $K = 25$). The upper pole is $s = -5 + 1j$.

**What we want:** $S = ?$, compared with worked example 3.

**Put in the values.** $2s + 10 = 2j$, so $\dfrac{ds}{dK} = \dfrac{-1}{2j} = 0.5j$. Then $S = \dfrac{26}{-5 + j} \times 0.5j = \mathbf{0.5 - 2.5j}$, with $|S| = 2.55$: about $3.6$ times as sensitive as at $K = 50$.

## Worked example 4 continued: where the linear estimate breaks
<!-- bite: f5e6c554-1e27-431d-a2c6-be7b29fde329 -->

A $10\%$ rise is predicted to move the pole by $\Delta s \approx (0.5 - 2.5j)(-5 + j)(0.1) = 1.3j$, to $-5 + 2.3j$. The exact pole at $K = 28.6$ is $-5 + 1.90j$.

Two lessons: near a breakaway point the poles move a lot for a small gain change, and the linear estimate is only rough there, because $\dfrac{ds}{dK}$ blows up at the breakaway itself ($2s + 10 = 0$). **Don't put the nominal design next to a breakaway point.**

![The same locus at K = 26: the blue pole at -5+1j, an orange arrow to the predicted -5+2.3j, and the exact pole at -5+1.90j in pink, well below the arrow's tip.](images/ct-25a-we4-breakaway.svg)

## Worked example 5: a nominal gain that keeps the specification
<!-- bite: f678c4a7-2b2d-45a5-b99b-f04127030522 -->

**What we know:** $G(s) = \dfrac{K}{s(s+10)}$, but the actuator's gain is only known to within $0.5$ to $1.5$ times nominal, so $K$ ranges from $0.5K_0$ to $1.5K_0$. The specification wants $\zeta \ge 0.5$ and $\sigma \ge 4$ (settling in $4/\sigma \le 1$ s) for every $K$ in that range.

**What we want:** the range of nominal gains $K_0$ that works, and a check of one choice.

**Upper limit (damping).** For $K > 25$, $\zeta = \dfrac{10}{2\sqrt{K}} = \dfrac{5}{\sqrt{K}}$. $\zeta \ge 0.5$ needs $\sqrt{K} \le 10$, so $K \le 100$.

**Lower limit (speed).** For $K < 25$ the poles are real, and the slower one is $-5 + \sqrt{25 - K}$. $\sigma \ge 4$ needs $\sqrt{25 - K} \le 1$, so $K \ge 24$.

## Worked example 5 continued: choosing $K_0$
<!-- bite: fe762b1e-58be-47e5-96d3-f0d0e2a3622c -->

**Put in the values.** The low end $0.5K_0 \ge 24$ gives $K_0 \ge 48$. The high end $1.5K_0 \le 100$ gives $K_0 \le 66.7$. **Any $K_0$ from $48$ to $66.7$ works.**

Check $K_0 = 56$: the range is $K = 28$ to $84$. At $K = 28$ the poles are $-5 \pm 1.73j$, $\zeta = 0.94$; at $K = 84$ they are $-5 \pm 7.68j$, $\zeta = \mathbf{0.55}$. $\sigma = 5$ throughout, so every pole stays in the region.

![The locus of K over s(s+10) with the allowed region drawn: the poles for K = 28 to 84 (blue) all lie on the line Re(s) = -5, inside the 60-degree wedge and left of Re(s) = -4. The edge, K = 100 with zeta 0.5, is marked in pink.](images/ct-25a-we5-range.svg)

## Your turn: a robust nominal gain
<!-- bite: 3d794eb6-84f4-4b15-b59d-118e19651ba7 -->

$G(s) = \dfrac{K}{s(s+8)}$. The plant gain is known to within $0.6$ to $1.4$ times nominal. The specification wants $\zeta \ge 0.6$ and $\sigma \ge 3$ for every $K$ in the range. Find the range of nominal gains $K_0$ that works.

<details><summary>Check</summary>

For $K > 16$, $\zeta = \dfrac{4}{\sqrt{K}} \ge 0.6$ needs $K \le 44.4$. For $K < 16$, the slow pole $-4 + \sqrt{16 - K}$ needs $\sqrt{16 - K} \le 1$, so $K \ge 15$. Then $0.6K_0 \ge 15$ gives $K_0 \ge 25$, and $1.4K_0 \le 44.4$ gives $K_0 \le 31.7$. **$K_0$ from $25$ to $31.7$.**

</details>

## Common pitfalls
<!-- bite: e6a6ea30-d20b-4ccf-9397-7454daafe8a2 -->

1. **Reading a big gain margin as a good design.** Worked example 1 had a margin of $4$, yet doubling the gain left $\zeta = 0.14$. Check performance across the range, not only stability.
2. **Checking only the nominal point.** Robustness is about the ends of the range. Always compute the poles at both ends.
3. **Forgetting that the gain isn't the only uncertain number.** A drifting damping or mass needs a root contour (worked example 2), not the gain locus.
4. **Designing next to a breakaway point.** Sensitivity is highest there (worked example 4), so a small drift moves the poles a lot.
5. **Trusting $\Delta s \approx S\,s\,\Delta K/K$ for big changes.** It is a straight-line estimate; for large changes, solve for the poles exactly.

## Limits: one parameter at a time
<!-- bite: e5e6dfbf-57f0-4f05-b16b-0ea967bc777f -->

- **Several parameters together.** The root locus handles one uncertain number at a time. When many drift at once, engineers use frequency-domain tools: the gain and phase margins of [[control-theory/45-frequency-response-3|lesson 45]]–[[control-theory/48-frequency-response-6|lesson 48]] and, for guaranteed bounds, $H_\infty$ control ([[control-theory/118-h2-and-h-infinity-control|lesson 118]]).
- **Unmodelled dynamics.** A pole the model left out (a fast sensor, a flexible shaft) can't be covered by any range of the parameters you did model. Keep some margin for it.
- **Adapting instead of tolerating.** When the range is too wide for any fixed controller, the controller can retune itself as the plant changes: gain scheduling and adaptive control ([[control-theory/111-nonlinear-design-1|lesson 111]]–[[control-theory/114-nonlinear-design-4|lesson 114]]).

## Check your understanding
<!-- bite: 152101de-2f8c-4c90-9d44-f1b79e68bcd6 -->

Try each one before you open the answer.

1. <!-- q: exact id="214a5179-ee3c-4016-8edb-ac38ba727588" answer="4" -->
   A loop goes unstable at $K_u = 60$ and runs at $K_0 = 15$. What is its gain margin, as a ratio?

   <details><summary>Answer</summary>

   $GM = 60/15 = \mathbf{4}$, about $12$ dB.

   </details>

2. <!-- q: mcq id="72a21f59-f684-4851-acdb-e2edb0fe6c4f" -->
   Why are closed-loop poles near a breakaway point especially sensitive to the gain?

   - [x] Because $\dfrac{ds}{dK}$ grows without limit as the pole approaches the breakaway point
   - [ ] Because the gain margin is zero there
   - [ ] Because the poles are always unstable there
   - [ ] Because the root contour ends there

   <details><summary>Answer</summary>

   At the breakaway point the derivative of the characteristic equation with respect to $s$ is zero, so $\dfrac{ds}{dK}$ is unbounded there. Worked example 4 showed a pole $3.6$ times as sensitive as one further along the locus.

   </details>

3. <!-- q: mcq id="1282e1ec-ea55-4139-832f-70966f2b5778" -->
   A design is stable for every plant gain in its range. What has been shown?

   - [x] Robust stability, but not yet robust performance
   - [ ] Robust performance
   - [ ] That the gain margin is infinite
   - [ ] Nothing, unless the root sensitivity is zero

   <details><summary>Answer</summary>

   Stable over the range is robust stability. Robust performance also needs the specification (overshoot, settling) met over the range, as worked example 1 showed.

   </details>

4. <!-- q: open id="07e27f15-116d-44f8-ae25-573726b13673" -->
   Explain how the root locus helps an engineer design a control system that is robust to parameter changes.

   <details><summary>Answer</summary>

   The root locus shows how the closed-loop poles move as a parameter changes. (1) The gain at the imaginary-axis crossing gives the gain margin, so you can see how much the gain can grow before instability. (2) Drawing a root contour for any other uncertain parameter shows where the poles go over its whole range. (3) The root sensitivity $S = \frac{K}{s}\frac{ds}{dK}$ measures how far a pole moves per change; poles near breakaway points are the most sensitive, so you design away from them. (4) You can then place the nominal gain, or add compensator poles and zeros, so the poles at both ends of the range stay inside the region the specification allows.

   </details>

## Check your understanding: worked problems
<!-- bite: 8ef157bc-52bd-4d4f-9a1d-9d607226a715 -->

Work each one on paper first, then check.

1. <!-- q: exact id="bc77a505-2adc-49c9-ab29-bf5a66718eae" answer="3" -->
   $G(s) = \dfrac{K}{s(s+3)(s+5)}$, unity feedback, nominal $K_0 = 40$. What is the gain margin, as a ratio?

   <details><summary>Answer</summary>

   The characteristic equation is $s^3 + 8s^2 + 15s + K = 0$. The $s^1$ row of the Routh array is zero when $K_u = 8 \times 15 = 120$. $GM = 120/40 = \mathbf{3}$.

   </details>

2. <!-- q: exact id="275c64c4-1f15-4a6d-8a6f-2908fb16203d" answer="4" -->
   A loop's characteristic equation is $s^2 + as + 16 = 0$, with $a$ uncertain. What is the smallest $a$ that gives $\zeta \ge 0.5$?

   <details><summary>Answer</summary>

   $\omega_n = 4$, so $2\zeta\omega_n = a$ gives $a = 2 \times 0.5 \times 4 = \mathbf{4}$.

   </details>

3. <!-- q: exact id="b04fe33a-f063-4d2f-ae8d-1a055b51a8b6" answer="0.707" sigfigs="3" -->
   $s^2 + 6s + K = 0$ at $K = 18$, so the upper pole is $-3 + 3j$. What is $|S|$, the magnitude of its root sensitivity?

   <details><summary>Answer</summary>

   $\dfrac{ds}{dK} = \dfrac{-1}{2s + 6} = \dfrac{-1}{6j} = \dfrac{j}{6}$. $S = \dfrac{18}{-3 + 3j} \times \dfrac{j}{6} = 0.5 - 0.5j$, so $|S| = \mathbf{0.707}$.

   </details>

4. <!-- q: exact id="91e2ebe0-2883-4588-9d6c-a621fd252cf8" answer="100" -->
   On $G(s) = \dfrac{K}{s(s+12)}$, what is the largest $K$ that keeps $\zeta \ge 0.6$?

   <details><summary>Answer</summary>

   $\zeta = \dfrac{12}{2\sqrt{K}} = \dfrac{6}{\sqrt{K}} \ge 0.6$ needs $\sqrt{K} \le 10$, so $K \le \mathbf{100}$.

   </details>

## Before moving on
<!-- bite: cc03d0c7-5c3a-41a7-9e38-5a4774c25d1c -->

You can read a gain margin off the locus, draw a root contour for any uncertain parameter, measure a pole's sensitivity, and choose a nominal gain that keeps the specification over a whole plant range. **Next:** [[control-theory/43-frequency-response-1|43 — Frequency Response 1: Bode Plots]], where the same margins are read from the frequency response instead.

## Related
<!-- bite: 1f25511a-400a-421a-a5c9-81ae3a8726ab -->

- Previous: [[control-theory/41-root-locus-design-2|41 — Design by Root Locus 2: Lead and Lag, Worked]], after [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]] — the compensators you would add when no gain meets the spec over the range.
- [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]]: the sensitivity of the whole transfer function, where this lesson looks at single poles.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: fd9c7dbf-c731-4596-89bf-84893dad8c4e -->

**Level:** Intermediate. **Covers:** robust stability and robust performance, gain margin from the root locus, root contours for parameters other than the gain, root sensitivity and its peak near breakaway points, and choosing a nominal gain that keeps the poles in the allowed region over a plant range.

**Where it sits:** lesson 42 of 122, after the two root locus design lessons.

**Source:** written for the SSG 435 (Control Systems Analysis) robust-control question, with root sensitivity after N. S. Nise, *Control Systems Engineering*, chapter 8. Every pole, gain and sensitivity is checked in `scripts/diagrams/control_robust.py`.
