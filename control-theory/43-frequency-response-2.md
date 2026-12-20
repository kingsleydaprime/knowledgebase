---
id: 14950c35-cfd5-48d0-aa57-944b7ae6f92d
---

# Frequency Response 2: Loop Shaping, Bandwidth and Margins

Lesson 42 drew Bode plots of loops you already had. How do you shape one on purpose — and read off, in numbers, how close it sits to instability?

## Before you start
<!-- bite: c58cbefb-f9fc-4e3f-b8e6-3eeeffa60ed9 -->

You should have read [[control-theory/42-frequency-response-1|42 — Frequency Response 1: Bode Plots]], and be able to sketch a Bode plot from its building blocks.

After this lesson you will be able to:

1. say what the sensitivity $S$ and complementary sensitivity $T$ are, and why $S + T = 1$ is a hard limit;
2. describe a good loop shape and find the crossover frequency;
3. read gain margin and phase margin off a Bode plot, and convert phase margin to a damping ratio;
4. work out how much phase margin a delay costs, and list the limits on bandwidth.

## What loop shaping is
<!-- bite: f7152c4e-70de-445d-a8ee-88276d1f74ae -->

Lesson 42 drew Bode plots. Now we use them. The big idea: you don't design the closed loop directly. You shape the **open-loop** gain $L(j\omega)$, because it's what you can see and what the controller directly changes. Then you read off two numbers that say how far the loop is from going unstable, and lesson 24's "stability needs a margin" finally gets measured.

## Think of it like this
<!-- bite: ee9ffd60-e5f5-4de6-8454-08e62f7abdd4 -->

Think of the loop as a guard who listens for trouble and shoves back. You want the guard very alert to slow, real trouble (a hill, a drift) and deaf to fast chatter (sensor noise, wobbles the model doesn't know about). Loop shaping is tuning the guard's hearing: loud at low pitches, quiet at high ones.

**Where the analogy stops working.** A guard can, in principle, be alert to everything. A loop can't: there's a law saying that wherever it rejects disturbances, it passes noise, and the trade has to happen somewhere.

## Terms used in loop shaping
<!-- bite: 44f80383-ae41-4c2f-82c6-aff111510c54 -->

1. **Loop gain $L$**: This is the gain around the whole loop, controller times plant times sensor. Everything in this lesson is a claim about $L(j\omega)$.
2. **Sensitivity $S$**: This is $1/(1 + L)$, how a disturbance at the output reaches you. Small $|S|$ means good rejection.
3. **Complementary sensitivity $T$**: This is $L/(1 + L)$, how the reference reaches the output. It is the partner of $S$, and $S + T = 1$ always.
4. **Crossover frequency $\omega_c$**: This is the frequency where $|L| = 1$ (0 decibels). Below it the loop is in charge; above it the loop lets go.
5. **Phase margin (PM)**: This is how many degrees of extra phase lag the loop can suffer at crossover before going unstable. It is read at $\omega_c$.
6. **Gain margin (GM)**: This is the factor by which the gain can grow before instability, read where the phase is $-180°$. A GM of $2$ is $6$ decibels.
7. **Bandwidth**: This is the frequency up to which the closed loop follows references, roughly $\omega_c$. Faster loops need more bandwidth and pay for it in noise.

## Sensitivity and its partner
<!-- bite: 8c51230a-314c-4245-a88d-84d8b4a9abdb -->

Two closed-loop transfer functions matter, both built from $L$ (lesson 13):

$$T = \frac{L}{1+L} \qquad\qquad S = \frac{1}{1+L} \qquad\qquad S + T = 1$$

1. **Complementary sensitivity $T$**: how the reference reaches the output. You want it near 1 where you want tracking.
2. **Sensitivity $S$**: how a disturbance reaches the output. You want it near 0 where disturbances live.

Where $|L| \gg 1$: $T \approx 1$ and $S \approx 0$, so good tracking and good disturbance rejection. Where $|L| \ll 1$: $T \approx 0$ and $S \approx 1$, so no tracking, but sensor noise is ignored.

And $S + T = 1$ is the trap you can't escape: **you cannot make both small at the same frequency.** Rejecting disturbances at a frequency means following sensor noise at that frequency too.

## Seeing S and T
<!-- bite: 296caacb-fd9d-4e3e-b7f0-207602882a80 -->

![S and T for our loop L = 1/(s(s + 1)(s + 2)) against frequency. At low frequency T is near 1 and S near 0; at high frequency the other way round. In between S peaks at M_s = 1.57 near 0.73 rad/s.](images/sweep-s-and-t.svg)

Our loop's $|S|$ and $|T|$ across frequency. On the left, where $|L|$ is big, $T \approx 1$ and $S \approx 0$: references are followed, disturbances crushed. On the right it flips. In the middle is the price: $|S|$ climbs to 1.57 near 0.73 rad/s, so disturbances at that frequency come out 57% bigger than with no control at all. Lesson 45 meets this number again.

## The shape to aim for
<!-- bite: 46fb3066-4dd0-422d-8fbd-d77005ca55ab -->

So the rule is: **high gain at low frequency, low gain at high frequency.** High where references and disturbances live, low where noise and unmodelled dynamics live.

The **crossover frequency** $\omega_c$, where $|L| = 1$ (0 dB), is the single most important number in a design:

1. **It sets the speed.** The closed-loop bandwidth is roughly $\omega_c$, and rise time is about $1.8/\omega_c$.
2. **The slope through crossover should be about −20 dB per decade.** Steeper means more phase lag at crossover, so less margin.
3. **Phase margin is measured there**, and it decides the damping.

## Bandwidth
<!-- bite: fd7d4d47-2ee8-46c8-b305-dc5810130cb7 -->

The **bandwidth** $\omega_b$ is where the closed-loop gain has dropped by 3 dB. The loop follows references slower than that and ignores faster ones. Higher bandwidth means a faster response:

$$t_r \approx \frac{1.8}{\omega_b}, \qquad \omega_b \approx \omega_c$$

And higher bandwidth costs you:

1. **More noise gets through**: you're following frequencies where the signal is mostly noise.
2. **More actuator effort**, so the actuator saturates sooner.
3. **Less robustness**, because high frequencies are exactly where your model is worst.

## Seeing bandwidth buy speed
<!-- bite: 49934786-3e0a-42f4-ada4-05c575d07952 -->

![K/(s(s + 1)(s + 2)) at two gains. Left: the closed-loop size; the bandwidth, where it falls to 0.707, is 0.38 rad/s for K = 0.5 and 0.80 rad/s for K = 1. Right: step responses; the wider loop rises from 10 to 90 percent in 2.68 s, the narrower in 5.67 s.](images/sweep-bandwidth.svg)

Our loop at two gains. Left: where each closed loop's size falls to 0.707, its bandwidth: 0.38 rad/s at $K = 0.5$, 0.80 at $K = 1$. Right: the step responses. About twice the bandwidth gives about twice the speed: rise times of 5.67 s and 2.68 s. The rule $1.8/\omega_b$ is rough here: it gives 2.26 s for $K = 1$, against the real 2.68 s. Use it to guess, not to sign off.

## The hard limits on bandwidth
<!-- bite: 6961aa41-c11d-4021-84d9-53e6bdd5a837 -->

Some limits can't be tuned away:

| Limit | Rough cap on $\omega_c$ |
| --- | --- |
| Right-half-plane zero at $z$ | $\omega_c < z/2$ |
| Time delay $T$ | $\omega_c < 1/T$ |
| Unstable pole at $p$ | $\omega_c > 2p$, a *lower* bound |
| Actuator | can't demand what it can't deliver |
| Sensor noise | can't act on what you can't measure |

Note the third row: an unstable plant forces the loop to be fast, while a right-half-plane zero or a delay forces it to be slow. **A plant with an unstable pole and a right-half-plane zero close together may be impossible to control at all.** That's a law, not a design failure, and worth checking before a month of tuning.

## Gain and phase margin
<!-- bite: 036c1640-1275-4714-b463-6a024816c516 -->

Two numbers say how far the loop is from instability. The danger point is a loop gain of exactly $-1$: size 1 and phase −180°, where a signal comes back around the loop the same size and flipped, so it feeds itself.

1. **Gain margin (GM)**: how many times you can multiply the loop gain before instability. Read it where the phase is −180°: it's how far below 0 dB the magnitude is there.
2. **Phase margin (PM)**: how much extra phase lag the loop can take before instability. Read it at crossover, where $|L| = 1$: it's how far above −180° the phase is there.

Targets: **PM of at least 45°, GM of at least 6 dB** (a factor of 2). Below about 30° of phase margin a loop is oscillatory and fragile.

## Margins on our loop
<!-- bite: 69f4a2df-f8a6-43f6-a3fa-cd02180c62dc -->

Back to $L = K/(s(s+1)(s+2))$ with $K = 1$, whose Bode plot you saw in lesson 42.

![The Bode plot of 1 over s times s plus 1 times s plus 2 with its margins marked: at crossover, 0.446 radians per second, the phase is minus 126.6 degrees, so the phase margin is 53.4 degrees; at 1.414 radians per second, where the phase is minus 180 degrees, the magnitude is minus 15.6 decibels, which is the gain margin.](images/ct-margins.svg)

1. **Gain margin.** The phase is −180° at 1.414 rad/s, where $|L| = 1/6$, or −15.6 dB. So GM = 6, matching lesson 23: the loop goes unstable at $K = 6$.
2. **Phase margin.** $|L| = 1$ at $\omega_c = 0.446$ rad/s, where the phase is $-90° - \tan^{-1}0.446 - \tan^{-1}0.223 = -126.6°$. So PM = 53.4°.

## From phase margin to damping
<!-- bite: 02bcf2e0-dd19-49c3-aa62-485b7597632e -->

Here's the rule of thumb that bridges the frequency plot and the step response:

$$\zeta \approx \frac{PM}{100}$$

with PM in degrees. So our 53° of phase margin means $\zeta \approx 0.53$: about 14% overshoot (lesson 20's table). And the classic 70° gives $\zeta \approx 0.7$. This is why an engineer can tune on a Bode plot while thinking about overshoot.

Now add a delay of 0.5 s to the loop, from a slow sensor. It doesn't change $|L|$, so crossover stays at 0.446 rad/s, but it adds $-\omega T = -0.446 \times 0.5 = -0.223$ rad, which is −12.8°. Phase margin drops to 40.6°, and the overshoot rises to about 25%. That's delay "taking away the thing keeping you stable", in numbers.

## Why work here at all
<!-- bite: 23fe4bad-54c1-49ed-890e-d749634faa75 -->

Root locus exists, so why the frequency domain? Five reasons:

1. **You can measure it.** A frequency sweep gives the plot with no model. You can't measure a root locus.
2. **Delays are exact.** $e^{-j\omega T}$ is just a phase shift. Root locus needs an approximation.
3. **Uncertainty is natural here.** "My model is good up to 100 rad/s and I don't trust it above that" is a frequency statement, and robust control is built on it.
4. **Margins mean something.** "45° of phase margin" is a defensible robustness claim. "Poles at $-2 \pm 3j$" says nothing about how much the plant can change.
5. **It composes.** In series, Bode plots add, so you can see at a glance what a compensator does.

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

**Put in the values:** at $\omega = 0$, $L = 2$ (real), so $T = 2/3 = \mathbf{0.667}$ and $S = 1/3 = \mathbf{0.333}$: the loop follows references and rejects disturbances. At $\omega = 6$, $L = 0.2 - 0.6j$ with $|L| = 0.632$, and the formulas give $|T| = \mathbf{0.471}$ and $|S| = \mathbf{0.745}$. Note the magnitudes do not add to $1$ ($0.471 + 0.745 > 1$); the **complex numbers** $S$ and $T$ do. That is the trap of lesson 45 in miniature.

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

**Formula.** The caps of lesson 43's table: an unstable pole at $p$ needs $\omega_c > 2p$; a right-half-plane zero at $z$ needs $\omega_c < z/2$; a delay $T$ needs $\omega_c < 1/T$.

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

The bisection needs $|L|$ falling through $1$ once, as it does for this loop; a loop whose magnitude crosses $0$ dB several times needs each crossing examined, which is lesson 45's warning about classical margins.

## Common pitfalls
<!-- bite: e4cb19bf-a4d3-4aaa-ba70-0931c1ada76f -->

1. **Reading phase margin at the wrong frequency.** It's at crossover ($|L| = 1$), not where the phase is −180°.
2. **Trusting PM alone.** A loop can have good PM and GM and still be fragile, as lesson 45 shows.
3. **Pushing bandwidth past the hard limits.** No tuning beats a delay or a right-half-plane zero.
4. **Forgetting delay costs more at higher crossover.** The lag is $\omega_c T$, so a faster loop loses more margin to the same delay.
5. **Adding magnitudes that only add as complex numbers.** Worked example 2: at $\omega = 6$, $|S| + |T| = 0.745 + 0.471 > 1$, while $S + T = 1$ exactly. Quote $S$ and $T$ as complex numbers, or quote magnitudes separately.
6. **Reading the gain margin as a decibel subtraction.** GM is a factor: $|L| = 1/6$ at the phase crossing means $GM = 6$, or $15.6$ dB. Saying the margin is $-15.6$ dB confuses the reading with the margin.

## Limits: margins are a local promise
<!-- bite: 231a1135-de44-4199-9268-373b59a095fe -->

- **Classical margins guard two directions only.** Gain margin looks along the negative real axis, phase margin at crossover; a curve that swings close to $-1$ elsewhere (lesson 45) can have fine margins and still be fragile.
- **The caps are rules of thumb with teeth.** The $z/2$, $1/T$ and $2p$ bounds of worked example 4 are approximate, but exceeding them badly fails in practice for every controller, as lesson 47 shows.
- **A measured Bode plot is only as good as its sweep.** Margins read from hardware are trustworthy only over the frequencies actually measured, with the loop in its real operating condition.

## Check your understanding
<!-- bite: 5b7b8cdd-b58c-4135-ba71-ddd1a1360a84 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8d3f0b16" -->
   At a frequency where $|L| \gg 1$, what is true?

   - [x] $S \approx 0$ and $T \approx 1$: good tracking and disturbance rejection
   - [ ] $S \approx 1$ and $T \approx 0$: noise is rejected
   - [ ] $S$ and $T$ are both near 0
   - [ ] $S$ and $T$ are both near 1

   <details><summary>Answer</summary>

   With large $L$, $T = L/(1+L) \approx 1$ and $S = 1/(1+L) \approx 0$. They always add to 1.

   </details>

2. <!-- q: exact id="2a6e9c47" answer="40" accept="40°" -->
   At crossover a loop's phase is −140°. What is its phase margin, in degrees?

   <details><summary>Answer</summary>

   $180 - 140 = 40°$.

   </details>

3. <!-- q: exact id="7b0d5e31" answer="12" tolerance="0.1" -->
   Where a loop's phase is −180°, its magnitude is 0.25. What is the gain margin in dB?

   <details><summary>Answer</summary>

   GM = 1/0.25 = 4, which is $20\log_{10}4 = 12.0$ dB.

   </details>

4. <!-- q: exact id="e4c18a92" answer="28.65" sigfigs="2" -->
   A loop crosses over at $\omega_c = 2$ rad/s. A delay of 0.25 s is added. How many degrees of phase margin are lost?

   <details><summary>Answer</summary>

   $\omega_c T = 0.5$ rad $= 0.5 \times 180/\pi = 28.6°$.

   </details>

5. <!-- q: open id="f15a3c08" -->
   Why can't a controller reject a disturbance and ignore sensor noise at the same frequency?

   <details><summary>Answer</summary>

   Because $S + T = 1$ at every frequency. Rejecting disturbances needs $S$ small, which forces $T$ near 1, and $T$ is also how sensor noise reaches the output. So at any one frequency you get one or the other.

   </details>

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
<!-- bite: 29ffea94-d9fc-4120-a718-9c0a38d28c5d -->

You can shape a loop, read both margins, turn PM into a damping ratio, and cost a delay. **Next:** [[control-theory/44-frequency-response-3|44 — Frequency Response 3: Reading Bode Plots and Design by Gain Adjustment]], which reads Bode plots backwards and sets the margins by choosing the gain.

## Related
<!-- bite: b8abe4ae-9196-4c43-a5a4-8f83c3709c11 -->

- Previous: [[control-theory/42-frequency-response-1|42 — Frequency Response 1: Bode Plots]] — the plots this lesson puts margins on.
- [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]]: delay in the time domain.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 0cdd06a9-5592-4b69-835b-ddd188a270b7 -->

**Level:** Intermediate. **Covers:** sensitivity and complementary sensitivity, loop shaping and crossover, bandwidth and its hard limits, gain and phase margin, the phase-margin rule for damping, and what delay costs.

**Where it sits:** lesson 43 of 88, part 2 of 3 on frequency response.

**Source:** `[reference]`, assembled from standard control texts. Margins computed by `scripts/diagrams/control_theory.py`.
