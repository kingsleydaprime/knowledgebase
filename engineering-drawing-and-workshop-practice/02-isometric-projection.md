---
id: e2227783-5548-43a7-a79a-67080ba80c17
---

# Isometric Projection

**An isometric drawing shows three sides of an object at once, and you can still measure along its edges with a ruler.**

## Before you start
<!-- bite: 5a9fa91c-63dc-4404-b7f5-9400cde22feb -->

- You can sketch in isometric with a light box: [[engineering-drawing-and-workshop-practice/01-freehand-and-guided-sketching|Freehand and Guided Sketching]].
- You can read front, top and side views: [[engineering-drawing-and-workshop-practice/16-orthographic-projection|Orthographic Projection]].
- You need a 30°/60° set square and a compass.

**What you will be able to do after this lesson:**

1. Explain what isometric means, and the isometric scale.
2. Draw blocks, steps and slopes in isometric.
3. Draw a circle in isometric with a compass.
4. Turn three flat views into one isometric drawing.

## What isometric projection is
<!-- bite: 2f7568c7-a0c2-4eb2-b1c6-4fde24cbd76c -->

Hold a cube so that one corner points straight at your eye. You see three faces, all equally big. The three edges that meet at that corner look equally long too.

> **Isometric projection is a pictorial view in which the object is turned so that its three main directions are equally foreshortened, and make angles of 120° with one another.**

Relax, there are only two hard words here:

1. **Isometric** comes from Greek words for "equal measure".
2. **Foreshortened** means that it looks shorter because it leans away from you, like a ruler that you tilt.

![A cube with a corner facing you: three equal faces, and three edges 120 degrees apart.](images/iso-cube.svg)

One edge is upright. The other two lean at $120° - 90° = \mathbf{30°}$ to the level line. That is why your 30° set square is all you need.

## Isometric lines
<!-- bite: ca6bde41-a52a-40f2-ae64-92e2c0db930a -->

> **The isometric axes are the three directions of the object's main edges. A line along one of them is an isometric line.**

- **You can measure along isometric lines.**
- **You can't measure along any other line.** It comes out too long or too short.

![An isometric cube of 40 mm. Its edges are true, but one diagonal of the top is 69.3 mm and the other is 40 mm.](images/iso-lines.svg)

See the top of the cube. In real life its two diagonals are equal, 56.6 mm. In the drawing, one is 69.3 mm and the other is 40 mm. Trust only the axes.

## Projection or drawing?
<!-- bite: 25f2c8d7-59ae-405d-b82d-c6d395d8f8a6 -->

When an edge really leans away from you, it looks shorter. In isometric it shrinks to about **82%**:

$$\text{isometric length} = 0.816 \times \text{true length}$$

![A 100 mm ruler level with the paper, and the same ruler turned to an isometric axis: 81.6 mm.](images/iso-scale.svg)

1. **An isometric projection** uses this shorter **isometric scale**.
2. **An isometric drawing** doesn't bother. It uses the **true** lengths.

The drawing is the same picture, only about 22% bigger. Since it is easier, almost everybody uses it.

Where does 0.816 come from? $\dfrac{\cos 45°}{\cos 30°} = \dfrac{0.7071}{0.8660} = 0.816$. The square top of the cube has a diagonal at 45°. In the picture the same line is at 30°, and it is the one that isn't shortened.

## Worked example 1: a matchbox
<!-- bite: 698f9f06-0d4d-4b2f-8737-639bb31346eb -->

**A box is 60 mm wide, 40 mm deep and 30 mm high. How long are its edges (i) in an isometric drawing, (ii) in an isometric projection?**

(i) In a drawing they are true: **60, 40 and 30 mm**.

(ii) In a projection each one is multiplied by 0.816:

$$\begin{aligned}
\text{width} &= 0.816 \times 60 &&\text{multiply} \\
&= \mathbf{49.0 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{depth} &= 0.816 \times 40 &&\text{multiply} \\
&= \mathbf{32.6 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{height} &= 0.816 \times 30 &&\text{multiply} \\
&= \mathbf{24.5 \text{ mm}}
\end{aligned}$$

![The box twice: true lengths on the left, and the smaller projection on the right.](images/iso-ex1.svg)

## How to draw it
<!-- bite: 068ffeb0-2799-42ed-b93e-482f7d81ff05 -->

1. Draw a faint level line, and mark the front corner on it.
2. From that corner draw an upright line, and one line at 30° on each side.
3. Mark the **width** along one 30° line, the **depth** along the other, and the **height** up.
4. Through each mark, draw lines parallel to the axes until the box closes.
5. Cut pieces off the box, and darken the edges that can be seen.

![Five steps from the level line to a finished box.](images/iso-steps.svg)

Hidden edges are normally **left out** in isometric.

## Worked example 2: an L-shaped bracket
<!-- bite: 7e563a9e-4f8f-45d6-aee4-f479eda74138 -->

**A bracket is 60 mm wide, 40 mm deep and 50 mm high. Its floor is 10 mm thick, and its upright wall, on the left, is 20 mm thick. Draw it, and find its volume.**

1. Draw the box: 60 along one axis, 40 along the other, 50 up.
2. On the front face, mark 20 mm along the top and 10 mm up the right-hand edge.
3. Draw the L on the front face with lines parallel to the axes.
4. Take the same lines back 40 mm.

$$\begin{aligned}
V &= \text{floor} + \text{wall above it} &&\text{put the sizes in, in cm} \\
&= (6 \times 4 \times 1) + (2 \times 4 \times 4) &&\text{multiply} \\
&= 24 + 32 &&\text{add} \\
&= \mathbf{56 \text{ cm}^3}
\end{aligned}$$

![The bracket inside its box, with its sizes.](images/iso-ex2.svg)

## A sloping edge
<!-- bite: f2b67be0-6471-4701-a894-c8dccd7ad930 -->

A sloping edge isn't parallel to an axis, so you can't measure it, and you can't use its angle. Do this instead:

> **Find both ends of the line by measuring along the axes. Then join them.**

![A slope whose two ends are found on the box and then joined.](images/iso-slope.svg)

## Worked example 3: a wedge
<!-- bite: 69638b59-6749-4b07-9cff-c62cd2872806 -->

**A ramp is 60 mm wide at the bottom, 40 mm deep and 30 mm high at its left end. It slopes down to nothing at its right end. (i) Where are the ends of the slope? (ii) How long is the slope really? (iii) How long is it in the drawing?**

(i) The top end is 30 mm up the left upright edge. The bottom end is 60 mm along the bottom. Join them.

(ii) It is the long side of a right-angled triangle:

$$\begin{aligned}
L &= \sqrt{60^2 + 30^2} &&\text{square, and add} \\
&= \sqrt{4500} &&\text{take the root} \\
&= \mathbf{67.1 \text{ mm}}
\end{aligned}$$

(iii) In the drawing, the bottom end is $60\cos30° = 52.0$ mm to the right, and $60\sin30° = 30$ mm lower than the corner. The top end is 30 mm above the corner, so the fall is 60 mm:

$$\begin{aligned}
L &= \sqrt{52.0^2 + 60^2} &&\text{square, and add} \\
&= \sqrt{6304} &&\text{take the root} \\
&= \mathbf{79.4 \text{ mm}}
\end{aligned}$$

![The wedge, with a real slope of 67.1 mm drawn 79.4 mm long.](images/iso-ex3.svg)

So never measure a slope from an isometric drawing. Here it would be 12 mm wrong.

## A circle in isometric
<!-- bite: 198f6cf1-448d-41f7-b3d0-77cdf4e8e2b4 -->

A circle on an isometric face becomes an **ellipse**. The square round it becomes a **rhombus**, which is a pushed-over square with four equal sides.

A real ellipse has no centre for a compass. But four arcs come very close:

1. Draw the rhombus. Its sides equal the diameter $D$.
2. Mark the middle of each side.
3. The two **wide** corners are centres 1 and 2. Join each one to the middles of the two sides **opposite** it.
4. Those lines cross at centres 3 and 4.
5. From 1 and 2 draw the two **big** arcs. From 3 and 4 draw the two **small** arcs. They meet at the middles of the sides.

![Four steps: the rhombus, the lines from the wide corners, the big arcs and the small arcs.](images/iso-circle.svg)

This is called the **four-centre method**. It works on all three faces.

## Worked example 4: the arcs for a 60 mm circle
<!-- bite: f5518d31-0bdf-43ae-8c70-0fb4a5b86ca0 -->

**Find the two compass radii for a circle 60 mm across.**

A wide corner and the middle of an opposite side make a right-angled triangle, in which $D$ is the long side and half of $D$ is the short one. So the big radius is

$$\begin{aligned}
R &= D\cos30° &&\text{put the values in} \\
&= 60 \times 0.866 &&\text{multiply} \\
&= \mathbf{52.0 \text{ mm}}
\end{aligned}$$

The small centre is a third of the way back along that line, so the small radius is a third of $R$:

$$\begin{aligned}
r &= \frac R3 &&\text{put R in} \\
&= \frac{52.0}{3} &&\text{divide} \\
&= \mathbf{17.3 \text{ mm}}
\end{aligned}$$

![The rhombus with a big radius of 52.0 mm and a small one of 17.3 mm.](images/iso-ex4.svg)

You don't need to work these out to draw it. They are a good check of your compass.

## Worked example 5: from three views to one picture
<!-- bite: 28e47be0-fa05-4c96-95c7-898433bb1553 -->

**These views are in third angle, in 10 mm squares. Draw the object in isometric, and find its volume.**

![Front, top and right views in third angle of a block with a step and a slot.](images/iso-ex5.svg)

1. **Box:** the front is 60 wide and 40 high, and the top is 40 deep.
2. **Step:** in the front view the right 30 mm is only 20 high. Cut away $30 \times 40 \times 20$.
3. **Slot:** in the front view there is a gap 10 wide and 20 deep in the tall part. The top view shows it as two full lines right across, so it goes all the way back. Cut away $10 \times 40 \times 20$.

$$\begin{aligned}
V &= \text{box} - \text{step} - \text{slot} &&\text{put the sizes in, in cm} \\
&= (6 \times 4 \times 4) - (3 \times 4 \times 2) - (1 \times 4 \times 2) &&\text{multiply} \\
&= 96 - 24 - 8 &&\text{subtract} \\
&= \mathbf{64 \text{ cm}^3}
\end{aligned}$$

![The object in isometric: a tall part with a slot, and a step.](images/iso-ex5b.svg)

## Common pitfalls
<!-- bite: 98f51ee5-0ea0-48ad-8d26-5d062b03594b -->

- **Measuring a slope or a diagonal.** Only the three axes are true.
- **Using a real angle from the front view.** A 45° cut isn't 45° in isometric. Find its two ends.
- **Drawing a true circle on an isometric face.** It must be an ellipse that touches the middles of the four sides.
- **Mixing the two scales.** Use 0.816 on every edge, or on none.
- **Showing every hidden edge.** Leave them out. The picture is meant to be clear.

## Check your understanding
<!-- bite: 905e1ec6-084e-4e0b-ba79-2b4f37644474 -->

1. <!-- q: mcq id="3feedaa6" -->
   What angle do the two level directions of the object make with the level line on the paper?

   - [ ] 45°
   - [ ] 60°
   - [x] 30°
   - [ ] 120°

   <details><summary>Answer</summary>

   The axes are 120° apart, and one is upright: $120° - 90° = 30°$.

   </details>

2. <!-- q: mcq id="2373aa4a" -->
   Along which lines can you measure in an isometric drawing?

   - [ ] all lines
   - [x] only lines parallel to the three axes
   - [ ] only level lines
   - [ ] only sloping lines

   <details><summary>Answer</summary>

   Every other line is stretched or squeezed.

   </details>

3. <!-- q: gap id="d5af5027" answers="true;0.816" -->
   An isometric drawing uses the ___ length of each edge. An isometric projection multiplies it by ___.

   <details><summary>Answer</summary>

   The projection shows how much an edge shrinks when it leans away. The drawing leaves that out.

   </details>

4. <!-- q: mcq id="4bd9b42e" -->
   A circle on the top face of a cube is drawn in isometric. What does it look like?

   - [ ] a circle
   - [x] an ellipse
   - [ ] a rhombus
   - [ ] a parabola

   <details><summary>Answer</summary>

   The square round it becomes a rhombus, and the circle becomes an ellipse inside it.

   </details>

5. <!-- q: open id="4d088aa9" -->
   How do you draw a sloping edge in isometric?

   <details><summary>Answer</summary>

   Find each of its two ends by measuring along the isometric axes, usually on the light box. Then join the two ends. You don't measure its length or its angle.

   </details>

6. <!-- q: open id="0c8848c6" -->
   Give one advantage of isometric over orthographic views, and one disadvantage.

   <details><summary>Answer</summary>

   One picture shows three faces, so somebody without training can understand it. But angles and circles are out of shape, and the back and inside are not shown.

   </details>

## Check your understanding: worked problems
<!-- bite: 38be727c-5681-45a5-980e-a9c8127ba385 -->

1. <!-- q: exact id="576b4674" answer="40.8" sigfigs="3" -->
   An edge is 50 mm long. How long is it in an isometric **projection**, in mm? Use 0.816.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{isometric length} &= 0.816 \times \text{true length} &&\text{put the value in} \\
   &= 0.816 \times 50 &&\text{multiply} \\
   &= \mathbf{40.8 \text{ mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="71e65862" answer="34.641" sigfigs="3" -->
   You draw a circle 40 mm across with the four-centre method. What is the big radius $D\cos30°$, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   R &= D\cos30° &&\text{put the values in} \\
   &= 40 \times 0.866 &&\text{multiply} \\
   &= \mathbf{34.6 \text{ mm}}
   \end{aligned}$$

   The small one is a third of it: 11.5 mm.

   </details>

3. <!-- q: sketch id="a2f7ce7e" -->
   A block is 50 mm wide, 30 mm deep and 40 mm high. A piece 30 mm wide and 20 mm high is cut from its top right, all the way back. Draw it in isometric.

   <details><summary>Answer</summary>

   ![The block in isometric with a tall left part and a low step.](images/iso-q1.svg)

   What to check:

   - The level edges are at 30°.
   - The tall part is 20 wide, and the step is 30 wide and 20 high.
   - No hidden edges are shown.

   </details>

4. <!-- q: open id="1548a768" -->
   A ramp is 80 mm long at the bottom and 60 mm high at one end. How long is its slope really? Can you measure that length on the isometric drawing?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   L &= \sqrt{80^2 + 60^2} &&\text{square, and add} \\
   &= \sqrt{10\,000} &&\text{take the root} \\
   &= \mathbf{100 \text{ mm}}
   \end{aligned}$$

   No. The slope isn't parallel to an axis, so its length in the drawing is wrong. You mark its two ends and join them.

   </details>

5. <!-- q: exact id="9338eb5a" answer="46" -->
   A block is a box of 6 × 3 × 3 cm with a slot of 2 × 3 cm cut 1 cm deep, and a corner piece of 1 × 2 × 1 cm cut away. What volume is left, in cm³?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   V &= \text{box} - \text{slot} - \text{corner} &&\text{put the sizes in} \\
   &= (6 \times 3 \times 3) - (2 \times 3 \times 1) - (1 \times 2 \times 1) &&\text{multiply} \\
   &= 54 - 6 - 2 &&\text{subtract} \\
   &= \mathbf{46 \text{ cm}^3}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 4d667b1a-7c30-47d8-879c-088901a82678 -->

1. <!-- card: id="2e470865" --> What is isometric projection?

   <details><summary>Answer</summary>

   A pictorial view in which the object's three main directions are equally foreshortened, 120° apart.

   </details>

2. <!-- card: id="1d7279ca" --> What does "isometric" mean?

   <details><summary>Answer</summary>

   Equal measure.

   </details>

3. <!-- card: id="ccc12557" --> What are the isometric axes?

   <details><summary>Answer</summary>

   The three directions of the object's main edges: one upright, and two at 30° to the level line.

   </details>

4. <!-- card: id="2ef7a8e2" --> State the isometric scale.

   <details><summary>Answer</summary>

   Isometric length = 0.816 × true length.

   </details>

5. <!-- card: id="365ae982" --> Isometric drawing or projection: which uses true lengths?

   <details><summary>Answer</summary>

   The drawing.

   </details>

6. <!-- card: id="60aa40e1" --> How do you draw a sloping edge?

   <details><summary>Answer</summary>

   Find its two ends along the axes, then join them.

   </details>

7. <!-- card: id="abf5d1f4" --> What does a circle become in isometric?

   <details><summary>Answer</summary>

   An ellipse inside a rhombus.

   </details>

8. <!-- card: id="20dea57a" --> What are the radii in the four-centre method?

   <details><summary>Answer</summary>

   The big one is D cos 30°, and the small one is a third of it.

   </details>

## Before moving on
<!-- bite: 17c01ed1-bae4-4b11-81be-9e2e3720973e -->

You are done when you can, with the lesson closed:

- [ ] Draw a 60 × 40 × 30 box, and cut a step and a slope from it.
- [ ] Draw an isometric circle on the top, front and side faces.
- [ ] Turn three views of a simple block into one isometric drawing.

But neither the views nor the isometric shows what happens **inside** a pump or a bearing. For that we take a saw to it, on paper. **Next:** [[engineering-drawing-and-workshop-practice/03-sectional-views|Sectional Views]].

## Related
<!-- bite: 60029769-c3d1-41b4-b525-17f1060a053c -->

- [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]]: a program that gives you this view with one click

## About this lesson
<!-- bite: 1e19d061-1195-456a-8348-b2afeb95b7ef -->

**Level:** Foundation. **Covers:** isometric axes, the isometric scale, projection against drawing, boxes, steps, slopes, the four-centre ellipse, and isometric from three views. Every number is checked, and every picture drawn, by `scripts/diagrams/engineering_drawing.py`.
