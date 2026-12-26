---
id: 3e406b8e-db9e-40a1-bc46-d584dee625a5
kind: exam
minutes: 120
choose: 4
---

# SSG 533 Mock Exam 2

This paper covers a bar that goes down, a water tank in the wind, a shop sign on a beam, a boy on a barrier, and a house with three floors. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take right and up as plus, unless the question says something else. A bar force is plus when the bar is stretched. MPa is the same as N/mm². Use $\pi = 3.142$.

## Question 1

### (a) A bar that goes down
<!-- q: open id="57adc84b" marks="7" -->

An aluminium bar ($E = 70{,}000$ MPa, $A = 400$ mm²) goes from node 1 at (0, 1200) to node 2 at (1600, 0), in millimetres. Find its length, its stiffness, and the numbers $kc^2$, $kcs$ and $ks^2$. Then write its $4 \times 4$ stiffness matrix. (7 marks)

<details><summary>Solution</summary>

**What we know:** $E = 70{,}000$ MPa, $A = 400$ mm², across $= 1600$ mm, up $= -1200$ mm. **What we want:** $L = ?$, $k = ?$, $kc^2 = ?$, $kcs = ?$, $ks^2 = ?$, $K_e = ?$

$$\begin{aligned}
L &= \sqrt{\text{across}^2 + \text{up}^2} &&\text{put the values in} \\
L &= \sqrt{1600^2 + (-1200)^2} &&\text{square $1600$} \\
L &= \sqrt{2{,}560{,}000 + (-1200)^2} &&\text{square $-1200$} \\
L &= \sqrt{2{,}560{,}000 + 1{,}440{,}000} &&\text{add} \\
L &= \sqrt{4{,}000{,}000} &&\text{take the square root} \\
L &= \mathbf{2000 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
k &= \dfrac{EA}{L} &&\text{put the values in} \\
k &= \dfrac{70{,}000 \times 400}{2000} &&\text{multiply on top} \\
k &= \dfrac{28{,}000{,}000}{2000} &&\text{divide} \\
k &= \mathbf{14{,}000 \text{ N/mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
c &= \dfrac{\text{across}}{L} &&\text{put the values in} \\
c &= \dfrac{1600}{2000} &&\text{divide} \\
c &= 0.8
\end{aligned}$$

$$\begin{aligned}
s &= \dfrac{\text{up}}{L} &&\text{put the values in} \\
s &= \dfrac{-1200}{2000} &&\text{divide} \\
s &= -0.6
\end{aligned}$$

This earns (1 mark). Keep that minus!

$$\begin{aligned}
kc^2 &= k \times c \times c &&\text{put the values in} \\
kc^2 &= 14{,}000 \times 0.8 \times 0.8 &&\text{multiply the first two} \\
kc^2 &= 11{,}200 \times 0.8 &&\text{multiply} \\
kc^2 &= \mathbf{8960}
\end{aligned}$$

$$\begin{aligned}
kcs &= k \times c \times s &&\text{put the values in} \\
kcs &= 14{,}000 \times 0.8 \times (-0.6) &&\text{multiply the first two} \\
kcs &= 11{,}200 \times (-0.6) &&\text{multiply} \\
kcs &= \mathbf{-6720}
\end{aligned}$$

$$\begin{aligned}
ks^2 &= k \times s \times s &&\text{put the values in} \\
ks^2 &= 14{,}000 \times (-0.6) \times (-0.6) &&\text{multiply the first two} \\
ks^2 &= -8400 \times (-0.6) &&\text{multiply} \\
ks^2 &= \mathbf{5040}
\end{aligned}$$

This earns (2 marks). Put them in the four blocks, in N/mm. The order is $u_1, v_1, u_2, v_2$:

$$K_e = \begin{bmatrix} 8960 & -6720 & -8960 & 6720 \\ -6720 & 5040 & 6720 & -5040 \\ -8960 & 6720 & 8960 & -6720 \\ 6720 & -5040 & -6720 & 5040 \end{bmatrix}$$

This earns (2 marks). Check: $8960 + 5040 = 14{,}000 = k$ ✓

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]].

</details>

### (b) From movements to stress
<!-- q: open id="108ad083" marks="5" -->

A bar has $k = 14{,}000$ N/mm, $c = 0.8$, $s = -0.6$ and $A = 400$ mm². A program says that node 1 moves 0.2 mm right and 0.1 mm down, and that node 2 moves 0.7 mm right and 0.6 mm down. Find the force and the stress in the bar. Is it stretched or squashed? (5 marks)

<details><summary>Solution</summary>

**What we know:** $k = 14{,}000$ N/mm, $c = 0.8$, $s = -0.6$, $A = 400$ mm², $u_1 = 0.2$, $v_1 = -0.1$, $u_2 = 0.7$, $v_2 = -0.6$ mm. **What we want:** $N = ?$, $\sigma = ?$

$$\begin{aligned}
N &= k[c(u_2 - u_1) + s(v_2 - v_1)] &&\text{put the values in} \\
N &= 14{,}000[0.8(0.7 - 0.2) - 0.6(-0.6 - (-0.1))] &&\text{subtract in the first round bracket} \\
N &= 14{,}000[0.8(0.5) - 0.6(-0.6 - (-0.1))] &&\text{subtract in the second round bracket} \\
N &= 14{,}000[0.8(0.5) - 0.6(-0.5)] &&\text{multiply the first pair} \\
N &= 14{,}000[0.4 - 0.6(-0.5)] &&\text{multiply the second pair} \\
N &= 14{,}000[0.4 + 0.3] &&\text{add in the bracket} \\
N &= 14{,}000[0.7] &&\text{multiply} \\
N &= \mathbf{9800 \text{ N}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\sigma &= \dfrac NA &&\text{put the values in} \\
\sigma &= \dfrac{9800}{400} &&\text{divide} \\
\sigma &= \mathbf{24.5 \text{ MPa}}
\end{aligned}$$

This earns (1 mark). It is plus, so the bar is stretched (1 mark).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]].

</details>

### (c) What the element leaves out
<!-- q: open id="08a16805" marks="3" -->

Name three things that a truss element can't show you about a real bar. Give a place where each one matters. (3 marks)

<details><summary>Solution</summary>

1. Bending: a man stands in the middle of a bar (1 mark).
2. Buckling: a long, thin, squashed bar bows sideways (1 mark).
3. Large movements: a fishing rod turns so far that its old angle is no longer true (1 mark).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]].

</details>

## Question 2

Two equal steel bars ($E = 200{,}000$ MPa, $A = 300$ mm²) carry a water tank at node 3. Node 1 (0, 0) and node 2 (1800, 0) are pinned to the ground, and node 3 is at (900, 1200), in millimetres. The tank presses down with 25,600 N, and the wind pushes it to the right with 14,400 N.

![Two equal sloping bars, 1800 mm apart at the ground, meet at node 3, which is 1200 mm up. A load of 25,600 N points down, and the wind of 14,400 N points right.](../../finite-element-method/images/s533-m2-stand.svg)

### (a) Assemble the stand
<!-- q: open id="64097c73" marks="6" -->

Find the stiffness of a bar, and assemble the numbers for node 3 in a table. (6 marks)

<details><summary>Solution</summary>

**What we know:** the positions, $E = 200{,}000$ MPa, $A = 300$ mm². **What we want:** $L = ?$, $k = ?$, the totals of $kc^2$, $kcs$ and $ks^2$

Bar 1 goes from node 1 to node 3, 900 across and 1200 up:

$$\begin{aligned}
L &= \sqrt{\text{across}^2 + \text{up}^2} &&\text{put the values in} \\
L &= \sqrt{900^2 + 1200^2} &&\text{square $900$} \\
L &= \sqrt{810{,}000 + 1200^2} &&\text{square $1200$} \\
L &= \sqrt{810{,}000 + 1{,}440{,}000} &&\text{add} \\
L &= \sqrt{2{,}250{,}000} &&\text{take the square root} \\
L &= 1500 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
k &= \dfrac{EA}{L} &&\text{put the values in} \\
k &= \dfrac{200{,}000 \times 300}{1500} &&\text{multiply on top} \\
k &= \dfrac{60{,}000{,}000}{1500} &&\text{divide} \\
k &= \mathbf{40{,}000 \text{ N/mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
c &= \dfrac{\text{across}}{L} &&\text{put the values in} \\
c &= \dfrac{900}{1500} &&\text{divide} \\
c &= 0.6
\end{aligned}$$

$$\begin{aligned}
s &= \dfrac{\text{up}}{L} &&\text{put the values in} \\
s &= \dfrac{1200}{1500} &&\text{divide} \\
s &= 0.8
\end{aligned}$$

Bar 2, from node 2, goes 900 to the left and 1200 up, so it has $c = -0.6$ and $s = 0.8$ (1 mark).

| N/mm | $kc^2$ | $kcs$ | $ks^2$ |
| :-- | --: | --: | --: |
| Bar 1 | 14,400 | 19,200 | 25,600 |
| Bar 2 | 14,400 | −19,200 | 25,600 |
| **Total** | **28,800** | **0** | **51,200** |

This earns (3 marks).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

### (b) Where does the tank go?
<!-- q: open id="41ecdcea" marks="6" -->

For node 3, the totals are $kc^2 = 28{,}800$, $kcs = 0$ and $ks^2 = 51{,}200$ N/mm. The load is 14,400 N to the right and 25,600 N down. Find how far the tank moves. Then find the force in bar 1 ($c = 0.6$, $s = 0.8$) and in bar 2 ($c = -0.6$, $s = 0.8$). Each bar has $k = 40{,}000$ N/mm. (6 marks)

<details><summary>Solution</summary>

**What we know:** the totals, $F_x = 14{,}400$ N, $F_y = -25{,}600$ N, $k = 40{,}000$ N/mm. **What we want:** $u_3 = ?$, $v_3 = ?$, $N_1 = ?$, $N_2 = ?$

With 0 in the $kcs$ place, each row has one unknown:

$$\begin{aligned}
28{,}800u_3 &= 14{,}400 &&\text{divide both sides by $28{,}800$} \\
u_3 &= \mathbf{0.5 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
51{,}200v_3 &= -25{,}600 &&\text{divide both sides by $51{,}200$} \\
v_3 &= \mathbf{-0.5 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
N_1 &= k(c\,u_3 + s\,v_3) &&\text{put the values in} \\
N_1 &= 40{,}000(0.6(0.5) + 0.8(-0.5)) &&\text{multiply the first pair} \\
N_1 &= 40{,}000(0.3 + 0.8(-0.5)) &&\text{multiply the second pair} \\
N_1 &= 40{,}000(0.3 - 0.4) &&\text{subtract in the bracket} \\
N_1 &= 40{,}000(-0.1) &&\text{multiply} \\
N_1 &= \mathbf{-4000 \text{ N}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
N_2 &= k(c\,u_3 + s\,v_3) &&\text{put the values in} \\
N_2 &= 40{,}000(-0.6(0.5) + 0.8(-0.5)) &&\text{multiply the first pair} \\
N_2 &= 40{,}000(-0.3 + 0.8(-0.5)) &&\text{multiply the second pair} \\
N_2 &= 40{,}000(-0.3 - 0.4) &&\text{subtract in the bracket} \\
N_2 &= 40{,}000(-0.7) &&\text{multiply} \\
N_2 &= \mathbf{-28{,}000 \text{ N}}
\end{aligned}$$

The wind takes load off bar 1 and puts it on bar 2 (2 marks).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

### (c) One more bar
<!-- q: open id="7fe1d207" marks="3" -->

A third bar is now put straight up from the ground to the tank. Can you still find the three bar forces from the balance of the joint alone? What else do you need, and how many unknown movements does the tank have now? (3 marks)

<details><summary>Solution</summary>

No. The joint gives two equations, across and up, but there are three unknown forces (1 mark). The missing facts come from the stiffness: how much each bar stretches when the joint moves (1 mark). The tank still has only two unknown movements, $u_3$ and $v_3$, so the stiffness method solves it as easily as before (1 mark).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

## Question 3

### (a) A shop sign on a beam
<!-- q: open id="80dad7e4" marks="8" -->

A steel beam 2000 mm long, with $EI = 300{,}000{,}000{,}000$ N mm², is fixed stiffly into a wall at each end. A shop sign pulls its middle down with 3600 N. Use two beam elements of 1000 mm each. Find how far the middle moves, and the force and the moment at the left wall. In each element, the numbers $12k_b$ and $6Lk_b$ join the movement of the middle to the forces and moments, with $k_b = \dfrac{EI}{L^3}$. (8 marks)

<details><summary>Solution</summary>

**What we know:** $EI = 300{,}000{,}000{,}000$ N mm², $L = 1000$ mm for each element, $F_2 = -3600$ N, and both walls hold $v = 0$ and $\theta = 0$. **What we want:** $v_2 = ?$, $R_1 = ?$, $M_1 = ?$

$$\begin{aligned}
k_b &= \dfrac{EI}{L^3} &&\text{put the values in} \\
k_b &= \dfrac{300{,}000{,}000{,}000}{1000^3} &&\text{cube $1000$} \\
k_b &= \dfrac{300{,}000{,}000{,}000}{1{,}000{,}000{,}000} &&\text{divide} \\
k_b &= \mathbf{300 \text{ N/mm}}
\end{aligned}$$

This earns (1 mark). The load is in the exact middle, so the middle doesn't turn, and $\theta_2 = 0$ (1 mark). Both elements add at node 2:

$$\begin{aligned}
(12k_b + 12k_b)v_2 &= F_2 &&\text{put the values in} \\
(12(300) + 12(300))v_2 &= -3600 &&\text{multiply the first pair} \\
(3600 + 12(300))v_2 &= -3600 &&\text{multiply the second pair} \\
(3600 + 3600)v_2 &= -3600 &&\text{add in the bracket} \\
7200v_2 &= -3600 &&\text{divide both sides by $7200$} \\
v_2 &= \mathbf{-0.5 \text{ mm}}
\end{aligned}$$

This earns (2 marks). The crossed-out rows of element 1 give the wall:

$$\begin{aligned}
R_1 &= -12k_b\,v_2 &&\text{put the values in} \\
R_1 &= -12(300)(-0.5) &&\text{multiply the first two} \\
R_1 &= -3600(-0.5) &&\text{multiply} \\
R_1 &= \mathbf{1800 \text{ N}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
M_1 &= -6Lk_b\,v_2 &&\text{put the values in} \\
M_1 &= -6(1000)(300)(-0.5) &&\text{multiply the first two} \\
M_1 &= -6000(300)(-0.5) &&\text{multiply the first two} \\
M_1 &= -1{,}800{,}000(-0.5) &&\text{multiply} \\
M_1 &= \mathbf{900{,}000 \text{ N mm}}
\end{aligned}$$

Each wall carries half of the 3600 N ✓ (2 marks).

**Revise:** [[finite-element-method/03-beam-elements|Beam Elements]].

</details>

### (b) Longer, heavier, thicker
<!-- q: open id="01513250" marks="4" -->

The free end of a cantilever moves 1.5 mm under its load. Use $v = \dfrac{FL^3}{3EI}$ to find the new movement if you change only one thing: (i) double the load; (ii) double the length; (iii) double $I$. (4 marks)

<details><summary>Solution</summary>

**What we know:** the old $v = 1.5$ mm. **What we want:** the new $v = ?$ in each case

(i) $F$ stands on top, once:

$$\begin{aligned}
v_\text{new} &= 2 \times v &&\text{put the value in} \\
v_\text{new} &= 2 \times 1.5 &&\text{multiply} \\
v_\text{new} &= \mathbf{3 \text{ mm}}
\end{aligned}$$

This earns (1 mark). (ii) $L$ is cubed:

$$\begin{aligned}
v_\text{new} &= 2^3 \times v &&\text{put the value in} \\
v_\text{new} &= 2^3 \times 1.5 &&\text{cube $2$} \\
v_\text{new} &= 8 \times 1.5 &&\text{multiply} \\
v_\text{new} &= \mathbf{12 \text{ mm}}
\end{aligned}$$

This earns (2 marks). (iii) $I$ stands below:

$$\begin{aligned}
v_\text{new} &= \dfrac v2 &&\text{put the value in} \\
v_\text{new} &= \dfrac{1.5}{2} &&\text{divide} \\
v_\text{new} &= \mathbf{0.75 \text{ mm}}
\end{aligned}$$

This earns (1 mark). Length matters most.

**Revise:** [[finite-element-method/03-beam-elements|Beam Elements]].

</details>

### (c) Rows and columns
<!-- q: open id="1b3ee003" marks="3" -->

The rows and columns of a beam matrix go in the order $v_1, \theta_1, v_2, \theta_2$. What do rows 1 and 3 give, and in which unit? What do rows 2 and 4 give, and in which unit? Which rows and columns do you cross out when node 1 is built into a wall? (3 marks)

<details><summary>Solution</summary>

Rows 1 and 3 give forces, in N (1 mark). Rows 2 and 4 give moments, in N mm (1 mark). Cross out rows and columns 1 and 2, because the wall stops node 1 from moving and from turning (1 mark).

**Revise:** [[finite-element-method/03-beam-elements|Beam Elements]].

</details>

## Question 4

A rigid barrier arm at a car park is 3000 mm long, and is hinged at A, its left end. A spring under the arm pushes it up at a point 500 mm from A, with $k = 800$ N/mm. A boy sits on the arm, 2000 mm from A, and presses it down with 600 N. The weight of the arm is so small that we leave it out.

### (a) The boy on the barrier
<!-- q: open id="98d7da89" marks="7" -->

Find the force in the spring, the reaction at the hinge, how much the spring is squashed, and how far the free end goes down. (7 marks)

<details><summary>Solution</summary>

**What we know:** $W = 600$ N at $b = 2000$ mm, spring at $a = 500$ mm with $k = 800$ N/mm, $L = 3000$ mm. **What we want:** $F_s = ?$, $R_A = ?$, $\delta = ?$, $d = ?$

Take moments about A:

$$\begin{aligned}
F_s \times a &= W \times b &&\text{put the values in} \\
F_s \times 500 &= 600 \times 2000 &&\text{multiply on the right} \\
F_s \times 500 &= 1{,}200{,}000 &&\text{divide both sides by $500$} \\
F_s &= \mathbf{2400 \text{ N}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
R_A + F_s &= W &&\text{put the values in} \\
R_A + 2400 &= 600 &&\text{subtract $2400$ from both sides} \\
R_A &= \mathbf{-1800 \text{ N}}
\end{aligned}$$

The hinge pulls the arm down with 1800 N (2 marks).

$$\begin{aligned}
\delta &= \dfrac{F_s}{k} &&\text{put the values in} \\
\delta &= \dfrac{2400}{800} &&\text{divide} \\
\delta &= \mathbf{3 \text{ mm}}
\end{aligned}$$

This earns (1 mark). The arm stays straight, so the free end moves further in the same measure as it is further from A:

$$\begin{aligned}
d &= \delta \times \dfrac La &&\text{put the values in} \\
d &= 3 \times \dfrac{3000}{500} &&\text{divide} \\
d &= 3 \times 6 &&\text{multiply} \\
d &= \mathbf{18 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

### (b) Draw the forces
<!-- q: sketch id="a83943d5" marks="4" -->

Draw the barrier arm on its own, with every force that acts on it. The spring pushes with 2400 N and the boy with 600 N. Show the distances from the hinge. (4 marks)

<details><summary>Solution</summary>

![The barrier arm alone. At the hinge A, 1800 N points down. At 500 mm the spring pushes up with 2400 N. At 2000 mm the boy presses down with 600 N.](../../finite-element-method/images/s533-m2-arm.svg)

**What to check in your drawing:**

- The spring's 2400 N points up, 500 mm from A (1 mark).
- The boy's 600 N points down, 2000 mm from A (1 mark).
- The hinge's force is 1800 N and points down (1 mark).
- The up and down forces are equal: 2400 up, and 1800 + 600 down (1 mark).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

### (c) Move the spring
<!-- q: open id="849d8d4d" marks="4" -->

The spring ($k = 800$ N/mm) is moved to 1000 mm from A. The boy still presses with 600 N at 2000 mm, and the arm is 3000 mm long. Before, the free end went down 18 mm. How far does it go down now? (4 marks)

<details><summary>Solution</summary>

**What we know:** $W = 600$ N at $b = 2000$ mm, $a = 1000$ mm, $k = 800$ N/mm, $L = 3000$ mm. **What we want:** $F_s = ?$, $\delta = ?$, $d = ?$

$$\begin{aligned}
F_s \times a &= W \times b &&\text{put the values in} \\
F_s \times 1000 &= 600 \times 2000 &&\text{multiply on the right} \\
F_s \times 1000 &= 1{,}200{,}000 &&\text{divide both sides by $1000$} \\
F_s &= 1200 \text{ N}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\delta &= \dfrac{F_s}{k} &&\text{put the values in} \\
\delta &= \dfrac{1200}{800} &&\text{divide} \\
\delta &= 1.5 \text{ mm}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
d &= \delta \times \dfrac La &&\text{put the values in} \\
d &= 1.5 \times \dfrac{3000}{1000} &&\text{divide} \\
d &= 1.5 \times 3 &&\text{multiply} \\
d &= \mathbf{4.5 \text{ mm}}
\end{aligned}$$

This earns (1 mark). That is a quarter of 18 mm. The spring carries half the force, and the end is only half as many times further out (1 mark).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

## Question 5

### (a) A house with three floors
<!-- q: open id="eff0db70" marks="7" -->

A house with three floors is modelled as three masses in a row, joined by the walls, which act as springs. Floors 1 and 2 have 3000 kg each, and floor 3 has 2000 kg. The walls between the ground and floor 1 have 900,000 N/m, those between floors 1 and 2 have 600,000 N/m, and those between floors 2 and 3 have 300,000 N/m. Write $M$ and $K$, and the equation of motion of floor 2.

![A house with three floors that can move sideways. Floors 1 and 2 have 3000 kg and floor 3 has 2000 kg. The walls have 900,000, then 600,000, then 300,000 N/m from the bottom up.](../../finite-element-method/images/s533-m2-house.svg) (7 marks)

<details><summary>Solution</summary>

**What we know:** $m_1 = m_2 = 3000$ kg, $m_3 = 2000$ kg, $k_1 = 900{,}000$, $k_2 = 600{,}000$, $k_3 = 300{,}000$ N/m. **What we want:** $M = ?$, $K = ?$, the equation of floor 2

$$M = \begin{bmatrix} 3000 & 0 & 0 \\ 0 & 3000 & 0 \\ 0 & 0 & 2000 \end{bmatrix} \text{ kg}$$

This earns (1 mark). Each floor adds the walls that touch it. Floor 1 and floor 2 touch two sets of walls, and floor 3 only one:

$$\begin{aligned}
K_{11} &= k_1 + k_2 &&\text{put the values in} \\
K_{11} &= 900{,}000 + 600{,}000 &&\text{add} \\
K_{11} &= 1{,}500{,}000
\end{aligned}$$

$$\begin{aligned}
K_{22} &= k_2 + k_3 &&\text{put the values in} \\
K_{22} &= 600{,}000 + 300{,}000 &&\text{add} \\
K_{22} &= 900{,}000
\end{aligned}$$

$$K = \begin{bmatrix} 1{,}500{,}000 & -600{,}000 & 0 \\ -600{,}000 & 900{,}000 & -300{,}000 \\ 0 & -300{,}000 & 300{,}000 \end{bmatrix} \text{ N/m}$$

This earns (4 marks). Row 2 of $M\ddot u + Ku = F$ is floor 2:

$$3000\ddot x_2 - 600{,}000x_1 + 900{,}000x_2 - 300{,}000x_3 = F_2$$

This earns (2 marks).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

### (b) Read it backwards
<!-- q: open id="fae25859" marks="4" -->

A program prints $5\ddot x_1 + 700x_1 - 200x_2 = F_1$ and $2\ddot x_2 - 200x_1 + 200x_2 = F_2$ for two masses in a row beside a wall, in kg and N/m. Find both masses, the spring between them, and the spring at the wall. (4 marks)

<details><summary>Solution</summary>

**What we know:** $K_{11} = 700$ N/m, $K_{12} = -200$ N/m. **What we want:** $m_1 = ?$, $m_2 = ?$, $k_2 = ?$, $k_1 = ?$

The numbers in front of the accelerations are the masses: $m_1 = \mathbf{5}$ **kg** and $m_2 = \mathbf{2}$ **kg** (1 mark). The number off the diagonal is minus the spring between them, so $k_2 = \mathbf{200}$ **N/m** (1 mark). Both springs touch mass 1:

$$\begin{aligned}
k_1 + k_2 &= K_{11} &&\text{put the values in} \\
k_1 + 200 &= 700 &&\text{subtract $200$ from both sides} \\
k_1 &= \mathbf{500 \text{ N/m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

### (c) What is the state?
<!-- q: open id="516688a3" marks="4" -->

What is the state of a structure? A model of a house has three masses that move sideways. How many first-order equations describe it, and what are the unknowns? Why does a time-stepping program want first-order equations? (4 marks)

<details><summary>Solution</summary>

The state is the positions and the velocities of all the masses at one moment (1 mark). There are six equations (1 mark). The unknowns are three positions and three velocities (1 mark). Each equation then says how fast one unknown is changing now, so the program can step from this state to the next one (1 mark).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

## Question 6

### (a) Let go and watch
<!-- q: open id="2eb76e46" marks="7" -->

Two equal masses have the mode shapes $\phi_1 = (1, 1)$ with $\omega_1 = 1$ rad/s, and $\phi_2 = (1, -1)$ with $\omega_2 = 3$ rad/s. They are pulled to $u_1 = 5$ mm and $u_2 = 1$ mm, and released from rest. Find where each one is at $t = \pi/3$ s. Use $\cos(\pi/3) = 0.5$ and $\cos(\pi) = -1$. (7 marks)

<details><summary>Solution</summary>

**What we know:** $u(0) = (5, 1)$ mm, released from rest, $\omega_1 = 1$, $\omega_2 = 3$ rad/s, $t = \pi/3$ s. **What we want:** $q_1 = ?$, $q_2 = ?$, $u_1 = ?$, $u_2 = ?$

$$u(t) = q_1\cos(\omega_1 t)\,\phi_1 + q_2\cos(\omega_2 t)\,\phi_2$$

This earns (1 mark). At $t = 0$ both cosines are 1. So $q_1 + q_2 = 5$ for mass 1, and $q_1 - q_2 = 1$ for mass 2. Add them:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(q_1 + q_2) + (q_1 - q_2) &= 5 + 1 &&\text{cancel $q_2$ and $-q_2$} \\
2q_1 &= 5 + 1 &&\text{add on the right} \\
2q_1 &= 6 &&\text{divide both sides by $2$} \\
q_1 &= \mathbf{3 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
q_1 + q_2 &= 5 &&\text{put $q_1 = 3$ in} \\
3 + q_2 &= 5 &&\text{subtract $3$ from both sides} \\
q_2 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

This earns (2 marks). At $t = \pi/3$ the angles are $\pi/3$ and $\pi$:

$$\begin{aligned}
u_1 &= q_1\cos(\omega_1 t) + q_2\cos(\omega_2 t) &&\text{put the values in} \\
u_1 &= 3(0.5) + 2(-1) &&\text{multiply the first pair} \\
u_1 &= 1.5 + 2(-1) &&\text{multiply the last pair} \\
u_1 &= 1.5 - 2 &&\text{subtract} \\
u_1 &= \mathbf{-0.5 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
u_2 &= q_1\cos(\omega_1 t) - q_2\cos(\omega_2 t) &&\text{put the values in} \\
u_2 &= 3(0.5) - 2(-1) &&\text{multiply the first pair} \\
u_2 &= 1.5 - 2(-1) &&\text{multiply the last pair} \\
u_2 &= 1.5 + 2 &&\text{add} \\
u_2 &= \mathbf{3.5 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

</details>

### (b) One mass on one spring
<!-- q: open id="21f2bd21" marks="4" -->

A 5 kg speaker stands on a rubber mount of 2000 N/m. For one mass, the equation $\det(K - \omega^2M) = 0$ is just $k - \omega^2m = 0$. Find the natural frequency and the period. (4 marks)

<details><summary>Solution</summary>

**What we know:** $m = 5$ kg, $k = 2000$ N/m. **What we want:** $\omega = ?$, $T = ?$

$$\begin{aligned}
k - \omega^2m &= 0 &&\text{put the values in} \\
2000 - 5\omega^2 &= 0 &&\text{add $5\omega^2$ to both sides} \\
2000 &= 5\omega^2 &&\text{divide both sides by $5$} \\
400 &= \omega^2 &&\text{take the square root} \\
\omega &= \mathbf{20 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
T &= \dfrac{2\pi}{\omega} &&\text{put the values in} \\
T &= \dfrac{2 \times 3.142}{20} &&\text{multiply on top} \\
T &= \dfrac{6.284}{20} &&\text{divide} \\
T &= \mathbf{0.314 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

</details>

### (c) Only one note
<!-- q: open id="9ae21947" marks="4" -->

Two equal masses have the mode shapes (1, 1), which is slow, and (1, −1), which is fast. How must you pull them so that they swing only in the slow shape? And only in the fast one? What happens if you pull just one of them? Why does a real building stop swinging after some time? (4 marks)

<details><summary>Solution</summary>

For the slow shape, pull both by the same amount in the same direction (1 mark). For the fast one, pull both by the same amount in opposite directions (1 mark). If you pull just one, both shapes start together, and the movement is their sum (1 mark). A real building has damping, which takes energy away. Our simple equation leaves it out (1 mark).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

</details>

## About this mock exam

We hold no past paper for SSG 533, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 533 mocks together touch every topic on the course page. The structures, loads and sizes are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg533_mocks.py`.
