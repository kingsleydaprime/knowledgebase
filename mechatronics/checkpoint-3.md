---
id: 498f87ee-3e15-44f2-85c4-60c4b92ac6ae
kind: checkpoint
minutes: 60
---

# Checkpoint 3: Signals, Actuators and Control

A 1-hour test on [[mechatronics/01-what-mechatronics-is|lesson 01]] to [[mechatronics/28-supervisory-and-sequential-control|lesson 28]] (everything so far), leaning on section F: analogue signal processing, counters and timers, LabVIEW prototyping, solenoids and relays, fluid power, smart actuators, actuator design, and supervisory/sequential control. Take it when you have finished [[mechatronics/28-supervisory-and-sequential-control|lesson 28]], before the robotics section (29) — or as a whole-course rehearsal before the mock exams.

**Instructions:** answer **all 18 questions**. The paper is out of $60$ marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. Short questions are marked for you; longer ones and diagrams against the worked answers after you submit. Fresh numbers throughout.

## Question 1
<!-- q: exact id="986d9570" marks="3" answer="50" tolerance="0.01" -->
A sensor system's fastest signal component is $25\ \text{Hz}$. By the Nyquist rule, sampling must exceed what rate in hertz? (3 marks)

<details><summary>Solution</summary>

Above $2 \times 25 = \mathbf{50\ \text{Hz}}$ (and in practice several times that, to see the wave's shape).

**Revise:** [[mechatronics/12-designing-a-sensor-system|12 — Designing a Sensor System]].

</details>

## Question 2
<!-- q: exact id="d54f29cc" marks="3" answer="-1" tolerance="0.01" -->
A characteristic equation is $s^2 + 3s + 2 = 0$. What is its pole closer to zero? (3 marks)

<details><summary>Solution</summary>

$(s + 1)(s + 2) = 0$: poles are $-1$ and $-2$; the one closer to zero is $\mathbf{-1}$.

**Revise:** [[mechatronics/15-transfer-functions|15 — Transfer Functions]].

</details>

## Question 3
<!-- q: exact id="d92145d7" marks="3" answer="6.667" sigfigs="3" -->
A negative-feedback loop has $G = 20$, $H = 0.1$ (constants). What is $C/R$ (3 s.f.)? (3 marks)

<details><summary>Solution</summary>

$C/R = 20/(1 + 20 \times 0.1) = 20/3 = \mathbf{6.67}$.

**Revise:** [[mechatronics/17-block-diagram-reduction|17 — Block Diagram Reduction]].

</details>

## Question 4
<!-- q: exact id="5ea38b0a" marks="3" answer="1" tolerance="0.01" -->
In a four-variable Karnaugh map, a group of eight cells is read off as a product term. How many literals does that term have? (3 marks)

<details><summary>Solution</summary>

**1.** Each doubling of group size drops one variable: cell 4 literals, pair 3, group of 4 → 2, group of 8 → 1.

**Revise:** [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]].

</details>

## Question 5
<!-- q: exact id="1c9b96a7" marks="3" answer="3" tolerance="0.01" -->
A non-inverting amplifier has $R_f = 22\ \text{k}\Omega$ and $R_1 = 11\ \text{k}\Omega$. What is its gain? (3 marks)

<details><summary>Solution</summary>

$A = 1 + 22/11 = \mathbf{3}$.

**Revise:** [[mechatronics/21-analogue-signal-processing|21 — Analogue Signal Processing]].

</details>

## Question 6
<!-- q: exact id="c020ecdb" marks="3" answer="33.86" sigfigs="3" -->
A first-order low-pass filter uses $R = 4.7\ \text{k}\Omega$, $C = 1\ \mu\text{F}$. What is its cut-off frequency in hertz (3 s.f.)? (3 marks)

<details><summary>Solution</summary>

$f_c = 1/(2\pi \times 4700 \times 10^{-6}) = \mathbf{33.9\ \text{Hz}}$.

**Revise:** [[mechatronics/21-analogue-signal-processing|21 — Analogue Signal Processing]].

</details>

## Question 7
<!-- q: exact id="4a481b08" marks="3" answer="32" tolerance="0.01" -->
What is the modulus of a 5-bit binary counter? (3 marks)

<details><summary>Solution</summary>

$2^5 = \mathbf{32}$ states ($0$–$31$, then wrap to $0$).

**Revise:** [[mechatronics/22-counters-and-timers|22 — Counters and Timers]].

</details>

## Question 8
<!-- q: exact id="3f0c3a00" marks="3" answer="1.509" sigfigs="3" -->
A 555-style astable has $R_a = 5\ \text{k}\Omega$, $R_b = 47\ \text{k}\Omega$, $C = 22\ \mu\text{F}$. Using $T = 0.693(R_a + 2R_b)C$, what is its period in seconds (3 s.f.)? (3 marks)

<details><summary>Solution</summary>

$T = 0.693 \times (5000 + 94000) \times 22 \times 10^{-6} = 0.693 \times 2.178 = \mathbf{1.51\ \text{s}}$.

**Revise:** [[mechatronics/22-counters-and-timers|22 — Counters and Timers]].

</details>

## Question 9
<!-- q: open id="98772ed0" marks="6" -->

A dataflow loop reads a flow sensor each iteration, accumulates the total volume, and stops when the accumulated volume reaches $10\ \text{L}$. Readings (litres per iteration) are $3.0, 2.5, 2.0, 1.5, 1.0$. (a) Trace the loop-carried total after each iteration. (b) At which iteration does it stop, and what total does it display? (c) Why can the indicator not show the final total before that iteration's read node executes? (6 marks)

<details><summary>Solution</summary>

(a) Totals: $3.0$, $5.5$, $7.5$, $9.0$, $10.0\ \text{L}$ after iterations 1–5 (3 marks for the cumulative trace, 1 per correct running total up to the stop). (b) Iteration 5 reaches $10.0\ \text{L}$ and stops (1 mark). (c) The indicator's wire is fed by the accumulation node, which has no iteration-5 data until the read node delivers $1.0\ \text{L}$ and the sum executes — dataflow forbids displaying a value whose producer has not run (1 mark). Note honestly: this is the traced logic; whether it was run in LabVIEW or in the Python equivalent must be stated for what was actually executed.

**Revise:** [[mechatronics/23-labview-for-prototyping|23 — LabVIEW for Prototyping]].

</details>

## Question 10
<!-- q: exact id="dd1bb49c" marks="3" answer="40" tolerance="0.01" -->
A relay coil is $12\ \text{V}$ with resistance $300\ \Omega$. What current in milliamps does it draw? (3 marks)

<details><summary>Solution</summary>

$I = 12/300 = 0.040\ \text{A} = \mathbf{40\ \text{mA}}$.

**Revise:** [[mechatronics/24-solenoids-and-relays|24 — Solenoids and Relays]].

</details>

## Question 11
<!-- q: exact id="0c853c1b" marks="3" answer="5" tolerance="0.01" -->
A solenoid pulls $20\ \text{N}$ at a $2\ \text{mm}$ gap (teaching formula). The same coil works at a $4\ \text{mm}$ gap. What pull in newtons results? (3 marks)

<details><summary>Solution</summary>

$F \propto 1/g^2$: doubling the gap quarters the force: $20/4 = \mathbf{5\ \text{N}}$.

**Revise:** [[mechatronics/24-solenoids-and-relays|24 — Solenoids and Relays]].

</details>

## Question 12
<!-- q: exact id="67d0a465" marks="3" answer="23.56" sigfigs="3" -->
A hydraulic cylinder has bore $50\ \text{mm}$ at $12\ \text{MPa}$. What push force in kilonewtons (3 s.f.) results? (3 marks)

<details><summary>Solution</summary>

$A = \pi \times 0.05^2/4 = 1.96 \times 10^{-3}\ \text{m}^2$; $F = 12 \times 10^6 \times 1.96 \times 10^{-3} = \mathbf{23.6\ \text{kN}}$.

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|25 — Hydraulic and Pneumatic Actuators]].

</details>

## Question 13
<!-- q: exact id="8d0f57d1" marks="3" answer="5" tolerance="0.01" -->
A pump delivers against $\Delta p = 10\ \text{MPa}$ at $30\ \text{L/min}$. What hydraulic power in kilowatts does it deliver? (3 marks)

<details><summary>Solution</summary>

$Q = 30 \times 10^{-3}/60 = 5.0 \times 10^{-4}\ \text{m}^3/\text{s}$; $P = 10^7 \times 5.0 \times 10^{-4} = 5000\ \text{W} = \mathbf{5.0\ \text{kW}}$.

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|25 — Hydraulic and Pneumatic Actuators]].

</details>

## Question 14
<!-- q: exact id="96cc1e75" marks="3" answer="0.25" tolerance="0.01" -->
A smart servo encoder gives $1440$ pulses per revolution. What is its resolution in degrees per count? (3 marks)

<details><summary>Solution</summary>

$360/1440 = \mathbf{0.25^\circ}$ per count.

**Revise:** [[mechatronics/26-smart-actuators|26 — Smart Actuators]].

</details>

## Question 15
<!-- q: sketch id="d79d9ac9" marks="3" -->

Draw a smart actuator's built-in loop for this instant: command $60^\circ$, motor+drive, encoder reporting $52^\circ$. Label the error in degrees and in counts ($0.25^\circ$/count). (3 marks)

<details><summary>Solution</summary>

![Smart actuator loop: command 60 degrees, motor and drive, encoder reporting 52 degrees; error 8 degrees = 32 counts fed back](images/logic-cp3-servo.svg)

What to check:
- command → motor/drive → encoder in that order (1 mark);
- feedback wire from encoder back to the comparison/command summing point (1 mark);
- error stated as $60 - 52 = 8^\circ = 32$ counts (1 mark).

**Revise:** [[mechatronics/26-smart-actuators|26 — Smart Actuators]].

</details>

## Question 16
<!-- q: exact id="c1e0d0cb" marks="3" answer="32" tolerance="0.01" -->
An actuator load has $J = 1.5\ \text{kg·m}^2$, $\alpha = 12\ \text{rad/s}^2$, friction $4\ \text{N·m}$, working load $10\ \text{N·m}$. What starting output torque in N·m is required? (3 marks)

<details><summary>Solution</summary>

$T = J\alpha + T_f + T_{load} = 1.5 \times 12 + 4 + 10 = 18 + 14 = \mathbf{32\ \text{N·m}}$.

**Revise:** [[mechatronics/27-designing-an-actuator-system|27 — Designing an Actuator System]].

</details>

## Question 17
<!-- q: sketch id="1aec7944" marks="3" -->

Draw the gear-sizing picture for a $2400\ \text{rpm}$ motor driving a $60\ \text{rpm}$ load: both shafts, the ratio, and the load speed in rad/s. (3 marks)

<details><summary>Solution</summary>

![Gear sizing: motor shaft at 2400 rpm geared 40 to 1 down to a load shaft at 60 rpm = 6.28 rad/s; ideal torque multiplies by 40 (times efficiency in practice)](images/logic-cp3-gear.svg)

What to check:
- motor and load as separate shafts with the gear between (1 mark);
- ratio stated as $2400/60 = 40{:}1$ (1 mark);
- load speed converted: $60\ \text{rpm} = 6.28\ \text{rad/s}$ (1 mark).

**Revise:** [[mechatronics/27-designing-an-actuator-system|27 — Designing an Actuator System]].

</details>

## Question 18
<!-- q: open id="b58c3443" marks="6" -->

Write the state-table rows (outputs, exit condition, interlock) for Fill → Heat → Hold → Drain for the lesson-28 batch tank, with durations Fill 25 s, Heat 20 s, Hold 15 s, Drain 10 s. Then compute (a) the sequential cycle time and (b) the cycle time if heating may start when level passes 80% at $20\ \text{s}$ (fill still ends at $25\ \text{s}$). (6 marks)

<details><summary>Solution</summary>

Rows (1 mark each for outputs+exit, 1 for interlock): Fill — fill valve on, exit level-high; Heat — heater on, exit temperature-ok, **interlock level-low present** (no dry heat); Hold — stirrer on, exit timer done at 15 s; Drain — drain valve on, exit level-low false, back to Fill.

(a) Sequential: $25 + 20 + 15 + 10 = \mathbf{70\ \text{s}}$ (1 mark). (b) Overlap earned $= 25 - 20 = 5\ \text{s}$ (heater starts at 20, fill ends 25), cycle $= 70 - 5 = \mathbf{65\ \text{s}}$ (1 mark, condition named: level ≥ 80% sensed, interlock still enforced).

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|28 — Supervisory and Sequential Control]].

</details>

## About this checkpoint

Checkpoint 3 of 3: [[mechatronics/01-what-mechatronics-is|lesson 01]]–[[mechatronics/28-supervisory-and-sequential-control|lesson 28]] (whole subject so far), leaning on section F (21–28), each F lesson examined at least once. Every number is asserted in `scripts/diagrams/mechatronics_logic.py` (wave-16 check block); fresh sketch pictures are generated there. Fresh numbers throughout; no past paper is reproduced.
