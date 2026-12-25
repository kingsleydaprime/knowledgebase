---
id: 29ae7706-b69d-4fba-a863-142cd9d4498a
kind: exam
minutes: 120
choose: 3
---

# SSG 415 Mock Exam 2: The 2024/2025 Paper

This is the real 2024/2025 SSG 415 (Mechatronics and Robotic Systems) exam, set out as a timed paper. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Questions 1 and 2, and one of Questions 3 and 4**, three questions in all. Question 1 carries 20 marks, Question 2 carries 30 and the others 20 each, so the paper is out of 70 marks. Time allowed: **2 hours**, about 35 minutes for each 20-mark question and 50 minutes for Question 2. The app counts your best three questions, so make sure Questions 1 and 2 are among them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Integration in a factory
<!-- q: open id="6e082953" marks="4" -->

In the context of a manufacturing plant, explain how Mechatronics integrates mechanical systems, electronics, and computing. List a real-world example of a Mechatronic system that benefits from this integration. (4 marks)

<details><summary>Solution</summary>

**The three parts (2 marks).** Mechanical parts move and hold the product. Electronics sense what is happening and drive the motors. Computing compares what is happening with what is wanted, and corrects it.

**The integration (1 mark).** In mechatronics these are designed **together from the start**, not one after another. For example, a sensor that reads the arm's position lets the mechanical designer use a lighter arm, because the controller can correct its bending. The whole becomes better than the sum of its parts, which is called **synergy**.

**Example (1 mark):** an automotive welding robot. An automated guided vehicle or a self-adaptive machine tool also counts.

**Revise:** [[mechatronics/01-what-mechatronics-is|What Mechatronics Is]].

</details>

### (b) The five elements in a robotic arm
<!-- q: open id="3cdee523" marks="5" -->

Consider a scenario where you design a Mechatronic system for a robotic arm. Describe how the five fundamental elements of Mechatronics would be implemented in this design to optimize performance. (5 marks)

<details><summary>Solution</summary>

One mark for each element placed in the arm **(5 marks)**:

1. **Physical systems modelling:** write equations for the links, joints and load, so you know the torque each motor needs before you build.
2. **Sensors and actuators:** encoders on the joints and a force sensor in the wrist read the arm; motors and a gripper move it.
3. **Signals and systems:** design the control law that takes the hand to its target smoothly, with no overshoot.
4. **Computers and logic systems:** an embedded controller or PLC runs the program, with logic that stops the gripper closing when a person is near.
5. **Software and data acquisition:** converters turn sensor voltages into numbers, and the software schedules the work and records what happened.

![The five elements of mechatronics arranged around one system: physical systems modelling, sensors and actuators, signals and systems, computers and logic systems, and software and data acquisition](../../mechatronics/images/sweep-five-elements.svg)

**Revise:** [[mechatronics/02-the-five-elements-of-mechatronics|The Five Elements of Mechatronics]].

</details>

### (c) The design process
<!-- q: open id="2053e403" marks="6" -->

You are tasked with designing a Mechatronic system for an automated assembly line. Using the Mechatronic Design Process, explain how you would approach the design, from concept to final implementation, and the key stages involved. Provide a diagram of the process flow. (6 marks)

<details><summary>Solution</summary>

**The stages, applied to the line (4 marks):**

1. **Need:** pick, place and fasten 600 parts an hour, with nobody in the danger zone.
2. **Concept and specification:** two arms, a belt and a camera, with the reach, speed, load and cycle time written as numbers.
3. **First model:** a rough model of each module, to find the forces and speeds.
4. **Sensors and actuators:** motors with enough torque, encoders with enough resolution.
5. **Detailed model:** the same model with the real parts' numbers.
6. **Control design, then optimisation:** make the arms move smoothly, then improve cost, speed and reliability. If the specification isn't met, go back.
7. **Prototype:** hardware-in-the-loop, which is the real controller running a simulated line.
8. **Deployment and life cycle:** install the software, then maintain, service and upgrade the line.

**The diagram (2 marks):**

![The mechatronic design process as a vertical flow from recognition of the need to deployment and life cycle, with feedback arrows going back to earlier stages](../../mechatronics/images/mecha-design-process.svg)

**What to check in your drawing:**

- The three phases are clear: modelling and simulation, prototyping, deployment and life cycle.
- The stages are in the order above.
- Feedback arrows go back from optimisation and from the prototype.

**Revise:** [[mechatronics/03-the-mechatronic-design-process|The Mechatronic Design Process]].

</details>

### (d) Using a sensor datasheet
<!-- q: open id="eefc5fe7" marks="5" -->

When designing a Mechatronic system for an autonomous drone, you need to select sensors for position and speed measurement. Discuss the importance of the sensor datasheet in your selection process and how you would use it to ensure the sensors meet the system's requirements. (5 marks)

<details><summary>Solution</summary>

**Why it matters (2 marks).** The datasheet gives the sensor's tested numbers, such as range, accuracy, resolution, response time, supply and output type. It lets you find out that a sensor is wrong before you buy it, and it tells you how to connect, power and calibrate the right one.

**How to use it (3 marks).** Write the requirement first, then compare it with the datasheet:

| Requirement | What to read | Decision |
| --- | --- | --- |
| height up to 100 m | range | a 0.2 to 8 m rangefinder is for landing only; add a barometer or GPS |
| landing within 10 cm | accuracy, resolution | the stated error must be well under 10 cm |
| control loop at 400 Hz | update rate | the motion sensor must give at least 400 readings a second |
| flying outdoors | temperature and vibration ratings | they must cover the worst conditions |
| short battery life | current, mass, output type | light, low power, and a bus the controller can read |

A sensor that fails one "must have" line is rejected, however good its other numbers are.

**Revise:** [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]].

</details>

## Question 2

Consider a two-train car system, as shown in Fig. 1, which is commonly used in railway engineering. The system consists of two masses connected by springs and dampers that control the interaction between the two vehicles. The wheels have zero friction.

![Fig. 1: a fixed wall on the left is joined by spring K2 and damper f2 to car M2, with displacement y2 and velocity v2. M2 is joined by spring K1 and damper f1 to car M1, with displacement y1 and velocity v1. A force F pulls M1 to the right](../../mechatronics/images/model-train-system.svg)

### (a) The differential equations
<!-- q: open id="0f805092" marks="6" -->

For the two-train car system, write the differential equations that describe the motion of the masses. Assume that each train car is subject to forces from the springs, dampers, and external forces. Briefly explain how these equations describe the dynamic interaction between the two masses. (6 marks)

<details><summary>Solution</summary>

**Car $M_1$ (2 marks):** the applied force is used up by the mass, the coupler's damper and the coupler's spring.

$$M_1\ddot{y}_1 + f_1(\dot{y}_1 - \dot{y}_2) + K_1(y_1 - y_2) = F$$

**Car $M_2$ (2 marks):** it is held by the wall and pulled by the coupler, with no outside force.

$$M_2\ddot{y}_2 + f_2\dot{y}_2 + K_2y_2 + f_1(\dot{y}_2 - \dot{y}_1) + K_1(y_2 - y_1) = 0$$

**The interaction (2 marks).** The $f_1$ and $K_1$ terms are in both equations with opposite signs, so the coupler pulls the two cars equally hard in opposite directions. They depend on the difference between the cars' motions, so they vanish when the cars move together. Because each equation contains both $y_1$ and $y_2$, the two must be solved together.

![Free-body diagrams of the two cars. The coupler pulls car M1 back and car M2 forward with the same force](../../mechatronics/images/model-train-coupling-fbd.svg)

**Revise:** [[mechatronics/19-two-mass-coupled-systems|Two-Mass Coupled Systems]].

</details>

### (b) The analogous electrical equations
<!-- q: open id="5c372347" marks="6" -->

Apply the force-voltage and force-current analogy to the two-train car system. Derive the analogous electrical equation that describes the mechanical system's behavior in terms of electrical components such as inductors, capacitors, and resistors. (6 marks)

<details><summary>Solution</summary>

Rewrite the equations with velocities, using $v = \dot{y}$ and $y = \int v\,dt$:

$$M_1\frac{dv_1}{dt} + f_1(v_1 - v_2) + K_1\int(v_1 - v_2)\,dt = F$$

$$M_2\frac{dv_2}{dt} + f_2v_2 + K_2\int v_2\,dt + f_1(v_2 - v_1) + K_1\int(v_2 - v_1)\,dt = 0$$

**Force–voltage (3 marks).** Replace $F \to e$, $v \to i$, $M \to L$, $f \to R$ and $K \to 1/C$:

$$L_1\frac{di_1}{dt} + R_1(i_1 - i_2) + \frac{1}{C_1}\int(i_1 - i_2)\,dt = e$$

$$L_2\frac{di_2}{dt} + R_2i_2 + \frac{1}{C_2}\int i_2\,dt + R_1(i_2 - i_1) + \frac{1}{C_1}\int(i_2 - i_1)\,dt = 0$$

**Force–current (3 marks).** Replace $F \to i$, $v \to e$, $M \to C$, $f \to 1/R$ and $K \to 1/L$:

$$C_1\frac{de_1}{dt} + \frac{1}{R_1}(e_1 - e_2) + \frac{1}{L_1}\int(e_1 - e_2)\,dt = i$$

$$C_2\frac{de_2}{dt} + \frac{e_2}{R_2} + \frac{1}{L_2}\int e_2\,dt + \frac{1}{R_1}(e_2 - e_1) + \frac{1}{L_1}\int(e_2 - e_1)\,dt = 0$$

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|Electrical Systems and Analogies]].

</details>

### (c) The analogous networks
<!-- q: sketch id="006a9bac" marks="8" -->

Draw the corresponding network from (b) that corresponds to the two-train car system based on the force-voltage and force-current analogy. Identify the electrical components that correspond to the mechanical elements of the system. (8 marks)

<details><summary>Solution</summary>

**Force–voltage (3 marks):** one loop for each car, with the coupler in the shared branch.

![Force-voltage circuit: the left loop, with current i1 = v1, holds the source e = F and L1 = M1. The shared middle branch holds R1 = f1 and C1 = 1/K1 in series. The right loop, with current i2 = v2, holds L2 = M2, R2 = f2 and C2 = 1/K2](../../mechatronics/images/model-train-fv.svg)

**Force–current (3 marks):** one node for each car, with the coupler between the nodes.

![Force-current circuit: node e1 = v1 holds the source i = F and C1 = M1 to ground. R1 = 1/f1 and L1 = 1/K1 in parallel join it to node e2 = v2, which holds C2 = M2, R2 = 1/f2 and L2 = 1/K2 to ground](../../mechatronics/images/model-train-fi.svg)

**The components (2 marks):**

| Mechanical | Force–voltage | Force–current |
| --- | --- | --- |
| force $F$ | voltage source $e$ | current source $i$ |
| velocities $v_1$, $v_2$ | loop currents $i_1$, $i_2$ | node voltages $e_1$, $e_2$ |
| masses $M_1$, $M_2$ | $L_1 = M_1$, $L_2 = M_2$ | $C_1 = M_1$, $C_2 = M_2$ |
| dampers $f_1$, $f_2$ | $R_1 = f_1$, $R_2 = f_2$ | $R_1 = 1/f_1$, $R_2 = 1/f_2$ |
| springs $K_1$, $K_2$ | $C_1 = 1/K_1$, $C_2 = 1/K_2$ | $L_1 = 1/K_1$, $L_2 = 1/K_2$ |

**What to check in your drawing:**

- In force–voltage, $R_1$ and $C_1$ are in series, and both loops share them.
- In force–current, $R_1$ and $L_1$ are in parallel between the two nodes.
- In force–current, both capacitors go to ground.
- The source is on car 1's side in both circuits.

**Revise:** [[mechatronics/19-two-mass-coupled-systems|Two-Mass Coupled Systems]].

</details>

### (d) The mechanical network and the transfer function
<!-- q: open id="69d44bfe" marks="10" -->

Draw the mechanical network diagram for the two-train car system and derive the transfer function $\dfrac{X(s)}{F(s)}$. Discuss briefly how the transfer function can be used to analyse the system's response to external forces and to design effective control strategies. (10 marks)

<details><summary>Solution</summary>

**The mechanical network (3 marks):**

![Mechanical network of the two cars: node y2 carries M2, f2 and K2 to the reference. K1 and f1 in parallel join node y2 to node y1. Node y1 carries M1 and the force source F](../../mechatronics/images/model-train-network.svg)

**What to check in your drawing:** two nodes and one reference line; both masses go to the reference; $K_2$ and $f_2$ go from $y_2$ to the reference; $K_1$ and $f_1$ join the two nodes; $F$ feeds $y_1$.

**The transfer function (5 marks).** The figure calls the displacements $y_1$ and $y_2$, so take $X = Y_1$, the car that is pulled. Transform with zero initial conditions and name the brackets:

$$A_1 = M_1s^2 + f_1s + K_1, \qquad B = f_1s + K_1, \qquad A_2 = M_2s^2 + (f_1 + f_2)s + K_1 + K_2$$

The two equations become $A_1Y_1 - BY_2 = F$ and $A_2Y_2 - BY_1 = 0$. The second gives $Y_2 = \dfrac{BY_1}{A_2}$. Put it into the first:

$$\begin{aligned}
A_1Y_1 - BY_2 &= F &&\text{put in } Y_2 \\
A_1Y_1 - \frac{B^2Y_1}{A_2} &= F &&\text{multiply through by } A_2 \\
A_1A_2Y_1 - B^2Y_1 &= A_2F &&\text{take out } Y_1 \\
(A_1A_2 - B^2)Y_1 &= A_2F &&\text{divide by } (A_1A_2 - B^2)F \\
\frac{Y_1(s)}{F(s)} &= \frac{A_2}{A_1A_2 - B^2}
\end{aligned}$$

In full:

$$\frac{Y_1(s)}{F(s)} = \frac{M_2s^2 + (f_1 + f_2)s + K_1 + K_2}{(M_1s^2 + f_1s + K_1)\left[M_2s^2 + (f_1 + f_2)s + K_1 + K_2\right] - (f_1s + K_1)^2}$$

**How it is used (2 marks):**

1. **Response:** the denominator is fourth order. Its four roots, the poles, show how the cars vibrate and how fast the vibration dies. Setting $s = 0$ gives the final stretch under a steady force: $\dfrac{K_1 + K_2}{K_1K_2}F$, the two springs in series.
2. **Control:** choose the coupler's damping, or a controller, so that the poles sit where the swinging dies quickly. Avoid pushing at the natural frequencies, and measure both cars.

**Revise:** [[mechatronics/19-two-mass-coupled-systems|Two-Mass Coupled Systems]], [[mechatronics/15-transfer-functions|Transfer Functions]].

</details>

## Question 3

### The discharge coefficient of a valve
<!-- q: open id="bd347eb6" marks="20" -->

A mechatronics engineering team is designing an automated chemical dosing system for a microfluidic bioreactor. The system uses a precision solenoid valve with an orifice to control the flow rate of a reactant solution. To ensure accurate dosing, they need to determine the discharge coefficient $C_q$ of the orifice, experimentally:

$$C_q = \frac{W}{t \cdot \rho \cdot A \cdot \sqrt{2gh}}$$

where $W = 200 \pm 0.23$ kg, $t = 500 \pm 2$ s, $\rho = 1000$ kg/m³, $d = 1.25 \pm 0.11$ m (the orifice's diameter), $g = 9.81 \pm 0.11$ m/s² and $h = 3.66 \pm 0.003$ m. Find $C_q$ and its component error. (20 marks)

<details><summary>Solution</summary>

![The dosing experiment: a tank holds liquid at a head h above an orifice of diameter d, and a mass W is collected in a time t](../../mechatronics/images/sweep-dosing-setup.svg)

**Step 1: the area (3 marks).**

$$\begin{aligned}
A &= \frac{\pi d^2}{4} &&\text{put the value in} \\
A &= \frac{\pi(1.25)^2}{4} &&\text{square} \\
A &= \frac{\pi(1.5625)}{4} &&\text{multiply and divide} \\
A &= \mathbf{1.2272\ m^2}
\end{aligned}$$

**Step 2: the ideal speed (2 marks).**

$$\begin{aligned}
v &= \sqrt{2gh} &&\text{put the values in} \\
v &= \sqrt{2 \times 9.81 \times 3.66} &&\text{multiply} \\
v &= \sqrt{71.81} &&\text{take the root} \\
v &= \mathbf{8.474\ m/s}
\end{aligned}$$

**Step 3: the coefficient (3 marks).**

$$\begin{aligned}
C_q &= \frac{W}{t\rho A\sqrt{2gh}} &&\text{put the values in} \\
C_q &= \frac{200}{500 \times 1000 \times 1.2272 \times 8.474} &&\text{multiply} \\
C_q &= \frac{200}{5.20 \times 10^6} &&\text{divide} \\
C_q &= \mathbf{3.85 \times 10^{-5}}
\end{aligned}$$

**Step 4: the error rule (3 marks).** Since $A$ depends on $d^2$, we have $C_q \propto W^1t^{-1}d^{-2}g^{-1/2}h^{-1/2}$, and $\rho$ is exact. Each **component error** is a relative uncertainty times its power:

$$\frac{\delta C_q}{C_q} = \sqrt{\left(\frac{\delta W}{W}\right)^2 + \left(\frac{\delta t}{t}\right)^2 + \left(2\frac{\delta d}{d}\right)^2 + \left(\frac12\frac{\delta g}{g}\right)^2 + \left(\frac12\frac{\delta h}{h}\right)^2}$$

**Step 5: the component errors (5 marks, 1 each).**

| Measurement | Working | Component error |
| --- | --- | --- |
| $d$ | $2 \times 0.11/1.25$ | $0.176$ (17.6%) |
| $g$ | $\tfrac12 \times 0.11/9.81$ | $0.00561$ (0.56%) |
| $t$ | $2/500$ | $0.004$ (0.40%) |
| $W$ | $0.23/200$ | $0.00115$ (0.12%) |
| $h$ | $\tfrac12 \times 0.003/3.66$ | $0.00041$ (0.04%) |

**Step 6: the total (4 marks).**

$$\begin{aligned}
\frac{\delta C_q}{C_q} &= \sqrt{0.176^2 + 0.00561^2 + 0.004^2 + 0.00115^2 + 0.00041^2} &&\text{square, then add} \\
\frac{\delta C_q}{C_q} &= \sqrt{0.031025} &&\text{take the root} \\
\frac{\delta C_q}{C_q} &= \mathbf{0.176}
\end{aligned}$$

$$\begin{aligned}
\delta C_q &= C_q \times \frac{\delta C_q}{C_q} &&\text{put the values in} \\
\delta C_q &= 3.85 \times 10^{-5} \times 0.176 &&\text{multiply} \\
\delta C_q &= \mathbf{0.68 \times 10^{-5}}
\end{aligned}$$

So **$C_q = (3.85 \pm 0.68) \times 10^{-5}$**, an error of 17.6%. Nearly all of it comes from the diameter, so measure the diameter better before anything else.

![Each variable's contribution to the uncertainty in Cq: the diameter gives about 17.6 percent, and the others are all under 1 percent](../../mechatronics/images/mecha-uncertainty-contributions.svg)

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty]].

</details>

## Question 4

You are tasked with designing the control logic for a Mechatronic system, such as a robotic arm with four sensors that provide binary inputs to the controller. The goal is to minimize the Boolean function using the Karnaugh Map principle:

$$F(A, B, C, D) = \sum m(0, 1, 4, 5, 6, 7, 8, 10, 11, 12, 14) + \sum d(2, 3, 9, 13, 15)$$

### (a) How a Karnaugh map works
<!-- q: open id="777da959" marks="4" -->

Explain how the Karnaugh map can be used to simplify the given Boolean function. Provide the steps you would take to set up and solve the Karnaugh map for the given function. (4 marks)

<details><summary>Solution</summary>

**The idea (1 mark).** The map puts input combinations that differ in **one** variable next to each other. When two neighbours are both 1, that variable doesn't matter, so it can be dropped.

**The steps (3 marks):**

1. Draw a 4 by 4 grid. Label the rows $AB$ and the columns $CD$ in the order 00, 01, 11, 10.
2. Put 1 in each minterm's cell, X in each don't-care cell, and 0 in the rest.
3. Circle the 1s in rectangles of 1, 2, 4, 8 or 16 cells, as large and as few as possible. Groups may overlap and wrap round the edges, and an X may be used when it makes a group bigger.
4. For each group, keep only the letters that don't change inside it.
5. OR the terms together.

**Revise:** [[mechatronics/20-karnaugh-maps|Karnaugh Maps]].

</details>

### (b) The minimal expression
<!-- q: sketch id="7d625f36" marks="6" -->

Use the Karnaugh map to simplify the given Boolean function $F(A, B, C, D)$. Show the steps clearly, including grouping the 1's and don't-cares, and obtain the minimal Boolean expression. (6 marks)

<details><summary>Solution</summary>

**Fill the map (3 marks).** There are 11 ones and 5 don't-cares, and $11 + 5 = 16$, so no cell is 0.

![Karnaugh map in which every one of the 16 cells is a 1 or a don't-care X, with one group covering the whole map, so F = 1](../../mechatronics/images/logic-f1-groups.svg)

**Group (2 marks).** Treat every X as 1. All 16 cells then make one group.

**Read it off (1 mark).** Every letter changes somewhere inside the group, so every letter is dropped:

$$\boldsymbol{F = 1}$$

**What to check in your drawing:**

- Rows and columns are in the order 00, 01, 11, 10.
- The 1s and Xs are in the right cells, and there are no 0s.
- One loop goes round the whole map.

If you didn't use the don't-cares, you get $F = AD' + A'B + A'C' + AB'C$. It gives the right output, but it isn't minimal.

**Revise:** [[mechatronics/20-karnaugh-maps|Karnaugh Maps]].

</details>

### (c) What minimization does for the controller
<!-- q: open id="b1108c62" marks="10" -->

After simplifying the Boolean function, discuss the impact of the minimization on the control logic of the Mechatronic system. How does the simplified Boolean function optimize the control of the system's components (e.g., actuators, sensors)? What are the practical benefits of using simplified Boolean functions in real-world mechatronic systems? (10 marks)

<details><summary>Solution</summary>

**Impact on this controller (3 marks).** The unsimplified form needs eleven 4-input AND gates and an 11-input OR gate. $F = 1$ needs none: the output is wired to logic 1. It means that, for every input that can really happen, the arm is told to act.

**Effect on actuators and sensors (3 marks):**

1. **Actuators** get their command sooner, because there are fewer gates to pass through.
2. **Sensors:** a letter that disappears from the answer is a sensor that this output doesn't need. Here none of the four affects $F$, so ask whether they are needed for this output at all.
3. **Safety:** this holds only if combinations 2, 3, 9, 13 and 15 truly can't happen. If a broken sensor could produce one, set those cells to 0 and use $F = AD' + A'B + A'C' + AB'C$.

**Practical benefits (4 marks, 1 each):**

1. **Faster response:** fewer gate delays.
2. **Lower cost and power:** fewer chips and a smaller board, or a shorter PLC program.
3. **Better reliability:** fewer parts and joints that can fail.
4. **Easier maintenance:** a short expression is easier to read, test and change.

**Revise:** [[mechatronics/20-karnaugh-maps|Karnaugh Maps]].

</details>

## About this mock exam

These are the four questions of the 2024/2025 paper, with its marks, its "all of Section I and one other from Section II" rule and its 2 hours. The paper prints one total for a part, so how the marks are shared inside an answer is ours. In Question 3 the paper prints the diameter's unit as m/s² and gives no unit for $h$; both are taken as metres. Every number is checked in `scripts/diagrams/ssg415_mocks.py`.
