---
id: 80939e4a-7b31-436c-a4e7-c773c3a9ec97
kind: reference
---

# Mechatronics Question Bank

Extra practice questions for the whole mechatronics subject (SSG 415 core plus the SSG 515/519 robotics follow-on), grouped by section, each with a worked solution. Use it alongside the end-of-lesson quizzes, the three checkpoint exams (after [[mechatronics/09-measuring-temperature|lesson 09]], [[mechatronics/18-electrical-systems-and-analogies|lesson 18]] and [[mechatronics/28-supervisory-and-sequential-control|lesson 28]]) and the three mock exams. Each question points to the lesson that teaches the method (**Revise:**), and each solution is hidden until you attempt it.

**How to use this:** try each question closed-book on paper first, with fresh numbers worked in full — formula, knowns, values, bold answer — then open the solution and mark step by step.

**Where the questions come from:** all questions here are **written from the lessons** with fresh numbers. No paper question is reproduced here. The SSG 415 past papers, quizzes and tutorial have their own page, the [[mechatronics/ssg-415-question-bank|SSG 415 question bank]]. Teaching values in solutions are the lessons' teaching values unless the question states otherwise.

## A. Mechatronics fundamentals

[[mechatronics/01-what-mechatronics-is|Lesson 01]]–[[mechatronics/04-examples-of-mechatronic-systems|lesson 04]]: what mechatronics is, its five elements, the design process, and real integrated systems.

### The missing element (from the lessons)

**A product integrates a beautifully modelled mechanism, sensors, signal processing and control software, but has no way to get its readings into a computer or log them for later analysis. Which of the five elements is missing, and what breaks?**

<details><summary>Solution</summary>

**Software and data acquisition** — the fifth element. Without it the sensed data never becomes usable records/decisions inside the product's computing: modelling, sensing, signals and logic exist, but nothing acquires, stores or presents the measurements properly. See the five-elements list in order in the lesson.

**Revise:** [[mechatronics/02-the-five-elements-of-mechatronics|02 — The Five Elements of Mechatronics]].

</details>

### Where modelling sits (from the lessons)

**In the design process, a team builds prototypes first and writes equations only after testing fails. What order does the course prescribe, and why does modelling come before prototyping?**

<details><summary>Solution</summary>

Recognise need → functional specification → **first-principle mathematical modelling** → sensor/actuator selection against the model → detailed design → prototyping (incl. hardware-in-the-loop) → deployment. Modelling first means selection and design are checked against equations before metal is cut; prototyping then *verifies* the model instead of discovering the physics by failure.

**Revise:** [[mechatronics/03-the-mechatronic-design-process|03 — The Mechatronic Design Process]].

</details>

### Integration in ESC (from the lessons)

**Electronic stability control brakes individual wheels to stop a spin. Name its sense, decide and act parts, and say what a purely mechanical system could not do here.**

<details><summary>Solution</summary>

Sense: accelerometers/yaw-rate (and wheel speeds). Decide: controller comparing actual motion with steering intent. Act: the ABS hydraulic valves braking single wheels. A mechanical linkage can only apply the same brake force everywhere it is pressed; it cannot measure yaw error, choose one wheel, and pulse its pressure in milliseconds — that closed-loop integration is the mechatronic content.

**Revise:** [[mechatronics/04-examples-of-mechatronic-systems|04 — Examples of Mechatronic Systems]].

</details>

### The word itself (from the lessons)

**Where does “mechatronics” come from, and what changed historically from pure machines to today's integrated systems?**

<details><summary>Solution</summary>

Mechanics + electronics: the term marks the merger of mechanical engineering with electronics (later computing/control) designed together. Historically: pure mechanical devices → electrical drives added → automatic/electronic control → digital continuous control → today's integrated hardware-plus-software products, where the software/sensing is designed *with* the mechanism from the start rather than bolted on.

**Revise:** [[mechatronics/01-what-mechatronics-is|01 — What Mechatronics Is]].

</details>

## B. Sensors and measurement

[[mechatronics/05-sensors-and-transducers|Lesson 05]]–[[mechatronics/12-designing-a-sensor-system|lesson 12]]: transducers, performance characteristics, classification, uncertainty, and measuring temperature, vibration, pressure/flow and sensor-system design.

### Spring transducer, fresh numbers (from the lessons)

**A spring transducer has $K = 320\ \text{N/m}$ and stretches $0.075\ \text{m}$. Using $F = Ky$, what force in newtons acts?**

<details><summary>Solution</summary>

$F = 320 \times 0.075 = \mathbf{24\ \text{N}}$.

**Revise:** [[mechatronics/05-sensors-and-transducers|05 — Sensors and Transducers]].

</details>

### Falling sensitivity (from the lessons)

**A displacement sensor gives $5.0\ \text{V}$ at $0\ \text{mm}$ and $2.0\ \text{V}$ at $75\ \text{mm}$. What is its sensitivity in mV/mm, with sign?**

<details><summary>Solution</summary>

$S = (2.0 - 5.0)/75 = -3.0/75 = -0.040\ \text{V/mm} = \mathbf{-40\ \text{mV/mm}}$ — magnitude $40$, minus sign because output falls as displacement rises.

**Revise:** [[mechatronics/06-sensor-performance-characteristics|06 — Sensor Performance Characteristics]].

</details>

### Area uncertainty (from the lessons)

**A circle's area is $A = \pi r^2$ with $r$ known to $\pm 2\ \%$. What is the relative uncertainty in $A$?**

<details><summary>Solution</summary>

Power rule: component $= 2 \times 2\ \% = \mathbf{4\ \%}$ (single variable, no combination needed).

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]].

</details>

### Thermistor divider, fresh values (from the lessons)

**In the lesson divider ($V_s = 5\ \text{V}$), the fixed resistor is $20\ \text{k}\Omega$ and the thermistor is $10\ \text{k}\Omega$. What node voltage results?**

<details><summary>Solution</summary>

$V = 5 \times 20/(10 + 20) = 100/30 = \mathbf{3.33\ \text{V}}$ (fixed resistor below the thermistor, [[mechatronics/09-measuring-temperature|lesson 9]]'s wiring).

**Revise:** [[mechatronics/09-measuring-temperature|09 — Measuring Temperature]].

</details>

## C. Modelling mechanical systems

[[mechatronics/13-mechanical-system-elements|Lesson 13]]–[[mechatronics/17-block-diagram-reduction|lesson 17]]: elements, networks, transfer functions and block-diagram reduction.

### Two-link FK, fresh pose (from the lessons)

**Links $1.2\ \text{m}$ and $0.8\ \text{m}$ at $\theta_1 = 40^\circ$, $\theta_2 = 50^\circ$. What is the hand position $(x, y)$ in metres (3 s.f.)?**

<details><summary>Solution</summary>

Link 2 absolute angle $= 90^\circ$: $x = 1.2\cos 40^\circ + 0.8\cos 90^\circ = 0.919 + 0 = \mathbf{0.919\ \text{m}}$; $y = 1.2\sin 40^\circ + 0.8\sin 90^\circ = 0.771 + 0.8 = \mathbf{1.571\ \text{m}}$.

**Revise:** [[mechatronics/30-forward-and-inverse-kinematics|30 — Forward and Inverse Kinematics]].

</details>

### Poles of a damped arm (from the lessons)

**$M = 2\ \text{kg}$, $f = 6\ \text{N·s/m}$, $K = 18\ \text{N/m}$. Find the poles of $Ms^2 + fs + K = 0$ and describe the motion.**

<details><summary>Solution</summary>

Divide by 2: $s^2 + 3s + 9 = 0$; discriminant $9 - 36 < 0$, poles $s = -1.5 \pm j\sqrt{27}/2 = \mathbf{-1.5 \pm 2.60j}$. Complex pair in the left half-plane: the mass oscillates while settling (underdamped).

**Revise:** [[mechatronics/15-transfer-functions|15 — Transfer Functions]].

</details>

### Series–parallel–feedback number (from the lessons)

**Forward path: $G_1 = 5$ in series with the parallel pair $G_2 = 2$, $G_3 = 3$ added; negative feedback $H = 0.1$ around the whole forward path. What is $C/R$?**

<details><summary>Solution</summary>

Forward gain $= 5 \times (2 + 3) = 25$; closed loop $= 25/(1 + 25 \times 0.1) = 25/3.5 = \mathbf{7.14}$.

**Revise:** [[mechatronics/17-block-diagram-reduction|17 — Block Diagram Reduction]].

</details>

### Writing coupled equations (from the lessons)

**Mass $M_1$ is held from a ceiling by spring $K_1$ (force $F$ on it); mass $M_2$ hangs below $M_1$ on spring $K_2$ and damper $f_2$. Write both node equations and one sign check.**

<details><summary>Solution</summary>

$M_1\ddot{x}_1 + K_1x_1 + K_2(x_1 - x_2) + f_2(\dot{x}_1 - \dot{x}_2) = F$ and $M_2\ddot{x}_2 + K_2(x_2 - x_1) + f_2(\dot{x}_2 - \dot{x}_1) = 0$. Check: the $K_2$ (and $f_2$) terms appear with opposite signs in the two equations — Newton's third law at the coupler; a same-sign pair is certainly wrong.

**Revise:** [[mechatronics/14-translational-systems|14 — Translational Systems: Free-Body Diagrams and Networks]].

</details>

## D. Electrical analogies

[[mechatronics/18-electrical-systems-and-analogies|Lesson 18]]–[[mechatronics/19-two-mass-coupled-systems|lesson 19]]: the two analogies and the two-train-car system end to end.

### Force–voltage values (from the lessons)

**A mass–spring–damper has $M = 5\ \text{kg}$, $f = 10\ \text{N·s/m}$, $K = 25\ \text{N/m}$. Give its force–voltage circuit element values.**

<details><summary>Solution</summary>

$L = M = \mathbf{5\ \text{H}}$, $R = f = \mathbf{10\ \Omega}$, $C = 1/K = \mathbf{0.04\ \text{F}}$, in series; source $e = F$, loop current $i = v$.

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|18 — Electrical Systems and the Two Analogies]].

</details>

### Force–current values (from the lessons)

**For the same system, give the force–current values.**

<details><summary>Solution</summary>

$C = M = \mathbf{5\ \text{F}}$, $R = 1/f = \mathbf{0.1\ \Omega}$, $L = 1/K = \mathbf{0.04\ \text{H}}$, in parallel; source $i = F$, node voltage $e = v$. Note $R$ is reciprocal here, direct in force–voltage — the classic slip.

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|18 — Electrical Systems and the Two Analogies]].

</details>

### Train-car steady position (from the lessons)

**Two-train-car system with $K_1 = 6\ \text{N/m}$, $K_2 = 3\ \text{N/m}$ (coupler, wall). A held force $F = 18\ \text{N}$ on car 1 settles it. Using $Y_1/F = 1/K_1 + 1/K_2$ at steady state, find $y_1$.**

<details><summary>Solution</summary>

$y_1 = 18 \times (1/6 + 1/3) = 18 \times 0.5 = \mathbf{9\ \text{m}}$ — the two springs in series at rest, as the $s \to 0$ limit requires.

**Revise:** [[mechatronics/19-two-mass-coupled-systems|19 — Two-Mass Coupled Systems and Analogies]].

</details>

### Why two analogies (from the lessons)

**Both analogies reproduce the mechanical equations exactly. Why keep two, and how do their drawings differ for a coupling element?**

<details><summary>Solution</summary>

They are duals: force–current copies the mechanical network (parallel stays parallel, node equations), force–voltage flips series/parallel (loop equations, coupling in a shared branch). Keeping both lets the analyst choose the drawing that fits the question (intuition of force-as-push vs network fidelity) — correctness is identical, convenience is not.

**Revise:** [[mechatronics/19-two-mass-coupled-systems|19 — Two-Mass Coupled Systems and Analogies]].

</details>

## E. Digital logic

[[mechatronics/20-karnaugh-maps|Lesson 20]]: Karnaugh maps and Boolean minimisation.

### Odd-minterm group (from the lessons)

**$F = \sum m(1,3,9,11)$ over $ABCD$. Find a minimal term covering all four.**

<details><summary>Solution</summary>

Minterms $0001, 0011, 1001, 1011$: $B = 0$ and $D = 1$ throughout (group of 4): $\mathbf{F = B'D}$ (2 literals). $A$ and $C$ vary and drop out.

**Revise:** [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]].

</details>

### Gate delay (from the lessons)

**A sum-of-products path runs NOT (4 ns) → AND (8 ns) → OR (10 ns). What is the worst-case propagation delay?**

<details><summary>Solution</summary>

$4 + 8 + 10 = \mathbf{22\ \text{ns}}$ along the slowest path (all three levels through an inverted literal term).

**Revise:** [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]].

</details>

### Don't-cares completing a half (from the lessons)

**$F = \sum m(4,5,6,7) + \sum d(12,13,14,15)$. What is the minimal expression, and what did the don't-cares buy?**

<details><summary>Solution</summary>

Ones are $B = 1, C$ anything with $A = 0$... precisely: minterms $0100$–$0111$ plus don't-cares $1100$–$1111$ fill the whole $B = 1$ half (group of 8): $\mathbf{F = B}$ (1 literal). Forced to 0, the don't-cares would block the group-of-8, leaving smaller groups — the don't-cares bought the doubling from 4 to 8 cells (one literal saved, terms merged).

**Revise:** [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]].

</details>

### Corners wrap (from the lessons)

**$F = \sum m(0,2,8,10)$. What term do the four corners give, and how many literals?**

<details><summary>Solution</summary>

Corners are neighbours through wrap-around in both axes; $B = 0, D = 0$ throughout: $\mathbf{F = B'D'}$, **2 literals** (one group of 4).

**Revise:** [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]].

</details>

## F. Signals, actuators and control

[[mechatronics/21-analogue-signal-processing|Lesson 21]]–[[mechatronics/28-supervisory-and-sequential-control|lesson 28]]: analogue conditioning, counters/timers, LabVIEW dataflow, solenoids/relays, fluid power, smart actuators, actuator design, supervisory/sequential control.

### Inverting gain, fresh values (from the lessons)

**An inverting amplifier has $R_f = 82\ \text{k}\Omega$, $R_{in} = 10\ \text{k}\Omega$. What is its gain?**

<details><summary>Solution</summary>

$A = -82/10 = \mathbf{-8.2}$.

**Revise:** [[mechatronics/21-analogue-signal-processing|21 — Analogue Signal Processing]].

</details>

### Counter division (from the lessons)

**An $8\ \text{MHz}$ clock feeds a 7-bit counter. What frequency appears at its most significant output, in kilohertz?**

<details><summary>Solution</summary>

Modulus $2^7 = 128$; $8\,000\,000/128 = 62\,500\ \text{Hz} = \mathbf{62.5\ \text{kHz}}$.

**Revise:** [[mechatronics/22-counters-and-timers|22 — Counters and Timers]].

</details>

### Cylinder force, fresh bore (from the lessons)

**A hydraulic cylinder bore is $100\ \text{mm}$ at $6\ \text{MPa}$. What push force in kilonewtons results?**

<details><summary>Solution</summary>

$A = \pi \times 0.1^2/4 = 7.85 \times 10^{-3}\ \text{m}^2$; $F = 6 \times 10^6 \times 7.85 \times 10^{-3} = \mathbf{47.1\ \text{kN}}$.

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|25 — Hydraulic and Pneumatic Actuators]].

</details>

### Overlapped cycle (from the lessons)

**Durations Fill 15 s, Heat 20 s, Hold 10 s, Drain 5 s run in sequence with a permitted 4 s overlap. What is the cycle time?**

<details><summary>Solution</summary>

Sequential sum $= 50\ \text{s}$; minus earned overlap: $\mathbf{46\ \text{s}}$.

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|28 — Supervisory and Sequential Control]].

</details>

## G. Robotic systems

[[mechatronics/29-serial-and-parallel-manipulators|Lesson 29]]–[[mechatronics/37-compliant-motion-and-obstacle-avoidance|lesson 37]]: manipulators, kinematics, numerical IK, redundancy/singularities, performance, parallel machines, dynamics, grasping, compliant motion.

### Elbow angle size (from the lessons)

**Unit links reaching $(0.5, 1.5)$: what is $|\theta_2|$ in degrees?**

<details><summary>Solution</summary>

$\cos\theta_2 = (0.25 + 2.25 - 1 - 1)/(2 \times 1 \times 1) = 0.25$; $|\theta_2| = \cos^{-1}(0.25) = \mathbf{75.5^\circ}$ (report both signs).

**Revise:** [[mechatronics/30-forward-and-inverse-kinematics|30 — Forward and Inverse Kinematics]].

</details>

### Manipulability at 60° (from the lessons)

**Links $1.8\ \text{m}$ and $1.0\ \text{m}$ at elbow $60^\circ$: what is $w = l_1l_2|\sin\theta_2|$ (3 s.f.)?**

<details><summary>Solution</summary>

$w = 1.8 \times 1.0 \times \sin 60^\circ = \mathbf{1.56}$.

**Revise:** [[mechatronics/32-redundancy-and-singularities|32 — Redundancy and Singularities]].

</details>

### Gravity torque at rest (from the lessons)

**A one-link arm $m = 5\ \text{kg}$, $a = 1\ \text{m}$ is held at $45^\circ$ from hanging, at rest. What gravity torque must the joint supply (N·m, 3 s.f.)?**

<details><summary>Solution</summary>

$\tau_g = \tfrac12 mga\sin\theta = 0.5 \times 5 \times 9.81 \times 1 \times \sin 45^\circ = \mathbf{17.3\ \text{N·m}}$ (inertia term zero at rest).

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### Grasp quality, symmetric case (from the lessons)

**Two contacts at $(0.5, 0)$ and $(0, 0.5)\ \text{m}$ each press with $8\ \text{N}$. What is $Q = \sum r_iF_i$?**

<details><summary>Solution</summary>

$r_1 = r_2 = 0.5\ \text{m}$; $Q = 8(0.5) + 8(0.5) = \mathbf{8\ \text{N·m}}$.

**Revise:** [[mechatronics/36-multi-fingered-grasping|36 — Multi-Fingered Grasping]].

</details>

## About this question bank

Practice bank only (no timer, no marks): 28 questions, four per section A–G, all written from the lessons with fresh numbers — no past SSG 415/515 paper is held in the vault's sources, so none is reproduced and no paper format is claimed. Every number is asserted in the wave-16 check blocks of `scripts/diagrams/mechatronics_models.py`, `mechatronics_robotics.py` and `mechatronics_logic.py` before use.
