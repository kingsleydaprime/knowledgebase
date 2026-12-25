---
id: 747edd00-2989-42e1-85ce-dc7a0f30e901
kind: checkpoint
minutes: 60
---

# Checkpoint 2: Sensors, Modelling and Analogies

A 1-hour test on [[mechatronics/01-what-mechatronics-is|lesson 01]] to [[mechatronics/18-electrical-systems-and-analogies|lesson 18]], leaning on the newest: mechanical system elements, translational and rotational modelling, transfer functions, block diagrams, and electrical analogies, with the sensor sections (01–12) revisited. Take it when you have finished [[mechatronics/18-electrical-systems-and-analogies|lesson 18]], before Two-Mass Coupled Systems ([[mechatronics/19-two-mass-coupled-systems|lesson 19]]).

**Instructions:** answer **all 18 questions**. The paper is out of $60$ marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; the longer ones and the diagrams are marked against the worked answers after you submit. All questions use fresh numbers.

## Question 1
<!-- q: mcq id="bfc5e934" marks="3" -->

Which list names mechatronics' five elements in order?

- [x] Physical modelling; sensors and actuators; signals and systems; computers and logic systems; software and data acquisition
- [ ] Sensors and actuators; physical modelling; software and data acquisition; signals and systems; computers and logic systems
- [ ] Mechanics; electronics; control; software; sensors
- [ ] Design; modelling; manufacture; test; deploy

<details><summary>Solution</summary>

The first — the course's five building blocks, in order. The third collapses modelling into "mechanics" and drops signals/systems as its own element.

**Revise:** [[mechatronics/02-the-five-elements-of-mechatronics|02 — The Five Elements of Mechatronics]].

</details>

## Question 2
<!-- q: gap id="88a33284" marks="3" answers="linear variable differential transformer;displacement|position" -->

An LVDT (___) turns ___ of its core into a proportional voltage.

<details><summary>Solution</summary>

**Linear variable differential transformer**; **displacement** (position) of the movable core. Three coils, core shifts the induced voltages differentially — motion/position family, [[mechatronics/05-sensors-and-transducers|lesson 5]].

**Revise:** [[mechatronics/05-sensors-and-transducers|05 — Sensors and Transducers]].

</details>

## Question 3
<!-- q: mcq id="6b56efde" marks="3" -->

A digital temperature sensor reports in steps of $0.5\ ^\circ\text{C}$. Its resolution is $0.5\ ^\circ\text{C}$, while its sensitivity is $10\ \text{mV}/^\circ\text{C}$ into the converter. Which statement is correct?

- [x] Resolution is the smallest detectable change; sensitivity is output change per input change — different quantities
- [ ] Resolution $0.5$ means sensitivity must also be $0.5$
- [ ] Sensitivity $10\ \text{mV}/^\circ\text{C}$ means it can detect $0.01\ ^\circ\text{C}$

<details><summary>Solution</summary>

The first. A sensor can be sensitive (big volts per degree) yet coarse (steps of $0.5^\circ$): sensitivity is slope, resolution is smallest detectable step. Swapping them is pitfall two in [[mechatronics/06-sensor-performance-characteristics|lesson 6]].

**Revise:** [[mechatronics/06-sensor-performance-characteristics|06 — Sensor Performance Characteristics]].

</details>

## Question 4
<!-- q: exact id="5ad18573" marks="3" answer="4.1231" sigfigs="3" -->
A result is $q = x^2y$. Relative uncertainties: $x$ is $2\ \%$, $y$ is $1\ \%$. What is the relative uncertainty of $q$ in percent (3 s.f.)? (3 marks)

<details><summary>Solution</summary>

$\sqrt{(2 \times 2)^2 + (1 \times 1)^2} = \sqrt{17} = \mathbf{4.12\ \%}$.

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]].

</details>

## Question 5
<!-- q: exact id="2e9b75e3" marks="3" answer="50" tolerance="0.01" -->
A Pt100 ($R = 100(1 + 0.00385T)$) measures $119.25\ \Omega$. What is the temperature in degrees Celsius? (3 marks)

<details><summary>Solution</summary>

$T = (119.25/100 - 1)/0.00385 = 0.1925/0.00385 = \mathbf{50\ ^\circ\text{C}}$.

**Revise:** [[mechatronics/09-measuring-temperature|09 — Measuring Temperature]].

</details>

## Question 6
<!-- q: exact id="3d636101" marks="3" answer="2.665" sigfigs="3" -->
A thermocouple with $S = 41\ \mu\text{V}/^\circ\text{C}$ sees a junction difference of $65\ ^\circ\text{C}$. What voltage, in millivolts (3 s.f.), does it produce? (3 marks)

<details><summary>Solution</summary>

$V = 41 \times 65 = 2665\ \mu\text{V} = \mathbf{2.67\ \text{mV}}$ (a difference voltage — absolute temperature needs the reference added).

**Revise:** [[mechatronics/09-measuring-temperature|09 — Measuring Temperature]].

</details>

## Question 7
<!-- q: exact id="b9ef33e9" marks="3" answer="36" tolerance="0.01" -->
A damper has $f = 30\ \text{N·s/m}$. Its ends move at $0.8\ \text{m/s}$ and $-0.4\ \text{m/s}$ (opposite directions). Using $F = f(v_1 - v_2)$, what force in newtons does it exert? (3 marks)

<details><summary>Solution</summary>

$v_1 - v_2 = 0.8 - (-0.4) = 1.2\ \text{m/s}$; $F = 30 \times 1.2 = \mathbf{36\ \text{N}}$.

**Revise:** [[mechatronics/13-mechanical-system-elements|13 — Mechanical System Elements]].

</details>

## Question 8
<!-- q: mcq id="62a6f939" marks="3" -->

With $D = d/dt$, which line gives mass, damper and spring forces (one end fixed) in that order?

- [ ] $F = M Dx,\ F = fD^2x,\ F = Kx$
- [x] $F = MD^2x,\ F = fDx,\ F = Kx$
- [ ] $F = Mx,\ F = KDx,\ F = fD^2x$

<details><summary>Solution</summary>

The middle: mass second derivative, damper first, spring bare displacement — the pattern of all of section C in one line.

**Revise:** [[mechatronics/13-mechanical-system-elements|13 — Mechanical System Elements]].

</details>

## Question 9
<!-- q: sketch id="050c08ac" marks="6" -->

Draw the mechanical network for: spring $K_1$ and damper $f_1$ in parallel hold mass $M_1$ from a ceiling (force $F$ on $M_1$, displacement $x_1$ down); spring $K_2$ joins $M_1$ to mass $M_2$ below ($x_2$ down). Then write both node equations. (6 marks)

<details><summary>Solution</summary>

![Mechanical network: node x1 with force F, mass M1, damper f1 and spring K1 to the reference; spring K2 between x1 and x2; mass M2 from x2 to the reference](images/model-cp2-network.svg)

What to check:
- two nodes $x_1, x_2$ plus the reference line;
- $F, M_1, f_1, K_1$ all between $x_1$ and the reference (2 marks for correct placement);
- $K_2$ between the nodes, $M_2$ from $x_2$ to the reference;
- equations $M_1\ddot{x}_1 + f_1\dot{x}_1 + K_1x_1 + K_2(x_1 - x_2) = F$ and $M_2\ddot{x}_2 + K_2(x_2 - x_1) = 0$ with mirrored coupling signs (2 marks equations, 2 marks diagram).

**Revise:** [[mechatronics/14-translational-systems|14 — Translational Systems: Free-Body Diagrams and Networks]].

</details>

## Question 10
<!-- q: open id="40e96124" marks="6" -->

A frictionless floor: spring $K$ joins a wall to a massless point $P$ (displacement $y_2$); damper $f$ joins $P$ to mass $M$ (displacement $y_1$, positive away from wall); force $F$ pushes $M$ away from the wall. Write both differential equations and say why the second has no inertia term. (6 marks)

<details><summary>Solution</summary>

Mass node $y_1$: $M\ddot{y}_1 + f(\dot{y}_1 - \dot{y}_2) = F$ (2 marks: inertia + damper difference + source). Massless node $y_2$: $f(\dot{y}_2 - \dot{y}_1) + Ky_2 = 0$ (2 marks). No $M\ddot{y}_2$ term because $P$ subtends no mass — its equation is force balance only (1 mark), and it is still needed: it links spring and damper forces, without which $y_2$ is undetermined (1 mark).

**Revise:** [[mechatronics/14-translational-systems|14 — Translational Systems: Free-Body Diagrams and Networks]].

</details>

## Question 11
<!-- q: exact id="c907284d" marks="3" answer="-4" tolerance="0.01" -->
A transfer function's characteristic equation is $s^2 + 6s + 8 = 0$. What is its more negative pole? (3 marks)

<details><summary>Solution</summary>

$s^2 + 6s + 8 = (s + 2)(s + 4)$: poles $-2$ and $\mathbf{-4}$.

**Revise:** [[mechatronics/15-transfer-functions|15 — Transfer Functions]].

</details>

## Question 12
<!-- q: exact id="6d267a7b" marks="3" answer="3" tolerance="0.01" -->
A mass–spring–damper has $X(s)/F(s) = 1/(Ms^2 + fs + K)$ with $K = 25\ \text{N/m}$. A held force of $75\ \text{N}$ settles it. What is the steady displacement in metres? (3 marks)

<details><summary>Solution</summary>

Steady state $s \to 0$: $x = F/K = 75/25 = \mathbf{3\ \text{m}}$.

**Revise:** [[mechatronics/15-transfer-functions|15 — Transfer Functions]].

</details>

## Question 13
<!-- q: exact id="557580f3" marks="3" answer="24" tolerance="0.01" -->
A disc has $J = 0.6\ \text{kg·m}^2$ and angular acceleration $\alpha = 40\ \text{rad/s}^2$ with spring and damper torques momentarily zero. Using $T = J\alpha$, what torque in N·m accelerates it? (3 marks)

<details><summary>Solution</summary>

$T = 0.6 \times 40 = \mathbf{24\ \text{N·m}}$.

**Revise:** [[mechatronics/16-rotational-systems|16 — Rotational Systems]].

</details>

## Question 14
<!-- q: mcq id="544bc8c7" marks="3" -->

In the exam's $J$–$K$–$f$ rotational system, $\theta_1(s)/T(s)$ has a lone factor $s$ in its denominator. What does that pole at the origin mean physically?

- [x] Nothing springs $\theta_1$ to the wall: a held torque makes it keep turning (integrator)
- [ ] The system is unstable and must be repaired
- [ ] The torque input is zero

<details><summary>Solution</summary>

A pole at $s = 0$ integrates: held torque winds the shaft once, then the assembly rotates steadily against the damper. No spring to ground at $\theta_1$, no fixed final angle.

**Revise:** [[mechatronics/16-rotational-systems|16 — Rotational Systems]].

</details>

## Question 15
<!-- q: exact id="0be7316e" marks="3" answer="3" tolerance="0.01" -->
A negative-feedback loop has forward gain $G = 12$ and feedback $H = 0.25$ (constants). What is $C/R$? (3 marks)

<details><summary>Solution</summary>

$C/R = G/(1 + GH) = 12/(1 + 3) = \mathbf{3}$.

**Revise:** [[mechatronics/17-block-diagram-reduction|17 — Block Diagram Reduction]].

</details>

## Question 16
<!-- q: sketch id="9f4194cf" marks="3" -->

Draw the block diagram for this system and give its overall $C/R$ (numerical): $R$ enters a summing junction (minus $C$ feedback through $H = 0.5$), passes through $G_1 = 3$ then $G_2 = 2$ in series to give $C$. (3 marks)

<details><summary>Solution</summary>

![Block diagram with numbers: R minus 0.5 C through block 3 then block 2 to C; overall C/R = 6/(1+3) = 1.5](images/model-cp2-bd.svg)

What to check:
- summing junction with $+$ from $R$, $-$ from the $0.5$ feedback branch;
- blocks $3$ then $2$ in series on the forward path;
- $C/R = (3 \times 2)/(1 + 3 \times 2 \times 0.5) = 6/4 = \mathbf{1.5}$ stated.

**Revise:** [[mechatronics/17-block-diagram-reduction|17 — Block Diagram Reduction]].

</details>

## Question 17
<!-- q: exact id="6306eaad" marks="3" answer="0.008" tolerance="0.0001" -->
In a force–voltage analogue, a spring has $K = 125\ \text{N/m}$. What capacitance in farads represents it? (3 marks)

<details><summary>Solution</summary>

$C = 1/K = 1/125 = \mathbf{0.008\ \text{F}}$.

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|18 — Electrical Systems and the Two Analogies]].

</details>

## Question 18
<!-- q: exact id="b79f70df" marks="3" answer="0.16" tolerance="0.0001" -->
In a force–current analogue, a damper has $f = 6.25\ \text{N·s/m}$. What resistance in ohms represents it? (3 marks)

<details><summary>Solution</summary>

$R = 1/f = 1/6.25 = \mathbf{0.16\ \Omega}$ (force–current maps friction to conductance; $6.25\ \Omega$ would be the force–voltage value).

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|18 — Electrical Systems and the Two Analogies]].

</details>

## About this checkpoint

Checkpoint 2 of 3: [[mechatronics/01-what-mechatronics-is|lesson 01]]–[[mechatronics/18-electrical-systems-and-analogies|lesson 18]], leaning on sections C–D (modelling, transfer functions, block diagrams, analogies), with section B revisited. Every number is asserted in `scripts/diagrams/mechatronics_models.py` (wave-16 check block); fresh sketch pictures are generated there. Numbers are fresh throughout; no past paper is reproduced.
