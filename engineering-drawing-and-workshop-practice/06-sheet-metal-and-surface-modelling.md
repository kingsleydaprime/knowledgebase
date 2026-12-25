---
id: 16a125bd-fbf5-4fdb-ae40-f1f8b3795303
---

# Sheet Metal and Surface Modelling

**Sheet metal work makes strong, light things by cutting, bending and joining thin metal, and surface modelling draws thin shapes like these on a computer.**

## Before you start
<!-- bite: 1b971396-3971-4095-9348-ca87445af8d5 -->

- You can find a part of a circle's circumference.
- You can add and subtract lengths on a drawing. The rest is explained here.

**What you will be able to do after this lesson:**

1. Name the tools for marking, cutting and bending sheet.
2. Work out the flat size of a bent part.
3. Work out the force to punch a hole.
4. Choose a way to join the edges.
5. Name four ways to make a surface in CAD.

## What sheet metal is
<!-- bite: 0ab7e546-7212-4d5e-892f-830148ba4b97 -->

Look at a biscuit tin, a bucket, a roof, the body of a danfo. They are all thin metal, folded. A flat sheet of paper is weak. Fold it into a corner, and it can stand up by itself. Metal is the same: **bends make it stiff**.

> **Sheet metal is metal rolled into flat pieces, usually less than about 6 mm thick. Thicker pieces are called plate.**

Common sheets are mild steel, **galvanised** steel (steel with a coat of zinc against rust), stainless steel, aluminium and copper.

The thickness is given in millimetres. Some shops still use a **gauge** number, and it runs backwards: **a bigger number means a thinner sheet**. For steel sheet in the common American list, 16 gauge is about 1.52 mm, and 20 gauge is about 0.91 mm. Because the lists differ, millimetres are safer.

## From flat sheet to finished part
<!-- bite: f00de0f4-5b14-4542-9e6d-3bcefcb488b2 -->

![Five stages: mark out the flat shape, cut it, make the holes, bend it, and join the edges.](images/sheet-stages.svg)

1. **Mark out** the flat shape with a **scriber** (a steel point), a steel rule, a square and dividers.
2. **Cut** it with **snips** (strong scissors), or with a **guillotine** for long straight cuts.
3. **Make the holes** while the sheet is still flat.
4. **Bend** it in a **folding machine** or a **press brake**, or over a **stake** (a small iron block with a shaped edge) with a wooden or rubber hammer, called a **mallet**.
5. **Join** the edges.

> **The flat shape that folds up into the part is called its development, or blank.**

The order matters. It is hard to drill a neat hole beside a bend that is already there.

## Cutting a hole with a punch
<!-- bite: 95514703-a33c-4cd1-8086-26d710110541 -->

A paper punch pushes a round pin through paper into a hole below. A metal punch is the same, only stronger.

![A punch presses a round piece out of a sheet and into a die. The cut surface is the wall of the hole.](images/sheet-punch.svg)

> **Shearing is cutting a sheet by pushing two edges past each other, so that the metal between them slides apart.**

## The force of a punch
<!-- bite: 4bc98746-628d-43f9-a3c4-45530c74e2d1 -->

The metal breaks along the **wall** of the hole. Its area is the distance round the hole times the thickness. So:

$$F = \text{distance round the cut} \times t \times \tau$$

Here $t$ is the thickness. $\tau$ ("tau") is the **shear strength**: the force that each square millimetre can take before it slides apart.

The lower hole, in the **die**, is a little bigger than the punch. That small gap is the **clearance**. For mild steel, each side is often between 5% and 10% of the thickness.

## Worked example 1: the force of a punch
<!-- bite: b15b343c-dd8c-4dfd-bab0-f637c1a2361a -->

**A 20 mm hole is punched in mild steel 2 mm thick. The shear strength is 350 N/mm². Find the force.**

Force is measured in **newtons** (N). One newton is about the weight of a small orange. 1000 newtons make 1 **kilonewton** (kN).

$$\begin{aligned}
F &= \pi d \times t \times \tau &&\text{put the values in} \\
&= \pi \times 20 \times 2 \times 350 &&\text{multiply} \\
&= 43\,982 \text{ N} &&\text{divide by 1000} \\
&= \mathbf{44 \text{ kN}}
\end{aligned}$$

![The wall of the hole unrolled: a strip 62.8 mm long and 2 mm high, with an area of 126 mm².](images/sheet-ex1.svg)

That is about the weight of four small cars, for one small hole. A thicker sheet or a bigger hole needs more.

## What happens inside a bend
<!-- bite: b059f28a-68a7-48a9-a185-e5e4c89a16ef -->

Bend a thick eraser. The outside stretches, and the inside squeezes. Somewhere between them is a line that does neither.

> **The neutral line is the layer inside a bent sheet whose length does not change.**

![A bent sheet. The outside is stretched, the inside is squeezed, and the neutral line lies between them, a little nearer the inside.](images/sheet-neutral.svg)

So the length of the neutral line **is** the length of flat sheet that you need. In a sharp bend it is not in the middle. It moves towards the inside.

How far it lies from the inside face is written $K \times t$. The number $K$ is called the **K-factor**. It is usually between 0.33, for tight bends, and 0.5, for gentle ones. Shops find their own value by bending a test piece.

## The bend allowance
<!-- bite: b82f8882-61b1-4357-abee-d19ff87b3316 -->

The neutral line in the bend is part of a circle. Its radius is the inside radius $R$ plus $Kt$.

> **The bend allowance is the length of the neutral line in the bend: the flat length that the bend uses up.**

$$BA = \frac{\pi A}{180}\,(R + Kt)$$

- $A$ is the angle of the bend in degrees: how far you turned the sheet from flat.
- $R$ is the **inside** radius.
- $t$ is the thickness.

The flat length of the whole part is then:

$$\text{flat length} = \text{straight parts} + \text{bend allowances}$$

## Worked example 2: one bend
<!-- bite: 185dcb7f-c7a8-47b8-ab34-77c43c535a12 -->

**A sheet 2 mm thick is bent through 90° with an inside radius of 3 mm. $K = 0.4$. Find the bend allowance.**

$$\begin{aligned}
BA &= \frac{\pi A}{180}(R + Kt) &&\text{put the values in} \\
&= \frac{\pi \times 90}{180}(3 + 0.4 \times 2) &&\text{work out the bracket} \\
&= 1.571 \times 3.8 &&\text{multiply} \\
&= \mathbf{5.97 \text{ mm}}
\end{aligned}$$

![A quarter of a circle of radius 3.8 mm, with a length of 5.97 mm, inside a bend 2 mm thick.](images/sheet-ex2.svg)

## Worked example 3: an L bracket
<!-- bite: b1671848-7f18-490c-be9e-ec54a3f05c72 -->

**An L bracket is made with that bend. On the outside, its arms are 50 mm and 30 mm. How long is the flat strip?**

Each outside length includes the corner. The corner takes up $R + t = 3 + 2 = 5$ mm of each arm. Take that away to get the straight parts.

$$\begin{aligned}
\text{Straight parts} &= (50 - 5) + (30 - 5) &&\text{subtract} \\
&= 45 + 25 &&\text{add} \\
&= 70 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
\text{Flat length} &= \text{straight parts} + BA &&\text{put the values in} \\
&= 70 + 5.97 &&\text{add} \\
&= \mathbf{76.0 \text{ mm}}
\end{aligned}$$

![An L bracket with straight parts of 45 mm and 25 mm, and below it the flat strip of 45, 5.97 and 25 mm.](images/sheet-ex3.svg)

If you just add 50 and 30, you get 80. The bracket would come out 4 mm too long.

## Worked example 4: a channel with two bends
<!-- bite: 00bd1589-d1ff-4da1-9ae5-52d91c4c2bc9 -->

**A U-shaped channel is 60 mm wide and 40 mm high, both measured outside. The sheet is 1.5 mm thick, the inside radius is 1.5 mm, and $K = 0.4$. Find the flat width.**

Each corner takes up $1.5 + 1.5 = 3$ mm. The base touches two corners, and each side touches one.

$$\begin{aligned}
\text{Straight parts} &= (60 - 6) + 2(40 - 3) &&\text{work out the brackets} \\
&= 54 + 74 &&\text{add} \\
&= 128 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
BA &= \frac{\pi A}{180}(R + Kt) &&\text{put the values in} \\
&= \frac{\pi \times 90}{180}(1.5 + 0.6) &&\text{work it out} \\
&= 3.30 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
\text{Flat width} &= \text{straight parts} + 2 \times BA &&\text{put the values in} \\
&= 128 + 2 \times 3.30 &&\text{multiply, then add} \\
&= \mathbf{134.6 \text{ mm}}
\end{aligned}$$

![A U channel, and its flat strip in five parts: 37, 3.3, 54, 3.3 and 37 mm.](images/sheet-ex4.svg)

## Cracks and springback
<!-- bite: 0b4ac4d3-a3f3-4438-9664-a9b9f8454a9a -->

**Don't bend too sharply.** If the inside radius is too small, the outside stretches too far and cracks. For mild steel, keep the inside radius at least as big as the **thickness**. Harder metals need more. Bend **across** the direction in which the sheet was rolled, not along it, because it cracks less that way.

> **Springback is the small opening of a bend when the load is taken away.**

![Three stages: the sheet is bent past 90 degrees, the punch lifts, and the sheet springs back to 90 degrees.](images/sheet-spring.svg)

Bend a plastic ruler and let go. It goes back. Metal goes back a little too. So the worker bends it **past** the angle, for example to 92°, and it opens to 90°.

## Joining and finishing the edges
<!-- bite: 5294db6d-1e14-4d07-bbee-80957742239d -->

![Six edges in section: a hem, a wired edge, a grooved seam, a rivet, a spot weld and a soldered lap.](images/sheet-joints.svg)

- **Hem:** the edge is folded back on itself. It is no longer sharp, and it is stiffer.
- **Wired edge:** the edge is rolled round a wire, as at the top of a bucket.
- **Grooved seam:** two folded edges hook into each other and are pressed flat, as on the side of a tin.
- **Rivet:** a soft metal pin goes through both sheets, and its end is hammered or pulled flat.
- **Spot weld:** a strong electric current melts one small spot between two sheets. Car bodies have thousands of them.
- **Solder:** seals a seam against water.

## Sharp edges
<!-- bite: 2f986d9b-8567-4f1e-ad91-a6ccbe29cb32 -->

A fresh edge cuts like a razor, and it often has a sharp rough edge called a **burr**. Wear thick gloves when you carry sheet, file the burrs off, and keep your fingers away from the blade of the guillotine.

## Worked example 5: an open box
<!-- bite: cd7d2778-67af-45a9-a758-4041d2fdd53b -->

**An open tray is 200 mm long, 150 mm wide and 50 mm deep. The sheet is so thin that the bends can be ignored. Find the size of the flat sheet, what you cut from each corner, and the mass of the tray if the steel is 1 mm thick. (Steel: 7.85 g for each cm³.)**

Each side folds up 50 mm at both ends, so add 100 to the length and to the width. The blank is $\mathbf{300 \times 250 \text{ mm}}$. Cut a **50 mm square** from each corner.

$$\begin{aligned}
\text{Area} &= 300 \times 250 - 4 \times 50 \times 50 &&\text{multiply} \\
&= 75\,000 - 10\,000 &&\text{subtract} \\
&= 65\,000 \text{ mm}^2
\end{aligned}$$

At 1 mm thick, that is 65 000 mm³. There are 1000 mm³ in 1 cm³, so it is 65 cm³.

$$\begin{aligned}
\text{Mass} &= \text{volume} \times \text{density} &&\text{put the values in} \\
&= 65 \times 7.85 &&\text{multiply} \\
&= \mathbf{510 \text{ g}}
\end{aligned}$$

![The flat blank, 300 by 250 mm, with a 50 mm square cut from each corner and four fold lines, beside the folded tray.](images/sheet-ex5.svg)

## Surface modelling
<!-- bite: 3345b084-5d87-44c4-8894-84ac8979c305 -->

Now draw such shapes on a computer. **CAD** means computer-aided design. For a block, you use a **solid** model, which knows its inside. For a car door or a bottle, it is easier to draw only the **skin**.

> **A surface model describes a shape by its outer faces only. The faces have no thickness and no inside.**

**Think of it like this:** a solid model is a loaf of bread. A surface model is a balloon.

**Where the picture stops working.** Even a balloon's rubber has a thickness. A surface in CAD has none at all. You can't make it until you give it one, with a command called **thicken**.

| | Solid model | Surface model |
| :--- | :--- | :--- |
| Knows its mass | yes | no, until you thicken it |
| Good for | blocks, shafts, brackets | car bodies, bottles, phone covers |
| Can have holes in its skin | no | yes, so you must **stitch** the faces together |

## Four ways to make a surface
<!-- bite: 304f8105-5648-43d6-aefe-4a962b607adf -->

![Four surfaces: a line moved straight is extruded, a curve turned about an axis is revolved, a circle moved along a path is swept, and two shapes joined are lofted.](images/sheet-surfaces.svg)

- **Extrude:** move a line straight. A straight line gives a flat sheet, and a wavy one gives roofing sheet.
- **Revolve:** turn a curve about an axis. You get a bowl or a vase.
- **Sweep:** move a shape along a path. You get a bent pipe.
- **Loft:** join two or more different shapes smoothly. You get the piece of duct that goes from square to round.

CAD also has a special **sheet metal** tool. You give it the thickness, the inside radius and $K$, and draw the part bent. Then it **unfolds** the part and gives you the blank, with the same bend allowance that you worked out by hand.

## Check your understanding
<!-- bite: 1afd3dec-e7de-4461-b3e3-3b0c56246c56 -->

1. <!-- q: mcq id="954cea6d" -->
   Which sheet is thicker, 16 gauge or 20 gauge steel?

   - [x] 16 gauge
   - [ ] 20 gauge
   - [ ] They are the same
   - [ ] It depends on the colour

   <details><summary>Answer</summary>

   The gauge number runs backwards. 16 gauge is about 1.52 mm, and 20 gauge is about 0.91 mm.

   </details>

2. <!-- q: mcq id="6a54cb57" -->
   You cut a strip 80 mm long for an L bracket with outside arms of 50 mm and 30 mm. What is wrong with the finished bracket?

   - [ ] It is too short
   - [x] It is too long
   - [ ] It cracks
   - [ ] Nothing is wrong

   <details><summary>Answer</summary>

   Adding the two outside lengths counts the corner twice. The flat strip must be shorter than their sum.

   </details>

3. <!-- q: gap id="b693fca6" answers="outside;inside" -->
   In a bend, the ___ of the sheet is stretched, and the ___ is squeezed.

   <details><summary>Answer</summary>

   Outside, then inside. Between them is the neutral line, whose length doesn't change.

   </details>

4. <!-- q: open id="a869b12e" -->
   A worker bends a sheet to exactly 90° and takes it out of the machine. The bend measures 88°. What happened, and what should the worker do?

   <details><summary>Answer</summary>

   The sheet sprang back a little. It must be bent past 90°, to about 92°, so that it opens to 90°.

   </details>

5. <!-- q: mcq id="e65a51db" -->
   Which CAD command would you use for a vase?

   - [ ] Extrude
   - [ ] Loft between two squares
   - [x] Revolve
   - [ ] Thicken

   <details><summary>Answer</summary>

   A vase is one curve turned about its middle line.

   </details>

6. <!-- q: open id="bac9f12a" -->
   Why does a bucket have wire rolled into its top edge?

   <details><summary>Answer</summary>

   It hides the sharp edge, so nobody is cut, and it makes the rim stiff, so the bucket keeps its round shape.

   </details>

## Check your understanding: worked problems
<!-- bite: cfeee1ac-d637-478e-9fb0-7e4cad6547e9 -->

1. <!-- q: exact id="60a852be" answer="5.65" accept="5.65 mm;5.7" -->
   A sheet 1 mm thick is bent through 90° with an inside radius of 3.2 mm. $K = 0.4$. Find the bend allowance, to two decimal places, in mm.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   BA &= \frac{\pi A}{180}(R + Kt) &&\text{put the values in} \\
   &= \frac{\pi \times 90}{180}(3.2 + 0.4) &&\text{add} \\
   &= 1.571 \times 3.6 &&\text{multiply} \\
   &= \mathbf{5.65 \text{ mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="0eb0a3c2" answer="86" accept="86 mm;86.0" -->
   A part has straight parts of 40 mm and 36 mm, and two bends with an allowance of 5 mm each. How long is the flat strip, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Flat length} &= \text{straight parts} + \text{bend allowances} &&\text{put the values in} \\
   &= 40 + 36 + 2 \times 5 &&\text{work it out} \\
   &= \mathbf{86 \text{ mm}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="7ded527b" answer="24" accept="24 kN" -->
   A square hole, 20 mm on each side, is punched in aluminium 3 mm thick. The shear strength is 100 N/mm². Find the force in kN.

   <details><summary>Answer</summary>

   The distance round the square is $4 \times 20 = 80$ mm.

   $$\begin{aligned}
   F &= \text{distance round} \times t \times \tau &&\text{put the values in} \\
   &= 80 \times 3 \times 100 &&\text{multiply} \\
   &= 24\,000 \text{ N} &&\text{divide by 1000} \\
   &= \mathbf{24 \text{ kN}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="0d18e905" answer="560" accept="560 cm²;560 cm2" -->
   An open tray is 20 cm by 10 cm and 6 cm deep. It is folded from one sheet with a square cut from each corner. Find the area of the finished blank in cm².

   <details><summary>Answer</summary>

   The sheet is $20 + 12 = 32$ cm by $10 + 12 = 22$ cm.

   $$\begin{aligned}
   \text{Area} &= 32 \times 22 - 4 \times 6 \times 6 &&\text{multiply} \\
   &= 704 - 144 &&\text{subtract} \\
   &= \mathbf{560 \text{ cm}^2}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 8d652d77-c5cd-4020-9e6a-b7ac0b3b20f3 -->

1. <!-- card: id="8c6c901b" --> What is sheet metal?

   <details><summary>Answer</summary>

   Metal rolled into flat pieces, usually less than about 6 mm thick.

   </details>

2. <!-- card: id="3e7d4881" --> What is the neutral line of a bend?

   <details><summary>Answer</summary>

   The layer whose length does not change when the sheet is bent.

   </details>

3. <!-- card: id="f22f9829" --> State the formula for the bend allowance.

   <details><summary>Answer</summary>

   $BA = \dfrac{\pi A}{180}(R + Kt)$

   </details>

4. <!-- card: id="b8c62fc1" --> What force does a punch need?

   <details><summary>Answer</summary>

   The distance round the cut × the thickness × the shear strength.

   </details>

5. <!-- card: id="1905fba8" --> What is springback?

   <details><summary>Answer</summary>

   The small opening of a bend when the load is taken away.

   </details>

6. <!-- card: id="29fb1fb5" --> What is a hem?

   <details><summary>Answer</summary>

   An edge folded back on itself, so that it is stiff and not sharp.

   </details>

7. <!-- card: id="b585f9bb" --> What does a surface model leave out that a solid model has?

   <details><summary>Answer</summary>

   The thickness and the inside.

   </details>

8. <!-- card: id="4c3946c9" --> Name four ways to make a surface in CAD.

   <details><summary>Answer</summary>

   Extrude, revolve, sweep and loft.

   </details>

## Before moving on
<!-- bite: 733bcb22-c6c3-4278-a5e3-dc8d959f4205 -->

You are done when you can, with the lesson closed:

- [ ] List the five stages from flat sheet to finished part.
- [ ] Find the flat length of a part with one bend, and with two.
- [ ] Find the force to punch a hole.
- [ ] Sketch a hem, a wired edge and a grooved seam.
- [ ] Say what a surface model is, and name four ways to make one.

Guillotines, punches and razor-sharp edges are all in this lesson, and each of them can take a finger. **Next:** [[engineering-drawing-and-workshop-practice/07-workshop-safety|Workshop Safety]].

## Related
<!-- bite: 0eeb8103-bd56-49fc-8ff5-b234d5697334 -->

- [[engineering-drawing-and-workshop-practice/05-development-of-surfaces|Development of Surfaces]]: unfolding cylinders, cones and pyramids
- [[engineering-drawing-and-workshop-practice/11-oxy-acetylene-welding|Oxy-Acetylene Welding]]: joining sheet by melting its edges
- [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]]: solid models, and testing them on the computer

## About this lesson
<!-- bite: 81cd728c-b336-4a24-8cf1-e20092d32fdf -->

**Level:** Foundation. **Covers:** sheet metal thickness, tools, punching force, bend allowance, springback, seams, and surface modelling in CAD. **Sources:** the K-factor values and the bend allowance formula are on Wikipedia's page on bending and in the SolidWorks help pages, the gauge sizes are from the Manufacturers' Standard Gauge, and the clearance is from The Fabricator. The shear strengths are typical values, given in each question. Every answer is checked, and every picture drawn, by `scripts/diagrams/workshop.py`.
