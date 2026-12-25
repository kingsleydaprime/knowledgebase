---
id: a1c32b3f-c39e-42dc-b36f-6f2ea2e26072
---

# Designing an Actuator System

**Actuator design is a budget like sensor design ([[mechatronics/12-designing-a-sensor-system|lesson 12]]): load torque plus inertia torque plus friction, power from torque × speed, and a gear ratio that trades motor speed for load torque — each checked as a number before any part is chosen.**

[[mechatronics/24-solenoids-and-relays|Lesson 24]]–[[mechatronics/26-smart-actuators|lesson 26]] built the actuator zoo: solenoids, relays, cylinders, smart servos, piezo stacks. This lesson chooses among them the way an engineer must — from the load backwards. No actuator is powered here: every number is a paper sizing calculation with teaching values, and the method (torque budget, power, gearing, speed check) is what transfers to a real datasheet selection.

## Before you start
<!-- bite: 2753e502-2fe9-4d67-a243-d6978a4b2268 -->

You should know inertia torque $T = J\alpha$ ([[mechatronics/13-mechanical-system-elements|Mechanical System Elements]]), the actuator families ([[mechatronics/24-solenoids-and-relays|Solenoids and Relays]], [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]], [[mechatronics/26-smart-actuators|Smart Actuators]]) and budgeting style ([[mechatronics/12-designing-a-sensor-system|Designing a Sensor System]]). You need rpm ↔ rad/s conversion.

After this lesson you will be able to:

1. build a load torque budget: inertia + friction + working load;
2. compute mechanical power from torque and speed, and add efficiency/margin honestly;
3. choose a gear ratio from motor and load speeds, and refer torque through it.

**Honesty box:** paper sizing only. Teaching values stand in for a chosen part's datasheet; the four checks below are run identically on real numbers in a real design.

## What actuator system design is
<!-- bite: 2cc31a53-321c-4cbd-925f-bea0877cd695 -->

An actuator system is a motor (or cylinder, or stack) plus everything between it and the load: gearbox, coupling, driver. Designing it means answering four questions in order, from the load backwards. 
## Torque first
<!-- bite: a3019cc1-0804-4339-9563-0084725b8963 -->

**Torque:** at the worst instant (accelerating against load and friction together), what torque must the output deliver?

## The four questions, continued
<!-- bite: 9f132676-4428-4dcd-bbb0-ce30a5cc0847 -->

**Power:** at the working speed, what mechanical power does that torque represent — the motor's size class? **Gearing:** motors spin fast with little torque; loads turn slow needing much; a gear ratio trades one for the other, ideally multiplying torque by the same factor it divides speed. **Speed:** does the geared-down motor still reach the load speed, with margin, at load torque? Answer those four with numbers and the actuator choice — electric, hydraulic, smart — becomes a datasheet comparison instead of a guess, exactly as sensor selection worked in [[mechatronics/07-choosing-and-classifying-sensors|lesson 7]].

## Think of it like this
<!-- bite: a7202a0e-b19f-4001-a45f-4d193cb605d5 -->

Think of carrying a heavy suitcase up stairs versus cycling it along the flat. Upstairs (accelerating a load) takes the most effort at the worst moment — that peak effort is your torque budget. Cycling along (steady speed) costs power continuously. A bicycle's gears exist because your legs are happiest spinning moderately fast with moderate force: the gear trades your speed for torque on the steep hill and back again on the flat. Motor-plus-gearbox is the same legs-and-gears, and sizing it is choosing the gear before the hill chooses for you.

**Where the analogy stops working.** Bicycle gears are lossless in the story; real gearboxes waste power (efficiency < 1), so torque multiplication is ratio × efficiency, never ratio alone. Grinding up the hill in too-high a gear also overheats the motor — the power check, not the torque check, catches that. Both checks, always.

## Terms used in actuator system design
<!-- bite: 2a318a59-e21d-42bc-859b-9eb1f1528bec -->

1. **Load torque**: this is the torque the load itself demands (lifting, cutting, pushing), before friction and acceleration are added.
2. **Inertia torque**: this is $J\alpha$, the torque to accelerate the reflected inertia. Friction torque is added separately — together they form the budget of worked example 1.
3. **Mechanical power**: this is $P = T\omega$ at the shaft, torque times angular speed in rad/s. It is power *delivered to the load*; motor input divides by efficiency.
4. **Gear ratio**: this is motor speed divided by load speed. Ideal torque multiplication equals the ratio; real multiplication is ratio × efficiency.

## More terms used in actuator system design
<!-- bite: 0e5894fa-2836-4a69-bb15-5042a1fb5002 -->

5. **Reflected inertia**: this is load inertia referred through the gearbox to the motor shaft (divided by ratio²). At high ratios the load's inertia nearly vanishes from the motor's view — one reason gears help starting.
6. **Margin**: this is the deliberate headroom (commonly 20–50 % on torque/power) for friction uncertainty, supply sag and ageing. A design solved to exactly 100.0 % is a design that fails on Tuesday.
7. **rpm ↔ rad/s**: this is revolutions per minute versus radians per second: $\omega = \text{rpm} \times 2\pi/60$. Every power calculation converts first — the slip of worked example 2's pitfall.

## Worked example 1: the torque budget
<!-- bite: 4d7d5172-80f1-4ac7-8183-33842122b4cf -->

**Formula.** $T_{required} = J\alpha + T_{friction} + T_{load}$, all at the output shaft, worst instant.

**Knowns:** reflected inertia $J = 0.8\ \text{kg·m}^2$, acceleration $\alpha = 25\ \text{rad/s}^2$, friction $3\ \text{N·m}$, working load $14\ \text{N·m}$. **Want:** required output torque $= ?$

**Put in the values:** inertia torque $= 0.8 \times 25 = 20\ \text{N·m}$; total $= 20 + 3 + 14 = \mathbf{37\ \text{N·m}}$. Inertia dominates here — the load is mostly *starting* to move, not moving. Size for the starting instant, or the actuator that “handles the load” stalls every launch.

## Seeing worked example 1
<!-- bite: 60984158-d677-432e-9853-802b036ff150 -->

![Worked example 1: torque budget: inertia 20, friction 3, load 14, total required output torque 37 N m](images/logic-act-torque.svg)

## Worked example 2: power = torque × speed (convert rpm first)
<!-- bite: 44de90c6-1b1a-4460-9cd0-ded81651601b -->

**Formula.** $P = T\omega$ with $\omega$ in rad/s; $\omega = \text{rpm} \times 2\pi/60$.

**Knowns:** $T = 37\ \text{N·m}$ (worked example 1), working speed $\omega = 6\ \text{rad/s}$ (about $57\ \text{rpm}$). **Want:** load power $= ?$

**Put in the values:** $P = 37 \times 6 = \mathbf{222\ \text{W}}$. That is delivered mechanical power; with (teaching) gearbox+motor efficiency $0.8$ the motor must supply $222/0.8 \approx 278\ \text{W}$ — choose the next size up, with margin. The slip: feeding $57$ (from the rpm dial) into $T\omega$ gives $2109\ \text{W}$, tenfold fiction. Convert first, every time.

![Worked example 2: mechanical power 37 N m at 6 rad/s is 222 W before efficiency and margin](images/logic-act-power.svg)

## Worked example 3: gear ratio from speeds
<!-- bite: 243957e8-9982-466e-94c4-0b62e5e35c2e -->

**Formula.** Ratio $= $ motor speed $/$ load speed (both in the same units).

**Knowns:** motor rated $3000\ \text{rpm}$, load must turn at $60\ \text{rpm}$. **Want:** ratio and load speed in rad/s $= ?$

**Put in the values:** ratio $= 3000/60 = \mathbf{50}$ (50:1); load $\omega = 60 \times 2\pi/60 = \mathbf{6.28\ \text{rad/s}}$ — consistent with worked example 2's round $6$. The gear is chosen from the speed endpoints; torque then follows, next example. Choosing ratio from torque alone inverts the logic and strands the speed.

![Worked example 3: 3000 rpm motor to 60 rpm load needs a 50:1 gear; load speed 6.28 rad/s](images/logic-act-gear.svg)

## Worked example 4: motor torque through the gear (ideal, then honest)
<!-- bite: ac971bc1-0055-4736-86f6-4c83e1dbd8b3 -->

**Formula.** Ideal: $T_{motor} = T_{load} / \text{ratio}$. Honest: divide also by efficiency, $\eta$.

**Knowns:** $T_{load} = 37\ \text{N·m}$, ratio $50$, $\eta = 0.8$ (teaching). **Want:** motor torque needed $= ?$

**Put in the values:** ideal $37/50 = \mathbf{0.74\ \text{N·m}}$; honest $0.74/0.8 = \mathbf{0.93\ \text{N·m}}$. A motor rated $1\ \text{N·m}$ at $3000\ \text{rpm}$ ($\approx 314\ \text{W}$ mechanical capability at top speed — comfortably above example 2's honest $278\ \text{W}$ after the gear's loss... check: $0.93 \times 314 \approx 292\ \text{W}$ shaft, consistent) passes both checks; a $0.8\ \text{N·m}$ motor passes the ideal check and fails the honest one. The $1/\eta$ is where paper designs earn their margin.

## Seeing worked example 4
<!-- bite: a41ecbf8-1eaa-46ea-b4eb-0f980d21524f -->

![Worked example 4: ideal motor torque is load torque divided by 50, equal to 0.74 N m (0.93 N m at 80 percent efficiency)](images/logic-act-motor.svg)

## Runnable check
<!-- bite: 6ea96f5a-e6a1-48f5-8c6f-a5a7deaf4c7e -->

The four budgets recomputed. Save it as `actuator_check.py` and run `python3 actuator_check.py`:

```python
# actuator_check.py — run: python3 actuator_check.py

def load_torque(j, alpha, friction, load):
    return j * alpha + friction + load


print(load_torque(0.8, 25, 3, 14))   # 37 N m
print(37 * 6)                        # 222 W at 6 rad/s
print(3000 / 60)                     # 50:1 gear ratio
print(round(37 / 50, 2))             # 0.74 N m ideal motor torque
```

You should see `37.0`, `222`, `50.0` and `0.74`.

## Common pitfalls and traps
<!-- bite: ba789371-f0ef-4a22-afa9-0d365608cc29 -->

1. **Sizing for steady load only.** Starting (inertia + friction + load together) is the peak; steady-only motors stall on launch (worked example 1).
2. **rpm in a rad/s formula.** $P = T\omega$ needs rad/s. Convert with $2\pi/60$ first — the tenfold slip of worked example 2.
3. **Ratio-only torque.** Real multiplication is ratio × efficiency. Omitting $\eta$ undersizes the motor by exactly that factor.
4. **Gear ratio from torque.** Ratio comes from matching speeds; torque then checks out (or not). Backwards choice strands the speed.
5. **No margin.** Estimates of friction and load are ±20 % on a good day. Design to 120–150 % of the computed need.
6. **Reflected inertia forgotten at the motor.** Load inertia divides by ratio² at the motor shaft — often negligible there, dominant at the output. Compute each side in its own shaft's units.

## Limits: budgets are necessary, not sufficient
<!-- bite: 0ff023c4-d137-46f7-8fe1-c3f8afdee89d -->

- **Teaching values, real datasheets.** $J$, friction, load and $\eta$ here are stated teaching numbers. A real design reads motor torque-speed curves, gear efficiency by ratio, and duty/thermal ratings — same four checks, real inputs.
- **Peak vs continuous.** Torque budgets give starting peaks; motors also carry continuous ratings (heating). A design can pass torque and cook in service.
- **Linear loads only.** $T = J\alpha + \ldots$ assumes rigid drive. Elastic couplings ([[mechatronics/25-hydraulic-and-pneumatic-actuators|lesson 25]]'s fluid, [[mechatronics/16-rotational-systems|lesson 16]]'s shafts) add oscillation the budget does not see.
- **Actuator choice is wider than motors.** Cylinders (force $pA$), solenoids (magnetic pull) and smart servos all enter the same budget style: required force/torque at the load, then back through their own physics to the supply.

## Check your understanding
<!-- bite: b338a967-8b99-4de7-bd1f-ebb7dda2b5be -->

Try each one before you open the answer.

1. <!-- q: mcq id="46eb95e4" -->
   At which instant is the torque budget worst for a load that must accelerate from rest against friction and working load?

   - [x] At start-up, when inertia, friction and load torques all act together
   - [ ] At steady cruise, where only load acts
   - [ ] At switch-off

   <details><summary>Answer</summary>

   Start-up: $J\alpha + T_f + T_{load}$ all at once (worked example 1). Steady cruise needs only load (plus friction at speed) — sizing for cruise alone stalls every launch.

   </details>

2. <!-- q: gap id="dc94d075" answers="rad/s|radians per second;efficiency" -->
   Power is torque times speed in ___, and honest motor torque through a gearbox divides by ratio and by ___.

   <details><summary>Answer</summary>

   Radians per second, efficiency. $P = T\omega$ with $\omega$ converted from rpm, and $T_{motor} = T_{load}/(\text{ratio} \times \eta)$.

   </details>

3. <!-- q: mcq id="802860cd" -->
   A motor turns $3000\ \text{rpm}$; the load needs $60\ \text{rpm}$. The correct gear ratio, and why that order?

   - [x] $50{:}1$ (motor speed ÷ load speed): speeds are the endpoints the gear must connect
   - [ ] $1{:}50$: ratios are written load-first
   - [ ] Any ratio works if torque suffices

   <details><summary>Answer</summary>

   $3000/60 = 50$. Gearing exists to reconcile speeds; torque multiplication then follows (×$\eta$). Choosing ratio for torque alone can leave the load at the wrong speed entirely.

   </details>

4. <!-- q: open id="1bae4132" -->
   A motor passes the ideal torque check ($0.74\ \text{N·m}$ needed, $0.8$ rated) yet overheats in service. Explain with this lesson’s numbers what check was missed.

   <details><summary>Answer</summary>

   Efficiency and continuity. Honest torque is $0.74/0.8 = 0.93\ \text{N·m} > 0.8$, so the motor runs overloaded at every start; and even at passing torque, continuous rating (heating at duty) was never checked. Both the $1/\eta$ and the thermal/duty check belong in the budget before selection.

   </details>

5. <!-- q: mcq id="f036b523" -->
   Reflected load inertia at the motor shaft through a 50:1 gear is the output inertia divided by:

   - [x] $50^2 = 2500$ (inertia reflects through ratio squared)
   - [ ] $50$
   - [ ] $1$ (gears do not affect inertia)

   <details><summary>Answer</summary>

   Kinetic energy matching gives the square: $J_{motor} = J_{load}/\text{ratio}^2$. That is why geared motors start heavy loads easily — the load's inertia nearly vanishes at the motor shaft.

   </details>

## Check your understanding: worked problems
<!-- bite: e65d2e34-7f11-4d67-b11c-fb2af8c437b8 -->

Fresh numbers, paper sizing only.

1. <!-- q: exact id="a1f8fc69" answer="49" tolerance="0.01" -->
   A load has $J = 1.2\ \text{kg·m}^2$, $\alpha = 20\ \text{rad/s}^2$, friction $5\ \text{N·m}$, working load $20\ \text{N·m}$. What output torque, in N·m, must the actuator deliver at start?

   <details><summary>Answer</summary>

   $T = 1.2 \times 20 + 5 + 20 = 24 + 25 = \mathbf{49\ \text{N·m}}$.

   </details>

2. <!-- q: exact id="e567c5b0" answer="196" tolerance="0.01" -->
   That $49\ \text{N·m}$ load turns at $4\ \text{rad/s}$. What mechanical power, in watts, does it absorb at speed?

   <details><summary>Answer</summary>

   $P = T\omega = 49 \times 4 = \mathbf{196\ \text{W}}$ (before efficiency and margin).

   </details>

3. <!-- q: exact id="dcd2c444" answer="40" tolerance="0.01" -->
   A $2400\ \text{rpm}$ motor must drive a $60\ \text{rpm}$ load. What gear ratio (motor:load) is required?

   <details><summary>Answer</summary>

   $2400/60 = \mathbf{40}$ (40:1).

   </details>

4. <!-- q: exact id="5d183461" answer="6.283" sigfigs="3" -->
   A load turns at $60\ \text{rpm}$. What is its speed in rad/s, to three significant figures? (Use $\omega = \text{rpm} \times 2\pi/60$.)

   <details><summary>Answer</summary>

   $\omega = 60 \times 2\pi/60 = \mathbf{6.28\ \text{rad/s}}$.

   </details>

## Practice — independent task
<!-- bite: 7404946e-3ccb-43ef-ab31-70b23d3fe6db -->

Paper actuator design only — nothing is powered. Design for this brief: a turntable must reach $90\ \text{rpm}$ ($= 9.42\ \text{rad/s}$) against inertia $J = 2.0\ \text{kg·m}^2$ accelerating at $10\ \text{rad/s}^2$, friction $4\ \text{N·m}$, load $16\ \text{N·m}$.

1. **Torque budget:** compute required output torque at start.
2. **Power:** compute load power at top speed, then motor input at $\eta = 0.75$.
3. **Gearing:** your motor is rated $2800\ \text{rpm}$. Choose the ratio, then state the ideal and honest ($\eta$) motor torque required, and whether a $1.0\ \text{N·m}$ motor suffices.

**Done when** all four checks appear with numbers and units, rpm is converted before any $T\omega$, and the motor verdict cites ratio *and* efficiency.

## Before moving on
<!-- bite: 77664374-fb58-41a8-a043-ecaa607058a1 -->

You are done when you can budget torque (inertia+friction+load), convert to power at a checked speed, choose gearing from endpoints, and refer torque honestly through ratio × efficiency — with margin stated.

Recap: $T = J\alpha + T_f + T_{load}$; $P = T\omega$ (rad/s!); ratio $=$ motor ÷ load speed; $T_{motor} = T_{load}/(\text{ratio}\,\eta)$; inertia reflects through ratio².

**Next:** [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]] commands the sized actuators in sequence: states, conditions, timing traces and the supervisory computer over it all.

## Related
<!-- bite: 1cf13c44-0f40-489a-93c7-a8bda1e59a52 -->

- Previous: [[mechatronics/26-smart-actuators|26 — Smart Actuators]] — the built-in-loop actuators this sizing can select.
- [[mechatronics/12-designing-a-sensor-system|Designing a Sensor System]]: the budgeting method, mirrored for actuation.
- [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]]: force/power sizing when the actuator is a cylinder.

## About this lesson
<!-- bite: 398bfc92-ed84-40eb-a0d2-2262979ae221 -->

**Level:** introductory, unit conversion and budgets. It covers analysing and designing an actuator system for a load — torque budget, power, gear ratio and motor torque with efficiency — each with worked examples, a runnable check, and paper-only practice. It is in section F, after [[mechatronics/26-smart-actuators|Smart Actuators]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (analysing and designing an actuator system for a load). Teaching values (inertias, loads, $\eta = 0.8$) are stated as such; every pictured number is asserted in `scripts/diagrams/mechatronics_logic.py`.
