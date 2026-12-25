---
id: fc1ea41f-24cc-4cbf-9f2e-c65bf017b8be
---

# Machine Shop 1: The Lathe and the Drill

**A lathe turns the job against a still tool to make round parts, and a drilling machine turns the tool into a still job to make round holes.**

## Before you start
<!-- bite: 10aa1ff1-8dec-438d-849f-f377afbd2dcb -->

- You know that the distance round a circle is $\pi$ times its diameter.
- You can rearrange a simple formula.

**What you will be able to do after this lesson:**

1. Label a lathe and a drilling machine from a sketch, and say what each part does.
2. Name the main jobs that each one does.
3. Choose the right speed in turns per minute.
4. Work out how long a cut takes.

## What a machine tool is
<!-- bite: f2b32355-5cfa-4037-ae02-579473172975 -->

Peel an orange with a knife. The knife is still, and you turn the orange. A long strip comes off. A lathe does the same to a steel bar.

> **A machine tool is a power-driven machine that shapes a solid part by cutting material away from it.**

**Think of it like this:** a sculptor starts with a big stone and removes everything that isn't the statue.

**Where the picture stops working.** A sculptor works by eye. A machine tool can cut to a few hundredths of a millimetre, less than the thickness of a hair.

## The workpiece, the tool and the chips
<!-- bite: cec30648-5b0b-4141-972c-eebec59d6e51 -->

- The part being shaped is called the **workpiece**, or the job.
- The hard, sharp piece that cuts is the **cutting tool**.
- The strips and bits that come off are called **chips**, or **swarf**.

![A tool presses into a moving steel surface. A chip curls up along the face of the tool, and a thinner bar is left behind.](images/shop-chip.svg)

## Who moves, the job or the tool?
<!-- bite: 456e1414-4da7-4de9-bd19-f230d9d9c0f2 -->

Every machine tool needs a fast movement that cuts, and a slow one that brings fresh metal to the tool. Machines differ in **which part** makes each movement.

| Machine | Fast cutting movement | Slow feeding movement | Makes |
| :--- | :--- | :--- | :--- |
| Lathe | the job **turns** | the tool slides along | round bars, cones, threads |
| Drilling machine | the drill **turns** | the drill moves down | round holes |
| Milling machine | the cutter **turns** | the table slides | flat faces, slots, gears |
| Shaping machine | the tool goes to and fro | the table steps across | flat faces |
| Grinding machine | the stone **turns** | the table slides | very smooth, exact faces |

The first two are in this lesson.

## Speed, feed and depth of cut
<!-- bite: ce630209-1274-49a6-8a7f-411a05dc74d3 -->

You choose three things before every cut.

> **Cutting speed is how fast the metal passes the cutting edge, in metres per minute. Feed is how far the tool moves along for each turn. Depth of cut is how deep the tool goes into the metal.**

![A bar turns in a lathe. The cutting speed is marked round the bar, the feed along it, and the depth of cut into it.](images/shop-three.svg)

- **Too fast:** the tool gets hot and goes blunt.
- **Too slow:** you waste time, and the surface comes out rough.
- **A big feed or depth** removes metal quickly but leaves a rough surface. This is a **roughing** cut.
- **A small feed and depth** leave it smooth. This is a **finishing** cut.

## From cutting speed to turns per minute
<!-- bite: 3a7fa324-fe5c-4091-af33-ff4797b71306 -->

The table gives a speed in metres per minute. But the machine is set in **revolutions per minute** (rev/min), which means turns per minute. In one turn, the surface moves once round the circle: $\pi D$.

$$V = \frac{\pi D N}{1000} \qquad\text{so}\qquad N = \frac{1000V}{\pi D}$$

- $V$ is the cutting speed in metres per minute.
- $D$ is the diameter in millimetres: of the **job** on a lathe, and of the **drill** on a drilling machine.
- $N$ is the turns per minute. The 1000 changes metres to millimetres.

Good starting speeds for tools of **high-speed steel**, the common grey tool steel:

| Metal | mild steel | grey cast iron | brass | aluminium |
| :--- | :-: | :-: | :-: | :-: |
| $V$ (m/min) | 25 | 25 | 45 | 75 |

**Softer metal, higher speed. Bigger diameter, fewer turns.**

## Worked example 1: speed for a steel bar
<!-- bite: d65adb29-d6e5-4e13-bbd7-0a6a49b93aaa -->

**A mild steel bar 50 mm in diameter is turned at 25 m/min. Find the turns per minute. The lathe has 65, 100, 155, 240 and 370 rev/min. Which do you set?**

$$\begin{aligned}
N &= \frac{1000V}{\pi D} &&\text{put the values in} \\
&= \frac{1000 \times 25}{\pi \times 50} &&\text{multiply the top and the bottom} \\
&= \frac{25\,000}{157.1} &&\text{divide} \\
&= \mathbf{159 \text{ rev/min}}
\end{aligned}$$

![A 50 mm bar. One turn moves the surface 157 mm, and 159 turns move it 25 m.](images/shop-ex1.svg)

Set **155**, the nearest speed that isn't higher. Going a little slower is kinder to the tool.

## Worked example 2: speed for two drills
<!-- bite: 45ea3e16-6643-408f-8a6e-e911af4bb2c5 -->

**You drill brass at 45 m/min. Find the turns per minute for a 10 mm drill and for a 20 mm drill.**

$$\begin{aligned}
N &= \frac{1000V}{\pi D} &&\text{put the values for the 10 mm drill in} \\
&= \frac{1000 \times 45}{\pi \times 10} &&\text{work it out} \\
&= \mathbf{1432 \text{ rev/min}}
\end{aligned}$$

$$\begin{aligned}
N &= \frac{1000V}{\pi D} &&\text{put the values for the 20 mm drill in} \\
&= \frac{1000 \times 45}{\pi \times 20} &&\text{work it out} \\
&= \mathbf{716 \text{ rev/min}}
\end{aligned}$$

![Two drills. The 10 mm drill turns at 1432 and the 20 mm drill at 716 turns a minute, and the edges move equally fast.](images/shop-ex2.svg)

Twice the diameter needs **half** the turns. A beginner who leaves the machine on the small drill's speed burns the big drill.

## The parts of a centre lathe
<!-- bite: 1c9c614a-3b1e-42de-99df-875215e33a15 -->

![A centre lathe. The labels are headstock, chuck, workpiece, tool post, carriage, tailstock, bed, lead screw and gearbox.](images/shop-lathe.svg)

> **A centre lathe is a machine tool that holds and turns the workpiece while a cutting tool moves against it.**

## What each part of the lathe does
<!-- bite: 9bc0e0a5-33a8-4cf2-9787-aadbba9048d2 -->

- **Bed:** the heavy base. Its top has straight rails called **ways**.
- **Headstock:** the box on the left, with the motor drive and gears. It turns the **spindle**, a strong shaft that holds the chuck.
- **Chuck:** holds the job on the spindle. A **three-jaw** chuck centres round bars by itself. A **four-jaw** chuck moves each jaw alone, so it can hold odd shapes.
- **Tailstock:** on the right. It supports the free end of a long bar, or holds a drill.
- **Carriage:** slides along the bed. On it are the **cross-slide**, which moves across, the **compound slide**, which can be set at an angle, and the **tool post**, which holds the tool.
- **Lead screw:** a long screw that pulls the carriage along in step with the spindle, to cut threads.

## What a lathe can do
<!-- bite: 4583a571-4908-4d90-847f-ca2561cb29c5 -->

![Six lathe jobs: turning, facing, parting off, boring, taper turning and threading, each with the tool and an arrow for its movement.](images/shop-lathe-jobs.svg)

- **Turning:** the tool goes along the bar and makes it thinner.
- **Facing:** the tool goes across the end and makes it flat.
- **Parting off:** a thin tool goes straight in and cuts the piece off.
- **Boring:** a tool inside a hole makes it bigger and truer.
- **Taper turning:** the tool moves at an angle and makes a cone.
- **Threading:** the tool moves along quickly, in step with the turning, and cuts a screw.
- **Knurling:** a patterned roller is pressed on the bar, to make a rough grip like the one on a dumb-bell. It presses and doesn't cut.

## Worked example 3: how many cuts, and how long?
<!-- bite: 23a86d6d-4ce0-45d6-8506-070aa945e4a1 -->

**A bar must go from 50 mm to 44 mm in diameter, over a length of 200 mm. The lathe turns at 160 rev/min, the feed is 0.25 mm per turn, and the depth of cut is 1.5 mm. How long does the cutting take?**

The tool cuts one side, but the bar turns, so the diameter falls by **twice** the depth.

$$\begin{aligned}
\text{Depth needed} &= \frac{D - d}{2} &&\text{put the diameters in} \\
&= \frac{50 - 44}{2} &&\text{work it out} \\
&= 3 \text{ mm}
\end{aligned}$$

At 1.5 mm each time, that is $\dfrac{3}{1.5} = \mathbf{2}$ cuts.

$$\begin{aligned}
\text{Time for one cut} &= \frac{\text{length}}{\text{feed} \times N} &&\text{put the values in} \\
&= \frac{200}{0.25 \times 160} &&\text{multiply the bottom} \\
&= \frac{200}{40} &&\text{divide} \\
&= 5 \text{ minutes}
\end{aligned}$$

Two cuts take $2 \times 5 = \mathbf{10 \text{ minutes}}$.

![A bar going from 50 mm to 47 mm to 44 mm in two cuts, each 1.5 mm deep and 200 mm long.](images/shop-ex3.svg)

## Worked example 4: the angle of a taper
<!-- bite: b804add6-1995-4a9a-86a0-3639f3c3c10d -->

**A cone is 40 mm in diameter at one end, 30 mm at the other, and 100 mm long. To what angle do you set the compound slide?**

Look at one side only. Over 100 mm, it drops by half of the difference, 5 mm. That makes a right-angled triangle. **Tan** of an angle is the side opposite it divided by the side next to it. We call the angle $\alpha$ ("alpha").

$$\begin{aligned}
\tan\alpha &= \frac{D - d}{2L} &&\text{put the values in} \\
&= \frac{40 - 30}{2 \times 100} &&\text{work it out} \\
&= 0.05 &&\text{find the angle with this tangent} \\
\alpha &= \mathbf{2.86°}
\end{aligned}$$

![A taper from 40 mm to 30 mm over 100 mm. A right-angled triangle on one side has sides 100 and 5, and the angle 2.86 degrees.](images/shop-ex4.svg)

If you forget the 2, you get a cone that is twice as steep.

## The parts of a drilling machine
<!-- bite: 17165d4f-1dc7-4a59-8915-b1ebb5094817 -->

![A pillar drilling machine. The labels are motor, belt and pulleys, feed handle, spindle, chuck, drill, table, column and base.](images/shop-drill.svg)

> **A drilling machine is a machine tool that makes round holes by pressing a turning drill into the workpiece.**

## What each part of the drilling machine does
<!-- bite: 68f308c3-7ad9-4d45-87b0-011171dfad83 -->

- **Base and column:** they hold everything up.
- **Table:** carries the job. It slides up and down the column.
- **Spindle and chuck:** the spindle is the turning shaft, and the chuck on its end grips the drill.
- **Feed handle:** pull it down to push the drill in.
- **Belt and pulleys:** move the belt to another step to change the speed.

The cutter is a **twist drill**. Its two cutting edges are at the tip, and the two long grooves, called **flutes**, carry the chips out.

**Before drilling,** hit a small dent at the centre with a **centre punch**. Without it, the drill wanders over the surface.

## What a drilling machine can do
<!-- bite: e0624183-62a5-43f6-8825-f1449e8d8d1c -->

![Five holes in section: drilled, reamed, counterbored, countersunk and tapped.](images/shop-holes.svg)

- **Drilling:** makes the hole.
- **Reaming:** a straight tool with many edges makes a drilled hole smooth and exact.
- **Counterboring:** a wide flat step at the top, so that a bolt head sits inside.
- **Countersinking:** a cone at the top, for a screw with a sloping head.
- **Tapping:** cuts a screw thread inside the hole.

To tap a hole, drill it smaller first, so that there is metal left for the thread:

$$\text{drill size} = \text{thread diameter} - \text{pitch}$$

The **pitch** is the distance from one thread to the next. An M10 thread is 10 mm across with a pitch of 1.5 mm, so drill $10 - 1.5 = \mathbf{8.5 \text{ mm}}$.

## Safety at the lathe and the drill
<!-- bite: 1db9c6d6-4ba1-4598-b8a2-74bb9fbbabeb -->

These machines don't get tired and don't feel you. They pull.

- **No gloves, loose sleeves, ties, chains or long loose hair.** A turning part grabs them and pulls you in.
- **Wear safety glasses.** Chips are hot and sharp, and they fly.
- **Take the chuck key out** before you start the machine, or it flies off.
- **Hold the job in a vice or a clamp**, never in your hand. If the drill catches, the job spins like a blade.
- **Stop the machine** before you measure, clean or change speed.
- **Clear chips with a brush or a hook**, not with your fingers.
- **Know where the stop button is** before you press start.

## Check your understanding
<!-- bite: 54bc9f5b-390e-4b5a-b6a9-3f4c00efc671 -->

1. <!-- q: mcq id="3e45189a" -->
   On a lathe, what makes the fast cutting movement?

   - [x] The workpiece turns
   - [ ] The tool turns
   - [ ] The table slides
   - [ ] The tool goes to and fro

   <details><summary>Answer</summary>

   The job turns, and the tool slides slowly along it. On a drilling machine it is the drill that turns.

   </details>

2. <!-- q: mcq id="6f9b772f" -->
   You change from a 6 mm drill to an 18 mm drill in the same metal. What do you do to the speed?

   - [ ] Make it three times faster
   - [ ] Leave it the same
   - [x] Make it three times slower
   - [ ] Make it nine times slower

   <details><summary>Answer</summary>

   The edge of the big drill travels three times as far in each turn. To keep the same cutting speed, it must make a third of the turns.

   </details>

3. <!-- q: gap id="986cf47c" answers="headstock;tailstock" -->
   The chuck is driven by the ___, and the free end of a long bar is supported by the ___.

   <details><summary>Answer</summary>

   Headstock, then tailstock.

   </details>

4. <!-- q: open id="597657b4" -->
   A classmate wears thick gloves at the drilling machine "for safety". Why is that dangerous?

   <details><summary>Answer</summary>

   The turning drill can catch the glove and pull the hand in. Gloves are for handling sharp or hot metal when the machine is stopped.

   </details>

5. <!-- q: mcq id="0595fe00" -->
   Which job makes a flat-bottomed step at the top of a hole, so that a bolt head sits inside?

   - [ ] Reaming
   - [ ] Countersinking
   - [ ] Tapping
   - [x] Counterboring

   <details><summary>Answer</summary>

   A countersink is a cone, for a screw with a sloping head. A counterbore is a wide, flat step.

   </details>

6. <!-- q: open id="21555385" -->
   Which chuck would you use for a square bar, and why: three-jaw or four-jaw?

   <details><summary>Answer</summary>

   The four-jaw chuck. Each jaw moves alone, so four jaws can press on four flat sides, and you can centre the bar. Three jaws can't grip a square well.

   </details>

## Check your understanding: worked problems
<!-- bite: 7bae75f6-11b2-4c83-9d48-cc47f7d4c52e -->

1. <!-- q: exact id="911e7651" answer="796" accept="796 rev/min;796 rpm" -->
   An aluminium bar 30 mm in diameter is turned at 75 m/min. Find $N$, to the nearest whole number.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   N &= \frac{1000V}{\pi D} &&\text{put the values in} \\
   &= \frac{1000 \times 75}{\pi \times 30} &&\text{work it out} \\
   &= \mathbf{796 \text{ rev/min}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="7a2fe5cb" answer="3" accept="3 minutes" -->
   A cut is 180 mm long. The feed is 0.3 mm per turn, and the lathe turns at 200 rev/min. How many minutes does the cut take?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Time} &= \frac{\text{length}}{\text{feed} \times N} &&\text{put the values in} \\
   &= \frac{180}{0.3 \times 200} &&\text{multiply the bottom} \\
   &= \frac{180}{60} &&\text{divide} \\
   &= \mathbf{3 \text{ minutes}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="b2a191ea" answer="4" accept="4 cuts" -->
   A bar goes from 60 mm to 44 mm in diameter. Each cut is 2 mm deep. How many cuts are needed?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Depth needed} &= \frac{D - d}{2} &&\text{put the diameters in} \\
   &= \frac{60 - 44}{2} &&\text{work it out} \\
   &= 8 \text{ mm}
   \end{aligned}$$

   $\dfrac82 = \mathbf{4}$ cuts.

   </details>

4. <!-- q: exact id="0ee97a1e" answer="6.8" accept="6.8 mm" -->
   An M8 thread is 8 mm across and has a pitch of 1.25 mm. Find the drill size for tapping, to one decimal place, in mm.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Drill size} &= \text{diameter} - \text{pitch} &&\text{put the values in} \\
   &= 8 - 1.25 &&\text{subtract} \\
   &= 6.75 &&\text{round to one decimal place} \\
   &= \mathbf{6.8 \text{ mm}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: a5eb9f8d-d971-49aa-b254-c474ed315a02 -->

1. <!-- card: id="e8bac5eb" --> What is a machine tool?

   <details><summary>Answer</summary>

   A power-driven machine that shapes a solid part by cutting material away from it.

   </details>

2. <!-- card: id="f8511aba" --> What is cutting speed?

   <details><summary>Answer</summary>

   How fast the metal passes the cutting edge, in metres per minute.

   </details>

3. <!-- card: id="e16bf836" --> State the formula for the turns per minute.

   <details><summary>Answer</summary>

   $N = \dfrac{1000V}{\pi D}$, with $V$ in m/min and $D$ in mm.

   </details>

4. <!-- card: id="552cf55c" --> What does the tailstock do?

   <details><summary>Answer</summary>

   It supports the free end of a long bar, or holds a drill.

   </details>

5. <!-- card: id="d756e5e5" --> What does the lead screw do?

   <details><summary>Answer</summary>

   It moves the carriage in step with the spindle, to cut threads.

   </details>

6. <!-- card: id="d0664d3c" --> What is the difference between feed and depth of cut?

   <details><summary>Answer</summary>

   Feed is how far the tool moves along for each turn. Depth of cut is how deep it goes into the metal.

   </details>

7. <!-- card: id="cbd12dd1" --> How do you find the drill size for a tapped hole?

   <details><summary>Answer</summary>

   Thread diameter minus pitch.

   </details>

## Before moving on
<!-- bite: e6c90c8b-6641-4e31-987f-96a7db61dc17 -->

You are done when you can, with the lesson closed:

- [ ] Sketch and label a lathe and a drilling machine.
- [ ] Name six jobs that a lathe does.
- [ ] Find the turns per minute, the number of cuts, and the time.
- [ ] Give five safety rules for turning machines.

Lathes and drills make round things. But a gear has teeth, and a table has a flat top. **Next:** [[engineering-drawing-and-workshop-practice/14-machine-shop-2|Machine Shop 2: Milling, Shaping, Grinding and Power Tools]].

## Related
<!-- bite: fa3f2586-d5f7-43d6-9477-0a3e083e4383 -->

- [[engineering-design-and-prototyping/34-manufacturing-processes|Manufacturing Processes]]: cutting beside casting, forming and joining

## About this lesson
<!-- bite: 59e07785-fc34-4c5d-b2cb-649c017fb064 -->

**Level:** Foundation. Part 1 of 2 on the machine shop. **Covers:** cutting speed, feed and depth, the lathe, the drilling machine and their safety. **Sources:** the starting speeds come from the Aims Industrial and University of Florida tables, whose values for high-speed steel run from 20 to 30 m/min for mild steel and grey cast iron, about 45 for brass, and 60 to 100 for aluminium. Use the tool maker's own numbers for real work. Every answer is checked, and every picture drawn, by `scripts/diagrams/workshop.py`.
