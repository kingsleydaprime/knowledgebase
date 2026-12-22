---
id: 57fdf200-5bad-4731-b972-15b2edb5c7b2
---

# Frequency Response 4: Loop Shaping and Margins, Worked

**Loop shaping is choosing a controller so the loop gain has the right size at each frequency; gain and phase margins say how far the loop is from instability.**

## Before you start
<!-- bite: 97c3d15d-f856-4fcc-92e2-151e4290b3b5 -->

You should have read [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]], which covered shaping a loop by its Bode plot, bandwidth, and the gain and phase margins that say how safe it is. This lesson carries straight on from it.

## What loop shaping and margins are
<!-- bite: a6cb57f9-b3b9-4f80-8392-57a26f617de9 -->

Frequency Response 3 gave you sensitivity, bandwidth and the two margins. What do they come to when you put numbers on a loop you've never seen?

## Worked example 1: both margins on a fresh loop
<!-- bite: 58092db1-fd96-4386-b93d-2e0ed49c034d -->

**Formula.** Phase margin: find $\omega_c$ from $|L(j\omega_c)| = 1$, then $PM = 180° + \angle L(j\omega_c)$. Gain margin: find where the phase is $-180°$, then $GM = 1/|L|$ there.

**Knowns:** $L(s) = 2/(s(s+1)(s+3))$, so the phase is $-90° - \tan^{-1}\omega - \tan^{-1}(\omega/3)$.

**Want:** $\omega_c$, the phase margin, and the gain margin $= ?$

## Worked example 1 continued: both margins on a fresh loop
<!-- bite: 2d5fca12-844b-43b3-a7c8-f457b0f714c7 -->

**Put in the values:** $|L| = 1$ at $\omega_c = \mathbf{0.569}$ rad/s, where the phase is $-130.39°$, so $PM = \mathbf{49.6°}$ — safely past the $45°$ target, implying $\zeta \approx 0.50$. The phase reaches $-180°$ when $\tan^{-1}\omega + \tan^{-1}(\omega/3) = 90°$, that is at $\omega = \sqrt{3} = 1.732$ rad/s, where $|L| = 1/6$: $GM = \mathbf{6.0}$ ($15.6$ dB), so the gain could grow sixfold, to $K = 12$, before instability. The closest approach to $-1$ on the Nyquist plot is $0.612$, giving $M_s = 1.63$, also inside its target of $2$.

![Bode plot of 2/(s(s+1)(s+3)) with margins marked: crossover at 0.569 rad/s with phase margin 49.6 degrees, and magnitude -15.6 dB at 1.732 rad/s where the phase is -180 degrees, a gain margin of 6.](images/ct-w31-27-we1-margins.svg)

## Worked example 2: sensitivity at two frequencies
<!-- bite: c713c34d-3373-495a-b115-68cfdace9c4d -->

**Formula.** $T = L/(1 + L)$ and $S = 1/(1 + L)$, as complex numbers, so $S + T = 1$ exactly at every frequency.

**Knowns:** $L(s) = 4/(s+2)$. Evaluate at $\omega = 0$ and at $\omega = 6$ rad/s.

**Want:** $|T|$ and $|S|$ at each frequency $= ?$

## Worked example 2 continued: sensitivity at two frequencies
<!-- bite: 733610eb-4805-4637-b4bc-7b75d0653ff1 -->

**Put in the values:** at $\omega = 0$, $L = 2$ (real), so $T = 2/3 = \mathbf{0.667}$ and $S = 1/3 = \mathbf{0.333}$: the loop follows references and rejects disturbances. At $\omega = 6$, $L = 0.2 - 0.6j$ with $|L| = 0.632$, and the formulas give $|T| = \mathbf{0.471}$ and $|S| = \mathbf{0.745}$. Note the magnitudes do not add to $1$ ($0.471 + 0.745 > 1$); the **complex numbers** $S$ and $T$ do. That is the trap of [[control-theory/49-nyquist-1|lesson 49]] in miniature.

![Sensitivity magnitudes for L = 4/(s+2): |T| falls from 0.667 at low frequency while |S| rises from 0.333 towards 1, crossing near 1 rad/s; at w = 6, |T| = 0.471 and |S| = 0.745.](images/ct-w31-27-we2-st.svg)

## Worked example 3: pricing a delay in margin
<!-- bite: 6ac585ee-b149-4c86-abce-53ac5f926e2b -->

**Formula.** Delay margin $= PM/\omega_c$ with the phase margin in radians. A delay $T$ costs $\omega_c T$ radians ($\times 180/\pi$ degrees) of phase margin at crossover.

**Knowns:** a loop with $PM = 40°$ at $\omega_c = 5$ rad/s. A sensor delay of $0.2$ s is proposed.

**Want:** the delay margin, and the phase margin left after the delay $= ?$

## Worked example 3 continued: pricing a delay in margin
<!-- bite: 0b82ed5a-e38f-4620-a165-4b1c4ac5957a -->

**Put in the values:** delay margin $= (40 \times \pi/180)/5 = \mathbf{0.140}$ s, so any extra delay beyond $0.14$ s destabilises the loop. The proposed $0.2$ s costs $5 \times 0.2 = 1$ rad $= 57.3°$, leaving $PM = 40 - 57.3 = \mathbf{-17.3°}$: negative margin, oscillatory at best. The same delay in a slower loop crossing at $0.5$ rad/s would cost only $5.7°$. Delay is priced by the crossover you chose, which is why fast loops and slow sensors do not mix.

![Delay margin bars: a 40 degree phase margin at crossover 5 rad/s allows 0.140 seconds of extra delay, while the proposed 0.2 second delay costs 57.3 degrees and removes the margin entirely.](images/ct-w31-27-we3-delay.svg)

## Worked example 4: checking the hard limits before tuning
<!-- bite: d56ffb6c-9d09-4f10-b846-c4af1b74d348 -->

**Formula.** The caps of [[control-theory/45-frequency-response-3|lesson 45]]'s table: an unstable pole at $p$ needs $\omega_c > 2p$; a right-half-plane zero at $z$ needs $\omega_c < z/2$; a delay $T$ needs $\omega_c < 1/T$.

**Knowns:** a plant with an unstable pole at $p = 1.2$, a right-half-plane zero at $z = 8$, and a delay of $T = 0.2$ s. Then change only the zero, to $z = 3$.

**Want:** the feasible crossover window in each case $= ?$

## Worked example 4 continued: checking the hard limits before tuning
<!-- bite: 0872fdd0-1065-40f7-a0eb-dd2ca29813fd -->

**Put in the values:** with $z = 8$: the pole needs $\omega_c > 2.4$, the zero allows $\omega_c < 4$, and the delay allows $\omega_c < 5$, so the window $\mathbf{2.4 < \omega_c < 4}$ **is feasible**, though narrow — design near $3$ rad/s. With $z = 3$: the zero allows only $\omega_c < 1.5$, below the $2.4$ lower bound, so **no window exists** and no controller gives reasonable margins. Checking this takes a minute; tuning past it takes a month and still fails.

![Feasible crossover window bars for unstable pole 1.2, right-half-plane zero 8 and delay 0.2 s: crossover must exceed 2.4 and stay below 4 (delay cap 5), while a zero at 3 would cap it at 1.5 and close the window.](images/ct-w31-27-we4-window.svg)

## Runnable check: find a crossover yourself
<!-- bite: 5eee1ced-023c-4ee4-b480-d3f4790a2f96 -->

Worked example 1's crossover by bisection, as a script. Save as `margins.py` and run `python3 margins.py` — only `cmath` and `math`:

```python
import cmath, math
def L(s):
    return 2 / (s * (s + 1) * (s + 3))
lo, hi = 1e-4, 1e4
for _ in range(80):
    m = math.sqrt(lo * hi)
    if abs(L(1j * m)) > 1:
        lo = m
    else:
        hi = m
wc = math.sqrt(lo * hi)
pm = 180 + math.degrees(cmath.phase(L(1j * wc)))
print(f"crossover wc = {wc:.3f} rad/s, PM = {pm:.1f} deg")
print(f"at w = sqrt(3): |L| = {abs(L(1j * math.sqrt(3))):.3f}, GM = {1 / abs(L(1j * math.sqrt(3))):.2f}")
```

You should see:

```text
crossover wc = 0.569 rad/s, PM = 49.6 deg
at w = sqrt(3): |L| = 0.167, GM = 6.00
```

The bisection needs $|L|$ falling through $1$ once, as it does for this loop; a loop whose magnitude crosses $0$ dB several times needs each crossing examined, which is [[control-theory/49-nyquist-1|lesson 49]]'s warning about classical margins.

## Common pitfalls
<!-- bite: e4cb19bf-a4d3-4aaa-ba70-0931c1ada76f -->

1. **Reading phase margin at the wrong frequency.** It's at crossover ($|L| = 1$), not where the phase is −180°.
2. **Trusting PM alone.** A loop can have good PM and GM and still be fragile, as [[control-theory/49-nyquist-1|lesson 49]] shows.
3. **Pushing bandwidth past the hard limits.** No tuning beats a delay or a right-half-plane zero.
4. **Forgetting delay costs more at higher crossover.** The lag is $\omega_c T$, so a faster loop loses more margin to the same delay.
5. **Adding magnitudes that only add as complex numbers.** Worked example 2: at $\omega = 6$, $|S| + |T| = 0.745 + 0.471 > 1$, while $S + T = 1$ exactly. Quote $S$ and $T$ as complex numbers, or quote magnitudes separately.
6. **Reading the gain margin as a decibel subtraction.** GM is a factor: $|L| = 1/6$ at the phase crossing means $GM = 6$, or $15.6$ dB. Saying the margin is $-15.6$ dB confuses the reading with the margin.

## Limits: margins are a local promise
<!-- bite: 231a1135-de44-4199-9268-373b59a095fe -->

- **Classical margins guard two directions only.** Gain margin looks along the negative real axis, phase margin at crossover; a curve that swings close to $-1$ elsewhere ([[control-theory/49-nyquist-1|lesson 49]]) can have fine margins and still be fragile.
- **The caps are rules of thumb with teeth.** The $z/2$, $1/T$ and $2p$ bounds of worked example 4 are approximate, but exceeding them badly fails in practice for every controller, as [[control-theory/52-nyquist-4|lesson 52]] shows.
- **A measured Bode plot is only as good as its sweep.** Margins read from hardware are trustworthy only over the frequencies actually measured, with the loop in its real operating condition.

## Check your understanding: worked problems
<!-- bite: c3e48035-8af5-4dfb-ad65-7a71537cf448 -->

Work each one on paper first, then check.

1. <!-- q: exact id="dfdb8115-b530-4938-a406-58fbc721abe1" answer="30" accept="30°" -->
   At crossover a loop's phase is $-150°$. What is its phase margin, in degrees, and what damping ratio does it suggest?

   <details><summary>Answer</summary>

   $PM = 180 - 150 = \mathbf{30°}$, suggesting $\zeta \approx 30/100 = \mathbf{0.30}$ from the rule of thumb — oscillatory, below the $45°$ target.

   </details>

2. <!-- q: exact id="f77f766d-ff7f-48a8-9574-dd15406f7a57" answer="14" sigfigs="2" -->
   Where a loop's phase is $-180°$, its magnitude is $0.2$. What is the gain margin in decibels?

   <details><summary>Answer</summary>

   $GM = 1/0.2 = 5$, which is $20\log_{10} 5 = \mathbf{14.0}$ dB.

   </details>

3. <!-- q: exact id="95dcf7ee-43d4-4981-873a-e61157fe1f6b" answer="0.25" sigfigs="2" -->
   A loop has a phase margin of $0.5$ rad at a crossover of $2$ rad/s. What is its delay margin, in seconds?

   <details><summary>Answer</summary>

   $0.5/2 = \mathbf{0.25}$ s of extra delay would wipe out the margin.

   </details>

4. <!-- q: exact id="fd8c4c57-ea73-4ab7-a188-cd4ec1607327" answer="0.9" sigfigs="2" -->
   At some frequency the (real, positive) loop gain is $L = 9$. What are $|S|$ and $|T|$ there?

   <details><summary>Answer</summary>

   $T = 9/10 = \mathbf{0.9}$ and $S = 1/10 = 0.1$: strong loop gain means reference followed and disturbances rejected, at that frequency.

   </details>

## Before moving on
<!-- bite: d7c2bdff-de5b-4001-b44e-3c16da3313aa -->

You can shape a loop, read both margins, turn PM into a damping ratio, and cost a delay. **Next:** [[control-theory/47-frequency-response-5|47 — Frequency Response 5: Reading Bode Plots and Design by Gain Adjustment]], which reads Bode plots backwards and sets the margins by choosing the gain.

## Related
<!-- bite: c77b271e-b30f-435a-b875-14ecb398a922 -->

- Previous: [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]] — shaping a loop by its Bode plot, bandwidth, and the gain and phase margins that say how safe it is.
- [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]]: delay in the time domain.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 43a4dc4b-9dd7-4dd5-a251-9d5a01994fcc -->

**Level:** Intermediate. **Covers:** Both margins on a fresh loop, sensitivity at two frequencies, the margin a delay costs, and the hard limits checked before tuning.

**Where it sits:** lesson 46 of 122, part 4 of 6 on frequency response.

**Source:** `[reference]`, assembled from standard control texts. Margins computed by `scripts/diagrams/control_theory.py`.
