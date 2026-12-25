---
id: 621523b7-5983-4a04-a00d-308c00951de0
---

# Development of Surfaces

**Cut a milk tin down its side, open it, and it becomes a flat rectangle: that rectangle is its development.**

## Before you start
<!-- bite: a7c5da07-82eb-4cea-af33-1d3175f55f4e -->

- You can read front and top views: [[engineering-drawing-and-workshop-practice/16-orthographic-projection|Orthographic Projection]].
- You know what a cone's side and a slanting cut are: [[engineering-drawing-and-workshop-practice/04-conic-sections-in-drawing|Conic Sections in Drawing]].
- You can find the long side of a right-angled triangle, and a circle's circumference, $\pi d$.

**What you will be able to do after this lesson:**

1. Choose the right method to unfold a shape.
2. Develop a box, a cylinder, a pyramid and a cone.
3. Develop a cylinder cut at a slant, and a bucket.
4. Add the extra strip for a seam.

## What a development is
<!-- bite: bb0a16fe-a411-4d81-bf3b-069804226861 -->

A tailor cuts flat cloth, and it becomes a round sleeve. A tinsmith cuts flat metal, and it becomes a funnel. Both need the flat shape **first**.

> **The development of a surface, also known as its pattern, is the flat shape you get when you open out the whole surface without stretching or tearing it.**

Every line in a development has its **true length**. If a line looks shortened in the front view, you must find its real length before you use it.

![A tin, cut down its side and opened into a flat rectangle, with its two round lids.](images/dev-tin.svg)

## Can everything be unfolded?
<!-- bite: 3422362f-84b4-4546-a60a-40f1bf1563b9 -->

No. Try to flatten the skin of an orange. It tears.

1. **Developable surfaces** open flat: boxes, prisms, cylinders, pyramids and cones.
2. **Double-curved surfaces**, such as a ball, don't. We make them from many narrow pieces, or press them into shape.

There are three methods:

| Method | For | How it opens |
| --- | --- | --- |
| **Parallel line** | prisms and cylinders | the edges stay parallel |
| **Radial line** | pyramids and cones | the edges fan out from one point |
| **Triangulation** | shapes that change, such as square to round | many triangles, side by side |

![A box opens into parallel strips, a cone opens into a fan, and a square-to-round piece opens into triangles.](images/dev-methods.svg)

## The parallel-line method
<!-- bite: 055667fb-6206-4dcc-bf07-2f80d06c9f6d -->

1. Draw a straight line. This is the **stretch-out line**. Its length is the distance **all the way round** the object.
2. Mark every edge on it, with the true widths from the top view.
3. Draw a line at right angles through each mark, and give it its true height from the front view.
4. Join the ends. Add the top and the bottom.

## Worked example 1: a box for a gift
<!-- bite: 76895c3c-36e4-4dce-914a-47a3e9dc4cce -->

**A box is 60 mm wide, 40 mm deep and 30 mm high. Find the length of its stretch-out line, and the area of card with a top and a bottom.**

$$\begin{aligned}
\text{length} &= 2 \times (\text{width} + \text{depth}) &&\text{put the values in} \\
&= 2 \times (60 + 40) &&\text{add, and multiply} \\
&= \mathbf{200 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
A &= \text{length} \times \text{height} + 2 \times (\text{width} \times \text{depth}) &&\text{put the values in} \\
&= 200 \times 30 + 2 \times (60 \times 40) &&\text{multiply} \\
&= 6000 + 4800 &&\text{add} \\
&= \mathbf{10\,800 \text{ mm}^2}
\end{aligned}$$

![The box opened out: four sides in a row, 200 mm long, with a top and a bottom.](images/dev-ex1.svg)

## A cylinder
<!-- bite: b672281f-a33e-4a0f-a3d3-7ebe75b6153b -->

A cylinder has no edges, so its side opens into one plain rectangle:

- its **length** is the circumference, $\pi d$;
- its **height** is the height of the cylinder.

![A cylinder of diameter d and height h, and a rectangle pi d long and h high.](images/dev-cyl.svg)

## Worked example 2: a paint tin
<!-- bite: 92902c29-4a83-47a9-a6b1-de4841459beb -->

**A tin is 70 mm across and 100 mm high. The metal overlaps by 8 mm at the seam. What size of rectangle do you cut for its side?**

$$\begin{aligned}
L &= \pi d + \text{overlap} &&\text{put the values in} \\
&= \pi \times 70 + 8 &&\text{multiply} \\
&= 219.9 + 8 &&\text{add} \\
&= \mathbf{227.9 \text{ mm}}
\end{aligned}$$

The rectangle is $\mathbf{227.9}$ mm by $\mathbf{100}$ mm.

![The rectangle: 219.9 mm for the tin and 8 mm for the seam.](images/dev-ex2.svg)

## A cylinder cut at a slant
<!-- bite: f2050cf8-9cd8-41c9-899b-63ef94081bc2 -->

A pipe that turns a corner is made of two pipes, each cut at a slant. Now the top edge of the pattern isn't straight. To find it, use **12 lines**:

1. In the top view, divide the circle into 12 equal parts, every 30°. Number them.
2. Carry each point down to the front view. Read the **height** of the cut there.
3. Draw a stretch-out line of length $\pi d$, and divide it into 12 too.
4. Mark each height on its own line, and join the tops with a smooth curve.

![A slanted pipe with 12 numbered lines, and its pattern with a wavy top.](images/dev-cut.svg)

The curve is a **wave**. If you wrap a page round a candle, cut it slantwise and unroll it, you will see it.

For a cut at 45°, the height is

$$h = h_0 + r\cos\theta$$

Here $h_0$ is the height in the middle, $r$ is the radius, and $\theta$ is the angle round the pipe from the highest point.

## Worked example 3: an elbow
<!-- bite: 76ea2399-83e9-442c-a890-52e7d38444f4 -->

**A pipe 50 mm across is cut at 45°. Its middle is 60 mm high. Find the height of the pattern at 0°, 30°, 60°, 90°, 120°, 150° and 180°, and the gap between the lines.**

The radius is 25 mm. At 30°:

$$\begin{aligned}
h &= h_0 + r\cos\theta &&\text{put the values in} \\
&= 60 + 25\cos30° &&\text{work out the cosine part} \\
&= 60 + 21.7 &&\text{add} \\
&= \mathbf{81.7 \text{ mm}}
\end{aligned}$$

The rest go the same way:

| Angle | 0° | 30° | 60° | 90° | 120° | 150° | 180° |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $25\cos\theta$ | 25 | 21.7 | 12.5 | 0 | −12.5 | −21.7 | −25 |
| Height (mm) | 85 | 81.7 | 72.5 | 60 | 47.5 | 38.3 | 35 |

From 180° to 360° the same heights come back in reverse.

$$\begin{aligned}
\text{gap} &= \frac{\pi d}{12} &&\text{put d in} \\
&= \frac{157.1}{12} &&\text{divide} \\
&= \mathbf{13.1 \text{ mm}}
\end{aligned}$$

![The pattern of the elbow: 12 strips, each 13.1 mm wide, with heights from 85 down to 35 and back.](images/dev-ex3.svg)

Where do you put the seam? On the **shortest** line. Then there is less to weld or solder.

## The radial-line method: a cone
<!-- bite: a1705d05-7edc-4069-97b2-3bf5566baf51 -->

Every line from the tip of a cone to its base has the same length. It is called the **slant height**, $L$. So when a cone opens, its edge is part of a circle of radius $L$: a **sector**, like a slice of pizza.

$$\begin{aligned}
L &= \sqrt{r^2 + h^2}
\end{aligned}$$

The curved edge of the slice must go once round the base, so it is $2\pi r$ long. A full circle of radius $L$ is $2\pi L$ long. The angle is the same share of 360°:

$$\begin{aligned}
\theta &= \frac{2\pi r}{2\pi L} \times 360° &&\text{cancel 2π} \\
\theta &= \mathbf{\frac rL \times 360°}
\end{aligned}$$

![A cone with radius r, height h and slant height L, and the sector it opens into.](images/dev-cone.svg)

## Worked example 4: a funnel
<!-- bite: ea98af6a-1631-4e36-839a-866b1a68a208 -->

**A cone has a base 60 mm across and a height of 40 mm. Find the sector that makes it.**

The radius is 30 mm.

$$\begin{aligned}
L &= \sqrt{r^2 + h^2} &&\text{put the values in} \\
&= \sqrt{30^2 + 40^2} &&\text{square, and add} \\
&= \sqrt{2500} &&\text{take the root} \\
&= \mathbf{50 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\theta &= \frac rL \times 360° &&\text{put the values in} \\
&= \frac{30}{50} \times 360° &&\text{multiply} \\
&= \mathbf{216°}
\end{aligned}$$

![A sector of radius 50 mm and angle 216 degrees.](images/dev-ex4.svg)

Cut it from paper and try. It takes one minute, and you will never forget it.

## A cone with its tip cut off
<!-- bite: 4bf7d02e-8ab9-4b60-a5ea-1ba1e2281223 -->

> **A frustum is a cone or a pyramid with its top cut off by a plane parallel to the base.**

Buckets and lampshades are frustums. Think of it as a big cone with a small cone taken away. Both open to the **same** angle, so the pattern is a slice of a ring.

![A bucket turned upside down, seen as a big cone with a small one missing, and its ring-shaped pattern.](images/dev-frustum.svg)

## Worked example 5: a bucket
<!-- bite: 60b61940-cc24-4066-8598-2cfd23e31fce -->

**A bucket is 120 mm across at the top and 60 mm across at the bottom. It is 40 mm high. Find the two radii and the angle of its pattern.**

The radius shrinks from 60 to 30, which is 30 mm, over a height of 40 mm. So the slanting side is

$$\begin{aligned}
s &= \sqrt{30^2 + 40^2} &&\text{square, and add} \\
&= \sqrt{2500} &&\text{take the root} \\
&= \mathbf{50 \text{ mm}}
\end{aligned}$$

The radius loses 30 mm for every 50 mm of side. To lose all 60 mm, the full cone needs

$$\begin{aligned}
L &= 50 \times \frac{60}{30} &&\text{multiply} \\
&= \mathbf{100 \text{ mm}}
\end{aligned}$$

So the outer radius is 100 mm, and the inner radius is $100 - 50 = \mathbf{50}$ mm.

$$\begin{aligned}
\theta &= \frac rL \times 360° &&\text{put the values in} \\
&= \frac{60}{100} \times 360° &&\text{multiply} \\
&= \mathbf{216°}
\end{aligned}$$

![A ring slice with radii of 50 and 100 mm and an angle of 216 degrees.](images/dev-ex5.svg)

The bottom is a separate circle, 60 mm across.

## A pyramid
<!-- bite: c9c27e7b-a518-485c-8439-6e87a6ab638d -->

A pyramid opens into a fan of triangles. All its corner edges start at the tip, and they are equally long. But in the front view they look too short, because they lean both sideways **and** backwards. So first find the **true length** of a corner edge.

1. Half of the diagonal of the base is how far the corner is from the middle.
2. That and the height make a right-angled triangle. Its long side is the true length.
3. Draw an arc with that radius. Step off the base edges on it. Join them to the tip.

![A pyramid with the triangle inside it that gives the true length of a corner edge.](images/dev-pyr.svg)

## Worked example 6: a square pyramid
<!-- bite: ca94e7fe-2fb1-4869-b9a0-c14d9a10ba2c -->

**A pyramid has a square base of 60 mm and a height of 40 mm. Find the true length of a corner edge.**

Half of the base's diagonal:

$$\begin{aligned}
q &= \sqrt{30^2 + 30^2} &&\text{square, and add} \\
&= \sqrt{1800} &&\text{take the root} \\
&= \mathbf{42.4 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
L &= \sqrt{q^2 + h^2} &&\text{put the values in} \\
&= \sqrt{1800 + 1600} &&\text{add} \\
&= \sqrt{3400} &&\text{take the root} \\
&= \mathbf{58.3 \text{ mm}}
\end{aligned}$$

![The pattern: four triangles with sides of 58.3, 58.3 and 60 mm in a fan, and the square base.](images/dev-ex6.svg)

## Triangulation
<!-- bite: be137e07-cf4b-4713-b5e0-f72bff69ffe7 -->

An air duct often starts square and ends round. It has no parallel lines and no single tip. So we cover it with **narrow triangles**, find the true length of every side, and draw the triangles next to each other.

For each line, the true length again comes from a right-angled triangle: its length in the **top view**, and its **height**.

$$\text{true length} = \sqrt{(\text{length in the top view})^2 + (\text{height})^2}$$

![A square-to-round duct covered with triangles, and one line's true length from a right-angled triangle.](images/dev-tri.svg)

Example: a line is 28 mm long in the top view, and the duct is 45 mm high. Its true length is $\sqrt{28^2 + 45^2} = \sqrt{2809} = \mathbf{53}$ mm.

## Common pitfalls
<!-- bite: ba6435a4-2c38-4847-bbfc-0c9188fdce13 -->

- **Using a length straight from the front view.** Ask first: does this line lean towards me or away from me? If so, find its true length.
- **Using the height of a cone as the radius.** The radius of the sector is the **slant** height.
- **Forgetting the seam.** Add the overlap, or the tin won't close.
- **Joining the 12 points with straight lines.** The top of a slanted pipe is a smooth wave.
- **Developing a ball.** It can't be done exactly.

## Check your understanding
<!-- bite: 3ed1b139-bf8b-40f3-8881-7be13d051886 -->

1. <!-- q: mcq id="95a54f8c" -->
   Which of these can't be opened out flat exactly?

   - [ ] a cylinder
   - [ ] a cone
   - [x] a ball
   - [ ] a cube

   <details><summary>Answer</summary>

   A ball is curved in two directions at once, so it must stretch or tear.

   </details>

2. <!-- q: mcq id="78f90861" -->
   Which method do you use for a cone?

   - [ ] parallel line
   - [x] radial line
   - [ ] triangulation
   - [ ] none

   <details><summary>Answer</summary>

   All its lines meet at the tip, so the pattern fans out.

   </details>

3. <!-- q: gap id="daffef98" answers="circumference;height" -->
   The side of a cylinder opens into a rectangle. Its length is the ___ of the cylinder, and its other side is the ___.

   <details><summary>Answer</summary>

   The circumference is $\pi d$.

   </details>

4. <!-- q: mcq id="ed581023" -->
   The sector that makes a cone has a radius equal to the cone's

   - [ ] height
   - [ ] base radius
   - [x] slant height
   - [ ] base diameter

   <details><summary>Answer</summary>

   Every line from the tip to the base has this length.

   </details>

5. <!-- q: open id="40e0361f" -->
   Why must every line in a development be drawn at its true length?

   <details><summary>Answer</summary>

   Because the flat pattern is folded into the real object. A line that leans towards or away from the reader looks shorter in a view than it is. If you used that shorter length, the pieces wouldn't meet when folded.

   </details>

6. <!-- q: open id="b6f31e88" -->
   Where do you put the seam of a pipe that is cut at a slant, and why?

   <details><summary>Answer</summary>

   On its shortest line, because then the seam to be soldered or welded is as short as possible.

   </details>

## Check your understanding: worked problems
<!-- bite: eda40bba-9b7a-4a18-af68-0e40b30f9285 -->

1. <!-- q: exact id="f21dc684" answer="339.159" sigfigs="3" -->
   A drum is 100 mm across. Its sheet overlaps by 25 mm. How long is the rectangle for its side, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   L &= \pi d + \text{overlap} &&\text{put the values in} \\
   &= \pi \times 100 + 25 &&\text{multiply} \\
   &= 314.2 + 25 &&\text{add} \\
   &= \mathbf{339.2 \text{ mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="21d0f858" answer="225" -->
   A cone has a base radius of 50 mm and a slant height of 80 mm. What is the angle of its sector, in degrees?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \theta &= \frac rL \times 360° &&\text{put the values in} \\
   &= \frac{50}{80} \times 360° &&\text{multiply} \\
   &= \mathbf{225°}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="ff9c932d" answer="144" -->
   A party hat is 80 mm across and has a slant height of 100 mm. What angle of sector do you cut, in degrees?

   <details><summary>Answer</summary>

   The radius is 40 mm.

   $$\begin{aligned}
   \theta &= \frac rL \times 360° &&\text{put the values in} \\
   &= \frac{40}{100} \times 360° &&\text{multiply} \\
   &= \mathbf{144°}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="23df81f0" answer="75" -->
   A pipe 60 mm across is cut at 45°. Its middle is 60 mm high. How high is the pattern 60° from the highest point, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   h &= h_0 + r\cos\theta &&\text{put the values in} \\
   &= 60 + 30\cos60° &&\text{work out the cosine part} \\
   &= 60 + 15 &&\text{add} \\
   &= \mathbf{75 \text{ mm}}
   \end{aligned}$$

   </details>

5. <!-- q: sketch id="27e0c323" -->
   A box without a lid is 50 mm wide, 30 mm deep and 20 mm high. Draw its development with the main sizes.

   <details><summary>Answer</summary>

   ![A base of 50 by 30 with four sides, each 20 mm high, round it.](images/dev-q5.svg)

   What to check:

   - The base is 50 by 30.
   - There are four sides: two of 50 by 20, and two of 30 by 20.
   - There is no lid.

   </details>

## Flashcards
<!-- bite: c87474e6-7a44-4120-bcf0-00c5ae230434 -->

1. <!-- card: id="3c9c1538" --> What is the development of a surface?

   <details><summary>Answer</summary>

   The flat shape you get when you open out the whole surface without stretching or tearing it.

   </details>

2. <!-- card: id="431d0d8a" --> Name the three methods.

   <details><summary>Answer</summary>

   Parallel line, radial line and triangulation.

   </details>

3. <!-- card: id="c4f2e93e" --> What does the side of a cylinder open into?

   <details><summary>Answer</summary>

   A rectangle, π d long and as high as the cylinder.

   </details>

4. <!-- card: id="693102f3" --> What does a cone open into?

   <details><summary>Answer</summary>

   A sector: a slice of a circle whose radius is the slant height.

   </details>

5. <!-- card: id="4db16b0f" --> Angle of a cone's sector?

   <details><summary>Answer</summary>

   $\frac rL \times 360°$, with the base radius r and the slant height L.

   </details>

6. <!-- card: id="c0363276" --> Slant height of a cone?

   <details><summary>Answer</summary>

   $L = \sqrt{r^2 + h^2}$.

   </details>

7. <!-- card: id="560da821" --> What is a frustum?

   <details><summary>Answer</summary>

   A cone or pyramid with its top cut off by a plane parallel to the base.

   </details>

8. <!-- card: id="1152e0c9" --> How do you find a line's true length?

   <details><summary>Answer</summary>

   $\sqrt{(\text{length in the top view})^2 + (\text{height})^2}$.

   </details>

## Before moving on
<!-- bite: 749600b3-038e-42b1-86ee-d080f7cdac92 -->

You are done when you can, with the lesson closed:

- [ ] Make a paper cone with a base 60 mm across and a height of 40 mm.
- [ ] Draw the pattern of a pipe cut at 45°.
- [ ] Say which method you would use for a hopper, a chimney and a funnel.

Your patterns are perfect as long as the material is as thin as paper. Real metal has thickness, and it stretches when you bend it. **Next:** [[engineering-drawing-and-workshop-practice/06-sheet-metal-and-surface-modelling|Sheet Metal and Surface Modelling]].

## Related
<!-- bite: 8734384f-fabd-45d5-9725-88a6495cba27 -->

- [[engineering-drawing-and-workshop-practice/11-oxy-acetylene-welding|Oxy-Acetylene Welding 1]]: closing the seam

## About this lesson
<!-- bite: e0fa7a4b-6653-4da7-805d-1004e08cd155 -->

**Level:** Foundation. **Covers:** the parallel-line, radial-line and triangulation methods; boxes, cylinders, slanted cylinders, cones, frustums and pyramids; true lengths and seams. Every number is checked, and every picture drawn, by `scripts/diagrams/engineering_drawing.py`.
