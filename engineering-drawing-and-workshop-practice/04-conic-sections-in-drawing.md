---
id: fe9f060b-c7e2-4aa0-9f6f-0227a803a99d
---

# Conic Sections in Drawing

**Slice a cone in four different ways and you get four curves: a circle, an ellipse, a parabola and a hyperbola.**

## Before you start
<!-- bite: c3b06e51-3c10-4406-90bc-121bc37430eb -->

- You know what a cutting plane is: [[engineering-drawing-and-workshop-practice/03-sectional-views|Sectional Views]].
- You can use a ruler, a compass and a protractor.
- You can square a number and take a square root.

**What you will be able to do after this lesson:**

1. Say which cut of a cone gives which curve.
2. Draw an ellipse in two ways, a parabola in two ways, and a hyperbola.
3. Use the eccentricity to know the curve.
4. Check any point of your drawing with a short sum.

## What a conic section is
<!-- bite: b6f177a7-ffbb-4a36-afd3-580ce4711cea -->

Take a cone, such as a party hat or a pointed heap of garri. Now cut it with a flat blade.

> **A conic section, also known as a conic, is a curve in which a plane cuts a cone.**

Tilt the blade a little more each time:

1. **Level** → a **circle**.
2. **Tilted, but less steep than the cone's side** → an **ellipse**.
3. **Exactly parallel to the cone's side** → a **parabola**.
4. **Steeper than the side** → a **hyperbola**.

![Four cones, each cut by a plane at a steeper angle, with the curve that comes out below it.](images/con-cuts.svg)

Engineers meet them everywhere: a pipe cut at a slant is an ellipse, a satellite dish is a parabola, and the shape of a cooling tower comes from a hyperbola.

## Worked example 1: which curve is it?
<!-- bite: 835d182f-c453-42ea-a808-cc4bbfd61093 -->

**A cone's side makes 60° with its base. A plane cuts it at (i) 0°, (ii) 35°, (iii) 60°, (iv) 80° to the base, without passing through the tip. Name each curve.**

Compare each angle with 60°:

- (i) 0° is level: a **circle**.
- (ii) 35° is less than 60°: an **ellipse**.
- (iii) 60° equals 60°, so it is parallel to the side: a **parabola**.
- (iv) 80° is more than 60°: a **hyperbola**.

![The cone from the side, with the four cuts marked by their angles.](images/con-ex1.svg)

## The parts of an ellipse
<!-- bite: 03f5ee97-149d-4366-9bbe-ac40978847ea -->

> **An ellipse is the path of a point that moves so that the sum of its distances from two fixed points stays the same.**

- The two fixed points are the **foci**. One of them is a **focus**.
- The **major axis** is the longest width. Half of it is $a$.
- The **minor axis** is the shortest width. Half of it is $b$.

![An ellipse with its two axes, its two foci, and a point joined to both foci.](images/con-ellipse.svg)

Each focus is on the major axis, at a distance $c$ from the centre:

$$c = \sqrt{a^2 - b^2}$$

## Ellipse 1: two pins and a string
<!-- bite: d0aefc19-9017-4fa7-92b0-b590c62472cd -->

Push a pin into each focus. Tie a string between them. Pull it tight with a pencil, and go round. That's the definition itself, with nails! Carpenters and gardeners use it for tables and flower beds.

At the end of the major axis, the string goes to one focus and back past the other. That makes its length

$$\text{string} = 2a$$

![Two pins, a tight string and a pencil that draws the ellipse.](images/con-string.svg)

## Worked example 2: an oval table
<!-- bite: e40cfd87-b7bb-4450-ba02-a9e91ec71588 -->

**A carpenter wants an oval table 120 cm long and 80 cm wide. Where do the pins go, and how long is the string between them?**

$a = 60$ and $b = 40$.

$$\begin{aligned}
c &= \sqrt{a^2 - b^2} &&\text{put the values in} \\
&= \sqrt{3600 - 1600} &&\text{subtract, and take the root} \\
&= \mathbf{44.7 \text{ cm}}
\end{aligned}$$

$$\begin{aligned}
\text{string} &= 2a &&\text{put a in} \\
&= 2 \times 60 &&\text{multiply} \\
&= \mathbf{120 \text{ cm}}
\end{aligned}$$

![The table with pins 44.7 cm on each side of its middle, and a string of 120 cm.](images/con-ex2.svg)

## Ellipse 2: two circles
<!-- bite: 47113985-6ceb-477b-8058-ef2267ff9865 -->

On paper, this one is neater. It is the **concentric circles** method. **Concentric** means "with the same centre".

1. Draw a circle on the major axis (radius $a$), and one on the minor axis (radius $b$).
2. Draw lines through the centre every 30°. They cut both circles.
3. From each point on the **big** circle, draw an **upright** line.
4. From the point on the **small** circle, on the same line, draw a **level** line.
5. Where they meet is a point of the ellipse. Join all 12 with a smooth curve.

![Two circles, 12 lines, and one point built from an upright line and a level line.](images/con-circles.svg)

So a point has $x = a\cos\theta$ and $y = b\sin\theta$, where $\theta$ is the angle of the line.

## Worked example 3: one point of the ellipse
<!-- bite: 79866b3c-e0e5-4c52-9a51-5905ff083541 -->

**In an ellipse with $a = 60$ mm and $b = 40$ mm, find the point on the 30° line, and check it.**

$$\begin{aligned}
x &= a\cos\theta &&\text{put the values in} \\
&= 60\cos30° &&\text{work it out} \\
&= \mathbf{52.0 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
y &= b\sin\theta &&\text{put the values in} \\
&= 40\sin30° &&\text{work it out} \\
&= \mathbf{20 \text{ mm}}
\end{aligned}$$

**Check.** Every point of an ellipse fits $\frac{x^2}{a^2} + \frac{y^2}{b^2} = 1$:

$$\begin{aligned}
\frac{x^2}{a^2} + \frac{y^2}{b^2} &= \frac{52.0^2}{60^2} + \frac{20^2}{40^2} &&\text{work each one out} \\
&= 0.75 + 0.25 &&\text{add} \\
&= \mathbf{1}
\end{aligned}$$

![The point 52.0 across and 20 up on the ellipse.](images/con-ex3.svg)

## A parabola in a box
<!-- bite: cf16ff7f-6330-4a0a-92a0-2a875783437f -->

A ball that you throw follows a parabola. To draw one with a given width and height, use the **rectangle method**.

1. Draw the box. The top of the curve is the middle of its top side. This is the **vertex**.
2. Divide each half of the **top** into 4 equal parts, numbered 1 to 4 from the vertex.
3. Divide each upright **side** into 4 parts too, numbered from the top.
4. From the points on the top, draw upright lines.
5. From the **vertex**, draw a line to each point on the side.
6. Line 1 meets line 1, line 2 meets line 2, and so on. Join the points.

![The box, the numbered points on the top and the sides, and the parabola through the crossings.](images/con-parabola.svg)

If the vertex is at the top, a point that is $x$ to the side has dropped by

$$d = h\left(\frac xw\right)^2$$

$h$ is the height of the box, and $w$ is **half** its width.

## Worked example 4: an arch
<!-- bite: 08d44cab-411f-413b-a9f2-fed37a0307ee -->

**An arch is a parabola 120 mm wide and 64 mm high. How far has it dropped at 15, 30, 45 and 60 mm from the middle?**

Half the width is $w = 60$. For $x = 15$:

$$\begin{aligned}
d &= h\left(\frac xw\right)^2 &&\text{put the values in} \\
&= 64\left(\frac{15}{60}\right)^2 &&\text{square the fraction} \\
&= 64 \times 0.0625 &&\text{multiply} \\
&= \mathbf{4 \text{ mm}}
\end{aligned}$$

The others go the same way:

| $x$ (mm) | $\left(\frac{x}{60}\right)^2$ | drop $d$ (mm) | height left (mm) |
| --- | --- | --- | --- |
| 15 | 0.0625 | 4 | 60 |
| 30 | 0.25 | 16 | 48 |
| 45 | 0.5625 | 36 | 28 |
| 60 | 1 | 64 | 0 |

![The arch with its drops of 4, 16, 36 and 64 mm.](images/con-ex4.svg)

The drops grow as 1, 4, 9, 16. That pattern is how you spot a parabola.

## One rule for all of them
<!-- bite: 0bf6e42a-6922-4553-8bb5-823af4a3da6b -->

There is one more way to draw them, and it covers all three.

> **A conic is the path of a point whose distance from a fixed point (the focus) is always the same number of times its distance from a fixed line (the directrix). That number is the eccentricity, $e$.**

$$e = \frac{\text{distance to the focus}}{\text{distance to the directrix}}$$

- $e < 1$ → **ellipse**
- $e = 1$ → **parabola**
- $e > 1$ → **hyperbola**

![One focus and one directrix, with three curves for e of two thirds, 1 and 1.5.](images/con-ecc.svg)

A small way to remember it: **e**llipse falls short of 1, and **hyper** means "too much".

## Worked example 5: the vertex
<!-- bite: 69f4a44c-c24c-4b2c-b13d-a333230bfb8a -->

**The focus is 50 mm from the directrix. Where does the curve cross the line between them, if (i) $e = 1$, (ii) $e = \frac23$, (iii) $e = \frac32$?**

Call the distance from the focus $f$. Then the distance from the directrix is $50 - f$:

$$\begin{aligned}
e &= \frac{f}{50 - f} &&\text{multiply both sides by (50 − f)} \\
e(50 - f) &= f &&\text{open the bracket} \\
50e - ef &= f &&\text{add ef to both sides} \\
50e &= f + ef &&\text{take f out} \\
50e &= f(1 + e) &&\text{divide both sides by (1 + e)} \\
f &= \frac{50e}{1 + e}
\end{aligned}$$

(i)

$$\begin{aligned}
f &= \frac{50e}{1 + e} &&\text{put e = 1 in} \\
&= \frac{50}{2} &&\text{divide} \\
&= \mathbf{25 \text{ mm}}
\end{aligned}$$

(ii)

$$\begin{aligned}
f &= \frac{50e}{1 + e} &&\text{put e = ⅔ in} \\
&= \frac{33.33}{1.667} &&\text{divide} \\
&= \mathbf{20 \text{ mm}}
\end{aligned}$$

(iii)

$$\begin{aligned}
f &= \frac{50e}{1 + e} &&\text{put e = 1.5 in} \\
&= \frac{75}{2.5} &&\text{divide} \\
&= \mathbf{30 \text{ mm}}
\end{aligned}$$

![The three vertices, at 25, 20 and 30 mm from the focus.](images/con-ex5.svg)

## Drawing any conic from its eccentricity
<!-- bite: f6ef1fa9-87ed-4d82-bd5a-e65bf067fb90 -->

1. Draw the directrix, and the axis at right angles to it. Mark the focus $F$ and the vertex.
2. Draw a line **parallel to the directrix**, at a distance $p$ from it.
3. Open the compass to $e \times p$. With its point on $F$, cut that line above and below the axis.
4. Repeat for more lines, and join the points.

![Lines parallel to the directrix, each cut by an arc from the focus.](images/con-focus.svg)

For a parabola the compass opens to exactly $p$. That is the easiest of all.

## A hyperbola from one point
<!-- bite: 7699dcc2-daf9-40e7-b4eb-21ee46e784a9 -->

A **rectangular hyperbola** has two straight lines at right angles that it comes closer and closer to, but never touches. They are its **asymptotes**. For every point on it,

$$xy = \text{the same number}$$

where $x$ and $y$ are the distances from the two asymptotes. When you squeeze a gas slowly, its pressure and volume follow this curve.

1. Draw the two asymptotes, and mark the given point $P$.
2. Through $P$ draw a level line and an upright line.
3. From the corner $O$, draw any slanting line. It cuts both of them.
4. From the cut on the **level** line go straight **down**. From the cut on the **upright** line go **level**. They meet on the curve.

![Slanting lines from the corner O give new points of the hyperbola through P.](images/con-hyper.svg)

## Worked example 6: more points
<!-- bite: 3a55bcf7-09fd-4d54-a959-ddbbef542bc8 -->

**A rectangular hyperbola passes through $P$, 20 mm from one asymptote and 45 mm from the other. Find $y$ when $x$ is 30 mm and 60 mm.**

The number is $20 \times 45 = 900$.

$$\begin{aligned}
xy &= 900 &&\text{divide both sides by x} \\
y &= \frac{900}{x} &&\text{put x = 30 in} \\
&= \frac{900}{30} &&\text{divide} \\
&= \mathbf{30 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
y &= \frac{900}{x} &&\text{put x = 60 in} \\
&= \frac{900}{60} &&\text{divide} \\
&= \mathbf{15 \text{ mm}}
\end{aligned}$$

![The curve through the points (20, 45), (30, 30) and (60, 15).](images/con-ex6.svg)

## Common pitfalls
<!-- bite: 3ea5d590-dd19-4db0-ab98-7f442877af02 -->

- **Joining the points with a ruler.** A conic has no straight pieces. Use a smooth hand or a French curve.
- **Mixing up the two circles.** Upright from the **big** one, level from the **small** one.
- **Using the whole width as $w$.** In the parabola sum, $w$ is half the width.
- **A string of the wrong length.** Between the pins it is $2a$, not $2c$.
- **Pointed ends.** An ellipse is round at the ends of its major axis.

## Check your understanding
<!-- bite: 8a33d89a-3b99-4f74-83d6-a2a984584785 -->

1. <!-- q: mcq id="3b05d6c5" -->
   A plane cuts a cone parallel to its sloping side. Which curve is it?

   - [ ] a circle
   - [ ] an ellipse
   - [x] a parabola
   - [ ] a hyperbola

   <details><summary>Answer</summary>

   Less steep than the side gives an ellipse, and steeper gives a hyperbola. Equal gives a parabola.

   </details>

2. <!-- q: mcq id="da554128" -->
   A conic has an eccentricity of 0.6. What is it?

   - [x] an ellipse
   - [ ] a parabola
   - [ ] a hyperbola
   - [ ] a straight line

   <details><summary>Answer</summary>

   $e$ is less than 1.

   </details>

3. <!-- q: gap id="54ceeae4" answers="foci;same" -->
   For every point of an ellipse, the sum of its distances from the two ___ is always the ___.

   <details><summary>Answer</summary>

   That is why two pins and a string draw it.

   </details>

4. <!-- q: mcq id="abd3024d" -->
   In the concentric circles method, from which circle do you draw the upright lines?

   - [x] the big one
   - [ ] the small one
   - [ ] both
   - [ ] neither

   <details><summary>Answer</summary>

   The big circle gives $x$, and the small one gives $y$.

   </details>

5. <!-- q: open id="2057442b" -->
   Define a conic by its focus and directrix.

   <details><summary>Answer</summary>

   It is the path of a point whose distance from a fixed point, the focus, is always the same number of times its distance from a fixed line, the directrix. That number is the eccentricity: less than 1 for an ellipse, 1 for a parabola, and more than 1 for a hyperbola.

   </details>

6. <!-- q: open id="11d31300" -->
   Name one place where an engineer meets each of these: an ellipse, a parabola and a hyperbola.

   <details><summary>Answer</summary>

   For example: an ellipse is the opening of a pipe cut at a slant; a parabola is a satellite dish, a headlamp mirror or an arch; a hyperbola is the side of a cooling tower, or the pressure–volume curve of a gas.

   </details>

## Check your understanding: worked problems
<!-- bite: 5551bc52-bacf-427c-953f-f73932b21e0d -->

1. <!-- q: exact id="03cbd06b" answer="30" -->
   An ellipse is 100 mm long and 80 mm wide. How far is each focus from the centre, in mm?

   <details><summary>Answer</summary>

   $a = 50$ and $b = 40$.

   $$\begin{aligned}
   c &= \sqrt{a^2 - b^2} &&\text{put the values in} \\
   &= \sqrt{2500 - 1600} &&\text{subtract} \\
   &= \sqrt{900} &&\text{take the root} \\
   &= \mathbf{30 \text{ mm}}
   \end{aligned}$$

   </details>

2. <!-- q: sketch id="80cb5ad6" -->
   Draw an ellipse 100 mm long and 60 mm wide with the concentric circles method, using lines every 30°.

   <details><summary>Answer</summary>

   ![Two circles of 50 and 30 mm radius, 12 lines, and the ellipse.](images/con-q2.svg)

   What to check:

   - The circles have radii of 50 and 30 mm.
   - There are 12 points, and one of them is 43.3 mm across and 15 mm up.
   - The curve is smooth and round at its ends.

   </details>

3. <!-- q: exact id="047a51a9" answer="18" -->
   A parabola 80 mm wide has its vertex at the top, and drops 32 mm at its ends. How far has it dropped 30 mm from the middle, in mm?

   <details><summary>Answer</summary>

   Half the width is $w = 40$.

   $$\begin{aligned}
   d &= h\left(\frac xw\right)^2 &&\text{put the values in} \\
   &= 32\left(\frac{30}{40}\right)^2 &&\text{square the fraction} \\
   &= 32 \times 0.5625 &&\text{multiply} \\
   &= \mathbf{18 \text{ mm}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="ccb8a36d" answer="24" -->
   A focus is 40 mm from its directrix, and $e = 1.5$. How far is the vertex from the focus, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   e &= \frac{f}{40 - f} &&\text{multiply both sides by (40 − f)} \\
   1.5(40 - f) &= f &&\text{open the bracket} \\
   60 - 1.5f &= f &&\text{add 1.5f to both sides} \\
   60 &= 2.5f &&\text{divide both sides by 2.5} \\
   f &= \mathbf{24 \text{ mm}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="549f4ff5" answer="12" -->
   A rectangular hyperbola passes through a point 15 mm and 40 mm from its asymptotes. How far is it from the second one when it is 50 mm from the first, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   xy &= 15 \times 40 &&\text{multiply} \\
   xy &= 600 &&\text{divide both sides by x} \\
   y &= \frac{600}{x} &&\text{put x = 50 in} \\
   &= \frac{600}{50} &&\text{divide} \\
   &= \mathbf{12 \text{ mm}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 5929804f-b718-43c3-a834-21516181420b -->

1. <!-- card: id="05b37505" --> What is a conic section?

   <details><summary>Answer</summary>

   A curve in which a plane cuts a cone.

   </details>

2. <!-- card: id="7c9a1abd" --> Which cut gives a parabola?

   <details><summary>Answer</summary>

   One exactly parallel to the cone's side.

   </details>

3. <!-- card: id="eaf1a6b9" --> Define an ellipse by its foci.

   <details><summary>Answer</summary>

   The path of a point whose distances from two fixed points always add up to the same number.

   </details>

4. <!-- card: id="8f17c0fb" --> How far are the foci from the centre of an ellipse?

   <details><summary>Answer</summary>

   $c = \sqrt{a^2 - b^2}$.

   </details>

5. <!-- card: id="aa83f80a" --> How long is the string between the pins?

   <details><summary>Answer</summary>

   $2a$, the length of the major axis.

   </details>

6. <!-- card: id="0b1a678c" --> What is eccentricity?

   <details><summary>Answer</summary>

   The distance to the focus divided by the distance to the directrix.

   </details>

7. <!-- card: id="d05746b7" --> e for an ellipse, a parabola and a hyperbola?

   <details><summary>Answer</summary>

   Less than 1, equal to 1, and more than 1.

   </details>

8. <!-- card: id="7cee2210" --> What is an asymptote?

   <details><summary>Answer</summary>

   A straight line that a curve comes closer and closer to, but never touches.

   </details>

## Before moving on
<!-- bite: 863488b1-9611-4f93-bf54-ff75dfe41ec2 -->

You are done when you can, with the lesson closed:

- [ ] Draw an ellipse with two circles.
- [ ] Draw a parabola in a box.
- [ ] Draw a parabola from a focus and a directrix.
- [ ] Name a curve from its eccentricity.

You can now cut a cone. The next question comes from the man who makes funnels: how do you **unroll** one, so that it can be cut from a flat sheet? **Next:** [[engineering-drawing-and-workshop-practice/05-development-of-surfaces|Development of Surfaces]].

## Related
<!-- bite: 7a92b6e5-8312-4b94-9abf-cf4098aa9cd2 -->

- [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]]: the equations of the same curves

## About this lesson
<!-- bite: 16f47f2e-4c46-424a-ab43-aa71ff96a48c -->

**Level:** Foundation. **Covers:** the four cuts of a cone; the ellipse by string and by concentric circles; the parabola by the rectangle method; eccentricity with a focus and a directrix; and the rectangular hyperbola. Every point is worked out again, and every picture drawn, by `scripts/diagrams/engineering_drawing.py`.
