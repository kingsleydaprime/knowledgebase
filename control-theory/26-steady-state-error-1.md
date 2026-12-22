---
id: 12f681af-d4ee-4fa9-95b6-ea44451e8b05
---

# Steady-State Error 1: Test Inputs and Error Constants

[[control-theory/25-stability-3|Lesson 25]] could design a loop that stays stable. But a stable loop can still settle in the wrong place — where exactly, and what decides it?

## Before you start
<!-- bite: bfa7513f-f81f-4ea6-9551-5e4615ece7c7 -->

You should have read [[control-theory/22-time-response-4|22 — Time Response 4: Reading a Step Test]], and know the final value theorem: $\lim_{t\to\infty}f(t) = \lim_{s\to0}sF(s)$ for a stable system. You should be able to check that a loop is stable ([[control-theory/24-stability-2|24 — Stability 2: Routh with the Gain Left In]]), because the final value theorem only works on a stable loop.

After this lesson you will be able to:

1. name the standard test inputs and their transforms;
2. compute the position, velocity and acceleration error constants $K_p$, $K_v$ and $K_a$;
3. find the steady-state error for a step, ramp or parabola from the system type;
4. choose a gain to meet a steady-state error specification.

## What steady-state error is
<!-- bite: 233103b9-5549-4326-abb2-3f37430416f5 -->

Does the output actually reach the reference? For a unity-feedback loop with loop gain $L(s)$, the error left once everything settles is

$$e_{ss} = \lim_{s\to 0} \frac{s\,R(s)}{1 + L(s)}$$

The answer depends on the loop's **type**: the number of integrators ($1/s$ factors) in $L(s)$. For a step of size 1, $R(s) = 1/s$, and the formula becomes $e_{ss} = 1/(1 + L(0))$. With no integrator, $L(0)$ is a finite number called the **position constant** $K_p$, and some error is always left.

## Seeing the gap
<!-- bite: e9403bc9-f633-4f15-ba80-3340bb82bd76 -->

![A unit step reference, dashed. With loop gain L = 2/(s + 1), no integrator, the output settles at 2/3, leaving an error of 1/3. With L = 2/(s(s + 1)), one integrator, the output wobbles but ends exactly at 1.](images/sweep-sse-type0-type1.svg)

Two loops given the same unit step. The orange one, $L = 2/(s + 1)$, has no integrator: $L(0) = 2$, so it stops $1/(1 + 2) = 1/3$ short, and stays there. The blue one, $L = 2/(s(s + 1))$, has an integrator: it wobbles on the way, but it ends exactly on the line. That one $1/s$ is the whole difference.

## Think of it like this
<!-- bite: cabc3eaf-f586-40f5-97e4-c52159be61db -->

Ask a friend to walk beside you. If you stand still, they can stop exactly next to you. If you walk steadily, a lazy friend lags a little behind, always the same distance. If you keep speeding up, they fall further and further behind. How far behind they end up depends on what you do (the input) and how quick they are to catch up (the system).

**Where the analogy stops working.** A friend can decide to try harder. A control loop's ability to keep up is fixed by its structure: specifically, by how many integrators it contains.

## Terms used in steady-state error
<!-- bite: aa022bb3-1eac-4281-9a48-550db41d0a64 -->

1. **Steady-state error $e_{ss}$**: This is the gap left between reference and output once the response has settled. It is defined only for a stable loop.
2. **System type**: This is the number of integrators, meaning poles at the origin, in the loop transfer function $L(s)$. Each one removes steady-state error for one more kind of input.
3. **Position constant $K_p$**: This is $L(0)$, the loop gain at steady state. A unit step then leaves $e_{ss} = 1/(1 + K_p)$.
4. **Velocity constant $K_v$** and **acceleration constant $K_a$**: These are the finite limits $\lim sL(s)$ and $\lim s^2L(s)$. A unit ramp leaves $1/K_v$; a unit parabola leaves $1/K_a$.
5. **Final value theorem**: This is the rule $\lim_{t\to\infty} f(t) = \lim_{s\to 0} sF(s)$. It needs every closed-loop pole in the left half plane, or it returns a meaningless number.

## Test inputs
<!-- bite: 25f55ea1-d6b2-478c-95fc-df840f6a54db -->

Real inputs are messy, so systems are judged on simple **test signals**:

1. **Step**, $r(t) = 1$, $R(s) = 1/s$: a sudden change of setpoint.
2. **Ramp**, $r(t) = t$, $R(s) = 1/s^2$: a steadily moving target, like tracking a satellite.
3. **Parabola**, $r(t) = \tfrac12t^2$, $R(s) = 1/s^3$: a steadily accelerating target.
4. **Impulse**, $R(s) = 1$: a sudden shock. **Sinusoid**: used in frequency response ([[control-theory/43-frequency-response-1|lesson 43]]).

The response to any of them has two parts: the **natural (transient)** part, which dies away if the system is stable, and the **forced (steady-state)** part, which remains. This lesson is about the forced part.

## The car's missing 1.82 m/s
<!-- bite: 41ce72c1-ca51-4e8b-9450-5abf74375777 -->

Now the cruise control. The loop gain is the controller times the plant: $L(s) = 500 \times 1/(1000s + 50)$. There's no integrator, so it is type 0, and

$$K_p = L(0) = 500/50 = 10, \qquad e_{ss} = \frac{1}{1 + 10} = \frac{1}{11}$$

For a 20 m/s reference that's $20/11 = 1.82$ m/s short: exactly the 18.18 m/s from [[control-theory/01-what-control-theory-is-1|lesson 01]].

![The cruise control under proportional control, rising from rest towards 18.18 metres per second and staying there, 1.82 metres per second below the 20 metre per second reference.](images/ct-car-offset.svg)

Raising the gain shrinks the gap but never removes it: with gain 5000, $K_p = 100$ and the car is still 0.2 m/s short. To remove it, the loop needs an integrator.

## Worked example 1: a position constant and a scaled step
<!-- bite: 5bacbbba-6658-4085-9523-162a27d8b499 -->

**Formula.** Type 0: $K_p = L(0)$, and a step of size $A$ leaves $e_{ss} = A/(1 + K_p)$.

**Knowns:** $G(s) = 40/(s + 4)$ with unity feedback, so $L = G$.

**Want:** $K_p$, and $e_{ss}$ for a unit step and for a step of 5 $= ?$

## Worked example 1 continued: a position constant and a scaled step
<!-- bite: 8102fd89-7357-49c4-adc3-c62613919ded -->

**Put in the values.** $K_p = 40/4 = \mathbf{10}$. Unit step: $e_{ss} = 1/11 = \mathbf{0.091}$ (output settles at 0.909). Step of 5: $e_{ss} = 5/11 = \mathbf{0.455}$ (settles at 4.545). Forgetting the input's size — pitfall 2 in the list below — understates the second answer fivefold.

![Step responses of the closed loop 40 over (s plus 44), a unit step settling at 0.909 and a step of 5 settling at 4.55.](images/ct-w30-18-we1-kp.svg)

## The integrator table
<!-- bite: e254a6cd-f1d3-4345-bf34-88918684c294 -->

How the error depends on type, for each kind of input:

| Type | Step | Ramp | Parabola |
| --- | --- | --- | --- |
| 0 (no integrator) | $1/(1+K_p)$ | ∞ | ∞ |
| 1 (one integrator) | **0** | $1/K_v$ | ∞ |
| 2 (two integrators) | **0** | **0** | $1/K_a$ |

Here $K_v = \lim_{s\to0} sL(s)$ and $K_a = \lim_{s\to0} s^2L(s)$.

In words: **each integrator in the loop removes the steady-state error for one more kind of input.** That is precisely why the **I** in PID kills the car's offset: it adds an integrator, making the loop type 1. → [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]]

And it doesn't matter where the integrator comes from. A motor's *position* loop is naturally type 1, because speed integrates into position, so a plain gain gives zero position error. A motor's *speed* loop, like our car, is type 0 and needs the I term.

## The three error constants
<!-- bite: 95197302-ba42-40a2-ac2e-007c6b43dfe5 -->

For a unity-feedback system with forward transfer function $G(s)$, the error is $E = R/(1 + G)$, and by the final value theorem

$$e_{ss} = \lim_{s\to0}\frac{sR(s)}{1 + G(s)}$$

Put in each test input and one constant appears each time:

1. **Step**: $e_{ss} = \dfrac{1}{1 + K_p}$, with the **position constant** $K_p = \lim_{s\to0}G(s)$.
2. **Ramp**: $e_{ss} = \dfrac{1}{K_v}$, with the **velocity constant** $K_v = \lim_{s\to0}sG(s)$.
3. **Parabola**: $e_{ss} = \dfrac{1}{K_a}$, with the **acceleration constant** $K_a = \lim_{s\to0}s^2G(s)$.

The **type** of the system is the number of poles of $G$ at the origin, $n$ in $G = K\prod(s + z_i)/\big(s^n\prod(s + p_j)\big)$. A type-0 system has a finite $K_p$ and $K_v = K_a = 0$; type 1 has $K_p = \infty$ and a finite $K_v$; type 2 has $K_p = K_v = \infty$ and a finite $K_a$. That's the table above, derived.

## Seeing one system under three inputs
<!-- bite: 95ac4871-914b-4a65-a963-1638d3f055b4 -->

![One type-1 system, G = 10/(s(s + 2)), K_v = 5, under the three test inputs: dashed red reference, blue output. Step: the error goes to 0. Ramp t: the output runs parallel, 0.2 behind. Parabola t²/2: the output falls further and further behind.](images/sweep-sse-three-inputs.svg)

One type-1 system, $G = 10/(s(s + 2))$, so $K_p = \infty$, $K_v = 10/2 = 5$ and $K_a = 0$. Under a step it ends exactly on the line. Under a ramp it settles into running parallel, a steady $1/K_v = 0.2$ behind. Under a parabola the gap keeps opening. That's the type-1 row of the table, one column per picture.

## Check your understanding
<!-- bite: aecd41c1-ae0f-4a5f-991b-0d26dd7778b7 -->

Try each one before you open the answer.

1. <!-- q: exact id="2c7f81e5" answer="0.2" accept="1/5|20%" -->
   A type-0 loop has $L(0) = 4$. What fraction of a unit step is left as steady-state error?

   <details><summary>Answer</summary>

   $1/(1 + 4) = 0.2$.

   </details>

2. <!-- q: open id="c09d6a3b" -->
   Why does a motor position loop need no I term to reach its target exactly, while a motor speed loop does?

   <details><summary>Answer</summary>

   Position is the integral of speed, so the position loop already contains an integrator: it is type 1 and has zero steady-state error to a step. The speed loop has no natural integrator, so it is type 0 and keeps an offset unless the controller adds one.

   </details>

## Check your understanding: worked problems
<!-- bite: c64ff55f-7304-43a9-8e8f-bc01ff17ffd8 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="1136a5bb" answer="0.142857" sigfigs="3" -->
   $G(s) = 36/(s + 6)$ with unity feedback (type 0). What is the steady-state error to a unit step?

   <details><summary>Answer</summary>

   $K_p = 36/6 = 6$, so $e_{ss} = 1/(1 + 6) = 1/7 = \mathbf{0.143}$.

   </details>

## Before moving on
<!-- bite: 595e4f3d-e671-4228-9551-ca7a883d6586 -->

You can name a loop's type and read the error constants off its open-loop transfer function. **Next:** [[control-theory/27-steady-state-error-2|27 — Steady-State Error 2: Error Constants Worked and Designing a Gain]], which works the ramp and parabola cases and turns an error limit into a gain.

## Related
<!-- bite: e746495b-e29c-4143-ae41-26d95b8c1e1b -->
- Previous: [[control-theory/25-stability-3|25 — Stability 3: Routh's Special Cases and Stability Design]] — the stability check every error formula here assumes first.

- [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]]: the I term that adds an integrator.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 760065d5-33c2-4c75-8996-5e64bc3f37b9 -->

**Level:** Intermediate. **Covers:** The error left once a response settles, the three test inputs, and how the number of integrators decides it.

**Where it sits:** lesson 26 of 122, part 1 of 4 on steady-state error.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapters 7 (introduction) and 8 (sections 1 to 3, example 1); gain design after N. S. Nise. Numbers checked in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-18-` images from `scripts/diagrams/control_wave30.py`, which asserts every $K_p$, $K_v$, $K_a$ and designed gain before drawing.
