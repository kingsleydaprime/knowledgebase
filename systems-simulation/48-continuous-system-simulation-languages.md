---
id: 517eceee-85df-41ee-bb48-b9c4a574db66
---

# Continuous System Simulation Languages

**Continuous system simulation languages step state equations for you with integrator blocks, so the modeller doesn't write Euler or RK4 loops by hand.**

## Before you start
<!-- bite: f5b46e14-97aa-4804-8a5e-906d5b8e7f02 -->

You should have read [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]] for Euler, RK4 and step‑size stability, and [[systems-simulation/05-modelling-2|05 — Modelling 2]] for state equations. The mathematics ODE lessons are still planned ([[mathematics/06-calculus/05-ode/01-what-differential-equations-are|What Differential Equations Are]] is a stub), so this lesson sticks to the one first‑order equation it steps.

After this lesson you will be able to:

1. describe a continuous model at language level: derivative computations feeding integrator blocks at a fixed step;
2. hand‑step a tank state equation at two step sizes and judge both against the exact solution;
3. trace a hybrid crossing where a discrete event changes the continuous equation.

## What continuous system simulation languages are
<!-- bite: 00b2d1cb-fcb5-4a51-b29e-33a6114a6c3d -->

[[systems-simulation/47-simulating-continuous-systems|Lesson 47]] stepped Euler and RK4 by hand. But what language-level machinery steps a continuous model for you? CSMP (Continuous System Modeling Program) is the classic name, with Simulink‑style block‑diagram environments its modern relatives in this subject's tool list ([[systems-simulation/07-types-and-components-of-simulation-models|lesson 07]]). At paradigm level their pattern is uniform: you state each derivative $dy/dt = f(y, t)$, an **integrator block** advances the state by **fixed steps** of a chosen size $h$, outputs feed back into the derivatives, and the language manages the stepping, stability watch and plotting. This lesson teaches that pattern honestly on numbers already asserted in [[systems-simulation/47-simulating-continuous-systems|lesson 47]]. No such language is installed in this vault and none is run here — no syntax, menu or version claim is made anywhere below; the runnable evidence is a small Python Euler stepper, framed and labelled as a hand‑simulation of the same stepping the language paradigm performs.

## Think of it like this
<!-- bite: 1c496e25-dcc8-49ed-8920-e9bdb3be5400 -->

Think of a player piano with the roll made of arithmetic. The roll says, at every note position, how hard each pedal should be pressed; the piano does not compose, it only advances the roll by one fixed notch at a time and presses accordingly. Feed it a roll whose markings change too fast for the notch spacing and the music smears, however good the piano is.

A continuous language is that piano: derivative statements are the roll, integrator blocks are the notches, and the step $h$ is the notch spacing you must choose with the dynamics in mind. **Where the analogy stops working.** A piano roll is fixed before playing, while a state equation's derivative is recomputed from the live state at every step — feedback, not a script — which is why a bad $h$ can diverge instead of merely smearing ([[systems-simulation/47-simulating-continuous-systems|lesson 47]]).

## Terms used in continuous simulation languages
<!-- bite: 406c65a7-e38c-46da-8c79-57a4cbb28d6a -->

1. **CSMP:** This is the classic Continuous System Modeling Program named in this lesson's brief, the ancestor paradigm for integrator‑block continuous languages.
2. **Integrator block:** This is the language element advancing a state by fixed steps, $y_{next} = y + h \cdot f(y)$ in Euler's form.
3. **Derivative computation:** This is the statement or sub‑diagram evaluating $f(y, t)$ from current states and inputs at each step.
4. **Fixed step $h$:** This is the integrator's constant stride, chosen against the state's time scales ([[systems-simulation/47-simulating-continuous-systems|lesson 47]]).

## Terms used in continuous simulation languages: coupling
<!-- bite: 6d00db3e-14f7-4927-b7ff-4987b8604ff4 -->

5. **Feedback:** This is the output state feeding back into the derivative computation, closing the loop in the diagram below.
6. **Hybrid model:** This is a continuous model coupled to discrete events, such as a level crossing a threshold switching a pump on (worked example 3).

## The language pattern: derivatives into integrators
<!-- bite: 1b7a2a06-60e5-47ab-893f-3d737c814889 -->

1. **State the derivative for each state**, as in [[systems-simulation/05-modelling-2|lesson 05]]: for the tank below, $dy/dt = -0.5y$.
2. **Integrate it:** the integrator block holds $y$ and advances it by $h$ each step from the current derivative.
3. **Feed back and output:** the new $y$ re‑enters the derivative computation, and outputs are plotted as trajectories.
4. **Choose $h$ deliberately:** [[systems-simulation/47-simulating-continuous-systems|lesson 47]] showed $h$ too large destroying a run outright; the language makes that choice explicit, it does not remove it.

## Worked example 1: the tank in integrator form
<!-- bite: 78f7ead5-2467-45c6-9bcd-1e856a912650 -->

**Formula.** State equation $dy/dt = -0.5y$ (time constant $2$), $y(0) = 10$, Euler stepping $y_{next} = y + h(-0.5y)$ — the integrator block's arithmetic at paradigm level.

**Knowns:** $h = 0.5$. **Want:** $y$ at $t = 0.5$, $1.0$, $1.5$ against exact $10e^{-t/2}$ $=?$

## Worked example 1 continued: three fixed steps
<!-- bite: 624858fb-c3cc-4d41-b7f6-a6ff4cbb90eb -->

**Put in the values:**

1. Slope at $10$: $-5$; $y(0.5) = 10 + 0.5 \times (-5) = \mathbf{7.5}$.
2. Slope at $7.5$: $-3.75$; $y(1.0) = 7.5 - 1.875 = \mathbf{5.625}$.
3. Slope at $5.625$: $-2.8125$; $y(1.5) = 5.625 - 1.40625 = \mathbf{4.21875}$, against exact $10e^{-0.75} \approx \mathbf{4.7237}$.

Four tenths low after three steps: the starting slope in each step is steeper than the average slope over it, [[systems-simulation/47-simulating-continuous-systems|lesson 47]]'s Euler overshoot in mirror image.

## Seeing worked example 1
<!-- bite: ebdabf59-69eb-4952-86b7-63cfc8a5f9f6 -->

![A continuous model in CSMP-paradigm form: inputs feed a derivative computation f of y, an integrator block advances the state y by fixed steps, the output y over time is fed back into the derivative, and the fixed step h is the integrator parameter whose size lesson 47 showed can stabilise or ruin the run.](images/ss-46-csmp-blocks.svg)

![Euler stepping of the tank decay dy/dt equals minus 0.5y from y 10 with step 0.5: the stepped values 10, 7.5, 5.625 and 4.21875 at times 0, 0.5, 1.0 and 1.5 sit below the exact exponential, which is 4.72 at the last step.](images/ss-46-tank-steps.svg)

## Runnable check: the integrator in Python
<!-- bite: 50043139-6740-4a48-889b-8967be179574 -->

No continuous language is installed here. Instead, the integrator's Euler stepping is run in Python, and its output must match worked example 1. Save the code as `cont46_check.py` and run `python3 cont46_check.py`; the code is the next bite, its output the one after.

## Runnable check continued: the code
<!-- bite: c7a9a9e5-b2ec-4e38-99d6-c5de30be24c6 -->

```python
def f(y):
    return -0.5 * y

y = 10.0
h = 0.5
for step in range(4):
    print(f"t={step*h:.1f}: y = {y:.5f}")
    y += h * f(y)
```

## Runnable check continued: what it prints
<!-- bite: bdc56079-224b-44cf-9585-e99637e79ca0 -->

It prints:

```text
t=0.0: y = 10.00000
t=0.5: y = 7.50000
t=1.0: y = 5.62500
t=1.5: y = 4.21875
```

$10$, $7.5$, $5.625$, $4.21875$ — worked example 1's hand steps, produced by running code. The check verifies the stepping arithmetic a language's integrator block would perform; it claims nothing about CSMP or any other package's own execution.

## Worked example 2: the same tank, step too large
<!-- bite: 150ccf26-fd2b-4db1-a737-4caa337e4869 -->

**Formula.** The same integrator, $h = 2$ seconds — exactly one time constant.

**Knowns:** $y(0) = 10$, $dy/dt = -0.5y$. **Want:** $y(2)$ and $y(4)$ against exact $3.6788$ at $t = 2$ $=?$

## Worked example 2 continued: collapsed to zero
<!-- bite: 3483e144-10bb-4276-a6ca-50d53aae333c -->

**Put in the values:** slope at $10$ is $-5$, so $y(2) = 10 + 2 \times (-5) = \mathbf{0}$; slope at $0$ is $0$, so $y(4) = \mathbf{0}$ and stays there.

The tank empties instantly at the first step and nothing ever returns, while the exact level at $t = 2$ is $10e^{-1} \approx 3.68$. A language cannot rescue a step chosen equal to the time constant: $h$ must be small against the fastest dynamics it integrates ([[systems-simulation/47-simulating-continuous-systems|lesson 47]]'s stability rule, here at the boundary).

## Worked example 3: a pump switches the equation
<!-- bite: 36411211-9272-4192-9ddd-b78b51b50399 -->

**Formula.** Hybrid coupling: the continuous tank drains by $dy/dt = -0.5y$ until its level crosses the pump threshold $y = 5$, where a discrete event switches the pump on and changes the equation thereafter. Crossing time by interpolation between the worked‑example‑1 steps bracketing $5$: $t \approx 1.0 + 0.5 \times (5.625 - 5)/(5.625 - 4.21875) = 1 + 0.5 \times 0.4444 \approx \mathbf{1.22}$.

## Worked example 3 continued: the event changes the derivative
<!-- bite: 937f7474-db81-4e85-97c4-9ec8994da698 -->

**Put in the values:** stepped levels $5.625$ at $t = 1.0$ and $4.21875$ at $t = 1.5$ bracket the threshold $5$; interpolated crossing sits at about $t = \mathbf{1.22}$, where the discrete pump‑on event fires. From there the derivative is no longer $-0.5y$ alone — inflow joins it — so the stepped trajectory bends upward from the crossing. Continuous stepping found the level; a discrete event, detected between steps, changed the law. That two‑way hand‑off is hybrid modelling, and the crossing estimate is only as sharp as the step $h$ that bracketed it.

## Seeing worked example 3
<!-- bite: a36426dd-ccf7-444e-a4f8-f9c063a46cac -->

![A hybrid crossing trace: the tank level stepped by Euler falls from 10 through 5.625 at t 1.0 to 4.219 at t 1.5, crossing the pump threshold level 5 about t 1.22 by interpolation between the steps, where a discrete pump-on event fires and changes the continuous equation thereafter.](images/ss-46-hybrid-trace.svg)

## Common pitfalls
<!-- bite: d2becfb0-f438-4ea1-bcd8-bca79f80e750 -->

1. **Claiming a language run that never happened.** No continuous language is installed in this vault; the honest evidence is the labelled Python stepping and hand traces.
2. **Choosing h by runtime convenience.** Worked example 2's $h = 2$ collapsed the tank to zero in one step; the step belongs to the dynamics.
3. **Writing derivatives without initial conditions.** An integrator with no $y(0)$ has no trajectory to advance ([[systems-simulation/47-simulating-continuous-systems|lesson 47]]).
4. **Missing the crossing between steps.** Worked example 3's pump fires between steps; a language (or modeller) that only checks levels at step ends detects it late by up to a whole step.
5. **Treating the integrator as exact.** Every stepped value in worked examples 1–2 differs from the exact exponential; the block computes an approximation, beautifully formatted.
6. **Inventing language syntax.** This lesson teaches integrator‑block paradigm and stepping arithmetic only; no CSMP statement, Simulink block name or version detail is claimed.

## Limits: languages step, they do not absolve
<!-- bite: 37f0a930-e9f4-45d1-a1ca-4fe5d21048c9 -->

- **No continuous language is run in this lesson.** CSMP‑paradigm stepping is hand‑traced and Python‑checked; any real package's blocks, solver settings and syntax are outside what was executed here.
- **Fixed steps cap the honesty of crossings.** Worked example 3's pump time, $t \approx 1.22$, is interpolated between steps; a smaller $h$ brackets it tighter at linear cost.
- **Stability is the modeller's choice.** Worked example 2 collapses at $h$ equal to the time constant; the language faithfully integrates whatever step it is given.

## Check your understanding
<!-- bite: c5a8ba0b-9cdd-439c-94ee-f023ccdb910c -->

Try each one before you open the answer.

1. <!-- q: mcq id="72e52394" -->
   In the CSMP paradigm as traced here, what does an integrator block do with the derivative computation's output?

   - [ ] It differentiates the state one more time
   - [x] It advances the state by a fixed step $h$ using that derivative, then feeds the new state back
   - [ ] It converts the continuous model into a queue
   - [ ] It chooses the initial condition

   <details><summary>Answer</summary>

   It steps: $y_{next} = y + h \cdot f(y)$ in Euler's form (worked example 1), with the new $y$ fed back into the derivative at the next step.

   </details>

2. <!-- q: exact id="b39ff3f7" answer="7.5" -->
   Euler on $dy/dt = -0.5y$ with $h = 0.5$ from $y(0) = 10$: what is $y(0.5)$?

   <details><summary>Answer</summary>

   Slope at $10$ is $-5$, so $y(0.5) = 10 + 0.5 \times (-5) = \mathbf{7.5}$ (worked example 1).

   </details>

3. <!-- q: exact id="82c4e6c5" answer="4.21875" sigfigs="3" -->
   Same tank and step: what is $y(1.5)$?

   <details><summary>Answer</summary>

   Steps: $10 \to 7.5 \to 5.625 \to 5.625 - 0.5 \times 2.8125 = \mathbf{4.21875}$, against exact $10e^{-0.75} \approx 4.7237$ (worked example 1; the runnable check prints the same value).

   </details>

4. <!-- q: gap id="af7b816e" answers="fixed" -->
   In this paradigm the integrator advances by a ___ step $h$, chosen against the dynamics rather than by convenience.

   <details><summary>Answer</summary>

   Fixed step — worked example 2 shows the same integrator collapsing the tank when that fixed step equals the time constant.

   </details>

5. <!-- q: open id="52126778" -->
   This lesson is the subject's last. A reader asks what to do next, having finished [[systems-simulation/01-what-simulation-is|lesson 01]]–[[systems-simulation/48-continuous-system-simulation-languages|lesson 48]]. Answer honestly in two or three sentences, naming the testing step and the unrun software.

   <details><summary>Answer</summary>

   The lessons are complete: the next step is testing — work the [[systems-simulation/ssg-517-question-bank|question bank]] closed‑book, lesson by lesson. Two honest caveats travel with that work: CSMP‑style languages and the animation packages of [[systems-simulation/44-animating-simulation-models|lesson 44]]–[[systems-simulation/46-proof-animation|lesson 46]] were taught at paradigm level and never run in this vault, so any real enrolment starts by installing the actual software.

   </details>

## Check your understanding: worked problems
<!-- bite: 9f6c53fb-ebe8-4d5a-a31a-d47085b7a590 -->

Step first, then type the answer, on each calculable one.

1. <!-- q: exact id="2d94f28f" answer="0" -->
   Euler on the tank $dy/dt = -0.5y$ with $h = 2$ from $y(0) = 10$: what is $y(2)$?

   <details><summary>Answer</summary>

   Formula: $y(2) = 10 + 2 \times (-5) = \mathbf{0}$ — collapsed in one step, against exact $10e^{-1} \approx 3.6788$ (worked example 2).

   </details>

2. <!-- q: exact id="ddf8ef42" answer="1.22" sigfigs="3" -->
   Stepped tank levels are $5.625$ at $t = 1.0$ and $4.21875$ at $t = 1.5$, and a pump switches on at level $5$. By linear interpolation between the steps, at what time does the crossing occur?

   <details><summary>Answer</summary>

   Formula: fraction $= (5.625 - 5)/(5.625 - 4.21875) = 0.4444$ of the $0.5$ step, so $t \approx 1.0 + 0.2222 = \mathbf{1.22}$ (worked example 3).

   </details>

3. <!-- q: mcq id="6e0abef3" -->
   A continuous language is given a tank model with step $h$ equal to its time constant, and the level collapses to zero at the first step. Whose choice failed?

   - [ ] The integrator block's; languages should refuse such steps
   - [x] The modeller's: the fixed step was chosen against the dynamics, and the language faithfully stepped it
   - [ ] The derivative computation's; $f$ should have been larger
   - [ ] Nobody's; zero is the exact level at that time

   <details><summary>Answer</summary>

   The modeller's step choice: at $h = 2$ on a time constant of $2$, Euler gives $y = 0$ in one step against an exact $3.6788$ (worked example 2). Languages execute the step they are given; choosing it small against the dynamics is the modeller's job ([[systems-simulation/47-simulating-continuous-systems|lesson 47]]).

   </details>

4. <!-- q: open id="11db4af7" -->
   A report on this lesson says: "The tank model was run in CSMP and the pump switched on at $t = 1.22$." Rewrite the final clause honestly, naming what actually produced the $1.22$.

   <details><summary>Answer</summary>

   No CSMP (or other continuous language) was run here: the tank was Euler‑stepped by hand and in a labelled Python check ($10$, $7.5$, $5.625$, $4.21875$), and the $t \approx 1.22$ crossing was interpolated between those steps, so it is an estimate bracketed by the $0.5$ step, not a language's event detection.

   </details>

## Practice — independent task
<!-- bite: ed3c75ac-5162-41a4-a205-182697d36171 -->

Paper‑step first, then run the check, on the tank $dy/dt = -0.5y$ from $y(0) = 10$ with $h = 1$:

1. By hand: three Euler steps, showing each slope.
2. In Python: reuse the runnable check's loop with $h = 1.0$ and print each $t$ and $y$.

**Done when** both give $10$, $5$, $2.5$, $1.25$ at $t = 0, 1, 2, 3$ (exact $10$, $6.0653$, $3.6788$, $2.2313$ beside them), and you can state why this $h = 1$ run stays sane while worked example 2's $h = 2$ collapsed the level to zero in a single step.

## Before moving on
<!-- bite: d4cd3b55-03c0-4fab-8694-fdc4f559d115 -->

You can state a continuous model as derivatives feeding an integrator, step it at a defensible $h$, trace a hybrid crossing, and say plainly that no continuous language was run. This is the last lesson of the subject: there is no next lesson to hand off to. The honest next step is testing — work through the [[systems-simulation/ssg-517-question-bank|question bank]] closed‑book, lesson by lesson — and, for the packages taught here at paradigm level ([[systems-simulation/41-slx|lesson 41]]–[[systems-simulation/46-proof-animation|lesson 46]] and this one), installing the real software when a course requires it.

## Related
<!-- bite: 6041ba7b-0bf5-4ade-aa69-575b3d47295a -->

- Previous: [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]] — Euler, RK4 and step‑size stability hand‑stepped.
- [[systems-simulation/05-modelling-2|05 — Modelling 2]] — the state equations and validity ranges built on.
- [[mathematics/06-calculus/05-ode/01-what-differential-equations-are|What Differential Equations Are]]: planned mathematics lesson; this lesson recaps the first‑order need.
- [[systems-simulation/ssg-517-question-bank|SSG 418 and SSG 517 question bank]]: past questions mapped to their lessons.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 262d4406-018f-42af-a7fe-d8ce41252124 -->

Planned from the SSG 418 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.

Brought to standard on 2026-12-14: written in full from the stub — continuous‑system languages taught at integrator‑block paradigm level (CSMP named in the brief, no syntax or version claims), stepping the tank $dy/dt = -0.5y$ at $h = 0.5$ ($10$, $7.5$, $5.625$, $4.21875$) and at the collapsing $h = 2$, with a hybrid threshold crossing interpolated to $t \approx 1.22$, each pictured from `scripts/diagrams/systems_simulation.py` and the stepping run in a labelled Python check whose output is reproduced verbatim. No continuous language is installed or run anywhere in the lesson. The lesson closes the subject terminally — no invented Next past lesson 48; the stated next step is the question bank and testing. Stub `id` and About bite preserved verbatim; quizzes $9$ questions with a worked‑problems set; pitfalls $6$; Practice with a Done‑when trace.
