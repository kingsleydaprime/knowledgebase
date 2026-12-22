---
id: 3fbc3200-03d6-4175-846e-d43a63087867
---

# Envelope Methods

[[control-theory/108-absolute-stability-1|Lesson 108]] and [[control-theory/109-absolute-stability-2|lesson 109]] asked only whether a loop with a bounded nonlinearity stays stable. But relays and saturations do oscillate, honestly and predictably. How big is the oscillation, and how fast? Envelope balance answers by tracking one slowly-changing quantity — the amplitude envelope — until the loop's gain around it balances.

## Before you start
<!-- bite: 94e6074d-17ba-41be-987c-7318b266669d -->

You should have read [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]], [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]] (magnitude and phase of $L(j\omega)$), and [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]] (what a self-sustained oscillation is).

After this lesson you will be able to:

1. describe a steady oscillation by its amplitude envelope and its frequency;
2. replace a saturation or relay by an amplitude-dependent equivalent gain;
3. solve the envelope balance (loop gain 1 at phase −180°) for a predicted amplitude;
4. read existence and amplitude-stability off the balance curve, and check a prediction against simulation.

## What envelope balance is
<!-- bite: 9d271818-9c84-45e0-95a2-5b8e71c593d2 -->

In words first: pretend the oscillation is a pure sine wave whose size $A$ changes only slowly. The nonlinearity, fed that sine, behaves — for its fundamental component — like a linear gain $N(A)$ that depends on the size. If around the loop the gain is bigger than 1, the envelope grows; smaller than 1, it shrinks. Where the envelope stops is the balance point, and that is the predicted oscillation size.

Formally, with linear part $L(s)$ and nonlinearity replaced by $N(A)$ ([[control-theory/111-nonlinear-design-1|lesson 111]] gives this device its full name, the describing function), a self-sustained oscillation needs

$$N(A)\,|L(j\omega)| = 1 \quad\text{at the frequency where } \angle L(j\omega) = -180^\circ$$

## Seeing a balance curve
<!-- bite: f5315234-f050-427a-8134-74ee5391621c -->

The first equation is the envelope balance (gain); the phase condition picks the frequency. Two plots carry the whole method: the Nyquist locus crossing $-1/N(A)$, and the balance curve $N(A)|L(j\omega_c)|$ against $A$ crossing 1.

![Envelope balance curves against amplitude for K equals 10 crossing 1 at A equals 1.46 and for K equals 6 staying below 1.](images/ct-w34-63-sat-balance.svg)

## Think of it like this
<!-- bite: c56fc0bc-0e09-446e-afc1-b64424df9bcf -->

Pumping a swing: push in time with it and the arc grows; mistime the pushes and it dies. A self-oscillating loop pushes itself. If each circuit of the loop returns slightly more amplitude than it took, the swing grows — until the nonlinearity's gain falls enough (saturation, relay) that the push per swing exactly balances the loss. That settled arc size is the envelope balance point.

**Where the analogy stops working.** A swing's push is timed by you. The loop's "push" is the fundamental of a distorted wave, and if the plant does not filter the distortion away, the sine-wave pretence — and the prediction — degrades, as worked example 4's small mismatch shows.

## Terms used in envelope methods
<!-- bite: 349be629-b1af-46c2-bccf-8e3dab731017 -->

1. **Amplitude envelope**: This is also known as the **slowly varying amplitude**. It is the size $A(t)$ of the near-sinusoidal oscillation, imagined as changing slowly compared with one period. The steady oscillation size is where this envelope stops moving.
2. **Equivalent gain $N(A)$**: This is also known as the **describing function** ([[control-theory/111-nonlinear-design-1|lesson 111]]'s term). For an ideal relay switching at $\pm M$, $N(A) = 4M/(\pi A)$; for a saturation, $N$ falls from its small-signal slope towards 0 as $A$ grows past the limit.
3. **Envelope balance**: This is the condition $N(A)|L(j\omega_c)| = 1$ at the phase-crossover frequency $\omega_c$. Amplitudes with balance gain above 1 grow; below 1, they shrink.
4. **Crossover frequency $\omega_c$**: This is the frequency where $\angle L(j\omega_c) = -180^\circ$. Envelope predictions are made there first, because that is where a self-sustained oscillation can live.

## Worked example 1: a relay loop balances at A = 0.85
<!-- bite: 26392112-b4b9-43ce-9b3b-4473e7e3bf99 -->

**Formula.** Relay: $N(A) = 4M/(\pi A)$. Balance: $N(A)|L(j\omega_c)| = 1$. For $L(s) = K/(s(s+1)(s+2))$, the phase crossover is $\omega_c = \sqrt{2}$ with $|L(j\omega_c)| = K/6$.

**Knowns:** $K = 2$ (so $|L(j\omega_c)| = 1/3$), relay height $M = 2$.

**Want:** the balanced amplitude $A$ and the period $= ?$

## Worked example 1 continued: predicted 0.85, measured 0.88
<!-- bite: 687cf2dd-334a-4479-ad60-91a8111238cf -->

**Put in the values:** $(8/(\pi A))(1/3) = 1$ gives $A = 8/(3\pi) = \mathbf{0.849}$, at $\omega_c = 1.414$ rad/s, period $2\pi/1.414 = \mathbf{4.44}$ s. Simulating the true relay loop (runnable check below) settles to amplitude **0.88** with period **4.55 s** — within about 4%. The gap is the harmonics the balance pretence threw away: the plant filters them well, not perfectly.

![A simulated relay-loop output settling to amplitude 0.88 with period 4.55 seconds, against the envelope prediction of 0.85 and 4.44 seconds.](images/ct-w34-63-relay-wave.svg)

## Worked example 2: saturation balances where N(A) = 0.8
<!-- bite: 78d6c053-dbf4-41c3-a535-8ae7dde9cf01 -->

**Formula.** Saturation with slope $k = 1$ and limit $a = 1$: $N(A) = 1$ for $A \le 1$, and $N(A) = \frac{2}{\pi}\left[\sin^{-1}(1/A) + (1/A)\sqrt{1 - 1/A^2}\right]$ for $A > 1$. Balance needs $N(A) = 1/|L(j\omega_c)|$.

**Knowns:** $L(s) = 10/(s+1)^3$ in the loop with that saturation. Phase crossover at $\omega_c = \sqrt{3}$ (each lag contributes −60°), where $|L(j\omega_c)| = 10/8 = 1.25$.

**Want:** the $N$ value to solve for, then $A = ?$

## Worked example 2 continued: solving the balance curve
<!-- bite: 879d190d-7aff-494a-b8cc-b16d93979a8d -->

**Put in the values:** balance needs $N(A) = 1/1.25 = \mathbf{0.8}$. Reading the saturation curve: $N(1) = 1$, $N(1.5) = 0.781$, so the crossing sits between 1 and 1.5; solving gives $A = \mathbf{1.456} \approx 1.46$. On the Nyquist plot the same fact appears as the locus meeting $-1/N = -1.25$ at $\omega = \sqrt{3}$: amplitude from the nonlinearity's side, frequency from the linear side.

![The Nyquist locus of 10 over (s plus 1) cubed crossing the real axis at -1.25, where -1/N equals -1.25 for the balanced amplitude 1.46.](images/ct-w34-63-nyquist-sat.svg)

## Worked example 3: reading existence off the envelope curve
<!-- bite: 69deeb7c-4f9b-43b7-93f3-09f33fe0c9fd -->

**Formula.** Balance curve $B(A) = N(A)|L(j\omega_c)|$ against $A$. Crossings of $B = 1$ downwards are stable amplitudes (grow below, shrink above); no crossing means no predicted oscillation at this frequency.

**Knowns:** the same saturation ($N$ as above). Two gains: $K = 10$ (so $|L(j\omega_c)| = 1.25$) and $K = 6$ (so $|L(j\omega_c)| = 0.75$).

**Want:** the verdict for each $K = ?$

## Worked example 3 continued: one crossing, one none
<!-- bite: cb098369-2655-4855-a87c-e3713902d0d3 -->

**Put in the values:** for $K = 10$, $B(A)$ starts at $1.25 > 1$, falls through 1 at $A = 1.46$, and keeps falling: a **stable** predicted oscillation at amplitude 1.46 (smaller grows, larger shrinks). For $K = 6$, $B(A)$ starts at $0.75$ and only falls: it never reaches 1, so **no oscillation is predicted** — the loop's gain at the crossover frequency cannot sustain one, whatever the amplitude. Same plant shape, same saturation: existence was decided by where the balance curve sits, before any simulation.

![Envelope balance curves: loop gain at the crossover frequency against amplitude for K equals 10 crossing 1 at A equals 1.46, and for K equals 6 staying below 1 with no crossing.](images/ct-w34-63-sat-balance.svg)

## Worked example 4: checking the saturation prediction by simulation
<!-- bite: 4c198c59-1d2e-4925-81d0-0aec46b6178a -->

**Formula.** Simulate the true loop $\dot{x}$ from $10/(s+1)^3$ with saturation limit 1 in the feedback path, from a small start, and measure the settled peaks and their spacing.

**Knowns:** $K = 10$, saturation limit $a = 1$, start $y = 0.1$. Prediction from worked example 2: amplitude 1.46, period $2\pi/\sqrt{3} = 3.63$ s.

**Want:** measured amplitude and period $= ?$

## Worked example 4 continued: 1.462 against 1.46
<!-- bite: fa5bd92c-c702-4f2e-b921-ce761a2423cf -->

**Put in the values:** the simulation settles to peaks of **1.462** spaced **3.64 s** apart — amplitude within 0.2% and period within 0.3% of the envelope prediction. That is closer than the relay case (worked example 1), because this plant filters harmonics harder. The method's honesty: the balance equations are an approximation with a sine-wave assumption inside, and simulation is how you price the error.

![A simulated saturation-loop output settling to amplitude 1.462 with period 3.64 seconds, against the envelope prediction of 1.46 and 3.63 seconds.](images/ct-w34-63-sat-wave.svg)

## Runnable check: simulate the relay loop
<!-- bite: 36280b96-bcac-4b3c-a430-2d74680704ef -->

Worked example 1 as code (no libraries): save as `relay_loop.py` and run `python3 relay_loop.py` from the folder containing it. The plant is $K/(s(s+1)(s+2))$ with $K = 2$, written as $\dddot{y} + 3\ddot{y} + 2\dot{y} = K u$ with relay output $u = -2\,\mathrm{sign}(y)$ (negative feedback); it measures the settled peaks after $t = 45$ s:

## Runnable check continued: the program
<!-- bite: 303d0293-b6d5-45e7-a07b-c37af0a10bdc -->

```python
# relay_loop.py — run: python3 relay_loop.py
def simulate(h=0.005, t_end=70.0):
    y, v, a = 0.1, 0.0, 0.0
    t = 0.0
    ys, ts = [], []
    def deriv(y, v, a):
        u = -2 if y > 0 else 2
        return v, a, -3 * a - 2 * v + 2 * u
    while t < t_end:
        ts.append(t); ys.append(y)
        k1 = deriv(y, v, a)
        k2 = deriv(y + h/2*k1[0], v + h/2*k1[1], a + h/2*k1[2])
        k3 = deriv(y + h/2*k2[0], v + h/2*k2[1], a + h/2*k2[2])
        k4 = deriv(y + h*k3[0], v + h*k3[1], a + h*k3[2])
        y += h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0])
        v += h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
        a += h/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2])
        t += h
    peaks = [ys[i] for i in range(2, len(ys)-2) if ts[i] > 45 and ys[i] > ys[i-1] and ys[i] >= ys[i+1]]
    ptimes = [ts[i] for i in range(2, len(ys)-2) if ts[i] > 45 and ys[i] > ys[i-1] and ys[i] >= ys[i+1]]
    return max(peaks), ptimes[-1] - ptimes[-2]

amp, per = simulate()
print(f"measured amplitude {amp:.2f}, period {per:.2f} s")
```

## Runnable check continued: what you should see
<!-- bite: 47d61031-df8c-4daf-b245-2291c2a82b2e -->

```text
measured amplitude 0.88, period 4.55 s
```

Against the envelope prediction of 0.85 and 4.44 s from worked example 1: close, not exact — the difference is the price of discarding harmonics, and it is the honest size of the method's error on this loop.

## Common pitfalls
<!-- bite: ca22b7d2-c464-4c3b-b3df-7daefb2bb721 -->

1. **Balancing at the wrong frequency.** The gain condition must be evaluated where the phase is −180°. Balancing at the gain crossover instead mixes the two Nyquist conditions into neither.
2. **Forgetting that $N$ depends on $A$.** Using the small-signal gain ($N = 1$ for saturation) predicts the threshold, not the amplitude; the amplitude lives where the _falling_ $N(A)$ curve meets the balance.
3. **Reading existence backwards.** No crossing of $B(A) = 1$ means no _predicted_ oscillation at that frequency — check other frequencies before declaring the loop oscillation-free.

## Common pitfalls continued: stability of the crossing
<!-- bite: 21f388e3-32ed-4e37-aa56-81bb4011e553 -->

4. **Calling every crossing stable.** Only a downward crossing (grow below, shrink above) is a stable amplitude. An upward crossing is an unstable limit cycle: the envelope runs away from it both ways.
5. **Trusting the sine pretence on a resonant plant.** If $L$ amplifies harmonics instead of filtering them, the waveform is not near-sinusoidal and the balance numbers can be badly off.
6. **Quoting the relay prediction as exact.** Worked example 1 measured 0.88 against 0.85 predicted. Envelope balance is a few-percent instrument on a well-filtered loop, worse elsewhere — simulate to check.

## Limits: an approximation with a sine inside
<!-- bite: acf00017-e850-4163-9482-f1742e69646f -->

- **The sine-wave assumption is the method.** Everything rests on the linear part filtering harmonics so the oscillation is nearly sinusoidal. Plants with insufficient roll-off violate it, and [[control-theory/111-nonlinear-design-1|lesson 111]]'s pitfalls revisit exactly this.
- **Crossings can be unstable cycles.** Envelope balance finds amplitudes whose envelope is momentarily still; only downward crossings attract. Upward crossings exist in the same arithmetic and must be read as repellers.
- **Multiple frequencies.** A locus can cross the −180° axis more than once; each crossing is a candidate oscillation, and the balance curve must be drawn per candidate.
- **Ideal nonlinearities.** Real relays have dead time and hysteresis; real saturations soften. The predicted amplitude inherits those modelling errors on top of the harmonic error.

## Check your understanding
<!-- bite: fc1fda13-3c3b-47a4-ac42-21f870b9963f -->

Try each one before you open the answer.

1. <!-- q: mcq id="7d232432" -->
   In envelope balance, what does $N(A)|L(j\omega_c)| > 1$ at the current amplitude mean?

   - [ ] The oscillation frequency will rise
   - [x] The amplitude envelope grows: each pass around the loop returns more than it took
   - [ ] The loop is absolutely stable
   - [ ] The nonlinearity has saturated

   <details><summary>Answer</summary>

   Gain above 1 at the −180° frequency means the envelope grows until $N(A)$ falls enough to balance at 1.

   </details>

2. <!-- q: exact id="2ea4878d" answer="0.42441" sigfigs="3" -->
   A relay with $M = 1$ drives $L(s) = 2/(s(s+1)(s+2))$, whose crossover gain is $|L(j\sqrt{2})| = 1/3$. Using $(4M/(\pi A))(1/3) = 1$, what amplitude balances?

   <details><summary>Answer</summary>

   $A = 4M/(3\pi) = 4/(3\pi) = \mathbf{0.424}$.

   </details>

3. <!-- q: mcq id="0223c9e4" -->
   A balance curve $B(A)$ crosses 1 _upwards_ at $A = 2$. What kind of limit cycle is predicted there?

   - [ ] Stable
   - [x] Unstable — amplitudes below shrink away, above grow away
   - [ ] Semi-stable from both sides
   - [ ] No cycle: crossings must slope down

   <details><summary>Answer</summary>

   Below the crossing $B < 1$ (envelope shrinks away downwards); above it $B > 1$ (envelope grows away upwards). An upward crossing is a repelling, unstable cycle.

   </details>

4. <!-- q: open id="fbc0c740" -->
   Why must the balance be evaluated at the −180° frequency specifically?

   <details><summary>Answer</summary>

   A self-sustained oscillation needs the returning signal to reinforce the starting one: phase −180° around the loop (with the feedback sign) plus loop gain exactly 1. At other frequencies the returning wave arrives out of step and cannot sustain a steady sine.

   </details>

5. <!-- q: open id="d1a1e62b" -->
   Worked example 3's $K = 6$ loop has no balance crossing. Does that prove it can never oscillate in any way?

   <details><summary>Answer</summary>

   No. It proves no _near-sinusoidal_ oscillation at the −180° crossover is predicted: the gain there never reaches 1. Other frequencies, non-sinusoidal motions, or a different operating regime are outside the method's claim.

   </details>

## Check your understanding: worked problems
<!-- bite: dbc3af33-2526-4fea-a1a3-c73ca448350d -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="1f5ca538" answer="0.315" sigfigs="2" -->
   For a saturation with slope 1 and limit 1, what is $N(4)$ from $N(A) = \frac{2}{\pi}[\sin^{-1}(1/A) + (1/A)\sqrt{1-1/A^2}]$?

   <details><summary>Answer</summary>

   $N(4) = (2/\pi)[\sin^{-1}(0.25) + 0.25\sqrt{1 - 0.0625}] = (2/\pi)(0.2527 + 0.2421) = \mathbf{0.315}$.

   </details>

2. <!-- q: exact id="4025e015" answer="0.8" -->
   For $L(s) = 10/(s+1)^3$ at its crossover $\omega = \sqrt{3}$, $|L(j\omega)| = 10/8 = 1.25$. What value of $N(A)$ balances the envelope, $N(A) \times 1.25 = 1$?

   <details><summary>Answer</summary>

   $N(A) = 1/1.25 = \mathbf{0.80}$. On the Nyquist plot the same balance is the crossing at $-1/N = -1.25$.

   </details>

3. <!-- q: mcq id="0649c4bb" -->
   A $K = 6$ saturation loop (worked example 3) is simulated from a large start. The envelope method predicts:

   - [ ] A stable oscillation at $A = 1.46$
   - [x] No sustained oscillation at the crossover: $B(A) \le 0.75 < 1$ for all $A$
   - [ ] Growth without bound
   - [ ] An unstable cycle at $A = 0.75$

   <details><summary>Answer</summary>

   With $|L(j\omega_c)| = 0.75$ and $N(A) \le 1$, the balance gain never reaches 1, so no crossover-frequency oscillation is predicted.

   </details>

4. <!-- q: sketch id="b9378d49" -->
   Sketch the envelope balance curves $B(A) = N(A)|L(j\omega_c)|$ for the saturation loop with $|L(j\omega_c)| = 1.25$ and with $0.75$. Mark the balance line and any crossing.

   <details><summary>Answer</summary>

   ![Answer sketch: balance curves against amplitude, the K equals 10 curve crossing 1 at A equals 1.46 and the K equals 6 curve staying below 1.](images/ct-w34-63-sat-balance.svg)

   What to check:
   - Both curves start at their $|L(j\omega_c)|$ values ($1.25$ and $0.75$) at $A = 1$ and fall as $N(A)$ falls.
   - Only the upper curve crosses the balance line $B = 1$, at $A \approx 1.46$, sloping down: a stable predicted amplitude.
   - The lower curve never reaches 1: no predicted oscillation.

   </details>

## Before moving on
<!-- bite: 39a67599-4af4-4b0d-bf51-f013e001c77b -->

You can balance an amplitude envelope, read existence and stability off its curve, and price the prediction against simulation. **Next:** [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]], which turns this balance into a design tool — predicting oscillations in loops you are about to build, and scheduling gains where the nonlinearity is smooth.

## Related
<!-- bite: c2136f7a-3bdd-47fd-8fe6-a5da800d1e75 -->

- Previous: [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]] — its "not certified" verdicts are exactly where prediction by envelope balance takes over.
- [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]]: the same equivalent gain, used for design and auto-tuning.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: bc7f3daa-06b7-4473-a3ba-89a7d26e351b -->

**Level:** Advanced. **Covers:** envelope balance for near-sinusoidal oscillations, equivalent gains for relay and saturation, solving the balance for a predicted amplitude and frequency, reading existence and amplitude stability off the balance curve, and checking predictions against simulation — four formula-first worked examples, each pictured, and a runnable relay simulation checked against them.

**Where it sits:** lesson 110 of 122, the bridge from absolute stability (108–109) into nonlinear design (111–114).

Planned from the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave34.py`; the runnable check was extracted and run with the output shown.
