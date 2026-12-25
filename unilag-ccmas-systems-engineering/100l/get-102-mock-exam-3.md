---
id: d60f0fa3-5029-4605-8140-9b78b104a376
kind: exam
minutes: 120
choose: 4
---

# GET 102 Mock Exam 3

This mock covers all of GET 102: design thinking; freehand and guided sketching; first and third angle projection; isometric projection; sections; conic sections; development of surfaces; solid modelling and simulation; the professional design packages; sheet metal and surface modelling; material selection; and rendering. Sit it closed book, on paper, in one go. You need a ruler, a compass, a protractor, set squares and a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working and your construction lines, because most of the marks are for them. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) What is this object?
<!-- q: open id="40fb7f3f" marks="8" -->

These views are in third angle, in 10 mm squares. (i) Draw the object in isometric. (ii) Find its volume. (8 marks)

![Front, top and right views in third angle.](../../engineering-drawing-and-workshop-practice/images/g102-3-views.svg)

<details><summary>Solution</summary>

**(i)** The box is 50 by 40 by 40 (1 mark). The front view is an L: the left 20 mm is 40 high, and the rest is 20 high (1 mark). The top view shows a notch in the right-hand end: 20 long and 20 wide, in the middle of the depth, and it goes right through (1 mark). Drawing (2 marks).

![The object in isometric: a tall block on the left, and a low part with a notch in its end.](../../engineering-drawing-and-workshop-practice/images/g102-3-iso.svg)

**(ii)**

$$\begin{aligned}
V &= \text{low part} + \text{tall part} - \text{notch} &&\text{put the sizes in, in cm} \\
&= (5 \times 4 \times 2) + (2 \times 4 \times 2) - (2 \times 2 \times 2) &&\text{multiply} \\
&= 40 + 16 - 8 &&\text{add and subtract} \\
&= \mathbf{48 \text{ cm}^3}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[engineering-drawing-and-workshop-practice/16-orthographic-projection|Orthographic Projection]] and [[engineering-drawing-and-workshop-practice/02-isometric-projection|Isometric Projection]].

</details>

### (b) Read the drawing
<!-- q: open id="66aecee8" marks="7" -->

(i) Where are the eye, the object and the plane in first angle and in third angle? (ii) Sketch both symbols. (iii) A drawing for a shaft says "⌀20 ± 0.01, ground, inspect every part". Name the three kinds of information in it. (7 marks)

<details><summary>Solution</summary>

**(i)** **First angle:** eye, **object**, plane (1 mark). **Third angle:** eye, **plane**, object (1 mark).

**(ii)** One mark each (2 marks).

![The first angle symbol with its circles on the right, and the third angle symbol with its circles on the left.](../../engineering-drawing-and-workshop-practice/images/ort-symbol.svg)

**(iii)** A size with its **tolerance** (1 mark), a **surface finish** (1 mark), and an **inspection** rule (1 mark).

**Revise:** [[engineering-drawing-and-workshop-practice/16-orthographic-projection|Orthographic Projection]] and [[engineering-design-and-prototyping/23-engineering-drawings-and-dfma|Engineering Drawings and DFMA]].

</details>

## Question 2

### (a) One focus, three curves
<!-- q: open id="e47c89d3" marks="7" -->

A focus is 60 mm from its directrix. (i) Define eccentricity. (ii) Find the distance from the focus to the vertex for $e = 0.5$, $e = 1$ and $e = 2$. (iii) Name each curve. (7 marks)

<details><summary>Solution</summary>

**(i)** The distance of a point on the curve from the **focus**, divided by its distance from the **directrix** (1 mark).

**(ii)** Let the vertex be $f$ from the focus, so it is $60 - f$ from the directrix.

$$\begin{aligned}
e &= \frac{f}{60 - f} &&\text{multiply both sides by (60 − f)} \\
e(60 - f) &= f &&\text{open the bracket, and add ef to both sides} \\
60e &= f(1 + e) &&\text{divide both sides by (1 + e)} \\
f &= \frac{60e}{1 + e}
\end{aligned}$$

This gives $\mathbf{20}$, $\mathbf{30}$ and $\mathbf{40}$ mm (4 marks).

![The three vertices, 20, 30 and 40 mm from the focus.](../../engineering-drawing-and-workshop-practice/images/g102-3-vertex.svg)

**(iii)** An **ellipse**, a **parabola** and a **hyperbola** (2 marks).

**Revise:** [[engineering-drawing-and-workshop-practice/04-conic-sections-in-drawing|Conic Sections in Drawing]].

</details>

### (b) A paint bucket
<!-- q: open id="b8ec6ac1" marks="8" -->

A bucket is 140 mm across at the top, 100 mm across at the bottom, and 21 mm high (it is for a toy shop). (i) What is a frustum? (ii) Find the two radii and the angle of the pattern for its side. (8 marks)

<details><summary>Solution</summary>

**(i)** A cone or pyramid with its **top cut off** by a plane parallel to its base (1 mark).

**(ii)** The radius shrinks from 70 to 50 mm, which is 20 mm:

$$\begin{aligned}
s &= \sqrt{20^2 + 21^2} &&\text{square, and add} \\
&= \sqrt{841} &&\text{take the root} \\
&= \mathbf{29 \text{ mm}}
\end{aligned}$$

This earns (2 marks). The full cone loses all 70 mm:

$$\begin{aligned}
L &= 29 \times \frac{70}{20} &&\text{multiply} \\
&= \mathbf{101.5 \text{ mm}}
\end{aligned}$$

This earns (2 marks). The inner radius is $101.5 - 29 = \mathbf{72.5}$ **mm** (1 mark).

$$\begin{aligned}
\theta &= \frac rL \times 360° &&\text{put the values in} \\
&= \frac{70}{101.5} \times 360° &&\text{multiply} \\
&= \mathbf{248.3°}
\end{aligned}$$

This earns (2 marks).

![A slice of a ring with radii of 72.5 and 101.5 mm.](../../engineering-drawing-and-workshop-practice/images/g102-3-bucket.svg)

**Revise:** [[engineering-drawing-and-workshop-practice/05-development-of-surfaces|Development of Surfaces]].

</details>

## Question 3

### (a) A wheel on its shaft
<!-- q: open id="f34e9ec4" marks="7" -->

A hub is 90 mm across and 50 mm long. A solid shaft 30 mm across passes through it. You draw a full section along the shaft. (i) What do you hatch, and what do you leave white? (ii) Find the hatched area. (iii) What is a half section, and when do you use one? (7 marks)

<details><summary>Solution</summary>

**(i)** Hatch the **hub**, above and below the shaft. Leave the **shaft** white, because shafts aren't cut lengthwise (2 marks).

**(ii)** Each piece of hub is $\frac{90 - 30}{2} = 30$ mm high.

$$\begin{aligned}
A &= 2 \times \text{height} \times \text{length} &&\text{put the values in} \\
&= 2 \times 30 \times 50 &&\text{multiply} \\
&= \mathbf{3000 \text{ mm}^2}
\end{aligned}$$

This earns (3 marks).

**(iii)** One **quarter** of the object is cut away, so half of the view shows the inside and half shows the outside (1 mark). Use it for a **symmetrical** object (1 mark).

**Revise:** [[engineering-drawing-and-workshop-practice/03-sectional-views|Sectional Views]].

</details>

### (b) A metal tray
<!-- q: open id="ddb7269e" marks="8" -->

A tray has a base of 200 mm by 120 mm and four walls 30 mm high. Leave out the thickness. (i) Find the size of the flat blank, and its area after the four corner squares are cut out. (ii) Four holes, each 10 mm across, are punched in it at once. The sheet is 1.5 mm thick, and its shear strength is 280 N/mm². Find the force. (iii) Why are the top edges folded over into a hem? (8 marks)

<details><summary>Solution</summary>

**(i)** $200 + 2 \times 30 = \mathbf{260}$ mm by $120 + 2 \times 30 = \mathbf{180}$ mm (2 marks).

$$\begin{aligned}
A &= \text{blank} - \text{corners} &&\text{put the sizes in} \\
&= 260 \times 180 - 4 \times 30 \times 30 &&\text{multiply} \\
&= 46\,800 - 3600 &&\text{subtract} \\
&= \mathbf{43\,200 \text{ mm}^2}
\end{aligned}$$

This earns (2 marks).

![The blank: 260 by 180 mm with a square of 30 mm cut from each corner.](../../engineering-drawing-and-workshop-practice/images/g102-3-tray.svg)

**(ii)**

$$\begin{aligned}
F &= 4 \times \pi d \times t \times \tau &&\text{put the values in} \\
&= 4 \times \pi \times 10 \times 1.5 \times 280 &&\text{multiply, and divide by 1000} \\
&= \mathbf{52.8 \text{ kN}}
\end{aligned}$$

This earns (3 marks).

**(iii)** So that the edge is **stiff** and doesn't **cut** anybody (1 mark).

**Revise:** [[engineering-drawing-and-workshop-practice/06-sheet-metal-and-surface-modelling|Sheet Metal and Surface Modelling]] and [[engineering-drawing-and-workshop-practice/05-development-of-surfaces|Development of Surfaces]].

</details>

## Question 4

### (a) A helmet
<!-- q: open id="14f1802b" marks="8" -->

(i) Explain the difference between a constraint and an objective, with an example of each for a motorcycle helmet. (ii) Three plastics are marked out of 10. The weights are safety 0.4, lightness 0.4 and cost 0.2. Find the scores and choose.

| Want | Weight | Plastic A | Plastic B | Plastic C |
| --- | --- | --- | --- | --- |
| Safety | 0.4 | 8 | 5 | 9 |
| Lightness | 0.4 | 6 | 9 | 4 |
| Cost | 0.2 | 7 | 8 | 5 |

(iii) Plastic B just fails the crash test in the standard. What do you do? (8 marks)

<details><summary>Solution</summary>

**(i)** A **constraint** is a must: "it passes the crash test" (1 mark). An **objective** is something you want more or less of: "as light as possible" (1 mark).

**(ii)**

$$\begin{aligned}
S_A &= 0.4 \times 8 + 0.4 \times 6 + 0.2 \times 7 &&\text{work it out} \\
&= \mathbf{7.0}
\end{aligned}$$

$$\begin{aligned}
S_B &= 0.4 \times 5 + 0.4 \times 9 + 0.2 \times 8 &&\text{work it out} \\
&= \mathbf{7.2}
\end{aligned}$$

$$\begin{aligned}
S_C &= 0.4 \times 9 + 0.4 \times 4 + 0.2 \times 5 &&\text{work it out} \\
&= \mathbf{6.2}
\end{aligned}$$

This earns (3 marks). By score, **B** wins (1 mark).

**(iii)** Throw **B** out: it fails a **must**, and no score can buy that back (1 mark). Choose **A**, the best of the rest (1 mark).

**Revise:** [[engineering-materials-and-the-environment/08-materials-selection-1|Materials Selection 1]].

</details>

### (b) Weight of a picture
<!-- q: open id="ed5214cf" marks="7" -->

(i) A part has a volume of 12 cm³. Its physical material is aluminium, 2.7 g/cm³, and its appearance is chrome. What mass does the package give? (ii) What is the difference between rasterising and ray tracing? (iii) A label is printed 50.8 mm wide at 600 dpi. How many pixels wide is it? (7 marks)

<details><summary>Solution</summary>

**(i)** $m = \rho V = 2.7 \times 12 = \mathbf{32.4}$ **g** (1 mark). The chrome changes only the look (1 mark).

**(ii)** **Rasterising** colours the triangles one after another, and is fast enough to follow your mouse (1 mark). **Ray tracing** follows rays of light as they bounce, so shadows and reflections come out right, but it is slow (1 mark).

**(iii)**

$$\begin{aligned}
\text{pixels} &= \frac{\text{size in mm}}{25.4} \times \text{dpi} &&\text{put the values in} \\
&= \frac{50.8}{25.4} \times 600 &&\text{divide} \\
&= 2 \times 600 &&\text{multiply} \\
&= \mathbf{1200}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[engineering-design-and-prototyping/45-rendering|Rendering]].

</details>

## Question 5

### (a) Keep it in the middle
<!-- q: open id="ff843429" marks="7" -->

(i) Explain extrude, revolve and fillet. (ii) What is design intent? A hole must stay in the middle of a plate whatever its width. How do you build that in? (iii) Name three things that a solid model can give you besides its picture. (7 marks)

<details><summary>Solution</summary>

**(i)** **Extrude** pushes a flat sketch out into a solid (1 mark). **Revolve** spins it round an axis (1 mark). A **fillet** rounds an edge (1 mark).

**(ii)** Building the model so that it changes the way the designer **means** it to (1 mark). Tie the hole to the **centre** of the plate, not to a distance from one edge (1 mark).

**(iii)** Any three (2 marks): flat drawings, the mass and the centre of gravity, a list of parts, a file for a 3D printer, tool paths, a simulation.

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (b) Which one, and at what scale?
<!-- q: open id="5145f5be" marks="8" -->

(i) What is special about Solid Edge, and about Fusion 360? (ii) Which file do you send to a laser cutter, to a 3D printer, and to an engineer with another 3D package? (iii) A wall is 7500 mm long, and there is 180 mm of space on the sheet. Which is the biggest scale that fits: 1:20, 1:50 or 1:100? (8 marks)

<details><summary>Solution</summary>

**(i)** **Solid Edge** has **synchronous technology**: you change a solid by pulling its faces, without a history (1 mark). **Fusion 360** has design, simulation and manufacture in **one** program, with its files in the **cloud** (1 mark).

**(ii)** **DXF**, **STL** and **STEP** (3 marks).

**(iii)** At 1:20:

$$\begin{aligned}
\text{length on paper} &= \frac{\text{real length}}{\text{scale number}} &&\text{put the values in} \\
&= \frac{7500}{20} &&\text{divide} \\
&= 375 \text{ mm}
\end{aligned}$$

That is too long. At 1:50 it is $\frac{7500}{50} = 150$ mm, which fits. So use $\mathbf{1:50}$ (3 marks).

**Revise:** [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]].

</details>

## Question 6

### (a) The empty clinic
<!-- q: open id="d71c90cd" marks="7" -->

A clinic built a new waiting room, but the patients still stand outside. The manager wants to buy more chairs. (i) Which stage of design thinking did the manager skip? (ii) Say how you would carry out that stage. (iii) Suggest one cheap prototype, and say how you would test it. (7 marks)

<details><summary>Solution</summary>

**(i)** **Empathise** (1 mark).

**(ii)** Watch the patients for a morning, and ask why they stand (1 mark). Try waiting there yourself (1 mark). Perhaps the room is hot, or they can't hear their names from inside (1 mark).

**(iii)** For example, put up a **hand-written board** with the next numbers, or open one more window, for one day (2 marks). Count how many people sit inside before and after (1 mark).

**Revise:** [[engineering-design-and-prototyping/40-design-thinking|Design Thinking]].

</details>

### (b) A cup by hand and by compass
<!-- q: open id="af176dad" marks="8" -->

(i) Describe how you sketch a cup, starting with light lines. (ii) The top of the cup is a circle 80 mm across. You draw it in isometric with the four-centre method. Find both compass radii. (iii) Which pencil do you use for the light lines, and which for the outline? (8 marks)

<details><summary>Solution</summary>

**(i)** Draw a light upright **box** or centre line that fits the cup (1 mark). Sketch an **ellipse** for the rim and a flatter part of one for the base, each in its own light rectangle (1 mark). Join their sides, add the handle, darken the outline and rub out the rest (1 mark).

**(ii)**

$$\begin{aligned}
R &= D\cos30° &&\text{put the values in} \\
&= 80 \times 0.866 &&\text{multiply} \\
&= \mathbf{69.3 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
r &= \frac R3 &&\text{put R in} \\
&= \frac{69.3}{3} &&\text{divide} \\
&= \mathbf{23.1 \text{ mm}}
\end{aligned}$$

This earns (3 marks).

**(iii)** **2H** for the light lines (1 mark), and **HB** for the outline (1 mark).

**Revise:** [[engineering-drawing-and-workshop-practice/01-freehand-and-guided-sketching|Freehand and Guided Sketching]] and [[engineering-drawing-and-workshop-practice/02-isometric-projection|Isometric Projection]].

</details>

## About this mock exam

We hold no past paper for GET 102, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/get102_mocks.py`.
