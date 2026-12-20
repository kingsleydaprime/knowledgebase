---
id: 9c9446b0-595b-40ba-ad06-422d8007489e
---

# Modelling 2: Mathematical Models From First Principles

Can physics write the model for us? A mathematical model is built from physical laws, as balances plus linking relations.

## Before you start
<!-- bite: 6da6ffd2-90d2-4aff-8fe5-fdab290bf97e -->

You should have read [[systems-simulation/04-modelling-1|04 — Modelling 1]].

After this lesson you will be able to:

1. state the fundamental axiom of mathematical modelling;
2. tell first-principles modelling from system identification, and explain a model's validity range;
3. build a simple model from a balance equation and a constitutive relation, and say what linearisation does.

## What a mathematical model is
<!-- bite: a149cfad-4bdc-46d4-9de9-6f8dbdcd4467 -->

Lesson 04 chose a model to fit a purpose. This lesson writes one down as equations. A **mathematical model** describes the properties of a system's parts and how they interact, using mathematical language. Most of this lesson comes from a process control chapter, so treat it as supporting material: learn the ideas, and don't expect heavy equations in a simulation exam.

## The fundamental axiom
<!-- bite: 4d67cc9a-2696-4d34-9d77-8c9fee131028 -->

The **fundamental axiom** of mathematical modelling, also called the modelling hypothesis, says: the model of a component describes its behaviour as an independent entity, plus how it is connected to the other components.

In plain words: you can take one component out, literally or in your head, study it on its own, and then plug it back in through its connections. That is what makes large models buildable piece by piece.

## Think of it like this
<!-- bite: 10926e0d-c89b-41a5-9d2e-073237541736 -->

Think of a bucket under a tap with a leak in the side. Turn the tap on and the level rises; pull the plug and it falls. How fast it changes is never a mystery: what pours in, minus what leaks out. A tank model is that bucket with numbers on the tap and the leak.

**Where the analogy stops working.** A bucket's leak usually runs faster when the bucket is fuller, so the outflow depends on the level itself. That link between level and leak is a constitutive relationship, and it is the second half of every model in this lesson.

## Terms used in mathematical modelling
<!-- bite: 8135515f-56cd-4eb7-8f92-6081ab54e6fd -->

1. **Across variable:** This is a variable measured between two points, such as the voltage across a resistor.
2. **Through variable:** This is a variable that passes through a component, such as the current through a resistor.
3. **Dissipater:** This is a two-terminal component that loses power, such as a resistor turning current into heat.
4. **Accumulator:** This is a component that stores energy and gives it back, such as a capacitor or a spring.
5. **Source:** This is also called a driver. Its variable is fixed whatever else happens, such as a battery holding its voltage.

## Terms used in mathematical modelling: the relationships
<!-- bite: f4a8adea-01c6-477b-b8aa-2288efab390a -->

6. **Flow balance:** This is a conservation law saying accumulation per unit time equals inflow minus outflow plus production.
7. **Constitutive relationship:** This is a static relation between variables, true at every instant, such as Ohm's law $V = IR$.
8. **First principles:** This is building a model by deriving it from physical laws.
9. **System identification:** This is building a model by measuring the real system and fitting a model to the data.
10. **Validity range:** This is the range of conditions over which a model can be trusted.
11. **Linearisation:** This is replacing a nonlinear equation by its first-order Taylor series about an operating point.

## Across and through variables
<!-- bite: 83a8361d-bb89-462d-a157-950063359697 -->

Many kinds of system share the same structure, with two kinds of variable.

| System | Across variable | Through variable |
| --- | --- | --- |
| Mechanical | Velocity | Force |
| Fluid | Pressure | Flow rate |
| Electrical | Voltage | Current |

An **across** variable is measured between two points (the voltage across a resistor). A **through** variable passes through a component (the current through it).

Two-terminal components then fall into three kinds:

1. **Dissipaters:** power is lost in them, such as a resistor turning current into heat.
2. **Delay types and accumulators:** they store energy and give it back, so over a long time no net power is lost, such as a capacitor or a spring.
3. **Sources or drivers:** their variable is fixed whatever else happens, such as a battery holding its voltage.

## First principles or system identification
<!-- bite: 48ee12ca-8df1-46b4-ba42-01b45f065787 -->

There are two ways to get a model:

1. **First principles:** derive it from physical laws, such as conservation of mass or Newton's laws.
2. **System identification:** measure the real system and fit a model to the data.

Often both are combined: the structure of the model comes from physics, and the uncertain numbers in it come from measurements.

**Every model has a limited validity range,** even one built on physical laws. A model from system identification is especially risky outside the range of the experiment that produced it. Lesson 33 calls this the model's bounds of validity.

## The two kinds of relationship
<!-- bite: 860c3694-8b87-4df8-afd0-675d388b0c7d -->

First-principles models use two kinds of relationship.

1. **Conservation laws.** A **flow balance** says: accumulation per unit time = inflow − outflow + production. An **effort balance** says: change per unit time = forcing − loading. Newton's laws and Kirchhoff's voltage law are effort balances.
2. **Constitutive relationships.** These are static relations between variables, true at every instant: Ohm's law, a valve's characteristic, Bernoulli's law, the ideal gas law.

## The procedure
<!-- bite: 85910fac-e3c4-42bb-8d09-2978161da19b -->

1. Write the balance equations.
2. Add constitutive relationships to link the variables.
3. Check the units: every added term must have the same unit, and both sides of each equation must match.

## Worked example 1: a tank, from its flow balance
<!-- bite: fc7e8b94-fc73-454e-84cb-6237909770e7 -->

**Formula.** Accumulation per unit time $=$ inflow $-$ outflow $+$ production, so $\dfrac{dV}{dt} = \text{inflow} - \text{outflow} + \text{production}$.

**Knowns:** inflow $18$ litres per minute, outflow $5$ litres per minute, production $0$. **Want:** $\dfrac{dV}{dt} = ?$

## Worked example 1 continued: the level rises by 13 a minute
<!-- bite: 5fcbb4c5-6668-42c6-8f54-32cf442a6e65 -->

**Put in the values:** $\dfrac{dV}{dt} = 18 - 5 + 0 = \mathbf{13\ \text{litres per minute}}$.

Meaning: the tank gains water, 13 litres every minute, so over 10 minutes it gains $13 \times 10 = 130$ litres. Nothing about the tank's shape was needed, because the balance is about amounts, not levels.

## Seeing worked example 1
<!-- bite: 840f65f8-ebde-4a08-bbae-5937d6f9c164 -->

![A tank balance: inflow of 18 litres per minute from the left and outflow of 5 litres per minute to the right, with no production, so the amount of water rises by 13 litres per minute.](images/ss-05-tank.svg)

## Worked example 2: an RC low-pass filter, with numbers
<!-- bite: de7c04d0-8a7a-4198-b32b-d2514b555460 -->

A resistor $R$ feeds a capacitor $C$. The input voltage is $u_{\text{in}}$ and the output, across the capacitor, is $u_{\text{out}}$.

**Formula.** First the balance $C\,du_{out}/dt = i$, then Ohm's law for the resistor, combined into $RC\,du_{out}/dt + u_{out} = u_{in}$.

**Knowns:** $R = 2000\ \Omega$, $C = 1000\ \mu\text{F} = 0.001\ \text{F}$, $u_{in} = 10\ \text{V}$, and at this instant $u_{out} = 4\ \text{V}$. **Want:** the time constant $RC = ?$, the current $i = ?$, and $du_{out}/dt = ?$

## Worked example 2 continued: balance, then Ohm's law
<!-- bite: f8d64fd4-b878-4e23-8d93-87da29012a87 -->

1. **Balance:** the current into the capacitor charges it, so $C\,\dfrac{du_{out}}{dt} = i$.
2. **Constitutive:** Ohm's law across the resistor gives $i = \dfrac{u_{in} - u_{out}}{R}$.
3. **Combine:** $RC\,\dfrac{du_{out}}{dt} + u_{out} = u_{in}$.

**Put in the values:** time constant $RC = 2000 \times 0.001 = \mathbf{2\ \text{seconds}}$, so $i = (10 - 4)/2000 = \mathbf{0.003\ \text{A}}$, and $du_{out}/dt = i/C = 0.003/0.001 = \mathbf{3\ \text{V/s}}$.

That is a first-order linear differential equation. The product $RC$ has the unit of time (seconds), so both sides are in volts, and the units check out.

## Seeing worked example 2
<!-- bite: f1e7f3fc-8d2d-427d-95b8-3f0b01b46ffd -->

![The RC low-pass filter of worked example 2: a 10 volt source feeds a 2000 ohm resistor and a 1000 microfarad capacitor, the output across the capacitor is 4 volts at this instant, the current is 3 milliamps, and the time constant is 2 seconds.](images/ss-05-rc-circuit-1.svg)

## Worked example 3: a second RC filter, different values
<!-- bite: 888651f7-c1d4-44df-a476-b818856afc07 -->

**Formula.** The same combined equation, $RC\,du_{out}/dt + u_{out} = u_{in}$.

**Knowns:** $R = 4700\ \Omega$, $C = 470\ \mu\text{F} = 0.00047\ \text{F}$, $u_{in} = 12\ \text{V}$, $u_{out} = 3\ \text{V}$ at this instant. **Want:** $RC = ?$, $i = ?$, $du_{out}/dt = ?$

## Worked example 3 continued: a slower filter, a smaller current
<!-- bite: 31168fd4-f49f-462e-a180-7c3022a14fe6 -->

**Put in the values:** $RC = 4700 \times 0.00047 = \mathbf{2.209\ \text{seconds}}$, a little slower than worked example 2.

$i = (12 - 3)/4700 = \mathbf{0.00191\ \text{A}}$ (about $1.91$ milliamps), and $du_{out}/dt = i/C = 0.00191/0.00047 \approx \mathbf{4.07\ \text{V/s}}$.

The method did not change; only the numbers did. That is the point of a model built from a balance plus a constitutive law.

## Seeing worked example 3
<!-- bite: e123f1fc-4169-42bb-b6c7-57f5880b59c0 -->

![The RC low-pass filter of worked example 3: a 12 volt source feeds a 4700 ohm resistor and a 470 microfarad capacitor, the output across the capacitor is 3 volts at this instant, the current is about 1.91 milliamps, and the time constant is 2.209 seconds.](images/ss-05-rc-circuit-2.svg)

## Linearisation
<!-- bite: 1763883b-d6a3-4059-94c8-6aac6ed37de0 -->

Real models are often nonlinear, which makes them hard to solve. If the system works near a known operating point, you can replace the nonlinear equation with a linear one using a **first-order Taylor series** about that point: keep the value and the slope, and drop the curvature.

If the system moves over a wide range, use several linear models, one for each part of the range. This is the validity range idea again: a linear model is only trusted near the point it was built around.

## Worked example 4: linearising $y = x^2$ at one point, then leaving it
<!-- bite: 38079e52-290b-4ae8-b4a5-78dc8740663f -->

**Formula.** First-order Taylor about an operating point: $y \approx y_0 + y'(x_0)(x - x_0)$, keeping the value and the slope, dropping the curvature.

**Knowns:** the curve $y = x^2$ at the operating point $x_0 = 2$, where $y_0 = 4$ and the slope is $2x_0 = 4$. **Want:** the linear value at $x = 2.1$ and at $x = 4$, against the exact values.

## Worked example 4 continued: close near the point, far away from it
<!-- bite: 675e94ad-a75d-49e1-b7e4-2a4457f7a304 -->

**Put in the values:** the linear model is $y \approx 4 + 4(x - 2)$.

1. **Near the point, $x = 2.1$:** linear $4 + 4(0.1) = \mathbf{4.4}$, exact $2.1^2 = \mathbf{4.41}$. Out by $0.01$: good enough.
2. **Far from the point, $x = 4$:** linear $4 + 4(2) = \mathbf{12}$, exact $4^2 = \mathbf{16}$. Out by $4$: the linear model has left its validity range.

## Seeing worked example 4
<!-- bite: 624c3429-c465-4ff2-809b-9cd736584f1b -->

![The curve y equals x squared with its tangent line at the operating point x equals 2: near the point the tangent value 4.4 at x equals 2.1 is close to the exact 4.41, but far away at x equals 4 the tangent gives 12 against the exact 16.](images/ss-05-linearisation.svg)

## Common pitfalls
<!-- bite: 00f42e81-b79c-4ae4-aedf-b3155f79e42c -->

1. **Skipping the unit check.** A term with the wrong unit is the fastest sign of a mistake.
2. **Using a fitted model outside its data.** A system-identification model knows nothing beyond the range it was measured on.
3. **Trusting a linear model far from its operating point.** Linearisation is local.
4. **Reversing the balance signs.** Accumulation is inflow minus outflow plus production; swapping the signs turns a filling tank into an emptying one on paper.
5. **Swapping across and through.** Voltage is across the resistor and current is through it; Ohm's law in the wrong direction gives a current with the wrong sign.
6. **Forgetting the microfarad conversion.** $1000\ \mu\text{F}$ is $0.001\ \text{F}$. Using $1000$ makes the time constant $RC$ a million times too large.

We now have models. Next lesson turns to *simulation* models specifically: the five types, and the components every simulation model is built from.

## Limits: balances are only as true as their links
<!-- bite: 053e93d0-331e-4bd6-952c-61d8a9d60664 -->

- **A balance is exact, its constitutive links may not be.** The tank balance always holds; a fitted valve curve inside it is only trusted over the range it was measured on.
- **Linearisation is local.** Worked example 4 is out by $0.01$ near its point and by $4$ far away, with the same straight line.
- **Units are the cheapest check.** If both sides of an equation do not carry the same unit, the model is wrong before any numbers go in.

## Check your understanding
<!-- bite: bb8b030c-b864-4ee1-9de8-bb1e135e4a7f -->

Try each one before you open the answer.

1. <!-- q: mcq id="89b32498" -->
   A tank gains 12 litres per minute from a pipe, loses 7 litres per minute through a drain, and produces nothing. By the flow balance, how fast does the water in it change?

   - [ ] It falls by 5 litres per minute
   - [x] It rises by 5 litres per minute
   - [ ] It rises by 19 litres per minute
   - [ ] It doesn't change

   <details><summary>Answer</summary>

   It rises by 5 litres per minute: accumulation = inflow − outflow + production = 12 − 7 + 0.

   </details>

2. <!-- q: exact id="be8743c3" answer="2" -->
   In an RC filter, R = 2,000 Ω and C = 1,000 µF (0.001 F). What is the time constant RC, in seconds?

   <details><summary>Answer</summary>

   2 seconds: 2,000 × 0.001. RC has the unit of time, which is what makes the equation $RC\,du_{out}/dt + u_{out} = u_{in}$ balance in volts.

   </details>

3. <!-- q: gap id="88abae73" answers="first principles|first-principles;system identification" -->
   A model derived from physical laws is built from ___. A model fitted to measurements of the real system comes from ___.

   <details><summary>Answer</summary>

   First principles, then system identification. Often both are combined: structure from physics, numbers from data.

   </details>

4. <!-- q: mcq id="f8c34d57" -->
   Which of these is a constitutive relationship rather than a conservation law?

   - [ ] Inflow − outflow = accumulation
   - [ ] Newton's second law as a force balance
   - [x] Ohm's law, $V = IR$
   - [ ] Kirchhoff's voltage law

   <details><summary>Answer</summary>

   Ohm's law, a static relation between voltage and current. The others are balances.

   </details>

5. <!-- q: open id="b18f6d83" -->
   A pump model was fitted to data measured between 20% and 60% of full speed. An engineer uses it to predict behaviour at 95%. What is wrong?

   <details><summary>Answer</summary>

   The model is being used outside its validity range. A system-identification model only describes the range it was measured on, and the pump may behave quite differently near full speed. Measure in that range, or build that part of the model from first principles.

   </details>

6. <!-- q: open id="013e9d0c" -->
   What does linearisation do, and when is it safe?

   <details><summary>Answer</summary>

   It replaces a nonlinear equation with a linear one using a first-order Taylor series about an operating point, keeping the value and slope and dropping the curvature. It is safe only near that point; over a wide range, use several linear models.

   </details>

## Check your understanding: worked problems
<!-- bite: 44a459a6-6014-44dc-bc03-3e9e755c29e9 -->

Formula first, then the values, on each one.

1. <!-- q: exact id="fde89a69" answer="-5" -->
   A tank gains 6 litres per minute from a pipe and loses 11 litres per minute through a drain, with no production. By the flow balance, at what rate does the amount of water change, in litres per minute? Give a negative answer if it falls.

   <details><summary>Answer</summary>

   Formula: accumulation $=$ inflow $-$ outflow $+$ production $= 6 - 11 + 0 = \mathbf{-5}$ litres per minute. The tank is emptying.

   </details>

2. <!-- q: exact id="28d27eb7" answer="2.244" sigfigs="3" -->
   In an RC filter, $R = 3300\ \Omega$ and $C = 680\ \mu\text{F}$ ($0.00068\ \text{F}$). What is the time constant $RC$, in seconds?

   <details><summary>Answer</summary>

   Formula: $RC = 3300 \times 0.00068 = \mathbf{2.244}$ seconds.

   </details>

3. <!-- q: exact id="284fb6be" answer="0.004" sigfigs="1" -->
   In an RC filter at one instant, $u_{in} = 9\ \text{V}$, $u_{out} = 3\ \text{V}$ and $R = 1500\ \Omega$. By Ohm's law across the resistor, what is the current $i$, in amps?

   <details><summary>Answer</summary>

   Formula: $i = (u_{in} - u_{out})/R = (9 - 3)/1500 = \mathbf{0.004}$ amps.

   </details>

4. <!-- q: exact id="7651e1ed" answer="10.2" sigfigs="3" -->
   The curve $y = x^2$ is linearised at the operating point $x_0 = 3$, where $y_0 = 9$ and the slope is $6$. What does the linear model give at $x = 3.2$?

   <details><summary>Answer</summary>

   Formula: $y \approx y_0 + 6(x - x_0) = 9 + 6(0.2) = \mathbf{10.2}$. The exact value is $3.2^2 = 10.24$, so near the point the linear model is close.

   </details>

## Before moving on
<!-- bite: 08bcb8b1-8783-4866-9555-39a2c7947e2e -->

You can state the fundamental axiom, build a small model from a balance and a constitutive relation, and say where a model can be trusted. **Next:** [[systems-simulation/06-types-and-components-of-simulation-models|06 — Types and Components of Simulation Models]].

**Optional detour:** [[systems-simulation/05a-models-of-technical-systems|05a — Optional: Models of Technical Systems]] builds second-order models: RLC circuits and a pendulum on a moving support.

## Related
<!-- bite: 72edd460-76d8-4c7e-a32e-a7e24dfbc8e7 -->

- Previous: [[systems-simulation/04-modelling-1|04 — Modelling 1]] — why we model, and how the purpose shapes the model.
- [[systems-simulation/index|Systems simulation map]]
- [[control-theory/index|Control Theory]]: where models like the RC filter are used to design controllers.

## About this lesson
<!-- bite: 8df019d9-94ed-4a3b-bf29-432cd58d611e -->

**Level:** Beginner to intermediate. **Covers:** the fundamental axiom, across and through variables, the three kinds of two-terminal component, first principles versus system identification, conservation and constitutive relations, the procedure, the RC filter and linearisation.

**Where it sits:** lesson 05 of 38, part 2 of 2 on modelling.

**Source:** the author's own SSG 418 and SSG 517 study notes, section C (from the process control chapter). The tank and pump examples are added for this lesson.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and two numbered terms lists, four formula-first worked examples (a tank flow balance, two RC filters with different values, and a linearisation traced near and far from its operating point) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 6 to 10 questions.
