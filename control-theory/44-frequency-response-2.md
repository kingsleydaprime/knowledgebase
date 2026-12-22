---
id: d56f59f0-559c-4f7c-995a-131f3bdb3534
---

# Frequency Response 2: Bode Plots, Worked

**A Bode plot shows a loop's gain in decibels and its phase, both against frequency on a log scale.**

## Before you start
<!-- bite: a51495e7-671a-4bf2-a909-daeda2bea229 -->

You should have read [[control-theory/43-frequency-response-1|43 — Frequency Response 1: Bode Plots]], which covered how a system treats slow and fast wiggles, and sketching its Bode plot from the pieces. This lesson carries straight on from it.

## What a Bode plot is
<!-- bite: 6e410dc3-7ef9-47a0-a143-fb285b9ad284 -->

Frequency Response 1 gave you decibels, corner frequencies and the straight-line sketch. Can you use them on fresh loops, with a zero, a resonance and a delay?

## Worked example 1: gain and phase at chosen frequencies
<!-- bite: 0cabc79a-d77b-4d86-8152-06db78f4c649 -->

**Formula.** Put $s = j\omega$: magnitude $|G(j\omega)|$ in decibels is $20\log_{10}|G(j\omega)|$, and the phase is the angle of $G(j\omega)$. For $G = 5/(s+2)$ the corner is at $\omega_c = 2$.

**Knowns:** $G(s) = 5/(s+2)$, so $G(j\omega) = 5/(2 + j\omega)$. Evaluate at the corner $\omega = 2$ and at $\omega = 6$ rad/s.

**Want:** the gain in decibels and the phase at each frequency $= ?$

## Worked example 1 continued: gain and phase at chosen frequencies
<!-- bite: 54f93bb5-07c0-4acb-b756-7f37ca186832 -->

**Put in the values:** at $\omega = 2$, $|2 + 2j| = 2\sqrt{2}$, so $|G| = 5/(2\sqrt{2}) = \mathbf{1.768}$ ($\mathbf{+4.95}$ dB) and the phase is $\mathbf{-45°}$, exactly as the corner rule promises. At $\omega = 6$, $|2 + 6j| = \sqrt{40}$, so $|G| = 5/\sqrt{40} = \mathbf{0.791}$ ($\mathbf{-2.04}$ dB) and the phase is $-\tan^{-1}(6/2) = \mathbf{-71.57°}$. Below the corner the gain is nearly its $\omega = 0$ value of $2.5$; past it, the gain falls away.

![Bode plot of 5/(s+2): at the corner w = 2 the gain is 1.768, 4.9 dB, phase -45 degrees; at w = 6 the gain is 0.791, -2.0 dB, phase -71.6 degrees, marked on both panels.](images/ct-w31-26-we1-gainphase.svg)

## Worked example 2: sketching slopes for a loop with a zero
<!-- bite: d6de82a0-00b5-4628-95ed-27be0e95bb5e -->

**Formula.** Start from the low-frequency slope, subtract $20$ dB per decade at each pole's corner, add $20$ at each zero's corner; the final slope is $-20(n - m)$ dB per decade.

**Knowns:** $G(s) = 10(1 + s/5)/(s(1 + s/2)(1 + s/20))$: one integrator, poles with corners at $2$ and $20$ rad/s, one zero with corner at $5$ rad/s. So $n = 3$, $m = 1$.

**Want:** the slope in each frequency band, the velocity error constant, and the exact values at $\omega = 1$ rad/s $= ?$

## Worked example 2 continued: sketching slopes for a loop with a zero
<!-- bite: a142c74a-86c3-431c-9c02-68ebb364b46f -->

**Put in the values:** the initial slope is $-20$ dB per decade (one integrator), passing through $20\log_{10} K_v = \mathbf{20}$ dB at $\omega = 1$ on its extension, so $K_v = \mathbf{10}$. Slope changes: $-40$ after the pole at $2$, back to $-20$ after the zero at $5$, then $-40$ after the pole at $20$, which is the final slope $-20(3 - 1)$. Exactly at $\omega = 1$ the true values are $|G| = \mathbf{9.11}$ ($19.19$ dB) and phase $\mathbf{-108.1°}$: the straight-line sketch is within a decibel there, which is why hand sketches are good enough for a first design.

![Bode plot of 10(1+s/5) over s(1+s/2)(1+s/20): slope -20 dB per decade at low frequency, -40 after 2 rad/s, -20 after the zero at 5, -40 after 20 rad/s, with velocity error constant 10.](images/ct-w31-26-we2-bode.svg)

## Worked example 3: resonance present, and resonance absent
<!-- bite: ea763ab6-66c2-4bdd-acd5-bac2e93e9d3c -->

**Formula.** Peak $M_r = 1/(2\zeta\sqrt{1 - \zeta^2})$ at $\omega_r = \omega_n\sqrt{1 - 2\zeta^2}$, valid only when the quantity under the second root is positive, that is when $\zeta < 0.707$.

**Knowns:** $\omega_n^2/(s^2 + 2\zeta\omega_n s + \omega_n^2)$ with $\omega_n = 4$ rad/s, first with $\zeta = 0.25$, then with $\zeta = 0.85$.

**Want:** the peak size and frequency in each case $= ?$

## Worked example 3 continued: resonance present, and resonance absent
<!-- bite: f487c7fd-2d2e-4c0e-b0f0-5814d372a59a -->

**Put in the values:** for $\zeta = 0.25$, $M_r = 1/(0.5\sqrt{0.9375}) = \mathbf{2.07}$ ($\mathbf{+6.30}$ dB) at $\omega_r = 4\sqrt{0.875} = \mathbf{3.74}$ rad/s: wiggles near $3.74$ rad/s come out twice as big as slow ones. For $\zeta = 0.85$ the expression $1 - 2\zeta^2 = -0.445$ is negative, so there is **no peak at all** — the magnitude falls monotonically. The slip to avoid is computing a peak frequency from a negative root: check $\zeta < 0.707$ first.

![Second-order Bode magnitudes with natural frequency 4 rad/s: damping 0.25 peaks at 2.07 (6.3 dB) near 3.74 rad/s, while damping 0.85 has no peak and falls monotonically.](images/ct-w31-26-we3-resonance.svg)

## Worked example 4: what a delay does at one frequency
<!-- bite: 1626590f-f4ba-4b0d-a0e9-ddfe35f53a29 -->

**Formula.** A delay $e^{-sT}$ has magnitude $1$ at every frequency and phase $-\omega T$ radians, added to the rest of the phase. A pole $1/(1 + s/10)$ has phase $-\tan^{-1}(\omega/10)$.

**Knowns:** $G(s) = e^{-0.2s}/(1 + s/10)$. Evaluate at $\omega = 20$ rad/s, keeping the phase unwrapped (not folded back by $360°$).

**Want:** the gain in decibels and the total phase $= ?$

## Worked example 4 continued: what a delay does at one frequency
<!-- bite: fd7614b2-b491-4540-8e37-48177aca1b24 -->

**Put in the values:** magnitude is $|1/(1 + 2j)| = 1/\sqrt{5} = \mathbf{0.447}$ ($\mathbf{-6.99}$ dB) — the delay changed nothing there. The phase is $-\tan^{-1}(2) - \omega T$ in degrees $= -63.43° - 229.18° = \mathbf{-292.62°}$ unwrapped. A wrapped plot would show $+67.38°$ and hide the damage: delay phase must be accumulated, not folded, which is why [[control-theory/45-frequency-response-3|lesson 45]] treats delay as a direct tax on stability margin.

![Phase of e^{-0.2s} over (1+s/10) falling without limit as frequency rises, reaching -292.6 degrees at 20 rad/s unwrapped, while the magnitude panel is exactly the delay-free pole plot.](images/ct-w31-26-we4-delay.svg)

## Runnable check: evaluate a Bode point anywhere
<!-- bite: d527fd5f-4888-4f1e-8c02-5c01ad037ead -->

Worked example 1's plant at four frequencies, as a script. Save as `bode_points.py` and run `python3 bode_points.py` — only `cmath` and `math`:

```python
import cmath, math
def G(s):
    return 5 / (s + 2)
for w in (0.5, 2, 6, 20):
    v = G(1j * w)
    print(f"w={w:g}: |G|={abs(v):.3f} ({20 * math.log10(abs(v)):+.2f} dB), phase {math.degrees(cmath.phase(v)):.1f} deg")
```

You should see:

```text
w=0.5: |G|=2.425 (+7.70 dB), phase -14.0 deg
w=2: |G|=1.768 (+4.95 dB), phase -45.0 deg
w=6: |G|=0.791 (-2.04 dB), phase -71.6 deg
w=20: |G|=0.249 (-12.08 dB), phase -84.3 deg
```

The corner row is the one to memorise: at $\omega = \omega_c$ the phase is $-45°$ and the gain is $3$ dB below its low-frequency value, for every first-order pole.

## Common pitfalls
<!-- bite: 311d6ec1-5d63-4c88-b7d0-9ded7b94d8bd -->

1. **Mixing up gain and decibels.** A gain of 0.5 is −6 dB, not −50 dB.
2. **Starting the sketch at 0 dB.** Start at the low-frequency gain, including any integrators.
3. **Forgetting delay's phase.** It doesn't show on the magnitude plot at all.
4. **Ignoring peaks above 0 dB.** A resonance can cross 0 dB at a frequency the rigid model never shows.
5. **Reading a peak that does not exist.** For $\zeta \geq 0.707$ the quantity $1 - 2\zeta^2$ is negative and there is no resonant peak (worked example 3); forcing the formula gives a meaningless frequency.
6. **Folding delay phase back into range.** At $\omega = 20$ rad/s with $T = 0.2$ s the true phase is $-292.62°$, not $+67.38°$. Wrapped phase hides exactly the lag that destabilises loops.

## Limits: what a Bode plot assumes
<!-- bite: 56f504fc-c903-4a53-994d-089ebfd7145b -->

- **Steady sine only.** A frequency response describes the settled wiggle; it says nothing about the first swing after a sudden change, which is the time domain's job ([[control-theory/19-time-response-1|lesson 19]]-[[control-theory/22-time-response-4|lesson 22]]).
- **Linear systems only.** The size-and-phase answer holds for a linear (or linearised) loop; saturation and dead zones change the effective gain with amplitude, so the plot moves.
- **Straight lines are sketches.** The asymptote at a corner is $3$ dB off the true curve, and phase corners are spread over about a decade. Use the sketch to design, the computed curve to check.

## Check your understanding: worked problems
<!-- bite: 719f9be1-9b8b-4f4f-b855-32b8bac7b0c1 -->

Work each one on paper first, then check.

1. <!-- q: exact id="209d22c5-7726-4a22-b149-ecb0d82fa3fb" answer="1.414" sigfigs="3" accept="1.414|1.41" -->
   $G(s) = 8/(s+4)$. What is $|G|$ at its corner frequency $\omega = 4$ rad/s, and what is the gain in decibels?

   <details><summary>Answer</summary>

   $|G| = 8/(4\sqrt2) = \mathbf{1.414}$, which is $\mathbf{+3.01}$ dB, with phase $-45°$: the corner rule again.

   </details>

2. <!-- q: exact id="7db94d6f-62c7-4c7f-bc25-4b7b5408353c" answer="-40" accept="-40 dB/decade" -->
   A transfer function has $3$ poles and $1$ zero. What is its Bode magnitude slope at very high frequency, in decibels per decade?

   <details><summary>Answer</summary>

   $-20(n - m) = -20 \times 2 = \mathbf{-40}$ dB per decade.

   </details>

3. <!-- q: exact id="6611bb89-375f-4711-997a-2ea07cd15e07" answer="2.55" sigfigs="3" -->
   A second-order factor has $\zeta = 0.2$. What is its resonant peak $M_r$ as a gain?

   <details><summary>Answer</summary>

   $M_r = 1/(2 \times 0.2 \times \sqrt0.96) = \mathbf{2.55}$ (about $+8.1$ dB), since $0.2 < 0.707$ a peak does exist.

   </details>

4. <!-- q: exact id="17588e13-8ff4-4836-a83c-c2bdc873398f" answer="-171.9" sigfigs="3" accept="-171.9|-172" -->
   A pure delay of $T = 0.1$ s is in a loop. How many degrees of phase does it add at $\omega = 30$ rad/s?

   <details><summary>Answer</summary>

   $-\omega T = -3$ rad $= \mathbf{-171.9°}$: nearly half a turn of lag from a tenth of a second, which is why fast loops fear delay.

   </details>

## Before moving on
<!-- bite: cf456e99-b96c-45ee-8018-157f0d47005a -->

You can turn $s$ into $j\omega$, use decibels, and sketch a Bode plot from its pieces. **Next:** [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]], which uses these plots to design a loop and measure how safe it is.

## Related
<!-- bite: 82e3d61d-ecf8-44c4-aa30-4544bf0d9719 -->

- Previous: [[control-theory/43-frequency-response-1|43 — Frequency Response 1: Bode Plots]] — how a system treats slow and fast wiggles, and sketching its Bode plot from the pieces.
- [[digital-signal-processing/index|Digital Signal Processing]]: the same plots for filters.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: ffb59c7d-1a84-4c1e-afbc-1108df5ba3bc -->

**Level:** Intermediate. **Covers:** Four Bode problems worked: gain and phase at chosen frequencies, slopes with a zero, resonance, and a delay.

**Where it sits:** lesson 44 of 122, part 2 of 6 on frequency response.

**Source:** `[reference]`, assembled from standard control texts. Plots computed by `scripts/diagrams/control_theory.py`.
