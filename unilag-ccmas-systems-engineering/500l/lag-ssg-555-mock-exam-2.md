---
id: d7e605e0-81ef-4b2e-b54c-819207002acf
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 555 Mock Exam 2

This paper covers a solar battery, a capacitor that fills without swinging, a cold room for fish, the wheel of a bus, a gate that reports itself, and a canoe. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A battery, a long wire and two loads
<!-- q: open id="b5477d6e" marks="7" -->

A 24 V solar battery feeds a radio and a lamp through a long wire. The wire has 4 Ω. After it the current splits: the radio (10 Ω) and the lamp (40 Ω) are side by side. Find the voltage across the two loads, the current in each, and the current in the wire. Say which postulate you use at the split and which one round the loop. (7 marks)

<details><summary>Solution</summary>

**What we know:** $E = 24$ V, wire 4 Ω, radio 10 Ω, lamp 40 Ω. Call the voltage across the two loads $v$. **What we want:** $v = ?$, $i_r = ?$, $i_l = ?$, $i = ?$

At the split, the **continuity** postulate (1 mark):

$$\begin{aligned}
i &= i_r + i_l &&\text{put } i = \dfrac{v}{R} \text{ in for each load} \\
i &= \dfrac{v}{10} + \dfrac{v}{40} &&\text{write them as decimals} \\
i &= 0.1v + 0.025v &&\text{add} \\
i &= 0.125v
\end{aligned}$$

This earns (1 mark). Round the loop, the **compatibility** postulate (1 mark):

$$\begin{aligned}
E - 4i - v &= 0 &&\text{put the values in, with } i = 0.125v \\
24 - 4 \times 0.125v - v &= 0 &&\text{multiply} \\
24 - 0.5v - v &= 0 &&\text{collect the } v \text{ terms} \\
24 - 1.5v &= 0 &&\text{add } 1.5v \text{ to both sides} \\
24 &= 1.5v &&\text{divide both sides by 1.5} \\
\mathbf{16 \text{ V}} &= v
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
i_r &= \dfrac{v}{10} &&\text{put } v = 16 \text{ in} \\
i_r &= \mathbf{1.6 \text{ A}}
\end{aligned}$$

$$\begin{aligned}
i_l &= \dfrac{v}{40} &&\text{put } v = 16 \text{ in} \\
i_l &= \mathbf{0.4 \text{ A}}
\end{aligned}$$

This earns (1 mark). Together that is **2 A** in the wire (1 mark). Check the loop: the wire takes 8 V and the loads 16 V, which makes 24 V.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (b) Heat obeys the same rules
<!-- q: open id="70d731c4" marks="5" -->

The wall of a store has two layers in line: blocks with 0.05 °C for each watt, and foam with 0.15 °C for each watt. It is 34 °C outside and 18 °C inside. Heat flow is the through variable. How much heat comes in? How warm is it where the blocks meet the foam, if the blocks are outside? (5 marks)

<details><summary>Solution</summary>

**What we know:** $R_b = 0.05$, $R_f = 0.15$ °C/W, and a difference of $34 - 18$, which is 16 °C. **What we want:** $q = ?$, and the temperature between the layers, $T = ?$

$$\begin{aligned}
16 - R_b q - R_f q &= 0 &&\text{put the values in} \\
16 - 0.05q - 0.15q &= 0 &&\text{collect the } q \text{ terms} \\
16 - 0.2q &= 0 &&\text{add } 0.2q \text{ to both sides} \\
16 &= 0.2q &&\text{divide both sides by 0.2} \\
\mathbf{80 \text{ W}} &= q
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
T &= 34 - R_b q &&\text{put the values in} \\
T &= 34 - 0.05 \times 80 &&\text{multiply} \\
T &= 34 - 4 &&\text{subtract} \\
T &= \mathbf{30 \text{ °C}}
\end{aligned}$$

This earns (2 marks). The foam takes the other 12 °C, because its resistance is three times as big.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (c) One volt has disappeared
<!-- q: open id="e8d53c20" marks="3" -->

An electrician walks once round a loop. The battery gives 24 V, the motor takes 8 V, and the heater takes 15 V. The drawing shows nothing else in the loop. What do the three readings tell you, and which postulate says so? What should the electrician look for? (3 marks)

<details><summary>Solution</summary>

The drops add up to 23 V, so 1 V is missing (1 mark). By the compatibility postulate, the rises and the drops round a loop must add up to zero, so there is a part that the drawing doesn't show (1 mark). Look for a loose or rusty joint, or a thin wire, that takes the last volt (1 mark). It will probably be warm.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

## Question 2

A coil of 1 H, a resistor of 4 Ω and a capacitor with $\dfrac1C = 4$ are in one loop with a source $E$. The charge obeys $\ddot{q} + 4\dot{q} + 4q = E$.

### (a) Switch it on
<!-- q: open id="849d3855" marks="7" -->

The capacitor is empty, and no current flows. At $t = 0$ a source of 2 V is switched on. Find $q(t)$. (7 marks)

<details><summary>Solution</summary>

**What we know:** $E = 2$ V, $q(0) = 0$, $\dot{q}(0) = 0$. **What we want:** $r = ?$, $q_p = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
r^2 + 4r + 4 &= 0 &&\text{factorise} \\
(r + 2)^2 &= 0
\end{aligned}$$

So $r = \mathbf{-2}$ twice, and $q_h = (C_1 + C_2t)e^{-2t}$ (2 marks). In the end only the capacitor holds the source:

$$\begin{aligned}
4q_p &= E &&\text{put the value in} \\
4q_p &= 2 &&\text{divide both sides by 4} \\
q_p &= \mathbf{0.5 \text{ C}}
\end{aligned}$$

This earns (1 mark). So $q = (C_1 + C_2t)e^{-2t} + 0.5$. At $t = 0$ this is $C_1 + 0.5 = 0$, so $C_1 = \mathbf{-0.5}$ (1 mark). The current at $t = 0$:

$$\begin{aligned}
\dot{q}(0) &= C_2 - 2C_1 &&\text{put the values in} \\
0 &= C_2 - 2(-0.5) &&\text{multiply} \\
0 &= C_2 + 1 &&\text{take 1 from both sides} \\
\mathbf{-1} &= C_2
\end{aligned}$$

This earns (2 marks). So $\mathbf{q = 0.5 - (0.5 + t)e^{-2t}}$ coulombs (1 mark).

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

### (b) Three curves, and one surprise
<!-- q: sketch id="8d7d2f62" marks="5" -->

For such a loop, the forced response to 2 V is $0.5 - (0.5 + t)e^{-2t}$. If the capacitor starts with 0.5 C and no current, the free response is $(0.5 + t)e^{-2t}$. Sketch both, and their total, on one graph from 0 to 4 s. What does the total do, and why? (5 marks)

<details><summary>Solution</summary>

![The free response falls from 0.5 to 0 without crossing the axis. The forced response climbs from 0 to 0.5. The total is a flat line at 0.5.](../../control-theory/images/c555-m2-charge.svg)

**What to check in your drawing:**

- The free curve starts at 0.5, starts flat, and falls to 0 without crossing the axis (1 mark).
- The forced curve starts at 0, starts flat, and climbs to 0.5 (1 mark).
- The total is a flat line at 0.5 (1 mark).

Nothing happens at all! The capacitor already holds 0.5 C, which is exactly where the 2 V source wants it (1 mark). So what the free response loses, the forced response gives back at every moment (1 mark).

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

### (c) Take the resistor away
<!-- q: open id="d67b6011" marks="3" -->

Suppose that the resistor were 0 Ω, so that $\ddot{q} + 4q = E$. Find the roots. Would a free response still die away? (3 marks)

<details><summary>Solution</summary>

**What we know:** $\ddot{q} + 4q = 0$ for the free response. **What we want:** $r = ?$

$$\begin{aligned}
r^2 + 4 &= 0 &&\text{take 4 from both sides} \\
r^2 &= -4 &&\text{take the square root of both sides} \\
r &= \mathbf{\pm 2i}
\end{aligned}$$

This earns (2 marks). No. The real part is 0, so nothing dies, and the charge would swing for ever, as $\cos 2t$. Only a resistor eats the energy (1 mark).

**Revise:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]].

</details>

## Question 3

### (a) Where does the cold room end?
<!-- q: open id="5e2498d7" marks="5" -->

You analyse a solar cold room that keeps fish fresh in Epe. Its parts are solar panels, a battery, a compressor and an insulated room. Draw your boundary round these four. For each of the following, say whether it is a component or part of the environment: the battery, the sunshine, the compressor, the hot air outside. Then say what would change if your question were "does the fish business make a profit?" (5 marks)

<details><summary>Solution</summary>

1. The battery: a component (1 mark).
2. The sunshine: environment. It acts on the system, but we don't design it (1 mark).
3. The compressor: a component (1 mark).
4. The hot air outside: environment (1 mark).

**You** choose the boundary to fit the question. For the profit it must be bigger: the fishermen, the buyers, the prices and the loan would all come inside (1 mark).

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (b) Two small equations for one big one
<!-- q: open id="e13e50f2" marks="6" -->

A cutting machine obeys $2\ddot{x} + 6\dot{x} + 20x = F$, in kilograms, metres and newtons. Take the states $x_1 = x$ and $x_2 = \dot{x}$. Write the two state equations, and the matrix $A$. At one moment $x_1 = 0.1$ m, $x_2 = -0.2$ m/s and $F = 4$ N. How fast is the speed changing? (6 marks)

<details><summary>Solution</summary>

**What we know:** the equation, $x_1 = 0.1$, $x_2 = -0.2$, $F = 4$. **What we want:** $\dot{x}_1 = ?$, $\dot{x}_2 = ?$, $A = ?$

The place changes at the speed, so $\dot{x}_1 = x_2$ (1 mark). The second comes from the big equation:

$$\begin{aligned}
2\ddot{x} + 6\dot{x} + 20x &= F &&\text{put the states in} \\
2\dot{x}_2 + 6x_2 + 20x_1 &= F &&\text{take } 6x_2 + 20x_1 \text{ from both sides} \\
2\dot{x}_2 &= F - 6x_2 - 20x_1 &&\text{divide both sides by 2} \\
\dot{x}_2 &= \mathbf{0.5F - 3x_2 - 10x_1}
\end{aligned}$$

This earns (2 marks). So $A = \begin{bmatrix} 0 & 1 \\ -10 & -3 \end{bmatrix}$ (1 mark).

$$\begin{aligned}
\dot{x}_2 &= 0.5F - 3x_2 - 10x_1 &&\text{put the values in} \\
\dot{x}_2 &= 0.5 \times 4 - 3 \times (-0.2) - 10 \times 0.1 &&\text{multiply the first pair} \\
\dot{x}_2 &= 2 - 3 \times (-0.2) - 10 \times 0.1 &&\text{multiply the second pair} \\
\dot{x}_2 &= 2 + 0.6 - 10 \times 0.1 &&\text{multiply the last pair} \\
\dot{x}_2 &= 2 + 0.6 - 1 &&\text{add 2 and 0.6} \\
\dot{x}_2 &= 2.6 - 1 &&\text{subtract} \\
\dot{x}_2 &= \mathbf{1.6 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (c) The money that is already gone
<!-- q: open id="0486ca86" marks="4" -->

A water project will cost ₦40 million over its whole life. When the design is finished, 15% of this has been spent, but about 80% is already fixed by the decisions that were made. How many million naira are spent, and how many are fixed? What does this tell the manager about when to ask hard questions? (4 marks)

<details><summary>Solution</summary>

**What we know:** life cost $= 40$ million, spent 0.15, fixed 0.80. **What we want:** spent $= ?$, fixed $= ?$

$$\begin{aligned}
\text{spent} &= \text{share} \times \text{life cost} &&\text{put the values in} \\
\text{spent} &= 0.15 \times 40 &&\text{multiply} \\
\text{spent} &= \mathbf{6 \text{ million}}
\end{aligned}$$

$$\begin{aligned}
\text{fixed} &= \text{share} \times \text{life cost} &&\text{put the values in} \\
\text{fixed} &= 0.80 \times 40 &&\text{multiply} \\
\text{fixed} &= \mathbf{32 \text{ million}}
\end{aligned}$$

This earns (2 marks). Ask the hard questions **before** the design is finished (1 mark). It looks cheap to wait, because only 6 million are spent. But only 8 million can still be saved afterwards, and changing a finished design costs far more (1 mark).

**Revise:** [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]].

</details>

## Question 4

### (a) One wheel of a bus
<!-- q: sketch id="3d3a9002" marks="7" -->

Look at one corner of a bus. The body $M_1$ sits on a spring $K_1$ and a damper $f$, and these stand on the wheel $M_2$. The wheel stands on its tyre, which is a spring $K_2$, and the tyre stands on the road. A force $F$ presses the body down. Both $x_1$ (body) and $x_2$ (wheel) are measured downward from rest. Draw the mechanical network, and write one equation for each node. (7 marks)

<details><summary>Solution</summary>

![A mechanical network with the nodes x1 and x2 above the road. F and M1 stand between x1 and the road, K1 and f lie side by side between x1 and x2, and M2 and K2 stand between x2 and the road.](../../control-theory/images/c555-m2-bus.svg)

**What to check in your drawing:**

- There are two nodes, $x_1$ and $x_2$, and one reference line, the road (1 mark).
- Both masses go from their node to the reference (1 mark).
- $K_1$ and $f$ lie side by side between the nodes, $K_2$ goes from $x_2$ to the reference, and $F$ goes into $x_1$ (1 mark).

$$M_1\ddot{x}_1 + f(\dot{x}_1 - \dot{x}_2) + K_1(x_1 - x_2) = F$$

$$M_2\ddot{x}_2 + f(\dot{x}_2 - \dot{x}_1) + K_1(x_2 - x_1) + K_2x_2 = 0$$

The first equation earns (2 marks), and the second one (2 marks).

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (b) A heavy passenger sits down
<!-- q: open id="7199ea78" marks="5" -->

For the same kind of corner, a constant $F = 300$ N presses until everything is at rest. Then the equations are $K_1(x_1 - x_2) = F$ and $K_1(x_2 - x_1) + K_2x_2 = 0$. With $K_1 = 1500$ N/m and $K_2 = 15{,}000$ N/m, how far does the wheel go down, and how far the body? (5 marks)

<details><summary>Solution</summary>

**What we know:** $F = 300$ N, $K_1 = 1500$ N/m, $K_2 = 15{,}000$ N/m. **What we want:** $x_2 = ?$, $x_1 = ?$

Add the two equations. The $K_1$ parts are mirror images, so they cancel:

$$\begin{aligned}
K_2x_2 &= F &&\text{put the values in} \\
15{,}000\,x_2 &= 300 &&\text{divide both sides by 15,000} \\
x_2 &= \mathbf{0.02 \text{ m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
K_1(x_1 - x_2) &= F &&\text{put the values in} \\
1500(x_1 - 0.02) &= 300 &&\text{divide both sides by 1500} \\
x_1 - 0.02 &= 0.2 &&\text{add 0.02 to both sides} \\
x_1 &= \mathbf{0.22 \text{ m}}
\end{aligned}$$

This earns (2 marks). The tyre is ten times as stiff, so it gives ten times less. Nearly all of the movement is in the soft spring (1 mark).

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (c) Do the loops shake hands?
<!-- q: open id="1d766543" marks="3" -->

![A signal flow graph with the nodes R, a, b, c, d and C in a row. The branches forward are 1, 3, 2, 4 and 1. A branch of minus 2 goes back from b to a, and a branch of minus 1 goes back from d to c.](../../control-theory/images/c555-m2-graph.svg)

Give the gain of the forward path and of each loop in this graph. Do the two loops touch? (3 marks)

<details><summary>Solution</summary>

**What we know:** the branches in the graph. **What we want:** the path gain $= ?$, and the loop gains $= ?$

$$\begin{aligned}
\text{path} &= g_1 \times g_2 \times g_3 \times g_4 \times g_5 &&\text{put the branches in} \\
\text{path} &= 1 \times 3 \times 2 \times 4 \times 1 &&\text{multiply 1 by 3} \\
\text{path} &= 3 \times 2 \times 4 \times 1 &&\text{multiply 3 by 2} \\
\text{path} &= 6 \times 4 \times 1 &&\text{multiply 6 by 4} \\
\text{path} &= 24 \times 1 &&\text{multiply} \\
\text{path} &= \mathbf{24}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{loop } ab &= g_1 \times g_2 &&\text{put its branches in} \\
\text{loop } ab &= 3 \times (-2) &&\text{multiply} \\
\text{loop } ab &= \mathbf{-6}
\end{aligned}$$

$$\begin{aligned}
\text{loop } cd &= g_1 \times g_2 &&\text{put its branches in} \\
\text{loop } cd &= 4 \times (-1) &&\text{multiply} \\
\text{loop } cd &= \mathbf{-4}
\end{aligned}$$

This earns (1 mark). One uses $a$ and $b$, the other $c$ and $d$. They share no node, so they don't touch (1 mark).

**Revise:** [[control-theory/16-signal-flow-graphs-1|Signal Flow Graphs 1]].

</details>

## Question 5

### (a) A gate that reports itself
<!-- q: open id="9ecf29d2" marks="6" -->

Every minute, a gate in a dam sends one of three messages: "open" with probability $\dfrac12$, "closed" with $\dfrac14$, and "stuck" with $\dfrac14$. How many bits does each message carry? What is the entropy? Would it be bigger or smaller if all three were equally likely? (6 marks)

<details><summary>Solution</summary>

**What we know:** $p = \dfrac12, \dfrac14, \dfrac14$. **What we want:** $I = ?$ for each, and $H = ?$

$$\begin{aligned}
I_\text{open} &= -\log_2 p &&\text{put the value in} \\
I_\text{open} &= -\log_2 0.5 &&\text{take the log, because } 0.5 = 2^{-1} \\
I_\text{open} &= -(-1) &&\text{two minuses make a plus} \\
I_\text{open} &= \mathbf{1 \text{ bit}}
\end{aligned}$$

$$\begin{aligned}
I_\text{closed} &= -\log_2 p &&\text{put the value in} \\
I_\text{closed} &= -\log_2 0.25 &&\text{take the log, because } 0.25 = 2^{-2} \\
I_\text{closed} &= -(-2) &&\text{two minuses make a plus} \\
I_\text{closed} &= \mathbf{2 \text{ bits}}
\end{aligned}$$

"Stuck" has the same probability as "closed", so it also carries 2 bits. This earns (2 marks).

$$\begin{aligned}
H &= p_1I_1 + p_2I_2 + p_3I_3 &&\text{put the values in} \\
H &= 0.5 \times 1 + 0.25 \times 2 + 0.25 \times 2 &&\text{multiply the first pair} \\
H &= 0.5 + 0.25 \times 2 + 0.25 \times 2 &&\text{multiply the second pair} \\
H &= 0.5 + 0.5 + 0.25 \times 2 &&\text{multiply the last pair} \\
H &= 0.5 + 0.5 + 0.5 &&\text{add} \\
H &= \mathbf{1.5 \text{ bits}}
\end{aligned}$$

This earns (3 marks). It would be bigger (1.585 bits), because equal chances are the hardest to guess (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) Two loads on a conveyor
<!-- q: open id="6b1c2f54" marks="5" -->

A machine is linear and time-invariant, and it starts empty. One bag put in at $n = 0$ gives the output 3, 2, 1 at $n = 0, 1, 2$, and then 0. Now one bag goes in at $n = 0$ and **two** bags at $n = 1$. Find the output at $n = 0, 1, 2, 3$. Say where you use "linear" and where "time-invariant". (5 marks)

<details><summary>Solution</summary>

**What we know:** the answer to one bag, 3, 2, 1. **What we want:** $y[0] = ?$, $y[1] = ?$, $y[2] = ?$, $y[3] = ?$

| | $n = 0$ | $n = 1$ | $n = 2$ | $n = 3$ |
| :--- | :---: | :---: | :---: | :---: |
| the first bag | 3 | 2 | 1 | 0 |
| two bags, one step later | 0 | 6 | 4 | 2 |
| the output | **3** | **8** | **5** | **2** |

The first row earns (1 mark), the second (1 mark), and the sums (1 mark). **Linear:** two bags give twice the answer, and the two answers may be added (1 mark). **Time-invariant:** a bag that comes one step later gives the same answer, one step later (1 mark).

**Revise:** [[digital-signal-processing/01-signals-and-systems|Signals and Systems]].

</details>

### (c) A loose thermometer
<!-- q: open id="0c2495aa" marks="4" -->

A heater keeps a chicken house at 32 °C by feedback. One night the thermometer falls off and lies on the cold floor, where it always reads 15 °C. What does the loop do now? What happens to the chicks? Why can't the loop notice this itself? Give one protection. (4 marks)

<details><summary>Solution</summary>

The error stays at 17 °C, so the controller keeps the heater at full power (1 mark). The house gets hotter and hotter, and the chicks may die of heat (1 mark). The loop only knows what its sensor says. It controls the **reading**, not the house (1 mark).

One protection: a second thermometer with its own switch, which cuts the heater off above 36 °C, or an alarm when the heater runs at full power for too long (1 mark).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

## Question 6

### (a) A canoe on the lagoon
<!-- q: open id="bfe96739" marks="5" -->

A loaded canoe has a mass of 150 kg. The water drags on it with 30 N for each m/s, and a paddler pushes with a force $u$. Write its equation of motion. Then find its transfer function from $u$ to the speed $v$, its pole, and the steady speed for a push of 45 N. (5 marks)

<details><summary>Solution</summary>

**What we know:** $m = 150$ kg, $b = 30$ N·s/m, $u = 45$ N. **What we want:** $G(s) = ?$, the pole $= ?$, $v = ?$

Mass times acceleration is the push minus the drag: $150\dot{v} = u - 30v$, so $150\dot{v} + 30v = u$ (1 mark).

$$\begin{aligned}
150\dot{v} + 30v &= u &&\text{take the Laplace transform, from rest} \\
150sV + 30V &= U &&\text{take } V \text{ out} \\
(150s + 30)V &= U &&\text{divide both sides by } (150s + 30)\,U \\
\dfrac{V}{U} &= \mathbf{\dfrac{1}{150s + 30}}
\end{aligned}$$

This earns (2 marks). The pole:

$$\begin{aligned}
150s + 30 &= 0 &&\text{take 30 from both sides} \\
150s &= -30 &&\text{divide both sides by 150} \\
s &= \mathbf{-0.2}
\end{aligned}$$

This earns (1 mark). At a steady speed $\dot{v} = 0$:

$$\begin{aligned}
30v &= u &&\text{put the value in} \\
30v &= 45 &&\text{divide both sides by 30} \\
v &= \mathbf{1.5 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

### (b) Crosses and a circle
<!-- q: sketch id="9009ebef" marks="5" -->

A plant is $G(s) = \dfrac{6(s + 2)}{(s + 1)(s + 4)}$. Mark its poles with crosses and its zero with a circle on an s-plane. Then find its DC gain. (5 marks)

<details><summary>Solution</summary>

![An s-plane with a cross at minus 1, a circle at minus 2 and a cross at minus 4, all on the real axis in the left half.](../../control-theory/images/c555-m2-splane.svg)

**What to check in your drawing:**

- Crosses at $-1$ and at $-4$ (2 marks).
- A circle at $-2$, and everything on the real axis, on the left side (1 mark).

**What we know:** $G(s)$. **What we want:** $G(0) = ?$

$$\begin{aligned}
G(s) &= \dfrac{6(s + 2)}{(s + 1)(s + 4)} &&\text{put } s = 0 \text{ in} \\
G(0) &= \dfrac{6 \times 2}{1 \times 4} &&\text{multiply on top} \\
G(0) &= \dfrac{12}{1 \times 4} &&\text{multiply below} \\
G(0) &= \dfrac{12}{4} &&\text{divide} \\
G(0) &= \mathbf{3}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

### (c) One system in four sets of clothes
<!-- q: open id="8af57956" marks="5" -->

A system obeys $\ddot{y} + 7\dot{y} + 10y = 20u$. Write (i) its transfer function, (ii) its poles, (iii) its steady output for $u = 1$, and (iv) its two state equations, with $x_1 = y$ and $x_2 = \dot{y}$. (5 marks)

<details><summary>Solution</summary>

**What we know:** the equation. **What we want:** $G(s) = ?$, $s = ?$, $y = ?$, $\dot{x}_1 = ?$, $\dot{x}_2 = ?$

1. From rest, each dot becomes an $s$: $G(s) = \mathbf{\dfrac{20}{s^2 + 7s + 10}}$ (1 mark).
2. The poles:

$$\begin{aligned}
s^2 + 7s + 10 &= 0 &&\text{factorise} \\
(s + 2)(s + 5) &= 0
\end{aligned}$$

So $s = \mathbf{-2}$ and $\mathbf{-5}$ (1 mark).

3. At rest both derivatives are 0:

$$\begin{aligned}
10y &= 20u &&\text{put } u = 1 \text{ in} \\
10y &= 20 &&\text{divide both sides by 10} \\
y &= \mathbf{2}
\end{aligned}$$

This earns (1 mark).

4. $\dot{x}_1 = x_2$ (1 mark), and $\dot{x}_2 = -10x_1 - 7x_2 + 20u$ (1 mark).

They are four descriptions of the same system. Choose the one that makes your question easy.

**Revise:** [[control-theory/03-modelling-1|Modelling 1]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 555, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Each of its six questions covers one topic on the course page. The places, the machines and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas555_mocks.py`.
