---
id: a5fed056-e9d8-4b06-a2b0-0c0f26dea0f0
---

# Nonlinear Design 1: Describing Functions and Gain Scheduling

Lessons 87–88 could prove a limit cycle exists. When a loop with a relay or saturation does oscillate, what size will it be? A describing function predicts limit cycles caused by hard nonlinearities, and gain scheduling handles smooth ones.

## Before you start
<!-- bite: 0aee4055-fd09-45ea-994d-5f0e52c8cef4 -->

You should have read [[control-theory/87-limit-cycles-1|87 — Limit Cycles 1: Stable, Unstable and Semi-Stable]] and [[control-theory/48-nyquist-1|48 — Nyquist 1: The Nyquist Criterion]].

After this lesson you will be able to:

1. say what a describing function is and the assumption it rests on;
2. compute the describing function of an ideal relay and use it to predict a limit cycle's size and frequency;
3. explain relay auto-tuning;
4. describe gain scheduling and its two caveats.

## Terms used in nonlinear design 1
<!-- bite: 7dff3a61-2d33-4a0c-a0ac-c3fc778a07cc -->

1. **Describing function $N(A)$**: This is also known as the **equivalent gain**. Feed the nonlinearity a sine of amplitude $A$, keep only the fundamental of its distorted output, and divide by $A$: the result (possibly complex) is the gain that sine "sees".
2. **Fundamental**: This is the component of a periodic wave at the input sine's own frequency — the first Fourier term. The describing-function method keeps it and discards the harmonics, trusting the linear part to filter them out.
3. **Ideal relay**: This is a switch whose output is $+M$ or $-M$ according to the sign of its input, with no in-between. Its describing function is $N(A) = 4M/(\pi A)$.

## More terms used in nonlinear design 1
<!-- bite: 0d856834-4c39-4d66-b701-d028bb44ed1e -->

4. **Ultimate gain and period**: These are, respectively, the loop gain $K_u$ and oscillation period $T_u$ at which a proportional loop reaches sustained oscillation (phase −180°). Relay auto-tuning measures both with one relay experiment.
5. **Gain scheduling**: This is also known as **scheduled linear control**. It designs a linear controller at several operating points and switches or interpolates between them using a measured **scheduling variable** (speed, load, altitude).

## What this lesson covers
<!-- bite: d61e538c-bae1-4722-b62c-a48750fd2d55 -->

Lessons 83 to 88 *analysed* nonlinear systems. Now we design for them, starting with the two tools engineers reach for most. The first predicts when a loop with a hard nonlinearity, like saturation or a relay, will oscillate on its own. The second is by far the most common way real nonlinear plants are controlled.

## Think of it like this
<!-- bite: 5d77277b-fe7b-43ce-92d3-15a84ffbb541 -->

A shop's thermostat clicks the heater fully on or fully off, nothing in between. The room temperature ends up swinging gently up and down around the setpoint for ever. A describing function predicts how big that swing is and how fast it goes, by pretending the on-off switch is an amplifier whose gain depends on how big the swing is.

**Where the analogy stops working.** The "gain" trick only works if the room smooths out the heater's sharp on-off pulses into something close to a smooth wave. If the plant doesn't smooth, the prediction is wrong.

## The describing function
<!-- bite: 4672e93c-cd9f-46d0-b255-9f87d464252a -->

Feed a nonlinearity a sine wave of amplitude $A$. The output is periodic but not sinusoidal. Keep only its **fundamental** (the first Fourier term, at the input's frequency), and divide by $A$. That ratio, possibly complex, is the **describing function** $N(A)$: an equivalent gain that depends on amplitude.

The assumption: the rest of the loop is **low-pass**, so the harmonics the nonlinearity creates get filtered out and only the fundamental comes back around. Most plants with enough roll-off satisfy it.

For an **ideal relay** switching between $+M$ and $-M$, the output is a square wave whose fundamental has amplitude $4M/\pi$, so

$$N(A) = \frac{4M}{\pi A}$$

Big inputs see a small gain; small inputs a large one. That's what makes relays oscillate.

## Seeing the relay's describing function
<!-- bite: a0e0297a-9ae6-4b9d-87c1-36be6121f5e8 -->

![An ideal relay with M = 1 taking a sine of amplitude 1 in and outputting a square wave of height 1 whose fundamental is a sine of amplitude 4/pi = 1.273, so N(1) = 1.273.](images/sweep-relay-df.svg)

A sine of amplitude 1 goes into an ideal relay (grey). Out comes a square wave of height 1 (purple). Its fundamental, the sine that best matches it, has amplitude $4/\pi = 1.273$ (orange). So $N(1) = 1.273/1 = 1.273$.

Feed in a sine of amplitude 2 and the relay still gives the same square wave, so the fundamental is still 1.273 and $N(2) = 0.637$. The output doesn't grow with the input, so the gain falls as $1/A$.

## Predicting a limit cycle
<!-- bite: cb438407-6a64-40e4-9e21-ba0ef6d87da2 -->

With the nonlinearity replaced by $N(A)$, the loop's characteristic equation is $1 + N(A)L(j\omega) = 0$, so a limit cycle can exist where

$$L(j\omega) = -\frac{1}{N(A)}$$

Plot $L(j\omega)$ (a Nyquist plot, lesson 48) and the curve $-1/N(A)$ on the same diagram: **each intersection is a predicted limit cycle**, giving its frequency from $L$ and its amplitude from $N$.

Worked: put an ideal relay with $M = 1$ in front of our loop $L = 1/(s(s+1)(s+2))$. For a relay, $-1/N(A) = -\pi A/4$, which runs along the negative real axis. $L(j\omega)$ crosses that axis at $-1/6$ when $\omega = \sqrt2$ (lesson 48). Setting $\pi A/4 = 1/6$:

$$A = \frac{4}{6\pi} = 0.212, \qquad \omega = 1.414 \text{ rad/s}$$

So the loop settles into an oscillation of amplitude 0.21 at 1.41 rad/s, a period of 4.44 s.

## Seeing the prediction tested
<!-- bite: 753a4053-b836-4703-b906-46b23423e86f -->

![Left: the Nyquist curve of L = 1/(s(s+1)(s+2)) crossing the negative real axis at -1/6 when omega = 1.414, where the relay's -1/N(A) line gives A = 0.212, and right: a simulation of the relay loop settling into an oscillation of amplitude 0.22 with period 4.55 s.](images/sweep-relay-cycle.svg)

On the left is the prediction: the Nyquist curve meets the relay's $-1/N(A)$ line at $-1/6$, giving $A = 0.212$ at $\omega = 1.414$. On the right is a simulation of the real relay loop. It settles into an oscillation of amplitude 0.22 and period 4.55 s.

The prediction was 0.21 and 4.44 s: within about 5%. The gap is the harmonics the describing function threw away. They aren't quite zero, because the loop's low-pass filtering isn't perfect.

## Relay auto-tuning
<!-- bite: 179bf88a-ebe8-4168-9538-af635593380d -->

Look at what just happened. The relay made the loop oscillate at exactly the frequency where $L$'s phase is −180°, and the amplitude told us $|L|$ there: $|L| = 1/N(A) = \pi A/(4M)$. Those are the two numbers Ziegler–Nichols needs (lesson 34): the ultimate gain is $K_u = 1/|L| = 4M/(\pi A)$, and the period is $T_u$.

So instead of turning a P controller up until the loop nearly goes unstable, **swap the controller for a relay for a minute, measure the oscillation, and compute the gains.** That's **relay auto-tuning** (Åström and Hägglund), and it's the "autotune" button on most industrial PID controllers. It's safe because the relay keeps the oscillation small and controlled.

Here: $K_u = 4/(\pi \times 0.212) = 6$ and $T_u = 4.44$ s, matching lesson 23's Routh result exactly.

## Other describing functions
<!-- bite: 98ba5a64-5a74-430d-b598-37a1257dc795 -->

1. **Saturation** with slope $k$ up to $\pm a$: for $A \le a$, $N = k$ (it's linear); for $A > a$, $N(A) = \dfrac{2k}{\pi}\left[\sin^{-1}\dfrac{a}{A} + \dfrac{a}{A}\sqrt{1 - \dfrac{a^2}{A^2}}\right]$, falling towards 0 as $A$ grows. For $k = 1$, $a = 1$, $A = 2$: $N = 0.609$.
2. **Dead zone** and **backlash** have their own formulas; backlash's is complex, because it delays the output, which is why gear play so often causes hunting.

And the crossing geometry also says whether the predicted cycle is stable (the amplitude returns after a nudge) or not. Remember: it's an approximation, good for the practical question "my loop is oscillating; why, how big, and how fast?"

## Gain scheduling
<!-- bite: ff37da1d-3e42-4a17-a6fb-46896579c33c -->

Now the most-used nonlinear technique of all. **Linearise the plant at several operating points, design a linear controller for each, and switch or interpolate between them using a measured variable.** That variable is the **scheduling variable**.

It's standard in aircraft (scheduled on speed and altitude, because a plane handles completely differently at 200 km/h and 900 km/h), in engine control (on speed and load), and in process plants. It's simple, it works, and it reuses everything from the linear lessons.

Back to lesson 10's car with real drag, $2.5v^2$: its linear drag is 50 N per m/s at 10 m/s but 100 at 20 m/s, so its time constant halves. A gain-scheduled cruise control keeps a table of PI gains against speed, so the loop behaves the same in town and on the motorway.

## Gain scheduling: the caveats
<!-- bite: 0a5b175b-181c-421b-a5dd-d1d3199ebaa0 -->

1. **Stability between the design points isn't guaranteed** by the designs at the points. Check in between, by simulation or analysis.
2. **The scheduling variable must change slowly** compared with the loop's dynamics. Schedule too fast and the switching itself can destabilise the loop.

Despite both, gain scheduling handles most real nonlinearity, and it should be the first thing you try. Lesson 98 covers the methods for when it isn't enough.

## Worked example 1: the saturation describing function at three amplitudes
<!-- bite: c9f369da-a8a5-4ebd-bb79-54db96285f20 -->

**Formula.** Saturation slope $k = 1$, limit $a = 1$: $N = 1$ for $A \le 1$; for $A > 1$, $N(A) = \frac{2}{\pi}\left[\sin^{-1}\frac{1}{A} + \frac{1}{A}\sqrt{1 - \frac{1}{A^2}}\right]$.

**Knowns:** $k = 1$, $a = 1$.

**Want:** $N(1)$, $N(2)$, $N(4)$ $= ?$

## Worked example 1 continued: 1, 0.609, 0.315
<!-- bite: e6eb680a-5635-46e4-ad5d-017267670b5c -->

**Put in the values:** $N(1) = \mathbf{1}$ (still linear at the limit). $N(2) = (2/\pi)[\sin^{-1}(1/2) + (1/2)\sqrt{3}/2] = \mathbf{0.609}$. $N(4) = (2/\pi)[\sin^{-1}(1/4) + (1/4)\sqrt{15}/4] = \mathbf{0.315}$. The gain the fundamental sees falls steadily once the sine outgrows the linear range — which is why saturating loops settle at a definite amplitude instead of growing for ever.

![The saturation describing function against amplitude: flat at 1 up to A equals 1, then 0.609 at A equals 2 and 0.315 at A equals 4.](images/ct-w34-64-sat-df.svg)

## Worked example 2: a bigger relay, M = 3
<!-- bite: 6ad8eff0-a129-4c67-aca9-ba570c13bd69 -->

**Formula.** Balance: $L(j\omega) = -1/N(A)$ with $N(A) = 4M/(\pi A)$ for a relay; the locus $L = 1/(s(s+1)(s+2))$ crosses the negative real axis at $-1/6$ when $\omega = \sqrt{2}$.

**Knowns:** relay height $M = 3$; crossing $-1/6$ at $\omega = 1.414$ rad/s.

**Want:** $A$, the period, and $K_u$ by relay auto-tuning $= ?$

## Worked example 2 continued: amplitude 0.637, ultimate gain 6
<!-- bite: 73bb2706-bfc4-40c4-8506-10ce802d08d9 -->

**Put in the values:** $1/N(A) = \pi A/(4M) = 1/6$ gives $A = 4M/(6\pi) = 12/(6\pi) = \mathbf{0.637}$, at period $2\pi/\sqrt{2} = \mathbf{4.44}$ **s**. Relay auto-tuning reads the same experiment backwards: $K_u = 4M/(\pi A) = \mathbf{6}$, $T_u = 4.44$ s — exactly lesson 23's Routh result for this loop, measured here without pushing the loop unstable.

![The Nyquist locus of 1 over s(s plus 1)(s plus 2) crossing the negative real axis at -1/6, where a relay of height 3 predicts amplitude 0.637.](images/ct-w34-64-relay-m3.svg)

## Worked example 3: interpolating a gain schedule
<!-- bite: 8987110c-fac1-490c-9ef8-bf5cf84ebcbf -->

**Formula.** Linear interpolation in the scheduling variable $v$: gain$(v)$ = gain$(v_1)$ + $\frac{v - v_1}{v_2 - v_1}$(gain$(v_2)$ − gain$(v_1)$).

**Knowns:** at $v = 10$ m/s: $K_p = 8$, $K_i = 2$. At $v = 20$ m/s: $K_p = 12$, $K_i = 5$.

**Want:** both gains at $v = 15$ m/s $= ?$

## Worked example 3 continued: midway gains for a midway speed
<!-- bite: 05ae5593-9d7f-4b6b-99ba-35b537f55ea0 -->

**Put in the values:** $15$ is halfway between $10$ and $20$, so $K_p(15) = 8 + \tfrac12(12-8) = \mathbf{10}$ and $K_i(15) = 2 + \tfrac12(5-2) = \mathbf{3.5}$. (The lesson body's car is the motivation: its linearised drag doubles from 50 to 100 N per m/s between 10 and 20 m/s, so one fixed PI pair cannot behave the same at both speeds.) Interpolation is the simple choice; the caveat bite's warning applies — the interpolated loop itself must still be checked.

![Scheduled proportional and integral gains against speed: design points at 10 and 20 metres per second with the interpolated midpoint gains Kp equals 10 and Ki equals 3.5 at 15 marked.](images/ct-w34-64-gain-schedule.svg)

## Common pitfalls
<!-- bite: afe7f828-c0b3-4063-830a-8661a024d2d5 -->

1. **Using a describing function on a plant with no roll-off.** The harmonics don't get filtered and the prediction fails.
2. **Forgetting the minus sign in $-1/N(A)$.** The intersection is with $-1/N$, not $N$.
3. **Scheduling on a fast-changing variable.** It must vary slowly relative to the loop.
4. **Designing only at the ends of the operating range.** Check the points in between.

## Common pitfalls continued: describing and scheduling
<!-- bite: 0a70fe10-2a72-4231-a4d2-bb5478d846db -->

5. **Ignoring a complex $N(A)$.** Backlash (gear play) shifts phase as well as gain, so its $-1/N(A)$ curve is not on the real axis; forcing a real-axis reading misses the hunting it causes.
6. **Interpolating in the wrong variable.** The schedule must use the _same_ measured variable the linearisations were taken at (speed, in worked example 3). Scheduling on a correlated proxy silently moves every design point.

## Limits: filtered harmonics and checked midpoints
<!-- bite: 06d3391f-082f-4adb-9dc8-6d4889fd9b6c -->

- **The low-pass assumption is load-bearing.** Describing-function predictions stand or fall with the linear part filtering harmonics (quiz question 5). On a resonant or lightly damped plant, expect the measured amplitude to differ — worked example 2's loop agrees to ~5% in simulation, and worse plants agree worse.
- **Gain scheduling has no automatic between-points guarantee.** Designs at the table's corners say nothing rigorous midway; simulate or analyse the interpolated controllers too, and keep the scheduling variable slow relative to the loop.

## Check your understanding
<!-- bite: 8ca9bb3b-8fac-41b4-9137-57510169b858 -->

Try each one before you open the answer.

1. <!-- q: exact id="4c2e9b71" answer="0.42441" sigfigs="3" -->
   A relay switching between $\pm2$ drives the loop $L = 1/(s(s+1)(s+2))$, whose Nyquist plot crosses the negative real axis at $-1/6$. Using $\pi A/(4M) = 1/6$, what is the oscillation amplitude $A$?

   <details><summary>Answer</summary>

   $A = 4M/(6\pi) = 8/(6\pi) = 0.424$. Doubling the relay output doubles the amplitude.

   </details>

2. <!-- q: exact id="b8f3d016" answer="1.2732" sigfigs="3" -->
   What is the describing function $N(A) = 4M/(\pi A)$ of a relay with $M = 1$ at $A = 1$?

   <details><summary>Answer</summary>

   $4/\pi = 1.27$.

   </details>

3. <!-- q: mcq id="1a5d7c48" -->
   Relay auto-tuning measures a loop's oscillation with a relay in place of the controller. Which two numbers does it give?

   - [x] The ultimate gain $K_u$ and the oscillation period $T_u$
   - [ ] The plant's DC gain and dead time
   - [ ] The phase margin and gain margin
   - [ ] The time constant and damping ratio

   <details><summary>Answer</summary>

   $K_u = 4M/(\pi A)$ and $T_u$, exactly what Ziegler–Nichols tuning needs.

   </details>

4. <!-- q: mcq id="e70c3b92" -->
   A flight controller is gain-scheduled on airspeed. Which is the main risk?

   - [ ] Airspeed is too hard to measure
   - [x] Stability between the design speeds isn't guaranteed, and fast airspeed changes can destabilise the switching
   - [ ] The linear designs can't use PID
   - [ ] Gain scheduling only works for first-order plants

   <details><summary>Answer</summary>

   Those are the two caveats: check between the design points, and schedule on a variable that changes slowly relative to the loop.

   </details>

5. <!-- q: open id="5d91a6e3" -->
   What assumption does the describing-function method make about the rest of the loop, and why is it needed?

   <details><summary>Answer</summary>

   That the linear part is low-pass. The nonlinearity turns a sine into a distorted wave full of harmonics; the method keeps only the fundamental, which is accurate only if the linear part filters the harmonics out before they come back around the loop.

   </details>

## Check your understanding: worked problems
<!-- bite: 0ef0613c-8450-4818-993e-39f79c2e27ef -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="3878d41a" answer="0.8488" sigfigs="3" -->
   A relay with $M = 4$ drives $L = 1/(s(s+1)(s+2))$ (crossing $-1/6$). Using $\pi A/(4M) = 1/6$, what amplitude $A$ is predicted?

   <details><summary>Answer</summary>

   $A = 4M/(6\pi) = 16/(6\pi) = \mathbf{0.849}$.

   </details>

2. <!-- q: exact id="f590add1" answer="0.4165" sigfigs="3" -->
   For a saturation with slope 1 and limit 1, what is $N(3)$?

   <details><summary>Answer</summary>

   $N(3) = (2/\pi)[\sin^{-1}(1/3) + (1/3)\sqrt{1-1/9}] = (2/\pi)(0.3398 + 0.3143) = \mathbf{0.416}$.

   </details>

3. <!-- q: exact id="9d43bd1a" answer="4" -->
   A schedule gives $K_i = 2$ at $v = 10$ m/s and $K_i = 6$ at $v = 20$ m/s. Interpolating linearly, what is $K_i$ at $v = 15$ m/s?

   <details><summary>Answer</summary>

   Halfway: $2 + \tfrac12(6-2) = \mathbf{4}$.

   </details>

4. <!-- q: sketch id="fe3b51dd" -->
   Sketch the Nyquist locus of $L = 1/(s(s+1)(s+2))$ and mark the relay balance point for $M = 3$. What amplitude and frequency does it give?

   <details><summary>Answer</summary>

   ![Answer sketch: the locus crossing the negative real axis at -1/6 at omega 1.41, where a relay of height 3 predicts amplitude 0.637.](images/ct-w34-64-relay-m3.svg)

   What to check:
   - The crossing is at $-1/6$, $\omega = \sqrt{2} \approx 1.41$ rad/s.
   - Balance $\pi A/(4M) = 1/6$ with $M = 3$ gives $A = 0.637$.
   - Period $2\pi/\omega \approx 4.44$ s.

   </details>

## Before moving on
<!-- bite: 117e9ff0-26ab-4954-a37e-af85082f92db -->

You can predict a limit cycle with a describing function and explain gain scheduling. **Next:** [[control-theory/98-nonlinear-design-2|98 — Nonlinear Design 2: Feedback Linearisation, Sliding Mode and Adaptive Control]].

## Related
<!-- bite: c7cfdf6c-9eec-42a9-95e4-e4ba6570c793 -->

- Previous: [[control-theory/96-envelope-methods|96 — Envelope Methods]] — the same balance, first met as amplitude prediction.
- [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]: Ziegler–Nichols, which relay auto-tuning feeds.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 261216ff-71ca-439d-b405-4f9d2ef77d9d -->

**Level:** Advanced. **Covers:** the describing function, the relay's $N(A)$, predicting a limit cycle on our running loop, relay auto-tuning, saturation's describing function, and gain scheduling with its caveats.

**Where it sits:** lesson 97 of 105, part 1 of 2 on nonlinear design.

**Source:** `[reference]`, assembled from standard control texts. Numbers checked in `scripts/diagrams/control_theory.py`.
