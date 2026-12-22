---
id: a7f9b34d-0a08-4e82-bdce-627ba0693710
---

# Digital Control 2: Sampling and the z-Transform, Worked

**Sampling turns a continuous signal into numbers at fixed times, and the z-transform is the tool for analysing a system that works on those numbers.**

## Before you start
<!-- bite: 89648a71-582e-4d95-b681-18983f7c7482 -->

You should have read [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]], which covered what running a controller on a computer does to a loop, and the z-transform. This lesson carries straight on from it.

## What sampling and the z-transform are
<!-- bite: 1e62eb49-32f3-4f5b-9f58-ba6b3ee5cd95 -->

Digital Control 1 gave you the hold, aliasing and the z-plane. Can you put numbers on each, from where a pole lands to which sample rate to pick?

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
6. **Differencing a quantised signal.** The derivative of a staircase is spikes, amplified by $1/T$: filter the derivative, or estimate speed with an observer ([[control-theory/66-observers-1|lesson 66]]) instead of differencing.

## Limits: sampling is part of the loop
<!-- bite: c5e84246-c95f-432d-a9f9-e8585a354f35 -->

- **The anti-aliasing filter costs phase.** It sits before the ADC inside the loop, so its own lag eats margin — another reason to sample well above the bandwidth rather than filter hard and late.
- **Faster is not free.** Beyond 20–40 times bandwidth you buy quantisation noise in the derivative, coefficients bunched near $z = 1$, and processor load, for margin you no longer need.
- **The $T/2$ delay is an average.** Computation time adds on top; a loop that computes for most of the sample period effectively delays by more than $T/2$.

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
<!-- bite: fe6a704f-0108-4d97-a967-ed138ba0ac72 -->

You can cost the hold, predict aliasing, choose a sample rate and test discrete stability. **Next:** [[control-theory/84-digital-control-3|84 — Digital Control 3: Discretising and Implementing a Controller]], which turns a continuous controller into code.

## Related
<!-- bite: 9b7b615a-ac6e-4864-b2dd-95c196a2863f -->
- Previous: [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]] — what running a controller on a computer does to a loop, and the z-transform.


- [[digital-signal-processing/index|Digital Signal Processing]]: sampling and the z-transform in depth.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: a21d9156-a212-4e15-9b9b-0f56fc2abe51 -->

**Level:** Intermediate to advanced. **Covers:** Where sampled poles land, the hold's delay priced, a vibration disguised by aliasing, and a sample rate chosen.

It carries four formula-first worked examples (pole mapping, hold-delay pricing, a folded vibration and sample-rate choice), each pictured, plus a runnable pole-map check.

**Where it sits:** lesson 83 of 122, part 2 of 4 on digital control.

**Source:** `[reference]`, assembled from standard control texts. Diagrams and numbers from `scripts/diagrams/control_theory.py`.
