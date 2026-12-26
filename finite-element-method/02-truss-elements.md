---
id: 107460aa-c2d7-4a75-9aab-b919a580c0ba
---

# Truss Elements

**A steel bar in a bridge is a very stiff spring that leans at an angle.**

## Before you start
<!-- bite: 17dc2575-e653-4180-aa62-686ac6242f14 -->

- You can assemble springs and solve for the node movements: [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].
- You know what tension and compression in a truss mean: [[statics/08-trusses-and-structures|Trusses and Structures]].
- You know that in a right-angled triangle, cos = adjacent ÷ hypotenuse and sin = opposite ÷ hypotenuse.

**After this lesson you will be able to:**

1. Turn a bar's material and size into a stiffness.
2. Write the stiffness matrix of a bar at any angle.
3. Solve a small truss by hand: movements, bar forces and stresses.

## What a truss element is
<!-- bite: 5f55f0df-3d35-4977-82e2-850615e78f45 -->

Last lesson, all our springs lay in one line, so each node had one movement. Now look at a roof truss. The bars lean, and a joint can move across *and* up. So we need a spring that knows its angle.

> **A truss element (also called a bar or rod element) is a straight element, pinned at both ends, that carries only a force along its own length.**

- **Pinned** means it can turn freely at its ends, like a door on a hinge.
- **Along its own length** means it is only stretched or squashed. It never bends.

![A bar joining node 1 and node 2 at an angle. Each node has a movement across, u, and a movement up, v, so the element has four movements.](images/fem-truss-element.svg)

## Think of it like this
<!-- bite: fe7e9495-e02c-409d-8bef-bd2be5860df4 -->

Hold a walking stick against a wall at a slant and lean on it. The stick can only push along itself. So your lean becomes two pushes on the wall: part sideways, part down. The steeper the stick, the more of the push goes down.

A truss element does this sharing with cos and sin.

Where it stops matching: your stick slips when you pull it. A bar in a truss is pinned, so it can pull as well as push.

## Terms used in truss elements
<!-- bite: e3814c07-f9f1-4f52-a48c-ce0ba084fbb2 -->

1. **Young's modulus**: This is written $E$. This says how hard a material is to stretch. Steel has about 200,000 MPa, and aluminium about 70,000 MPa.
2. **MPa**: This is the **megapascal**, and it is the same as N/mm². So we work in newtons and millimetres all through.
3. **Area**: This is written $A$. This is the size of the bar's cut end, in mm².
4. **Stress**: This is written $\sigma$. This is the force on each square millimetre of the cut end.
5. **Strain**: This is the stretch divided by the starting length. It has no unit.
6. **Degree of freedom**: This is one movement that a node is free to make. A node in a flat truss has two: $u$ across and $v$ up.

## The stiffness of a bar
<!-- bite: 4472593c-fdc5-4602-90b6-8262e4e8c786 -->

A thick bar is harder to stretch than a thin one, and a short bar is harder to stretch than a long one. The material matters too. We want one number, $k$, that holds all three.

For a stretch $\delta$ (say "delta"), stress is Young's modulus times strain:

$$\begin{aligned}
\sigma &= E \times \text{strain} &&\text{write stress as force over area} \\
\dfrac{F}{A} &= E \times \text{strain} &&\text{write strain as stretch over length} \\
\dfrac{F}{A} &= E \times \dfrac{\delta}{L} &&\text{multiply both sides by $A$} \\
F &= \dfrac{EA}{L} \times \delta
\end{aligned}$$

Compare it with $F = k \times \text{stretch}$. So a bar is a spring with

$$k = \dfrac{EA}{L}$$

![A bar of length L and cut area A, fixed at the left and pulled with force F. It gets longer by delta.](images/fem-bar-stiffness.svg)

## How much of a movement stretches the bar?
<!-- bite: ab6bec77-43e4-4c74-bb24-9fb641e01d3a -->

A joint moves a little across, $u$, and a little up, $v$. Only the part of that movement *along* the bar changes its length. The rest just turns the bar.

Let the bar make an angle $\theta$ with the horizontal, and write $c = \cos\theta$ and $s = \sin\theta$. Then:

$$\text{movement along the bar} = c\,u + s\,v$$

The two numbers $c$ and $s$ come straight from the node positions:

$$c = \dfrac{x_2 - x_1}{L} \qquad s = \dfrac{y_2 - y_1}{L}$$

![A sloping bar whose end moves across by u and up by v. The part of u along the bar is c times u, and the part of v along it is s times v.](images/fem-along.svg)

Keep the signs. A bar that goes down to the right has a minus $s$.

## The matrix of a sloping bar
<!-- bite: abaa16ac-b6b5-4083-acc0-8770bd93ac25 -->

The stretch is the movement of end 2 along the bar, minus that of end 1. So the force in the bar (plus means tension) is:

$$N = k\left[c(u_2 - u_1) + s(v_2 - v_1)\right]$$

That force pulls on each joint. Its share across is $cN$ and its share up is $sN$. So every number gets one $c$ or $s$ from the movement, and another from the share. That gives $c^2$, $cs$ and $s^2$:

$$K_e = k\begin{bmatrix} c^2 & cs & -c^2 & -cs \\ cs & s^2 & -cs & -s^2 \\ -c^2 & -cs & c^2 & cs \\ -cs & -s^2 & cs & s^2 \end{bmatrix}$$

The rows and columns go in the order $u_1, v_1, u_2, v_2$. It looks heavy, but it is one small square used four times: plus, minus, minus, plus.

![The four by four matrix as four blocks. Each block holds c squared, c s, c s and s squared. The blocks on the diagonal are plus and the other two are minus.](images/fem-blocks.svg)

Try a flat bar: $c = 1$ and $s = 0$. Every $s$ vanishes, and you are back to the spring.

## A truss on one page
<!-- bite: 93ee41ad-4353-44e2-bc6d-d7e796c84fee -->

1. **Number the nodes** and write down their positions.
2. **For each bar**, find $L$, $k = \dfrac{EA}{L}$, $c$ and $s$, then $kc^2$, $kcs$ and $ks^2$.
3. **For each free joint, add** the $kc^2$, $kcs$ and $ks^2$ of every bar that touches it. If the other ends are all fixed, this is all you need.
4. **Solve** $Ku = F$. Loads pointing down or left are minus.
5. **Bar force:** $N = k\left[c(u_2 - u_1) + s(v_2 - v_1)\right]$. Plus is tension, minus is compression.
6. **Stress:** $\sigma = \dfrac{N}{A}$.
7. **Check** that the forces at the joint balance.

Shortcut: $c^2 + s^2 = 1$. So $kc^2 + ks^2$ must give back $k$.

## Worked example 1: the matrix of one sloping bar
<!-- bite: 340936e3-a1ad-4a57-92c7-a7be61917bc7 -->

A steel bar ($E = 200{,}000$ MPa, $A = 100$ mm²) goes from node 1 at (0, 0) to node 2 at (600, 800), in millimetres. Find its stiffness matrix.

![A steel bar from (0, 0) to (600, 800) millimetres. It is 1000 mm long, with cosine 0.6 and sine 0.8.](images/fem-truss-ex1.svg)

**What we know:** $E = 200{,}000$ MPa, $A = 100$ mm², across $= 600$ mm, up $= 800$ mm. **What we want:** $L = ?$, $k = ?$, $K_e = ?$

**The length**, by Pythagoras:

$$\begin{aligned}
L &= \sqrt{\text{across}^2 + \text{up}^2} &&\text{put the values in} \\
L &= \sqrt{600^2 + 800^2} &&\text{square $600$} \\
L &= \sqrt{360{,}000 + 800^2} &&\text{square $800$} \\
L &= \sqrt{360{,}000 + 640{,}000} &&\text{add} \\
L &= \sqrt{1{,}000{,}000} &&\text{take the square root} \\
L &= \mathbf{1000 \text{ mm}}
\end{aligned}$$

**The stiffness:**

$$\begin{aligned}
k &= \dfrac{EA}{L} &&\text{put the values in} \\
k &= \dfrac{200{,}000 \times 100}{1000} &&\text{multiply on top} \\
k &= \dfrac{20{,}000{,}000}{1000} &&\text{divide} \\
k &= \mathbf{20{,}000 \text{ N/mm}}
\end{aligned}$$

**The direction:**

$$\begin{aligned}
c &= \dfrac{\text{across}}{L} &&\text{put the values in} \\
c &= \dfrac{600}{1000} &&\text{divide} \\
c &= 0.6
\end{aligned}$$

$$\begin{aligned}
s &= \dfrac{\text{up}}{L} &&\text{put the values in} \\
s &= \dfrac{800}{1000} &&\text{divide} \\
s &= 0.8
\end{aligned}$$

**The three numbers:**

$$\begin{aligned}
kc^2 &= k \times c \times c &&\text{put the values in} \\
kc^2 &= 20{,}000 \times 0.6 \times 0.6 &&\text{multiply the first two} \\
kc^2 &= 12{,}000 \times 0.6 &&\text{multiply} \\
kc^2 &= \mathbf{7200}
\end{aligned}$$

$$\begin{aligned}
kcs &= k \times c \times s &&\text{put the values in} \\
kcs &= 20{,}000 \times 0.6 \times 0.8 &&\text{multiply the first two} \\
kcs &= 12{,}000 \times 0.8 &&\text{multiply} \\
kcs &= \mathbf{9600}
\end{aligned}$$

$$\begin{aligned}
ks^2 &= k \times s \times s &&\text{put the values in} \\
ks^2 &= 20{,}000 \times 0.8 \times 0.8 &&\text{multiply the first two} \\
ks^2 &= 16{,}000 \times 0.8 &&\text{multiply} \\
ks^2 &= \mathbf{12{,}800}
\end{aligned}$$

**Put them in the four blocks**, plus, minus, minus, plus (all in N/mm):

$$K_e = \begin{bmatrix} 7200 & 9600 & -7200 & -9600 \\ 9600 & 12{,}800 & -9600 & -12{,}800 \\ -7200 & -9600 & 7200 & 9600 \\ -9600 & -12{,}800 & 9600 & 12{,}800 \end{bmatrix}$$

**Check:** $7200 + 12{,}800 = 20{,}000 = k$ ✓

## Your turn: a flatter bar
<!-- bite: 7332ebc3-e046-4532-8971-5ba30347e14b -->

A steel bar ($E = 200{,}000$ MPa, $A = 250$ mm²) goes from (0, 0) to (2000, 1500) mm. Find $kc^2$, $kcs$ and $ks^2$.

![A steel bar from (0, 0) to (2000, 1500) millimetres, with its length and stiffness marked as unknown.](images/fem-truss-turn.svg)

<details><summary>Check</summary>

**What we know:** $E = 200{,}000$ MPa, $A = 250$ mm², across $= 2000$ mm, up $= 1500$ mm. **What we want:** $kc^2 = ?$, $kcs = ?$, $ks^2 = ?$

$$\begin{aligned}
L &= \sqrt{\text{across}^2 + \text{up}^2} &&\text{put the values in} \\
L &= \sqrt{2000^2 + 1500^2} &&\text{square $2000$} \\
L &= \sqrt{4{,}000{,}000 + 1500^2} &&\text{square $1500$} \\
L &= \sqrt{4{,}000{,}000 + 2{,}250{,}000} &&\text{add} \\
L &= \sqrt{6{,}250{,}000} &&\text{take the square root} \\
L &= 2500 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
k &= \dfrac{EA}{L} &&\text{put the values in} \\
k &= \dfrac{200{,}000 \times 250}{2500} &&\text{multiply on top} \\
k &= \dfrac{50{,}000{,}000}{2500} &&\text{divide} \\
k &= 20{,}000 \text{ N/mm}
\end{aligned}$$

$$\begin{aligned}
c &= \dfrac{\text{across}}{L} &&\text{put the values in} \\
c &= \dfrac{2000}{2500} &&\text{divide} \\
c &= 0.8
\end{aligned}$$

$$\begin{aligned}
s &= \dfrac{\text{up}}{L} &&\text{put the values in} \\
s &= \dfrac{1500}{2500} &&\text{divide} \\
s &= 0.6
\end{aligned}$$

So:

- $kc^2 = 20{,}000 \times 0.64 =$ **12,800 N/mm**
- $kcs = 20{,}000 \times 0.48 =$ **9600 N/mm**
- $ks^2 = 20{,}000 \times 0.36 =$ **7200 N/mm**

And $12{,}800 + 7200 = 20{,}000$ ✓

</details>

## Worked example 2: a wall bracket
<!-- bite: 8c6df15f-1db3-4bef-b4e7-5023ef3cc798 -->

Two steel bars ($E = 200{,}000$ MPa) hold a load of 12,000 N away from a wall. Nodes 1 (0, 0) and 2 (0, 1500) are pinned to the wall. Node 3 (2000, 0) carries the load, straight down. Bar 1 joins nodes 1 and 3, with $A = 400$ mm². Bar 2 joins nodes 2 and 3, with $A = 625$ mm². Positions are in millimetres. Find how far node 3 moves, and the force and stress in each bar.

![A wall bracket. A flat bar 2000 mm long and a sloping bar from 1500 mm higher on the wall meet at node 3, which carries 12,000 N downwards.](images/fem-bracket.svg)

**What we know:** the positions, $E = 200{,}000$ MPa, $A_1 = 400$ mm², $A_2 = 625$ mm², $F_x = 0$ N, $F_y = -12{,}000$ N. **What we want:** $u_3 = ?$, $v_3 = ?$, $N_1 = ?$, $N_2 = ?$, $\sigma_1 = ?$, $\sigma_2 = ?$

**Bar 1** is flat: $L = 2000$ mm, $c = 1$, $s = 0$.

$$\begin{aligned}
k_1 &= \dfrac{EA_1}{L_1} &&\text{put the values in} \\
k_1 &= \dfrac{200{,}000 \times 400}{2000} &&\text{multiply on top} \\
k_1 &= \dfrac{80{,}000{,}000}{2000} &&\text{divide} \\
k_1 &= 40{,}000 \text{ N/mm}
\end{aligned}$$

**Bar 2**, from node 2 to node 3, goes 2000 across and 1500 **down**. Its length is 2500 mm, as in "Your turn".

$$\begin{aligned}
c &= \dfrac{\text{across}}{L} &&\text{put the values in} \\
c &= \dfrac{2000}{2500} &&\text{divide} \\
c &= 0.8
\end{aligned}$$

$$\begin{aligned}
s &= \dfrac{\text{up}}{L} &&\text{put the values in} \\
s &= \dfrac{-1500}{2500} &&\text{divide} \\
s &= -0.6
\end{aligned}$$

$$\begin{aligned}
k_2 &= \dfrac{EA_2}{L_2} &&\text{put the values in} \\
k_2 &= \dfrac{200{,}000 \times 625}{2500} &&\text{multiply on top} \\
k_2 &= \dfrac{125{,}000{,}000}{2500} &&\text{divide} \\
k_2 &= 50{,}000 \text{ N/mm}
\end{aligned}$$

**Add at node 3**, the only free joint:

| N/mm | $kc^2$ | $kcs$ | $ks^2$ |
| --- | --- | --- | --- |
| Bar 1 | $40{,}000 \times 1 = 40{,}000$ | $40{,}000 \times 0 = 0$ | $40{,}000 \times 0 = 0$ |
| Bar 2 | $50{,}000 \times 0.64 = 32{,}000$ | $50{,}000 \times (-0.48) = -24{,}000$ | $50{,}000 \times 0.36 = 18{,}000$ |
| **Total** | **72,000** | **−24,000** | **18,000** |

$$\begin{bmatrix} 72{,}000 & -24{,}000 \\ -24{,}000 & 18{,}000 \end{bmatrix} \begin{bmatrix} u_3 \\ v_3 \end{bmatrix} = \begin{bmatrix} 0 \\ -12{,}000 \end{bmatrix}$$

**Solve.** Row A gives $v_3$ in terms of $u_3$:

$$\begin{aligned}
72{,}000u_3 - 24{,}000v_3 &= 0 &&\text{add $24{,}000v_3$ to both sides} \\
72{,}000u_3 &= 24{,}000v_3 &&\text{divide both sides by $24{,}000$} \\
3u_3 &= v_3
\end{aligned}$$

Row B:

$$\begin{aligned}
-24{,}000u_3 + 18{,}000v_3 &= -12{,}000 &&\text{put $v_3 = 3u_3$ in} \\
-24{,}000u_3 + 18{,}000(3u_3) &= -12{,}000 &&\text{multiply} \\
-24{,}000u_3 + 54{,}000u_3 &= -12{,}000 &&\text{add on the left} \\
30{,}000u_3 &= -12{,}000 &&\text{divide both sides by $30{,}000$} \\
u_3 &= \mathbf{-0.4 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
v_3 &= 3u_3 &&\text{put the value in} \\
v_3 &= 3(-0.4) &&\text{multiply} \\
v_3 &= \mathbf{-1.2 \text{ mm}}
\end{aligned}$$

So the joint goes 0.4 mm towards the wall and 1.2 mm down.

**Bar forces.** Nodes 1 and 2 don't move, so only $u_3$ and $v_3$ are left:

$$\begin{aligned}
N_1 &= k_1(c\,u_3 + s\,v_3) &&\text{put the values in} \\
N_1 &= 40{,}000(1(-0.4) + 0(-1.2)) &&\text{multiply the first pair} \\
N_1 &= 40{,}000(-0.4 + 0(-1.2)) &&\text{multiply the second pair} \\
N_1 &= 40{,}000(-0.4 + 0) &&\text{add in the bracket} \\
N_1 &= 40{,}000(-0.4) &&\text{multiply} \\
N_1 &= \mathbf{-16{,}000 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
N_2 &= k_2(c\,u_3 + s\,v_3) &&\text{put the values in} \\
N_2 &= 50{,}000(0.8(-0.4) + (-0.6)(-1.2)) &&\text{multiply the first pair} \\
N_2 &= 50{,}000(-0.32 + (-0.6)(-1.2)) &&\text{multiply the second pair} \\
N_2 &= 50{,}000(-0.32 + 0.72) &&\text{add in the bracket} \\
N_2 &= 50{,}000(0.4) &&\text{multiply} \\
N_2 &= \mathbf{20{,}000 \text{ N}}
\end{aligned}$$

Bar 1 is squashed (compression). Bar 2 is stretched (tension).

**Stresses:**

$$\begin{aligned}
\sigma_1 &= \dfrac{N_1}{A_1} &&\text{put the values in} \\
\sigma_1 &= \dfrac{-16{,}000}{400} &&\text{divide} \\
\sigma_1 &= \mathbf{-40 \text{ MPa}}
\end{aligned}$$

$$\begin{aligned}
\sigma_2 &= \dfrac{N_2}{A_2} &&\text{put the values in} \\
\sigma_2 &= \dfrac{20{,}000}{625} &&\text{divide} \\
\sigma_2 &= \mathbf{32 \text{ MPa}}
\end{aligned}$$

**Check at node 3.** Bar 2 pulls up with $0.6 \times 20{,}000 = 12{,}000$ N, which is the load ✓. It pulls towards the wall with $0.8 \times 20{,}000 = 16{,}000$ N, and bar 1 pushes away with 16,000 N ✓

## Seeing the bracket move
<!-- bite: a7b0fa63-8375-4c33-9192-b36022fb2f8a -->

![The bracket before and after loading, with the movement drawn 300 times too big. Node 3 goes 0.4 mm left and 1.2 mm down. The flat bar is in compression at 16,000 N and the sloping bar in tension at 20,000 N.](images/fem-bracket-moved.svg)

The real movement is about the thickness of a bank card, so it is drawn 300 times bigger. Finite element programs do the same thing. Always read the scale before you panic!

## Worked example 3: three bars, one load
<!-- bite: 80b07d4e-14ad-4a57-bf33-77f32386f6af -->

A load of 36,000 N hangs from node 4. Three steel bars ($E = 200{,}000$ MPa) hold it from the ceiling. The middle bar goes straight up: $L = 1600$ mm, $A = 320$ mm². Each side bar goes 1200 mm sideways and 1600 mm up: $L = 2000$ mm, $A = 250$ mm². Find how far the load drops, and the force in each bar.

![Three bars from a ceiling meet at node 4, which carries 36,000 N. The middle bar is 1600 mm long and carries 20,000 N. The two side bars are 2000 mm long and carry 10,000 N each.](images/fem-three-bars.svg)

The joint gives two equations, but there are three unknown forces. So the method of joints gets stuck. The stiffness method doesn't care.

**What we know:** $E = 200{,}000$ MPa, middle bar $L = 1600$ mm and $A = 320$ mm², side bars $L = 2000$ mm and $A = 250$ mm², $F_y = -36{,}000$ N. **What we want:** $v_4 = ?$, $N_\text{middle} = ?$, $N_\text{side} = ?$

**Stiffnesses:**

$$\begin{aligned}
k_\text{middle} &= \dfrac{EA}{L} &&\text{put the values in} \\
k_\text{middle} &= \dfrac{200{,}000 \times 320}{1600} &&\text{multiply on top} \\
k_\text{middle} &= \dfrac{64{,}000{,}000}{1600} &&\text{divide} \\
k_\text{middle} &= 40{,}000 \text{ N/mm}
\end{aligned}$$

$$\begin{aligned}
k_\text{side} &= \dfrac{EA}{L} &&\text{put the values in} \\
k_\text{side} &= \dfrac{200{,}000 \times 250}{2000} &&\text{multiply on top} \\
k_\text{side} &= \dfrac{50{,}000{,}000}{2000} &&\text{divide} \\
k_\text{side} &= 25{,}000 \text{ N/mm}
\end{aligned}$$

**Add at node 4.** Going up from node 4, the left bar has $c = -0.6$ and $s = 0.8$. The right bar has $c = 0.6$ and $s = 0.8$. The middle one has $c = 0$ and $s = 1$.

| N/mm | $kc^2$ | $kcs$ | $ks^2$ |
| --- | --- | --- | --- |
| Left | 9000 | −12,000 | 16,000 |
| Middle | 0 | 0 | 40,000 |
| Right | 9000 | 12,000 | 16,000 |
| **Total** | **18,000** | **0** | **72,000** |

The two sides cancel in the middle column. So across and up don't mix. Nothing pushes across, so $u_4 = 0$. That leaves:

$$\begin{aligned}
72{,}000v_4 &= -36{,}000 &&\text{divide both sides by $72{,}000$} \\
v_4 &= \mathbf{-0.5 \text{ mm}}
\end{aligned}$$

**Bar forces.** Now node 4 is end 1 and the ceiling is end 2, which doesn't move. So $v_2 - v_1 = 0 - v_4 = 0.5$ mm:

$$\begin{aligned}
N_\text{middle} &= k \times s \times (0 - v_4) &&\text{put the values in} \\
N_\text{middle} &= 40{,}000 \times 1 \times 0.5 &&\text{multiply the first two} \\
N_\text{middle} &= 40{,}000 \times 0.5 &&\text{multiply} \\
N_\text{middle} &= \mathbf{20{,}000 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
N_\text{side} &= k \times s \times (0 - v_4) &&\text{put the values in} \\
N_\text{side} &= 25{,}000 \times 0.8 \times 0.5 &&\text{multiply the first two} \\
N_\text{side} &= 20{,}000 \times 0.5 &&\text{multiply} \\
N_\text{side} &= \mathbf{10{,}000 \text{ N}}
\end{aligned}$$

**Check:** the middle bar lifts 20,000 N. Each side bar lifts $0.8 \times 10{,}000 = 8000$ N. $20{,}000 + 8000 + 8000 = 36{,}000$ ✓

## What a truss element can't tell you
<!-- bite: cdaaa1df-c48d-4ad2-8539-0ff40bd4d857 -->

1. **Bending.** If a load sits in the middle of a bar, or the joints are welded stiff, the bar bends. That needs a beam element.
2. **Buckling.** A long thin bar in compression can bow sideways and fail long before its stress is high. The bracket's flat bar must be checked for this separately.
3. **Big movements.** We used the old angle even after the joint moved. That is fine for 1 mm in 2 m, and wrong for a fishing rod.

![Three bars. One bends under a load in its middle, one bows sideways when squashed, and one swings through a large angle.](images/fem-limits.svg)

## Common pitfalls and traps
<!-- bite: 764e8961-77fb-4302-acb0-7f09b75f470f -->

1. **Losing the minus in $s$ or $c$.** Always take end 2 minus end 1, for both.
2. **Using the angle in the wrong mode.** Use lengths for $c$ and $s$, and you never touch the sin button.
3. **Metres in one place, millimetres in another.** Stay with N, mm and MPa.
4. **Forgetting that the load is negative.** Down is minus.
5. **Stopping at the movements.** The movement does not tell you if the bar breaks. The stress does.

## Check your understanding
<!-- bite: a7462282-d19a-4053-b703-003211ed13c2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a81c3f60" -->
   A truss element can carry which of these?

   - [x] A pull along its length
   - [x] A push along its length
   - [ ] A bending moment in its middle
   - [ ] A twist

   <details><summary>Answer</summary>

   Only a pull or a push along its own length. It is pinned at both ends.

   </details>

2. <!-- q: mcq id="6e09d7b2" -->
   You make a bar twice as long and keep everything else the same. What happens to its stiffness?

   - [ ] It doubles
   - [x] It halves
   - [ ] It stays the same

   <details><summary>Answer</summary>

   It halves. $k = \dfrac{EA}{L}$, so twice the length divides the stiffness by 2.

   </details>

3. <!-- q: open id="d3572ac8" -->
   Three bars hold one joint, and the method of joints has more unknown forces than equations. Why can the stiffness method still solve it?

   <details><summary>Answer</summary>

   Its unknowns are the movements of the joint, not the bar forces. A joint in a flat truss has only two movements, however many bars meet there. Once they are known, each bar force follows from its own stretch.

   </details>

4. <!-- q: gap id="0fb6e945" answers="tension;compression" -->
   A bar force of +8000 N means the bar is in ___. A bar force of −8000 N means it is in ___.

   <details><summary>Answer</summary>

   Plus is tension (stretched). Minus is compression (squashed).

   </details>

## Check your understanding: worked problems
<!-- bite: e5ef0d24-c1b3-4c29-9e20-1e418ba1f81b -->

1. <!-- q: exact id="75e2c1da" answer="14000" accept="14,000" -->
   An aluminium bar has $E = 70{,}000$ MPa, $A = 300$ mm² and $L = 1500$ mm. What is its stiffness, in N/mm?

   <details><summary>Answer</summary>

   **What we know:** $E = 70{,}000$ MPa, $A = 300$ mm², $L = 1500$ mm. **What we want:** $k = ?$

   $$\begin{aligned}
   k &= \dfrac{EA}{L} &&\text{put the values in} \\
   k &= \dfrac{70{,}000 \times 300}{1500} &&\text{multiply on top} \\
   k &= \dfrac{21{,}000{,}000}{1500} &&\text{divide} \\
   k &= \mathbf{14{,}000 \text{ N/mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="e94b0d17" answer="-0.8" -->
   A bar goes from node 1 at (0, 2000) to node 2 at (1500, 0), in millimetres. Its length is 2500 mm. What is $s$ for this bar?

   <details><summary>Answer</summary>

   **What we know:** $y_1 = 2000$ mm, $y_2 = 0$ mm, $L = 2500$ mm. **What we want:** $s = ?$

   $$\begin{aligned}
   s &= \dfrac{y_2 - y_1}{L} &&\text{put the values in} \\
   s &= \dfrac{0 - 2000}{2500} &&\text{subtract on top} \\
   s &= \dfrac{-2000}{2500} &&\text{divide} \\
   s &= \mathbf{-0.8}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="28f7a56c" answer="32000" accept="32,000" -->
   A bar has $k = 50{,}000$ N/mm and $c = 0.8$. What is $kc^2$, in N/mm?

   <details><summary>Answer</summary>

   **What we know:** $k = 50{,}000$ N/mm, $c = 0.8$. **What we want:** $kc^2 = ?$

   $$\begin{aligned}
   kc^2 &= k \times c \times c &&\text{put the values in} \\
   kc^2 &= 50{,}000 \times 0.8 \times 0.8 &&\text{multiply the first two} \\
   kc^2 &= 40{,}000 \times 0.8 &&\text{multiply} \\
   kc^2 &= \mathbf{32{,}000 \text{ N/mm}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="b1460fe3" answer="-50" -->
   A bar of area 300 mm² carries a force of −15,000 N. What is its stress, in MPa?

   <details><summary>Answer</summary>

   **What we know:** $N = -15{,}000$ N, $A = 300$ mm². **What we want:** $\sigma = ?$

   $$\begin{aligned}
   \sigma &= \dfrac{N}{A} &&\text{put the values in} \\
   \sigma &= \dfrac{-15{,}000}{300} &&\text{divide} \\
   \sigma &= \mathbf{-50 \text{ MPa}}
   \end{aligned}$$

   The minus means the bar is squashed.

   </details>

## Flashcards
<!-- bite: 6353c2d3-ec11-455e-82c0-a4c2a70b394a -->

1. <!-- card: id="8c05f1be" --> What is the stiffness of a bar?

   <details><summary>Answer</summary>

   $k = \dfrac{EA}{L}$: Young's modulus times area, divided by length.

   </details>

2. <!-- card: id="3d9ae274" --> Which three numbers fill the matrix of a sloping bar?

   <details><summary>Answer</summary>

   $kc^2$, $kcs$ and $ks^2$, in four blocks with signs plus, minus, minus, plus.

   </details>

3. <!-- card: id="f1682bc0" --> How do you get the force in a bar from the movements?

   <details><summary>Answer</summary>

   $N = k\left[c(u_2 - u_1) + s(v_2 - v_1)\right]$. Plus is tension.

   </details>

4. <!-- card: id="52b7d90e" --> What is a degree of freedom?

   <details><summary>Answer</summary>

   One movement a node is free to make. A node in a flat truss has two: across and up.

   </details>

## Practice — independent task
<!-- bite: 17ea8366-1d23-430f-936e-ecb73341cd32 -->

Change the wall bracket: keep bar 1, but make bar 2 half as thick ($A = 312.5$ mm²). Predict first: which bar forces change? Then solve it again.

**Done when:** both bar forces are still −16,000 N and 20,000 N, and node 3 drops further than before. Write one sentence saying why the forces did not change.

## Before moving on
<!-- bite: 02fe8b33-6363-4c45-827f-46a5e97936ee -->

You are done when you can, with the lesson closed:

- [ ] Find $k$, $c$ and $s$ from a bar's size and node positions.
- [ ] Solve a joint held by two bars.
- [ ] Say whether each bar is stretched or squashed.

Two bars took us a full page. A real bridge has hundreds, so a computer does the adding and solving. **Next:** [[finite-element-method/03-beam-elements|Beam Elements]], for bars that bend. To put this same bracket into a real program now, go to [[finite-element-method/09-nastran|NASTRAN]], which needs only this lesson.

## Related
<!-- bite: 4a7b780b-3469-49f8-84a4-e2c8447d2e20 -->

- [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]]: where stress $= E \times$ strain comes from

## About this lesson
<!-- bite: c2b63c32-b801-44a3-bee0-b3d6db9546c3 -->

**Level:** Foundation. **Covers:** bar stiffness, the matrix of a sloping bar, and trusses solved by hand, including one that statics alone can't solve. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
