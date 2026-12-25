---
id: 17353052-cbb0-4743-a6e1-fe1384aa42fd
---

# Smart Actuators

**A smart actuator carries its own sensing and control inside the package — an encoder counts its position, a controller drives the error down — and smart materials like piezo stacks and shape-memory wires move by physics instead of motors, sized by counts, layer strokes and heating power.**

[[mechatronics/24-solenoids-and-relays|Lesson 24]]–[[mechatronics/25-hydraulic-and-pneumatic-actuators|lesson 25]] moved things with coils and fluid. This lesson's actuators *know where they are*: the position sensor ([[mechatronics/22-counters-and-timers|lesson 22]]'s counter, shrunk onto the shaft) and the drive electronics live in the same housing, so the command is “go to 90 degrees” and the loop closes itself. Smart materials go further: no motor at all, just a crystal that stretches in an electric field or a wire that remembers a shape when heated. Everything is paper arithmetic again — no servo is powered here — with teaching values stated plainly.

## Before you start
<!-- bite: 0a53f829-b839-40bf-ad98-3db0b714c8f8 -->

You should know counters and pulse counting ([[mechatronics/22-counters-and-timers|Counters and Timers]]), feedback loops ([[mechatronics/17-block-diagram-reduction|Block Diagram Reduction]]) and actuator basics ([[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]]). You need degrees↔counts conversion and $P = V^2/R$.

After this lesson you will be able to:

1. convert encoder pulses-per-revolution to degrees per count, and position error to counts;
2. trace a smart actuator's built-in feedback loop and compute its error signal;
3. estimate piezo-stack stroke (layers × per-layer stroke) and SMA heating power.

**Honesty box:** paper smart actuators only. Encoder resolutions, per-layer strokes and wire resistances are teaching values from typical datasheet styles; a real part's datasheet governs a real choice.

## What makes an actuator “smart”
<!-- bite: 4d5a2e2c-e92d-4467-8042-ab94b53db111 -->

An ordinary motor is told *how hard* to push and left alone. A **smart actuator** is told *where to go* and closes its own loop: command in, encoder counts out, internal controller comparing the two thousands of times a second. 
## “Smart” means the loop is built in
<!-- bite: 127ebfb3-5398-4368-99d9-009d36806340 -->

“Smart” here is not marketing fog; it is a precise architectural claim — sensing and control moved inside the actuator package, so the system above it commands positions and forces instead of voltages and currents.

## Smart materials: movement without motors
<!-- bite: db2ebf67-7693-49ad-9cee-5e3728578ed7 -->

The second half of the lesson drops the motor entirely: **smart materials** (piezoelectric ceramics that strain under voltage, shape-memory alloys that change shape on heating through a transition temperature) act by material physics, with strokes and heating budgets you calculate in micrometres and watts.

## Think of it like this
<!-- bite: a45a2103-fdc1-4ccf-af45-55c88e42673c -->

An ordinary actuator is a courier told “push this gate”. A smart actuator is a courier with eyes, a map and instructions to *be at the far post by noon*: they glance at position markers (encoder counts), compare with the target, adjust pace, and arrive. Nobody supervises each step — the loop is built in. A piezo stack is a courier who simply *stretches*: apply voltage and the stack lengthens by layers' worth of tiny expansions, no wheels at all.

**Where the analogy stops working.** The courier's eyes are perfect and tireless until they are not: encoders count pulses faithfully but only relative to where they started, and smart-material strokes are tiny (hundreds of micrometres) and one-directional per heating cycle. Built-in sensing removes whole failure modes and adds new ones — power loss mid-loop, count loss on restart — named in the limits.

## Terms used with smart actuators
<!-- bite: 677290e0-be91-4e6c-ae66-7f416deca67e -->

1. **Smart actuator**: this is an actuator with built-in position/force sensing and closed-loop control, accepting a position or force command and driving itself to it.
2. **Encoder**: this is a position sensor giving pulses per revolution (ppr) as the shaft turns. Counts divided into $360^\circ$ give degrees per count — the resolution arithmetic below.
3. **Position error**: this is commanded minus measured position, in degrees or counts. The internal controller's whole job is driving this number to zero.
4. **Piezoelectric stack**: this is many ceramic layers bonded so their tiny voltage-driven expansions add into a usable stroke (typically tens to hundreds of micrometres), very stiff and very fast.

## More terms used with smart actuators
<!-- bite: ddd2970e-f4ff-4a18-944a-497b1c713a7e -->

5. **Shape-memory alloy (SMA)**: this is a metal (commonly nickel–titanium) wire/spring that remembers a deformed shape and recovers it when heated through its transition temperature, then resets on cooling.
6. **Stroke**: this is the total travel an actuator delivers: encoder doesn't set it (the mechanics do), but a piezo stack's stroke is layers × per-layer expansion.
7. **Resolution**: this is the smallest position step the built-in sensing can report: $360^\circ$ divided by pulses per revolution for a shaft encoder.

## Worked example 1: encoder resolution in degrees per count
<!-- bite: 46da092c-cbb8-433a-8389-b1a21e3d9861 -->

**Formula.** $\text{step} = 360^\circ / \text{pulses per revolution}$.

**Knowns:** encoder $1800\ \text{ppr}$. **Want:** degrees per count $= ?$

**Put in the values:** $360 / 1800 = \mathbf{0.2^\circ}$ per count. Every count is a fifth of a degree of truth the controller can see; anything finer is invisible to the loop however smooth the motor turns. Resolution is a *sensing* limit bought with pulses, [[mechatronics/22-counters-and-timers|lesson 22]]'s counting wearing a shaft.

![Worked example 1: an 1800 pulse-per-revolution encoder resolves 0.2 degrees per count](images/logic-smart-enc.svg)

## Worked example 2: the built-in loop (command, measure, error)
<!-- bite: 1b3b5975-a5e0-4a50-abca-9234178f12ef -->

**Formula.** Error $=$ command $-$ measured, converted by worked example 1's step.

**Knowns:** smart servo commanded to $90^\circ$; its encoder reports $75^\circ$. **Want:** error in degrees and counts $= ?$

**Put in the values:** error $= 90 - 75 = \mathbf{15^\circ} = 15 / 0.2 = \mathbf{75\ counts}$. That 75-count error is the only thing the internal controller acts on: drive it down (motor forward), overshoot signs flip, settle when encoder agrees with command. The system above never sees the motor's struggle — by design. (Power loss mid-travel or a missed count corrupts the encoder's absolute truth; the limits bite owns that.)

![Worked example 2: smart actuator loop: command 90 degrees, motor and drive, encoder reporting 75 degrees, error 15 degrees = 75 counts fed back](images/logic-smart-servo.svg)

## Worked example 3: piezo stack stroke adds per layer
<!-- bite: 116e7454-60ce-4289-9e42-bc3c0a2ff0e8 -->

**Formula.** $\text{stroke} = \text{layers} \times \text{per-layer stroke at drive voltage}$ (teaching rating).

**Knowns:** $100$ layers, $2\ \mu\text{m}$ per layer at rated drive. **Want:** stroke $= ?$

**Put in the values:** $100 \times 2 = \mathbf{200\ \mu\text{m}}$. A fifth of a millimetre — useless for lifting, priceless for positioning optics or active vibration cancellation ([[mechatronics/10-measuring-vibration-and-acceleration|lesson 10]]'s enemy, fought with crystals). Layers in series add stroke; layers in parallel would add force. Same material, two stackings, two budgets.

![Worked example 3: a 100-layer piezo stack expands 2 micrometres per layer for 200 micrometres of stroke](images/logic-smart-piezo.svg)

## Worked example 4: SMA heating power (heat is the input)
<!-- bite: 20364749-fa3b-475a-beab-903b6daf00e2 -->

**Formula.** $I = V/R$; heating power $P = VI = V^2/R$. Heat through the transition temperature and the wire recovers its remembered shape; cool it to reset.

**Knowns:** wire (teaching) $R = 5\ \Omega$ at $V = 6\ \text{V}$. **Want:** current and power $= ?$

**Put in the values:** $I = 6/5 = \mathbf{1.2\ A}$; $P = 36/5 = \mathbf{7.2\ W}$. Seven watts to move a wire a few percent of its length: SMA actuation is slow, strong-for-its-size, and thermally budgeted — cycle time is cooling time as much as heating time, a limit no motor shares.

![Worked example 4: shape-memory wire heated at 6 V into 5 ohms draws 1.2 A and 7.2 W to trigger its remembered shape](images/logic-smart-sma.svg)

## Runnable check
<!-- bite: ea044d76-bbc8-4572-9394-266b047cd74f -->

The three budgets in one program. Save it as `smart_check.py` and run `python3 smart_check.py`:

```python
# smart_check.py — run: python3 smart_check.py

def encoder_step(pulses_per_rev):
    return 360 / pulses_per_rev


def piezo_um(layers, per_layer_um=2.0):
    return layers * per_layer_um


print(encoder_step(1800))       # 0.2 deg per count
print(piezo_um(100))            # 200 um
print(round(6 ** 2 / 5, 1))     # 7.2 W SMA heating at 6 V into 5 ohms
```

You should see `0.2`, `200.0` and `7.2` — worked examples 1, 3 and 4 recomputed.

## Common pitfalls and traps
<!-- bite: 32f6ed98-0dc5-4f39-abc5-6c6f99ebaa19 -->

1. **Confusing resolution with accuracy.** $0.2^\circ$ per count means the loop *sees* fifths of a degree; backlash and mounting can still put the load degrees away. Encoder truth is shaft truth.
2. **Forgetting counts are relative.** An incremental encoder knows displacement since power-up, not absolute angle. Lost counts (power dip, overspeed) shift every later position until re-referenced (“homed”).
3. **Expecting piezo travel like a motor's.** Hundreds of micrometres, always. Stroke is bought in layers; force is bought in parallel area. Neither is free.
4. **Heating an SMA like a fuse.** Power must reach transition temperature along the wire; too little cooks slowly, too much damages training. Current control, not voltage hoping.
5. **No cooling budget.** SMA cycle rate is limited by passive cooling. A fast-cycling “muscle wire” design is a heater with ambitions.
6. **Loop inside, surprises outside.** Built-in loops hide motor effort: a smart actuator reporting “position reached” may be straining at its limit. Command interfaces should expose effort/limit flags.

## Limits: smart packages, honest bounds
<!-- bite: 3dcd3c3e-4a07-4b3b-8834-b68ae2005e37 -->

- **Relative encoders forget.** Without an absolute reference or homing routine, switch-on position is unknown. Safety-critical axes home first — a procedure, not a calculation.
- **Stroke and force trade in stacks.** Piezo layers in series add stroke, in parallel add force; you choose one geometry per stack. SMA force falls as stroke demand rises along the wire — datasheet curves govern, teaching numbers illustrate.
- **Thermal time constants rule SMA.** Heating is electrical ($V^2/R$); cooling is environmental. Cycle rate quoted without cooling conditions is marketing.
- **“Smart” hides failures differently.** A dumb motor stalls visibly; a smart loop may saturate internally while reporting position errors small enough to look fine. Expose internal effort where the application cares.

## Check your understanding
<!-- bite: 5b6a3476-5ac3-44bf-b2ab-007a74719608 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5423c777" -->
   What, precisely, makes an actuator “smart” in this lesson’s usage?

   - [x] Sensing and closed-loop control built into the actuator package, accepting position/force commands
   - [ ] It contains a microchip of any kind
   - [ ] It is more powerful than a dumb actuator

   <details><summary>Answer</summary>

   The built-in loop: encoder in, error computed, drive corrected, none of it visible to the commanding system. Power is a separate axis entirely.

   </details>

2. <!-- q: gap id="895069ea" answers="360;pulses|counts" -->
   Encoder resolution in degrees per count is ___ divided by ___ per revolution.

   <details><summary>Answer</summary>

   $360^\circ$ divided by pulses. $360/1800 = 0.2^\circ$ in worked example 1 — [[mechatronics/22-counters-and-timers|lesson 22]]’s counting on a shaft.

   </details>

3. <!-- q: mcq id="c75f729c" -->
   A piezo stack must double its stroke. In teaching terms you:

   - [x] Double the layers in series (stroke adds per layer)
   - [ ] Double every layer’s voltage beyond rating
   - [ ] Add layers in parallel

   <details><summary>Answer</summary>

   Series layers add expansion: stroke $=$ layers × per-layer. Parallel adds area/force instead; overvoltage beyond rating damages the ceramic.

   </details>

4. <!-- q: open id="41102913" -->
   A smart servo is commanded to $45^\circ$ after switch-on, but its load ends up $12^\circ$ away from target while the encoder insists it is correct. Give the most likely explanation and the remedy.

   <details><summary>Answer</summary>

   The encoder is incremental: it counts from switch-on, so “correct” means correct relative to its forgotten start. Missed counts or no homing since power-up shift its zero. Remedy: home the axis against a reference (index pulse or hard stop routine) after power-up so counts mean absolute angle again.

   </details>

5. <!-- q: mcq id="b82fd848" -->
   Why is an SMA actuator’s cycle rate usually set by cooling, not by the electrical heating calculation?

   - [x] Heating is fast and driven ($V^2/R$); cooling is passive to the environment, so reset takes longer
   - [ ] SMA wires cannot be heated quickly
   - [ ] The transition happens on cooling only

   <details><summary>Answer</summary>

   You can pour watts in quickly, but removing heat passively from a thin wire in air is slow. The remembered shape returns on heating; the *next* cycle waits for cool-down — the thermal budget dominates repetition rate.

   </details>

## Check your understanding: worked problems
<!-- bite: 2d9577a5-e3cc-4b6f-afde-2e266b71c24d -->

Fresh numbers, paper smart actuators.

1. <!-- q: exact id="5d6afa78" answer="0.3516" sigfigs="3" -->
   An encoder gives $1024$ pulses per revolution. What is its resolution, in degrees per count (3 s.f.)?

   <details><summary>Answer</summary>

   $360/1024 = \mathbf{0.352^\circ}$ per count.

   </details>

2. <!-- q: exact id="72be139c" answer="100" tolerance="0.01" -->
   A piezo stack has $50$ layers at a teaching $2\ \mu\text{m}$ per layer. What stroke, in micrometres, results?

   <details><summary>Answer</summary>

   $50 \times 2 = \mathbf{100\ \mu\text{m}}$.

   </details>

3. <!-- q: exact id="dd504c8f" answer="10" tolerance="0.01" -->
   A smart servo with the lesson’s $0.2^\circ$ per count encoder is commanded to $90^\circ$ and its encoder reports $88^\circ$. What position error, in counts, does its controller see?

   <details><summary>Answer</summary>

   Error $= 90 - 88 = 2^\circ$; counts $= 2 / 0.2 = \mathbf{10}$ counts. (Worked example 2’s $75^\circ$ reading gives the larger $15^\circ$ / 75-count error.)

   </details>

4. <!-- q: exact id="3804fb02" answer="3.6" tolerance="0.01" -->
   An SMA wire of resistance $10\ \Omega$ is driven at $6\ \text{V}$. What heating power, in watts, results?

   <details><summary>Answer</summary>

   $P = V^2/R = 36/10 = \mathbf{3.6\ \text{W}}$.

   </details>

## Practice — independent task
<!-- bite: f2904267-8ebe-4dd5-b317-ba3e59d2dee2 -->

Paper smart actuators only — nothing is powered.

1. **Encoder budget.** A telescope mount must resolve $0.05^\circ$. How many pulses per revolution must its encoder give? (Invert worked example 1.)
2. **Stack choice.** A positioning stage needs $300\ \mu\text{m}$ stroke. With $2\ \mu\text{m}$ teaching layers, how many layers? State one thing that gets harder as layers grow.
3. **SMA cycle.** Your $7.2\ \text{W}$ wire (worked example 4) heats to transition in $2\ \text{s}$ but needs $20\ \text{s}$ to cool. What is the fastest full-cycle rate in cycles per minute, and what design change raises it?

**Done when** pulses-per-rev is solved from $360/\text{step}$, layers from stroke/per-layer, and the cycle rate is governed explicitly by the slower (cooling) phase.

## Before moving on
<!-- bite: 93064c66-621a-4479-9ff0-908f3ea72761 -->

You are done when you can turn ppr into degrees per count and error into counts, add piezo layers into stroke, and budget SMA heating — while stating what built-in loops hide (relative counts, internal effort).

Recap: step $= 360/\text{ppr}$; error $=$ command $-$ measured (the loop’s only input); piezo stroke $=$ layers × per-layer; SMA power $= V^2/R$, cooling sets cycle rate.

**Next:** [[mechatronics/27-designing-an-actuator-system|Designing an Actuator System]] sizes the whole actuation chain for a load — torque, power and gearing — choosing among everything [[mechatronics/24-solenoids-and-relays|lesson 24]]–[[mechatronics/26-smart-actuators|lesson 26]] built.

## Related
<!-- bite: 293169d7-f3cb-45ff-afda-df2cf7b25c93 -->

- Previous: [[mechatronics/25-hydraulic-and-pneumatic-actuators|25 — Hydraulic and Pneumatic Actuators]] — the fluid alternative to smart electric actuation.
- [[mechatronics/22-counters-and-timers|Counters and Timers]]: counting encoder pulses.
- [[mechatronics/17-block-diagram-reduction|Block Diagram Reduction]]: the feedback loop inside every smart actuator.

## About this lesson
<!-- bite: e932ca90-1049-4bbd-9778-914dba5aeef1 -->

**Level:** introductory, division and $P = V^2/R$. It covers actuators with built-in sensing and control (encoder resolution, feedback error) and smart materials (piezo stacks, shape-memory heating), each with worked examples, a runnable check, and paper-only practice. It is in section F, after [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (actuators with built-in sensing and control, and smart materials). Teaching values (1800 ppr, 2 µm/layer) are stated as such; every pictured number is asserted in `scripts/diagrams/mechatronics_logic.py`.
