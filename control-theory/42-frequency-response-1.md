---
id: 4bd534f7-7c37-454e-81be-528e4769ee25
---

# Frequency Response 1: Bode Plots

Lesson 40 bent a root locus until the poles behaved. What does the same loop do to a wiggle instead of a step — how much of each speed gets through, and how late?

## Before you start
<!-- bite: 3916b73f-67a0-4200-a6e0-9ffed001e7bb -->

You should have read [[control-theory/37-root-locus-2|37 — Root Locus 2: Sketching the Locus, Worked]], and be comfortable with logarithms and with complex numbers in polar form (a size and an angle).

After this lesson you will be able to:

1. say what happens to a sine wave passing through a linear system, and work it out by putting $s = j\omega$;
2. convert gains to decibels and back;
3. sketch a Bode plot from building blocks: gains, integrators, poles, zeros and delay;
4. spot a resonant peak and say why it's dangerous.

## What frequency response is
<!-- bite: ab0e9861-75bd-4228-a216-d31d50afd3d7 -->

A speaker's bass and treble settings are a frequency response: slow wiggles (bass) and fast ones (treble) come through at different strengths. Every system does this. Feed it a sine wave and, once the start-up has died away, **the output is a sine wave at the same frequency**; only its size and timing differ:

$$u(t) = A\sin\omega t \quad\longrightarrow\quad y(t) = A|G(j\omega)|\sin\big(\omega t + \angle G(j\omega)\big)$$

So to find out what happens at frequency $\omega$, put $s = j\omega$ into the transfer function. You get a complex number: its **size** $|G(j\omega)|$ is the gain, and its **angle** $\angle G(j\omega)$ is the phase shift, how far the output lags behind.

## Seeing a sine go through
<!-- bite: 6773dc81-563b-49bf-9af3-3b52e1db94a8 -->

![A sine wave of size 1 at 1 rad/s, red, through G = 1/(s + 1). After a short start-up the output, blue, is a sine of the same frequency, size 0.707, shifted 45 degrees later, which is 0.785 s.](images/sweep-sine-through.svg)

$G = 1/(s+1)$ fed a sine of size 1 at $\omega = 1$ rad/s. At $s = j1$, $G = 1/(1 + j)$: size $1/\sqrt2 = 0.707$, angle $-45°$. That's exactly what the blue output does once the start-up has died away: same frequency, 0.707 tall, and each peak $45°$ late, an eighth of a cycle, 0.785 s.

## Think of it like this
<!-- bite: 544117c8-d63e-41f9-bdc6-ace283e9ced2 -->

You're on a swing, and a friend pushes you in rhythm. If they push slowly, you just drift back and forth with their hands. Push at just the right rhythm and you go higher and higher. Push very fast, tiny jabs, and you barely move. The swing treats each pushing speed differently, and the frequency response is the list of how much you move, and how late, for every pushing speed.

**Where the analogy stops working.** The swing is a lightly damped system with one favourite speed. Many plants have none: they just pass slow wiggles and smother fast ones, like our car.

## Terms used in frequency response
<!-- bite: 372daab2-46a2-4a8b-ba88-686c58aece05 -->

1. **Frequency response**: This is the list of how a system treats a sine wave at each frequency: how much bigger or smaller the output is, and how far behind it lags.
2. **Decibel**: This is a logarithmic gain unit, written dB. A gain of $10$ is $+20$ dB, a gain of $0.1$ is $-20$ dB, and a gain of $1$ is $0$ dB. It turns multiplying gains into adding numbers.
3. **Corner frequency**: This is the frequency, written $\omega_c$, where a pole or zero starts to change the slope of the Bode magnitude plot. For a factor $1/(1 + s/\omega_c)$ the phase there is exactly $-45°$.
4. **Decade**: This is a factor of ten in frequency. Bode slopes are quoted per decade.
5. **Resonant peak**: This is the bump in the magnitude plot near the natural frequency of a lightly damped second-order factor, where the gain exceeds its low-frequency value.
6. **Phase lag**: This is how far behind the input the output sine sits, measured in degrees. A pole adds lag; a delay adds lag that grows with frequency.

## Why engineers love it
<!-- bite: bc076e53-a139-4d74-9ee5-0d39c23bca55 -->

You can **measure it directly on real hardware**, with no model. Inject sine waves of many frequencies, measure the size and delay of the output, and you have the plot. That's why the frequency domain dominates practical control: you can get the Bode plot of a plant nobody has ever modelled.

The car makes it concrete. Its transfer function is $0.02/(20s+1)$. Wiggle the engine force slowly, once every few minutes, and the speed follows fully. Wiggle it every 10 seconds ($\omega = 0.63$ rad/s) and $|20j\omega + 1| = 12.6$, so the speed moves only a twelfth as much, and lags by 85°. The car's mass smooths out fast wiggles.

## Bode plots and decibels
<!-- bite: 4265426c-f686-43d9-a335-bad0bb04bc1f -->

A **Bode plot** is two graphs against frequency on a log scale:

1. **Magnitude** in decibels: $20\log_{10}|G(j\omega)|$.
2. **Phase** in degrees: $\angle G(j\omega)$.

Why logs? They turn multiplying into adding. Systems in series multiply, so on a Bode plot they **add**: you can sketch a complicated plot by adding the plots of its simple factors. That's the whole reason for the format.

Decibels worth memorising:

| Gain | 0.01 | 0.1 | 0.5 | 1 | 2 | 10 | 100 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dB | −40 | −20 | −6 | **0** | +6 | +20 | +40 |

**0 dB means a gain of 1**: the wiggle passes through unchanged in size. In a loop, that frequency is where everything interesting happens.

## The building blocks
<!-- bite: e9d6bde8-c196-417a-b618-ce4b15726e98 -->

Every rational transfer function is a product of these, so its Bode plot is their sum:

| Factor | Magnitude | Phase |
| --- | --- | --- |
| Gain $K$ | flat at $20\log K$ | 0° |
| Integrator $1/s$ | −20 dB per decade, everywhere | −90°, everywhere |
| Differentiator $s$ | +20 dB per decade | +90° |
| Pole $1/(1 + s/\omega_c)$ | flat, then −20 dB per decade after $\omega_c$ | 0° falling to −90° |
| Zero $1 + s/\omega_c$ | flat, then +20 dB per decade after $\omega_c$ | 0° rising to +90° |
| Delay $e^{-sT}$ | flat at 0 dB | $-\omega T$, without limit |

A **decade** is a factor of ten in frequency. Remember this one: **each pole costs 20 dB per decade and 90° of phase; each zero gives them back.**

## One pole in detail
<!-- bite: 9baf6ca1-20c6-46b9-be98-0e13840faba3 -->

The car's shape, a single pole with corner frequency $\omega_c = 1/\tau$, is the block you'll meet most:

![The Bode plot of a single pole with its corner at 1 radian per second: the magnitude is flat at 0 decibels, is 3 decibels down at the corner, then falls at 20 decibels per decade; the phase falls from 0 to minus 90 degrees, passing minus 45 degrees exactly at the corner. Straight-line asymptotes are drawn dashed.](images/ct-bode-pole.svg)

**At the corner the magnitude is −3 dB and the phase is −45°.** The straight-line sketch misses by 3 dB there, which is close enough for design.

Now stare at the delay row of the table. A pure delay costs *nothing* in magnitude and *unlimited* phase. It gives no benefit and takes away the very thing that keeps a loop stable, as lesson 43 will show.

## Sketching by hand
<!-- bite: e74c7fcb-f553-407a-b39b-01168838c0f0 -->

Worth being able to do, because it builds the intuition the software plot doesn't:

1. Start at low frequency with the gain and any integrators: the slope is −20 dB per decade per integrator.
2. At each pole's corner, **subtract** 20 dB per decade from the slope.
3. At each zero's corner, **add** 20 dB per decade.
4. Phase: each pole takes away 90°, spread over about a decade either side of its corner; each zero adds 90°.

At high frequency the slope ends at $-20(n - m)$ dB per decade, where $n - m$ is how many more poles than zeros there are.

## Sketching our loop
<!-- bite: 343d6fc5-de33-4fd3-852f-a40fcda55335 -->

Take lesson 23's loop at $K = 1$: $L(s) = 1/(s(s+1)(s+2))$. Write it in corner form: $L = 0.5/(s(1 + s)(1 + s/2))$. Predict the slopes before looking.

1. Low frequency: gain 0.5 and one integrator, so −20 dB per decade, passing through $-6$ dB at $\omega = 1$.
2. Corner at 1: slope becomes −40.
3. Corner at 2: slope becomes −60, the final $-20 \times 3$.
4. Phase: starts at −90° (the integrator), falls towards −270°.

## Our loop's Bode plot
<!-- bite: 29dc0299-9cfb-4e54-ad64-010ab05051aa -->

Here is the plot those slopes describe.

![The Bode plot of 1 over s times s plus 1 times s plus 2: the magnitude falls at 20 decibels per decade, then 40 after 1 radian per second, then 60 after 2; the phase starts near minus 90 degrees and falls towards minus 270, crossing minus 180 at 1.414 radians per second.](images/ct-bode-loop.svg)

The phase crosses −180° at $\omega = 1.414$ rad/s, the same frequency Routh found in lesson 23. That's no coincidence, and lesson 43 explains why.

## Second-order resonance
<!-- bite: 8b72069d-b8e9-48e9-bc7c-4b91fa16781e -->

The second-order form rolls off at −40 dB per decade past $\omega_n$, with 180° of total phase lag. But for $\zeta < 0.707$ there's a **resonant peak**, the swing's favourite speed:

$$M_r = \frac{1}{2\zeta\sqrt{1-\zeta^2}} \qquad \text{at} \qquad \omega_r = \omega_n\sqrt{1 - 2\zeta^2}$$

![Bode magnitude of a second-order system for damping ratios 0.1, 0.3, 0.5 and 0.707: the 0.1 curve has a sharp peak of 14 decibels near the natural frequency, 0.3 has a 4.8 decibel peak, 0.5 a 1.2 decibel peak, and 0.707 has none.](images/ct-resonance.svg)

Our suspension, with $\zeta = 0.5$, peaks at $M_r = 1.15$ (1.2 dB) at $\omega_r = 8\sqrt{0.5} = 5.7$ rad/s.

## Why resonance is dangerous
<!-- bite: b442da39-81ed-49b9-87fe-d62d9110b751 -->

Lightly damped modes show up as sharp peaks, and they're the real danger in mechanical systems: a flexing structure, a stretchy drive belt, a part of the machine that wasn't in the model. A peak that pokes above 0 dB in the loop can destabilise it, even if the design on a rigid model was fine.

That's why engineers put a **notch filter** on a known resonance, a filter that cuts a narrow band of frequencies, and why a controller tuned on a rigid model can go unstable on the real machine.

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

**Put in the values:** magnitude is $|1/(1 + 2j)| = 1/\sqrt{5} = \mathbf{0.447}$ ($\mathbf{-6.99}$ dB) — the delay changed nothing there. The phase is $-\tan^{-1}(2) - \omega T$ in degrees $= -63.43° - 229.18° = \mathbf{-292.62°}$ unwrapped. A wrapped plot would show $+67.38°$ and hide the damage: delay phase must be accumulated, not folded, which is why lesson 43 treats delay as a direct tax on stability margin.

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

- **Steady sine only.** A frequency response describes the settled wiggle; it says nothing about the first swing after a sudden change, which is the time domain's job (lessons 19-22).
- **Linear systems only.** The size-and-phase answer holds for a linear (or linearised) loop; saturation and dead zones change the effective gain with amplitude, so the plot moves.
- **Straight lines are sketches.** The asymptote at a corner is $3$ dB off the true curve, and phase corners are spread over about a decade. Use the sketch to design, the computed curve to check.

## Check your understanding
<!-- bite: 719d4f56-cacb-4079-9ef4-55a91ab202ae -->

Try each one before you open the answer.

1. <!-- q: exact id="5e1b7c03" answer="26" tolerance="0.1" -->
   A system has gain 20 at some frequency. What is that in decibels?

   <details><summary>Answer</summary>

   $20\log_{10}20 = 26.0$ dB.

   </details>

2. <!-- q: mcq id="c8e4a210" -->
   A transfer function has 4 poles and 1 zero. What is the slope of its Bode magnitude at very high frequency?

   - [ ] −20 dB per decade
   - [ ] −40 dB per decade
   - [x] −60 dB per decade
   - [ ] −80 dB per decade

   <details><summary>Answer</summary>

   $-20(n - m) = -20 \times 3 = -60$ dB per decade.

   </details>

3. <!-- q: exact id="0f6d93b8" answer="-45" accept="−45|-45°|−45°" -->
   What is the phase, in degrees, of $1/(1 + s/10)$ at $\omega = 10$ rad/s?

   <details><summary>Answer</summary>

   $-\tan^{-1}(10/10) = -45°$: the corner frequency.

   </details>

4. <!-- q: exact id="a92f4c75" answer="1.7471" sigfigs="3" -->
   A second-order system has $\zeta = 0.3$. What is its resonant peak $M_r$, as a gain (not dB)?

   <details><summary>Answer</summary>

   $\sqrt{0.91} = 0.954$, so $M_r = 1/(2 \times 0.3 \times 0.954) = 1/0.572 = 1.75$, about 4.8 dB.

   </details>

5. <!-- q: open id="d3b06e81" -->
   A pure delay doesn't change the size of any wiggle passing through it. Why is it still harmful in a feedback loop?

   <details><summary>Answer</summary>

   It adds phase lag that grows without limit as frequency rises ($-\omega T$). Lag pushes the loop's phase towards −180°, where feedback turns into positive feedback, so delay eats the stability margin while giving nothing back.

   </details>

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
<!-- bite: f9a0c599-1895-4785-9187-1a056da1ff99 -->

You can turn $s$ into $j\omega$, use decibels, and sketch a Bode plot from its pieces. **Next:** [[control-theory/43-frequency-response-2|43 — Frequency Response 2: Loop Shaping, Bandwidth and Margins]], which uses these plots to design a loop and measure how safe it is.

## Related
<!-- bite: 501371f9-0b54-45bd-89a4-b36a090a46f0 -->

- Previous: [[control-theory/41-root-locus-design-2|41 — Design by Root Locus 2: Lead and Lag, Worked]] — the same loops, now judged by how they treat each frequency.
- [[digital-signal-processing/index|Digital Signal Processing]]: the same plots for filters.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 5d9813bd-b7cb-44e9-8698-4d36fade9d18 -->

**Level:** Intermediate. **Covers:** sine waves through linear systems, decibels, Bode plot building blocks, sketching by hand, and second-order resonance.

**Where it sits:** lesson 42 of 88, part 1 of 3 on frequency response.

**Source:** `[reference]`, assembled from standard control texts. Plots computed by `scripts/diagrams/control_theory.py`.
