---
id: 36d16115-f222-49c9-b6be-97ccbe8853f2
---

# Frequency Response 3: Reading Bode Plots and Design by Gain Adjustment

Lesson 43 read margins off a loop someone else designed. Given only a measured Bode plot, what was the system — and can the gain alone set the margins you want?

## Before you start
<!-- bite: 7f9c97fa-d47c-4a2a-b7ea-b54373e0bc82 -->

You should have read [[control-theory/43-frequency-response-2|43 — Frequency Response 2: Loop Shaping, Bandwidth and Margins]], and know the error constants ([[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]]).

After this lesson you will be able to:

1. read the system type and error constant off a Bode magnitude plot;
2. recover a transfer function from its asymptotic Bode plot;
3. choose the gain that gives a required phase margin, gain margin or crossover frequency;
4. compute the closed-loop peak $M_p$, its frequency and the bandwidth from $\zeta$ and $\omega_n$.

## What reading a Bode plot backwards is
<!-- bite: 9442b8dd-d436-4dd6-b060-1756c63d866f -->

Lessons 42 and 43 went from a transfer function to its Bode plot and margins. You can also go the other way: given a *measured* Bode plot, what's the system? And it uses the simplest design tool there is, the gain, to set the margins. Finally it looks at the *closed* loop's frequency response, which connects back to overshoot.

## Think of it like this
<!-- bite: da751023-beb4-438a-ba83-7f6809a6f8b1 -->

A tailor can measure you and cut a suit (the transfer function to the Bode plot). A good tailor can also look at a suit and tell your measurements (the plot back to the transfer function). And sometimes the only alteration needed is lengthening the whole suit evenly: that's adjusting the gain, which slides the magnitude plot up or down without changing its shape.

**Where the analogy stops working.** Lengthening a suit doesn't change how it hangs. Changing the gain does change the margins, because it moves where the magnitude crosses 0 dB, and the phase there is different.

## Terms used in reading Bode plots
<!-- bite: df4dd9b6-4bc3-49fe-a9b0-fdd2ba550db7 -->

1. **System type**: This is the number of integrators in the loop, $0$, $1$ or $2$. It sets the low-frequency slope: flat, $-20$ decibels per decade, or $-40$.
2. **Error constant**: This is the number $K_p$, $K_v$ or $K_a$ that sets the steady error to a step, ramp or parabola. On a Bode plot it is read from the low-frequency extension at $\omega = 1$ rad/s.
3. **Asymptote**: This is the straight-line sketch of the magnitude plot. Its slope changes mark the corners, one per pole or zero.
4. **Gain adjustment**: This is designing by changing only the scalar gain $K$, which slides the magnitude plot up or down and leaves the phase alone.
5. **Closed-loop peak $M_p$**: This is the largest value of $|T(j\omega)|$. For a second-order closed loop it is set by $\zeta$ alone.
6. **Closed-loop bandwidth**: This is the frequency where $|T|$ has fallen $3$ decibels below its low-frequency value. It is roughly the open-loop crossover frequency.

## The type from the low-frequency slope
<!-- bite: 704fccd3-b3a9-449a-b6f3-90fef0254e3e -->

At low frequency only the gain and the integrators matter, so the first slope gives the type and the error constant:

1. **Type 0**: flat at $20\log K_p$ dB.
2. **Type 1**: $-20$ dB per decade. Extended, it passes through $20\log K_v$ dB at $\omega = 1$, and crosses 0 dB at $\omega = K_v$.
3. **Type 2**: $-40$ dB per decade. Extended, it passes through $20\log K_a$ dB at $\omega = 1$, and crosses 0 dB at $\omega = \sqrt{K_a}$.

An example: the plot starts at $-40$ dB per decade (type 2), and its extension crosses 0 dB at 3 rad/s. So $K_a = 3^2 = 9$, matching the 19.1 dB it shows at $\omega = 1$ ($20\log 9 = 19.1$). Their example 3 is flat at 25 dB: type 0, $K_p = 10^{25/20} = 17.8$.

## The transfer function from the slopes
<!-- bite: 2a23df7a-1ff9-4556-a881-5140d22a805e -->

Every asymptotic slope change marks a corner:

1. Slope **falls** by 20 dB per decade at $\omega_1$: a real pole at $\omega_1$, a factor $1/(1 + s/\omega_1)$.
2. Falls by 40: a pair of poles (or a quadratic) there.
3. **Rises** by 20 at $\omega_1$: a real zero, a factor $(1 + s/\omega_1)$. Rises by 40: a quadratic zero.

So a measured plot that starts at $-20$, turns to $-40$ at 1 rad/s and to $-60$ at 2 rad/s, with the initial slope crossing 0 dB at 0.5, is $\dfrac{0.5}{s(1 + s)(1 + s/2)} = \dfrac{1}{s(s+1)(s+2)}$: our running loop. With $K_v = 0.5$.

## Design by gain adjustment
<!-- bite: 4a0ed00d-528e-4881-aaaf-5c315be54f46 -->

Changing the gain $K$ slides the whole magnitude plot up or down by $20\log K$ dB and leaves the phase alone. So:

1. Draw the Bode plot with $K = 1$.
2. For a **phase margin** target: find the frequency where the phase is $-180° + \text{PM}$. That must become the crossover, so choose $K$ to make the magnitude 0 dB there.
3. For a **gain margin** target: find where the phase is $-180°$, and choose $K$ so the magnitude there is $-\text{GM}$ dB.
4. For a **crossover** target: make the magnitude 0 dB at that frequency.

## Gain adjustment worked
<!-- bite: bbd07b78-0411-4b9b-b0db-747437b908a6 -->

Our loop $K/(s(s+1)(s+2))$: what $K$ gives a phase margin of 45°? Predict: more or less than 1?

1. The phase must be $-135°$ at the new crossover: $-90° - \tan^{-1}\omega - \tan^{-1}(\omega/2) = -135°$ at $\omega = 0.562$ rad/s.
2. There $|L|$ with $K = 1$ is $1/(0.562 \times \sqrt{1.316} \times \sqrt{4.316}) = 0.747$, so $K = 1/0.747 = 1.34$.
3. The gain margin is then $6/1.34 = 4.48$, or 13.0 dB.

For 60° the crossover moves down to 0.36 rad/s and $K = 0.78$. More margin, less gain, slower loop: the trade from lesson 43, now with numbers.

## Seeing the gain set the margin
<!-- bite: 59f3192a-ee4c-4a4d-8c8b-a5668ac77469 -->

![Choosing K for a 45 degree phase margin. Bottom: the phase is -135 degrees at 0.562 rad/s, and gain never changes it. Top: with K = 1 the size there is 0.747, -2.5 dB; K = 1.34 lifts the whole curve so it crosses 0 dB at 0.562. Gain margin then 6/1.34 = 4.48, 13.0 dB.](images/sweep-gain-for-pm.svg)

Step 1 is on the bottom plot: follow the phase to $-135°$, which happens at 0.562 rad/s (orange line). Step 2 is on the top plot: with $K = 1$ (grey, dashed) the size there is 0.747, a little under 0 dB. Multiplying by $K = 1.34$ slides the whole size curve up (blue) until it crosses 0 dB exactly at 0.562. The phase plot doesn't move at all, which is why the trick works.

## The closed-loop frequency response
<!-- bite: 5246b94e-ce03-46ee-ac3f-c73a538f425e -->

The closed loop $T(j\omega)$ has its own magnitude plot. For a second-order closed loop it has a peak (for $\zeta < 0.707$):

$$M_p = \frac{1}{2\zeta\sqrt{1 - \zeta^2}} \quad\text{at}\quad \omega_p = \omega_n\sqrt{1 - 2\zeta^2}$$

and its **bandwidth**, where it has fallen 3 dB below its zero-frequency value, is

$$\omega_{BW} = \omega_n\sqrt{(1 - 2\zeta^2) + \sqrt{4\zeta^4 - 4\zeta^2 + 2}}$$

These link straight back to the step response: $\zeta$ sets both overshoot and $M_p$, and $\omega_n$ scales both speed and bandwidth.

## Seeing the closed-loop peak
<!-- bite: 0b67119c-db53-4267-928a-14e313011cfc -->

![The closed-loop size for zeta = 0.456 and omega_n = 4.39 rad/s, 20 percent overshoot and 2 s settling. It rises to M_p = 1.23 at 3.35 rad/s, then falls through 0.707 at the bandwidth, 5.79 rad/s.](images/sweep-closed-loop-peak.svg)

The closed loop from the worked example below, $\zeta = 0.456$ and $\omega_n = 4.39$ rad/s. Slow inputs come through at size 1. Near 3.35 rad/s they are boosted to 1.23, the peak $M_p$, the frequency-domain twin of the 20% overshoot. Past the peak it falls away, through 0.707 at 5.79 rad/s: the bandwidth.

## Worked: bandwidth from a step specification
<!-- bite: 3a30a173-4794-46da-8531-1b33c95b563f -->

Another example: what closed-loop bandwidth gives 20% overshoot and a 2 s settling time?

1. 20% overshoot: $\zeta = 0.456$.
2. Settling: $4/(\zeta\omega_n) = 2$, so $\omega_n = 4.39$ rad/s.
3. Bandwidth: $\omega_{BW} = 4.39\sqrt{(1 - 0.416) + \sqrt{0.173 - 0.832 + 2}} = 5.79$ rad/s.

The same system peaks at $M_p = 1.23$ (1.8 dB) at $\omega_p = 3.35$ rad/s.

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

## Check your understanding
<!-- bite: f3f7d14e-e3a8-4717-ba82-d40840e0d71e -->

Try each one before you open the answer.

1. <!-- q: exact id="4f9c2e17" answer="25" -->
   A Bode plot starts at $-40$ dB per decade, and its extension crosses 0 dB at 5 rad/s. What is $K_a$?

   <details><summary>Answer</summary>

   Type 2, so $K_a = 5^2 = 25$.

   </details>

2. <!-- q: exact id="a2d61b08" answer="0.25" accept="1/4" -->
   A type-1 Bode plot's initial $-20$ dB per decade line, extended, crosses 0 dB at 4 rad/s. What is the steady-state error to a unit ramp?

   <details><summary>Answer</summary>

   The crossing frequency equals $K_v$, so $K_v = 4$ and $e_{ss} = 1/K_v = 0.25$.

   </details>

3. <!-- q: mcq id="7c5e0d93" -->
   An asymptotic magnitude plot changes from $-20$ to $-60$ dB per decade at 10 rad/s. What does that mean?

   - [ ] A zero at 10 rad/s
   - [ ] One pole at 10 rad/s
   - [x] Two poles (or a quadratic pole pair) at 10 rad/s
   - [ ] An integrator

   <details><summary>Answer</summary>

   A fall of 40 dB per decade means two poles at that corner.

   </details>

4. <!-- q: exact id="e6b3f520" answer="-20" accept="−20" -->
   At the frequency where a loop's phase is $-180° + 45°$, its magnitude with $K = 1$ is $+20$ dB. By how many dB must the gain change to give a 45° phase margin?

   <details><summary>Answer</summary>

   That point must become the 0 dB crossover, so lower the magnitude by 20 dB: $20\log K = -20$, $K = 0.1$.

   </details>

5. <!-- q: exact id="19a8c7d4" answer="1.1547" sigfigs="3" -->
   A closed loop has $\zeta = 0.5$. What is its peak magnitude $M_p$ (not dB)?

   <details><summary>Answer</summary>

   $1/(2 \times 0.5 \times \sqrt{0.75}) = 1.155$.

   </details>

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
<!-- bite: e47384d9-cd65-4002-a565-1eec4ad3c7ba -->

You can read a Bode plot backwards, design by gain adjustment, and link closed-loop peak and bandwidth to the step response. **Next:** [[control-theory/45-nyquist-1|45 — Nyquist 1: The Nyquist Criterion]], which drops the assumptions Bode margins quietly make.

## Related
<!-- bite: ca34c01c-7fb9-4b22-833a-096fd7ef0994 -->

- Previous: [[control-theory/43-frequency-response-2|43 — Frequency Response 2: Loop Shaping, Bandwidth and Margins]] — the margins this lesson sets by gain alone.
- [[control-theory/42-frequency-response-1|42 — Frequency Response 1: Bode Plots]]: drawing Bode plots.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 72cd7a1d-1e02-4243-b5f3-66d93fbc7d9c -->

**Level:** Intermediate. **Covers:** type and error constants from the low-frequency slope, transfer functions from asymptotic plots, design by gain adjustment, and the closed-loop peak and bandwidth.

**Where it sits:** lesson 44 of 88, part 3 of 3 on frequency response.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 12 (sections 6 and 7, examples 2 to 7). Numbers checked in `scripts/diagrams/control_theory.py`.
