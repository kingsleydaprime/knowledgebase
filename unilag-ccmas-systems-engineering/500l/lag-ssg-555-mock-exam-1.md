---
id: fdd3b29a-1e30-4ca2-9bdb-0d65e058ad47
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 555 Mock Exam 1

This paper covers the meters in a clinic, an oxygen line, a nurse-call board, a fan motor, a lorry with a trailer, and a flap that closes slowly. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Four meters in a clinic
<!-- q: open id="5e7d0a07" marks="5" -->

A technician reads four meters: (i) a flow meter that sits inside a water pipe, (ii) a voltmeter that touches the two ends of a fan, (iii) a force meter tied into the middle of a rope, (iv) two thermometers, one on each side of a wall, read as a difference. Say for each one whether it measures a through variable or an across variable. Then give the one question that settles it every time. (5 marks)

<details><summary>Solution</summary>

1. Through: the water passes through the meter (1 mark).
2. Across: it is read between two ends (1 mark).
3. Through: the pull passes along the rope and through the meter (1 mark).
4. Across: it is a difference between two sides (1 mark).

The question is: "Must I cut the thing open and put my meter **in** it, or can I touch the two **ends**?" In it means through, and two ends means across (1 mark).

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (b) What must it remember?
<!-- q: open id="047327d8" marks="5" -->

Choose state variables for each system, and give its order: (i) a tank of water that is filled and heated at the same time, (ii) a coil, a resistor and a capacitor in one loop. Then say why the resistor gives no state variable. (5 marks)

<details><summary>Solution</summary>

States are the things that store something, because these can't jump.

1. The tank: the **level** (how much water) and the **temperature** (how much heat) (1 mark). Two stores, so order 2 (1 mark).
2. The loop: the **current in the coil** and the **voltage of the capacitor** (1 mark). Two stores, so order 2 (1 mark).

The resistor stores nothing. It turns energy into heat at once, and its voltage is known as soon as you know the current. So it adds nothing to remember (1 mark).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (c) Everything passed, and the lights went out
<!-- q: open id="2e9a143d" marks="5" -->

A clinic in Ogbomoso buys a generator, a water pump and four fridges. Each one passes its own test. On the first night they all start in the same second, the generator stalls, and the clinic is dark. What do we call a property like this, that no single part has? Where does the fault lie? Give two things that a systems engineer would have done before the first night. (5 marks)

<details><summary>Solution</summary>

It is an **emergent property**: it belongs to the whole and to none of the parts (1 mark). The fault lies **between** the parts, in an assumption that nobody owned: that the loads never start together (2 marks).

Before the first night:

1. Write the interface down: the most power that may be drawn at one moment, starting current included (1 mark).
2. Test the whole clinic together, with everything starting at once, or make the loads start one after another (1 mark).

**Revise:** [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]].

</details>

## Question 2

A machine feeds oxygen through a hose, a filter and a mask, all in one loop. It raises the pressure by 80 kPa.

### (a) The filter with no label
<!-- q: open id="16ade62e" marks="6" -->

The hose has a resistance of 4, and the mask has 9, both in kPa for each litre a minute. The label of the filter has fallen off. A meter shows that 5 litres flow each minute. Find the resistance of the filter and the pressure across it. Name the postulate that you use for the loop. (6 marks)

<details><summary>Solution</summary>

**What we know:** machine $= 80$ kPa, $R_h = 4$, $R_m = 9$, $q = 5$ L/min. **What we want:** $R_f = ?$, $p_f = ?$

By the **compatibility** postulate, the rises and drops round the loop add up to zero (1 mark). By continuity the same $q$ goes through all three parts.

$$\begin{aligned}
p - R_h q - R_f q - R_m q &= 0 &&\text{put the values in} \\
80 - 4 \times 5 - 5R_f - 9 \times 5 &= 0 &&\text{multiply the first pair} \\
80 - 20 - 5R_f - 9 \times 5 &= 0 &&\text{multiply the last pair} \\
80 - 20 - 5R_f - 45 &= 0 &&\text{collect the numbers} \\
15 - 5R_f &= 0 &&\text{add } 5R_f \text{ to both sides} \\
15 &= 5R_f &&\text{divide both sides by 5} \\
\mathbf{3} &= R_f
\end{aligned}$$

This earns (4 marks).

$$\begin{aligned}
p_f &= R_f \times q &&\text{put the values in} \\
p_f &= 3 \times 5 &&\text{multiply} \\
p_f &= \mathbf{15 \text{ kPa}}
\end{aligned}$$

This earns (1 mark). Check: $20 + 15 + 45$ makes the full 80.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (b) One hose instead of two
<!-- q: open id="e02523a9" marks="5" -->

In another room, two hoses lie side by side between the same two joints. Their resistances are 6 and 3, and the pressure across them is 12 kPa. How much flows through each? The nurse wants one single hose that does the same job. Which resistance must it have? (5 marks)

<details><summary>Solution</summary>

**What we know:** $p = 12$ kPa across both, $R_1 = 6$, $R_2 = 3$. **What we want:** $q_1 = ?$, $q_2 = ?$, and one $R = ?$

$$\begin{aligned}
p &= R_1 q_1 &&\text{put the values in} \\
12 &= 6q_1 &&\text{divide both sides by 6} \\
\mathbf{2 \text{ L/min}} &= q_1
\end{aligned}$$

$$\begin{aligned}
p &= R_2 q_2 &&\text{put the values in} \\
12 &= 3q_2 &&\text{divide both sides by 3} \\
\mathbf{4 \text{ L/min}} &= q_2
\end{aligned}$$

This earns (2 marks). At the joint, by continuity, $q = q_1 + q_2$, which is 6 L/min (1 mark). One hose must pass all of it at the same pressure:

$$\begin{aligned}
p &= Rq &&\text{put the values in} \\
12 &= 6R &&\text{divide both sides by 6} \\
\mathbf{2} &= R
\end{aligned}$$

This earns (2 marks). It is smaller than both, because two roads are easier than one.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (c) The filter tells on itself
<!-- q: open id="82ff02f1" marks="4" -->

On a table, a new filter needs 12 kPa to pass 3 litres a minute. After a month in the clinic, it needs 20 kPa to pass 4 litres a minute. Is it still the same component? Use the component postulate, and say what probably happened. (4 marks)

<details><summary>Solution</summary>

**What we know:** new: $p = 12$ kPa, $q = 3$ L/min. Now: $p = 20$ kPa, $q = 4$ L/min. **What we want:** $R = ?$ for each

$$\begin{aligned}
R &= \dfrac{p}{q} &&\text{put the new values in} \\
R &= \dfrac{12}{3} &&\text{divide} \\
R &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
R &= \dfrac{p}{q} &&\text{put the values of today in} \\
R &= \dfrac{20}{4} &&\text{divide} \\
R &= \mathbf{5}
\end{aligned}$$

This earns (2 marks). By the component postulate, its equation doesn't depend on what it is joined to. So moving it from the table to the clinic can't explain the change (1 mark). The filter itself has changed: it is probably getting blocked with dust (1 mark).

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

## Question 3

### (a) Which bed is calling?
<!-- q: open id="c08a2220" marks="5" -->

A ward has 16 beds, and each one is equally likely to call the nurse. How many bits does the message "bed 11 is calling" carry? Suppose that a lamp first shows only which half of the ward it is. How many bits does the lamp give, and how many are still missing? Which rule about information do you see here? (5 marks)

<details><summary>Solution</summary>

**What we know:** one bed out of $n = 16$; one half of the ward out of $n = 2$. All are equally likely. **What we want:** $I = ?$ for each

$$\begin{aligned}
I &= \log_2 n &&\text{put the value in} \\
I &= \log_2 16 &&\text{use } 16 = 2^4 \\
I &= \mathbf{4 \text{ bits}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
I &= \log_2 n &&\text{put the value in} \\
I &= \log_2 2 &&\text{use } 2 = 2^1 \\
I &= \mathbf{1 \text{ bit}}
\end{aligned}$$

This earns (1 mark). Eight beds are left, so 3 bits are still missing (1 mark). The rule: information from separate messages **adds**, and 1 and 3 make 4 (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) Build a buzz from two steps
<!-- q: sketch id="1d42b6dc" marks="5" -->

A buzzer has the voltage 0 until $t = 1$ s, then 4 V until $t = 3$ s, and then 0 again. Show that this pulse is one step minus another step. Sketch the two steps and the pulse under each other, from 0 to 5 s. (5 marks)

<details><summary>Solution</summary>

![Three graphs under each other. A step goes up to 4 volts at 1 second. A second step goes up to 4 volts at 3 seconds. The first minus the second is a pulse of 4 volts between 1 and 3 seconds.](../../control-theory/images/c555-m1-pulse.svg)

**What to check in your drawing:**

- The first step is 0 before 1 s and 4 V after it, and it stays there (1 mark).
- The second step is 0 before 3 s and 4 V after it (1 mark).
- The pulse is 4 V only between 1 s and 3 s (1 mark).
- All three have the same time axis, so that the jumps stand under each other (1 mark).

After 3 s both steps are on, and 4 minus 4 is 0. That is why the pulse ends (1 mark).

**Revise:** [[digital-signal-processing/01-signals-and-systems|Signals and Systems]].

</details>

### (c) A cold night for the incubator
<!-- q: open id="804d4c2f" marks="5" -->

An incubator should be at 37 °C. Its temperature is $T = T_\text{room} + 0.5u$, where $u$ is the heater's power in watts. The controller sets $u = 18\,(37 - T)$. Find $T$ when the room is at 20 °C, and again when the room falls to 10 °C. By how much would an incubator with a fixed heater have cooled? (5 marks)

<details><summary>Solution</summary>

**What we know:** the two equations, $T_\text{room} = 20$, then 10. **What we want:** $T = ?$ for each

$$\begin{aligned}
T &= T_\text{room} + 0.5u &&\text{put } u = 18(37 - T) \text{ in} \\
T &= T_\text{room} + 0.5 \times 18(37 - T) &&\text{multiply 0.5 by 18} \\
T &= T_\text{room} + 9(37 - T) &&\text{open the bracket} \\
T &= T_\text{room} + 333 - 9T &&\text{add } 9T \text{ to both sides} \\
10T &= T_\text{room} + 333 &&\text{divide both sides by 10} \\
T &= \dfrac{T_\text{room} + 333}{10}
\end{aligned}$$

This earns (2 marks). In the room at 20 °C:

$$\begin{aligned}
T &= \dfrac{T_\text{room} + 333}{10} &&\text{put 20 in} \\
T &= \dfrac{20 + 333}{10} &&\text{add} \\
T &= \dfrac{353}{10} &&\text{divide} \\
T &= \mathbf{35.3 \text{ °C}}
\end{aligned}$$

And at 10 °C the same line gives $\dfrac{343}{10}$, so $T = \mathbf{34.3 \text{ °C}}$ (2 marks). With feedback the baby loses 1 °C. With a fixed $u$ the incubator would lose the whole 10 °C (1 mark).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

## Question 4

### (a) A fan motor as a fraction
<!-- q: open id="d96d2eab" marks="5" -->

A fan motor obeys $0.5\,\dot{\omega} + 2\,\omega = 8u$, where $u$ is the voltage and $\omega$ the speed in rad/s. It starts from rest. Find its transfer function, its pole and its DC gain. Which steady speed does 6 V give? (5 marks)

<details><summary>Solution</summary>

**What we know:** the equation, a start from rest, and $u = 6$ V. **What we want:** $G(s) = ?$, the pole $= ?$, $G(0) = ?$, and the speed $= ?$

$$\begin{aligned}
0.5\,\dot{\omega} + 2\,\omega &= 8u &&\text{take the Laplace transform} \\
0.5s\,\Omega + 2\,\Omega &= 8U &&\text{take } \Omega \text{ out} \\
(0.5s + 2)\,\Omega &= 8U &&\text{divide both sides by } (0.5s + 2)\,U \\
\dfrac{\Omega}{U} &= \dfrac{8}{0.5s + 2} &&\text{multiply above and below by 2} \\
G(s) &= \mathbf{\dfrac{16}{s + 4}}
\end{aligned}$$

This earns (2 marks). Below is zero at $s = \mathbf{-4}$, and that is the pole (1 mark).

$$\begin{aligned}
G(s) &= \dfrac{16}{s + 4} &&\text{put } s = 0 \text{ in} \\
G(0) &= \dfrac{16}{4} &&\text{divide} \\
G(0) &= \mathbf{4}
\end{aligned}$$

This earns (1 mark). Each volt gives 4 rad/s, so 6 V give **24 rad/s** (1 mark).

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

### (b) Back to the equation
<!-- q: open id="496db990" marks="5" -->

The label of a machine shows only $\dfrac{X(s)}{F(s)} = \dfrac{5}{2s^2 + 8s + 6}$. Write the differential equation that it stands for. Then find the poles, and say whether the machine swings after a small push. (5 marks)

<details><summary>Solution</summary>

**What we know:** the transfer function. **What we want:** the equation $= ?$, and the poles $s = ?$

$$\begin{aligned}
\dfrac{X}{F} &= \dfrac{5}{2s^2 + 8s + 6} &&\text{multiply across} \\
(2s^2 + 8s + 6)\,X &= 5F &&\text{put derivatives back for } s \\
2\ddot{x} + 8\dot{x} + 6x &= \mathbf{5F}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
2s^2 + 8s + 6 &= 0 &&\text{divide both sides by 2} \\
s^2 + 4s + 3 &= 0 &&\text{factorise} \\
(s + 1)(s + 3) &= 0
\end{aligned}$$

The poles are $\mathbf{-1}$ and $\mathbf{-3}$ (2 marks). Both are plain real numbers, with no $j$ in them, so it doesn't swing. It creeps back (1 mark).

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

### (c) Transform it, then make it late
<!-- q: open id="5711d440" marks="5" -->

Find the Laplace transform of $f(t) = 4 + 3e^{-2t}$. Write it as one fraction. Then the same signal starts 1.5 seconds later. What is its transform now? (5 marks)

<details><summary>Solution</summary>

**What we know:** 1 becomes $\dfrac1s$, and $e^{-at}$ becomes $\dfrac{1}{s + a}$, here with $a = 2$. **What we want:** $F(s) = ?$

$$\begin{aligned}
F(s) &= \dfrac4s + \dfrac{3}{s + 2} &&\text{make one denominator} \\
F(s) &= \dfrac{4(s + 2) + 3s}{s(s + 2)} &&\text{open the bracket} \\
F(s) &= \dfrac{4s + 8 + 3s}{s(s + 2)} &&\text{collect like terms} \\
F(s) &= \mathbf{\dfrac{7s + 8}{s(s + 2)}}
\end{aligned}$$

This earns (3 marks): 2 for the two terms, and 1 for the fraction. A delay of $T$ multiplies the transform by $e^{-sT}$ (1 mark). So it becomes $\mathbf{e^{-1.5s}\,\dfrac{7s + 8}{s(s + 2)}}$ (1 mark).

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

## Question 5

### (a) A lorry pulls a trailer
<!-- q: sketch id="5e1d2c2f" marks="7" -->

A lorry $M_1$ pulls a trailer $M_2$. The hook between them is a spring $K$ and a damper $f_1$ side by side. The engine pushes the lorry with a force $F$. The trailer's wheels drag on the road like a damper $f_2$. Leave out the lorry's own drag. The places are $x_1$ and $x_2$. Draw the mechanical network, and write one equation for each node. (7 marks)

<details><summary>Solution</summary>

![A mechanical network with the nodes x1 and x2 above the road. F and M1 stand between x1 and the road, K and f1 lie side by side between x1 and x2, and M2 and f2 stand between x2 and the road.](../../control-theory/images/c555-m1-lorry.svg)

**What to check in your drawing:**

- There are two nodes, $x_1$ and $x_2$, and one reference line, the road (1 mark).
- Both masses go from their node to the reference (1 mark).
- $K$ and $f_1$ lie side by side between the two nodes, $f_2$ goes from $x_2$ to the reference, and $F$ goes into $x_1$ (1 mark).

At each node, the forces of its elements add up to the force from outside:

$$M_1\ddot{x}_1 + f_1(\dot{x}_1 - \dot{x}_2) + K(x_1 - x_2) = F$$

$$M_2\ddot{x}_2 + f_2\dot{x}_2 + f_1(\dot{x}_2 - \dot{x}_1) + K(x_2 - x_1) = 0$$

The first equation earns (2 marks), and the second one (2 marks).

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (b) Draw the graph
<!-- q: sketch id="c80ef17b" marks="5" -->

Draw the signal flow graph of $x_1 = R - 3x_2$, $x_2 = 2x_1 + 0.5x_2$ and $C = 4x_2$. Then give the gain of the forward path and of each loop. Do the loops touch? (5 marks)

<details><summary>Solution</summary>

![A signal flow graph with the nodes R, x1, x2 and C in a row. The branches forward are 1, 2 and 4. A branch of minus 3 goes back from x2 to x1, and x2 has a loop of 0.5 on itself.](../../control-theory/images/c555-m1-graph.svg)

**What to check in your drawing:**

- Four nodes in a row, with the branches 1, 2 and 4 going forward (1 mark).
- A branch of $-3$ from $x_2$ back to $x_1$, with its minus (1 mark).
- A loop of $0.5$ from $x_2$ to itself (1 mark).

**What we know:** the branch gains. **What we want:** the path gain $= ?$, and the loop gain $= ?$

$$\begin{aligned}
\text{path} &= g_1 \times g_2 \times g_3 &&\text{put the branches in} \\
\text{path} &= 1 \times 2 \times 4 &&\text{multiply 1 by 2} \\
\text{path} &= 2 \times 4 &&\text{multiply} \\
\text{path} &= \mathbf{8}
\end{aligned}$$

$$\begin{aligned}
\text{big loop} &= g_1 \times g_2 &&\text{put its branches in} \\
\text{big loop} &= 2 \times (-3) &&\text{multiply} \\
\text{big loop} &= \mathbf{-6}
\end{aligned}$$

These earn (1 mark). The other loop is the $0.5$. Both loops go through $x_2$, so they touch (1 mark).

**Revise:** [[control-theory/16-signal-flow-graphs-1|Signal Flow Graphs 1]].

</details>

### (c) Find the wrong sign
<!-- q: open id="1971a992" marks="3" -->

Two boats, $M_1$ and $M_2$, are joined by a rope that acts like a spring $K$. A student writes $M_1\ddot{x}_1 + K(x_1 - x_2) = F$ and $M_2\ddot{x}_2 + K(x_1 - x_2) = 0$. Which term is wrong? How do you see it without any calculation? (3 marks)

<details><summary>Solution</summary>

In the second equation it must be $K(x_2 - x_1)$: this node's place minus the other's (1 mark). An element between two nodes must show up in both equations as a mirror image, because it pulls the two boats in opposite directions (1 mark). With the student's sign, a stretched rope would push the second boat away from the first one (1 mark).

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

## Question 6

The flap of a letter box has a mass of 2 kg, a damper of 10 N·s/m and a spring of 8 N/m, so $2\ddot{x} + 10\dot{x} + 8x = F$, with $x$ in metres.

### (a) Let go
<!-- q: open id="11905a1d" marks="6" -->

The flap is held open at 0.6 m and let go, with no speed and no push. Find its free response. (6 marks)

<details><summary>Solution</summary>

**What we know:** $m = 2$, $b = 10$, $k = 8$, $F = 0$, $x(0) = 0.6$ m, $\dot{x}(0) = 0$. **What we want:** $r = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
2r^2 + 10r + 8 &= 0 &&\text{divide both sides by 2} \\
r^2 + 5r + 4 &= 0 &&\text{factorise} \\
(r + 1)(r + 4) &= 0
\end{aligned}$$

So $r = \mathbf{-1}$ or $\mathbf{-4}$ (2 marks), and $x = C_1e^{-t} + C_2e^{-4t}$. The start gives $C_1 + C_2 = 0.6$ and $-C_1 - 4C_2 = 0$ (1 mark).

$$\begin{aligned}
C_1 + C_2 &= 0.6 &&\text{add } -C_1 - 4C_2 = 0 \text{ to it} \\
-3C_2 &= 0.6 &&\text{divide both sides by } -3 \\
C_2 &= \mathbf{-0.2}
\end{aligned}$$

$$\begin{aligned}
C_1 + C_2 &= 0.6 &&\text{put } C_2 = -0.2 \text{ in} \\
C_1 - 0.2 &= 0.6 &&\text{add 0.2 to both sides} \\
C_1 &= \mathbf{0.8}
\end{aligned}$$

This earns (2 marks). So $\mathbf{x_\text{free} = 0.8e^{-t} - 0.2e^{-4t}}$ metres (1 mark).

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

### (b) Push it from rest
<!-- q: open id="47694f6e" marks="5" -->

Now the flap is closed and at rest. The wind begins to push with a steady 2.4 N. Find its forced response. (5 marks)

<details><summary>Solution</summary>

**What we know:** $F = 2.4$ N, $k = 8$ N/m, the roots $-1$ and $-4$, $x(0) = 0$, $\dot{x}(0) = 0$. **What we want:** $x_p = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
x_p &= \dfrac{F}{k} &&\text{put the values in} \\
x_p &= \dfrac{2.4}{8} &&\text{divide} \\
x_p &= \mathbf{0.3 \text{ m}}
\end{aligned}$$

This earns (1 mark). The start gives $C_1 + C_2 + 0.3 = 0$ and $-C_1 - 4C_2 = 0$ (1 mark).

$$\begin{aligned}
C_1 + C_2 &= -0.3 &&\text{add } -C_1 - 4C_2 = 0 \text{ to it} \\
-3C_2 &= -0.3 &&\text{divide both sides by } -3 \\
C_2 &= \mathbf{0.1}
\end{aligned}$$

$$\begin{aligned}
C_1 + C_2 &= -0.3 &&\text{put } C_2 = 0.1 \text{ in} \\
C_1 + 0.1 &= -0.3 &&\text{take 0.1 from both sides} \\
C_1 &= \mathbf{-0.4}
\end{aligned}$$

This earns (2 marks). So $\mathbf{x_\text{forced} = 0.3 - 0.4e^{-t} + 0.1e^{-4t}}$ metres (1 mark).

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

### (c) Both together
<!-- q: open id="36bfa9bd" marks="4" -->

A flap obeys the same equation. Its free response is $0.8e^{-t} - 0.2e^{-4t}$, and its forced response to the wind is $0.3 - 0.4e^{-t} + 0.1e^{-4t}$, in metres. It is let go at 0.6 m while the wind blows. Find the total response, and check it at $t = 0$ and after a long time. (4 marks)

<details><summary>Solution</summary>

**What we know:** both responses. **What we want:** $x_\text{total} = ?$

$$\begin{aligned}
x_\text{total} &= x_\text{free} + x_\text{forced} &&\text{put both in} \\
x_\text{total} &= 0.8e^{-t} - 0.2e^{-4t} + 0.3 - 0.4e^{-t} + 0.1e^{-4t} &&\text{collect the } e^{-t} \text{ terms} \\
x_\text{total} &= 0.4e^{-t} - 0.2e^{-4t} + 0.3 + 0.1e^{-4t} &&\text{collect the } e^{-4t} \text{ terms} \\
x_\text{total} &= \mathbf{0.3 + 0.4e^{-t} - 0.1e^{-4t}}
\end{aligned}$$

This earns (2 marks). At $t = 0$ it is $0.3 + 0.4 - 0.1$, which is **0.6 m**, the real start (1 mark). After a long time both exponentials are gone, and **0.3 m** is left. There the spring pushes back with 2.4 N, as hard as the wind (1 mark).

![Three curves. The free one falls from 0.6 to 0, the forced one climbs from 0 to 0.3, and the total falls from 0.6 to 0.3.](../../control-theory/images/c555-m1-flap.svg)

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 555, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Each of its six questions covers one topic on the course page. The places, the machines and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas555_mocks.py`.
