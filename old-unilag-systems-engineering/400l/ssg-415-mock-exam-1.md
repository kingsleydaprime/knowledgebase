---
id: daad2aed-64f5-4e0b-ba61-b910a6848942
kind: exam
minutes: 120
choose: 4
---

# SSG 415 Mock Exam 1: The 2025/2026 Paper

This is the real 2025/2026 SSG 415 (Mechatronics and Robotic Systems) exam, set out as a timed paper. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Questions 1 and 2, and any two of Questions 3 to 6**, four questions in all. Questions 1 and 2 carry 20 marks each and the others 15 each, so the paper is out of 70 marks. Time allowed: **2 hours**, about 35 minutes for each of the first two questions and 25 minutes for each of the others. The app counts your best four questions, so make sure Questions 1 and 2 are among them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Mechatronics in a factory
<!-- q: open id="6b02dd19" marks="4" -->

Explain how mechanical systems, electronics, and computing work together in a manufacturing plant to form a mechatronic system. Illustrate your explanation with one suitable real-world example. (4 marks)

<details><summary>Solution</summary>

Each part does a job that the others can't do **(3 marks, 1 each)**:

1. **Mechanical systems** do the physical work: frames, joints, grippers and conveyor belts hold and move the product.
2. **Electronics** connect the machine to the computer: sensors turn position, force and speed into electrical signals, and drives feed power to the motors.
3. **Computing** makes the decisions: a controller reads the sensors, compares them with what is wanted, and sends new commands many times a second.

**Example (1 mark):** a welding robot in a car factory. The arm (mechanical) carries the torch, the encoders and motor drives (electronics) report and move each joint, and the controller (computing) corrects the path while the arm is moving. The three are designed together, so the robot is faster and more accurate than a machine with a computer added at the end. That gain is called **synergy**.

**Revise:** [[mechatronics/01-what-mechatronics-is|What Mechatronics Is]], [[mechatronics/04-examples-of-mechatronic-systems|Examples of Mechatronic Systems]].

</details>

### (b) Designing an automated assembly line
<!-- q: open id="1db6805a" marks="4" -->

Explain the key stages involved in the mechatronic design process for an automated assembly line. Support your explanation with a simple process flow diagram. (4 marks)

<details><summary>Solution</summary>

**The stages (2 marks).**

1. **Modelling and simulation.** State the need (for example, 600 parts an hour with nobody in the danger zone), write the specification, model the arm and belt roughly, choose sensors and actuators, model again in detail, design the control, and optimise.
2. **Prototyping.** Test the real controller against a simulated line. This is **hardware-in-the-loop** simulation, and it lets you try a jam or a motor fault safely.
3. **Deployment and life cycle.** Load the tested software on the real line, then maintain, service and upgrade it.

**The flow diagram (2 marks).**

![The mechatronic design process as a vertical flow: recognition of the need, conceptual design and specification, first modelling, sensor and actuator selection, detailed modelling, control system design, design optimisation, hardware-in-the-loop prototyping, then deployment and life cycle, with feedback arrows going back to earlier stages](../../mechatronics/images/mecha-design-process.svg)

**What to check in your drawing:**

- It starts with the need and ends with deployment and life cycle.
- Sensors and actuators are chosen after the first model and before the detailed model.
- At least one arrow goes **back** to an earlier stage, because the process is a loop.

**Revise:** [[mechatronics/03-the-mechatronic-design-process|The Mechatronic Design Process]].

</details>

### (c) Four systems in a car
<!-- q: open id="f0e1b8b0" marks="3" -->

Explain the operation of four mechatronic systems used in the automotive industry, highlighting the role of integration in each case. (3 marks)

<details><summary>Solution</summary>

Three quarters of a mark for each system with its integration **(3 marks)**:

| System | How it works | What integration adds |
| --- | --- | --- |
| **Anti-lock braking (ABS)** | wheel-speed sensors spot a wheel about to lock, and the controller opens a valve to ease that brake | a plain brake can only press harder; this one releases and presses again many times a second |
| **Engine management** | sensors read air flow, throttle, oxygen and temperature, and the control unit sets the fuel and the spark | more power, less fuel and cleaner exhaust at the same time |
| **Electric power steering** | a torque sensor feels the driver's effort, and a motor adds help | light steering when parking and firm steering at speed, changed in software |
| **Stability control (ESC)** | a yaw sensor spots a skid, and the controller brakes one wheel | it reuses the ABS valves, and reacts faster than a driver |

All four run the same loop: **sense, decide, act**.

**Revise:** [[mechatronics/04-examples-of-mechatronic-systems|Examples of Mechatronic Systems]].

</details>

### (d) The datasheet for a drone's sensors
<!-- q: open id="30d6ed4d" marks="3" -->

Explain the importance of a sensor datasheet when selecting sensors for position and speed measurement in an autonomous drone, and how it ensures system requirements are satisfied. (3 marks)

<details><summary>Solution</summary>

A **datasheet** is the maker's document that states a sensor's tested numbers **(1 mark)**.

You list what the drone needs, then compare each need with the datasheet **(1 mark)**:

- **Range:** a rangefinder that reads 0.2 to 8 m is only good for landing, so flying at 100 m needs a barometer or GPS too.
- **Accuracy:** to land within 10 cm, the stated error must be well under 10 cm.
- **Update rate:** a flight controller that runs 400 times a second needs a motion sensor that is at least as fast.
- **Weight, power, vibration, temperature and output type** must also fit.

A sensor that fails any one of these is rejected **before** it is bought. That is how the datasheet makes sure the requirements are met: by checking, not by hoping **(1 mark)**.

**Revise:** [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]].

</details>

### (e) Four performance characteristics
<!-- q: open id="722770a3" marks="2" -->

List four key performance characteristics of sensors used in industrial automation systems. (2 marks)

<details><summary>Solution</summary>

Any four, half a mark each **(2 marks)**:

1. **Sensitivity:** how much the output changes when the input changes.
2. **Resolution:** the smallest change the sensor can notice.
3. **Accuracy:** how close the reading is to the true value.
4. **Precision:** how close repeated readings are to each other.

Repeatability, linearity, backlash and dynamic range also count.

**Revise:** [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]].

</details>

### (f) Classifying a health monitor's sensors
<!-- q: open id="6ea4fdf3" marks="4" -->

List four criteria used to classify sensors in a wearable health monitoring system and how each criterion influences performance. (4 marks)

<details><summary>Solution</summary>

One mark each, half for the criterion and half for its effect **(4 marks)**:

| Criterion | The two (or more) classes | Effect on a smartwatch |
| --- | --- | --- |
| **Signal character** | analogue or digital | an analogue heart-rate signal needs an amplifier and a converter, and both add error; a digital step count doesn't |
| **Power supply** | active or passive | an active sensor needs a supply, so it drains the battery; a passive one doesn't, but its signal is tiny |
| **Mode of operation** | deflection or null | deflection is quick enough to follow a heartbeat; null is more accurate but slow |
| **Subject of measurement** | optical, thermal, chemical and others | it decides what disturbs the reading: sunlight and movement upset an optical heart-rate sensor |

![Four ways to classify a sensor: signal character, power supply, mode of operation and subject measured, each with examples](../../mechatronics/images/sweep-sensor-classes.svg)

**Revise:** [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]].

</details>

## Question 2

Consider a two-train car system, as shown in Fig. 1, which is commonly used in railway engineering. The system consists of two masses connected by springs and dampers that control the interaction between the two vehicles. The wheels have zero friction.

![Fig. 1: a fixed wall on the left is joined by spring K2 and damper f2 to car M2, with displacement y2 and velocity v2. M2 is joined by spring K1 and damper f1 to car M1, with displacement y1 and velocity v1. A force F pulls M1 to the right](../../mechatronics/images/model-train-system.svg)

### (a) The equations of motion
<!-- q: open id="c3a262a5" marks="5" -->

Formulate and analyze the differential equations governing the motion of the two-train car system. Clearly show how the interaction forces between the masses influence the coupled system dynamics. (5 marks)

<details><summary>Solution</summary>

Draw each car alone, with every force on it.

![Free-body diagrams of the two cars. The coupler pulls car M1 back and car M2 forward with the same force, K1(y1 - y2) + f1(v1 - v2). M1 is also pulled forward by F, and M2 is held back by the wall spring and damper](../../mechatronics/images/model-train-coupling-fbd.svg)

**The two equations, car 1 and then car 2 (3 marks):**

$$M_1\ddot{y}_1 + f_1(\dot{y}_1 - \dot{y}_2) + K_1(y_1 - y_2) = F$$

$$M_2\ddot{y}_2 + f_2\dot{y}_2 + K_2y_2 + f_1(\dot{y}_2 - \dot{y}_1) + K_1(y_2 - y_1) = 0$$

**What the interaction forces do (2 marks).** The interaction force is $f_1(\dot{y}_1 - \dot{y}_2) + K_1(y_1 - y_2)$.

1. It appears in both equations with opposite signs: the coupler pulls car 1 back exactly as hard as it pulls car 2 forward.
2. It depends on the **difference** in motion. If the cars move together, the coupler carries no force.
3. It ties the equations together: $y_2$ is inside car 1's equation, so neither can be solved alone. If $f_1 = K_1 = 0$, the cars separate and $F$ never reaches car 2.

**Revise:** [[mechatronics/19-two-mass-coupled-systems|Two-Mass Coupled Systems]].

</details>

### (b) The two analogies
<!-- q: open id="4ef6c7ef" marks="5" -->

Analyze the two-train car system using both force-voltage and force-current analogies. Compare the resulting electrical models and explain how the choice of analogy affects system representation. (5 marks)

<details><summary>Solution</summary>

Write the equations with velocities first, using $v = \dot{y}$ and $y = \int v\,dt$, because current and voltage take the place of velocity.

**The two sets of equations (3 marks).** Force–voltage: $F \to e$, $v \to i$, $M \to L$, $f \to R$, $K \to 1/C$. The result is two **loop** equations:

$$L_1\frac{di_1}{dt} + R_1(i_1 - i_2) + \frac{1}{C_1}\int(i_1 - i_2)\,dt = e$$

$$L_2\frac{di_2}{dt} + R_2i_2 + \frac{1}{C_2}\int i_2\,dt + R_1(i_2 - i_1) + \frac{1}{C_1}\int(i_2 - i_1)\,dt = 0$$

Force–current: $F \to i$, $v \to e$, $M \to C$, $f \to 1/R$, $K \to 1/L$. The result is two **node** equations:

$$C_1\frac{de_1}{dt} + \frac{1}{R_1}(e_1 - e_2) + \frac{1}{L_1}\int(e_1 - e_2)\,dt = i$$

$$C_2\frac{de_2}{dt} + \frac{e_2}{R_2} + \frac{1}{L_2}\int e_2\,dt + \frac{1}{R_1}(e_2 - e_1) + \frac{1}{L_1}\int(e_2 - e_1)\,dt = 0$$

**Comparison (2 marks).** Both models predict the same motion, because both have the same equations as the cars. The choice changes the drawing and the method:

- **Force–current** keeps the shape of the mechanical network, and is solved with node equations (Kirchhoff's current law).
- **Force–voltage** turns nodes into loops and parallel into series, and is solved with loop equations (Kirchhoff's voltage law).

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|Electrical Systems and Analogies]], [[mechatronics/19-two-mass-coupled-systems|Two-Mass Coupled Systems]].

</details>

### (c) The two networks
<!-- q: sketch id="078a4b1a" marks="4" -->

Construct and analyze the equivalent network models for both analogies. Examine how each mechanical element maps into electrical components and evaluate the structural differences between the two representations. (4 marks)

<details><summary>Solution</summary>

**Force–voltage circuit (1 mark):**

![Force-voltage circuit: the left loop, with current i1 = v1, holds the source e = F and L1 = M1. The shared middle branch holds R1 = f1 and C1 = 1/K1 in series. The right loop, with current i2 = v2, holds L2 = M2, R2 = f2 and C2 = 1/K2](../../mechatronics/images/model-train-fv.svg)

**Force–current circuit (1 mark):**

![Force-current circuit: node e1 = v1 holds the source i = F and C1 = M1 to ground. R1 = 1/f1 and L1 = 1/K1 in parallel join it to node e2 = v2, which holds C2 = M2, R2 = 1/f2 and L2 = 1/K2 to ground](../../mechatronics/images/model-train-fi.svg)

**The mapping (1 mark):**

| Mechanical | Force–voltage | Force–current |
| --- | --- | --- |
| masses $M_1$, $M_2$ | inductors $L = M$ | capacitors $C = M$, always to ground |
| dampers $f_1$, $f_2$ | resistors $R = f$ | resistors $R = 1/f$ |
| springs $K_1$, $K_2$ | capacitors $C = 1/K$ | inductors $L = 1/K$ |
| force $F$ | voltage source | current source |

**The structural difference (1 mark).** The coupler $f_1$, $K_1$ is a **shared series branch** between two loops in force–voltage, but a **parallel pair** joining two nodes in force–current. Each circuit is the dual of the other.

**What to check in your drawing:**

- Force–voltage has two loops, and only $R_1$ and $C_1$ are in the shared branch.
- Force–current has two nodes and a ground line, and only $R_1$ and $L_1$ sit between the nodes.
- The source is with $M_1$, not $M_2$, in both.

**Revise:** [[mechatronics/19-two-mass-coupled-systems|Two-Mass Coupled Systems]].

</details>

### (d) The transfer function
<!-- q: open id="410aa54d" marks="6" -->

Derive the transfer function $\dfrac{Y(s)}{F(s)}$ for the system, and analyze its characteristics in terms of system order, coupling effects, and dynamic response. Discuss how these characteristics influence control system design. (6 marks)

<details><summary>Solution</summary>

Take $Y$ as $Y_1$, the car that is pulled. Transform both equations with zero initial conditions, and give the brackets short names:

$$A_1 = M_1s^2 + f_1s + K_1, \qquad B = f_1s + K_1, \qquad A_2 = M_2s^2 + (f_1 + f_2)s + K_1 + K_2$$

**The two transformed equations (1 mark):**

$$A_1Y_1 - BY_2 = F, \qquad A_2Y_2 - BY_1 = 0$$

**Eliminate $Y_2$ (2 marks).** From the second equation, $Y_2 = \dfrac{BY_1}{A_2}$. Put it into the first:

$$\begin{aligned}
A_1Y_1 - BY_2 &= F &&\text{put in } Y_2 \\
A_1Y_1 - \frac{B^2Y_1}{A_2} &= F &&\text{multiply through by } A_2 \\
A_1A_2Y_1 - B^2Y_1 &= A_2F &&\text{take out } Y_1 \\
(A_1A_2 - B^2)Y_1 &= A_2F &&\text{divide by } (A_1A_2 - B^2)F \\
\frac{Y_1(s)}{F(s)} &= \frac{A_2}{A_1A_2 - B^2}
\end{aligned}$$

In full:

$$\frac{Y_1(s)}{F(s)} = \frac{M_2s^2 + (f_1 + f_2)s + K_1 + K_2}{(M_1s^2 + f_1s + K_1)\left[M_2s^2 + (f_1 + f_2)s + K_1 + K_2\right] - (f_1s + K_1)^2}$$

For car 2, the same steps give $\dfrac{Y_2(s)}{F(s)} = \dfrac{B}{A_1A_2 - B^2}$.

**Its characteristics (2 marks):**

1. **Order:** the largest power in the denominator is $M_1M_2s^4$, so the system is **fourth order**, with four poles. Each mass adds two.
2. **Coupling:** $B$ is the coupler. It appears as $-B^2$ below, and it is the whole top line of $Y_2/F$, so force reaches car 2 only through the coupler.
3. **Dynamic response:** with light damping the poles form two pairs, so there are two ways to vibrate: the cars swinging together, and the cars swinging against each other. More damping makes both die away faster.

**Effect on control design (1 mark).** A controller that watches only car 1 can set car 2 swinging. So measure both cars, add damping in the coupler, and keep the controller from pushing at the two natural frequencies.

**Revise:** [[mechatronics/19-two-mass-coupled-systems|Two-Mass Coupled Systems]], [[mechatronics/15-transfer-functions|Transfer Functions]].

</details>

## Question 3

### Uncertainty in a robot's speed
<!-- q: open id="43ddb478" marks="15" -->

A mechatronic speed control system is utilized in a mobile robot, and the formulation for the connection between angular velocity and force applied is:

$$\omega = \sqrt{\frac{F}{mr}}$$

where $F$ is the force applied in newton, $r$ is the radius of rotation and $m$ is the mass of the rotation weight. Assuming $m = 200 \pm 0.01$ g, $r = 25 \pm 0.01$ mm, and $F = 500 \pm 0.1\%$ N, determine the uncertainty in the rotational speed. (15 marks)

<details><summary>Solution</summary>

**Step 1: the speed itself (3 marks).** Change to kilograms and metres first: $m = 0.200$ kg and $r = 0.025$ m.

$$\begin{aligned}
\omega &= \sqrt{\frac{F}{mr}} &&\text{put the values in} \\
\omega &= \sqrt{\frac{500}{0.200 \times 0.025}} &&\text{multiply} \\
\omega &= \sqrt{\frac{500}{0.005}} &&\text{divide} \\
\omega &= \sqrt{100000} &&\text{take the root} \\
\omega &= \mathbf{316.23\ rad/s}
\end{aligned}$$

**Step 2: the rule (3 marks).** $\omega = F^{1/2}m^{-1/2}r^{-1/2}$ is a product of powers, so each relative uncertainty is multiplied by its power, $\tfrac12$. The sign of a power doesn't matter, because it is squared.

$$\frac{\delta\omega}{\omega} = \sqrt{\left(\frac12\frac{\delta F}{F}\right)^2 + \left(\frac12\frac{\delta m}{m}\right)^2 + \left(\frac12\frac{\delta r}{r}\right)^2}$$

**Step 3: each relative uncertainty (3 marks).** The units cancel inside each fraction, so grams and millimetres are fine here.

| Measurement | Relative uncertainty | Times $\tfrac12$ |
| --- | --- | --- |
| $F$ | $0.1\% = 0.001$ | $0.0005$ |
| $m$ | $0.01/200 = 0.00005$ | $0.000025$ |
| $r$ | $0.01/25 = 0.0004$ | $0.0002$ |

**Step 4: combine them (3 marks).**

$$\begin{aligned}
\frac{\delta\omega}{\omega} &= \sqrt{0.0005^2 + 0.000025^2 + 0.0002^2} &&\text{square each one} \\
\frac{\delta\omega}{\omega} &= \sqrt{(25 + 0.0625 + 4) \times 10^{-8}} &&\text{add} \\
\frac{\delta\omega}{\omega} &= \sqrt{29.0625 \times 10^{-8}} &&\text{take the root} \\
\frac{\delta\omega}{\omega} &= \mathbf{5.39 \times 10^{-4}}
\end{aligned}$$

That is **0.054%**.

**Step 5: in rad/s (3 marks).**

$$\begin{aligned}
\delta\omega &= \omega \times \frac{\delta\omega}{\omega} &&\text{put the values in} \\
\delta\omega &= 316.23 \times 5.39 \times 10^{-4} &&\text{multiply} \\
\delta\omega &= \mathbf{0.17\ rad/s}
\end{aligned}$$

So **$\omega = 316.23 \pm 0.17$ rad/s**. The force causes most of the uncertainty, so a better force sensor helps most.

![Each measurement's contribution to the uncertainty in omega: force 0.05 percent, radius 0.02 percent, mass 0.0025 percent, combined 0.054 percent](../../mechatronics/images/sweep-omega-contributions.svg)

If you added the three terms directly (the worst case) you get $0.0725\%$, or $\pm 0.23$ rad/s. Say which method you used.

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty]].

</details>

## Question 4

A robotic arm control system uses four binary sensor inputs $A, B, C, D$. The system output is defined by the Boolean function:

$$F(A, B, C, D) = \sum m(0, 1, 4, 5, 6, 7, 8, 10, 11, 12, 14) + \sum d(2, 3, 9, 13, 15)$$

### (a) The canonical form and the don't-cares
<!-- q: open id="cbc8bd97" marks="4" -->

Decompose the Boolean function into its canonical structure and evaluate the influence of the don't-care conditions on grouping flexibility and minimization outcomes. (4 marks)

<details><summary>Solution</summary>

**Canonical form (2 marks).** Write each number in binary as $ABCD$. A 1 gives the plain letter and a 0 gives the primed letter. For example, $6 = 0110$ gives $A'BCD'$. The function is the OR of its eleven minterms:

$$\begin{aligned}
F ={}& A'B'C'D' + A'B'C'D + A'BC'D' + A'BC'D \\
&+ A'BCD' + A'BCD + AB'C'D' + AB'CD' \\
&+ AB'CD + ABC'D' + ABCD'
\end{aligned}$$

**The don't-cares (2 marks).** Combinations 2, 3, 9, 13 and 15 never happen, or their output doesn't matter. Each may be treated as 1 when it makes a group bigger, and as 0 when it doesn't. Bigger groups give shorter terms. Here the effect is as large as it can be: eleven 1s and five don't-cares are **all 16 cells**, so one group can cover the whole map.

**Revise:** [[mechatronics/20-karnaugh-maps|Karnaugh Maps]].

</details>

### (b) The map and the minimal expression
<!-- q: sketch id="2ce11135" marks="6" -->

Construct the Karnaugh map for the function and analyze all feasible grouping strategies. Justify your selection of optimal groupings and determine the minimal Boolean expression. (6 marks)

<details><summary>Solution</summary>

**The map (2 marks):**

![Karnaugh map in which every one of the 16 cells is a 1 or a don't-care X, with one group covering the whole map, so F = 1](../../mechatronics/images/logic-f1-groups.svg)

**The possible groupings (2 marks):**

1. **Use no don't-cares.** The 1s alone need four groups: $F = AD' + A'B + A'C' + AB'C$, which is 9 letters.
2. **Use some of them.** With 2 and 3 as 1s, the whole $A = 0$ half becomes one group of eight, $A'$.
3. **Use all of them.** All 16 cells make one group.

**The choice (2 marks).** The rule is the fewest and largest groups. One group of 16 beats every other choice. No variable stays the same across the whole map, so no letter is left:

$$\boldsymbol{F = 1}$$

**What to check in your drawing:**

- Rows and columns are in the order 00, 01, 11, 10.
- There are 1s in cells 0, 1, 4, 5, 6, 7, 8, 10, 11, 12 and 14, and an X in 2, 3, 9, 13 and 15.
- No cell holds a 0, and one loop goes round the whole map.

**Revise:** [[mechatronics/20-karnaugh-maps|Karnaugh Maps]].

</details>

### (c) Gates and delay
<!-- q: open id="965f8297" marks="3" -->

Analyze how alternative minimal expressions (if any) would affect the implementation of the control logic in terms of gate count and propagation delay. (3 marks)

<details><summary>Solution</summary>

**There is no alternative minimal expression (1 mark)**, because only one group covers the whole map. $F = 1$ needs **no gates** and has **no delay**: the output is simply wired to logic 1.

**The next choice (1 mark)** is to force the don't-cares to 0: $F = AD' + A'B + A'C' + AB'C$. It needs 4 AND gates, 1 OR gate and 4 NOT gates (for $A'$, $B'$, $C'$ and $D'$), so **9 gates**. A signal passes through NOT, then AND, then OR, so the delay is three gate delays.

**In general (1 mark)**, two minimal expressions with the same number of terms and letters have the same gate count and delay. You then choose by something else, such as sharing a term with another output.

**Revise:** [[mechatronics/20-karnaugh-maps|Karnaugh Maps]].

</details>

### (d) What minimization does for the arm
<!-- q: open id="91c48093" marks="2" -->

Evaluate the impact of Boolean minimization on system-level performance, including response time, hardware efficiency, and reliability of the robotic arm control system. (2 marks)

<details><summary>Solution</summary>

**The benefits (1 mark).** Fewer gates **respond faster**, use a **smaller and cheaper board** with less power, and are **more reliable**, because there are fewer parts and joints to fail.

**The warning (1 mark).** $F = 1$ tells the arm to act on every input. That is safe only if the five don't-care combinations really never happen. If a broken sensor could produce one, the designer should force those cells to 0 and accept the 9 gates.

**Revise:** [[mechatronics/20-karnaugh-maps|Karnaugh Maps]].

</details>

## Question 5

The dynamic model of a one-link robot arm is given as:

$$\tau = \frac13ma^2\ddot\theta + \frac12mga\sin\theta$$

where $m$, $a$ and $\theta$ are the mass, link length, and joint angle, respectively, whereas $g$ is the acceleration due to gravity and $\tau$ is the controlling torque.

### (a) The linearized form
<!-- q: open id="75e2e324" marks="9" -->

Express the dynamic model in a linearized form by setting $x_1 = \theta$ and $x_2 = \dot\theta$. (9 marks)

<details><summary>Solution</summary>

**Step 1: make $\ddot\theta$ the subject (3 marks).**

$$\begin{aligned}
\tau &= \frac13ma^2\ddot\theta + \frac12mga\sin\theta &&\text{subtract the gravity term} \\
\tau - \frac12mga\sin\theta &= \frac13ma^2\ddot\theta &&\text{multiply both sides by } \frac{3}{ma^2} \\
\frac{3}{ma^2}\tau - \frac{3g}{2a}\sin\theta &= \ddot\theta
\end{aligned}$$

**Step 2: put in the states (3 marks).** Since $x_1 = \theta$, its rate of change is $\dot\theta$, which is $x_2$. Since $x_2 = \dot\theta$, its rate of change is $\ddot\theta$:

$$\dot{x}_1 = x_2, \qquad \dot{x}_2 = \frac{3}{ma^2}\tau - \frac{3g}{2a}\sin x_1$$

This is still **not linear**, because of $\sin x_1$.

**Step 3: linearize (3 marks).** The arm hangs at rest at $\theta = 0$. Near there, in radians, $\sin x_1 \approx x_1$. So:

$$\boldsymbol{\dot{x}_1 = x_2, \qquad \dot{x}_2 = -\frac{3g}{2a}x_1 + \frac{3}{ma^2}\tau}$$

![Near zero, sin theta and theta are almost the same line. At 10 degrees they differ by 0.5 percent, and at 60 degrees by 21 percent](../../mechatronics/images/robot-small-angle.svg)

The linear model is good for small swings only.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics]].

</details>

### (b) The state-space form
<!-- q: open id="c8a6799c" marks="6" -->

Express the linearized form in (a) as a state-space form. (6 marks)

<details><summary>Solution</summary>

State-space form is $\dot{x} = Ax + Bu$ and $y = Cx$, with input $u = \tau$. Each row of $A$ holds what multiplies $x_1$ and $x_2$ in one equation.

**The state equation (4 marks):**

$$\begin{bmatrix}\dot{x}_1\\ \dot{x}_2\end{bmatrix} = \begin{bmatrix}0 & 1\\ -\dfrac{3g}{2a} & 0\end{bmatrix}\begin{bmatrix}x_1\\ x_2\end{bmatrix} + \begin{bmatrix}0\\ \dfrac{3}{ma^2}\end{bmatrix}\tau$$

**The output equation (2 marks).** The joint angle is what we measure, so $y = \theta = x_1$:

$$y = \begin{bmatrix}1 & 0\end{bmatrix}\begin{bmatrix}x_1\\ x_2\end{bmatrix}$$

To check, multiply out the first row: $\dot{x}_1 = 0x_1 + 1x_2 + 0\tau = x_2$, as before.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics]].

</details>

## Question 6

Fig. 2 shows a mechanical translational system. The spring $K_1$ and the damper $f_1$ hang mass $M_1$ from a fixed ceiling, the spring $K_2$ joins $M_1$ to $M_2$, and the spring $K_3$ and the damper $f_3$ join $M_2$ to $M_3$. The forces $F_1(t)$ and $F_2(t)$ push $M_1$ and $M_2$ down, and $x_1$, $x_2$ and $x_3$ are measured downward.

![Fig. 2: three masses hanging in a chain from a ceiling. Spring K1 and damper f1 hold M1, which carries force F1 and moves x1. Spring K2 joins M1 to M2, which carries force F2 and moves x2. Spring K3 and damper f3 join M2 to M3, which moves x3](../../mechatronics/images/model-three-mass-system.svg)

### (a) The free-body diagrams
<!-- q: sketch id="00dbdde0" marks="5" -->

Develop the free-body diagram for the system illustrated in Fig. 2. (5 marks)

<details><summary>Solution</summary>

Cut each mass free and draw every force on it. Suppose $x_1 > x_2 > x_3$. Then $K_2$ is squeezed, so it pushes $M_1$ up and $M_2$ down, and $K_3$ and $f_3$ do the same to $M_2$ and $M_3$. Each mass's own $M\ddot{x}$ is drawn against its motion.

![Free-body diagrams of the three masses. M1: F1 down; K1 x1, f1 x1-dot, K2(x1 - x2) and M1 x1-double-dot up. M2: F2 and K2(x1 - x2) down; K3(x2 - x3), f3(x2-dot - x3-dot) and M2 x2-double-dot up. M3: K3(x2 - x3) and f3(x2-dot - x3-dot) down; M3 x3-double-dot up](../../mechatronics/images/ssg415-m1-three-fbd.svg)

Two marks each for $M_1$ and $M_2$, and one for $M_3$ **(5 marks)**.

**What to check in your drawing:**

- There are three separate diagrams.
- $K_2(x_1 - x_2)$ is up on $M_1$ and down on $M_2$: the same size, opposite ways.
- $K_3(x_2 - x_3)$ and $f_3(\dot{x}_2 - \dot{x}_3)$ are up on $M_2$ and down on $M_3$.
- $M_3$ has no applied force.
- There is no weight, because $x$ is measured from the rest position, where the springs already carry it.

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (b) The mechanical network
<!-- q: sketch id="39241057" marks="5" -->

Develop the equivalent mechanical network model. (5 marks)

<details><summary>Solution</summary>

Three displacements give three nodes. The ceiling is the reference line.

![Mechanical network: node x1 carries F1, M1, f1 and K1 to the reference. K2 joins node x1 to node x2, which carries F2 and M2 to the reference. K3 and f3 in parallel join node x2 to node x3, which carries M3 to the reference](../../mechatronics/images/model-three-mass-network.svg)

One mark for the three nodes and the reference, one for the masses, two for the springs and dampers, and one for the sources **(5 marks)**.

**What to check in your drawing:**

- Every mass goes from its own node to the reference.
- $K_1$ and $f_1$ go from $x_1$ to the reference, because they are fixed to the ceiling.
- $K_2$ alone joins $x_1$ and $x_2$; $K_3$ and $f_3$ side by side join $x_2$ and $x_3$.
- $F_1$ feeds $x_1$, $F_2$ feeds $x_2$, and nothing feeds $x_3$.

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (c) The differential equations
<!-- q: open id="a90ed7ee" marks="5" -->

Hence, formulate the differential equations describing the dynamic response of the mechanical translational system. (5 marks)

<details><summary>Solution</summary>

At each node, the forces through its elements add up to the applied force there.

**Node $x_1$ (2 marks):**

$$M_1\ddot{x}_1 + f_1\dot{x}_1 + K_1x_1 + K_2(x_1 - x_2) = F_1$$

**Node $x_2$ (2 marks):**

$$M_2\ddot{x}_2 + K_2(x_2 - x_1) + f_3(\dot{x}_2 - \dot{x}_3) + K_3(x_2 - x_3) = F_2$$

**Node $x_3$ (1 mark):**

$$M_3\ddot{x}_3 + f_3(\dot{x}_3 - \dot{x}_2) + K_3(x_3 - x_2) = 0$$

**Check:** add the three equations. Every coupler term cancels, which leaves the three $M\ddot{x}$ terms and the two ceiling terms equal to $F_1 + F_2$. That is right, because only the ceiling and the two forces act on the system from outside.

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

## About this mock exam

These are the six questions of the 2025/2026 paper, with its marks, its "all of Section I and any two from Section II" rule and its 2 hours. The paper gives 15 marks to the whole of Questions 5 and 6, so how they are shared among the parts is ours, and so are the marks inside each answer. In Question 6 the description of the figure in words is ours. Every number is checked in `scripts/diagrams/ssg415_mocks.py`, which also draws the new pictures.
