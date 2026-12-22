---
id: db499012-db77-472f-9aae-a9c3a1d256c0
---

# Modelling 9: Thermal Systems

A heated block warming up and a tank filling up obey the same first-order lag as an RC circuit — only the units change.

## Before you start
<!-- bite: b5388258-1fc2-462e-9191-99ee4f8a1376 -->

You should have read [[control-theory/04-modelling-2|04 — Modelling 2: Poles and Zeros]] (balance law to transfer function), [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]] (impedances and the force–voltage style analogies), and [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]] (linearising about an operating point, needed for orifice outflow below).

After this lesson you will be able to:

1. write the energy balance for a lumped thermal body and find its transfer function $\Delta T/P$;
2. combine thermal paths in parallel and in series, and say what each does to the time constant;
3. write the volume balance for a tank, with a linear resistance and with a square-root orifice outflow;
4. linearise an orifice tank about an operating level and use the small-signal model honestly.

## What this lesson covers
<!-- bite: f46551cf-9543-44b4-8d44-f8658d2367e2 -->

[[control-theory/03-modelling-1|Lesson 03]] to [[control-theory/10-modelling-8|lesson 10]] modelled cars, circuits, suspensions and motors. Two big families of plant are still missing: things that heat up and cool down, and things that fill and drain. They matter because process control — the chemical plant, the air conditioner, the water tank — is mostly thermal and fluid, and because their equations are the first-order lag of [[control-theory/10-modelling-8|lesson 10]] wearing different units. Nothing new needs inventing: a balance law, a storage term, a resistance, and the same transform as [[control-theory/03-modelling-1|lesson 03]].

## Think of it like this
<!-- bite: 1a4033dc-5d3b-40cf-9e55-207eca0f80cc -->

Fill a bucket from a tap with the plug hole open. At first the level rises fast; as it rises, more water escapes through the hole, so the rise slows; eventually inflow and outflow match and the level stops. A hot metal block on a cold bench does the same dance: heater power in, heat leaking away in proportion to how hot it is, temperature rising fast at first and then levelling off where the leak carries away everything the heater supplies.

**Where the analogy stops working.** A real hole's outflow grows with the square root of the level, not in proportion to it, and a real hot body rarely has one temperature — the side near the heater is hotter than the side near the bench. Those two wrinkles (nonlinear outflow, and lumping) are exactly what the limits bite at the end is about.

## Terms used in thermal and fluid systems
<!-- bite: 648a4da0-9757-46bd-b74e-8296a3e8edb8 -->

1. **Thermal resistance $R_{th}$**: This is also known as the **thermal resistivity** in some texts. It is how many kelvin of temperature difference one watt of heat flow needs, in K/W. A thick insulation layer has a large one; a copper strap has a small one.
2. **Thermal capacitance $C_{th}$**: This is how many joules of stored heat one kelvin of temperature rise needs, in J/K. A big steel block has a large one; a thin sensor tip has almost none.
3. **Heat flow**: This is the power moving from hot to cold, in watts, written $\dot{Q}$. In words first: heat flow is the temperature difference divided by the thermal resistance.

## More terms used in thermal and fluid systems
<!-- bite: dabb34a3-c064-4df9-90fa-7c546af1421f -->

Three more terms the balances below use:

4. **Fluid resistance $R_f$**: This is how many units of level one unit of volume flow needs, in s/m² for metres and cubic metres per second. A narrow outlet pipe has a large one.
5. **Operating point**: This is the steady level, temperature or flow around which a nonlinear plant is linearised ([[control-theory/10-modelling-8|lesson 10]]). Small-signal models live there and nowhere else.
6. **Lumped model**: This is a model that treats a body as having _one_ temperature (or a tank as having _one_ level). It is a deliberate simplification, good when the body conducts heat well enough to stay nearly uniform.

## One lag, three domains
<!-- bite: 54147ec9-e141-4bd7-a999-a55b0ab99ca9 -->

Here is the whole lesson in one picture. Each domain stores something — charge, heat, volume — leaks it through a resistance, and follows the same equation:

$$\text{storage} \times \frac{d(\text{state})}{dt} = \text{inflow} - \frac{\text{state} - \text{reference}}{R}$$

## Seeing the three domains
<!-- bite: 843ab28b-d6a6-4515-9eb3-efe37119aaea -->

![One first-order lag in three domains, all with a 100 second time constant. Left, electrical: a source drives R equals 2 ohm into C equals 50 farad. Middle, thermal: power P heats a body of capacitance Cth equals 250 joules per kelvin leaking to ambient through Rth equals 0.4 kelvin per watt. Right, fluid: inflow qi fills a tank of area A equals 20 square metres draining through a resistance Rf equals 5. Temperature, level and voltage all obey the same equation in their own units.](images/sweep-w29-08-analogy.svg)

## One lag, three domains: the mapping
<!-- bite: 18a3b7bc-0295-4ebd-9181-a784ae696a2b -->

The mapping, term by term:

1. **State**: capacitor voltage $V$ ↔ temperature $T$ ↔ tank level $h$.
2. **Inflow**: current $I$ ↔ heater power $P$ ↔ inflow $\dot{q}_i$.
3. **Resistance**: $R$ ↔ $R_{th}$ ↔ $R_f$.
4. **Storage**: capacitance $C$ ↔ thermal capacitance $C_{th}$ ↔ tank area $A$ (a wide tank needs more volume per metre of level, exactly as a big capacitor needs more charge per volt).

So each one transforms to the standard first-order form of [[control-theory/10-modelling-8|lesson 10]], with time constant the product of storage and resistance: $\tau = RC = R_{th}C_{th} = AR_f$.

## Thermal systems: the energy balance
<!-- bite: c57a2727-1e1e-42c5-a3ea-64f67c7ad3c3 -->

In words first: heat stored in the body changes by what arrives minus what leaks away. With the body at one lumped temperature $T$, ambient at $T_a$, heater power $P$ in, and leak $(T - T_a)/R_{th}$ out:

$$C_{th}\frac{dT}{dt} = P - \frac{T - T_a}{R_{th}}$$

Write the temperature _rise_ above ambient, $\Delta T = T - T_a$, and the balance is $C_{th}\Delta\dot{T} + \Delta T/R_{th} = P$. Transforming from steady ambient, starting at ambient:

$$\frac{\Delta T(s)}{P(s)} = \frac{R_{th}}{\tau s + 1}, \qquad \tau = R_{th}C_{th}$$

Steady rise is $P \times R_{th}$ (the $s = 0$ value), reached with the familiar 63%-in-one-$\tau$ approach of [[control-theory/10-modelling-8|lesson 10]]. Odd as it sounds, this is a _low-pass filter_: slow power changes pass through to temperature, fast ripples are absorbed by $C_{th}$.

## Seeing the thermal balance
<!-- bite: 7b8b9f9a-4c0e-4c6c-8e32-819f5d13fc09 -->

![The thermal balance as a circuit: power P flows into a node of thermal capacitance Cth equals 250, the node temperature T rises above ambient, and heat leaks to ambient through Rth equals 0.4. Stored heat is Cth times the temperature rise.](images/sweep-w29-08-thermal-circuit.svg)

## Worked example 1: a heated block warming up
<!-- bite: d4b111ed-a3ab-440b-810e-4b8594066510 -->

**Formula.** $\tau = R_{th}C_{th}$; steady rise $= P \cdot R_{th}$; rise at time $t$ after a power step $= PR_{th}(1 - e^{-t/\tau})$.

**Knowns:** a steel block with $C_{th} = 250$ J/K in ambient air at 25 °C, heater $P = 200$ W switched on at $t = 0$, leak resistance $R_{th} = 0.4$ K/W.

**Want:** $\tau$, the steady temperature rise, and the rise at 100 s and 300 s $= ?$

## Worked example 1 continued: a heated block warming up
<!-- bite: 78f791f7-9c62-41ac-bdc4-b7c4903fd4ec -->


**Put in the values:** $\tau = 0.4 \times 250 = \mathbf{100}$ s. Steady rise $= 200 \times 0.4 = \mathbf{80}$ K, i.e. 105 °C absolute. At 100 s: $80(1 - e^{-1}) = \mathbf{50.6}$ K. At 300 s: $80(1 - e^{-3}) = \mathbf{76.0}$ K. The transfer function is $\Delta T/P = 0.4/(100s + 1)$ K/W — [[control-theory/05-modelling-3|lesson 05]]'s RC low-pass with the units swapped.

![A heated block: 200 watts in, thermal capacitance 250 joules per kelvin, leaking to 25 degree ambient through 0.4 kelvin per watt. The temperature rise follows 80 times (1 minus exp(-t/100)): 50.6 degrees at 100 seconds, 76.0 degrees at 300 seconds, heading for 80 degrees, 105 degrees absolute.](images/sweep-w29-08-thermal-step.svg)

## Worked example 2: two leak paths in parallel
<!-- bite: b0e7ad2b-30a8-4c1e-9d8d-e646e4f2a069 -->

**Formula.** Parallel thermal resistances combine like parallel electrical resistors: $R_{eq} = \dfrac{R_1R_2}{R_1 + R_2}$ (conductances add). Then $\tau = R_{eq}C_{th}$ as before.

**Knowns:** the same block ($C_{th} = 250$ J/K, $P = 200$ W), but heat now leaks through the insulation ($R_1 = 0.5$ K/W) _and_ through the mounting bolts ($R_2 = 1.5$ K/W) at the same time.

**Want:** $R_{eq}$, $\tau$, and the new steady rise $= ?$

## Worked example 2 continued: two leak paths in parallel
<!-- bite: 1e4ebc84-be4b-4853-b2eb-734d8d56ca9b -->


**Put in the values:** $R_{eq} = (0.5 \times 1.5)/(0.5 + 1.5) = 0.75/2 = \mathbf{0.375}$ K/W — less than either path alone, because the heat has two doors out. $\tau = 0.375 \times 250 = \mathbf{93.8}$ s, and the steady rise falls to $200 \times 0.375 = \mathbf{75}$ K. The slip to avoid is the series rule: adding $0.5 + 1.5 = 2.0$ K/W would predict a 400 K rise. Series paths (heat crossing insulation _then_ a wall, in turn) genuinely add; parallel paths combine by reciprocals, here just as in [[control-theory/05-modelling-3|lesson 05]].

![One heated node losing heat to ambient through two parallel paths, R1 equals 0.5 and R2 equals 1.5 kelvin per watt. Parallel resistances combine as Req equals R1 R2 over (R1 plus R2), 0.375 kelvin per watt. With Cth equals 250 the time constant is 93.8 seconds, and a 200 watt heater settles 75 degrees above ambient.](images/sweep-w29-08-thermal-parallel.svg)

## Check your understanding
<!-- bite: 219f35dd-12ea-41b2-835b-76bf2b0b345e -->

Try each one before you open the answer.

1. <!-- q: mcq id="10cc810c" -->
   In the analogy of this lesson, tank area $A$ plays the part of which electrical quantity?

   - [ ] Resistance $R$, because both cause level (voltage) drops
   - [x] Capacitance $C$, because both store more per unit state in a bigger store
   - [ ] Current, because both are flows
   - [ ] Voltage, because both are the state variable

   <details><summary>Answer</summary>

   Capacitance. $A$ is the storage term: volume stored per metre of level, as $C$ is charge stored per volt — which is why $\tau = AR_f$ mirrors $\tau = RC$.

   </details>

2. <!-- q: exact id="4cfcc8f1" answer="200" -->
   A thermal body has $R_{th} = 0.5$ K/W and $C_{th} = 400$ J/K. What is its time constant, in seconds?

   <details><summary>Answer</summary>

   $\tau = R_{th}C_{th} = 0.5 \times 400 = \mathbf{200}$ s.

   </details>

## Check your understanding: worked problems
<!-- bite: 9586baff-1bd3-4f59-aacc-a6679ee4cef7 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="55d4e899" answer="90" -->
   A heater of 150 W warms a body leaking to ambient through $R_{th} = 0.6$ K/W. What is the steady temperature rise, in kelvin?

   <details><summary>Answer</summary>

   $\Delta T_{ss} = PR_{th} = 150 \times 0.6 = \mathbf{90}$ K.

   </details>

2. <!-- q: exact id="642f4c47" answer="0.75" sigfigs="2" -->
   Two thermal leak paths, 1 K/W and 3 K/W, connect the same body to ambient in parallel. What is the equivalent resistance, in K/W?

   <details><summary>Answer</summary>

   $R_{eq} = (1 \times 3)/(1 + 3) = 3/4 = \mathbf{0.75}$ K/W.

   </details>

3. <!-- q: mcq id="df4ac668" -->
   $R_{th} = 0.4$ K/W and $C_{th} = 250$ J/K. Which statement about $\tau$ is right?

   - [ ] 100 minutes, because thermal time constants are slow
   - [ ] 0.0016 s, from $0.4/250$
   - [x] 100 s, because (K/W)(J/K) is seconds and $0.4 \times 250 = 100$
   - [ ] 625 s, because $250/0.4 = 625$

   <details><summary>Answer</summary>

   100 s. $\tau$ is the _product_ $R_{th}C_{th}$ and its units cancel to seconds; the 625 s option is the quotient, which is not a time constant of anything here.

   </details>

## Before moving on
<!-- bite: 1748277e-7d67-464a-9dfd-64f9ef0205c9 -->

You can write the energy balance of a heated body and read its time constant. **Next:** [[control-theory/12-modelling-10|12 — Modelling 10: Fluid Systems]], which uses the same lag for tanks and pipes, where the outlet is often curved and has to be linearised.

## Related
<!-- bite: a7264423-626d-46cb-bd88-ea2c1d395567 -->

- Previous: [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]] — worked example 4 here is its linearisation recipe applied to an orifice.
- [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]]: the RC lag this lesson renames twice.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: cb3e8950-475d-4684-b985-5c895a638414 -->

**Level:** Intermediate. **Covers:** Thermal resistance and capacitance, and the same first-order lag in heat, fluid and electrical systems.

**Where it sits:** lesson 11 of 122, part 9 of 10 on modelling, between linearisation (07) and block diagrams (09).

Planned from the SSG 435 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_sweep.py`; the runnable check was extracted and run with the output shown.
