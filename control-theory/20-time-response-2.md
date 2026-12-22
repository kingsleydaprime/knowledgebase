---
id: 035220ab-a0f6-4302-8971-6c5be78e4a38
---

# Time Response 2: Second-Order Systems and Step Specifications

**A second-order system is one whose response is set by two poles; its step response can overshoot and ring, described by the damping ratio and the natural frequency.**

## Before you start
<!-- bite: 327dfa10-0e42-4cc9-b757-067734ae76f7 -->

You should have read [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]], which covered how a first-order system responds to a step, the time constant, and reading a model off a plot. This lesson carries straight on from it.

## What a second-order system is
<!-- bite: 09b792b7-526a-4a8c-b40f-129727ea38c3 -->

Time Response 1 gave you one number, the time constant. Why does a car's suspension bounce when a first-order system never can?

## Second-order systems: the two numbers
<!-- bite: e40d93cc-cf88-40fa-a4e5-f6b79f046ac0 -->

The second-order form has two numbers, and they do completely different jobs:

$$G(s) = \frac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$$

1. **Natural frequency $\omega_n$**: This says how *fast*. Double it and the whole response happens in half the time.
2. **Damping ratio $\zeta$**: This says what *shape*: how much it overshoots and wobbles.

Back to the suspension from [[control-theory/04-modelling-2|lesson 04]], $m\ddot{x} + c\dot{x} + kx = F$. Divide by $m$ and match the form: $\omega_n = \sqrt{k/m}$ and $\zeta = c/(2\sqrt{km})$. With $m = 250$ kg, $k = 16000$ N/m and $c = 2000$ N·s/m:

$$\omega_n = \sqrt{16000/250} = 8 \text{ rad/s}, \qquad \zeta = \frac{2000}{2\sqrt{16000 \times 250}} = 0.5$$

## Seeing the natural frequency set the speed
<!-- bite: 3597f111-cb40-4ecc-98b4-5cd71758de58 -->

![Three second-order step responses, all with damping ratio 0.5, so all overshoot by the same 16 percent; with natural frequency 4, 8 and 16 rad/s they peak at 0.91, 0.45 and 0.23 s. Doubling omega_n halves every time.](images/sweep-wn-speed.svg)

Three systems with the same $\zeta = 0.5$ and three values of $\omega_n$. Look at the shape first: every curve climbs to the same 1.163 and dips back the same way. That's $\zeta$'s job, and $\zeta$ hasn't changed. Now look at the times: the peaks come at 0.91 s, 0.45 s and 0.23 s. Each doubling of $\omega_n$ halves them. The blue curve, $\omega_n = 8$, is the suspension.

## Second-order systems: the four shapes
<!-- bite: 8eb021ba-d27f-4e8c-8f32-5ab51b9489e6 -->

The poles are at $s = -\zeta\omega_n \pm j\omega_n\sqrt{1-\zeta^2}$, and $\zeta$ decides which kind of response you get:

1. **$\zeta = 0$, undamped**: poles on the imaginary axis. It oscillates forever.
2. **$0 < \zeta < 1$, underdamped**: a complex pair. It overshoots, then settles.
3. **$\zeta = 1$, critically damped**: two equal real poles. Fastest with no overshoot.
4. **$\zeta > 1$, overdamped**: two different real poles. Slow, no overshoot.

## Seeing the four shapes
<!-- bite: 38deb9af-1f14-48ea-b50d-d754aaf0a244 -->

Here are five damping ratios with the same natural frequency, so only the shape changes.

![Step responses of a second-order system with the same natural frequency and damping ratios 0.2, 0.5, 0.7, 1 and 2: 0.2 rings for a long time, 0.5 overshoots by 16 percent, 0.7 overshoots by under 5 percent, 1 has no overshoot, and 2 is sluggish.](images/ct-second-order-zetas.svg)

Remember this one: **$\zeta \approx 0.7$ is the classic design target**: about 5% overshoot, quick settling, good robustness. And a surprise: $\zeta = 1$ never overshoots, but it is slower to get close. It is within 5% of the target after $4.7/\omega_n$ seconds, against $2.9/\omega_n$ for $\zeta = 0.7$.

## Reading the poles
<!-- bite: 6a4bf68b-f8ad-4672-8976-2123a832db14 -->

A pole's position in the s-plane carries both numbers, and once you can read it, pole placement ([[control-theory/64-pole-placement-1|lesson 64]]) becomes intuitive.

![A complex pole drawn in the s-plane: its distance from the origin is the natural frequency, the angle theta from the negative real axis has cosine equal to the damping ratio, its horizontal distance from the imaginary axis is zeta times omega n, which sets the decay rate, and its height is the damped frequency.](images/ct-pole-geometry.svg)

## What each distance means
<!-- bite: e10f6e75-9e28-4374-92f9-e83578717057 -->

Each measurement on that picture is one of the numbers from the formula:

1. **Distance from the origin** is $\omega_n$: speed.
2. **Angle from the negative real axis** is $\theta = \cos^{-1}\zeta$: damping.
3. **Horizontal distance** is $\zeta\omega_n$: how fast the wobble dies, which sets settling time.
4. **Height** is $\omega_d = \omega_n\sqrt{1-\zeta^2}$: how fast it wobbles.

So: move a pole **left** and it settles faster; move it **towards the real axis** and it overshoots less. That's the whole vocabulary of placing poles.

## Step response specifications
<!-- bite: e21046c4-7c4a-4c3a-8417-1580e32c0025 -->

These are the numbers you design against, for an underdamped second-order system:

$$M_p = e^{-\pi\zeta/\sqrt{1-\zeta^2}} \qquad t_s \approx \frac{4}{\zeta\omega_n} \qquad t_r \approx \frac{1.8}{\omega_n} \qquad t_p = \frac{\pi}{\omega_d}$$

1. **Delay time $t_d$**: when the response first reaches 50% of its final value.
2. **Overshoot $M_p$**: how far past the final value it goes, as a fraction.
3. **Settling time $t_s$**: when it stays within 2% of the final value.
4. **Rise time $t_r$**: from 10% to 90% of the final value.
5. **Peak time $t_p$**: when it reaches its highest point.

The overshoot table is worth carrying in your head:

| $\zeta$ | 0.3 | 0.5 | 0.7 | 0.8 | 1.0 |
| --- | --- | --- | --- | --- | --- |
| overshoot | 37% | 16% | 4.6% | 1.5% | 0% |

## The suspension, worked
<!-- bite: 530f5c0e-7d68-47d7-a1bd-e08a097f316a -->

Predict before reading: with $\omega_n = 8$ rad/s and $\zeta = 0.5$, how much does the suspension overshoot, and when does it settle?

1. Overshoot: $M_p = e^{-\pi(0.5)/\sqrt{0.75}} = e^{-1.814} = 0.163$, so **16.3%**.
2. Damped frequency: $\omega_d = 8\sqrt{0.75} = 6.93$ rad/s, so peak time $t_p = \pi/6.93 = 0.45$ s.
3. Settling time: $t_s \approx 4/(0.5 \times 8) = 1.0$ s.
4. Rise time: $t_r \approx 1.8/8 = 0.23$ s.

![The suspension's step response, normalised to a final value of 1: it peaks at 1.163 at 0.45 seconds and stays within 2 percent of 1 from about 1 second on.](images/ct-suspension-step.svg)

## Two results that shape design
<!-- bite: e10af613-5088-4da7-9b50-1ee739ead29c -->

Look at the formulas again, because two facts fall out of them:

1. **Overshoot depends only on $\zeta$**, not on $\omega_n$. So set $\zeta$ to meet the overshoot spec, then set $\omega_n$ to meet the speed spec. The two requirements separate, which is unusually convenient.
2. **Settling time depends on $\zeta\omega_n$**, the pole's real part. That's why "move the poles left" means "settle faster".

But real plants are higher than second order, and they rarely settle exactly where you want. The next lesson handles both.

## Worked example 4: second-order specifications, worked
<!-- bite: cbb95207-5506-411b-86b9-8579e1c2f1ad -->

**Formula.** $M_p = e^{-\pi\zeta/\sqrt{1-\zeta^2}}$, $t_p = \pi/\omega_d$, $\omega_d = \omega_n\sqrt{1-\zeta^2}$, $t_s \approx 4/(\zeta\omega_n)$, $t_r \approx 1.8/\omega_n$.

**Knowns:** $\zeta = 0.3$, $\omega_n = 6$ rad/s.

**Want:** $M_p$, $t_p$, $t_s$ and $t_r = ?$

## Worked example 4 continued: second-order specifications, worked
<!-- bite: aaf481e5-82df-43bd-93bf-deef69331a06 -->

**Rearrange first:** $\sqrt{1 - \zeta^2} = \sqrt{0.91} = 0.954$, so $\omega_d = 6 \times 0.954 = \mathbf{5.72}$ rad/s.

**Put in the values.** $M_p = e^{-\pi(0.3)/0.954} = e^{-0.988} = \mathbf{0.372}$ (37.2% overshoot, peak 1.372). $t_p = \pi/5.72 = \mathbf{0.55}$ s. $t_s \approx 4/(0.3 \times 6) = \mathbf{2.22}$ s. $t_r \approx 1.8/6 = \mathbf{0.30}$ s. Light damping rings a lot: compare $\zeta = 0.5$ in the lesson's suspension, at 16%.

![Step response with damping ratio 0.3 and natural frequency 6, peaking at 1.372 at 0.55 seconds and settling near 2.22 seconds.](images/ct-w30-14-we3-specs.svg)

## Worked example 5: reading omega_n and zeta off a pole pair
<!-- bite: 44154468-1444-4cc4-9a16-5b3729375a26 -->

**Formula.** For poles $-\zeta\omega_n \pm j\omega_d$: distance from origin is $\omega_n$, height is $\omega_d$, horizontal distance is $\zeta\omega_n$; then use worked example 4's formulas.

**Knowns:** poles at $-2 \pm 3j$.

**Want:** $\omega_n$, $\zeta$, overshoot and settling time $= ?$

## Worked example 5 continued: reading omega_n and zeta off a pole pair
<!-- bite: 96048c8c-e54e-4f31-a803-45eb50637260 -->

**Put in the values.** $\omega_n = \sqrt{2^2 + 3^2} = \sqrt{13} = \mathbf{3.61}$ rad/s. $\zeta = 2/3.61 = \mathbf{0.555}$, so $\sqrt{1 - \zeta^2} = 0.832$ and $M_p = e^{-\pi(0.555)/0.832} = e^{-2.095} = \mathbf{0.123}$ (12.3%). Settling needs only the real part: $t_s \approx 4/2 = \mathbf{2}$ s. Move these poles left and $t_s$ falls; move them toward the real axis and overshoot falls — the two knobs of the pole picture.

![Poles at minus 2 plus or minus 3j in the left half plane, distance 3.61 from the origin as omega n, horizontal distance 2 as zeta omega n.](images/ct-w30-14-we4-pole.svg)

## Common pitfalls
<!-- bite: 27997734-2cb9-458c-b21f-b75ac3d0cbd1 -->

1. **Using the second-order formulas on a first-order plant.** A first-order plant can't overshoot; there is no $\zeta$.
2. **Thinking $\zeta = 1$ is fastest.** It's fastest *without overshoot*; $\zeta = 0.7$ rises sooner and gets within 5% sooner.
3. **Forgetting the formulas are approximate.** $t_s$ and $t_r$ are rules of thumb; only $M_p$ and $t_p$ are exact, and only for a pure second-order system with no zeros.
4. **Mixing up $\omega_n$ and $\omega_d$.** The wobble you see is at $\omega_d$, which is slower than $\omega_n$.


5. **Using $\omega_n$ where $\omega_d$ belongs.** Peak time uses the wobble frequency you see, $\omega_d = \omega_n\sqrt{1-\zeta^2}$, which is always slower.
6. **Quoting $t_s$ and $t_r$ as exact.** They are rules of thumb for a pure second-order system with no zeros; $M_p$ and $t_p$ are the exact ones.

## Limits: two formulas, honestly labelled
<!-- bite: 5ab5dba1-86f0-46ff-ad0f-acf85e420ef1 -->

- **The second-order numbers assume the standard form with no zeros.** A zero nearby (worked example 2) changes the peaks the formulas predict.

- **$t_s \approx 4/(\zeta\omega_n)$ is an envelope estimate.** The real 2% settling time depends on where the wobble happens to cross the band.

- **Percentages need a band.** "Settled" at 2% and at 5% are different times; the first-order $4\tau$ rule is the 2% one.

## Check your understanding
<!-- bite: c6c8d3c1-3db2-4b0d-b304-01f4e16278e8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0c6e47ab" -->
   A second-order system has $\zeta = 1.5$. What does its step response look like?

   - [ ] It oscillates forever
   - [ ] It overshoots, then settles
   - [ ] It rises as fast as possible without overshoot
   - [x] It rises slowly with no overshoot

   <details><summary>Answer</summary>

   $\zeta > 1$ is overdamped: two real poles, slow, no overshoot.

   </details>

2. <!-- q: exact id="91f5d2c8" answer="0.2538" sigfigs="2" -->
   A system has $\zeta = 0.4$ and $\omega_n = 5$ rad/s. What is its overshoot $M_p$, as a fraction?

   <details><summary>Answer</summary>

   $M_p = e^{-\pi(0.4)/\sqrt{0.84}} = e^{-1.371} = 0.254$, so about 25%.

   </details>

3. <!-- q: exact id="6ad0e3f1" answer="2" -->
   Same system: $\zeta = 0.4$, $\omega_n = 5$ rad/s. Roughly how many seconds is its 2% settling time?

   <details><summary>Answer</summary>

   $t_s \approx 4/(\zeta\omega_n) = 4/2 = 2$ s.

   </details>

4. <!-- q: open id="e2b4a817" -->
   A designer needs less overshoot but the same settling time. Using the pole geometry, which way should the poles move?

   <details><summary>Answer</summary>

   Settling time depends on the real part $\zeta\omega_n$, so keep the horizontal distance from the imaginary axis the same. Less overshoot needs a larger $\zeta$, a smaller angle from the negative real axis, so move the poles straight towards the real axis (reduce the height $\omega_d$).

   </details>

## Check your understanding: worked problems
<!-- bite: 21742391-4a42-452a-bca8-5ebbbebf6f88 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="bbda34bc" answer="0.09478" sigfigs="2" -->
   A second-order system has $\zeta = 0.6$. What is its fractional overshoot $M_p$?

   <details><summary>Answer</summary>

   $M_p = e^{-\pi(0.6)/\sqrt{1 - 0.36}} = e^{-\pi(0.6)/0.8} = e^{-2.356} = \mathbf{0.0948}$, about 9.5%.

   </details>

2. <!-- q: gap id="e0bed252" answers="5;0.6" -->
   Poles sit at $-3 \pm 4j$. The natural frequency $\omega_n$ is ___ rad/s and the damping ratio $\zeta$ is ___.

   <details><summary>Answer</summary>

   $\omega_n = \sqrt{3^2 + 4^2} = 5$; $\zeta = 3/5 = 0.6$.

   </details>

3. <!-- q: sketch id="ad6fe873" -->
   Sketch the unit step response of a second-order system with $\zeta = 0.4$ and $\omega_n = 5$ rad/s. Mark the peak value, the peak time and the approximate settling time ($t_s \approx 4/(\zeta\omega_n)$).

   <details><summary>Answer</summary>

   ![Answer step response with damping ratio 0.4 and natural frequency 5, peaking at 1.254 at 0.69 seconds and settling near 2 seconds.](images/ct-w30-14-sketch.svg)

   What to check:
   - Overshoot $M_p = e^{-\pi(0.4)/\sqrt{0.84}} \approx 0.254$, so the peak is about 1.254, not 1.4.
   - $\omega_d = 5\sqrt{0.84} \approx 4.58$, so peak time $t_p = \pi/4.58 \approx 0.69$ s.
   - Settling time $t_s \approx 4/(0.4 \times 5) = 2$ s, after which it stays near 1.

   </details>

## Before moving on
<!-- bite: 8e70c61c-d44e-4d20-bb76-d271d46eecf2 -->

You can sketch first- and second-order step responses and calculate the four specifications. **Next:** [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]], because real plants have more than two poles and often a delay, and you need to know when the second-order formulas still hold.

## Related
<!-- bite: 10eeb856-c904-4c16-bd1f-070ef0b67ec5 -->
- Previous: [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]] — how a first-order system responds to a step, the time constant, and reading a model off a plot.

- [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]]: where poles come from.
- [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]]: moving poles on purpose.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: cb768dda-af6e-4bf3-a1b8-35eda31d73ae -->

**Level:** Intermediate. **Covers:** Second-order systems, their four shapes, reading the poles, and the step specifications you design against.

**Where it sits:** lesson 20 of 122, part 2 of 4 on time response.

**Source:** `[reference]` and the author's course notes (A. M. Hussein, *Control Engineering*, Benha University, chapter 7). Diagrams and numbers from `scripts/diagrams/control_theory.py`.

The new worked examples are pictured with `ct-w30-14-` images from `scripts/diagrams/control_wave30.py`, which asserts every step-response number before drawing.
