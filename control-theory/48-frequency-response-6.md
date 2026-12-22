---
id: b78bf9f7-625e-47e1-84b7-92ebb9901ed9
---

# Frequency Response 6: Reading Bode Plots and Gain Adjustment, Worked

**Reading a Bode plot backwards means working from its slopes and corners to the transfer function; gain adjustment is setting the gain to give a chosen margin.**

## Before you start
<!-- bite: e58ec514-c493-4c0c-b638-66d6ba2553b1 -->

You should have read [[control-theory/47-frequency-response-5|47 — Frequency Response 5: Reading Bode Plots and Design by Gain Adjustment]], which covered reading a Bode plot backwards, setting margins by choosing the gain, and closed-loop bandwidth. This lesson carries straight on from it.

## What reading a Bode plot backwards is
<!-- bite: 3536c818-b8b7-409c-a6fb-06a34ed14ad6 -->

Frequency Response 5 read Bode plots backwards and set the margin with the gain. Can you do both on fresh plots, from slope to transfer function to gain?

## Worked example 1: reading a type 2 system
<!-- bite: 02b32a25-5753-4247-abef-0164773e5806 -->

**Formula.** Type 2: initial slope $-40$ dB per decade; extend it to $\omega = 1$ rad/s to read $20\log_{10} K_a$ dB, or find where it crosses $0$ dB, at $\omega = \sqrt{K_a}$.

**Knowns:** a measured magnitude plot whose low-frequency part falls at $-40$ dB per decade. The extension crosses $0$ dB at $\omega = 2$ rad/s.

**Want:** the type, $K_a$, the level at $\omega = 1$ rad/s, and the steady error to a unit parabola $= ?$

## Worked example 1 continued: reading a type 2 system
<!-- bite: 9ca0b0f0-6cfd-4270-b250-f2b9719aefc2 -->

**Put in the values:** the slope says **type $2$** at once. The $0$ dB crossing gives $K_a = 2^2 = \mathbf{4}$, and at $\omega = 1$ the extension sits at $20\log_{10} 4 = \mathbf{12.04}$ dB, agreeing. The steady error to a unit parabola is $1/K_a = \mathbf{0.25}$. The slip to avoid is reading the crossing as $K_a$ itself: for type $2$ the crossing is the square root, so it must be squared.

![Type 2 read-off: the -40 dB per decade extension crosses 0 dB at w = 2 rad/s, giving Ka = 4, and sits at 12.0 dB at w = 1 rad/s.](images/ct-w31-28-we1-type.svg)

## Worked example 2: recovering a transfer function from slopes
<!-- bite: 50264b45-3f19-4140-9851-49af6d74c493 -->

**Formula.** Each slope change marks a corner: a fall of $20$ dB per decade is a pole $1/(1 + s/\omega_1)$, a rise of $20$ is a zero $(1 + s/\omega_1)$, and the flat start gives the gain.

**Knowns:** an asymptotic magnitude plot that is flat at $20$ dB up to $3$ rad/s, falls at $-20$ dB per decade after $3$, at $-40$ after $30$, and rises back to $-20$ after $100$ rad/s.

**Want:** the transfer function $= ?$

## Worked example 2 continued: recovering a transfer function from slopes
<!-- bite: bd751949-614d-47a5-b390-4e0b9dfa1c03 -->

**Put in the values:** flat at $20$ dB means a gain of $10$ before any corners. The fall at $3$ rad/s is a pole factor $1/(1 + s/3)$; the further fall at $30$ is $1/(1 + s/30)$; the rise at $100$ is a zero $(1 + s/100)$. So $G(s) = \mathbf{10(1 + s/100)/((1 + s/3)(1 + s/30))}$, with final slope $-20$ dB per decade ($n - m = 2$), matching the plot. A measured plot read this way is often how a real plant's model is first written down.

![Recovered Bode plot: flat at 20 dB, falling after corners at 3 and 30 rad/s and rising after the zero at 100 rad/s, the asymptote sketch of 10(1+s/100) over (1+s/3)(1+s/30).](images/ct-w31-28-we2-recover.svg)

## Worked example 3: choosing the gain for a gain margin
<!-- bite: 5ecf80f2-e939-4073-b37a-82bd8947bac4 -->

**Formula.** With $K = 1$ fixed, find the frequency where the phase is $-180°$ and read $|L|$ there; then choose $K$ so $|L|$ there becomes $1/GM_{\text{target}}$.

**Knowns:** our loop $L = K/(s(s+1)(s+2))$. The phase is $-180°$ at $\omega = \sqrt{2} = 1.414$ rad/s, where with $K = 1$ the magnitude is $1/6$ ($-15.56$ dB). Target: $GM = 12$ dB.

**Want:** the gain $K$ $= ?$

## Worked example 3 continued: choosing the gain for a gain margin
<!-- bite: cfc960d8-6954-4011-be4c-b6aa477d55b4 -->

**Put in the values:** $12$ dB is a factor of $10^{12/20} = 3.98$, so the magnitude at $1.414$ rad/s must be $1/3.98 = 0.251$ ($-12$ dB). With $K = 1$ it is $0.167$, so $K = 0.251/0.167 = \mathbf{1.51}$. Raising the gain from $1$ to $1.51$ slides the whole magnitude plot up by $3.56$ dB — exactly the difference between $-15.56$ and $-12$ dB — and leaves the phase, and therefore the $1.414$ rad/s crossing, untouched. Note $K_u = 6$, so $GM$ at this gain is $6/1.51 = 3.98$, as designed.

![Choosing K for a 12 dB gain margin on K/(s(s+1)(s+2)): with K = 1.51 the magnitude at 1.414 rad/s, where the phase is -180 degrees, is -12 dB, marked on the magnitude panel.](images/ct-w31-28-we3-gain.svg)

## Worked example 4: closed-loop peak and bandwidth from zeta and omega n
<!-- bite: c234ea4d-b724-4cc4-a248-fbf8f7304af7 -->

**Formula.** $M_p = 1/(2\zeta\sqrt{1 - \zeta^2})$ at $\omega_p = \omega_n\sqrt{1 - 2\zeta^2}$, and bandwidth $\omega_{BW} = \omega_n\sqrt{(1 - 2\zeta^2) + \sqrt{4\zeta^4 - 4\zeta^2 + 2}}$.

**Knowns:** a second-order closed loop with $\zeta = 0.6$ and $\omega_n = 5$ rad/s.

**Want:** $M_p$, its frequency, the bandwidth, and the step overshoot for comparison $= ?$

## Worked example 4 continued: closed-loop peak and bandwidth from zeta and omega n
<!-- bite: 25bb21a1-d19b-4f0e-8424-823628878341 -->

**Put in the values:** $M_p = 1/(1.2 \times 0.8) = \mathbf{1.042}$ ($0.35$ dB) at $\omega_p = 5\sqrt{0.28} = \mathbf{2.65}$ rad/s, and $\omega_{BW} = 5\sqrt{0.28 + \sqrt{1.08}} = \mathbf{5.74}$ rad/s. The step overshoot for $\zeta = 0.6$ is $9.5\%$. So a modest $4\%$ frequency-domain peak sits next to a $9.5\%$ time-domain overshoot: they are cousins, both set by $\zeta$, not the same number wearing two hats.

![Closed-loop magnitude for zeta = 0.6 and omega n = 5 rad/s: peak 1.042 at 2.65 rad/s and bandwidth 5.74 rad/s where the curve falls 3 dB below its low-frequency value.](images/ct-w31-28-we4-closedloop.svg)

## Runnable check: read-off and peak in numbers
<!-- bite: 7d562678-9f6c-4ce9-bef5-97e1758f0cb9 -->

Worked examples 1 and 4 as a script. Save as `read_bode.py` and run `python3 read_bode.py` — only `math`:

```python
import math
Ka = 2 ** 2
print(f"type 2 crossing 0 dB at w=2: Ka = {Ka}, level at w=1 is {20 * math.log10(Ka):.2f} dB")
z, wn = 0.6, 5.0
Mp = 1 / (2 * z * math.sqrt(1 - z * z))
wp = wn * math.sqrt(1 - 2 * z * z)
bw = wn * math.sqrt((1 - 2 * z * z) + math.sqrt(4 * z ** 4 - 4 * z * z + 2))
print(f"closed loop: Mp = {Mp:.3f} at wp = {wp:.2f} rad/s, bandwidth = {bw:.2f} rad/s")
```

You should see:

```text
type 2 crossing 0 dB at w=2: Ka = 4, level at w=1 is 12.04 dB
closed loop: Mp = 1.042 at wp = 2.65 rad/s, bandwidth = 5.74 rad/s
```

Squaring the crossing frequency is the whole type-2 read-off; everything else is substitution.

## Common pitfalls
<!-- bite: 52d35917-daad-49fa-88ec-f598e0b5b9f4 -->

1. **Reading $K_v$ at the wrong place.** Use the *extension* of the initial $-20$ slope at $\omega = 1$, or where it crosses 0 dB.
2. **Changing the phase plot when adjusting gain.** Gain shifts magnitude only.
3. **Mixing open- and closed-loop peaks.** $M_p$ here is the closed loop's.
4. **Taking the bandwidth from the open-loop plot.** It's the closed loop's −3 dB point (roughly the open-loop crossover).
5. **Reading $K_a$ off the crossing without squaring.** For type $2$ the $0$ dB crossing is $\sqrt{K_a}$ (worked example 1: crossing at $2$ means $K_a = 4$, not $2$).
6. **Expecting gain adjustment to move the phase crossing.** Gain slides magnitude only; the $-180°$ frequency in worked example 3 stays at $1.414$ rad/s whatever $K$ is chosen.

## Limits: reading backwards
<!-- bite: f88c3540-1217-4222-8c9a-bf68040fc728 -->

- **Asymptotes are a sketch.** Corners from a measured plot are approximate, and a smooth true curve can hide a close pole pair or a delay that the straight lines miss.
- **Phase is not recoverable from magnitude alone in general.** Worked example 2's recovery assumes minimum-phase factors; a right-half-plane zero has the same magnitude corners but the opposite phase.
- **Gain adjustment moves one margin at a time.** Setting the gain for a phase margin also sets the gain margin and the crossover; there is only one knob, so the other numbers are consequences, not choices.

## Check your understanding: worked problems
<!-- bite: fcfb5ccb-6664-47a8-ba52-224f16ea56f7 -->

Work each one on paper first, then check.

1. <!-- q: exact id="043ad633-11bc-4dc3-80e8-8ee23d14040d" answer="0.799" sigfigs="3" -->
   A type-0 Bode plot is flat at $-12$ dB at low frequency. What is $K_p$, and what is the steady error to a unit step?

   <details><summary>Answer</summary>

   $K_p = 10^{-12/20} = 0.251$, so $e_{ss} = 1/(1 + K_p) = \mathbf{0.799}$.

   </details>

2. <!-- q: exact id="e5d94bd7-47d1-489b-a349-4de67035e107" answer="0.777" sigfigs="3" -->
   For $K/(s(s+1)(s+2))$, a $60°$ phase margin needs the phase to be $-120°$ at crossover, which happens at $\omega = 0.360$ rad/s. There, with $K = 1$, $|L| = 1.286$. What gain gives exactly $60°$ of phase margin?

   <details><summary>Answer</summary>

   That point must become the $0$ dB crossover, so $K = 1/1.286 = \mathbf{0.777}$.

   </details>

3. <!-- q: exact id="7d0091b0-3848-4dfb-ab88-98a6e978265d" answer="2" sigfigs="2" -->
   A type-1 plot's initial $-20$ dB per decade line crosses $0$ dB at $0.5$ rad/s. What is the steady error to a unit ramp?

   <details><summary>Answer</summary>

   The crossing frequency is $K_v$, so $K_v = 0.5$ and $e_{ss} = 1/K_v = \mathbf{2.0}$.

   </details>

4. <!-- q: exact id="78a22235-6878-484d-9645-26e2806cd860" answer="1.364" sigfigs="3" -->
   A closed loop has $\zeta = 0.4$. What is its peak magnitude $M_p$?

   <details><summary>Answer</summary>

   $M_p = 1/(2 \times 0.4 \times \sqrt{0.84}) = \mathbf{1.364}$.

   </details>

## Before moving on
<!-- bite: 6240b0c8-f744-4a75-a062-036f3793881e -->

You can read a Bode plot backwards, design by gain adjustment, and link closed-loop peak and bandwidth to the step response. **Next:** [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]], which drops the assumptions Bode margins quietly make.

## Related
<!-- bite: 0f18fd1b-172d-4225-b9ed-d2c34d127da3 -->

- Previous: [[control-theory/47-frequency-response-5|47 — Frequency Response 5: Reading Bode Plots and Design by Gain Adjustment]] — reading a Bode plot backwards, setting margins by choosing the gain, and closed-loop bandwidth.
- [[control-theory/43-frequency-response-1|43 — Frequency Response 1: Bode Plots]]: drawing Bode plots.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: c9682114-ca08-4d69-9127-11b42748f2d9 -->

**Level:** Intermediate. **Covers:** A type 2 plot read, a transfer function recovered from slopes, a gain chosen for a margin, and closed-loop peak and bandwidth.

**Where it sits:** lesson 48 of 122, part 6 of 6 on frequency response.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 12 (sections 6 and 7, examples 2 to 7). Numbers checked in `scripts/diagrams/control_theory.py`.
