---
id: 42538166-f9ab-4340-abeb-3cd45b49ceac
---

# Digital Control 1: Sampling and the z-Transform

Lessons 77 and 79 designed controllers as if they run continuously — what changes when a computer only updates every sample?

## Before you start
<!-- bite: 8b200c49-fe8d-4cd2-b26e-e12b1d90d190 -->

You should have read [[control-theory/44-frequency-response-3|44 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]] (phase margin) and [[control-theory/56-state-space-2|56 — State Space 2: Solution, Eigenvalues and Conversions]] (discretising a state model).

After this lesson you will be able to:

1. name the three things sampling does to a loop, and estimate the phase lost to the hold;
2. work out what frequency an aliased signal appears at, and say where the anti-aliasing filter goes;
3. choose a sample rate for a given closed-loop bandwidth;
4. map poles between the s-plane and the z-plane, and test discrete stability.

## What digital control is
<!-- bite: afb2ce44-1f30-41ed-8aee-29ed5face1cb -->

Almost every controller today, from a washing machine to a drone, is a program. It reads the sensor through an **ADC** (analogue-to-digital converter), computes, and writes the actuator through a **DAC** (digital-to-analogue converter) or a PWM output, which **holds** the value until the next update. That's a **zero-order hold** (ZOH): a staircase, not a smooth curve.

![A digital control loop: the continuous measurement is sampled by an ADC, the controller computes, and a zero-order hold turns each number into a constant level until the next sample, giving a staircase output to the plant.](images/ct-digital-loop.svg)

Sampling does three things to the loop. The next three sections take them one at a time.

## Think of it like this
<!-- bite: cd796e58-7b97-4623-badb-b03eaf66e6a6 -->

Imagine driving with your eyes shut, opening them for a blink once a second, then holding the steering wheel still until the next blink. At slow speeds you'd manage. At high speed, a second's blindness is long enough to drift off the road. Sampling is that blinking, and the sample rate is how often you blink.

**Where the analogy stops working.** You'd at least notice something odd happening between blinks. A sampler can't: a vibration at just the wrong speed can look like a slow drift that isn't there, and the controller fights a ghost.

## Terms used in digital control
<!-- bite: f9b90c8d-3608-4d89-8cf1-03c3b07765ed -->

1. **Zero-order hold (ZOH)**: This is also known simply as **the hold**. It is the staircase output of a digital-to-analogue converter (DAC): each computed value held constant until the next sample.
2. **Sample period $T$**: This is the time between updates, the reciprocal of the sample rate $f_s = 1/T$. Everything in this lesson is priced in $T$.
3. **Nyquist frequency**: This is half the sample rate, $f_s/2$. Signals above it fold back and masquerade as slower ones — aliasing.
4. **Aliasing**: This is the illusion where a vibration above the Nyquist frequency produces exactly the samples of a slow signal, so no digital filter can tell them apart afterwards.
5. **Quantisation**: This is the staircase of finite resolution: an analogue-to-digital converter (ADC) with $n$ bits over a range $V$ resolves steps of $V/2^n$, and the derivative term amplifies the steps.

## Effect 1: the hold adds delay
<!-- bite: b8cd15e3-89ae-4c47-925a-fa15f2a36134 -->

The output is held for a whole sample period $T$, so on average it's half a sample late:

$$\text{effective delay} \approx \frac{T}{2} \quad\Longrightarrow\quad \text{phase lag} \approx \frac{\omega T}{2} \text{ rad}$$

This eats phase margin, exactly like lesson 44's sensor delay, and it's the single most common reason a controller that simulated beautifully oscillates on hardware.

Take lesson 44's loop, crossing over at $\omega_c = 0.446$ rad/s with 53.4° of margin. Sampled every $T = 0.5$ s, the hold costs $0.446 \times 0.25 = 0.11$ rad, which is 6.4°: margin down to 47°. Sampled every 2 s, it costs 25.6°, leaving 28°: a wobbly loop.

## Effect 2: aliasing
<!-- bite: 8841206a-e5e0-409a-bfd5-0094b8ebdbe4 -->

A sampler can't tell a fast signal from a slow one that passes through the same sample points. Any frequency above half the sample rate (the **Nyquist frequency**, $f_s/2$) **folds back** and appears at a lower one. Sample at $f_s = 1000$ Hz, and a 990 Hz vibration lands at $1000 - 990 = 10$ Hz: a slow wobble your controller will earnestly try to fight.

![A 990 hertz sine wave sampled 1000 times a second: the samples, joined up, trace a smooth 10 hertz wave that isn't really there.](images/ct-aliasing.svg)

Remember this one: **anti-aliasing is an analogue job.** Once a signal has aliased, it looks exactly like a real one, and no digital filter can separate them. You need a low-pass filter **before** the ADC. It's the commonest omission in a first digital controller.

## Effect 3: quantisation
<!-- bite: 207276d3-c01f-48f8-b019-eb422536405e -->

Finite resolution puts a floor on precision. A 10-bit ADC over 10 V resolves about 10 mV, and the DAC has its own steps. **The derivative term amplifies quantisation noise directly**: the derivative of a staircase is a row of spikes. That's a big reason the D term behaves worse on hardware than in simulation.

## Choosing the sample rate
<!-- bite: c481fb65-91c0-44b6-bbef-46607f7eb082 -->

Shannon's theorem says $f_s > 2f_{max}$, but that's the floor for *rebuilding* a signal, and far too slow for *controlling* one. The practical rule:

$$f_s \approx 20 \text{ to } 40 \times f_b \qquad \text{(}f_b\text{ is the closed-loop bandwidth)}$$

or, the same thing, **10 to 20 samples per rise time**. Our PID car (lesson 34) rises from 10% to 90% in about 7 s and runs at 10 Hz: about 70 samples per rise time, comfortably fast.

| Application | Typical rate |
| --- | --- |
| Temperature and process | once per second to once a minute |
| Motor speed | 1 kHz |
| Motor current | 10 to 20 kHz |
| Drone attitude | 500 Hz to 1 kHz |
| Hard-disk head | 20 to 50 kHz |

## Seeing the sample rate matter
<!-- bite: fdcc45ce-3d50-42c9-89fc-f17d8bf1d4a8 -->

![The plant 1/(s + 1) with a proportional gain of 4, continuous closed-loop rise time 0.44 s. Sampled every 0.044 s, 10 samples per rise, the steps follow the smooth curve. Every 0.2 s, about 2 per rise, coarse but working. Every 0.5 s, under 1 per rise, the discrete pole is at -0.97 and the loop rings close to instability.](images/sweep-sample-rate.svg)

One loop, three sample rates: the plant $1/(s+1)$ with a proportional gain of 4, which rises in 0.44 s when run continuously (grey curve). At 10 samples per rise (green) the steps hug the curve. At about 2 per rise (orange) it is coarse, but it still works. At less than one sample per rise (red), the discrete pole has moved to $-0.97$, almost on the unit circle, and the loop rings back and forth.

The controller is the same in all three. Only the sample rate changed, and that alone took the loop to the edge of instability.

## Too slow, too fast, and jitter
<!-- bite: da2ce4de-4c55-451a-b283-c09547b23a76 -->

**Too slow**: the hold delay destroys phase margin, disturbances between samples go unseen, and the design stops behaving like its continuous model.

**Too fast** isn't free either: quantisation noise swamps the derivative, filter coefficients bunch up near $z = 1$ where fixed-point maths loses precision, and you burn processor time.

Remember this one: **jitter is worse than latency.** A steady 2 ms delay you can design around. A delay wandering between 1 and 3 ms you can't, because your effective gains change every sample. Use a timer interrupt, not `sleep()` in a loop; this matters more than the exact rate.

## The z-transform
<!-- bite: 95682fdc-c9b1-4899-94a1-8ab19dffc882 -->

Sampled signals need their own transform, doing for difference equations what Laplace did for differential ones:

$$X(z) = \sum_{k=0}^{\infty}x[k]z^{-k}$$

The intuition in one line: **$z^{-1}$ is a one-sample delay**, just as $s$ is a derivative. A controller that says "$u[k] = u[k-1] + e[k]$" becomes $U = z^{-1}U + E$, so $U/E = 1/(1 - z^{-1}) = z/(z-1)$.

The two transforms are linked by

$$z = e^{sT}$$

## Discrete stability
<!-- bite: d2214746-92fa-4292-8d6b-d9506789b657 -->

That mapping moves the stability region. The left half of the s-plane maps to the **inside of the unit circle**; the imaginary axis maps onto the circle itself.

![The s-plane and the z-plane side by side: the stable left half of the s-plane maps to the inside of the unit circle, the imaginary axis maps to the circle, s = 0 maps to z = 1, and the car's pole at minus 0.05 maps to 0.995 with a 0.1 second sample time.](images/ct-s-to-z.svg)

## The discrete stability test
<!-- bite: 4ab0167c-5f92-46e0-9671-3b24737056f3 -->

In symbols, the picture says:

$$\boxed{\text{Discrete stability} \iff |z_i| < 1 \text{ for every pole}}$$

This is the same test as lesson 56's $|\lambda| < 1$ for $A_d$. Three consequences:

1. $s = 0$ maps to $z = 1$, so a **discrete integrator**, $1/(z-1)$, has its pole on the boundary, just as $1/s$ sits on the imaginary axis.
2. **Poles near $z = 1$ are slow; poles near $z = 0$ are fast.** At $z = 0$ the response finishes in a few samples: deadbeat (lesson 71).
3. A continuous pair maps to $|z| = e^{-\zeta\omega_nT}$ and $\angle z = \omega_dT$. The car's pole at $-0.05$, sampled every 0.1 s, lands at $e^{-0.005} = 0.995$: just inside, and slow.

## Worked example 1: where do the poles land?
<!-- bite: 65710b2d-250b-4977-8037-8928566d9c9b -->

In words first: sampling squeezes the whole left half-plane inside the unit circle, fast poles huddling near the centre.

**Formula.** $z = e^{sT}$; magnitude $e^{\sigma T}$, angle $\omega T$ for $s = \sigma \pm j\omega$.

**Knowns:** (a) $s = -2$, $T = 0.25$ s. (b) $s = -2 \pm 3j$, $T = 0.1$ s.

**Want:** both $z$ locations and a stability verdict $= ?$

## Worked example 1 continued: where do the poles land?
<!-- bite: 0b15ab09-33b7-4535-9064-edaaab52b5d1 -->

**Put in the values:** (a) $z = e^{-0.5} = \mathbf{0.607}$ — real, inside the unit circle, stable and slow. (b) $|z| = e^{-0.2} = \mathbf{0.819}$ at angle $\pm0.3$ rad $= \pm\mathbf{17.2°}$, i.e. $z = 0.782 \pm 0.242j$. Sampling faster ($T = 0.1$) pushed the same poles closer to the circle: the loop looks *more* continuous, because each sample moves the state less.

![Unit circle in the z plane with poles at 0.607 and at 0.782 plus or minus 0.242j inside it.](images/ct-w33-48-we1-pole-map.svg)

## Worked example 2: pricing the hold's delay
<!-- bite: de4cf560-3a89-4f65-b143-0d8d56c3958f -->

In words first: half a sample of average lateness, charged against the phase margin at the crossover frequency.

**Formula.** Phase lost $\approx \omega_cT/2$ radians; margin left $=$ original margin minus that, in degrees.

**Knowns:** crossover $\omega_c = 3$ rad/s, phase margin $45°$. Case A: $T = 0.02$ s. Case B: $T = 0.1$ s.

**Want:** the margin left in each case $= ?$

## Worked example 2 continued: pricing the hold's delay
<!-- bite: f064d08f-6493-4b4e-95eb-3bc793d0978e -->

**Put in the values:** Case A: $3 \times 0.02/2 = 0.03$ rad $= 1.7°$, margin left $\mathbf{43.3°}$. Case B: $3 \times 0.1/2 = 0.15$ rad $= 8.6°$, margin left $\mathbf{36.4°}$. Same controller, same plant: the slower sample rate spent a fifth of the margin before the loop even started. Halving $T$ halves the bill — the delay is linear in $T$, so sample rate is a margin you buy directly.

![Bars showing phase margin falling from 45 degrees to 43.3 degrees at sample time 0.02 seconds and to 36.4 degrees at 0.1 seconds.](images/ct-w33-48-we2-hold-delay.svg)

## Worked example 3: a vibration in disguise
<!-- bite: d07c933c-404a-4ded-8e7b-8039c904819a -->

In words first: above half the sample rate, frequencies fold back and impersonate slow signals exactly.

**Formula.** A component at $f > f_s/2$ appears at $f_s - f$ (for $f_s/2 < f < f_s$).

**Knowns:** sample rate $f_s = 200$ Hz; a $170$ Hz vibration rides on the measurement.

**Want:** the apparent frequency, and where the filter must sit $= ?$

## Worked example 3 continued: a vibration in disguise
<!-- bite: bc3c4065-5d05-41ec-8a4d-a2aea2845b1d -->

**Put in the values:** the samples of the 170 Hz wave at 200 Hz are identical to those of a $200 - 170 = \mathbf{30}$ Hz wave (sign-flipped), as the picture shows: dots on a dashed 30 Hz curve that captures every sample. The controller will earnestly fight a 30 Hz ghost, or worse, a real loop resonance sits at 30 Hz and gets excited. The cure cannot be digital: an analogue low-pass filter **before** the ADC must remove everything above 100 Hz while the signal is still continuous.

![Samples of a 170 hertz wave at 200 hertz intervals lying on a dashed 30 hertz wave that is not really there.](images/ct-w33-48-we3-alias.svg)

## Worked example 4: choosing a sample rate
<!-- bite: c69e6a94-2f94-4b71-accc-b0188863eeec -->

In words first: Shannon's floor rebuilds a signal; controlling one needs twenty samples per bandwidth, not two.

**Formula.** $f_s \approx 20$ to $40 \times f_b$ for closed-loop bandwidth $f_b$; a first-order loop with bandwidth $f_b$ Hz has $\tau = 1/(2\pi f_b)$ and 10–90% rise time $\ln 9 \cdot \tau$.

**Knowns:** $f_b = 2$ Hz.

**Want:** a sample-rate range and the samples per rise time at its top end $= ?$

## Worked example 4 continued: choosing a sample rate
<!-- bite: fd8494aa-655a-426a-8b64-efd7780daa43 -->

**Put in the values:** $f_s = 20\text{–}40 \times 2 = \mathbf{40\text{–}80}$ Hz. The rise time is $\ln 9/(2\pi \times 2) = \mathbf{0.175}$ s, so at 80 Hz there are $80 \times 0.175 = \mathbf{14}$ samples per rise — the purple dots hug the curve — while 10 Hz (barely above Shannon's 4 Hz floor for this signal) gives under 2 samples and the controller is steering blind between updates.

![First-order rise with time constant 0.08 seconds sampled at 80 hertz with dense dots and at 10 hertz with sparse red dots.](images/ct-w33-48-we4-sample-rate.svg)

## Runnable check: pole maps and one alias
<!-- bite: edaab86e-0692-44c1-a1c3-3606093e169d -->

Worked examples 1 and 3 as three lines of arithmetic. Save as `pole_map.py` and run `python3 pole_map.py` from the folder containing it:

```python
import cmath, math
# Pole maps (WE1) and one alias (WE3).
for s, T in [(-2, 0.25), (-2+3j, 0.1), (-2-3j, 0.1)]:
    z = cmath.exp(s*T); print(f"s={s} T={T}: z={z:.3f} |z|={abs(z):.3f}")
fs = 200
print("170 Hz at fs=200 appears at", fs-170, "Hz")
```

You should see:

```text
s=-2 T=0.25: z=0.607+0.000j |z|=0.607
s=(-2+3j) T=0.1: z=0.782+0.242j |z|=0.819
s=(-2-3j) T=0.1: z=0.782-0.242j |z|=0.819
170 Hz at fs=200 appears at 30 Hz
```

The magnitudes match the picture (0.607 and 0.819, both inside the unit circle), and the alias arithmetic is the one line $200 - 170 = 30$.

## Common pitfalls
<!-- bite: b311c2c1-37ce-4837-9525-518bcdc37650 -->

1. **Ignoring the hold delay.** It costs $\omega_cT/2$ radians of margin.
2. **No analogue anti-aliasing filter.** Aliased noise can't be removed digitally.
3. **Sampling at twice the bandwidth.** That's Shannon's floor for reconstruction, not a control rate.
4. **Using the left-half-plane test on $z$.** Discrete stability is $|z| < 1$.

## Common pitfalls continued: timing and steps
<!-- bite: 31c641fa-07a3-4cfe-8874-f7945dc9fe49 -->

5. **Jitter treated as delay.** A fixed 2 ms latency can be designed around; a delay wandering between 1 and 3 ms changes effective gains every sample. Timer interrupts, not sleeps.
6. **Differencing a quantised signal.** The derivative of a staircase is spikes, amplified by $1/T$: filter the derivative, or estimate speed with an observer (lesson 65) instead of differencing.

## Limits: sampling is part of the loop
<!-- bite: c5e84246-c95f-432d-a9f9-e8585a354f35 -->

- **The anti-aliasing filter costs phase.** It sits before the ADC inside the loop, so its own lag eats margin — another reason to sample well above the bandwidth rather than filter hard and late.
- **Faster is not free.** Beyond 20–40 times bandwidth you buy quantisation noise in the derivative, coefficients bunched near $z = 1$, and processor load, for margin you no longer need.
- **The $T/2$ delay is an average.** Computation time adds on top; a loop that computes for most of the sample period effectively delays by more than $T/2$.

## Check your understanding
<!-- bite: c0c8df17-4195-41eb-8008-7e408da3d632 -->

Try each one before you open the answer.

1. <!-- q: exact id="0c9e3a71" answer="40" -->
   A loop sampled at 500 Hz picks up a 460 Hz vibration. At what frequency, in Hz, does it appear?

   <details><summary>Answer</summary>

   $500 - 460 = 40$ Hz. Anything above the 250 Hz Nyquist frequency folds back.

   </details>

2. <!-- q: exact id="d72a5f08" answer="5.7296" sigfigs="2" -->
   A loop crosses over at 2 rad/s and is sampled every 0.1 s. Roughly how many degrees of phase margin does the hold cost?

   <details><summary>Answer</summary>

   $\omega_cT/2 = 0.1$ rad $= 5.7°$.

   </details>

3. <!-- q: mcq id="5e01b6c9" -->
   A loop needs a closed-loop bandwidth of 5 Hz. Which sample rate fits the 20 to 40 times rule?

   - [ ] 10 Hz
   - [ ] 25 Hz
   - [x] 150 Hz
   - [ ] 10 kHz

   <details><summary>Answer</summary>

   20 to 40 times 5 Hz is 100 to 200 Hz. 10 Hz is just Shannon's floor; 10 kHz wastes processor time and makes the derivative noisy.

   </details>

4. <!-- q: exact id="a83f1c24" answer="0.8187" sigfigs="3" -->
   A continuous pole at $s = -2$ is sampled with $T = 0.1$ s. Where is the discrete pole, $z = e^{sT}$?

   <details><summary>Answer</summary>

   $e^{-0.2} = 0.819$, inside the unit circle: stable.

   </details>

5. <!-- q: open id="6b4d8e03" -->
   Why can't a digital filter after the ADC remove aliasing?

   <details><summary>Answer</summary>

   After sampling, an aliased high frequency produces exactly the same samples as a real signal at the folded-down frequency. The digital filter only sees the samples, so it can't tell them apart. The high frequency has to be removed by an analogue low-pass filter before sampling.

   </details>

## Check your understanding: worked problems
<!-- bite: 25fcccba-56ec-4f47-aa26-c6c27b3d1903 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="9b3d41f5" answer="0.3679" sigfigs="3" -->
   A continuous pole at $s = -5$ is sampled with $T = 0.2$ s. Where is the discrete pole $z = e^{sT}$?

   <details><summary>Answer</summary>

   $z = e^{-1} = \mathbf{0.368}$, inside the unit circle: stable.

   </details>

2. <!-- q: exact id="38614137" answer="120" -->
   A loop sampled at 500 Hz picks up a 380 Hz vibration. At what frequency, in Hz, does it appear in the samples?

   <details><summary>Answer</summary>

   $500 - 380 = \mathbf{120}$ Hz: above the 250 Hz Nyquist frequency it folds back.

   </details>

3. <!-- q: exact id="a2c3607a" answer="11.46" sigfigs="3" -->
   A loop crosses over at $\omega_c = 10$ rad/s and is sampled every $T = 0.04$ s. Roughly how many degrees of phase margin does the hold cost?

   <details><summary>Answer</summary>

   $\omega_cT/2 = 0.2$ rad $= 0.2 \times 57.3 = \mathbf{11.5°}$.

   </details>

4. <!-- q: mcq id="0c474ca4" -->
   A loop needs closed-loop bandwidth 3 Hz. Which sample rate fits the 20-to-40-times rule?

   - [ ] 6 Hz (Shannon's floor)
   - [ ] 30 Hz
   - [x] 90 Hz
   - [ ] 3 kHz

   <details><summary>Answer</summary>

   Twenty to forty times 3 Hz is 60–120 Hz, so 90 Hz fits. Shannon's floor only guarantees reconstruction, not control.

   </details>

5. <!-- q: exact id="e934d279" answer="0.01953" sigfigs="3" -->
   An 8-bit ADC measures 0–5 V. What is its quantisation step, in volts?

   <details><summary>Answer</summary>

   $5/2^8 = 5/256 = \mathbf{0.0195}$ V per count.

   </details>

## Before moving on
<!-- bite: a717b314-abce-4ace-a629-12c33e59ff12 -->

You can cost the hold, predict aliasing, choose a sample rate and test discrete stability. **Next:** [[control-theory/82-digital-control-2|82 — Digital Control 2: Discretising and Implementing a Controller]], which turns a continuous controller into code.

## Related
<!-- bite: f484542c-289d-48e5-a2e9-f15b1f07a226 -->
- Previous: [[control-theory/80-lqg-and-mpc-2|80 — LQG and MPC 2: LQG and MPC, Worked]] — those designs now have to survive a sample clock, a hold and an ADC.


- [[digital-signal-processing/index|Digital Signal Processing]]: sampling and the z-transform in depth.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: d33c56c6-700c-466a-9a9b-1e760793026d -->

**Level:** Intermediate to advanced. **Covers:** the zero-order hold and its delay, aliasing, quantisation, choosing a sample rate, jitter, the z-transform, and discrete stability.

It carries four formula-first worked examples (pole mapping, hold-delay pricing, a folded vibration and sample-rate choice), each pictured, plus a runnable pole-map check.

**Where it sits:** lesson 81 of 105, part 1 of 2 on digital control.

**Source:** `[reference]`, assembled from standard control texts. Diagrams and numbers from `scripts/diagrams/control_theory.py`.
