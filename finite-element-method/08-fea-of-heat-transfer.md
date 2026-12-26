---
id: 8c1bc85f-1d1f-4391-8bc6-abdffb288456
---

# Finite Element Analysis of Heat Transfer

**Heat runs through a wall the same way a pull runs through a row of springs, so one method solves both.**

## Before you start
<!-- bite: 7d89ae52-acf2-4c12-9db5-a0144210f194 -->

- You can assemble a row of springs, put in the supports and solve: [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]]. This is the only finite element lesson you need here.
- It helps to know how heat travels through a solid: [[physics/07-thermal-conductivity|Thermal Conductivity]]. The part we use is explained again below.

**After this lesson you will be able to:**

1. Write the matrix of one piece of material that heat passes through.
2. Put in a known temperature, a heater, and air that cools a surface.
3. Find the temperature at every node, and the heat that flows.
4. Follow a temperature that is still changing, one small step at a time.

## What finite element analysis of heat transfer is
<!-- bite: ef63f735-5fff-4e3b-a49d-540dce1e351e -->

A cold room holds fish at 5 °C, and outside it is 34 °C. The wall is cement block with foam behind it. How hot is the wall in the middle, and how much heat is entering your fish? We cut the wall into pieces, as we did with springs. Only this time, each node has a temperature instead of a movement.

> **Finite element analysis of heat transfer is a numerical method that divides a body into elements joined at nodes, writes a heat balance for each element, assembles them into one system of equations, and solves it for the temperature at every node.**

Don't sweat, please. Only two parts are new:

1. **Heat transfer**: heat moving from a hot place to a colder one.
2. **Heat balance**: heat that comes in, against heat that goes out.

Nodes, elements and assembly are your old friends from the springs.

## Think of it like this
<!-- bite: a3de45cb-44b5-4de1-b5a2-3878c133be8e -->

There is a party in a house with many rooms in a row. The first room is packed, and the last one is nearly empty. So people drift from the packed room to the next one, and the next. A wide door lets many through each minute, and a narrow door only a few. After some time, as many people enter each room as leave it, and the crowd in each room stays the same.

The rooms are nodes, the doors are elements, and the crowd in a room is its temperature.

Where it stops matching: a person can decide to sit down near the food. Heat never sits down. As long as one side is hotter, it keeps moving.

## Terms used in heat transfer
<!-- bite: c922d325-815c-448c-84cb-ffeb44b857a7 -->

1. **Temperature**: This is written $T$. This is how hot a node is, in °C. It does the job that movement did for springs.
2. **Heat flow**: This is also known as the **heat rate**. This is written $Q$. This is how much heat passes each second, in **watts** (W).
3. **Conduction**: This is heat moving through a material that stays where it is, such as a wall or a spoon.
4. **Convection**: This is heat carried away from a surface by a moving liquid or gas, such as wind on your wet skin.
5. **Conductivity**: This says how easily heat passes through a material. We write it $\lambda$ (say "lambda"), in W/m K. Foam has about 0.04, and aluminium about 200. Many books write it $k$, but our $k$ is already busy.
6. **Kelvin**: This is written K. This is a step of temperature exactly as big as 1 °C. A difference of 4 °C is also 4 K.
7. **Steady**: This means that no temperature is changing any more.

![A wall made of two layers between warm air and a cold room. Nodes 1, 2 and 3 are on the outside face, between the layers, and on the inside face. Each layer is an element, and heat Q flows from the hot side to the cold side.](images/heat-terms.svg)

## The rule for one piece
<!-- bite: 121da955-54d5-4f3a-b6dd-16973097b621 -->

Heat goes faster through a big wall than a small one, and faster through a thin wall than a thick one. And if there is no difference in temperature, nothing flows.

> **Fourier's law: the heat that conducts through a flat piece each second equals the conductivity times the area times the temperature difference, divided by the thickness.**

$$Q = \dfrac{\lambda A}{L}(T_1 - T_2)$$

$A$ is the area that the heat passes through, in m². $L$ is the thickness, in m.

![A slab of area A and thickness L. The left face is at the higher temperature T1 and the right face at T2, and heat Q passes through from left to right.](images/heat-slab.svg)

Put the material and the size into one number, as we do with a steel bar:

$$k = \dfrac{\lambda A}{L}$$

This $k$ is called the **conductance**. It is the heat that passes for each degree of difference, in W/K. A slab with $k = 8$ W/K passes 8 watts for every degree.

## The matrix of one piece
<!-- bite: ca7b0197-feff-40bd-a912-81f66233cd2f -->

Let $Q_1$ be the heat that **enters** the piece at node 1, and $Q_2$ the heat that enters at node 2. We always count "in" as plus.

- What goes in at node 1 runs to node 2: $Q_1 = k(T_1 - T_2)$
- What goes in at node 2 runs to node 1: $Q_2 = k(T_2 - T_1)$

Open the brackets, put $T_1$ first, and pack the two lines into a matrix:

$$\begin{bmatrix} Q_1 \\ Q_2 \end{bmatrix} = \begin{bmatrix} k & -k \\ -k & k \end{bmatrix} \begin{bmatrix} T_1 \\ T_2 \end{bmatrix}$$

Haven't we met before? It is the spring's matrix, number for number.

![A spring and a slab side by side, with the same matrix under them. Movement matches temperature, force matches heat flow, and stiffness matches conductance.](images/heat-same.svg)

So assembly is the same too. Where two pieces share a node, **add** their conductances.

## Where the wall meets the air
<!-- bite: b065a6ab-8c74-46f0-bfad-46752b3f70da -->

A wall doesn't only touch other walls. Wind blows on it and carries heat away. That is convection, and it has its own rule:

> **Newton's law of cooling: the heat that leaves a surface each second equals the film coefficient times the area times the difference between the surface temperature and the fluid temperature.**

$$Q = hA(T_\text{surface} - T_\text{air})$$

The **film coefficient**, $h$, says how well the air or water takes heat away. It is in W/m² K. Still air has about 5 to 10, and a strong fan can give 50 or more.

Look at the shape of that rule: a number times a difference in temperature. So convection is just one more element, with

$$k = hA$$

One of its nodes is the surface. The other node is the air, and we already know its temperature.

![A warm surface with air blowing past it. The surface node and the air node are joined by one more element, with conductance h times A.](images/heat-air.svg)

## A known temperature that is not 0
<!-- bite: 421679dc-a4c1-4ec5-82c3-285d16e8752c -->

With springs, a fixed node had a movement of 0. So we crossed out its row and its column, and nothing was lost. But an outside wall at 34 °C is known, and 34 is not 0!

So do this instead:

1. **Cross out the row** of the known node.
2. **Keep its column.** Put the known temperature in, and take that number to the right-hand side.

For a node in the middle, with conductances $k_1$ on its left and $k_2$ on its right, the row reads:

$$-k_1T_1 + (k_1 + k_2)T_2 - k_2T_3 = Q_2$$

$Q_2$ is any heat that you put in at node 2 from outside, such as an electric heater. If there is none, it is 0.

![Three numbers in a row. The middle node has its own column with k1 plus k2, and the two neighbours have minus k1 and minus k2. The known temperatures at the two ends move to the right-hand side.](images/heat-known.svg)

## The method on one page
<!-- bite: 2aaa6967-b692-4664-b517-092e4c962d90 -->

1. **Divide** the body into elements, and number the nodes. The air is a node too.
2. **Conductance** of each element: $k = \dfrac{\lambda A}{L}$ for a solid, and $k = hA$ for a surface in air.
3. **Assemble** $K$, adding where nodes are shared.
4. **Write $KT = Q$.** Put a heater's watts in the row of its node. Every other free node gets 0.
5. **Known temperatures:** cross out the row, and take the column to the right-hand side.
6. **Solve** for the temperatures.
7. **Go back** for the heat: $Q = k(T_\text{hot} - T_\text{cold})$ in each element.
8. **Check**: heat in = heat out.

Traps:

- $L$ is in metres. 5 cm is 0.05.
- In one line with no heater in between, the **same** heat goes through every element.
- Every answer without a heater must lie between the hottest and the coldest temperature you put in.

## Worked example 1: the cold room wall
<!-- bite: 7bce8d11-0c00-43cb-bd39-0ce773352884 -->

The wall has an area of 10 m². The block layer is 0.2 m thick with $\lambda = 1$ W/m K, and the foam is 0.05 m thick with $\lambda = 0.04$ W/m K. The outside face is at 34 °C and the inside face at 5 °C. Find the temperature between the layers, and the heat that enters the room.

![The cold room wall. The temperature falls from 34 degrees outside to 30 between the layers, then drops steeply to 5 across the foam. 200 watts pass through.](images/heat-ex1.svg)

**What we know:** $A = 10$ m², $\lambda_1 = 1$ W/m K, $L_1 = 0.2$ m, $\lambda_2 = 0.04$ W/m K, $L_2 = 0.05$ m, $T_1 = 34$ °C, $T_3 = 5$ °C, $Q_2 = 0$ W. **What we want:** $k_1 = ?$, $k_2 = ?$, $T_2 = ?$, $Q = ?$

**The conductances:**

$$\begin{aligned}
k_1 &= \dfrac{\lambda_1 A}{L_1} &&\text{put the values in} \\
k_1 &= \dfrac{1 \times 10}{0.2} &&\text{multiply on top} \\
k_1 &= \dfrac{10}{0.2} &&\text{divide} \\
k_1 &= 50 \text{ W/K}
\end{aligned}$$

$$\begin{aligned}
k_2 &= \dfrac{\lambda_2 A}{L_2} &&\text{put the values in} \\
k_2 &= \dfrac{0.04 \times 10}{0.05} &&\text{multiply on top} \\
k_2 &= \dfrac{0.4}{0.05} &&\text{divide} \\
k_2 &= 8 \text{ W/K}
\end{aligned}$$

**Assemble.** At node 2 they add, $50 + 8 = 58$:

$$\begin{bmatrix} 50 & -50 & 0 \\ -50 & 58 & -8 \\ 0 & -8 & 8 \end{bmatrix} \begin{bmatrix} T_1 \\ T_2 \\ T_3 \end{bmatrix} = \begin{bmatrix} Q_1 \\ 0 \\ Q_3 \end{bmatrix}$$

**Solve.** Nodes 1 and 3 are known, so only row 2 is left:

$$\begin{aligned}
-50T_1 + 58T_2 - 8T_3 &= 0 &&\text{put $T_1 = 34$ and $T_3 = 5$ in} \\
-50(34) + 58T_2 - 8(5) &= 0 &&\text{multiply the first pair} \\
-1700 + 58T_2 - 8(5) &= 0 &&\text{multiply the last pair} \\
-1700 + 58T_2 - 40 &= 0 &&\text{put the two plain numbers together} \\
58T_2 - 1740 &= 0 &&\text{add 1740 to both sides} \\
58T_2 &= 1740 &&\text{divide both sides by 58} \\
T_2 &= \mathbf{30 \text{ °C}}
\end{aligned}$$

**The heat:**

$$\begin{aligned}
Q &= k_1(T_1 - T_2) &&\text{put the values in} \\
Q &= 50(34 - 30) &&\text{subtract in the bracket} \\
Q &= 50(4) &&\text{multiply} \\
Q &= \mathbf{200 \text{ W}}
\end{aligned}$$

**Check** with the foam, which must pass the same heat:

$$\begin{aligned}
Q &= k_2(T_2 - T_3) &&\text{put the values in} \\
Q &= 8(30 - 5) &&\text{subtract in the bracket} \\
Q &= 8(25) &&\text{multiply} \\
Q &= 200 \text{ W}
\end{aligned}$$

The same 200 W ✓. The thin foam holds back 25 of the 29 degrees. The thick block is mostly there to look strong.

## Your turn: the bread oven
<!-- bite: 6668f430-eead-47d2-ab53-51b3cb4d73d1 -->

The side of a bread oven has an area of 2 m². Its brick layer is 0.1 m thick with $\lambda = 0.5$ W/m K, and the wool outside it is 0.05 m thick with $\lambda = 0.05$ W/m K. The brick is at 200 °C inside the oven, and the outer skin is at 32 °C. Find the temperature between the brick and the wool, and the heat that is lost.

![An oven side with a brick layer and a wool layer. The inner face is at 200 degrees and the outer skin at 32. The temperature between them is unknown.](images/heat-turn.svg)

<details><summary>Check</summary>

**What we know:** $A = 2$ m², $\lambda_1 = 0.5$, $L_1 = 0.1$ m, $\lambda_2 = 0.05$, $L_2 = 0.05$ m, $T_1 = 200$ °C, $T_3 = 32$ °C. **What we want:** $T_2 = ?$, $Q = ?$

$$\begin{aligned}
k_1 &= \dfrac{\lambda_1 A}{L_1} &&\text{put the values in} \\
k_1 &= \dfrac{0.5 \times 2}{0.1} &&\text{multiply on top} \\
k_1 &= \dfrac{1}{0.1} &&\text{divide} \\
k_1 &= 10 \text{ W/K}
\end{aligned}$$

$$\begin{aligned}
k_2 &= \dfrac{\lambda_2 A}{L_2} &&\text{put the values in} \\
k_2 &= \dfrac{0.05 \times 2}{0.05} &&\text{multiply on top} \\
k_2 &= \dfrac{0.1}{0.05} &&\text{divide} \\
k_2 &= 2 \text{ W/K}
\end{aligned}$$

Row 2, with $10 + 2 = 12$ in the middle:

$$\begin{aligned}
-10T_1 + 12T_2 - 2T_3 &= 0 &&\text{put the known temperatures in} \\
-10(200) + 12T_2 - 2(32) &= 0 &&\text{multiply the first pair} \\
-2000 + 12T_2 - 2(32) &= 0 &&\text{multiply the last pair} \\
-2000 + 12T_2 - 64 &= 0 &&\text{put the two plain numbers together} \\
12T_2 - 2064 &= 0 &&\text{add 2064 to both sides} \\
12T_2 &= 2064 &&\text{divide both sides by 12} \\
T_2 &= \mathbf{172 \text{ °C}}
\end{aligned}$$

$$\begin{aligned}
Q &= k_1(T_1 - T_2) &&\text{put the values in} \\
Q &= 10(200 - 172) &&\text{subtract in the bracket} \\
Q &= 10(28) &&\text{multiply} \\
Q &= \mathbf{280 \text{ W}}
\end{aligned}$$

The wool passes $2 \times 140 = 280$ W too ✓

</details>

## Worked example 2: a hot water tank in the breeze
<!-- bite: fe7f6801-a932-4141-a684-bfaacd65b23b -->

A tank holds water at 80 °C. Its wall is wrapped in foam of area 2 m² and thickness 0.04 m, with $\lambda = 0.04$ W/m K. The air outside is at 25 °C, with $h = 10$ W/m² K. How hot is the outside of the foam? Can a child touch it?

The metal wall is so thin that we take it to be as hot as the water. That leaves two elements: the foam, then the air.

![The hot water tank. The temperature falls from 80 degrees at the water to 30 at the outside of the foam, and to 25 in the air. 100 watts are lost.](images/heat-ex2.svg)

**What we know:** $\lambda = 0.04$ W/m K, $A = 2$ m², $L = 0.04$ m, $h = 10$ W/m² K, $T_1 = 80$ °C, $T_3 = 25$ °C. **What we want:** $T_2 = ?$, $Q = ?$

$$\begin{aligned}
k_1 &= \dfrac{\lambda A}{L} &&\text{put the values in} \\
k_1 &= \dfrac{0.04 \times 2}{0.04} &&\text{multiply on top} \\
k_1 &= \dfrac{0.08}{0.04} &&\text{divide} \\
k_1 &= 2 \text{ W/K}
\end{aligned}$$

$$\begin{aligned}
k_2 &= hA &&\text{put the values in} \\
k_2 &= 10 \times 2 &&\text{multiply} \\
k_2 &= 20 \text{ W/K}
\end{aligned}$$

Node 2 is the outside of the foam. Its row has $2 + 20 = 22$ in the middle:

$$\begin{aligned}
-2T_1 + 22T_2 - 20T_3 &= 0 &&\text{put the known temperatures in} \\
-2(80) + 22T_2 - 20(25) &= 0 &&\text{multiply the first pair} \\
-160 + 22T_2 - 20(25) &= 0 &&\text{multiply the last pair} \\
-160 + 22T_2 - 500 &= 0 &&\text{put the two plain numbers together} \\
22T_2 - 660 &= 0 &&\text{add 660 to both sides} \\
22T_2 &= 660 &&\text{divide both sides by 22} \\
T_2 &= \mathbf{30 \text{ °C}}
\end{aligned}$$

$$\begin{aligned}
Q &= k_1(T_1 - T_2) &&\text{put the values in} \\
Q &= 2(80 - 30) &&\text{subtract in the bracket} \\
Q &= 2(50) &&\text{multiply} \\
Q &= \mathbf{100 \text{ W}}
\end{aligned}$$

The air takes $20 \times 5 = 100$ W ✓. At 30 °C the child is safe. The tank still loses as much as an old light bulb uses, day and night.

## Worked example 3: a chip that makes its own heat
<!-- bite: eb9db9b6-d594-4b60-b214-37899b9bc486 -->

An amplifier chip gives off 12 W. The heat goes through an aluminium block with $k_1 = 3$ W/K, and leaves through its fins into air at 30 °C, with $hA = 0.5$ W/K. How hot do the chip and the fins get?

Nobody knows the chip's temperature this time. We only know its **heat**. So there are two unknowns.

![The chip on its block. 12 watts enter at the chip, which reaches 58 degrees. The fins are at 54 and the air at 30.](images/heat-ex3.svg)

**What we know:** $k_1 = 3$ W/K, $k_2 = 0.5$ W/K, $Q_1 = 12$ W, $Q_2 = 0$ W, $T_3 = 30$ °C. **What we want:** $T_1 = ?$, $T_2 = ?$

$$\begin{bmatrix} 3 & -3 & 0 \\ -3 & 3.5 & -0.5 \\ 0 & -0.5 & 0.5 \end{bmatrix} \begin{bmatrix} T_1 \\ T_2 \\ T_3 \end{bmatrix} = \begin{bmatrix} 12 \\ 0 \\ Q_3 \end{bmatrix}$$

Cross out row 3. Its column stays, so row 2 still has $-0.5T_3$. Put 30 in, and take it to the right:

$$\begin{aligned}
-3T_1 + 3.5T_2 - 0.5T_3 &= 0 &&\text{put $T_3 = 30$ in} \\
-3T_1 + 3.5T_2 - 0.5(30) &= 0 &&\text{multiply} \\
-3T_1 + 3.5T_2 - 15 &= 0 &&\text{add 15 to both sides} \\
-3T_1 + 3.5T_2 &= 15
\end{aligned}$$

- Row A: $3T_1 - 3T_2 = 12$
- Row B: $-3T_1 + 3.5T_2 = 15$

Add the rows, and $T_1$ goes:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(3T_1 - 3T_2) + (-3T_1 + 3.5T_2) &= 12 + 15 &&\text{cancel $3T_1$ and $-3T_1$} \\
-3T_2 + 3.5T_2 &= 12 + 15 &&\text{add on the left} \\
0.5T_2 &= 12 + 15 &&\text{add on the right} \\
0.5T_2 &= 27 &&\text{divide both sides by 0.5} \\
T_2 &= \mathbf{54 \text{ °C}}
\end{aligned}$$

Put it into row A:

$$\begin{aligned}
3T_1 - 3T_2 &= 12 &&\text{put $T_2 = 54$ in} \\
3T_1 - 3(54) &= 12 &&\text{multiply} \\
3T_1 - 162 &= 12 &&\text{add 162 to both sides} \\
3T_1 &= 174 &&\text{divide both sides by 3} \\
T_1 &= \mathbf{58 \text{ °C}}
\end{aligned}$$

**Check:** the air takes $0.5 \times (54 - 30) = 12$ W, exactly what the chip makes ✓

See where the degrees go: 4 in the metal, and 24 in the air. A better block will hardly help this chip. A fan will.

## Between two nodes
<!-- bite: 0d69a239-8305-4edd-ad50-23266c21578a -->

We found the temperature at the nodes. What about a point inside an element? The method assumes that the temperature changes in a **straight line** from one node to the next:

$$T = T_1 + \dfrac{x}{L}(T_2 - T_1)$$

Here $x$ is how far you are from node 1.

![A straight line from T1 at one end of an element to T2 at the other. A quarter of the way along, the temperature has made a quarter of the change.](images/heat-inside.svg)

For a flat layer with no heater inside, the real temperature is also a straight line, so nothing is lost. If the material makes heat inside itself, like a wire with current, the real shape is a curve. Then you need more elements, just as with the crane hook.

## From a wall to a flat plate
<!-- bite: 7d4b5e15-1b3b-4adc-b775-8f74b0e5c510 -->

In a wall, heat goes one way only. In a plate or an engine, it spreads in every direction. So the pieces become small **triangles**, with a node at each corner. Every triangle has its own small $3 \times 3$ matrix, and the rest is the same: assemble, put in the known temperatures, solve.

![A metal plate cut into small triangles and coloured by temperature. The left edge is held at 100 degrees and the other three edges at 20. The colour goes from red on the left to blue on the right.](images/heat-plate.svg)

This plate has 80 free nodes, so 80 equations. Nobody does that by hand, and that is why the computer was invented. Inside a triangle the temperature is again a flat, straight slope between its three corners.

## When the temperature is still changing
<!-- bite: 76131d37-c398-4055-ba13-965287d71d9e -->

Switch on an iron. For the first minutes, more heat goes in than comes out. Where does the rest go? It stays inside and makes the iron hotter.

> **Heat capacity is the heat that a body needs to become one degree hotter.** We write it $C$, in J/K.

A watt is one joule (J) each second. So take a small step of time, $\Delta t$ seconds, and ask how much heat stayed:

$$\begin{aligned}
\text{heat that stays} &= (\text{heat in} - \text{heat out}) \times \text{time} &&\text{write each part with its symbols} \\
C(T_\text{new} - T) &= [Q - k(T - T_\text{air})]\,\Delta t &&\text{divide both sides by $C$} \\
T_\text{new} - T &= \dfrac{\Delta t}{C}[Q - k(T - T_\text{air})] &&\text{add $T$ to both sides} \\
T_\text{new} &= T + \dfrac{\Delta t}{C}[Q - k(T - T_\text{air})]
\end{aligned}$$

Now walk: use $T$ to find $T_\text{new}$, then call that one $T$ and go again. With many nodes, the same line is written for all of them together: $C\dfrac{dT}{dt} + KT = Q$, where $C$ and $K$ are matrices.

When $T$ stops changing, the heat in equals the heat out, and we are back to $KT = Q$.

![A tank picture of heat. 1000 watts pour in, some heat leaks out to the air, and what is left raises the level, which is the temperature.](images/heat-balance.svg)

## Worked example 4: the first 16 seconds of an iron
<!-- bite: ca01788c-35de-4f59-852b-e74b16c9bbe3 -->

A 1000 W pressing iron has a heat capacity of 800 J/K. It loses heat to the room with $k = 5$ W/K, and the room is at 30 °C. The iron starts at 30 °C. Take two steps of 8 seconds. Then find the temperature it would settle at.

**What we know:** $Q = 1000$ W, $C = 800$ J/K, $k = 5$ W/K, $T_\text{air} = 30$ °C, $\Delta t = 8$ s, start $T = 30$ °C. **What we want:** $T$ after 8 s $= ?$, after 16 s $= ?$, steady $T = ?$

**Step 1**, from 30 °C:

$$\begin{aligned}
T_\text{new} &= T + \dfrac{\Delta t}{C}[Q - k(T - T_\text{air})] &&\text{put the values in} \\
T_\text{new} &= 30 + \dfrac{8}{800}[1000 - 5(30 - 30)] &&\text{divide 8 by 800} \\
T_\text{new} &= 30 + 0.01[1000 - 5(30 - 30)] &&\text{subtract in the round bracket} \\
T_\text{new} &= 30 + 0.01[1000 - 5(0)] &&\text{multiply 5 by 0} \\
T_\text{new} &= 30 + 0.01[1000 - 0] &&\text{subtract} \\
T_\text{new} &= 30 + 0.01[1000] &&\text{multiply} \\
T_\text{new} &= 30 + 10 &&\text{add} \\
T_\text{new} &= \mathbf{40 \text{ °C}}
\end{aligned}$$

**Step 2**, from 40 °C. Now the iron is hotter than the room, so it loses a little:

$$\begin{aligned}
T_\text{new} &= T + \dfrac{\Delta t}{C}[Q - k(T - T_\text{air})] &&\text{put the values in} \\
T_\text{new} &= 40 + 0.01[1000 - 5(40 - 30)] &&\text{subtract in the round bracket} \\
T_\text{new} &= 40 + 0.01[1000 - 5(10)] &&\text{multiply 5 by 10} \\
T_\text{new} &= 40 + 0.01[1000 - 50] &&\text{subtract} \\
T_\text{new} &= 40 + 0.01[950] &&\text{multiply} \\
T_\text{new} &= 40 + 9.5 &&\text{add} \\
T_\text{new} &= \mathbf{49.5 \text{ °C}}
\end{aligned}$$

**The end.** When nothing changes any more, heat out equals heat in:

$$\begin{aligned}
k(T - T_\text{air}) &= Q &&\text{put the values in} \\
5(T - 30) &= 1000 &&\text{divide both sides by 5} \\
T - 30 &= 200 &&\text{add 30 to both sides} \\
T &= \mathbf{230 \text{ °C}}
\end{aligned}$$

![The temperature of the iron against time. It climbs fast at first, 40 degrees at 8 seconds and 49.5 at 16, then slower and slower towards 230.](images/heat-iron.svg)

The second step gained less than the first, and every later one gains less still. Real irons have a thermostat that switches off long before 230, which your clothes appreciate.

## Common pitfalls and traps
<!-- bite: cea619f7-dc08-4eb6-a24d-ee941e71fd35 -->

1. **Crossing out the column of a known temperature.** Cross out the row only. The column goes to the right-hand side, unless the temperature is 0.
2. **Centimetres.** A 5 cm layer has $L = 0.05$ m. Put 5 in, and the wall becomes a hundred times too good.
3. **Forgetting the air.** The surface of a wall isn't at the temperature of the air. Between them there is one more element, $hA$.
4. **A time step that is too long.** Take one step of 400 s with our iron, and it jumps to 530 °C. The next step throws it to −220 °C! In this method $\Delta t$ must stay below $\dfrac{2C}{k}$, and well below it for a good answer.
5. **Using these rules for a glowing surface.** Very hot things also lose heat by **radiation**, which doesn't grow in a straight line with temperature. The program then has to solve again and again until the answer settles.

## Check your understanding
<!-- bite: 1ab26305-33a6-4d75-a88b-bd2eb068e24e -->

Try each one before you open the answer.

1. <!-- q: mcq id="6a909cd3" -->
   In heat transfer, which quantity takes the place of a spring's force?

   - [ ] The temperature
   - [x] The heat flow
   - [ ] The conductance
   - [ ] The heat capacity

   <details><summary>Answer</summary>

   Heat flow. Temperature takes the place of movement, and conductance takes the place of stiffness.

   </details>

2. <!-- q: mcq id="19200c36" -->
   A wall keeps its area and material, but it is made twice as thick. What happens to its conductance?

   - [ ] It doubles
   - [x] It halves
   - [ ] It stays the same

   <details><summary>Answer</summary>

   It halves, because $k = \dfrac{\lambda A}{L}$ has the thickness at the bottom.

   </details>

3. <!-- q: gap id="505653e0" answers="row;column;right" -->
   A node is held at 60 °C. Cross out its ___, but keep its ___: put 60 in, and take the number to the ___-hand side.

   <details><summary>Answer</summary>

   Row, column, right. With 0 °C the column would bring only zeros, and crossing it out would do no harm.

   </details>

4. <!-- q: mcq id="55ac263c" -->
   A wall has a layer of brick and a layer of foam, with no heater inside, and it is steady. Which statement is true?

   - [ ] More heat passes through the brick
   - [ ] More heat passes through the foam
   - [x] The same heat passes through both

   <details><summary>Answer</summary>

   The same heat. If more came into the joint than left it, the joint would be getting hotter, and the wall would not be steady.

   </details>

5. <!-- q: open id="acad161a" -->
   A program says that a point inside a wall is at 45 °C. One face is held at 40 °C and the other at 10 °C, and there is no heater. How do you know that something is wrong?

   <details><summary>Answer</summary>

   Heat runs only from hot to cold. With no heater inside, no point can be hotter than the hottest face or colder than the coldest one. So the answer must lie between 10 °C and 40 °C.

   </details>

## Check your understanding: worked problems
<!-- bite: ba528621-dfb9-4b90-8043-3068bee14fab -->

1. <!-- q: exact id="81143504" answer="320" -->
   A window has an area of 2 m² and is 0.005 m thick, with $\lambda = 0.8$ W/m K. What is the conductance of the glass, in W/K?

   <details><summary>Answer</summary>

   **What we know:** $\lambda = 0.8$ W/m K, $A = 2$ m², $L = 0.005$ m. **What we want:** $k = ?$

   $$\begin{aligned}
   k &= \dfrac{\lambda A}{L} &&\text{put the values in} \\
   k &= \dfrac{0.8 \times 2}{0.005} &&\text{multiply on top} \\
   k &= \dfrac{1.6}{0.005} &&\text{divide} \\
   k &= \mathbf{320 \text{ W/K}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="6a21beca" answer="50" -->
   A wall has two layers with conductances of 12 W/K (hot side) and 4 W/K (cold side). The faces are held at 60 °C and 20 °C. What is the temperature between the layers, in °C?

   <details><summary>Answer</summary>

   **What we know:** $k_1 = 12$ W/K, $k_2 = 4$ W/K, $T_1 = 60$ °C, $T_3 = 20$ °C. **What we want:** $T_2 = ?$

   $$\begin{aligned}
   -k_1T_1 + (k_1 + k_2)T_2 - k_2T_3 &= 0 &&\text{put the values in} \\
   -12(60) + (12 + 4)T_2 - 4(20) &= 0 &&\text{add in the bracket} \\
   -12(60) + 16T_2 - 4(20) &= 0 &&\text{multiply the first pair} \\
   -720 + 16T_2 - 4(20) &= 0 &&\text{multiply the last pair} \\
   -720 + 16T_2 - 80 &= 0 &&\text{put the two plain numbers together} \\
   16T_2 - 800 &= 0 &&\text{add 800 to both sides} \\
   16T_2 &= 800 &&\text{divide both sides by 16} \\
   T_2 &= \mathbf{50 \text{ °C}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="f5a8c39d" answer="360" -->
   A roof sheet of 3 m² is at 45 °C in air at 30 °C, with $h = 8$ W/m² K. How many watts does the air take from it?

   <details><summary>Answer</summary>

   **What we know:** $h = 8$ W/m² K, $A = 3$ m², $T_\text{surface} = 45$ °C, $T_\text{air} = 30$ °C. **What we want:** $Q = ?$

   $$\begin{aligned}
   Q &= hA(T_\text{surface} - T_\text{air}) &&\text{put the values in} \\
   Q &= 8 \times 3 \times (45 - 30) &&\text{subtract in the bracket} \\
   Q &= 8 \times 3 \times 15 &&\text{multiply the first two} \\
   Q &= 24 \times 15 &&\text{multiply} \\
   Q &= \mathbf{360 \text{ W}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="a82c3305" answer="43" -->
   A small chip gives 6 W to its fins, which pass it to air at 28 °C with $hA = 0.4$ W/K. How hot do the fins get when it is steady, in °C?

   <details><summary>Answer</summary>

   **What we know:** $Q = 6$ W, $hA = 0.4$ W/K, $T_\text{air} = 28$ °C. **What we want:** $T = ?$

   $$\begin{aligned}
   hA(T - T_\text{air}) &= Q &&\text{put the values in} \\
   0.4(T - 28) &= 6 &&\text{divide both sides by 0.4} \\
   T - 28 &= 15 &&\text{add 28 to both sides} \\
   T &= \mathbf{43 \text{ °C}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="4f71737b" answer="61.75" -->
   A pot has a heat capacity of 2000 J/K and is at 60 °C. A stove gives it 500 W. It loses heat to air at 30 °C with $k = 5$ W/K. What is its temperature after one step of 10 s, in °C?

   <details><summary>Answer</summary>

   **What we know:** $C = 2000$ J/K, $T = 60$ °C, $Q = 500$ W, $k = 5$ W/K, $T_\text{air} = 30$ °C, $\Delta t = 10$ s. **What we want:** $T_\text{new} = ?$

   $$\begin{aligned}
   T_\text{new} &= T + \dfrac{\Delta t}{C}[Q - k(T - T_\text{air})] &&\text{put the values in} \\
   T_\text{new} &= 60 + \dfrac{10}{2000}[500 - 5(60 - 30)] &&\text{divide 10 by 2000} \\
   T_\text{new} &= 60 + 0.005[500 - 5(60 - 30)] &&\text{subtract in the round bracket} \\
   T_\text{new} &= 60 + 0.005[500 - 5(30)] &&\text{multiply 5 by 30} \\
   T_\text{new} &= 60 + 0.005[500 - 150] &&\text{subtract} \\
   T_\text{new} &= 60 + 0.005[350] &&\text{multiply} \\
   T_\text{new} &= 60 + 1.75 &&\text{add} \\
   T_\text{new} &= \mathbf{61.75 \text{ °C}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 0faa773a-5b24-4000-8e66-b29a0d320a9f -->

1. <!-- card: id="44d9f828" --> What is the conductance of a flat layer?

   <details><summary>Answer</summary>

   $k = \dfrac{\lambda A}{L}$: conductivity times area, divided by thickness. It is in W/K.

   </details>

2. <!-- card: id="bfcbade2" --> What is the conductance of a surface in moving air?

   <details><summary>Answer</summary>

   $k = hA$: the film coefficient times the area.

   </details>

3. <!-- card: id="401acaeb" --> State Fourier's law for a flat piece.

   <details><summary>Answer</summary>

   $Q = \dfrac{\lambda A}{L}(T_1 - T_2)$: conductivity times area times temperature difference, divided by thickness.

   </details>

4. <!-- card: id="6418e78e" --> In $KT = Q$, where does a heater go?

   <details><summary>Answer</summary>

   Its watts go on the right-hand side, in the row of the node it heats.

   </details>

5. <!-- card: id="e5ebcc30" --> What does heat capacity tell you?

   <details><summary>Answer</summary>

   How many joules a body needs to become one degree hotter.

   </details>

## Practice — independent task
<!-- bite: 08b38b01-2085-4caf-82f1-ad47e22b9588 -->

Choose one wall of your room. Measure its area and guess its thickness. Use $\lambda = 1$ W/m K for block. Put air at 35 °C outside and 26 °C inside, with $h = 20$ W/m² K outside and $h = 8$ W/m² K inside. That makes three elements and two unknown temperatures.

1. Draw it, and number the four nodes.
2. Find the three conductances, assemble the matrix and solve.
3. Now put 0.02 m of foam ($\lambda = 0.04$ W/m K) on the inside, and solve again.

**Done when:** the same heat passes through every element, both unknown temperatures lie between 26 °C and 35 °C, and you can say what share of the heat the foam saves.

## Before moving on
<!-- bite: 2d56dc38-054b-44ec-b261-3ae23169d700 -->

You are done when you can, with the lesson closed:

- [ ] Write the conductance of a layer and of a surface in air.
- [ ] Solve a two-layer wall, and check it with the heat.
- [ ] Say what to do with the row and the column of a known temperature.
- [ ] Take one time step for a body that is warming up.

You have done by hand what a program does for a whole engine. So let us meet a real one. **Next:** [[finite-element-method/09-nastran|NASTRAN]], where you describe a structure in a text file and the program does the solving.

## Related
<!-- bite: 4a038c97-892a-466a-9736-8e6e99f14aa6 -->

- [[physics/07-thermal-conductivity|Thermal Conductivity]]: conduction on its own, with more layers and materials
- [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]: choosing elements, and checking that the mesh is fine enough

## About this lesson
<!-- bite: f3b9ae81-2ec1-460b-9e11-1f4c3098f21f -->

**Level:** Foundation. **Covers:** conductance, convection as an element, known temperatures, heaters, steady walls solved by hand, triangles on a plate, and stepping through time. Part of the SSG 523 (Computational Methods II) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. The materials are given round numbers so that the sums stay easy. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element_heat.py`.
