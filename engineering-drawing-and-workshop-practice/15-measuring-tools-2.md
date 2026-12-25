---
id: 4337aec1-7f49-442a-9a96-8d46d29be4ff
---

# Measuring Tools 2: Angles and Gauge Blocks

**Angles are measured with a protractor, and gauge blocks are pieces of steel so exact that other measuring tools are checked against them.**

## Before you start
<!-- bite: 69c85745-6285-439c-9147-2213221a5860 -->

- You can read a vernier scale: [[engineering-drawing-and-workshop-practice/08-measuring-tools|Measuring Tools 1: Rule, Vernier Caliper and Micrometer]].
- You know that a full circle is 360°. A calculator with a $\sin$ button helps in one section.

**What you will be able to do after this lesson:**

1. Measure an angle with a protractor and a bevel protractor.
2. Build an exact angle from angle blocks, and an exact length from slip gauges.
3. Set an angle with a sine bar.
4. Check a flat face with a dial gauge.

## What an angle measurement is
<!-- bite: 96a7fc06-33c9-4788-82cd-92517d8fa1e4 -->

In the last lesson the tools measured how **long** a thing is. Now look at the point of a drill or the slope of a roof. Its length doesn't tell you its shape. You need to know how far one side is turned away from the other.

> **An angle is the amount of turn between two lines that meet, measured in degrees.**

One degree is a small turn: 1 part in 360 of a full circle. But on a long job even that is big. Over 1 metre, a mistake of 1° moves the far end by about 17 mm. So a degree is cut into 60 smaller parts, called **minutes**, written ′.

$$1° = 60'$$

These minutes have nothing to do with time. Only the 60 is the same.

## The protractor
<!-- bite: 63f83019-30c5-482b-88f8-ec99364b2e3b -->

![A protractor with its centre on the corner of an angle. One side lies on zero and the other crosses the scale at 35 degrees.](images/ang-protractor.svg)

You know this one from your maths set. The workshop one is steel, with an arm that turns.

1. Put the **centre** of the protractor on the corner of the angle.
2. Put the **zero line** along one side.
3. Read where the other side crosses the scale.

**The trap:** there are two rows of numbers, and they run in opposite directions. Use the row that starts at **0** on your first side. If the angle is clearly smaller than a square corner, the answer can't be 145°.

## The bevel protractor
<!-- bite: 75c17b16-e022-46f5-8ef2-f67129c0bd06 -->

A plain protractor reads to 1°. For more, there is a protractor with a vernier on it.

> **A vernier bevel protractor is a protractor with a movable blade and a vernier scale, which reads angles to 5 minutes.**

![A vernier bevel protractor. The labels are stock, blade, main scale in degrees, vernier scale and locking nut.](images/ang-bevel.svg)

A **bevel** is a sloping face. Hold the **stock** against one face, turn the **blade** until it lies flat on the other, and lock it.

The vernier has 12 divisions on each side of its zero, and they share 1°. So the least count is:

$$\begin{aligned}
\text{Least count} &= \frac{1°}{12} &&\text{change the degree to minutes} \\
&= \frac{60'}{12} &&\text{divide} \\
&= \mathbf{5'}
\end{aligned}$$

## Worked example 1: reading a bevel protractor
<!-- bite: c62d051e-bbe9-42bd-98d8-341e6aeaeae3 -->

**The vernier's zero is just past 38°. The seventh vernier line, counted in the same direction as the main scale is going, is in line. What is the angle?**

$$\begin{aligned}
\text{Angle} &= \text{main scale} + (\text{line} \times \text{least count}) &&\text{put the values in} \\
&= 38° + (7 \times 5') &&\text{multiply} \\
&= \mathbf{38° \, 35'}
\end{aligned}$$

![A main scale in degrees with the vernier zero between 38 and 39. Vernier line 7 is in line, which gives 35 minutes.](images/ang-ex1.svg)

Is that 38.35°? **No.** There are 60 minutes in a degree, so $\dfrac{35}{60} = 0.583$, and the angle is **38.583°**.

## Angle blocks
<!-- bite: df8019b7-5b96-485a-9945-34cde665d50c -->

How do you check that a protractor is right? You need an angle that you can trust.

> **Angle blocks, also called angle gauges, are hardened steel wedges, each made to one exact angle, that are put together to build other angles.**

**Hardened** means heated and cooled so that the steel is very hard and doesn't wear. A common set has five blocks in degrees and four in minutes, with some smaller ones:

- Degrees: **1, 3, 9, 27, 41**
- Minutes: **1, 3, 9, 27**

![Two wedges of 27 degrees and 9 degrees. Pointing the same way they add up to 36 degrees. With one turned round they give 18 degrees.](images/ang-blocks.svg)

So few blocks can make so many angles because of one trick. **Point both thin ends the same way, and the angles add. Turn one round, and it subtracts.**

## Worked example 2: building an angle
<!-- bite: 50730b67-ba7a-44d0-85b4-eebb6fbcebb5 -->

**Use the blocks 1, 3, 9, 27 and 41 degrees and 1, 3, 9 and 27 minutes to make (a) 37° and (b) 23° 12′.**

**(a)** Start with the block nearest below: 27. You still need 10, and $9 + 1 = 10$.

$$\begin{aligned}
\text{Angle} &= \text{blocks added} - \text{blocks turned round} &&\text{put the blocks in} \\
&= 27° + 9° + 1° &&\text{add} \\
&= \mathbf{37°}
\end{aligned}$$

**(b)** For 23, no blocks add up nicely, but 27 is only 4 too many. Turn $3$ and $1$ round. For the minutes, $9 + 3 = 12$.

$$\begin{aligned}
\text{Angle} &= \text{blocks added} - \text{blocks turned round} &&\text{put the blocks in} \\
&= (27° + 9' + 3') - (3° + 1°) &&\text{add each bracket} \\
&= 27° \, 12' - 4° &&\text{subtract} \\
&= \mathbf{23° \, 12'}
\end{aligned}$$

![Two stacks of wedges. The first adds 27, 9 and 1 to make 37 degrees. The second takes 3 and 1 away from 27 to make 23, and adds 9 and 3 minutes.](images/ang-ex2.svg)

## Slip gauges
<!-- bite: 154241e6-5875-4a1d-a214-11c9d5980af0 -->

The same idea works for lengths.

> **Slip gauges, also called gauge blocks, are hardened steel blocks with two very flat, parallel faces, a known exact distance apart.**

**Parallel** means the same distance apart everywhere, like railway lines.

The faces are so flat that if you slide one block onto another, they stick together with no glue. This is called **wringing**. The stack then behaves like one solid block.

![Four slip gauges wrung together into one stack, with their sizes beside them. The total is 41.275 mm.](images/ang-slips.svg)

## The blocks in the box
<!-- bite: dccb93d8-30e7-4903-b5f7-f22fcacd4422 -->

One common set has 87 blocks:

| Sizes (mm) | Step | How many |
| :--- | :-: | :-: |
| 1.001 to 1.009 | 0.001 | 9 |
| 1.01 to 1.49 | 0.01 | 49 |
| 0.5 to 9.5 | 0.5 | 19 |
| 10 to 100 | 10 | 10 |

Slip gauges are used to check micrometers, and to set machines.

## Building a length: start from the last digit
<!-- bite: 352553b5-335c-4586-8507-8bce3112d015 -->

Use as few blocks as you can, because each join can add a tiny error. The method is to **get rid of the last digit first**, then the next one.

1. Choose a block that ends in the same last digit. Subtract it.
2. Do the same with what is left.
3. Finish with a big block.

**The trap:** if you start from the big end, you get stuck with a small piece that no block can fill.

## Worked example 3: a stack of 41.275 mm
<!-- bite: 15ea6d7d-a088-4328-b3fc-816b41d7f01b -->

**Build 41.275 mm from the 87-piece set.**

The last digit is a 5 in the third place, so take the **1.005** block.

$$\begin{aligned}
\text{Left} &= \text{size} - \text{block} &&\text{put the values in} \\
&= 41.275 - 1.005 &&\text{subtract} \\
&= 40.27
\end{aligned}$$

Now remove the .27, with the **1.27** block.

$$\begin{aligned}
\text{Left} &= \text{size} - \text{block} &&\text{put the values in} \\
&= 40.27 - 1.27 &&\text{subtract} \\
&= 39
\end{aligned}$$

Now 39 is **9** and **30**.

$$\begin{aligned}
\text{Stack} &= \text{sum of the blocks} &&\text{put the blocks in} \\
&= 1.005 + 1.27 + 9 + 30 &&\text{add} \\
&= \mathbf{41.275 \text{ mm}}
\end{aligned}$$

That is four blocks. The picture of the slip gauges shows this stack.

## Worked example 4: a stack that nearly goes wrong
<!-- bite: d23c4ef1-373f-44a1-b7ab-d1528240617f -->

**Build 26.38 mm.**

There is no third decimal place, so the 1.00-something blocks are not needed. Start with **1.38**.

$$\begin{aligned}
\text{Left} &= \text{size} - \text{block} &&\text{put the values in} \\
&= 26.38 - 1.38 &&\text{subtract} \\
&= 25
\end{aligned}$$

Now 25 is **5** and **20**.

$$\begin{aligned}
\text{Stack} &= \text{sum of the blocks} &&\text{put the blocks in} \\
&= 1.38 + 5 + 20 &&\text{add} \\
&= \mathbf{26.38 \text{ mm}}
\end{aligned}$$

![Two attempts at 26.38 mm. Starting with 20 and 6 leaves 0.38, and no block is that small. Starting with 1.38 works.](images/ang-ex4.svg)

If you had started with 20 and 6, you would need a block of 0.38 mm. There isn't one.

## The sine bar
<!-- bite: c6a8c6c2-ce40-4a68-9d89-ec1849632392 -->

Now join the two ideas. Slip gauges give an exact **height**, and a height can make an exact **angle**.

> **A sine bar is a straight steel bar resting on two equal rollers a known distance apart, used with slip gauges to set or measure an angle.**

![A sine bar 100 mm between rollers. One roller sits on a flat table and the other on slip gauges 50 mm high, so the bar slopes at 30 degrees.](images/ang-sine.svg)

One roller sits on the table, and the other on a stack of slip gauges. That makes a right-angled triangle. The bar is the longest side, $L$, and the stack is the height, $h$. **Sine** is the height divided by the longest side:

$$\sin\theta = \frac{h}{L}$$

Here $\theta$ ("theta") is the angle. In the picture, $\dfrac{50}{100} = 0.5$, and the angle whose sine is 0.5 is 30°.

## Worked example 5: setting 20 degrees
<!-- bite: 8544af8f-e27d-415d-8e40-74b606aca84e -->

**A sine bar has rollers 200 mm apart. What stack sets the bar at 20°, to the nearest 0.001 mm? Which slip gauges make it?**

$$\begin{aligned}
\sin\theta &= \frac{h}{L} &&\text{multiply both sides by } L \\
h &= L \sin\theta &&\text{put the values in} \\
&= 200 \times \sin 20° &&\text{find the sine} \\
&= 200 \times 0.342020 &&\text{multiply} \\
&= \mathbf{68.404 \text{ mm}}
\end{aligned}$$

Now the blocks, last digit first: **1.004** leaves 67.4, **1.4** leaves 66, and then **6** and **60**.

![A sine bar 200 mm long at 20 degrees on a stack 68.404 mm high, made from blocks of 1.004, 1.4, 6 and 60 mm.](images/ang-ex5.svg)

## The dial gauge
<!-- bite: 7685b35e-1d0d-45bc-a165-ac61d1200ce0 -->

Sometimes you don't need the size. You only want to know whether a face is **flat**, or whether a bar runs **true**.

> **A dial gauge is a tool with a small plunger that moves a pointer round a clock face, to show tiny changes in height.**

![A dial gauge on a stand. Its plunger touches a round bar, and the pointer swings between minus 3 and plus 5 divisions.](images/ang-dial.svg)

A usual dial moves one division for 0.01 mm. Turn the bar slowly and watch the needle.

$$\begin{aligned}
\text{Total movement} &= \text{highest} - \text{lowest} &&\text{put the divisions in} \\
&= 5 - (-3) &&\text{subtract} \\
&= 8 \text{ divisions} &&\text{multiply by 0.01 mm} \\
&= \mathbf{0.08 \text{ mm}}
\end{aligned}$$

If the needle doesn't move, the bar runs true.

## Check your understanding
<!-- bite: db5fc2ab-5090-490a-a079-572118d5a273 -->

1. <!-- q: mcq id="71b9e173" -->
   An angle on a bevel protractor is 52° 30′. What is it in degrees only?

   - [ ] 52.30°
   - [x] 52.5°
   - [ ] 52.05°
   - [ ] 82°

   <details><summary>Answer</summary>

   30 minutes is half of 60, so it is half a degree.

   </details>

2. <!-- q: mcq id="bfab23a6" -->
   You turn one angle block round, so that its thin end points the other way. What does it do now?

   - [ ] It adds its angle
   - [x] It subtracts its angle
   - [ ] It doubles its angle
   - [ ] Nothing

   <details><summary>Answer</summary>

   Pointing the same way, wedges add. Turned round, a wedge takes its angle away. That is why a few blocks can make so many angles.

   </details>

3. <!-- q: gap id="35858077" answers="wringing" -->
   Sliding two slip gauges together until they stick, with no glue, is called ___.

   <details><summary>Answer</summary>

   Wringing. It works because the faces are so flat and clean.

   </details>

4. <!-- q: open id="234815dc" -->
   Why do you build a slip gauge stack from the last digit, and not from the biggest block?

   <details><summary>Answer</summary>

   The blocks that carry the hundredths and thousandths are all bigger than 1 mm. If you start with the big ones, the piece left over at the end can be smaller than any block. Removing the last digit first leaves a round number, which the bigger blocks can always make.

   </details>

5. <!-- q: open id="9fd79d4d" -->
   Would you use slip gauges to measure a chair leg? Say why.

   <details><summary>Answer</summary>

   No. A chair leg needs only a rule or a tape. Slip gauges are standards. They are for checking and setting other tools, and using them on rough things scratches the faces, so they no longer stick or read true.

   </details>

## Check your understanding: worked problems
<!-- bite: b12383e1-53a0-493a-bd0c-a0a7562ab610 -->

1. <!-- q: exact id="88a82b10" answer="38.75" accept="38.75 degrees" -->
   A bevel protractor reads to 5′. The vernier's zero is just past 38°, and the ninth vernier line is in line. Give the angle in degrees, as a decimal.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Angle} &= \text{main scale} + (\text{line} \times \text{least count}) &&\text{put the values in} \\
   &= 38° + (9 \times 5') &&\text{multiply} \\
   &= 38° \, 45' &&\text{divide the minutes by 60} \\
   &= 38° + 0.75° &&\text{add} \\
   &= \mathbf{38.75°}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="c6e241c2" answer="1.46" accept="1.46 mm" -->
   You build 33.468 mm from an 87-piece set (1.001 to 1.009, 1.01 to 1.49, 0.5 to 9.5 in halves, and tens). The first block is 1.008 mm. Which second block, between 1.01 and 1.49, leaves a whole number of millimetres?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Left} &= \text{size} - \text{block} &&\text{put the values in} \\
   &= 33.468 - 1.008 &&\text{subtract} \\
   &= 32.46
   \end{aligned}$$

   To remove the .46, use the **1.46** block. That leaves 31, and the 1 and 30 blocks make it.

   </details>

3. <!-- q: exact id="f9dbc7d9" answer="25.882" sigfigs="4" accept="25.882 mm" -->
   A sine bar has rollers 100 mm apart. What stack height, in mm, sets it at 15°? ($\sin 15° = 0.258819$)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sin\theta &= \frac{h}{L} &&\text{multiply both sides by } L \\
   h &= L \sin\theta &&\text{put the values in} \\
   &= 100 \times 0.258819 &&\text{multiply} \\
   &= \mathbf{25.882 \text{ mm}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="a8fe12f3" answer="14" -->
   You have angle blocks of 1°, 3°, 9°, 27° and 41°. You put the 41° block down and turn the 27° block round on top of it. What angle, in degrees, do you get?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Angle} &= \text{blocks added} - \text{blocks turned round} &&\text{put the blocks in} \\
   &= 41° - 27° &&\text{subtract} \\
   &= \mathbf{14°}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: a0920ddd-3036-418b-a5d6-54fbbf36dfd4 -->

1. <!-- card: id="a9347cb0" --> How many minutes are in one degree?

   <details><summary>Answer</summary>

   60.

   </details>

2. <!-- card: id="deedb1fa" --> What is the least count of a vernier bevel protractor?

   <details><summary>Answer</summary>

   5 minutes.

   </details>

3. <!-- card: id="04ad8dc9" --> What are slip gauges?

   <details><summary>Answer</summary>

   Hardened steel blocks with two very flat, parallel faces, a known exact distance apart.

   </details>

4. <!-- card: id="55b2960a" --> What is wringing?

   <details><summary>Answer</summary>

   Sliding very flat blocks together so that they stick with no glue.

   </details>

5. <!-- card: id="aaa76331" --> State the sine bar formula.

   <details><summary>Answer</summary>

   $\sin\theta = \dfrac{h}{L}$: stack height divided by the distance between the rollers.

   </details>

6. <!-- card: id="270c14f8" --> What does a dial gauge show?

   <details><summary>Answer</summary>

   Tiny changes in height, such as whether a bar runs true.

   </details>

## Before moving on
<!-- bite: dc6fd717-31c2-4c5f-96b4-819038413276 -->

You are done when you can, with the lesson closed:

- [ ] Read an angle in degrees and minutes, and change it to a decimal.
- [ ] Build an angle and a length from blocks.
- [ ] Find the stack for a sine bar.
- [ ] Say what a dial gauge is for.

You can measure anything on the bench now. Next you will change its shape by hand. **Next:** [[engineering-drawing-and-workshop-practice/09-fitting-shop-hand-tools|Fitting Shop Hand Tools]].

## Related
<!-- bite: f46cab91-13af-407c-b23f-7ea312fc00c5 -->

- [[engineering-drawing-and-workshop-practice/14-machine-shop-2|Machine Shop 2: Milling, Shaping, Grinding and Power Tools]]: where these angles are cut

## About this lesson
<!-- bite: 480a0c53-9767-4e3c-bb58-b0465b06be03 -->

**Level:** Foundation. Part 2 of 2 on measuring tools. **Covers:** the protractor, the bevel protractor, angle blocks, slip gauges, the sine bar and the dial gauge. **Sources:** the 87-piece slip gauge set (9 + 49 + 19 + 10 blocks) and the rule of starting from the last digit follow the Indian fitter trade manuals; the angle block sizes are the usual 13-piece set, whose four smallest blocks, in seconds, are left out here. Every stack is checked, and every picture drawn, by `scripts/diagrams/workshop_hand.py`.
