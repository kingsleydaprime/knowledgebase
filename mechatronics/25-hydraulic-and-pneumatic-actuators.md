---
id: 5a22a9f5-0e96-4bec-addf-91c7c69a1632
---

# Hydraulic and Pneumatic Actuators

**Fluid power is pressure doing work through area: force $= pA$, speed $= Q/A$, and pump power $= \Delta p\,Q$ — in oil for muscle, in air for speed, with the same three divisions governing both.**

A solenoid pulls tens of newtons; a hydraulic cylinder at ten megapascals pushes fifty kilonewtons from a bore you can span with your hand. That is why heavy machinery moves hydraulically and factory automation moves pneumatically. This lesson sizes both with the same arithmetic: pressure on area for force, flow over area for speed, pressure times flow for power. Everything is paper calculation with teaching values — no pump runs and no cylinder strokes in this lesson — and every formula is stated in words before its symbols, as the standard requires.

## Before you start
<!-- bite: bb1d377f-152b-48af-8502-caa74b4a750e -->

You should know actuators in the mechatronic loop ([[mechatronics/04-examples-of-mechatronic-systems|Examples of Mechatronic Systems]]), force and area from school physics, and power as force × velocity ([[mechatronics/13-mechanical-system-elements|Mechanical System Elements]]). You need circle area, unit conversion between litres/minutes and $\text{m}^3/\text{s}$, and pascals.

After this lesson you will be able to:

1. calculate cylinder push and pull forces from pressure and bore/rod areas;
2. calculate piston speed and stroke time from flow and area;
3. calculate hydraulic pump power, and estimate a pneumatic cylinder's force and air use per stroke.

**Honesty box:** paper fluid power only. Pressures, flows and the air-consumption model are teaching values; a real design adds friction, pressure drops in valves and lines, and efficiency — named in the limits bite.

## What fluid actuators are
<!-- bite: 086ae57f-3e0e-4acc-a5c5-52fa2d397bad -->

A **cylinder** is a piston in a sealed barrel. Pump fluid behind the piston and pressure pushes it: force is pressure times the area it pushes on, nothing more mysterious. 
## Speed from flow
<!-- bite: 8ae1304d-4f02-4a5a-b0e3-08f96581527d -->

Open a valve to let fluid in on one side and out on the other, and flow rate divided by that same area sets piston speed. Change the pressure and you change force without changing the machine; change the flow and you change speed.

## Oil for muscle, air for pace
<!-- bite: c6832a22-5e31-4d67-bc78-44ff57cf8bde -->

**Hydraulics** uses oil — incompressible, so the piston is stiff and precise under load, at high pressure (megapascals). **Pneumatics** uses compressed air — compressible, so motion is springy and fast to exhaust, typically at a few bar, with air made by a compressor and metered by valves. Same cylinder idea, opposite personalities: oil for muscle, air for pace.

## Think of it like this
<!-- bite: bb76c106-2af7-45dc-868e-db87d1a09c1b -->

Think of pushing a bicycle pump with your thumb over the hole. The smaller the hole, the harder the same push feels to hold — force spread over area is pressure. Push the pump handle and air rushes: how fast the plunger moves depends on how much air you supply per second divided by the barrel's cross-section, like water filling a wide jug slower than a narrow bottle from the same tap. Hydraulics is that thumb, that jug, and a pump tireless enough to hold pressure all day.

**Where the analogy stops working.** Air springs back; oil (nearly) does not. A pneumatic cylinder under varying load speeds and slows as its air compresses, while the hydraulic one holds position like a solid rod. The formulas below share $pA$ and $Q/A$; the *feel* — stiffness, precision, exhaust noise — does not transfer between fluids.

## Terms used in fluid power
<!-- bite: b54a5723-4757-4423-bbad-9c1d9c45b005 -->

1. **Cylinder (actuator)**: this is a piston in a barrel, driven by fluid pressure on one face. Bore is its diameter; stroke is how far the piston travels.
2. **Pressure, $p$**: this is force per unit area, in pascals ($\text{Pa} = \text{N/m}^2$). Hydraulic systems work in megapascals (MPa); pneumatics in bar ($1\ \text{bar} = 10^5\ \text{Pa}$).
3. **Bore area**: this is the full piston face, $A = \pi d^2/4$ for bore diameter $d$. Push force uses this area.
4. **Annulus area**: this is the piston face minus the rod, $\pi(D^2 - d^2)/4$. Pull (retract) force uses this smaller area — the asymmetry of worked example 4.
5. **Flow rate, $Q$**: this is volume per time into the cylinder, in $\text{m}^3/\text{s}$ (or litres/minute, converted).

## More terms used in fluid power
<!-- bite: a1eb4188-50da-4d40-9835-bf6d1264b3a1 -->

6. **Pump power**: this is the hydraulic power delivered, $\Delta p \times Q$ in watts — pressure drop times flow. It is what the motor driving the pump must supply (before efficiency).
7. **Valve**: this is the gatekeeper that directs pressurised fluid to a cylinder side and exhaust/return on the other. Directional valves choose extend/retract; flow valves meter speed.
8. **Free air / normal litres**: this is air volume measured at atmospheric pressure, the billing unit for compressor capacity. A stroke consuming $0.62\ \text{L}$ at $7\ \text{bar}$ absolute uses about $4.4$ normal litres.

## Worked example 1: push force = pressure × area
<!-- bite: b143f1b3-c841-409e-ad25-6bdd0179bf0e -->

**Formula.** In words: pressure acting on the full piston face gives push force $F = pA$, with $A = \pi d^2/4$.

**Knowns:** bore $d = 80\ \text{mm}$, $p = 10\ \text{MPa} = 10^7\ \text{Pa}$. **Want:** $F = ?$

**Put in the values:** $A = \pi \times 0.080^2 / 4 = 5.03 \times 10^{-3}\ \text{m}^2$; $F = 10^7 \times 5.03 \times 10^{-3} = \mathbf{50.3\ \text{kN}}$. Five tonnes-force from an 80 mm bore — the entire sales pitch of hydraulics in one multiplication. The slip: using millimetres in $A$ unconverted inflates force a millionfold. Metres in area, pascals in pressure, newtons out.

![Worked example 1: 80 mm bore at 10 MPa: area 0.00503 square metres, push force 50.3 kilonewtons](images/logic-hyd-cyl.svg)

## Worked example 2: speed = flow / area (and stroke time)
<!-- bite: a8a090fc-9c01-4c63-8266-a65be6ff2357 -->

**Formula.** In words: the piston advances as fast as supplied volume fills its area, $v = Q/A$. Stroke time is stroke divided by speed (equivalently swept volume divided by $Q$).

**Knowns:** same cylinder ($A = 5.03 \times 10^{-3}\ \text{m}^2$), $Q = 30\ \text{L/min}$, stroke $500\ \text{mm}$. **Want:** $v$ and stroke time $= ?$

**Put in the values:** $Q = 30 \times 10^{-3} / 60 = 5.0 \times 10^{-4}\ \text{m}^3/\text{s}$; $v = 5.0 \times 10^{-4} / 5.03 \times 10^{-3} = \mathbf{0.099\ \text{m/s} \approx 0.10\ \text{m/s}}$; time $= 0.5 / 0.099 \approx \mathbf{5.0\ \text{s}}$. Double the flow and both double — speed is bought with pump size, which is the next example's bill.

![Worked example 2: at 30 litres per minute the 80 mm cylinder extends at about 0.10 metres per second, a 500 mm stroke in about 5 seconds](images/logic-hyd-vel.svg)

## Worked example 3: pump power = Δp × Q
<!-- bite: 0f2d6c2e-22c2-4892-9b65-c813753c4740 -->

**Formula.** In words: the pump works against the pressure drop at the flow rate, $P = \Delta p\,Q$ watts.

**Knowns:** $\Delta p = 16\ \text{MPa}$, $Q = 40\ \text{L/min}$. **Want:** $P = ?$

**Put in the values:** $Q = 40 \times 10^{-3} / 60 = 6.67 \times 10^{-4}\ \text{m}^3/\text{s}$; $P = 16 \times 10^6 \times 6.67 \times 10^{-4} = \mathbf{10.7\ \text{kW}}$. That is the fluid power; the motor must supply more after pump efficiency (worked problem 2's slip: forgetting efficiency undersizes the motor by exactly that factor).

![Worked example 3: pump power = pressure drop times flow = 16 MPa at 40 litres per minute = 10.7 kilowatts](images/logic-hyd-pump.svg)

## Worked example 4: retract force uses the annulus (asymmetry)
<!-- bite: 4d2530e7-ce22-44a0-b974-866e39df1e32 -->

**Formula.** Pull force uses the annulus: $F = p \times \pi(D^2 - d^2)/4$, $D$ bore, $d$ rod.

**Knowns:** $D = 80\ \text{mm}$, rod $d = 40\ \text{mm}$, $p = 10\ \text{MPa}$ (worked example 1's cylinder). **Want:** retract force $= ?$

**Put in the values:** annulus $= \pi(0.080^2 - 0.040^2)/4 = 3.77 \times 10^{-3}\ \text{m}^2$; $F = 10^7 \times 3.77 \times 10^{-3} = \mathbf{37.7\ \text{kN}}$ — three-quarters of the $50.3\ \text{kN}$ push. Cylinders push harder than they pull, always, because the rod steals area on the pull side. Sizing a pull job with the bore area is the slip this example exists to prevent.

## Seeing worked example 4
<!-- bite: ca5707d4-3ac7-4289-9d05-68c726117a3a -->

![Worked example 4: retract force on the annulus (80 mm bore, 40 mm rod) at 10 MPa is 37.7 kN, less than the 50.3 kN push](images/logic-hyd-retract.svg)

## Worked example 5: pneumatic force and air per stroke
<!-- bite: b88e2ac3-27b7-4696-9538-620be39b82ee -->

**Formula.** Same $F = pA$ with gauge pressure for the push (atmosphere pushes back on the reference side); air used per stroke $\approx$ swept volume $\times$ (absolute pressure / atmospheric pressure), the free-air equivalent.

**Knowns:** bore $63\ \text{mm}$, $6\ \text{bar}$ gauge (7 bar absolute), stroke $200\ \text{mm}$. **Want:** force and air per stroke $= ?$

**Put in the values:** $A = \pi \times 0.063^2/4 = 3.12 \times 10^{-3}\ \text{m}^2$; $F = 6 \times 10^5 \times 3.12 \times 10^{-3} = \mathbf{1.87\ \text{kN}}$; swept volume $= A \times 0.2 = 0.62\ \text{L}$; free air $\approx 0.62 \times 7/1 = \mathbf{4.4\ \text{normal litres}}$ per stroke. Pneumatics trades force (bar, not megapascals) for speed and cleanliness — and bills you for air by the compressed litre times the pressure ratio.

## Seeing worked example 5
<!-- bite: 9e3fc73a-60d5-4b46-8086-b153efd71f22 -->

![Worked example 5: pneumatic cylinder 63 mm bore at 6 bar gauge pushes 1.87 kN and uses about 4.4 normal litres per 200 mm stroke](images/logic-pneu-cycle.svg)

## Runnable check
<!-- bite: 15d2660a-71fb-4f2d-9fdb-ec75124b54f7 -->

The three divisions in one program. Save it as `fluid_power_check.py` and run `python3 fluid_power_check.py`:

```python
# fluid_power_check.py — run: python3 fluid_power_check.py
import math

def bore_area(d):
    return math.pi * d ** 2 / 4


def pump_kw(dp_pa, litres_per_min):
    return dp_pa * (litres_per_min / 1000 / 60) / 1000


print(round(bore_area(0.080) * 10e6 / 1000, 1))  # 50.3 kN at 10 MPa
print(round(pump_kw(16e6, 40), 1))               # 10.7 kW
print(round((30e-3 / 60) / bore_area(0.080), 3)) # 0.099 m/s at 30 L/min
```

You should see `50.3`, `10.7` and `0.099` (m/s, i.e. about $0.10\ \text{m/s}$ as in worked example 2).

## Common pitfalls and traps
<!-- bite: f6ec167c-ed3c-4575-a8d5-5188f4bff4ee -->

1. **Bore area for a pull job.** Retract uses the annulus (worked example 4). Push/pull asymmetry is geometry, not a defect.
2. **Litres/minute straight into metres/second.** $Q$ must become $\text{m}^3/\text{s}$ (÷1000, ÷60) before dividing by area in $\text{m}^2$.
3. **Gauge vs absolute confusion in air use.** Force uses gauge (net of atmosphere); free-air volume uses the absolute ratio (~7 at 6 bar gauge). Mixing them misstates both.
4. **Pump power without efficiency.** $\Delta p Q$ is fluid power out; motor input is larger by $1/\eta$. Undersized motors stall pumps.
5. **Ignoring valve pressure drop.** The cylinder sees less than pump pressure once flow passes valves and lines — especially at high $Q$. Datasheet pressure at the cylinder ports governs.
6. **Assuming air is stiff.** Pneumatic cylinders accelerate/slow with load as air compresses. Position holding under varying load is hydraulics' home ground.

## Limits: ideal fluid power
<!-- bite: 272feba6-f9bb-4644-a5a8-4df71646cc5c -->

- **Friction and drops omitted.** Seal friction, line losses and valve drops eat into $pA$ and $Q/A$ in real circuits; the formulas give the ideal cylinder's capability, to be derated by the component datasheets.
- **Air model is approximate.** Free-air per stroke here ignores dead volume (ports, tubing) and exhaust-side pressure. It is a compressor-sizing estimate (teaching model), not a custody measurement.
- **Pressure ratings are ceilings.** Cylinders, hoses and valves carry maximum pressures; $F = pA$ tempts you to raise $p$ until something else in the circuit objects. The weakest rated part sets the working pressure.
- **Compressibility cuts both ways.** Air's springiness absorbs shocks (kind to fragile loads) and spoils stiffness (cruel to precision positioning). Oil's stiffness reverses both.

## Check your understanding
<!-- bite: 113e0a31-022a-4d2a-b908-92e60a666dde -->

Try each one before you open the answer.

1. <!-- q: mcq id="25cc593a" -->
   A hydraulic cylinder pushes with $50\ \text{kN}$ and pulls with notably less at the same pressure. Why?

   - [x] Retraction pressure acts only on the annulus — bore minus rod — a smaller area
   - [ ] Oil flows backwards slower
   - [ ] The rod seals leak on retract

   <details><summary>Answer</summary>

   Push uses the full bore; pull uses bore-minus-rod. Same pressure, smaller area, smaller force — worked example 4's $50.3$ vs $37.7\ \text{kN}$.

   </details>

2. <!-- q: gap id="dcd68747" answers="area;flow" -->
   Piston speed is supplied ___ divided by piston ___, while force is pressure multiplied by that same area.

   <details><summary>Answer</summary>

   Flow, area. $v = Q/A$ and $F = pA$ are the twin divisions/multiplications of fluid power — every sizing in this lesson is one of them.

   </details>

3. <!-- q: mcq id="849353c8" -->
   Pump power is $10.7\ \text{kW}$ by $\Delta p Q$. The motor must be sized:

   - [x] Larger, by the pump efficiency ($\Delta p Q / \eta$ input)
   - [ ] Exactly $10.7\ \text{kW}$, efficiencies included
   - [ ] Smaller, because pressure drops help

   <details><summary>Answer</summary>

   $\Delta p Q$ is power delivered to the fluid. Shaft power in is that divided by efficiency $\eta < 1$ — forgetting it undersizes the motor.

   </details>

4. <!-- q: open id="2b9c9e7c" -->
   A pneumatic cylinder must hold a load steady against a varying push without creeping. Its designer switches it to hydraulics. Explain the trade in this lesson’s terms.

   <details><summary>Answer</summary>

   Air compresses: load changes change volume and the piston moves ($F = pA$ still holds, but $p$ drifts with position), so holding is springy. Oil is effectively incompressible: trapped oil locks the piston like a solid link, holding position stiffly — at the cost of a pump, tank, filtration and mess. Same $pA$ and $Q/A$ arithmetic; opposite stiffness.

   </details>

5. <!-- q: mcq id="81b6dc69" -->
   Doubling a cylinder's bore diameter at the same pressure does what to push force and (at the same pump flow) to speed?

   - [x] Force ×4 (area ∝ d²); speed falls to a quarter at the same flow
   - [ ] Force ×2; speed unchanged
   - [ ] Force ×4; speed ×4

   <details><summary>Answer</summary>

   Area grows with $d^2$: force ×4. Speed $= Q/A$ falls to a quarter at fixed flow — big bores are strong and slow, which is why flow (pump size) is chosen with bore, together.

   </details>

## Check your understanding: worked problems
<!-- bite: cd0b2dfc-0125-4f4e-9640-7e12d1f80390 -->

Fresh numbers, paper only.

1. <!-- q: exact id="3a60272f" answer="62.83" sigfigs="3" -->
   A hydraulic cylinder has bore $100\ \text{mm}$ at $8\ \text{MPa}$. What push force, in kilonewtons (3 s.f.), results? Use $F = pA$, $A = \pi d^2/4$.

   <details><summary>Answer</summary>

   $A = \pi \times 0.1^2/4 = 7.854 \times 10^{-3}\ \text{m}^2$; $F = 8 \times 10^6 \times 7.854 \times 10^{-3} = \mathbf{62.8\ \text{kN}}$.

   </details>

2. <!-- q: exact id="1798e1c4" answer="5" tolerance="0.01" -->
   A pump works against $\Delta p = 12\ \text{MPa}$ delivering $25\ \text{L/min}$. What hydraulic power, in kilowatts, does it deliver?

   <details><summary>Answer</summary>

   $Q = 25 \times 10^{-3}/60 = 4.17 \times 10^{-4}\ \text{m}^3/\text{s}$; $P = 12 \times 10^6 \times 4.17 \times 10^{-4} = \mathbf{5.0\ \text{kW}}$.

   </details>

3. <!-- q: exact id="c25e7d43" answer="0.2" tolerance="0.01" -->
   A cylinder of bore area $2.5 \times 10^{-3}\ \text{m}^2$ is fed $30\ \text{L/min} = 5.0 \times 10^{-4}\ \text{m}^3/\text{s}$. What is its piston speed, in m/s?

   <details><summary>Answer</summary>

   $v = Q/A = 5.0 \times 10^{-4} / 2.5 \times 10^{-3} = \mathbf{0.2\ \text{m/s}}$.

   </details>

4. <!-- q: exact id="7fe20e90" answer="1870" tolerance="0.01" -->
   A pneumatic cylinder of bore $63\ \text{mm}$ ($A = 3.12 \times 10^{-3}\ \text{m}^2$) works at $6\ \text{bar}$ gauge. What push force, in newtons, results?

   <details><summary>Answer</summary>

   $F = 6 \times 10^5 \times 3.12 \times 10^{-3} = \mathbf{1870\ \text{N}}$ (about $1.87\ \text{kN}$, as in worked example 5).

   </details>

## Practice — independent task
<!-- bite: 84b91229-12e6-4759-9d51-5f8ead8c3b94 -->

Paper fluid power only — no pump runs.

1. **Size a lift cylinder.** A load of $20\ \text{kN}$ must be pushed at $0.15\ \text{m/s}$ by a cylinder at $12\ \text{MPa}$. Find the bore area needed for force, the bore diameter, and the flow the pump must supply ($Q = vA$). Then state the pump's fluid power.
2. **Forklift honesty.** Your cylinder from task 1 retracts a $10\ \text{kN}$ load on the pull stroke with rod = half the bore diameter. Compute the annulus area and check the pull force at $12\ \text{MPa}$ suffices.
3. **Air budget.** A pneumatic cylinder (60 mm bore, 300 mm stroke, 6 bar gauge) cycles twice per minute. Estimate free air per hour in normal litres, stating the absolute-ratio assumption.

**Done when** areas are in $\text{m}^2$ from metres, flows are converted before dividing, pump power appears in task 1, and task 3 states its free-air model in one sentence.

## Before moving on
<!-- bite: 9186d1e0-f6cd-4bb4-9a65-9040223dc6cd -->

You are done when you can get force from $pA$ (bore for push, annulus for pull), speed from $Q/A$, pump power from $\Delta p Q$, and air use from swept volume times pressure ratio — with every litre converted before it divides.

Recap: $F = pA$; $v = Q/A$; $P = \Delta p\,Q$; annulus for retract; air billed at absolute ratio. Oil for muscle and stiffness, air for speed and cleanliness.

**Next:** [[mechatronics/26-smart-actuators|Smart Actuators]] adds sensing and control inside the actuator itself — encoders, feedback loops, piezo stacks and shape-memory wires that move without motors.

## Related
<!-- bite: e3210d49-5df6-4836-abcc-7b9600332d6d -->

- Previous: [[mechatronics/24-solenoids-and-relays|24 — Solenoids and Relays]] — the small electromagnetic alternative to fluid muscle.
- [[mechatronics/27-designing-an-actuator-system|Designing an Actuator System]]: matching any actuator, fluid or electric, to its load.
- [[mechatronics/13-mechanical-system-elements|Mechanical System Elements]]: the mass/spring/damper loads these cylinders push against.

## About this lesson
<!-- bite: 35ba8cb6-0618-4bee-a28c-7c962c84ec81 -->

**Level:** introductory, area and unit conversion. It covers cylinders, valves and fluid power in hydraulics and pneumatics — force, speed, pump power, retract asymmetry and air consumption — each with worked examples, a runnable check, and paper-only practice. It is in section F, after [[mechatronics/24-solenoids-and-relays|Solenoids and Relays]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (cylinders, valves and fluid power). Teaching pressures/flows and the free-air estimate are stated as such; every pictured number is asserted in `scripts/diagrams/mechatronics_logic.py`.
