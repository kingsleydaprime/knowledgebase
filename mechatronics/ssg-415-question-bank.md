---
id: 343615be-a000-4e7a-a380-806c0eeb0381
kind: reference
---

# SSG 415 Question Bank

Every question from the SSG 415 (Mechatronics and Robotic Systems) papers the author collected, in one place: the 2025/26 and 2024/25 papers, the questions shared by the 2020/21 and 2023/24 papers, two class quizzes and a tutorial. The questions are left unsolved on purpose, and each one points to the lesson that teaches it. For calculation questions, the final figures sit in a hidden "Check" block so you can mark your attempt without seeing the working.

**How to use this:** attempt each question closed-book, on paper, as if in the exam. Then open the Check block, and if you're off, go to the linked lesson. The value is in the attempt.

**To sit a whole paper against the clock:** the 2025/26, 2024/25 and 2023/24 papers are also [[old-unilag-systems-engineering/400l/ssg-415-mock-exam-1|Mock Exam 1]], [[old-unilag-systems-engineering/400l/ssg-415-mock-exam-2|Mock Exam 2]] and [[old-unilag-systems-engineering/400l/ssg-415-mock-exam-3|Mock Exam 3]], with full working and marks.

**The most repeated items, so learn these cold:** an uncertainty calculation by root-sum-square (all four papers), a four-variable Karnaugh map (all four papers and the tutorial), transfer functions with their analogous circuits (all four papers and Quiz 2), the two-train car (2024/25 and 2025/26), the rotational system with a shaft and a damper (2020/21 and 2023/24), the one-link arm (every paper except 2024/25), and the five elements with the design process.

Some figures on the papers could not be read. Where that happens the question says what the figure most likely shows.

---

## 2025/26 paper

Answer both questions in Section I (20 marks each) and any two in Section II (15 marks each), in 2 hours.

### Question 1 (20 marks): short answers

- **(a)** Explain how mechanical systems, electronics and computing work together in a manufacturing plant, with one example. → [[mechatronics/01-what-mechatronics-is|01 — What Mechatronics Is]]
- **(b)** With a flow diagram, explain the design process for an automated assembly line. → [[mechatronics/03-the-mechatronic-design-process|03 — The Mechatronic Design Process]]
- **(c)** Explain four mechatronic systems in a car, and the role of integration in each. → [[mechatronics/04-examples-of-mechatronic-systems|04 — Examples of Mechatronic Systems]]
- **(d)** Explain the importance of a datasheet when choosing a drone's position and speed sensors. → [[mechatronics/07-choosing-and-classifying-sensors|07 — Choosing and Classifying Sensors]]
- **(e)** List four performance characteristics of sensors. → [[mechatronics/06-sensor-performance-characteristics|06 — Sensor Performance Characteristics]]
- **(f)** List four criteria used to classify the sensors in a wearable health monitor, and how each affects performance. → [[mechatronics/07-choosing-and-classifying-sensors|07 — Choosing and Classifying Sensors]]

### Question 2 (20 marks): the two-train car again

- The system is the one in the 2024/25 paper below. Write its equations, compare the two analogies, draw both circuits, find $Y(s)/F(s)$, and discuss its order, coupling and response. → [[mechatronics/19-two-mass-coupled-systems|19 — Two-Mass Coupled Systems and Analogies]]

  <details><summary>Check</summary>

  The equations and the transfer functions are in the 2024/25 Check. The system is fourth order.

  </details>

### Question 3 (15 marks): the robot's speed

- The 2020/21 uncertainty question again: $\omega = \sqrt{F/(mr)}$, with $m = 200 \pm 0.01$ g, $r = 25 \pm 0.01$ mm and $F = 500$ N $\pm 0.1\%$. → [[mechatronics/08-measurement-uncertainty|08 — Measurement Uncertainty and Error Propagation]]

  <details><summary>Check</summary>

  $\omega = 316.2 \pm 0.17$ rad/s, which is 0.054%.

  </details>

### Question 4 (15 marks): the robotic arm's Karnaugh map

- The function from the 2024/25 paper. Write its canonical form, draw the map, and discuss alternative expressions, gate count, delay and reliability. → [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]]

  <details><summary>Check</summary>

  $F = 1$. With the don't-cares forced to 0, $F = AD' + A'B + A'C' + AB'C$.

  </details>

### Question 5 (15 marks): the one-link arm

- The arm from the 2020/21 and 2023/24 papers: linearise it and write the state-space form. → [[mechatronics/35-robot-dynamics|35 — Robot Dynamics]]

  <details><summary>Check</summary>

  $\dot x_1 = x_2$ and $\dot x_2 = -\dfrac{3g}{2a}x_1 + \dfrac{3}{ma^2}\tau$.

  </details>

### Question 6 (15 marks): three hanging masses

- $M_1$ hangs from a ceiling by a spring $K_1$ and a damper $f_1$. A spring $K_2$ joins $M_1$ to $M_2$. A spring $K_3$ and a damper $f_3$ join $M_2$ to $M_3$. The forces $F_1$ and $F_2$ push $M_1$ and $M_2$ down. Draw the free-body diagrams and the mechanical network, and write the equations. → [[mechatronics/14-translational-systems|14 — Translational Systems]]

  <details><summary>Check</summary>

  $M_1\ddot x_1 + f_1\dot x_1 + K_1x_1 + K_2(x_1 - x_2) = F_1$, $M_2\ddot x_2 + K_2(x_2 - x_1) + f_3(\dot x_2 - \dot x_3) + K_3(x_2 - x_3) = F_2$ and $M_3\ddot x_3 + f_3(\dot x_3 - \dot x_2) + K_3(x_3 - x_2) = 0$.

  </details>

---

## 2024/25 paper

### Question 1 (20 marks): mechatronics in practice

- **(a)** Explain the role of mechatronics in a manufacturing plant. → [[mechatronics/01-what-mechatronics-is|01 — What Mechatronics Is]]
- **(b)** Apply the five elements of mechatronics to a robotic arm. → [[mechatronics/02-the-five-elements-of-mechatronics|02 — The Five Elements of Mechatronics]]
- **(c)** With a diagram, describe the design process for an automated assembly line. → [[mechatronics/03-the-mechatronic-design-process|03 — The Mechatronic Design Process]]
- **(d)** Explain the role of a sensor datasheet when choosing position and speed sensors for a drone. → [[mechatronics/07-choosing-and-classifying-sensors|07 — Choosing and Classifying Sensors]]

  <details><summary>Check</summary>

  The datasheet gives range, accuracy, sensitivity, supply, output type, response time, operating limits and pinout, so you can select a sensor that meets the requirement, interface it (signal conditioning, ADC resolution) and predict the system's error.

  </details>

### Question 2: the two-car train

- Car $M_2$ is joined to a fixed wall by a spring $K_2$ and a damper $f_2$. Car $M_1$ is joined to $M_2$ by a spring $K_1$ and a damper $f_1$, and a force $F$ pulls $M_1$. The wheels have no friction. Write the equations of motion, find $Y_1(s)/F(s)$ and $Y_2(s)/F(s)$, and draw the mechanical network and the force–voltage and force–current circuits. → [[mechatronics/19-two-mass-coupled-systems|19 — Two-Mass Coupled Systems and Analogies]] and [[mechatronics/18-electrical-systems-and-analogies|18 — Electrical Systems and the Two Analogies]]

  <details><summary>Check</summary>

  $M_1\ddot y_1 + f_1(\dot y_1 - \dot y_2) + K_1(y_1 - y_2) = F$ and $M_2\ddot y_2 + f_2\dot y_2 + K_2y_2 + f_1(\dot y_2 - \dot y_1) + K_1(y_2 - y_1) = 0$.

  With $A_1 = M_1s^2 + f_1s + K_1$, $B = f_1s + K_1$ and $A_2 = M_2s^2 + (f_1 + f_2)s + K_1 + K_2$: $\dfrac{Y_1}{F} = \dfrac{A_2}{A_1A_2 - B^2}$ and $\dfrac{Y_2}{F} = \dfrac{B}{A_1A_2 - B^2}$.

  Force–voltage: $M \to L$, $f \to R$, $K \to 1/C$. Force–current: $M \to C$, $f \to 1/R$, $K \to 1/L$.

  </details>

### Question 3: the uncertainty of a discharge coefficient

- The discharge coefficient is $C_q = \dfrac{W}{t\rho A\sqrt{2gh}}$ with $A = \pi d^2/4$. The readings are $W = 200 \pm 0.23$ kg, $t = 500 \pm 2$ s, $\rho = 1000$ kg/m³, $d = 1.25 \pm 0.11$ m, $g = 9.81 \pm 0.11$ m/s² and $h = 3.66 \pm 0.003$ m. Find $C_q$ and its uncertainty, and say which reading matters most. (The paper prints the unit of $d$ as m/s², a misprint.) → [[mechatronics/08-measurement-uncertainty|08 — Measurement Uncertainty and Error Propagation]]

  <details><summary>Check</summary>

  $A = 1.2272$ m², $\sqrt{2gh} = 8.474$ m/s, $C_q = 3.85 \times 10^{-5}$. The relative errors are 0.115% ($W$), 0.40% ($t$), 17.6% ($d$, doubled because it is squared), 0.56% ($g$, halved) and 0.041% ($h$, halved). Root-sum-square 17.6%, so $C_q = (3.85 \pm 0.68) \times 10^{-5}$; worst case 18.7%. The diameter dominates.

  </details>

### Question 4: a Karnaugh map

- Minimise $F = \sum m(0, 1, 4, 5, 6, 7, 8, 10, 11, 12, 14) + \sum d(2, 3, 9, 13, 15)$, and say why minimising logic matters in a controller. → [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]]

  <details><summary>Check</summary>

  The 11 minterms and 5 don't-cares fill all 16 cells, so taking every don't-care as 1 gives $F = 1$: the output is always on. Minimising removes gates, which cuts cost and power and speeds the response.

  </details>

---

## 2020/21 and 2023/24 papers

These two papers are the same except for Question 3, so they are kept together, and Question 3 gives the year. The short-answer items come first.

### Short-answer items from both papers

- **Definitions.** Define mechatronics, and give examples of mechatronic products. → [[mechatronics/01-what-mechatronics-is|01 — What Mechatronics Is]] and [[mechatronics/04-examples-of-mechatronic-systems|04 — Examples of Mechatronic Systems]]
- **The five elements.** Name and explain the five elements of a mechatronic system. → [[mechatronics/02-the-five-elements-of-mechatronics|02]]
- **The design process.** Draw the mechatronic design process as a loop, and explain why it is concurrent rather than sequential. → [[mechatronics/03-the-mechatronic-design-process|03]]
- **Sensors.** Define a sensor, give six performance characteristics, and give the criteria for classifying sensors. → [[mechatronics/06-sensor-performance-characteristics|06 — Sensor Performance Characteristics]] and [[mechatronics/07-choosing-and-classifying-sensors|07]]

  <details><summary>Check</summary>

  Characteristics include range, accuracy, precision, sensitivity, resolution, linearity, hysteresis, response time, drift and offset. Sensors are classified by what they measure, by power (active or passive), by output (analogue or digital), by contact, by operating principle and by application.

  </details>

### Question 2: a rotational system

- A torque $T(t)$ turns an inertia $J$ (angle $\theta_1$), joined by a flexible shaft of stiffness $K$ to a viscous damper $f$ (angle $\theta_2$) on the wall. Write the equations of motion, find $\theta_1(s)/T(s)$ and $\theta_2(s)/T(s)$, and draw the torque–voltage and torque–current analogous circuits. → [[mechatronics/16-rotational-systems|16 — Rotational Systems]] and [[mechatronics/18-electrical-systems-and-analogies|18]]

  <details><summary>Check</summary>

  $T = J\ddot\theta_1 + K(\theta_1 - \theta_2)$ and $K(\theta_1 - \theta_2) = f\dot\theta_2$.

  $\dfrac{\theta_2}{T} = \dfrac{K}{s(Jfs^2 + JKs + Kf)}$ and $\dfrac{\theta_1}{T} = \dfrac{fs + K}{s(Jfs^2 + JKs + Kf)}$.

  Torque–voltage: $J \to L$, $f \to R$, $K \to 1/C$, speed $\to$ current (two meshes sharing $C$). Torque–current: $J \to C$, $f \to 1/R$, $K \to 1/L$, speed $\to$ node voltage.

  </details>

### Question 3: uncertainty

- **(2020/21)** The speed of a rotating mass is $\omega = \sqrt{F/(mr)}$, with $m = 200 \pm 0.01$ g, $r = 25 \pm 0.01$ mm and $F = 500$ N $\pm 0.1\%$. Find $\omega$ and its uncertainty. → [[mechatronics/08-measurement-uncertainty|08 — Measurement Uncertainty and Error Propagation]]

  <details><summary>Check</summary>

  $\omega = 316.2$ rad/s. Root-sum-square relative uncertainty $5.39 \times 10^{-4}$, so $\omega = 316.2 \pm 0.17$ rad/s. Worst case 0.0725%, $\pm 0.23$ rad/s.

  </details>

- **(2023/24)** The impedance is $Z = \sqrt{R^2 + (X_L - X_C)^2}$ (the paper prints a plus sign), with a 5% uncertainty in each of $R = 2$ kΩ, $L = 0.8$ H and $C = 5$ µF. Find $Z$ and its uncertainty. The frequency is not given, so state the one you assume. → [[mechatronics/08-measurement-uncertainty|08]]

  <details><summary>Check</summary>

  At 50 Hz: $X_L = 251.3$ Ω, $X_C = 636.6$ Ω, $Z = 2036.8$ Ω, and $Z = 2037 \pm 98$ Ω (about 4.8%) by root-sum-square.

  </details>

### Question 4: a one-link robot arm

- A one-link arm obeys $\tau = \tfrac{1}{3}ma^2\ddot\theta + \tfrac{1}{2}mga\sin\theta$. Linearise it about $\theta = 0$, write it in state-space form with $x_1 = \theta$ and $x_2 = \dot\theta$, and find $\Theta(s)/\tau(s)$. → [[mechatronics/35-robot-dynamics|35 — Robot Dynamics: Newton–Euler and Lagrangian]], [[control-theory/03-modelling-1|Control Theory 03 — Modelling 1]] and [[control-theory/56-state-space-1|Control Theory 55 — State Space 1]]

  <details><summary>Check</summary>

  $\dot x_1 = x_2$ and $\dot x_2 = -\dfrac{3g}{2a}x_1 + \dfrac{3}{ma^2}\tau$, with $y = x_1$. So $\dfrac{\Theta}{\tau} = \dfrac{3/(ma^2)}{s^2 + 3g/(2a)}$: an undamped oscillator with poles at $\pm j\sqrt{3g/(2a)}$.

  </details>

### Question 5: a Karnaugh map

- Minimise $F(A, B, C, D) = \sum m(1, 3, 4, 6, 8, 9, 11, 13, 15) + \sum d(0, 2, 14)$. → [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]]

  <details><summary>Check</summary>

  $F = \bar A\bar B + \bar A\bar D + AD + \bar B\bar C$ (four terms, eight literals; no three terms can cover it). $\bar BD$ can take the place of $\bar A\bar B$, which is just as small: $F = AD + \bar BD + \bar B\bar C + \bar A\bar D$.

  </details>

---

## Quizzes and the tutorial

- **Quiz 1.** Reduce five block diagrams, built from forward blocks $G_1$ to $G_4$ and feedback blocks $H_1$ and $H_2$, to $C/R$. The diagrams are drawn, and the quiz worked, in [[mechatronics/17-block-diagram-reduction|lesson 17]]. → [[mechatronics/17-block-diagram-reduction|17 — Block Diagram Reduction]]
- **Quiz 2.** For ten translational and rotational systems, draw the free-body diagram and the mechanical network, write the differential equations, draw the force–voltage and force–current analogous circuits, and find $X_1/F$ or $\theta_1/T$. The systems are drawn and worked in [[mechatronics/14-translational-systems|lesson 14]] to [[mechatronics/19-two-mass-coupled-systems|lesson 19]]. → [[mechatronics/14-translational-systems|14 — Translational Systems: Free-Body Diagrams and Networks]], [[mechatronics/15-transfer-functions|15 — Transfer Functions]], [[mechatronics/16-rotational-systems|16]], [[mechatronics/18-electrical-systems-and-analogies|18]] and [[mechatronics/19-two-mass-coupled-systems|19]]
- **Tutorial.** Minimise $F = \sum m(0, 1, 2, 5, 7, 8, 10, 13, 15)$. → [[mechatronics/20-karnaugh-maps|20]]

  <details><summary>Check</summary>

  $F = BD + \bar B\bar D + \bar A\bar B\bar C$. The third term can equally be $\bar A\bar C D$.

  </details>

---

## About this page

The questions come from the SSG 415 papers for 2020/21, 2023/24, 2024/25 and 2025/26, two class quizzes and a tutorial, reworded. Every figure in a Check block is asserted in `scripts/diagrams/mechatronics_ssg415_bank.py`.

Related: [[mechatronics/question-bank|Mechatronics Question Bank]], [[mechatronics/index|Mechatronics]].
