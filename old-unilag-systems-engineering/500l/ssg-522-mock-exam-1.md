---
id: c53a34ca-5733-4664-a24e-cd96fdd6f257
kind: exam
minutes: 120
choose: 4
---

# SSG 522 Mock Exam 1

This paper covers the postulates of systems analysis, information, feedback, mechanical elements, equations of motion, block diagrams, free and forced response, sensitivity and signals. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The three postulates
<!-- q: open id="134c5f3f" marks="6" -->

State the three fundamental postulates of systems analysis. For each one, say what it means in a circuit with a battery and a lamp. (6 marks)

<details><summary>Solution</summary>

Each postulate earns 1 mark for the statement and 1 for the circuit.

1. **Component postulate** (2 marks). The behaviour of a component is completely described by an equation between its across and its through variable, whatever it is joined to. The lamp obeys $V = IR$ in any circuit.
2. **Continuity postulate**, or vertex postulate (2 marks). At any joint, the through variables add up to zero. The current that comes to a joint in the wire also leaves it.
3. **Compatibility postulate**, or circuit postulate (2 marks). Around any closed loop, the across variables add up to zero. The lamp drops exactly the voltage that the battery gives.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (b) A borehole and a sprinkler
<!-- q: open id="608f0724" marks="6" -->

A borehole pump raises the pressure by 90 kPa. A pipe with a resistance of 3 and a sprinkler with a resistance of 12 are in the same loop, both in kPa for each litre a minute. Find the flow and the pressure drop across each one. (6 marks)

<details><summary>Solution</summary>

**What we know:** pump $= 90$ kPa, $R_p = 3$, $R_s = 12$. **What we want:** $q = ?$, $p_p = ?$, $p_s = ?$

The parts are in one line, so the same $q$ goes through both. Go round the loop:

$$\begin{aligned}
p_\text{pump} - R_p q - R_s q &= 0 &&\text{put the values in} \\
90 - 3q - 12q &= 0 &&\text{collect the } q \text{ terms} \\
90 - 15q &= 0 &&\text{add } 15q \text{ to both sides} \\
90 &= 15q &&\text{divide both sides by 15} \\
\mathbf{6} &= q
\end{aligned}$$

The loop equation earns (2 marks), and the flow, **6 litres a minute**, earns (2 marks).

$$\begin{aligned}
p_p &= R_p \times q &&\text{put the values in} \\
p_p &= 3 \times 6 &&\text{multiply} \\
p_p &= \mathbf{18 \text{ kPa}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
p_s &= R_s \times q &&\text{put the values in} \\
p_s &= 12 \times 6 &&\text{multiply} \\
p_s &= \mathbf{72 \text{ kPa}}
\end{aligned}$$

This earns (1 mark). The drops add up to 90, so the loop closes.

![A loop with a pump that raises 90 kilopascals, a pipe that drops 18 and a sprinkler that drops 72, with a flow of 6 litres a minute](../../control-theory/images/ssg522-m1-loop.svg)

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (c) The missing water
<!-- q: open id="e287e0db" marks="3" -->

At a joint in a garden, 6 litres a minute come in. The two pipes that leave carry 3.2 and 2.3 litres a minute. How much water is missing, and which postulate tells you so? (3 marks)

<details><summary>Solution</summary>

**What we want:** leak $q_L = ?$

$$\begin{aligned}
q_\text{in} - q_1 - q_2 - q_L &= 0 &&\text{put the values in} \\
6 - 3.2 - 2.3 - q_L &= 0 &&\text{subtract 3.2 from 6} \\
2.8 - 2.3 - q_L &= 0 &&\text{subtract 2.3 from 2.8} \\
0.5 - q_L &= 0 &&\text{add } q_L \text{ to both sides} \\
\mathbf{0.5} &= q_L
\end{aligned}$$

**0.5 litres a minute** are leaking (2 marks). The **continuity** postulate says that what comes in must go out (1 mark).

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

## Question 2

A weather station sends one of four messages each day.

| Message | Probability |
| --- | --- |
| Sunny | 1/2 |
| Cloudy | 1/4 |
| Rain | 1/8 |
| Storm | 1/8 |

### (a) Surprise, and average surprise
<!-- q: open id="9e1f9415" marks="7" -->

Find the self-information of each message, and then the entropy of the station. (7 marks)

<details><summary>Solution</summary>

**What we know:** the four probabilities $p$. **What we want:** each $I = ?$, and $H = ?$

For "storm", and "rain" is the same:

$$\begin{aligned}
I &= -\log_2 p &&\text{put the value in} \\
I &= -\log_2 \tfrac{1}{8} &&\text{write 1/8 as a power of 2} \\
I &= -\log_2 2^{-3} &&\text{take the log} \\
I &= -(-3) &&\text{open the bracket} \\
I &= \mathbf{3 \text{ bits}}
\end{aligned}$$

In the same way, $\tfrac{1}{2} = 2^{-1}$ gives 1 bit, and $\tfrac{1}{4} = 2^{-2}$ gives 2 bits. The four values earn (4 marks, 1 for each).

| Message | $p$ | $I$ (bits) | $p \times I$ |
| --- | --- | --- | --- |
| Sunny | 0.5 | 1 | 0.5 |
| Cloudy | 0.25 | 2 | 0.5 |
| Rain | 0.125 | 3 | 0.375 |
| Storm | 0.125 | 3 | 0.375 |

$$\begin{aligned}
H &= \sum p \times I &&\text{put in the last column} \\
H &= 0.5 + 0.5 + 0.375 + 0.375 &&\text{add 0.5 and 0.5} \\
H &= 1 + 0.375 + 0.375 &&\text{add 0.375} \\
H &= 1.375 + 0.375 &&\text{add} \\
H &= \mathbf{1.75 \text{ bits}}
\end{aligned}$$

The products earn (1 mark), and the entropy (2 marks).

![Two bar charts side by side. The rarer a message is, the taller its bar of self-information: sunny 1 bit, cloudy 2, rain 3 and storm 3](../../control-theory/images/ssg522-m1-info.svg)

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) A station that is harder to guess
<!-- q: open id="c82ca1ff" marks="3" -->

In another town, the four messages are equally likely. Find the entropy there, and say what the bigger or smaller value means. (3 marks)

<details><summary>Solution</summary>

**What we know:** $n = 4$ equally likely messages. **What we want:** $H = ?$

$$\begin{aligned}
H &= \log_2 n &&\text{put the value in} \\
H &= \log_2 4 &&\text{take the log} \\
H &= \mathbf{2 \text{ bits}}
\end{aligned}$$

This earns (2 marks). It is bigger than 1.75 bits, so that town's weather is **harder to guess**. Equal chances always give the largest entropy (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (c) A room that keeps itself cool
<!-- q: sketch id="371b9228" marks="5" -->

Draw a block diagram of a closed loop that keeps a room at 24 °C with an air conditioner. Label the reference, the error, the controller, the plant, the sensor and the output. Then say what makes it a closed loop and not an open one. (5 marks)

<details><summary>Solution</summary>

![A closed loop for a cool room. The reference of 24 degrees goes to a summing point, the error goes to the controller, then to the plant, which is the air conditioner and the room. A thermometer sends the room temperature back to the summing point with a minus sign](../../control-theory/images/ssg522-m1-room.svg)

**What to check in your drawing:**

- A summing point takes the reference and subtracts the measured temperature, which gives the error (1 mark).
- The controller comes first, and then the plant (1 mark).
- The output is the room's temperature (1 mark).
- The thermometer is in a path that goes **back** to the summing point (1 mark).

It is closed because the output is **measured and compared** with the reference. An open loop would run for a fixed time and never check (1 mark).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

## Question 3

### (a) Three elements, three forces
<!-- q: open id="0a56df80" marks="6" -->

Find the force in each element: (i) a 4 kg mass that accelerates at 2 m/s²; (ii) a spring of 200 N/m, whose ends have moved 0.12 m and 0.04 m; (iii) a damper of 30 N·s/m, whose ends move at 0.5 m/s and 0.1 m/s. (6 marks)

<details><summary>Solution</summary>

**What we want:** $F = ?$ for each element.

**(i) The mass:**

$$\begin{aligned}
F &= M \times a &&\text{put the values in} \\
F &= 4 \times 2 &&\text{multiply} \\
F &= \mathbf{8 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**(ii) The spring:**

$$\begin{aligned}
F &= K(x_1 - x_2) &&\text{put the values in} \\
F &= 200(0.12 - 0.04) &&\text{subtract in the bracket} \\
F &= 200 \times 0.08 &&\text{multiply} \\
F &= \mathbf{16 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**(iii) The damper:**

$$\begin{aligned}
F &= f(v_1 - v_2) &&\text{put the values in} \\
F &= 30(0.5 - 0.1) &&\text{subtract in the bracket} \\
F &= 30 \times 0.4 &&\text{multiply} \\
F &= \mathbf{12 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mechatronics/13-mechanical-system-elements|Mechanical System Elements]].

</details>

### (b) The free-body diagram
<!-- q: sketch id="8994e88d" marks="5" -->

A mass $M$ hangs from a ceiling by a spring $K$ and a damper $f$, side by side. A force $F(t)$ pulls it down, and $x$ is measured downward from rest. Draw the free-body diagram, and write the equation of motion. (5 marks)

<details><summary>Solution</summary>

![A free-body diagram. The force F of t points down from the mass. The spring force K x, the damper force f dx/dt and the inertia force M d squared x by dt squared point up](../../control-theory/images/ssg522-m1-fbd.svg)

**What to check in your drawing:**

- $F(t)$ points down (1 mark).
- The spring force $Kx$ and the damper force $f\dfrac{dx}{dt}$ both point up, against the motion (2 marks).

The force that remains accelerates the mass:

$$F(t) = M\frac{d^2x}{dt^2} + f\frac{dx}{dt} + Kx$$

The equation earns (2 marks). Gravity isn't in it, because the spring already balances the weight at rest.

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (c) Two masses in a chain
<!-- q: open id="033d2a6e" marks="4" -->

Write the equation of motion of each mass in this picture. Both $x_1$ and $x_2$ are measured downward from rest. (4 marks)

![Two masses in a chain from a ceiling. Spring K1 holds mass M1. Spring K2 and damper f2, side by side, join M1 to M2. The force F pulls M2 down](../../control-theory/images/ssg522-m1-chain.svg)

<details><summary>Solution</summary>

An element between two masses uses the **difference** of their movements.

**Mass 1** (2 marks):

$$M_1\ddot{x}_1 + K_1x_1 + K_2(x_1 - x_2) + f_2(\dot{x}_1 - \dot{x}_2) = 0$$

**Mass 2** (2 marks):

$$M_2\ddot{x}_2 + K_2(x_2 - x_1) + f_2(\dot{x}_2 - \dot{x}_1) = F$$

Check: $K_2$ and $f_2$ are in both equations, with opposite signs.

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

## Question 4

A controller with a gain of 5 drives a plant $\dfrac{2}{s + 3}$. The output is fed back through a perfect sensor, $H = 1$, and subtracted from the reference.

### (a) The closed loop
<!-- q: open id="f9a8b48b" marks="8" -->

Find the closed-loop transfer function, its pole, and the steady output when the reference is a step of 2.6. (8 marks)

<details><summary>Solution</summary>

**What we know:** controller $= 5$, plant $= \dfrac{2}{s + 3}$, $H = 1$, $R = 2.6$. **What we want:** $\dfrac{C}{R} = ?$, pole $s = ?$, steady $C = ?$

**The forward path**, where blocks in series multiply:

$$\begin{aligned}
G &= \text{controller} \times \text{plant} &&\text{put the values in} \\
G &= 5 \times \frac{2}{s + 3} &&\text{multiply} \\
G &= \frac{10}{s + 3}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\frac{C}{R} &= \frac{G}{1 + GH} &&\text{put } G \text{ and } H \text{ in} \\
\frac{C}{R} &= \frac{\frac{10}{s + 3}}{1 + \frac{10}{s + 3}} &&\text{multiply by } s + 3 \text{ at the top and bottom} \\
\frac{C}{R} &= \frac{10}{s + 3 + 10} &&\text{add 3 and 10} \\
\frac{C}{R} &= \mathbf{\frac{10}{s + 13}}
\end{aligned}$$

This earns (3 marks).

**The pole** is where the bottom is zero:

$$\begin{aligned}
s + 13 &= 0 &&\text{subtract 13 from both sides} \\
s &= \mathbf{-13}
\end{aligned}$$

This earns (1 mark). It is negative, so the loop is stable.

**The steady output** uses $s = 0$:

$$\begin{aligned}
C &= \frac{10}{s + 13} \times R &&\text{put 0 and 2.6 in} \\
C &= \frac{10}{0 + 13} \times 2.6 &&\text{add} \\
C &= \frac{10}{13} \times 2.6 &&\text{multiply 10 by 2.6} \\
C &= \frac{26}{13} &&\text{divide} \\
C &= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/13-block-diagrams-1|Block Diagrams 1]].

</details>

### (b) Draw it
<!-- q: sketch id="9e610aa9" marks="4" -->

Draw the block diagram of this loop, with every block and every sign: controller 5, plant $\dfrac{2}{s + 3}$, perfect sensor. (4 marks)

<details><summary>Solution</summary>

![A loop. R goes to a summing point, then through the block 5, then through the block 2 over s plus 3, to C. A line takes C back to the summing point with a minus sign](../../control-theory/images/ssg522-m1-block.svg)

**What to check in your drawing:**

- $R$ comes to the summing point with a plus, and the feedback comes with a **minus** (1 mark).
- The controller and the plant are in series, in that order (1 mark).
- The feedback starts from a take-off point on the output (1 mark).
- Every line has an arrow (1 mark).

**Revise:** [[control-theory/13-block-diagrams-1|Block Diagrams 1]].

</details>

### (c) Points on a diagram
<!-- q: open id="121ff852" marks="3" -->

What is a summing point, and what is a take-off point? A signal of 6 comes to a take-off point with two branches. What does each branch carry? (3 marks)

<details><summary>Solution</summary>

1. **Summing point** (1 mark): a circle where signals are added or subtracted. The sign at each arrow says which.
2. **Take-off point** (1 mark): a dot where one signal goes to several places, unchanged.

Each branch carries **6** (1 mark). A signal is information, so it isn't shared out like water.

**Revise:** [[control-theory/13-block-diagrams-1|Block Diagrams 1]].

</details>

## Question 5

The temperature $T$ of a small room, in degrees above the outside air, obeys

$$5\frac{dT}{dt} + T = u$$

where $t$ is in minutes and $u$ is the heater setting. At $t = 0$ the room is at $T = 8$, and the heater is set to $u = 20$ and left there.

### (a) Free, forced and total
<!-- q: open id="b285101e" marks="9" -->

Find the free response (the start of 8, with $u = 0$), the forced response ($u = 20$, with a start of 0), and the total response. Then find $T$ at $t = 5$ minutes. (9 marks)

<details><summary>Solution</summary>

**What we know:** $5\dfrac{dT}{dt} + T = u$, $T(0) = 8$, $u = 20$. **What we want:** $T_\text{free} = ?$, $T_\text{forced} = ?$, $T(5) = ?$

**The free response.** With no input, try $T = Ae^{st}$. Then $\dfrac{dT}{dt} = sAe^{st}$:

$$\begin{aligned}
5sAe^{st} + Ae^{st} &= 0 &&\text{divide by } Ae^{st} \text{ in every term} \\
5s + 1 &= 0 &&\text{subtract 1 from both sides} \\
5s &= -1 &&\text{divide both sides by 5} \\
s &= -0.2
\end{aligned}$$

It starts at 8, so $A = 8$, and $T_\text{free} = \mathbf{8e^{-0.2t}}$. This earns (3 marks).

**The forced response.** The equation is first order, with $\tau = 5$ and a gain of 1, so a step of 20 settles at 20:

$$\begin{aligned}
T_\text{forced} &= 20\left(1 - e^{-t/\tau}\right) &&\text{put } \tau = 5 \text{ in} \\
T_\text{forced} &= 20\left(1 - e^{-t/5}\right) &&\text{write 1/5 as 0.2} \\
T_\text{forced} &= \mathbf{20\left(1 - e^{-0.2t}\right)}
\end{aligned}$$

This earns (2 marks).

**The total.** The system is linear, so the two parts add:

$$\begin{aligned}
T &= T_\text{free} + T_\text{forced} &&\text{put the two parts in} \\
T &= 8e^{-0.2t} + 20\left(1 - e^{-0.2t}\right) &&\text{open the bracket} \\
T &= 8e^{-0.2t} + 20 - 20e^{-0.2t} &&\text{collect the } e^{-0.2t} \text{ terms} \\
T &= \mathbf{20 - 12e^{-0.2t}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
T(t) &= 20 - 12e^{-0.2t} &&\text{put } t = 5 \text{ in} \\
T(5) &= 20 - 12e^{-0.2 \times 5} &&\text{multiply in the power} \\
T(5) &= 20 - 12e^{-1} &&\text{put } e^{-1} \text{ in} \\
T(5) &= 20 - 12 \times 0.3679 &&\text{multiply} \\
T(5) &= 20 - 4.415 &&\text{subtract} \\
T(5) &= \mathbf{15.6 \text{ degrees}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/19-time-response-1|Time Response 1]].

</details>

### (b) Draw the three curves
<!-- q: sketch id="03b39b09" marks="4" -->

A room's free response is $8e^{-0.2t}$, and its forced response is $20(1 - e^{-0.2t})$, with $t$ in minutes. Sketch both of them and their total on one graph, from 0 to 25 minutes. (4 marks)

<details><summary>Solution</summary>

![Three curves against time. The free response falls from 8 to 0, the forced response rises from 0 to 20, and the total rises from 8 to 20 and passes 15.6 at 5 minutes](../../control-theory/images/ssg522-m1-response.svg)

**What to check in your drawing:**

- The free curve starts at 8 and dies away to 0 (1 mark).
- The forced curve starts at 0 and settles at 20 (1 mark).
- The total starts at 8 and settles at 20 (1 mark).
- No curve goes past 20, because a first-order system can't overshoot (1 mark).

**Revise:** [[control-theory/19-time-response-1|Time Response 1]].

</details>

### (c) How long until it settles?
<!-- q: open id="53fa2e90" marks="2" -->

A first-order system has a time constant of 5 minutes. About how long does it take to settle within 2% of its final value? (2 marks)

<details><summary>Solution</summary>

**What we know:** $\tau = 5$ minutes. **What we want:** $t_s = ?$

$$\begin{aligned}
t_s &= 4\tau &&\text{put the value in} \\
t_s &= 4 \times 5 &&\text{multiply} \\
t_s &= \mathbf{20 \text{ minutes}}
\end{aligned}$$

The rule earns (1 mark), and the answer (1 mark).

**Revise:** [[control-theory/19-time-response-1|Time Response 1]].

</details>

## Question 6

### (a) The plant gets stronger
<!-- q: open id="9a85e563" marks="7" -->

A loop with a perfect sensor has a steady loop gain of 9. The plant's gain then rises by 20%. Find the sensitivity before the change, the exact percentage change in the closed loop, and compare it with the open loop. (7 marks)

<details><summary>Solution</summary>

**What we know:** $L = 9$, and then 20% more. **What we want:** $S = ?$, change $= ?$

$$\begin{aligned}
S &= \frac{1}{1 + L} &&\text{put the value in} \\
S &= \frac{1}{1 + 9} &&\text{add} \\
S &= \frac{1}{10} &&\text{divide} \\
S &= \mathbf{0.1}
\end{aligned}$$

This earns (2 marks).

**The new loop gain:**

$$\begin{aligned}
L_\text{new} &= L \times 1.2 &&\text{put the value in} \\
L_\text{new} &= 9 \times 1.2 &&\text{multiply} \\
L_\text{new} &= 10.8
\end{aligned}$$

**The closed loop before:**

$$\begin{aligned}
T &= \frac{L}{1 + L} &&\text{put 9 in} \\
T &= \frac{9}{1 + 9} &&\text{add} \\
T &= \frac{9}{10} &&\text{divide} \\
T &= 0.9
\end{aligned}$$

**And after:**

$$\begin{aligned}
T &= \frac{L}{1 + L} &&\text{put 10.8 in} \\
T &= \frac{10.8}{1 + 10.8} &&\text{add} \\
T &= \frac{10.8}{11.8} &&\text{divide} \\
T &= 0.9153
\end{aligned}$$

These earn (2 marks).

$$\begin{aligned}
\text{Change} &= \frac{\text{after} - \text{before}}{\text{before}} &&\text{put the values in} \\
\text{Change} &= \frac{0.9153 - 0.9}{0.9} &&\text{subtract on top} \\
\text{Change} &= \frac{0.0153}{0.9} &&\text{divide} \\
\text{Change} &= 0.017 &&\text{write it as a percentage} \\
\text{Change} &= \mathbf{1.7\%}
\end{aligned}$$

This earns (2 marks). The open loop would change by the full **20%**, so feedback made the change more than ten times smaller (1 mark). The quick estimate, $S \times 20\%$, gives 2%, which is close.

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

### (b) The measuring stick
<!-- q: open id="3cd52d00" marks="4" -->

"With a high loop gain, neither a changing plant nor a changing sensor can disturb the output." Say which half of this is true, which half is false, and why. (4 marks)

<details><summary>Solution</summary>

- **The plant: true** (1 mark). With a high loop gain, a change in the plant is made smaller by $1 + L$ (1 mark).
- **The sensor: false** (1 mark). With a high loop gain, the output is about $\dfrac{1}{H}$ times the reference. The loop trusts its sensor, so an error in $H$ goes almost fully into the output (1 mark).

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

### (c) Name the signal
<!-- q: open id="41cd7cc6" marks="4" -->

Which basic signal (step, impulse, sinusoid or exponential) is each of these most like? (i) a light that is switched on and stays on; (ii) one quick tap with a hammer; (iii) a pure note from a flute; (iv) the charge of a phone battery that loses the same fraction every hour. (4 marks)

<details><summary>Solution</summary>

- **(i)** A **step** (1 mark).
- **(ii)** An **impulse** (1 mark).
- **(iii)** A **sinusoid** (1 mark).
- **(iv)** An **exponential**, one that falls (1 mark).

**Revise:** [[digital-signal-processing/01-signals-and-systems|Signals and Systems]].

</details>

## About this mock exam

We hold no past paper for SSG 522, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 522 mocks together touch every topic on the course page. The systems and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg522_mocks.py`.
