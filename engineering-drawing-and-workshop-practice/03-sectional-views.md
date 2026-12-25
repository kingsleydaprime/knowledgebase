---
id: aa864f9e-519d-48ae-8bb0-e100625723b2
---

# Sectional Views

**Cut an orange in half and you see the seeds, and a sectional view does the same to a machine part, on paper.**

## Before you start
<!-- bite: edce9f60-d4c3-40c4-8855-f8cc5a188595 -->

- You can draw views in first and third angle: [[engineering-drawing-and-workshop-practice/16-orthographic-projection|Orthographic Projection]].
- You can find the area of a rectangle.

**What you will be able to do after this lesson:**

1. Draw a section, and mark where the cut is.
2. Hatch the right parts, and only those.
3. Choose between a full, half, offset and other section.
4. Name the parts that are never sectioned.

## What a sectional view is
<!-- bite: 86db17be-6280-450e-8172-638cffc119d4 -->

A water pump has holes inside holes. Draw it from outside, and you get a jungle of dashed lines. Nobody can read it. So we pretend to saw it open.

> **A sectional view, also known as a section, is a view of an object as if part of it had been cut away, so that its inside can be seen.**

> **The cutting plane is the flat surface along which we imagine the cut.**

Nothing is really cut. The other views still show the whole object.

![A bush seen from outside with dashed lines, and the same bush cut in half with its inside clear.](images/sec-why.svg)

## Marking the cut
<!-- bite: 186148c9-656c-48cb-8aa7-ece5ae820530 -->

On one view, the cutting plane is drawn as a **chain line** (long dash, short dash) with thick ends. Two **arrows** show which way you look. Each end gets the same letter, such as **A**.

The section is then named with both letters: **SECTION A–A**.

![A top view with a cutting plane marked A–A and two arrows, and SECTION A–A next to it.](images/sec-mark.svg)

The part **behind** the arrows is taken away. You look at what is left, in the direction of the arrows.

## Hatching
<!-- bite: c7aeea0b-41f4-44d5-afb8-34af69f6b35a -->

> **Hatching, also known as section lining, is a set of thin parallel lines that shows where solid material has been cut.**

1. Use **thin** lines, evenly spaced, usually at **45°**.
2. Hatch **only** what the saw touched. A hole has no material, so it stays white.
3. One part keeps the same angle and the same gap everywhere.
4. Two parts that touch are hatched in **opposite** directions, or with different gaps.
5. Leave out the hidden lines, unless the drawing can't be understood without them.
6. Edges **behind** the cut that you can now see are drawn as full lines.

![A cut block: hatched material, a white hole, and the full lines behind it.](images/sec-hatch.svg)

If the shape itself has edges at 45°, tilt the hatching to 30° or 60°, so that it isn't mistaken for an edge.

## Worked example 1: a block with a hole
<!-- bite: b25ddf4a-e958-486f-89e3-d35760234c79 -->

**A block is 80 mm wide, 50 mm deep and 40 mm high. A hole 20 mm across goes straight down through its middle. Draw the front view as a section through the middle of the hole, and find the hatched area.**

1. The cut goes through the middle of the hole, from left to right.
2. The outline is still 80 by 40.
3. The hole is a white strip, 20 wide, in the middle. Its two sides are now **full** lines.
4. Hatch the material on the left and on the right.

Each hatched part has a width of

$$\begin{aligned}
w &= \frac{\text{width} - \text{hole}}{2} &&\text{put the values in} \\
&= \frac{80 - 20}{2} &&\text{subtract, and divide} \\
&= \mathbf{30 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
A &= 2 \times w \times h &&\text{put the values in} \\
&= 2 \times 30 \times 40 &&\text{multiply} \\
&= \mathbf{2400 \text{ mm}^2}
\end{aligned}$$

![The block's top view with the cut A–A, and the section with two hatched parts of 30 by 40.](images/sec-ex1.svg)

## A full section
<!-- bite: a0fffcd7-991b-4641-a6bf-038e07baddce -->

> **In a full section the cutting plane goes right through the object, and half of it is taken away.**

It is the most common one. Use it when the inside is complicated and the outside is simple.

## Worked example 2: a stepped bush
<!-- bite: a1fada86-51c6-42f3-9a13-f80c58dc66ce -->

**A bush is a round sleeve, 60 mm across and 50 mm long. Its hole is 20 mm across, but for the first 15 mm from the top it is 40 mm across. Draw a full section, and find the hatched area.**

The wide part of the hole is called a **counterbore**. It lets a bolt's head sink in.

- At the top, for 15 mm, each wall is $\frac{60 - 40}{2} = 10$ mm thick.
- Below, for $50 - 15 = 35$ mm, each wall is $\frac{60 - 20}{2} = 20$ mm thick.

$$\begin{aligned}
A &= 2 \times (\text{top wall} + \text{lower wall}) &&\text{put the sizes in} \\
&= 2 \times (10 \times 15 + 20 \times 35) &&\text{multiply} \\
&= 2 \times (150 + 700) &&\text{add} \\
&= 2 \times 850 &&\text{multiply} \\
&= \mathbf{1700 \text{ mm}^2}
\end{aligned}$$

![The bush in section: thin walls at the top and thick walls below, with a level line where the hole changes.](images/sec-ex2.svg)

Don't forget the level line across the hole where it changes size. It is the edge of the step behind the cut, and you can see it.

## A half section
<!-- bite: c45d9fe8-2b82-4659-91c0-29f786f3d62c -->

> **In a half section, one quarter of a symmetrical object is cut away, so one half of the view shows the inside and the other half shows the outside.**

**Symmetrical** means that the left is a mirror image of the right. Then one drawing does two jobs.

- A thin **centre line** separates the halves, not a thick line.
- Hidden lines are left out of the outside half.

![The same bush: outside on the left of the centre line, and cut open on the right.](images/sec-half.svg)

## Worked example 3: a half section of the bush
<!-- bite: f2592ff5-b248-48e7-838d-c0de999d7c5e -->

**How much area do you hatch in a half section of the bush in example 2?**

Only one of its two sides is cut:

$$\begin{aligned}
A &= \text{top wall} + \text{lower wall} &&\text{put the sizes in} \\
&= 10 \times 15 + 20 \times 35 &&\text{multiply} \\
&= 150 + 700 &&\text{add} \\
&= \mathbf{850 \text{ mm}^2}
\end{aligned}$$

That is half of the full section's 1700 mm².

![The hatched right half of the bush, with an area of 850 square millimetres.](images/sec-ex3.svg)

## An offset section
<!-- bite: 16108044-815b-4554-bcf4-be361b493d7a -->

What if the holes aren't in one line? Let the cutting plane turn corners.

> **In an offset section, the cutting plane bends at right angles so that it passes through features that aren't in one line.**

In the section view, the bends are **not** drawn. It looks as if everything were on one plane.

![A plate with two holes at different depths. The cutting plane bends to pass through both.](images/sec-offset.svg)

## Worked example 4: a plate with two holes
<!-- bite: 8bf6aa05-64e1-4889-90b0-643a315ef415 -->

**A plate is 100 mm wide and 20 mm thick. A hole 20 mm across is 25 mm from the left, near the front. A hole 30 mm across is 70 mm from the left, near the back. Which widths are hatched in an offset section through both?**

- The first hole goes from $25 - 10 = 15$ to $25 + 10 = 35$ mm.
- The second goes from $70 - 15 = 55$ to $70 + 15 = 85$ mm.

So the hatched pieces are 0 to 15, 35 to 55, and 85 to 100:

$$\begin{aligned}
A &= \text{total width hatched} \times \text{thickness} &&\text{put the widths in} \\
&= (15 + 20 + 15) \times 20 &&\text{add} \\
&= 50 \times 20 &&\text{multiply} \\
&= \mathbf{1000 \text{ mm}^2}
\end{aligned}$$

![The section of the plate, with hatched widths of 15, 20 and 15 mm.](images/sec-ex4.svg)

## Four smaller sections
<!-- bite: 6a12f059-5a85-48eb-8b3f-84091b3ca893 -->

1. **Broken-out section:** only a small piece is cut away, inside a wavy line. Use it for one hidden hole.
2. **Revolved section:** the cut face is turned round and drawn **on** the view itself, such as the oval of a spanner's handle.
3. **Removed section:** the same, but drawn **outside** the view, with its letters.
4. **Aligned section:** a hole that isn't on the cutting plane is swung onto it, so that a round flange looks balanced.

![Four small drawings: a broken-out, a revolved, a removed and an aligned section.](images/sec-kinds.svg)

## Parts that are never cut
<!-- bite: ac897088-27e7-492a-8d29-d6a1e2e79a39 -->

Some solid parts have nothing inside to show. If you hatched them, they would only confuse the reader. So even when the plane goes through them **lengthwise**, draw them whole:

- **shafts**, rods, pins and keys;
- **bolts, nuts, screws, washers** and rivets;
- **ribs** (thin supporting walls) and the **spokes** of a wheel;
- balls and rollers in a bearing.

If the cut goes **across** a shaft, you do hatch the round face.

![Two plates held by a bolt. The plates are hatched in opposite directions, and the bolt is left white.](images/sec-bolt.svg)

## Worked example 5: two plates and a bolt
<!-- bite: 0c29f2a9-fb9f-481d-8fc5-109e3b9edb3a -->

**Two plates, each 12 mm thick and 70 mm wide, are held by a 16 mm bolt in an 18 mm hole through the middle. You draw a full section through the bolt. What gets hatched, and how much area?**

- **Bolt and nut:** not hatched.
- **Top plate:** hatched one way. **Bottom plate:** hatched the other way.
- The hole is 1 mm wider than the bolt on each side. That small gap stays white.

$$\begin{aligned}
A &= 2 \times (\text{width} - \text{hole}) \times \text{thickness} &&\text{put the values in} \\
&= 2 \times (70 - 18) \times 12 &&\text{subtract} \\
&= 2 \times 52 \times 12 &&\text{multiply} \\
&= \mathbf{1248 \text{ mm}^2}
\end{aligned}$$

![The joint in section, with 26 mm of plate on each side of the hole.](images/sec-ex5.svg)

## Common pitfalls
<!-- bite: c396fd97-6d82-426e-8547-f7f8d4544221 -->

- **Hatching a hole.** The saw touched air there.
- **Forgetting the lines behind the cut.** The section isn't only the cut face. You also see what is behind it.
- **Changing the hatching inside one part.** It looks like two parts.
- **Hatching bolts and shafts.** Never lengthwise.
- **A section with no letters or arrows.** Nobody knows where you cut, or which way you looked.

## Check your understanding
<!-- bite: 629feeb0-c176-4a6c-ba8c-f9542e58481b -->

1. <!-- q: mcq id="9ef7c4e1" -->
   What does hatching show?

   - [ ] a hidden part
   - [x] solid material that the cutting plane has cut
   - [ ] a painted surface
   - [ ] a hole

   <details><summary>Answer</summary>

   Only where the saw would have touched material.

   </details>

2. <!-- q: mcq id="8926090b" -->
   A cutting plane goes lengthwise through a bolt. How is the bolt drawn?

   - [ ] hatched at 45°
   - [ ] hatched at 30°
   - [x] whole, without hatching
   - [ ] with dashed lines

   <details><summary>Answer</summary>

   Bolts have nothing inside to show.

   </details>

3. <!-- q: gap id="73e05fa6" answers="quarter;centre" -->
   In a half section one ___ of the object is cut away, and a ___ line separates the two halves.

   <details><summary>Answer</summary>

   So one half of the view shows the inside, and the other half the outside.

   </details>

4. <!-- q: mcq id="fc67ca89" -->
   Two cut parts touch. How do you hatch them?

   - [ ] the same way
   - [x] in opposite directions
   - [ ] only one of them
   - [ ] neither

   <details><summary>Answer</summary>

   Then the reader sees at once that there are two parts.

   </details>

5. <!-- q: open id="d2f4167d" -->
   What is the difference between a cutting plane and a section?

   <details><summary>Answer</summary>

   The cutting plane is the imaginary flat surface where the cut is made, shown on one view by a chain line with arrows and letters. The section is the view that you see after the cut, named with the same letters, such as SECTION A–A.

   </details>

6. <!-- q: open id="0018ca79" -->
   When would you use an offset section?

   <details><summary>Answer</summary>

   When the features you want to show, such as holes, aren't in one straight line. The cutting plane then bends at right angles to pass through each of them.

   </details>

## Check your understanding: worked problems
<!-- bite: 7db4ecf9-5740-4455-ac68-bab1463426c7 -->

1. <!-- q: exact id="56d7268e" answer="2100" -->
   A block 90 mm wide and 35 mm high has a hole 30 mm across straight down through its middle. What area do you hatch in a full section, in mm²?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   w &= \frac{\text{width} - \text{hole}}{2} &&\text{put the values in} \\
   &= \frac{90 - 30}{2} &&\text{subtract, and divide} \\
   &= 30 \text{ mm}
   \end{aligned}$$

   $$\begin{aligned}
   A &= 2 \times w \times h &&\text{put the values in} \\
   &= 2 \times 30 \times 35 &&\text{multiply} \\
   &= \mathbf{2100 \text{ mm}^2}
   \end{aligned}$$

   </details>

2. <!-- q: sketch id="029b18fb" -->
   A round bush is 50 mm across and 40 mm long. Its hole is 10 mm across, but for the top 10 mm it is 30 mm across. Draw a full section.

   <details><summary>Answer</summary>

   ![The bush in section, with a counterbore at the top.](images/sec-q2.svg)

   What to check:

   - The walls are 10 mm thick at the top, and 20 mm thick below.
   - There is a level line across the hole at the step.
   - Both sides are hatched the same way, and the hole is white.
   - A centre line runs down the middle.

   </details>

3. <!-- q: exact id="4cd56ad5" answer="1400" -->
   What area do you hatch in a full section of that bush: 50 mm across, 40 mm long, a 10 mm hole, and a 30 mm counterbore 10 mm deep? Give it in mm². (Careful: the walls below are 30 mm high.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   A &= 2 \times (\text{top wall} + \text{lower wall}) &&\text{put the sizes in} \\
   &= 2 \times (10 \times 10 + 20 \times 30) &&\text{multiply} \\
   &= 2 \times (100 + 600) &&\text{add} \\
   &= 2 \times 700 &&\text{multiply} \\
   &= \mathbf{1400 \text{ mm}^2}
   \end{aligned}$$

   </details>

4. <!-- q: sketch id="b7398b34" -->
   A shaft 20 mm across passes through a hub 60 mm across and 40 mm long. Draw a full section along the shaft.

   <details><summary>Answer</summary>

   ![A hub hatched above and below a shaft that is left white.](images/sec-q4.svg)

   What to check:

   - The hub is hatched above and below the shaft.
   - The shaft is **not** hatched.
   - The centre line of the shaft is drawn.

   </details>

## Flashcards
<!-- bite: 8ba904b8-90ac-4ac5-8885-e89ae73299bd -->

1. <!-- card: id="8f032115" --> What is a sectional view?

   <details><summary>Answer</summary>

   A view of an object as if part of it had been cut away, so that its inside can be seen.

   </details>

2. <!-- card: id="d85c0dfa" --> What is a cutting plane?

   <details><summary>Answer</summary>

   The flat surface along which we imagine the cut.

   </details>

3. <!-- card: id="60d43ab7" --> What is hatching?

   <details><summary>Answer</summary>

   Thin parallel lines, usually at 45°, that show where solid material has been cut.

   </details>

4. <!-- card: id="5c737cf4" --> Full section?

   <details><summary>Answer</summary>

   The plane goes right through, and half of the object is taken away.

   </details>

5. <!-- card: id="61a7d0af" --> Half section?

   <details><summary>Answer</summary>

   One quarter is cut away: half the view shows the inside, and half the outside.

   </details>

6. <!-- card: id="9b4f8695" --> Offset section?

   <details><summary>Answer</summary>

   The cutting plane bends at right angles to pass through features that aren't in line.

   </details>

7. <!-- card: id="560fde00" --> Name four things that are not hatched lengthwise.

   <details><summary>Answer</summary>

   Shafts, bolts, ribs and spokes. Also nuts, pins, keys and rivets.

   </details>

8. <!-- card: id="de9e1950" --> How do you hatch two parts that touch?

   <details><summary>Answer</summary>

   In opposite directions, or with different gaps.

   </details>

## Before moving on
<!-- bite: 52f9ed73-804c-4278-bfe6-be5c2f5ff6bd -->

You are done when you can, with the lesson closed:

- [ ] Section a mug, with the cutting plane marked.
- [ ] Draw a bush in full section and in half section.
- [ ] List the parts that are never hatched.

You have cut blocks and bushes. If you cut a **cone** instead, four famous curves come out. **Next:** [[engineering-drawing-and-workshop-practice/04-conic-sections-in-drawing|Conic Sections in Drawing]].

## Related
<!-- bite: 1c49a1f8-c594-4302-a0fa-b619161cd40a -->

- [[engineering-design-and-prototyping/23-engineering-drawings-and-dfma|Engineering Drawings and DFMA]]: what a factory drawing must carry
- [[engineering-drawing-and-workshop-practice/13-machine-shop-machines-and-power-tools|Machine Shop 1]]: how the holes in this lesson are made

## About this lesson
<!-- bite: ffeba6df-e9d0-405e-84ed-03a9cb633913 -->

**Level:** Foundation. **Covers:** cutting planes, hatching, full, half, offset, broken-out, revolved, removed and aligned sections, and parts that aren't sectioned. Every number is checked, and every picture drawn, by `scripts/diagrams/engineering_drawing.py`.
