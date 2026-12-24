---
id: f5052a3e-497e-428a-9923-c4dc34277e66
---

# Time Response 1: First-Order Systems

**Time response is how a system's output moves over time after its input changes.**

## Before you start
<!-- bite: 3a9da9d1-04fa-4064-a60c-52ae1d136eb3 -->

You should have read [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]], and know the standard first-order form $K/(\tau s + 1)$ and second-order form with $\omega_n$ and $\zeta$.

After this lesson you will be able to:

1. sketch a first-order step response from its time constant, and give its settling time;
2. say what $\omega_n$ and $\zeta$ each do, and name the four kinds of second-order response;
3. read speed and damping off a pole's position in the s-plane;
4. calculate overshoot, peak time, rise time and settling time from $\zeta$ and $\omega_n$.

## What time response is
<!-- bite: f77706f9-ea16-4df5-a8e5-50e14f9a1ba0 -->

You can now get a transfer function from any graph. What does it actually do over time when its input steps? When you set the air conditioner to a new temperature, how fast the room gets there, and whether it overshoots, is the room's **time response**. Engineers test it with a **step**: change the input suddenly from one value to another and hold it, then watch the output.

[[control-theory/10-modelling-8|Lesson 10]] showed that most plants are first order (like the car's speed) or second order (like its suspension). This lesson shows what each one's step response looks like, and gives the handful of numbers engineers write in a specification.

## Think of it like this
<!-- bite: 4a42caf5-1be7-43ed-99fc-1f3a3996b0cf -->

Push a heavy shopping trolley with a steady force. It speeds up quickly at first, then more and more slowly, until drag balances your push. That's first order: it creeps up to its final value and never passes it.

Now push down on a car's bonnet and let go. It bounces up, past where it rests, back down, and settles. That's second order: it can overshoot and wobble, and how much depends on its shock absorbers.

**Where the analogy stops working.** A trolley and a bonnet each have one obvious behaviour. A second-order system can be tuned to anything from a lazy creep to wild bouncing, depending on one number, the damping ratio.

## Terms used in time response
<!-- bite: 9c529ceb-f4de-4b8a-8f81-6597e8205330 -->

1. **Time constant $\tau$**: This is how many seconds a first-order system needs to cover about 63% of its final change. A bigger $\tau$ is a slower system.
2. **Settling time $t_s$**: This is how long until the response stays within a chosen band of its final value, usually 2% or 5%. Say which band you mean.
3. **Overshoot $M_p$**: This is how far past the final value the response peaks, written as a fraction of that final value. A first-order system has none.
4. **Peak time $t_p$** and **rise time $t_r$**: Peak time is when the highest point occurs; rise time is the time to climb most of the way, here from 10% to 90%.
5. **Damped frequency $\omega_d$**: This is the frequency of the wobble you actually see. It is slower than the natural frequency $\omega_n$, because $\omega_d = \omega_n\sqrt{1-\zeta^2}$.

## First-order systems
<!-- bite: fec105cf-33dd-44de-9157-6477742377c9 -->

A first-order plant $G(s) = K/(\tau s + 1)$, given a step of size 1, responds with:

$$y(t) = K\left(1 - e^{-t/\tau}\right)$$

In words: it starts at zero, moves fastest at the start, and closes the remaining gap by the same fraction in every time constant. After one $\tau$ it has covered 63% of the way, after two 86%, after three 95%, after four 98%.

## The car's first-order response
<!-- bite: b0f08734-ec78-48ae-a377-0f41dd3badb4 -->

Our car has $\tau = 20$ s. Step the engine force to 1000 N and the speed climbs towards 20 m/s: 12.6 m/s at 20 s, 19.6 m/s at 80 s.

![The car's speed after a step of 1000 newtons, rising towards 20 metres per second, reaching 63 percent at 20 seconds, 86 percent at 40, 95 percent at 60 and 98 percent at 80.](images/ct-first-order.svg)

Remember this one: **settling time ≈ $4\tau$**. A first-order system can never overshoot, which is why heaters and simple circuits are so calm, and so slow.

## Worked example 1: a first-order step, with fresh numbers
<!-- bite: 867a06da-f4cf-4aec-ab7f-83d5ddf9915c -->

**Formula.** For $G(s) = K/(\tau s + 1)$ under a unit step, $y(t) = K(1 - e^{-t/\tau})$; settling time is about $4\tau$.

**Knowns:** $K = 3$, $\tau = 4$ s, unit step.

**Want:** $y(4)$, $y(12)$ and the settling time $= ?$

## Worked example 1 continued: a first-order step, with fresh numbers
<!-- bite: 3a8baa22-c64b-4777-a727-8682b7784fe1 -->

**Put in the values.** At one time constant, $y(4) = 3(1 - e^{-1}) = 3 \times 0.632 = \mathbf{1.90}$. At three, $y(12) = 3(1 - e^{-3}) = 3 \times 0.950 = \mathbf{2.85}$. Settling: $4\tau = \mathbf{16}$ s, where it is within 2% of 3. The plain case first: no overshoot is possible at any $K$ or $\tau$.

![Step response of 3 over (4s plus 1) rising to 3, passing 1.90 at 4 seconds and 2.85 at 12 seconds.](images/ct-w30-14-we1-first.svg)

## Forced and natural response
<!-- bite: bc01ef7d-9757-4cac-983e-baa9132567e6 -->

Every step response has two parts. Take $T(s) = \dfrac{s + 2}{s + 5}$, with a zero at $-2$ and a pole at $-5$. With a unit step, partial fractions give

$$C(s) = \frac{s + 2}{s(s + 5)} = \frac{0.4}{s} + \frac{0.6}{s + 5} \quad\Longrightarrow\quad c(t) = 0.4 + 0.6e^{-5t}$$

The constant 0.4 comes from the input's pole at $s = 0$: the **forced** (steady-state) response. The decaying term comes from the system's own pole at $-5$: the **natural** (transient) response. Poles decide the natural response's shape; zeros and the input decide how much of each term appears.

## Worked example 2: forced and natural parts, split by hand
<!-- bite: 46632bcd-02e2-401a-9d3c-b6e2cfdce6eb -->

**Formula.** With a unit step, $C(s) = G(s)/s$ splits by partial fractions into a $1/s$ term (forced, from the input pole) and pole terms (natural).

**Knowns:** $T(s) = (s + 3)/(s + 6)$, unit step, so $C(s) = (s + 3)/[s(s + 6)]$.

**Want:** the two terms, and $c(t) = ?$

## Worked example 2 continued: forced and natural parts, split by hand
<!-- bite: e732ab44-7162-4eb8-9461-5ee4a723cdeb -->

**Put in the values.** Cover-up: the $1/s$ coefficient is $(0 + 3)/(0 + 6) = 0.5$; the $1/(s + 6)$ coefficient is $(-6 + 3)/(-6) = 0.5$. So $C(s) = 0.5/s + 0.5/(s + 6)$ and $c(t) = \mathbf{0.5 + 0.5e^{-6t}}$. This is the slip-friendly case: the output *starts* at 1.0 and falls to 0.5, because the zero at $-3$ lets it jump at $t = 0$ before the pole at $-6$ takes over.

![Step response of (s plus 3) over (s plus 6), starting at 1 and falling to the forced value 0.5 as the natural term dies away.](images/ct-w30-14-we2-forced.svg)

## Reading a first-order step response
<!-- bite: 687cc1d9-0b09-4b3d-8932-9f9c0b84b2e0 -->

The test: a first-order system $K/(Ts + 1)$ is stepped, and its output settles at 0.72. So $K = 0.72$. The time constant is when the output reaches 63.2% of that: $0.632 \times 0.72 = 0.455$, which the plot shows at $T = 0.13$ s. Then the settling time is $4T = 0.52$ s, and the transfer function is $\dfrac{0.72}{0.13s + 1} = \dfrac{5.54}{s + 7.69}$.

## Worked example 3: reading a model off a first-order plot
<!-- bite: 935214a3-e31c-4d9f-8f58-f529dee3fdd7 -->

**Formula.** Settled value is $K$; the time constant is where the curve reaches 63.2% of $K$; $G(s) = K/(\tau s + 1)$.

**Knowns:** a plotted step response settles at 6 and reaches $0.632 \times 6 = 3.79$ at $t = 2.5$ s.

**Want:** $K$, $\tau$, the transfer function and settling time $= ?$

## Worked example 3 continued: reading a model off a first-order plot
<!-- bite: 382f82b8-cd7c-4f53-84cf-362c6d533bc0 -->

**Put in the values.** $K = \mathbf{6}$. That 63.2% point is one time constant in, so $\tau = \mathbf{2.5}$ s. Hence $G(s) = 6/(2.5s + 1) = \mathbf{2.4/(s + 0.4)}$, and settling time $4\tau = \mathbf{10}$ s. Reading the 63% point *from the start of the rise* matters here only because there is no dead time; [[control-theory/22-time-response-4|lesson 22]] adds one.

![A first-order step response settling at 6, passing 3.79 at 2.5 seconds, which reads off a time constant of 2.5 seconds.](images/ct-w30-14-we5-read.svg)

## Check your understanding
<!-- bite: d6ac3cd7-12ae-4c42-9ea3-eb36a8170b32 -->

Try each one before you open the answer.

1. <!-- q: exact id="4e8a1f60" answer="20" -->
   An oven heats like a first-order system with time constant 5 minutes. Roughly how many minutes until it settles within 2%?

   <details><summary>Answer</summary>

   $4\tau = 20$ minutes.

   </details>

2. <!-- q: exact id="b7d3c290" answer="0.9502" sigfigs="2" -->
   A first-order system with time constant 3 s gets a step at $t = 0$. What fraction of its final value has it reached at $t = 9$ s?

   <details><summary>Answer</summary>

   Three time constants: $1 - e^{-3} = 0.950$, so 95%.

   </details>

## Check your understanding: worked problems
<!-- bite: 09d60ca2-98ec-419b-b3da-fa08d61730d2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="793d8b77" answer="3.1606" sigfigs="3" -->
   A first-order system has $K = 5$ and $\tau = 2$ s. After a unit step, what is $y$ at $t = 2$ s?

   <details><summary>Answer</summary>

   $y(2) = 5(1 - e^{-1}) = 5 \times 0.632 = \mathbf{3.16}$ — one time constant in, 63.2% of the way.

   </details>

## Before moving on
<!-- bite: 300bcf5a-66f1-4a63-98a5-659285081730 -->

You can sketch a first-order step response, split it into forced and natural parts, and read $K$ and $\tau$ off a plot. **Next:** [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]], because most loops you'll tune behave like second-order systems, which can overshoot and ring.

## Related
<!-- bite: 2dbbfc8a-c94d-4f8f-b8ba-8f10a98bfd64 -->
- Previous: [[control-theory/18-signal-flow-graphs-3|18 — Signal Flow Graphs 3: Mason's Gain Formula, Worked]] — where these transfer functions were read off.

- [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]]: where poles come from.
- [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]]: moving poles on purpose.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: c2a9dba6-bb84-4850-b8d3-97855e90082d -->

**Level:** Intermediate. **Covers:** How a first-order system responds to a step, the time constant, and reading a model off a plot.

**Where it sits:** lesson 19 of 122, part 1 of 4 on time response.

**Source:** `[reference]` and the author's course notes (A. M. Hussein, *Control Engineering*, Benha University, chapter 7). Diagrams and numbers from `scripts/diagrams/control_theory.py`.

The new worked examples are pictured with `ct-w30-14-` images from `scripts/diagrams/control_wave30.py`, which asserts every step-response number before drawing.
