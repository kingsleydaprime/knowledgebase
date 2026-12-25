---
id: 2deebfe5-5f90-45ab-8f0c-ff69e93b90c4
---

# Measuring Tools 1: Rule, Vernier Caliper and Micrometer

**A steel rule measures to half a millimetre, a vernier caliper to a few hundredths, and a micrometer to one hundredth.**

## Before you start
<!-- bite: e538e89f-7a92-4c10-a8d4-7f8c6c6735f9 -->

- You can add, subtract and multiply decimals.
- You know that 1 cm is 10 mm. In the workshop, everything is in **millimetres**.

**What you will be able to do after this lesson:**

1. Use a steel rule without the usual mistakes.
2. Name the parts of a vernier caliper and a micrometer.
3. Read both of them, and correct a zero error.
4. Choose the right tool for a job.

## What measuring is
<!-- bite: b7e7be8a-3dbc-4e38-b1b1-25390ee58a04 -->

You buy a new lid for your pot, and it doesn't fit. Somebody measured badly, or didn't measure at all. In a workshop that same small mistake makes a shaft that won't go into its hole.

> **Measuring is comparing a size with a known standard, to find out how many units it is.**

The **standard** is a length that everyone agrees on, such as the millimetre. The marks on your rule are copies of it.

## The steel rule
<!-- bite: a8554712-a062-42f9-9524-d638b7e3a084 -->

![A steel rule against a bar. The bar runs from the 10 mm mark to the 47 mm mark, so it is 37 mm long. An eye straight above reads correctly, and an eye at the side reads wrongly.](images/meas-rule.svg)

A steel rule is marked in millimetres, and often in half millimetres. Three things spoil the reading:

- **A worn end.** The end of the rule rubs away. Start from the 10 mm mark, and subtract 10.
- **Looking from the side.** The mark seems to move. This mistake is called **parallax**. Look straight down.
- **A tilted rule.** It reads too long. Lay it along the edge.

## The smallest step a tool can read
<!-- bite: a06a69f4-69da-44f4-aed0-2bbfe5885e55 -->

> **The least count of a measuring tool is the smallest change in size that it can show.**

You may also see it called the **resolution**. A rule marked in millimetres has a least count of 1 mm. You can't honestly read 24.37 mm with it. The .37 would be a guess.

![Three bars showing the least count: rule 0.5 mm, vernier caliper 0.02 mm and micrometer 0.01 mm, beside a hair of about 0.07 mm.](images/meas-least.svg)

A shaft that must fit a bearing needs better than half a millimetre. So how do you read hundredths of a millimetre with your eye? There are two clever ideas, and each one has its own tool.

## The vernier caliper
<!-- bite: 93997ead-a274-467f-9e54-d7b01c86b69c -->

![A vernier caliper. The labels are outside jaws, inside jaws, depth rod, main scale, vernier scale, locking screw and thumb wheel.](images/meas-vernier.svg)

> **A vernier caliper is a measuring tool with one fixed jaw and one sliding jaw, and a second small scale on the slider that reads parts of a millimetre.**

One tool measures three things:

- The **outside jaws** measure the thickness of a bar.
- The **inside jaws** measure the width of a hole.
- The **depth rod** slides out of the end to measure how deep a hole is.

The **main scale** is on the beam, in whole millimetres. The **vernier scale** is the small one that moves with the jaw.

## How the vernier scale works
<!-- bite: 308bc3a4-4258-4acc-8de4-10584730708d -->

Here is the trick. On the vernier scale, 50 divisions take up exactly 49 mm. So each one is a little **shorter** than 1 mm.

$$\begin{aligned}
\text{Least count} &= \text{1 main division} - \text{1 vernier division} &&\text{put the lengths in} \\
&= 1 - \frac{49}{50} &&\text{work out the fraction} \\
&= 1 - 0.98 &&\text{subtract} \\
&= \mathbf{0.02 \text{ mm}}
\end{aligned}$$

![A simple vernier with 10 divisions in 9 mm. When the jaw moves 0.3 mm, the third vernier line meets a main scale line.](images/meas-trick.svg)

The picture uses an easier vernier: 10 divisions in 9 mm, so its least count is 0.1 mm. Move the jaw by 0.3 mm, and the **third** line meets a line above it. The line that meets tells you the hidden part.

## Reading a vernier caliper: the steps
<!-- bite: 4dd73084-7d8b-45fc-aea1-c1e781b7b794 -->

1. **Main scale:** read the last whole millimetre **before** the vernier's zero.
2. **Vernier scale:** find the one vernier line that is exactly in line with a line on the main scale. Count which line it is.
3. **Multiply** that count by the least count.
4. **Add** the two.

$$\text{Reading} = \text{main scale} + (\text{matching line} \times \text{least count})$$

**The trap:** the matching line's place on the **main** scale doesn't matter. You only count along the vernier.

## Worked example 1: a steel bar
<!-- bite: 80e9fd5d-0cae-4196-8a0f-a9b9b073531b -->

**The least count is 0.02 mm. The vernier's zero is just past 23 mm, and vernier line 17 is in line. How thick is the bar?**

$$\begin{aligned}
\text{Reading} &= \text{main} + (\text{line} \times \text{least count}) &&\text{put the values in} \\
&= 23 + (17 \times 0.02) &&\text{multiply} \\
&= 23 + 0.34 &&\text{add} \\
&= \mathbf{23.34 \text{ mm}}
\end{aligned}$$

![A vernier with its zero just past 23 mm. Line 17 of the vernier is in line with a main scale line.](images/meas-ex1.svg)

## Worked example 2: a different vernier
<!-- bite: 30807c01-d192-4727-a35b-0ae2045407fe -->

**An older caliper has 20 divisions on the vernier, and they take up 19 mm. The zero is just past 8 mm, and line 13 is in line. Find the reading.**

This one has its own least count, so find that first.

$$\begin{aligned}
\text{Least count} &= \text{1 main division} - \text{1 vernier division} &&\text{put the lengths in} \\
&= 1 - \frac{19}{20} &&\text{work it out} \\
&= \mathbf{0.05 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{Reading} &= \text{main} + (\text{line} \times \text{least count}) &&\text{put the values in} \\
&= 8 + (13 \times 0.05) &&\text{multiply} \\
&= 8 + 0.65 &&\text{add} \\
&= \mathbf{8.65 \text{ mm}}
\end{aligned}$$

![A vernier of 20 divisions with its zero just past 8 mm. Line 13 is in line.](images/meas-ex2.svg)

If you use 0.02 out of habit, you get 8.26 mm, and that is nearly 0.4 mm wrong. **Check the least count first.** It is usually printed on the tool.

## When closed jaws don't read zero
<!-- bite: 8f33c0e8-5196-412a-b827-4cef533e201f -->

Close the jaws completely. The tool should read 0. If it doesn't, it has a **zero error**, like a bathroom scale that shows 2 kg before you stand on it.

$$\text{True size} = \text{reading} - \text{zero error}$$

![Closed jaws in two cases. A positive error: the vernier zero is to the right of the main zero. A negative error: it is to the left.](images/meas-zero.svg)

- **Positive error:** closed, it reads more than 0. Every reading is too big, so you subtract.
- **Negative error:** the vernier's zero stops **before** the main zero. Every reading is too small. You subtract a minus number, so you **add**.

## Worked example 3: a caliper with a zero error
<!-- bite: ddc786ff-3e79-4277-b947-9e60e5729c90 -->

**A caliper reads 0.06 mm when it is closed. On a pipe it reads 42.18 mm. A second caliper has a zero error of −0.04 mm, and it reads 42.08 mm. What does each one say the true size is?**

$$\begin{aligned}
\text{True size} &= \text{reading} - \text{zero error} &&\text{put the first caliper's values in} \\
&= 42.18 - 0.06 &&\text{subtract} \\
&= \mathbf{42.12 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{True size} &= \text{reading} - \text{zero error} &&\text{put the second caliper's values in} \\
&= 42.08 - (-0.04) &&\text{minus a minus is plus} \\
&= 42.08 + 0.04 &&\text{add} \\
&= \mathbf{42.12 \text{ mm}}
\end{aligned}$$

![Two calipers read 42.18 and 42.08 on the same pipe. After correction, both give 42.12 mm.](images/meas-ex3.svg)

The two tools disagreed, but after the correction they give the same answer.

## The micrometer
<!-- bite: e1141217-e35c-4188-959f-b786385db6dc -->

The second clever idea is a **screw**. Turn a bottle cap once, and it moves up only a little. A micrometer uses that small, steady movement to measure.

![A micrometer. The labels are frame, anvil, spindle, sleeve, thimble, ratchet and lock.](images/meas-micrometer.svg)

> **A micrometer screw gauge is a measuring tool that turns a fine screw to close a gap on the job, and reads the size from how far the screw has turned.**

- The **frame** is the U shape. The job goes between the **anvil**, which doesn't move, and the **spindle**, which does.
- The **sleeve** carries the main scale, in half millimetres.
- The **thimble** is the part that you turn. It has 50 divisions round its edge.
- The **ratchet** clicks and slips when the grip is firm enough. Without it, a strong person measures smaller than a weak one.

## How the micrometer reads hundredths
<!-- bite: fb985ec5-b8aa-4b6d-8bd6-1265cb10ad5a -->

The distance that a screw moves in one turn is its **pitch**. Here it is 0.5 mm, and one turn is 50 divisions on the thimble.

$$\begin{aligned}
\text{Least count} &= \frac{\text{pitch}}{\text{thimble divisions}} &&\text{put the values in} \\
&= \frac{0.5}{50} &&\text{divide} \\
&= \mathbf{0.01 \text{ mm}}
\end{aligned}$$

To read it, add the sleeve and the thimble:

$$\text{Reading} = \text{sleeve} + (\text{thimble line} \times 0.01)$$

![A micrometer scale. The sleeve shows 5 whole millimetres and a half-millimetre mark, and thimble line 28 is on the centre line: 5.78 mm.](images/meas-micro-read.svg)

Here the sleeve shows 5 mm **and** one half mark, so 5.5 mm. Thimble line 28 is on the centre line. That gives $5.5 + 0.28 = 5.78$ mm.

**The trap:** if you miss the half mark, you are wrong by 0.5 mm. Look under the line before you write.

## Worked example 4: a wire and a pin
<!-- bite: 7a47c96b-fc7e-4231-bae8-b649c59ed5fe -->

**(a) On a wire, the sleeve shows 2 mm and no half mark, and thimble line 36 is on the line. (b) On a pin, the sleeve shows 11 mm and a half mark, and thimble line 7 is on the line. Read both.**

$$\begin{aligned}
\text{Reading (a)} &= \text{sleeve} + (\text{thimble line} \times 0.01) &&\text{put the values in} \\
&= 2 + (36 \times 0.01) &&\text{multiply, then add} \\
&= \mathbf{2.36 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{Reading (b)} &= \text{sleeve} + (\text{thimble line} \times 0.01) &&\text{put the values in} \\
&= 11.5 + (7 \times 0.01) &&\text{multiply, then add} \\
&= \mathbf{11.57 \text{ mm}}
\end{aligned}$$

![Two micrometer scales. The first shows 2 mm and thimble line 36. The second shows 11.5 mm and thimble line 7.](images/meas-ex4.svg)

## Worked example 5: a micrometer with a zero error
<!-- bite: c8b725be-a0f0-4d68-9d73-45d9f8b6f9c0 -->

**Closed, a micrometer reads 0.03 mm. On a sheet, the sleeve shows 1 mm and a half mark, and thimble line 22 is on the line. How thick is the sheet?**

$$\begin{aligned}
\text{Reading} &= \text{sleeve} + (\text{thimble line} \times 0.01) &&\text{put the values in} \\
&= 1.5 + (22 \times 0.01) &&\text{multiply, then add} \\
&= 1.72 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
\text{True size} &= \text{reading} - \text{zero error} &&\text{put the values in} \\
&= 1.72 - 0.03 &&\text{subtract} \\
&= \mathbf{1.69 \text{ mm}}
\end{aligned}$$

![A micrometer scale at 1.72 mm, with an arrow that takes away the zero error of 0.03 to give 1.69 mm.](images/meas-ex5.svg)

## Which tool for which job?
<!-- bite: 77ba10e8-2aba-492a-9b0e-4b34c818b53f -->

| Tool | Least count | Use it for |
| :--- | :-: | :--- |
| Steel tape | 1 mm | long things: a door, a room |
| Steel rule | 0.5 mm | marking out, rough sizes |
| Vernier caliper | 0.02 or 0.05 mm | outside, inside and depth |
| Micrometer | 0.01 mm | small outside sizes that must be right: shafts, wire, sheet |

**Look after them.** Wipe the job and the jaws first. Never measure a job that is hot, turning or still has sharp bits on its edge. Don't use a caliper as a spanner. Put it back in its box, with the jaws slightly open.

## Check your understanding
<!-- bite: 0fc65d72-5670-4fc8-b000-ea907ad01890 -->

1. <!-- q: mcq id="cec1108e" -->
   A bar runs from the 10 mm mark to the 64 mm mark of a rule. How long is it?

   - [ ] 64 mm
   - [x] 54 mm
   - [ ] 74 mm
   - [ ] 53 mm

   <details><summary>Answer</summary>

   You started at 10, so subtract it: $64 - 10 = 54$ mm. Starting there avoids the worn end of the rule.

   </details>

2. <!-- q: mcq id="243b3c23" -->
   Which part of a vernier caliper measures the width of a hole?

   - [ ] The outside jaws
   - [ ] The depth rod
   - [x] The inside jaws
   - [ ] The locking screw

   <details><summary>Answer</summary>

   The small inside jaws open against the walls of the hole. The depth rod measures how deep it is.

   </details>

3. <!-- q: gap id="1a6c38f8" answers="ratchet" -->
   On a micrometer, the ___ slips when the grip is firm enough, so that everyone presses equally hard.

   <details><summary>Answer</summary>

   Ratchet. Pressing too hard bends the frame a little and squeezes the job, and the reading comes out too small.

   </details>

4. <!-- q: open id="e967bb50" -->
   Why can a micrometer read smaller steps than a steel rule, when both are read by eye?

   <details><summary>Answer</summary>

   Its screw makes a small movement look big. One turn moves the spindle only 0.5 mm, but the edge of the thimble travels right round a circle, with room for 50 marks. Each mark is then worth 0.01 mm.

   </details>

5. <!-- q: mcq id="41e90b5c" -->
   A closed caliper has a negative zero error of −0.02 mm. What do you do to each reading?

   - [ ] Subtract 0.02 mm
   - [x] Add 0.02 mm
   - [ ] Multiply by 0.02
   - [ ] Nothing, because it is too small to matter

   <details><summary>Answer</summary>

   True size = reading − zero error, and minus a minus is plus. The tool reads too small, so you add.

   </details>

## Check your understanding: worked problems
<!-- bite: f223074d-a341-4a63-8f07-205128997ed5 -->

1. <!-- q: exact id="4bea9da9" answer="31.46" accept="31.46 mm" -->
   A vernier caliper has a least count of 0.02 mm. The vernier's zero is just past 31 mm, and vernier line 23 is in line. What is the reading in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Reading} &= \text{main} + (\text{line} \times \text{least count}) &&\text{put the values in} \\
   &= 31 + (23 \times 0.02) &&\text{multiply} \\
   &= 31 + 0.46 &&\text{add} \\
   &= \mathbf{31.46 \text{ mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="0c1d9362" answer="0.1" accept="0.1 mm" -->
   On a vernier scale, 10 divisions take up 9 mm. What is the least count in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Least count} &= \text{1 main division} - \text{1 vernier division} &&\text{put the lengths in} \\
   &= 1 - \frac{9}{10} &&\text{work it out} \\
   &= \mathbf{0.1 \text{ mm}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="32444426" answer="7.94" accept="7.94 mm" -->
   A micrometer's sleeve shows 7 mm and a half mark. Thimble line 44 is on the centre line, and each line is 0.01 mm. What is the reading in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Reading} &= \text{sleeve} + (\text{thimble line} \times 0.01) &&\text{put the values in} \\
   &= 7.5 + (44 \times 0.01) &&\text{multiply} \\
   &= 7.5 + 0.44 &&\text{add} \\
   &= \mathbf{7.94 \text{ mm}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="db0c0d76" answer="15.35" accept="15.35 mm" -->
   A micrometer has a zero error of −0.03 mm. It reads 15.32 mm on a pin. What is the true size in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{True size} &= \text{reading} - \text{zero error} &&\text{put the values in} \\
   &= 15.32 - (-0.03) &&\text{minus a minus is plus} \\
   &= 15.32 + 0.03 &&\text{add} \\
   &= \mathbf{15.35 \text{ mm}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 3b59c0ba-f08b-4f31-9fc9-6842220c573a -->

1. <!-- card: id="252e06d7" --> What is the least count of a measuring tool?

   <details><summary>Answer</summary>

   The smallest change in size that it can show.

   </details>

2. <!-- card: id="a4a11a69" --> How do you find the least count of a vernier?

   <details><summary>Answer</summary>

   One main scale division minus one vernier division.

   </details>

3. <!-- card: id="93bfca76" --> State the formula for a vernier reading.

   <details><summary>Answer</summary>

   Main scale + (matching line × least count).

   </details>

4. <!-- card: id="340f0038" --> How do you find the least count of a micrometer?

   <details><summary>Answer</summary>

   Pitch of the screw ÷ number of divisions on the thimble.

   </details>

5. <!-- card: id="34a72979" --> How do you correct a zero error?

   <details><summary>Answer</summary>

   True size = reading − zero error.

   </details>

6. <!-- card: id="5a8a194d" --> What is parallax?

   <details><summary>Answer</summary>

   A wrong reading that comes from looking at the scale from the side.

   </details>

## Before moving on
<!-- bite: 67efa07d-8368-4a88-924e-ab749697003c -->

You are done when you can, with the lesson closed:

- [ ] Sketch and label a vernier caliper and a micrometer.
- [ ] Find the least count of each, and read both.
- [ ] Correct a positive and a negative zero error.
- [ ] Choose the tool for a door, a shaft and a hole.

Everything here measured a **length**. But a roof, a tool tip and a V groove are all about **angles**. And how do you know that the micrometer itself is telling the truth? **Next:** [[engineering-drawing-and-workshop-practice/15-measuring-tools-2|Measuring Tools 2: Angles and Gauge Blocks]].

## Related
<!-- bite: 5a786e19-2d02-44cb-9b00-80680e231a49 -->

- [[physics/03-errors-and-graphs|Errors and Graphs]]: what to do with the uncertainty that every reading still has

## About this lesson
<!-- bite: d30a6b73-bf4f-466d-a5f5-d551e05de5cd -->

**Level:** Foundation. Part 1 of 2 on measuring tools. **Covers:** the steel rule, least count, the vernier caliper, the micrometer and zero errors. The zero error convention (true size = reading − zero error) is the usual one in school physics. Every reading is checked, and every scale drawn to size, by `scripts/diagrams/workshop_hand.py`.
