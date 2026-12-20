---
id: 6496423e-cfac-459b-913d-9faef2cf17a9
---

# Digital Control 2: Discretising and Implementing a Controller

Lesson 81 priced sampling but did not convert a design — how do you turn a continuous controller into code that stays stable?

## Before you start
<!-- bite: f5e5f644-2e65-44a3-ae92-8ccabba4e4d7 -->

You should have read [[control-theory/81-digital-control-1|81 — Digital Control 1: Sampling and the z-Transform]], and know the discrete stability test $|z| < 1$.

After this lesson you will be able to:

1. discretise a controller with forward Euler, backward Euler and Tustin, and say which can go unstable;
2. turn a discrete transfer function into a difference equation, and write a PI controller as one;
3. list the fixed-point and timing rules for a real control loop;
4. diagnose the common digital-control failures, and handle networked loops.

## What discretising a controller is
<!-- bite: 4ad2c75a-53ac-4000-8472-c7009ceb7d83 -->

You designed $C(s)$ in continuous time. The processor needs $C(z)$, and then a line of code. There are several ways to swap $s$ for something in $z$, and they're not equally safe. After that comes the code itself, and the list of things that go wrong on real hardware, in roughly the order you'll meet them.

## Think of it like this
<!-- bite: 2fbc2607-8878-49ee-850c-96706c499a54 -->

Translating a recipe from cups to grams: there's more than one way to convert, and a sloppy conversion can ruin the cake. Most conversions are close enough for a cupcake but not for a wedding cake. Discretising is the same: a crude method works at a high sample rate and wrecks things at a low one.

**Where the analogy stops working.** A bad recipe conversion gives a bad cake. A bad discretisation can turn a stable controller into an *unstable* one, which is far worse than slightly off.

## Terms used in discretising controllers
<!-- bite: cb860eca-764e-4dcb-aea9-6dabf399f024 -->

1. **Discretisation**: This is the conversion of a continuous controller $C(s)$ into a difference equation in $z$, by a chosen substitution for $s$ — forward Euler, backward Euler, Tustin or zero-order hold (ZOH).
2. **Tustin method**: This is also known as the **bilinear transform**, $s \to \frac{2}{T}\cdot\frac{z-1}{z+1}$. It maps the whole stable left half-plane exactly onto the unit disc, so stability survives conversion both ways.
3. **Frequency warping**: This is the distortion Tustin introduces near the Nyquist frequency, where the mapped frequency bends away from the intended one. **Prewarping** fixes it at one chosen frequency by replacing $2/T$ with $\omega_0/\tan(\omega_0T/2)$.
4. **Velocity form**: This is the PI difference equation that computes the *change* in output, $u[k] = u[k-1] + \ldots$, so clamping $u[k]$ itself gives anti-windup for free.
5. **Fixed point (Q-format)**: This is integer arithmetic with an implied binary point — Q15 means 15 bits after the point — used on processors with no floating-point unit.

## Four ways to swap s for z
<!-- bite: 5b713b98-274c-4bf3-98f5-8e8fabfaca28 -->

1. **Forward Euler**: $s \to \dfrac{z-1}{T}$. Simplest. **It can turn a stable controller unstable**, because it maps part of the stable left half plane outside the unit circle. Only acceptable at very high sample rates.
2. **Backward Euler**: $s \to \dfrac{z-1}{Tz}$. Always maps stable to stable. Slightly distorts the response; a safe default for simple controllers.
3. **Tustin** (bilinear): $s \to \dfrac{2}{T}\cdot\dfrac{z-1}{z+1}$. **The one to use.** It maps the whole left half plane exactly onto the unit disc, so stability is kept both ways, and it's accurate. Its one flaw is **frequency warping** near the Nyquist frequency, fixed at one chosen frequency by **prewarping**: replace $2/T$ with $\omega_0/\tan(\omega_0T/2)$.
4. **Zero-order hold** (`c2d`): the exact conversion for a *plant* driven through a hold (lesson 56). Use ZOH for the plant, Tustin for the controller.

## The methods compared on one pole
<!-- bite: 773d99c1-dc8c-4bc5-a820-4ef21369a699 -->

Take a fast, stable controller pole at $s = -30$, sampled every $T = 0.1$ s. The exact mapping is $z = e^{-3} = 0.050$. Predict before reading on: which method breaks?

1. **Forward Euler**: $z = 1 + sT = 1 - 3 = -2$. Outside the unit circle: **unstable**.
2. **Backward Euler**: $z = 1/(1 - sT) = 1/4 = 0.25$. Stable.
3. **Tustin**: $z = (1 + sT/2)/(1 - sT/2) = -0.5/2.5 = -0.2$. Stable.

The pole was too fast for the sample rate ($|sT| = 3$), and forward Euler couldn't cope. The general advice: **discretise the plant with ZOH and design directly in discrete time** when sampling is slow; designing continuous and converting works when $f_s$ is 30 or more times the bandwidth.

## Difference equations
<!-- bite: 8a828e99-6346-446e-8ff5-1ee39f09b45e -->

A discrete controller becomes code by reading $z^{-1}$ as "the previous sample":

$$C(z) = \frac{b_0 + b_1z^{-1} + b_2z^{-2}}{1 + a_1z^{-1} + a_2z^{-2}}$$

$$u[k] = b_0e[k] + b_1e[k-1] + b_2e[k-2] - a_1u[k-1] - a_2u[k-2]$$

Multiply, add, shift the history along. That's the whole controller.

**Use second-order sections.** A high-order filter written as one big difference equation is numerically fragile, and gets worse with order. Factor it into a chain of second-order pieces ("biquads"), as in [[digital-signal-processing/07-digital-filters|digital filters]].

## Seeing the difference equation
<!-- bite: 67f8ade4-223f-462d-bbf5-f9d1397d172b -->

![A second-order difference equation as a diagram. The error e[k] passes through two z-inverse delay boxes, giving e[k-1] and e[k-2]; each is weighted by b0, b1 or b2 and added. The output u[k] passes through two delays, giving u[k-1] and u[k-2], weighted by -a1 and -a2 and added back in](images/sweep-diff-eq-block.svg)

The equation as a wiring diagram. Each $z^{-1}$ box holds one sample: whatever went in last time comes out now. On the left, the error and its two previous values are weighted by $b_0$, $b_1$ and $b_2$. On the right, the two previous outputs are weighted by $-a_1$ and $-a_2$. Everything meets at one sum, and the result is $u[k]$.

In code, the boxes are just variables you shift along at the end of each step.

## The car's PI controller as code
<!-- bite: f55e89ac-3117-431e-b773-5a502ac8ddc9 -->

Lesson 34's car used $C(s) = K_p + K_i/s$ with $K_p = 500$, $K_i = 100$, at $T = 0.1$ s. Apply Tustin to the integral part: $K_i/s \to K_i\tfrac{T}{2}\cdot\tfrac{z+1}{z-1}$. Multiply out and read off the delays:

$$u[k] = u[k-1] + \Big(K_p + \tfrac{K_iT}{2}\Big)e[k] + \Big(-K_p + \tfrac{K_iT}{2}\Big)e[k-1]$$

$$u[k] = u[k-1] + 505\,e[k] - 495\,e[k-1]$$

This is the **velocity form** from lesson 34: it computes the *change* in output, so there is no separate integral state to wind up, and clamping $u[k]$ itself gives anti-windup for free.

## Seeing the code drive the car
<!-- bite: f106e3e0-efb5-49d5-a2a1-2a4bbe7a8c39 -->

![The car with u[k] = u[k-1] + 505 e[k] - 495 e[k-1], run every 0.1 s, asked to go from 0 to 20 m/s. Left: the speed from the code, dots, lies on the continuous PI design, line, both peaking near 22.5 m/s, never more than 0.25 m/s apart. Right: the push the code computes, 10100 N on the first step, settling at 1000 N](images/sweep-pi-code.svg)

The two-line controller running the car, asked to go from 0 to 20 m/s. On the left, the speed from the code (dots) sits on the continuous PI design (line). Both overshoot to about 22.5 m/s, and they are never more than 0.25 m/s apart.

On the right is what the code computes each step. The first push is $505 \times 20 = 10100$ N, because the first error is the full 20 m/s. It settles at 1000 N, the force that holds 20 m/s against drag. A real car would clamp that first push, which is why the velocity form's free anti-windup matters.

## Fixed point
<!-- bite: 174d5996-a930-49db-84f6-9d32407964f0 -->

On a processor with no floating-point unit, numbers are integers with an implied binary point, called **Q-format**; Q15 means 15 bits after the point.

1. **Multiplying doubles the word length.** Multiply two Q15 numbers into a 32-bit accumulator, then shift back.
2. **Watch for overflow, and saturate.** Wrapping round turns a large positive command into a large negative one, which on a motor is spectacular.
3. **Keep the integrator wide.** It adds up tiny numbers for a long time and loses precision first. Give it extra fractional bits.

If you have a floating-point unit, use floats: single precision is plenty for control, and the debugging time saved is worth more than the cycles.

## The control loop
<!-- bite: d48f9a98-c676-44f7-8e3b-c296809764ba -->

```text
timer interrupt at a fixed rate:
    y = read_sensor()          # ADC
    u = controller_update(y)   # the difference equation
    u = clamp(u, u_min, u_max)
    write_actuator(u)          # DAC or PWM
```

1. **Read and write at the same points in every cycle.** Moving them changes the effective delay.
2. **Keep the computation short and predictable**: no memory allocation, no unbounded loops, no blocking input or output. Log to a buffer and let a lower-priority task send it.
3. **Cut the sensor-to-actuator delay.** If the update is long, compute the part that depends on the new reading first, output it at once, then do the rest. That saves nearly a whole sample of delay.

## What actually goes wrong
<!-- bite: 9bcf06c2-aea2-4ced-9fd4-72e2bf110b0d -->

The failures, roughly in the order you'll meet them:

1. **Sampling too slowly.** Fine in simulation, oscillating on hardware. Check the hold's $\omega_cT/2$ (lesson 81).
2. **No anti-aliasing filter.** A mysterious slow oscillation with no source. Look for a real vibration near a multiple of $f_s$.
3. **Timing jitter.** A loop without a real-time schedule, a `delay()` call, an interrupt that sometimes runs long. Symptom: behaviour that changes when unrelated code changes.
4. **Integral windup.** As common as ever in digital form. → [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]]
5. **Derivative of a quantised signal.** A row of spikes. Filter it, or estimate speed with an observer instead of differencing. → [[control-theory/65-observers-1|65 — Observers 1: The Luenberger Observer]]
6. **Unhandled saturation.** The controller must know the real limits: PWM at 100%, current limits, heat derating.
7. **Numerical drift** in a long-running sum. Use a wider accumulator.

## Networked and distributed control
<!-- bite: 3a774661-e579-4502-a879-2121c45aa7f2 -->

More and more loops close over a network, which breaks assumptions: the delay varies, packets drop, and there's no shared clock. The standard responses:

1. **Timestamp everything**, and use the timestamp, not the arrival order.
2. **Design for the worst-case delay**, not the average.
3. **A Kalman filter handles missing readings naturally**: skip the update, keep predicting (lesson 67).
4. **Event-triggered control**: send only when the error crosses a threshold, not on a fixed schedule. It cuts traffic a lot, with provable stability.
5. **Fail safe on loss of signal.** Decide in advance what the actuator does when the network drops; "hold the last value forever" should be a choice, not an accident.

The parallel with distributed systems is real: a cloud autoscaler is a networked control loop with a slow, noisy plant and minutes of actuator delay. → [[architecture/04-distributed-systems/index|Distributed Systems]]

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

## Check your understanding
<!-- bite: 46ee6cdf-7172-4ea8-86b7-9baaf642b56b -->

Try each one before you open the answer.

1. <!-- q: exact id="2f6b9e40" answer="-0.5" accept="−0.5" -->
   A pole at $s = -15$ is discretised by forward Euler with $T = 0.1$ s, $z = 1 + sT$. Where does it land?

   <details><summary>Answer</summary>

   $z = 1 - 1.5 = -0.5$. Inside the unit circle, so still stable, though far from the exact $e^{-1.5} = 0.22$.

   </details>

2. <!-- q: exact id="c8d1a5e3" answer="0.1429" sigfigs="3" -->
   Same pole, $s = -15$, $T = 0.1$ s, by Tustin: $z = (1 + sT/2)/(1 - sT/2)$. Where does it land?

   <details><summary>Answer</summary>

   $(1 - 0.75)/(1 + 0.75) = 0.25/1.75 = 0.143$.

   </details>

3. <!-- q: gap id="7a4e2b16" answers="202;198" -->
   A PI controller with $K_p = 200$, $K_i = 40$ is discretised by Tustin at $T = 0.1$ s: $u[k] = u[k-1] + $ ___ $e[k] - $ ___ $e[k-1]$.

   <details><summary>Answer</summary>

   $K_p + K_iT/2 = 202$ and $K_p - K_iT/2 = 198$.

   </details>

4. <!-- q: mcq id="e91c4f07" -->
   Which method should you use to discretise a *plant* model driven through a DAC?

   - [ ] Forward Euler
   - [ ] Tustin
   - [x] Zero-order hold
   - [ ] Backward Euler

   <details><summary>Answer</summary>

   Zero-order hold: it's exact for a plant whose input is held constant between samples, which is what a DAC does.

   </details>

5. <!-- q: open id="0d5a3b78" -->
   A motor controller works until someone adds logging code, then starts to buzz. Name the likely cause and the fix.

   <details><summary>Answer</summary>

   Timing jitter: the logging makes some control cycles run late, so the sample time varies and the effective gains change every sample. Run the controller from a fixed-rate timer interrupt and move logging to a lower-priority task that writes from a buffer.

   </details>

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
<!-- bite: 1c2fd35c-4964-4878-ae58-87bdc8d504cd -->

You can discretise safely, write the difference equation, and debug a real loop. That completes the linear subject. **Next:** [[control-theory/83-nonlinear-systems|83 — Nonlinear Systems]], about what happens when the plant stops being linear.

## Related
<!-- bite: 9de0779b-1d0f-44dd-8459-929f706abadf -->
- Previous: [[control-theory/81-digital-control-1|81 — Digital Control 1: Sampling and the z-Transform]] — its pole map is the ground these conversions move poles around on.


- [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]: the car program this controller runs in.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 438cdd62-b2ad-45d3-9ab3-91e0145c4d6b -->

**Level:** Intermediate to advanced. **Covers:** forward and backward Euler, Tustin and ZOH, difference equations and second-order sections, the car's PI controller in velocity form, fixed point, the control loop, failure modes, and networked control.

It carries four formula-first worked examples (ZOH-exact plant, four pole mappings, a hand-stepped Tustin PI and prewarping), each pictured, plus a runnable velocity-form PI check.

**Where it sits:** lesson 82 of 105, part 2 of 2 on digital control.

**Source:** `[reference]`, assembled from standard control texts. Numbers checked in `scripts/diagrams/control_theory.py`.
