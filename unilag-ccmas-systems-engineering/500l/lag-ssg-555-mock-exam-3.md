---
id: 127bed25-1799-4029-9c11-b12eccd37c3f
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 555 Mock Exam 3

This paper covers a door pulled through a damper, two water tanks, a model found from a graph, a drone that holds its height, a stand that is shaken, and springs in one line. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Pull through the damper
<!-- q: sketch id="394a3ef8" marks="7" -->

A sliding door $M$ is tied to the wall by a spring $K$. You don't pull the door itself. You pull a handle with a force $F$, and a damper $f$ joins the handle to the door. The handle has no mass worth counting. Its place is $x_1$, and the door's place is $x_2$. Draw the mechanical network, and write one equation for each node. (7 marks)

<details><summary>Solution</summary>

![A mechanical network with the nodes x1 and x2 above the wall. Only F stands between x1 and the wall. The damper f lies between x1 and x2, and M and K stand between x2 and the wall.](../../control-theory/images/c555-m3-door.svg)

**What to check in your drawing:**

- There are two nodes, although there is only one mass: the handle moves on its own, so it needs its own node (1 mark).
- $f$ lies between the two nodes, and $F$ goes into $x_1$ (1 mark).
- $M$ and $K$ go from $x_2$ to the reference (1 mark).

At the handle there is no mass, so no $\ddot{x}_1$ appears:

$$f(\dot{x}_1 - \dot{x}_2) = F$$

$$M\ddot{x}_2 + Kx_2 + f(\dot{x}_2 - \dot{x}_1) = 0$$

The first equation earns (2 marks), and the second one (2 marks).

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (b) How fast does the handle run away?
<!-- q: open id="b7cac74f" marks="4" -->

A handle pulls a door through a damper: $f(\dot{x}_1 - \dot{x}_2) = F$ and $M\ddot{x}_2 + Kx_2 + f(\dot{x}_2 - \dot{x}_1) = 0$. You pull with a constant 12 N. The damper has $f = 4$ N·s/m and the spring $K = 60$ N/m. After a while the door stands still. Where does it stand? How fast is the handle still moving? (4 marks)

<details><summary>Solution</summary>

**What we know:** $F = 12$ N, $f = 4$ N·s/m, $K = 60$ N/m, and at the end $\dot{x}_2 = 0$ and $\ddot{x}_2 = 0$. **What we want:** $x_2 = ?$, $\dot{x}_1 = ?$

Add the two equations. The damper parts cancel, and with $\ddot{x}_2 = 0$ this is left:

$$\begin{aligned}
Kx_2 &= F &&\text{put the values in} \\
60x_2 &= 12 &&\text{divide both sides by 60} \\
x_2 &= \mathbf{0.2 \text{ m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
f(\dot{x}_1 - \dot{x}_2) &= F &&\text{put the values in} \\
4(\dot{x}_1 - 0) &= 12 &&\text{divide both sides by 4} \\
\dot{x}_1 &= \mathbf{3 \text{ m/s}}
\end{aligned}$$

This earns (2 marks). So the door stays, while your hand walks away with the handle. A damper only pulls while it is moving.

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (c) From the graph to the equations
<!-- q: open id="211eb5e5" marks="4" -->

![A signal flow graph with the nodes R, a, b, c and C. Branches go from R to a with 2, from a to b with 3, from b to c with minus 4, and from c to C with 1. A branch of minus 1 goes back from b to a, a branch of 0.5 goes back from c to b, and a branch of 1 goes from a over the top to C.](../../control-theory/images/c555-m3-graph.svg)

Write the four equations that this graph stands for. (4 marks)

<details><summary>Solution</summary>

Each node is the sum of its **incoming** branches, each times the node that it comes from:

1. $a = 2R - b$ (1 mark)
2. $b = 3a + 0.5c$ (1 mark)
3. $c = -4b$ (1 mark)
4. $C = c + a$ (1 mark)

The arrows that leave a node don't belong in its equation.

**Revise:** [[control-theory/16-signal-flow-graphs-1|Signal Flow Graphs 1]].

</details>

## Question 2

### (a) What can jump?
<!-- q: open id="a009ff7a" marks="5" -->

Something changes suddenly in each machine. Say whether the variable can jump at that moment or not: (i) the speed of a loaded bus when the driver brakes, (ii) the current in a plain resistor when it is switched on, (iii) the temperature of a pot of soup when the gas is lit, (iv) the voltage of a capacitor when a switch closes. Then say what this has to do with state variables. (5 marks)

<details><summary>Solution</summary>

1. It can't jump: the heavy bus stores energy in its speed (1 mark).
2. It can jump: a resistor stores nothing (1 mark).
3. It can't jump: the soup stores heat (1 mark).
4. It can't jump: the capacitor stores energy in its voltage (1 mark).

The ones that can't jump make good state variables. They hold what the system remembers from the past (1 mark).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (b) Two tanks, a tenth of a minute later
<!-- q: open id="56c28b76" marks="6" -->

Tank 1 runs into tank 2. Their levels, in metres, obey $\dot{x}_1 = -0.5x_1 + u$ and $\dot{x}_2 = 0.5x_1 - 0.25x_2$, with time in minutes. Now $x_1 = 4$, $x_2 = 1$ and $u = 1$. How fast is each level changing? Where are the levels about 0.1 minutes later? (6 marks)

<details><summary>Solution</summary>

**What we know:** $x_1 = 4$, $x_2 = 1$, $u = 1$, and a step of 0.1 minutes. **What we want:** $\dot{x}_1 = ?$, $\dot{x}_2 = ?$, and the new levels $= ?$

$$\begin{aligned}
\dot{x}_1 &= -0.5x_1 + u &&\text{put the values in} \\
\dot{x}_1 &= -0.5 \times 4 + 1 &&\text{multiply} \\
\dot{x}_1 &= -2 + 1 &&\text{add} \\
\dot{x}_1 &= \mathbf{-1 \text{ m/min}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\dot{x}_2 &= 0.5x_1 - 0.25x_2 &&\text{put the values in} \\
\dot{x}_2 &= 0.5 \times 4 - 0.25 \times 1 &&\text{multiply the first pair} \\
\dot{x}_2 &= 2 - 0.25 \times 1 &&\text{multiply the second pair} \\
\dot{x}_2 &= 2 - 0.25 &&\text{subtract} \\
\dot{x}_2 &= \mathbf{1.75 \text{ m/min}}
\end{aligned}$$

This earns (2 marks). For a short time, new level = old level + speed × time:

$$\begin{aligned}
x_1^\text{new} &= x_1 + \dot{x}_1 \times 0.1 &&\text{put the values in} \\
x_1^\text{new} &= 4 + (-1) \times 0.1 &&\text{multiply} \\
x_1^\text{new} &= 4 - 0.1 &&\text{subtract} \\
x_1^\text{new} &= \mathbf{3.9 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
x_2^\text{new} &= x_2 + \dot{x}_2 \times 0.1 &&\text{put the values in} \\
x_2^\text{new} &= 1 + 1.75 \times 0.1 &&\text{multiply} \\
x_2^\text{new} &= 1 + 0.175 &&\text{add} \\
x_2^\text{new} &= \mathbf{1.175 \text{ m}}
\end{aligned}$$

This earns (2 marks). It is only "about", because the speeds themselves change during that time (1 mark).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (c) Three stores, but not three states
<!-- q: open id="513bbab1" marks="4" -->

A circuit has a coil and two capacitors. The two capacitors are joined directly, side by side. A student says: "Three stores, so order 3." What is the real order, and why? Which state variables would you choose? (4 marks)

<details><summary>Solution</summary>

The order is **2** (1 mark). The order counts only the **independent** stores (1 mark). Side by side, the two capacitors always have the same voltage. Know one, and you know the other, so together they count once (1 mark). Choose the current in the coil and that one voltage (1 mark).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

## Question 3

### (a) Find the model from what it did
<!-- q: open id="f354953e" marks="6" -->

A pump at rest gets a unit step, $u = 1$. Its flow is then $y(t) = 2 - 2e^{-3t}$. Find $Y(s)$ as one fraction. Then find the transfer function. (6 marks)

<details><summary>Solution</summary>

**What we know:** $y = 2 - 2e^{-3t}$, and for the unit step $U = \dfrac1s$. **What we want:** $Y(s) = ?$, $G(s) = ?$

$$\begin{aligned}
Y(s) &= \dfrac2s - \dfrac{2}{s + 3} &&\text{make one denominator} \\
Y(s) &= \dfrac{2(s + 3) - 2s}{s(s + 3)} &&\text{open the bracket} \\
Y(s) &= \dfrac{2s + 6 - 2s}{s(s + 3)} &&\text{collect like terms} \\
Y(s) &= \mathbf{\dfrac{6}{s(s + 3)}}
\end{aligned}$$

This earns (4 marks): 2 for the two transforms, and 2 for the fraction.

$$\begin{aligned}
G(s) &= \dfrac{Y(s)}{U(s)} &&\text{divide by } \dfrac1s \text{, which means: multiply by } s \\
G(s) &= \dfrac{6}{s(s + 3)} \times s &&\text{cancel } s \\
G(s) &= \mathbf{\dfrac{6}{s + 3}}
\end{aligned}$$

This earns (2 marks). Check: $G(0) = 2$, and the flow does settle at 2.

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

### (b) What may we leave out?
<!-- q: open id="28f71a7b" marks="4" -->

You need a model of a lift, to choose its motor. Say whether you would keep or leave out: (i) the mass of the people, (ii) the colour of the buttons. Then explain why a model that leaves things out can be better than one that has everything, and how you find out whether you left out too much. (4 marks)

<details><summary>Solution</summary>

Keep the mass of the people: the motor must lift it (1 mark). Leave out the colour: it changes nothing in the movement (1 mark). A small model is easier to solve and to understand, and it needs fewer measurements (1 mark). Test it: compare what it predicts with a real lift. If the difference is too big for your purpose, something important is missing (1 mark).

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

### (c) The shower that answers late
<!-- q: open id="a5354a36" marks="5" -->

You turn a shower tap. The water at the tap changes with $\dfrac{3}{10s + 1}$, but it needs 4 seconds through the pipe before it reaches you. Write the whole transfer function. The tap is turned by 2 at $t = 0$. When do you feel the first change, and where does it settle? Does the delay change where it settles? (5 marks)

<details><summary>Solution</summary>

**What we know:** $G = \dfrac{3}{10s + 1}$, the delay $T = 4$ s, and the input 2. **What we want:** the whole $G(s) = ?$, and the last value $= ?$

A delay is a factor $e^{-sT}$, so $G(s) = \mathbf{\dfrac{3e^{-4s}}{10s + 1}}$ (2 marks). You feel the first change after **4 seconds** (1 mark).

$$\begin{aligned}
G(s) &= \dfrac{3e^{-4s}}{10s + 1} &&\text{put } s = 0 \text{ in, where } e^0 = 1 \\
G(0) &= \dfrac{3}{1} &&\text{divide} \\
G(0) &= 3
\end{aligned}$$

$$\begin{aligned}
\text{last value} &= G(0) \times \text{input} &&\text{put the values in} \\
\text{last value} &= 3 \times 2 &&\text{multiply} \\
\text{last value} &= \mathbf{6}
\end{aligned}$$

This earns (1 mark). The delay changes nothing there, because at $s = 0$ its factor is 1. It only makes everything late (1 mark).

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

## Question 4

### (a) Sixty readings a minute
<!-- q: open id="f29c8ca9" marks="5" -->

A sensor sends one of 64 levels once a second. How many bits does one reading need, if all levels are equally likely? How many bits is that in one minute? In truth the level hardly changes, and its entropy is only 1.5 bits a reading. How many bits a minute would the best possible code need? (5 marks)

<details><summary>Solution</summary>

**What we know:** 64 levels, 60 readings a minute, $H = 1.5$ bits. **What we want:** bits for one reading $= ?$, and bits a minute $= ?$ for both codes

$$\begin{aligned}
H &= \log_2 n &&\text{put the value in} \\
H &= \log_2 64 &&\text{use } 64 = 2^6 \\
H &= \mathbf{6 \text{ bits}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{rate} &= H \times \text{readings} &&\text{put the values in} \\
\text{rate} &= 6 \times 60 &&\text{multiply} \\
\text{rate} &= \mathbf{360 \text{ bits}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{rate} &= H \times \text{readings} &&\text{put the real entropy in} \\
\text{rate} &= 1.5 \times 60 &&\text{multiply} \\
\text{rate} &= \mathbf{90 \text{ bits}}
\end{aligned}$$

This earns (1 mark). The entropy is the smallest average that any code can reach. What you can guess, you don't have to send (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) Draw the drone's loop
<!-- q: sketch id="db6fcd26" marks="6" -->

A drone holds its height at 20 m. A barometer measures the height, a small computer decides, and the rotors push. Wind also moves the drone. Draw the block diagram of this closed loop, and write on it what each signal is. (6 marks)

<details><summary>Solution</summary>

![A closed loop. The wanted height of 20 metres goes to a summing point, the error goes to the computer, the command goes to the rotors, their thrust and the wind act on the drone, and its height comes out. The barometer measures the height and sends it back to the summing point with a minus.](../../control-theory/images/c555-m3-drone.svg)

**What to check in your drawing:**

- The reference, 20 m, goes into a summing point (1 mark).
- The error goes from there into the computer, the controller (1 mark).
- The command goes to the rotors, the actuator (1 mark).
- The thrust goes to the drone, the plant, and the height comes out of it (1 mark).
- The barometer, the sensor, sends the measured height back, with a minus (1 mark).
- The wind comes in from outside at the drone, as a disturbance (1 mark).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

### (c) Is there a loop?
<!-- q: open id="e7ed2769" marks="4" -->

Say open loop or closed loop, with a short reason: (i) an iron that switches itself off when it is hot enough, (ii) a street lamp on a clock, 7 pm to 6 am, (iii) a cyclist who follows a white line, (iv) a microwave oven set to two minutes. (4 marks)

<details><summary>Solution</summary>

1. Closed: it measures its own heat and acts on it (1 mark).
2. Open: the clock doesn't look whether it is dark (1 mark).
3. Closed: the eyes see the distance from the line, and the hands correct it (1 mark).
4. Open: after two minutes it stops, whether the food is hot or not (1 mark).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

## Question 5

### (a) Shaken from rest
<!-- q: open id="7d74d567" marks="8" -->

An instrument on a shaking table obeys $\ddot{x} + 2\dot{x} + x = 4\cos t$, with $x$ in millimetres. It starts from rest at $x = 0$. Find $x(t)$. (8 marks)

<details><summary>Solution</summary>

**What we know:** the equation, $x(0) = 0$, $\dot{x}(0) = 0$. **What we want:** $r = ?$, $A = ?$, $B = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
r^2 + 2r + 1 &= 0 &&\text{factorise} \\
(r + 1)^2 &= 0
\end{aligned}$$

So $r = \mathbf{-1}$ twice, and $x_h = (C_1 + C_2t)e^{-t}$ (2 marks).

Guess $x_p = A\cos t + B\sin t$ (1 mark). The cosines give $-A + 2B + A = 4$:

$$\begin{aligned}
2B &= 4 &&\text{divide both sides by 2} \\
B &= \mathbf{2}
\end{aligned}$$

The sines give $-B - 2A + B = 0$:

$$\begin{aligned}
-2A &= 0 &&\text{divide both sides by } -2 \\
A &= \mathbf{0}
\end{aligned}$$

So $x_p = 2\sin t$ (2 marks), and $x = (C_1 + C_2t)e^{-t} + 2\sin t$. At $t = 0$ this is $C_1$, so $C_1 = \mathbf{0}$ (1 mark). The speed at $t = 0$:

$$\begin{aligned}
\dot{x}(0) &= C_2 - C_1 + 2 &&\text{put the values in} \\
0 &= C_2 - 0 + 2 &&\text{take 2 from both sides} \\
\mathbf{-2} &= C_2
\end{aligned}$$

This earns (1 mark). So $\mathbf{x = 2\sin t - 2te^{-t}}$ millimetres (1 mark).

![The whole motion and its steady part 2 sin t. They differ in the first seconds and then lie on each other.](../../control-theory/images/c555-m3-shake.svg)

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

### (b) How long must we wait?
<!-- q: open id="cd30ec33" marks="4" -->

A machine starts from rest and moves as $x = 2\sin t - 2te^{-t}$, in millimetres. Which part is the transient, and which is the steady state? How big is the transient at $t = 10$ s? Take $e^{-10} = 0.0000454$. Is this whole motion a free or a forced response? (4 marks)

<details><summary>Solution</summary>

The transient is $-2te^{-t}$, because it dies away, and the steady state is $2\sin t$, because it stays (1 mark).

**What we know:** $t = 10$ s, $e^{-10} = 0.0000454$. **What we want:** the size of the transient $= ?$

$$\begin{aligned}
\text{size} &= 2te^{-t} &&\text{put } t = 10 \text{ in} \\
\text{size} &= 20 \times 0.0000454 &&\text{multiply} \\
\text{size} &= \mathbf{0.00091 \text{ mm}}
\end{aligned}$$

This earns (2 marks). It started from rest at zero, so all of it is a **forced** response, the transient too (1 mark).

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

### (c) Twice the push
<!-- q: open id="f510b93e" marks="3" -->

A linear system starts at $x = 5$ and is pushed by a force. Now the push is made twice as big, but the start stays the same. Does the free response double? Does the forced response double? Does the total response double? (3 marks)

<details><summary>Solution</summary>

1. The free response doesn't change, because it comes only from the start (1 mark).
2. The forced response doubles, because the system is linear and starts from zero for this part (1 mark).
3. The total doesn't double, because only one of its two parts did. For that, the start would have to double too (1 mark).

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

## Question 6

### (a) Two springs in one line
<!-- q: open id="4c2d9e8f" marks="6" -->

A 60 N bucket hangs from a spring of 300 N/m, and this hangs from another spring of 200 N/m, one under the other. Which variable do the two springs share? Find the stretch of each, how far the bucket goes down, and the stiffness of one spring that does the same job. (6 marks)

<details><summary>Solution</summary>

**What we know:** $F = 60$ N, $K_1 = 300$ N/m, $K_2 = 200$ N/m. **What we want:** $x_1 = ?$, $x_2 = ?$, total $x = ?$, $K = ?$

They are in one line, so by continuity the same **force** goes through both (1 mark).

$$\begin{aligned}
F &= K_1x_1 &&\text{put the values in} \\
60 &= 300x_1 &&\text{divide both sides by 300} \\
\mathbf{0.2 \text{ m}} &= x_1
\end{aligned}$$

$$\begin{aligned}
F &= K_2x_2 &&\text{put the values in} \\
60 &= 200x_2 &&\text{divide both sides by 200} \\
\mathbf{0.3 \text{ m}} &= x_2
\end{aligned}$$

This earns (2 marks). By compatibility the stretches add up:

$$\begin{aligned}
x &= x_1 + x_2 &&\text{put the values in} \\
x &= 0.2 + 0.3 &&\text{add} \\
x &= \mathbf{0.5 \text{ m}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
F &= Kx &&\text{put the values in} \\
60 &= 0.5K &&\text{divide both sides by 0.5} \\
\mathbf{120 \text{ N/m}} &= K
\end{aligned}$$

This earns (2 marks). In one line they are softer than the softer one alone.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (b) Two joints in a village
<!-- q: open id="baefc398" marks="5" -->

At joint A, 9 litres a minute come in. There 4 of them go on to joint B, and the rest goes to the school. At joint B, a second well adds 2.5 litres a minute, and everything goes to the market. How much does the school get, and how much the market? How can you check both answers at once with a bigger boundary? (5 marks)

<details><summary>Solution</summary>

**What we know:** into A 9, from A to B 4, the second well 2.5, all in L/min. **What we want:** school $q_s = ?$, market $q_m = ?$

$$\begin{aligned}
9 - 4 - q_s &= 0 &&\text{subtract 4 from 9} \\
5 - q_s &= 0 &&\text{add } q_s \text{ to both sides} \\
\mathbf{5 \text{ L/min}} &= q_s
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
4 + 2.5 - q_m &= 0 &&\text{add 4 and 2.5} \\
6.5 - q_m &= 0 &&\text{add } q_m \text{ to both sides} \\
\mathbf{6.5 \text{ L/min}} &= q_m
\end{aligned}$$

This earns (2 marks). Draw one boundary round both joints. In come 9 and 2.5, which make 11.5, and out go 5 and 6.5, which make 11.5 too (1 mark).

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (c) A small lamp that waits
<!-- q: open id="097b5a71" marks="4" -->

A small lamp (an LED) passes no current at 1 V, no current at 2 V, and 20 mA at 3 V. Test whether it is linear. Do the three postulates still hold for it? (4 marks)

<details><summary>Solution</summary>

If it were linear, the answers to 1 V and to 2 V would add up to the answer to 3 V (1 mark). But 0 and 0 make 0, and we measured 20 mA. So it is **not linear** (1 mark).

The three postulates still hold (1 mark). It has an equation of its own, only not a straight line, and joints and loops don't care about that. What we lose is superposition: we may not find separate answers and add them (1 mark).

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 555, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Each of its six questions covers one topic on the course page. The places, the machines and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas555_mocks.py`.
