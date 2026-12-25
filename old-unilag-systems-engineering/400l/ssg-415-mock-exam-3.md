---
id: 8e8c07d0-721f-492a-9522-8543c84dd5c3
kind: exam
minutes: 120
choose: 4
---

# SSG 415 Mock Exam 3: The 2023/2024 Paper

This is the real 2023/2024 SSG 415 (Mechatronics and Robotic Systems) exam, set out as a timed paper. The 2020/2021 paper was almost the same: only its Question 3 was different. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Questions 1 and 2, and any two of Questions 3 to 5**, four questions in all. Questions 1 and 2 carry 30 marks each and the others 20 each, so the paper is out of 100 marks. Time allowed: **2 hours**, about 35 minutes for each of the first two questions and 25 minutes for each of the others. The app counts your best four questions, so make sure Questions 1 and 2 are among them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) The definition
<!-- q: open id="7722f871" marks="2" -->

What is the standard definition of Mechatronics? (2 marks)

<details><summary>Solution</summary>

**Mechatronics is the synergistic integration of mechanical, electronic, electrical, control and computer engineering for the design, manufacture, analysis and maintenance of engineering products and processes (2 marks).**

One mark is for naming the fields, and one for saying that they are integrated in the design. "Synergistic" means that the combined result is better than the separate parts.

**Revise:** [[mechatronics/01-what-mechatronics-is|What Mechatronics Is]].

</details>

### (b) The five elements
<!-- q: open id="f9db0512" marks="5" -->

Describe the five fundamental elements of Mechatronics. (5 marks)

<details><summary>Solution</summary>

One mark each **(5 marks)**:

1. **Physical systems modelling:** describing the mechanical, fluid, thermal and electrical parts with equations, so their behaviour can be predicted.
2. **Sensors and actuators:** sensors read the world, and actuators such as motors and cylinders act on it.
3. **Signals and systems:** the theory of how a system responds over time, and how to control it.
4. **Computers and logic systems:** the digital logic, microprocessors and PLCs that make the decisions.
5. **Software and data acquisition:** converters, signal conditioning and programs that bring data in and use it.

![The five elements of mechatronics arranged around one system: physical systems modelling, sensors and actuators, signals and systems, computers and logic systems, and software and data acquisition](../../mechatronics/images/sweep-five-elements.svg)

**Revise:** [[mechatronics/02-the-five-elements-of-mechatronics|The Five Elements of Mechatronics]].

</details>

### (c) The design process
<!-- q: open id="54d35430" marks="6" -->

With the aid of a diagram, describe the Mechatronic Design Process. (6 marks)

<details><summary>Solution</summary>

**The diagram (3 marks):**

![The mechatronic design process as a vertical flow from recognition of the need to deployment and life cycle, with feedback arrows going back to earlier stages](../../mechatronics/images/mecha-design-process.svg)

**What to check in your drawing:**

- It starts with the need and ends with deployment and life cycle.
- Sensor and actuator selection sits between the first model and the detailed model.
- At least one arrow goes back to an earlier stage.

**The description (3 marks, 1 each):**

1. **Modelling and simulation:** need, concept and specification, first model, sensors and actuators, detailed model, control design, optimisation. It is all on paper or on a computer, so changes are cheap.
2. **Prototyping:** the real controller is tested against a simulated machine (hardware-in-the-loop). Problems go back to optimisation.
3. **Deployment and life cycle:** the software goes onto the real product, which is then maintained, serviced and upgraded.

**Revise:** [[mechatronics/03-the-mechatronic-design-process|The Mechatronic Design Process]].

</details>

### (d) Four examples
<!-- q: open id="9440694a" marks="2" -->

List four examples of Mechatronic Systems. (2 marks)

<details><summary>Solution</summary>

Any four, half a mark each **(2 marks)**: industrial robots, anti-lock braking systems, digitally controlled engines, automated guided vehicles, contact-free magnetic bearings, and self-adaptive machine tools.

**Revise:** [[mechatronics/04-examples-of-mechatronic-systems|Examples of Mechatronic Systems]].

</details>

### (e) What a sensor is
<!-- q: open id="5ea8ae4d" marks="2" -->

Describe a sensor as used in Mechatronic Systems. (2 marks)

<details><summary>Solution</summary>

**A sensor is a device that detects a physical quantity and converts it into a corresponding signal, usually electrical, that the system can process (1 mark).** The quantity it measures is called the **measurand**.

It is the "sense" part of the sense, decide, act loop. Without it, the controller can't know what the machine is doing. An encoder on a motor shaft, for example, turns rotation into pulses that the controller counts **(1 mark)**.

**Revise:** [[mechatronics/05-sensors-and-transducers|Sensors and Transducers]].

</details>

### (f) The sensor datasheet
<!-- q: open id="e4e77cb9" marks="3" -->

Describe the role of the sensor data sheet in a Mechatronic System. (3 marks)

<details><summary>Solution</summary>

One mark each **(3 marks)**:

1. It **states the tested characteristics**: range, sensitivity, resolution, accuracy, response time, supply and operating temperature.
2. It **lets the designer check the sensor against the specification** before buying, and compare two sensors fairly.
3. It **tells you how to use the sensor**: how to connect, power, mount and calibrate it.

**Revise:** [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]].

</details>

### (g) Six performance characteristics
<!-- q: open id="9ff9b5df" marks="6" -->

Outline six sensor performance characteristics. (6 marks)

<details><summary>Solution</summary>

Any six, one mark each **(6 marks)**:

1. **Sensitivity:** the change in output for each unit of change in input.
2. **Resolution:** the smallest change in input that the sensor can detect.
3. **Accuracy:** how close the reading is to the true value.
4. **Precision:** how close repeated readings are to one another.
5. **Repeatability:** giving the same output each time the same input is applied under the same conditions.
6. **Linearity:** how closely the output follows a straight line against the input.
7. **Backlash:** the lost movement when the direction reverses, as in worn gears.
8. **Dynamic range:** the span from the smallest to the largest value it can measure properly.

![A graph of sensor output against input. The slope of the straight ideal line is the sensitivity, and the gap between it and the curved real response is the non-linearity](../../mechatronics/images/mecha-sensitivity-linearity.svg)

**Revise:** [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]].

</details>

### (h) Four ways to classify sensors
<!-- q: open id="3c91cf44" marks="4" -->

Outline four criteria used to classify sensors in a Mechatronic System. (4 marks)

<details><summary>Solution</summary>

One mark each **(4 marks)**:

1. **Signal character:** analogue (a thermistor) or digital (an encoder).
2. **Power supply:** active, which needs a supply (a strain gauge), or passive, which doesn't (a thermocouple).
3. **Mode of operation:** deflection (a spring pressure gauge) or null, where the reading is balanced to zero (a beam balance).
4. **Subject of measurement:** mechanical, thermal, optical, chemical, acoustic and so on.

Some textbooks swap the meanings of active and passive, so write down the meaning you are using.

**Revise:** [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]].

</details>

## Question 2

Figure 1 shows a rotational mechatronic system. $J$ is the moment of inertia, $K$ is the torsional spring constant of the flexible shaft, $f$ is the viscous friction coefficient, $T$ is the torque and $\theta$ is the angular displacement: $\theta_1$ at the inertia, and $\theta_2$ where the shaft meets the damper.

![Figure 1: a torque T(t) turns an inertia J through angle theta1. A flexible shaft of stiffness K joins J to a point at angle theta2, where a damper f connects it to a fixed wall](../../mechatronics/images/model-rot-jkf-system.svg)

### (a) The torque equations
<!-- q: open id="0f3588ce" marks="10" -->

Write the torque equation of the rotational mechatronic system shown in Figure 1. (10 marks)

<details><summary>Solution</summary>

**The network (4 marks).** There are two different angles, so there are two nodes. The shaft twists by $\theta_1 - \theta_2$.

![Rotational network: node theta1 carries the torque source T and the inertia J to the reference. The shaft K joins node theta1 to node theta2, which carries the damper f to the reference](../../mechatronics/images/model-rot-jkf-network.svg)

**At $\theta_1$ (3 marks):** the applied torque speeds up the inertia and twists the shaft.

$$J\frac{d^2\theta_1}{dt^2} + K(\theta_1 - \theta_2) = T$$

**At $\theta_2$ (3 marks):** this point has no inertia, so the shaft's torque and the damper's torque balance.

$$f\frac{d\theta_2}{dt} + K(\theta_2 - \theta_1) = 0$$

A common mistake is to use one angle for both ends. That would make the shaft rigid, and $K$ would disappear.

**Revise:** [[mechatronics/16-rotational-systems|Rotational Systems]].

</details>

### (b) The transfer function
<!-- q: open id="8120e9bb" marks="10" -->

Also find the transfer function $\dfrac{\theta(s)}{T(s)}$. (10 marks)

<details><summary>Solution</summary>

Take $\theta$ as $\theta_1$, the angle where the torque acts.

**Transform with zero initial conditions (2 marks):**

$$(Js^2 + K)\theta_1 - K\theta_2 = T, \qquad (fs + K)\theta_2 - K\theta_1 = 0$$

**Find $\theta_2$ from the second equation (2 marks):**

$$\begin{aligned}
(fs + K)\theta_2 - K\theta_1 &= 0 &&\text{add } K\theta_1 \text{ to both sides} \\
(fs + K)\theta_2 &= K\theta_1 &&\text{divide by } (fs + K) \\
\theta_2 &= \frac{K\theta_1}{fs + K}
\end{aligned}$$

**Put it into the first (3 marks):**

$$\begin{aligned}
(Js^2 + K)\theta_1 - K\theta_2 &= T &&\text{put in } \theta_2 \\
(Js^2 + K)\theta_1 - \frac{K^2\theta_1}{fs + K} &= T &&\text{multiply through by } (fs + K) \\
(Js^2 + K)(fs + K)\theta_1 - K^2\theta_1 &= (fs + K)T &&\text{take out } \theta_1 \\
\left[(Js^2 + K)(fs + K) - K^2\right]\theta_1 &= (fs + K)T
\end{aligned}$$

**Simplify the bracket (2 marks):**

$$\begin{aligned}
&(Js^2 + K)(fs + K) - K^2 &&\text{open the brackets} \\
&= Jfs^3 + JKs^2 + Kfs + K^2 - K^2 &&\text{cancel } K^2 \\
&= Jfs^3 + JKs^2 + Kfs &&\text{take out } s \\
&= s(Jfs^2 + JKs + Kf)
\end{aligned}$$

**The answer (1 mark):**

$$\boldsymbol{\frac{\theta_1(s)}{T(s)} = \frac{fs + K}{s(Jfs^2 + JKs + Kf)}}$$

If you took $\theta$ as $\theta_2$, the same working gives $\dfrac{\theta_2(s)}{T(s)} = \dfrac{K}{s(Jfs^2 + JKs + Kf)}$. Say which angle you chose.

The $s$ on its own below means that a steady torque keeps the system turning, because no spring joins it to the wall.

**Revise:** [[mechatronics/16-rotational-systems|Rotational Systems]], [[mechatronics/15-transfer-functions|Transfer Functions]].

</details>

### (c) The analogous circuits
<!-- q: sketch id="73b4b0f6" marks="10" -->

Obtain the analogous electrical circuits based on torque-current and torque-voltage analogies. (10 marks)

<details><summary>Solution</summary>

**The equations with angular velocity $\omega = d\theta/dt$ (2 marks):**

$$J\frac{d\omega_1}{dt} + K\int(\omega_1 - \omega_2)\,dt = T, \qquad f\omega_2 + K\int(\omega_2 - \omega_1)\,dt = 0$$

**Torque–current (4 marks):** $T \to i$, $\omega \to e$, $J \to C$, $f \to 1/R$, $K \to 1/L$. Copy the network's shape.

![Torque-current circuit: node e1 = omega1 holds the current source i = T and the capacitor C = J to ground. The inductor L = 1/K joins node e1 to node e2 = omega2, which holds the resistor R = 1/f to ground](../../mechatronics/images/model-rot-ti.svg)

**Torque–voltage (4 marks):** $T \to e$, $\omega \to i$, $J \to L$, $f \to R$, $K \to 1/C$. Each node becomes a loop, and the shaft becomes the shared branch.

![Torque-voltage circuit: the left loop, with current omega1, holds the voltage source e = T and the inductor L = J. The shared middle branch is the capacitor C = 1/K. The right loop, with current omega2, holds the resistor R = f](../../mechatronics/images/model-rot-tv.svg)

**What to check in your drawing:**

- Torque–current has two nodes: source and $C$ on the first, $R$ on the second, and $L$ between them.
- Torque–voltage has two loops: source and $L$ in the first, $R$ in the second, and $C$ shared.
- The spring's value is turned over: $1/K$ in both circuits.
- The damper is $R = f$ in torque–voltage, but $R = 1/f$ in torque–current.

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|Electrical Systems and Analogies]].

</details>

## Question 3

### Uncertainty in an impedance
<!-- q: open id="3c495f67" marks="20" -->

The impedance of the RLC circuit operating on alternating current is given by the equation

$$Z = \sqrt{R^2 + (X_L - X_C)^2}$$

If the uncertainty in each of $R$, $L$, and $C$ is 5%, calculate the uncertainty in the measurement of $Z$. The resistance $R$ is given as 2 kΩ, the inductance $L$ is 0.8 H, and the capacitance $C$ is 5 µF. (20 marks)

<details><summary>Solution</summary>

**Step 1: state an assumption (2 marks).** The reactances depend on frequency, and **the question gives none**. Assume 50 Hz mains, and say so. Then $\omega = 2\pi(50) = 314.16$ rad/s.

**Step 2: the reactances (4 marks, 2 each).**

$$\begin{aligned}
X_L &= \omega L &&\text{put the values in} \\
X_L &= 314.16 \times 0.8 &&\text{multiply} \\
X_L &= \mathbf{251.3\ \Omega}
\end{aligned}$$

$$\begin{aligned}
X_C &= \frac{1}{\omega C} &&\text{put the values in} \\
X_C &= \frac{1}{314.16 \times 5 \times 10^{-6}} &&\text{multiply} \\
X_C &= \frac{1}{0.0015708} &&\text{divide} \\
X_C &= \mathbf{636.6\ \Omega}
\end{aligned}$$

**Step 3: the impedance (3 marks).**

$$\begin{aligned}
Z &= \sqrt{R^2 + (X_L - X_C)^2} &&\text{put the values in} \\
Z &= \sqrt{2000^2 + (251.3 - 636.6)^2} &&\text{subtract} \\
Z &= \sqrt{2000^2 + (-385.3)^2} &&\text{square, then add} \\
Z &= \sqrt{4148456} &&\text{take the root} \\
Z &= \mathbf{2036.8\ \Omega}
\end{aligned}$$

![The impedance as a right-angled triangle: R = 2000 ohms along the bottom, the net reactance of -385.3 ohms at right angles, and Z = 2036.8 ohms as the long side](../../mechatronics/images/sweep-impedance-triangle.svg)

**Step 4: the sensitivities (4 marks).** There is a **sum** under the root, so the power rule doesn't work. Use partial derivatives:

$$\frac{\partial Z}{\partial R} = \frac{R}{Z} = \frac{2000}{2036.8} = 0.982$$

$$\frac{\partial Z}{\partial X_L} = \frac{X_L - X_C}{Z} = \frac{-385.3}{2036.8} = -0.189, \qquad \frac{\partial Z}{\partial X_C} = +0.189$$

**Step 5: each uncertainty (3 marks).** $X_L$ is proportional to $L$ and $X_C$ to $1/C$, so 5% in $L$ or $C$ is 5% in its reactance.

| Quantity | 5% of it | Times its sensitivity |
| --- | --- | --- |
| $R$ | $100\ \Omega$ | $0.982 \times 100 = 98.2\ \Omega$ |
| $X_L$ | $12.57\ \Omega$ | $0.189 \times 12.57 = 2.38\ \Omega$ |
| $X_C$ | $31.83\ \Omega$ | $0.189 \times 31.83 = 6.02\ \Omega$ |

**Step 6: combine them (4 marks).**

$$\begin{aligned}
\delta Z &= \sqrt{98.2^2 + 2.38^2 + 6.02^2} &&\text{square, then add} \\
\delta Z &= \sqrt{9685} &&\text{take the root} \\
\delta Z &= \mathbf{98.4\ \Omega}
\end{aligned}$$

So **$Z = 2037 \pm 98\ \Omega$**, which is about **4.8%**. Nearly all of it comes from $R$, because $R$ is far bigger than the net reactance.

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty]].

</details>

## Question 4

The dynamic model of a one-link robot arm is given as:

$$\tau = \frac13ma^2\ddot\theta + \frac12mga\sin\theta$$

where $m$, $a$, and $\theta$ are the mass, link length, and joint angle, respectively, whereas $g$ is the acceleration due to gravity and $\tau$ is the controlling torque.

### (a) The linearized form
<!-- q: open id="b4c58689" marks="12" -->

Express the dynamic model in a linearized form by setting $x_1 = \theta$ and $x_2 = \dot\theta$. (12 marks)

<details><summary>Solution</summary>

![The one-link arm: a uniform rod of mass m and length a hangs from a pivot at angle theta from the vertical. Its weight acts at its middle, a/2 from the pivot, and the torque tau turns it](../../mechatronics/images/robot-one-link.svg)

**Step 1: make $\ddot\theta$ the subject (4 marks).**

$$\begin{aligned}
\tau &= \frac13ma^2\ddot\theta + \frac12mga\sin\theta &&\text{subtract the gravity term} \\
\tau - \frac12mga\sin\theta &= \frac13ma^2\ddot\theta &&\text{multiply both sides by } \frac{3}{ma^2} \\
\frac{3}{ma^2}\tau - \frac{3g}{2a}\sin\theta &= \ddot\theta
\end{aligned}$$

**Step 2: put in the states (4 marks).** $\dot{x}_1 = \dot\theta = x_2$, and $\dot{x}_2 = \ddot\theta$:

$$\dot{x}_1 = x_2, \qquad \dot{x}_2 = \frac{3}{ma^2}\tau - \frac{3g}{2a}\sin x_1$$

**Step 3: linearize about $\theta = 0$ (4 marks).** For a small angle in radians, $\sin x_1 \approx x_1$:

$$\boldsymbol{\dot{x}_1 = x_2, \qquad \dot{x}_2 = -\frac{3g}{2a}x_1 + \frac{3}{ma^2}\tau}$$

Stopping at step 2 loses marks: with $\sin x_1$ still there, the model isn't linear.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics]].

</details>

### (b) The state-space form
<!-- q: open id="4a0e30ed" marks="8" -->

Express the linearized form in (a) as a state-space form. (8 marks)

<details><summary>Solution</summary>

**The state equation $\dot{x} = Ax + Bu$, with $u = \tau$ (5 marks):**

$$\begin{bmatrix}\dot{x}_1\\ \dot{x}_2\end{bmatrix} = \begin{bmatrix}0 & 1\\ -\dfrac{3g}{2a} & 0\end{bmatrix}\begin{bmatrix}x_1\\ x_2\end{bmatrix} + \begin{bmatrix}0\\ \dfrac{3}{ma^2}\end{bmatrix}\tau$$

**The output equation $y = Cx + Du$, with $y = \theta$ (3 marks):**

$$y = \begin{bmatrix}1 & 0\end{bmatrix}\begin{bmatrix}x_1\\ x_2\end{bmatrix} + \begin{bmatrix}0\end{bmatrix}\tau$$

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics]].

</details>

## Question 5

### A Karnaugh map with don't-cares
<!-- q: sketch id="b4c4d8ca" marks="20" -->

Minimise the following Boolean function of a Mechatronic System using the Karnaugh Map principle:

$$F(A, B, C, D) = \sum m(1, 3, 4, 6, 8, 9, 11, 13, 15) + \sum d(0, 2, 14)$$

(20 marks)

<details><summary>Solution</summary>

**Step 1: fill the map (6 marks).** Rows are $AB$ and columns are $CD$, both in the order 00, 01, 11, 10.

![Karnaugh map with 1s in cells 1, 3, 4, 6, 8, 9, 11, 13 and 15, don't-care Xs in 0, 2 and 14, and 0s elsewhere](../../mechatronics/images/logic-f2-cells.svg)

**Step 2: group (6 marks).** Four groups of four cover every 1. The Xs at 0 and 2 are used, because they make groups bigger. The X at 14 isn't needed.

![The map grouped as AD, B'D, B'C' and A'D'](../../mechatronics/images/logic-f2-groups.svg)

**Step 3: read each group (4 marks, 1 each).** Keep the letters that don't change:

| Cells | What stays the same | Term |
| --- | --- | --- |
| 9, 11, 13, 15 | $A = 1$, $D = 1$ | $AD$ |
| 1, 3, 9, 11 | $B = 0$, $D = 1$ | $B'D$ |
| 0, 1, 8, 9 | $B = 0$, $C = 0$ | $B'C'$ |
| 0, 2, 4, 6 | $A = 0$, $D = 0$ | $A'D'$ |

**Step 4: the answer (4 marks):**

$$\boldsymbol{F = AD + B'D + B'C' + A'D'}$$

$F = AD + A'B' + B'C' + A'D'$ is equally good. There, the top row (cells 0, 1, 2, 3) does the job of $B'D$. Both have four terms and eight letters.

**What to check in your drawing:**

- There are nine 1s and three Xs in the cells shown.
- Every group has four cells, and every 1 is inside at least one group.
- The $B'C'$ group wraps from the top row to the bottom row, and the $A'D'$ group wraps from the left column to the right.

**Revise:** [[mechatronics/20-karnaugh-maps|Karnaugh Maps]].

</details>

## About this mock exam

These are the five questions of the 2023/2024 paper, with its marks, its "all of Section I and two others from Section II" rule and its 2 hours. The 2020/2021 paper had the same Questions 1, 2, 4 and 5 and allowed 2 hours 30 minutes. Its Question 3 was the robot speed uncertainty, which is Question 3 of [[old-unilag-systems-engineering/400l/ssg-415-mock-exam-1|Mock Exam 1]]. The paper gives 20 marks to the whole of Question 4, so how they are shared between its parts is ours, and so are the marks inside each answer. The 50 Hz in Question 3 is ours too, because the paper gives no frequency. Every number is checked in `scripts/diagrams/ssg415_mocks.py`.
