---
id: 93f716df-b16c-480e-981c-44ab612dfc6f
---

# Machine Shop 2: Milling, Shaping, Grinding and Power Tools

**Milling, shaping and grinding machines make flat faces, slots and very smooth surfaces, and power tools bring the cutting to a job that is too big or too far away for a machine.**

## Before you start
<!-- bite: 70248256-b5be-4cd8-9444-5f39fb9cd85a -->

- You know cutting speed, feed and depth of cut, and the formula $N = \dfrac{1000V}{\pi D}$: [[engineering-drawing-and-workshop-practice/13-machine-shop-machines-and-power-tools|Machine Shop 1]].

**What you will be able to do after this lesson:**

1. Label a milling machine, and work out how fast its table moves.
2. Divide a round part into equal teeth.
3. Say when to shape, when to mill and when to grind.
4. Check that a grinding disc is safe for its machine.
5. Choose a power tool, and use it safely.

## What milling is
<!-- bite: bfc4df1e-0185-4af5-9131-e50af49e1943 -->

A lathe tool has one cutting edge, and it cuts all the time. A **milling cutter** is a wheel with many teeth. Each tooth takes one small bite and then rests while the others work.

> **Milling is cutting metal with a turning cutter that has many teeth, while the workpiece moves slowly past it.**

## Horizontal and vertical milling machines
<!-- bite: d2a7f657-64a2-4084-8c81-fdb926cecdf1 -->

![Two milling machines: a horizontal one, whose cutter is on a level shaft, and a vertical one, whose cutter points down at the table.](images/shop-mill.svg)

- **Horizontal** milling machine: the cutter sits on a level shaft called the **arbor**. Good for wide flat faces and long slots.
- **Vertical** milling machine: the cutter points down, like a drill. Good for pockets and slots.
- On both, the job is clamped to a **table** that moves three ways: along, across, and up and down.

A drill only cuts at its tip. An **end mill** also cuts with its sides, so it can move sideways and make a slot.

## Two ways to feed the table
<!-- bite: 756a4e86-5314-4a21-afea-43f856828b98 -->

![Up milling: the teeth move against the feed, and the chip starts thin. Down milling: the teeth move with the feed, and the chip starts thick.](images/shop-updown.svg)

> **In up milling, the teeth move against the direction of the feed. In down milling, they move with it.**

- **Up milling** (also called conventional milling): each chip starts thin and gets thicker. It is safe on old machines whose screws are loose. But the teeth rub at first, and they try to lift the job.
- **Down milling** (also called climb milling): each chip starts thick. The surface is smoother, and the job is pressed onto the table. But if the table screw is loose, the cutter can grab the job and pull it in.

## Worked example 1: how fast does the table move?
<!-- bite: 0746c966-2cad-4c4b-b3db-44d9fd5c49f6 -->

**A 50 mm cutter has 8 teeth and turns at 160 rev/min. Each tooth should cut 0.1 mm. How fast must the table move?**

In one turn, 8 teeth pass, and each one takes 0.1 mm. So the table moves 0.8 mm for each turn.

$$\begin{aligned}
\text{Table feed} &= \text{feed per tooth} \times \text{teeth} \times N &&\text{put the values in} \\
&= 0.1 \times 8 \times 160 &&\text{multiply} \\
&= \mathbf{128 \text{ mm/min}}
\end{aligned}$$

![A cutter with 8 teeth. One turn moves the job on by 8 bites of 0.1 mm, which is 0.8 mm.](images/shop-ex5.svg)

## Worked example 2: how long is the cut?
<!-- bite: cdc8a441-10e4-413b-93e5-877c34995272 -->

**The same cutter mills a face 270 mm long, with the table at 128 mm/min. The cutter must start and finish clear of the job, so the table moves 50 mm more than the length. How long does it take?**

$$\begin{aligned}
\text{Time} &= \frac{\text{distance the table moves}}{\text{table feed}} &&\text{put the values in} \\
&= \frac{270 + 50}{128} &&\text{add} \\
&= \frac{320}{128} &&\text{divide} \\
&= \mathbf{2.5 \text{ minutes}}
\end{aligned}$$

![A cutter of diameter 50 mm goes from clear of one end of a 270 mm job to clear of the other end, 320 mm in all.](images/shop-ex6.svg)

If you forget the extra 50 mm, you get 2.1 minutes, which is too short.

## Making equal teeth: the dividing head
<!-- bite: a9844649-86ef-40c1-8010-fb36477f04fc -->

A gear with 20 teeth needs 20 cuts, exactly the same angle apart. You can't judge that by eye. So the job goes on a **dividing head**.

> **A dividing head is a device that turns a workpiece through exact equal parts of a circle.**

Inside, a **worm** (a gear shaped like a screw) turns a wheel with 40 teeth. Each turn of the worm moves the wheel by one tooth. So **40 turns** of the handle turn the job **once**. For $n$ equal parts:

$$\text{turns of the handle} = \frac{40}{n}$$

A plate with circles of holes helps you to stop at a part of a turn.

![A dividing head. Forty turns of the handle make the job turn once. A plate with rings of holes sits behind the handle.](images/shop-divide.svg)

## Worked example 3: 20 teeth and 24 teeth
<!-- bite: 446f1b8c-dc55-4cbb-acf3-27bfe292d19c -->

**How far do you turn the handle between cuts for a gear with 20 teeth? For 24 teeth? The plate has a circle of 18 holes.**

$$\begin{aligned}
\text{Turns} &= \frac{40}{n} &&\text{put 20 in} \\
&= \frac{40}{20} &&\text{divide} \\
&= \mathbf{2 \text{ full turns}}
\end{aligned}$$

$$\begin{aligned}
\text{Turns} &= \frac{40}{n} &&\text{put 24 in} \\
&= \frac{40}{24} &&\text{divide top and bottom by 8} \\
&= \frac53 &&\text{write it as a mixed number} \\
&= 1\tfrac23
\end{aligned}$$

$\frac23$ of the 18 holes is 12 holes. So make **1 full turn and 12 holes** more.

![A circle of 18 holes. The handle makes one full turn and then goes on 12 holes, two thirds of the way round.](images/shop-ex7.svg)

## The shaping machine
<!-- bite: ec2afc41-9ef2-4d0c-95f9-96e36e5c024c -->

> **A shaping machine makes flat surfaces with a single tool that moves forwards and backwards over the workpiece.**

![A shaping machine. The ram slides to and fro with the tool on its front, over a job in a vice on the table.](images/shop-shaper.svg)

The tool is on a heavy sliding arm called the **ram**. It cuts on the **forward stroke** only. On the way back it cuts nothing, so the machine is built to bring it back faster. This is the **quick return**. Between strokes, the table takes one small step sideways.

Shaping is slow, but the tool is cheap and easy to sharpen. Most shops now mill instead.

A **planing machine** is its big brother: there, the heavy **job** goes to and fro and the tool stays still.

## The grinding machine
<!-- bite: 43f01ac5-837b-4f1a-a249-7a7523b7bb86 -->

Rub a cutlass on a stone. Thousands of tiny hard grains in the stone each scratch off a little steel.

> **Grinding is removing metal with a fast-turning wheel made of hard grains stuck together.**

![Three grinders: a bench grinder with two wheels, a surface grinder with a sliding table, and a cylindrical grinder with a turning bar.](images/shop-grinders.svg)

- A **bench grinder** sharpens tools.
- A **surface grinder** makes flat faces very smooth and exact.
- A **cylindrical grinder** finishes round bars.

Grinding takes off very little, but it can cut **hardened** steel: steel that was made red hot and cooled quickly, so that it is very hard. That steel would ruin a milling cutter. So it usually comes last.

## Worked example 4: how fast is the edge of the wheel?
<!-- bite: 5722c1ba-31d6-446c-abc5-804c85cd0e73 -->

**A bench grinder turns a 200 mm wheel at 2800 rev/min. The wheel is marked "35 m/s maximum". Is it safe?**

Wheel speeds are given in metres per **second**, so divide by 60 as well.

$$\begin{aligned}
V &= \frac{\pi D N}{1000 \times 60} &&\text{put the values in} \\
&= \frac{\pi \times 200 \times 2800}{60\,000} &&\text{work it out} \\
&= \mathbf{29.3 \text{ m/s}}
\end{aligned}$$

![A bar from 0 to 35 m/s. The wheel's edge at 29.3 m/s is under the limit.](images/shop-ex8.svg)

29.3 is less than 35, so it is **safe**. That is over 100 km/h, though. If a wheel breaks at that speed, the pieces fly like stones from a sling.

## Safety with grinding wheels
<!-- bite: 52e91eaf-5a94-460d-a588-1bdb0f989acf -->

- **Never go above the speed** printed on the wheel.
- **Ring test** a new wheel: hang it up and tap it gently. A good wheel rings, and a cracked one gives a dull sound.
- Keep the **guard** on and the **tool rest** close to the wheel, not more than about 3 mm away. A bigger gap can pull the job in and break the wheel.
- Stand to one **side** when you start it, and let it run for a minute.
- Use the **front** of an ordinary wheel, not its flat side.
- Wear a **face shield or safety glasses**. Sparks are burning steel.

## Power tools
<!-- bite: 5a96fe0e-4793-4951-b854-3531da9f43c0 -->

> **A portable power tool is a tool with its own motor that you carry to the work.**

![Five power tools: a hand drill, an angle grinder, a jigsaw, a circular saw and an orbital sander, each with the shape it makes.](images/shop-power.svg)

| Tool | What it does | Watch out for |
| :--- | :--- | :--- |
| Hand drill | holes and screws | the drill catching as it breaks through |
| Angle grinder | cutting and smoothing metal | a broken disc; sparks |
| Jigsaw | curves in sheet and wood | the thin blade under the job |
| Circular saw | long straight cuts in wood | **kickback**: the saw jumps back at you |
| Sander | smooth surfaces | dust in your lungs |

A machine is more exact. A power tool wins when the job is a roof, a gate or a ship.

## Worked example 5: does this disc fit this grinder?
<!-- bite: a496db62-6a48-493c-a1fe-66150eb46612 -->

**An angle grinder turns at 11 000 rev/min. Cutting discs are marked "80 m/s maximum". Is a 125 mm disc safe? Is a 230 mm disc safe if you take off the guard to make it fit?**

$$\begin{aligned}
V &= \frac{\pi D N}{60\,000} &&\text{put the 125 mm disc in} \\
&= \frac{\pi \times 125 \times 11\,000}{60\,000} &&\text{work it out} \\
&= \mathbf{72 \text{ m/s}}
\end{aligned}$$

That is under 80, so it is **safe**.

$$\begin{aligned}
V &= \frac{\pi D N}{60\,000} &&\text{put the 230 mm disc in} \\
&= \frac{\pi \times 230 \times 11\,000}{60\,000} &&\text{work it out} \\
&= \mathbf{132 \text{ m/s}}
\end{aligned}$$

![Two bars against a limit of 80 m/s. The 125 mm disc is at 72, and the 230 mm disc is at 132, far past it.](images/shop-ex9.svg)

132 is far above 80. The disc can burst in your face. People have died this way. **Never remove the guard to fit a bigger disc.**

## Safety with power tools
<!-- bite: 016cb41e-00cb-4aaf-a9f9-11e0b5ba4fdf -->

- **Pull out the plug or the battery** before you change a blade or a disc.
- **Look at the cable.** A cut cable can kill. Keep it behind you and away from water.
- **Wear** safety glasses always, ear protection for loud tools, and a dust mask for sanding.
- **Clamp the job.** Keep **both hands** on the tool.
- Let the tool reach full speed **before** it touches the job, and stop **before** you put it down.
- Point the **sparks** away from people, gas cylinders and petrol.
- Never tie the switch down or remove a guard.

## The same machines, driven by a computer
<!-- bite: 45185c8b-4a9e-477a-91db-a8649945ec09 -->

On an ordinary machine, you turn the handles. On a **CNC** machine, a computer does.

> **Computer numerical control (CNC) is the automatic control of a machine tool by a program of numbers.**

The program tells each motor how far to go, and how fast. The speeds and feeds in it come from the same formulas that you used above. The operator still has to choose the cutter, clamp the job, and check the first part.

| You need | Use |
| :--- | :--- |
| a round shaft | a lathe |
| a round hole | a drilling machine |
| a flat face, a slot or a gear | a milling machine |
| an exact, shiny finish on hard steel | a grinding machine |
| 500 equal parts with difficult shapes | a CNC machine |

## Check your understanding
<!-- bite: 0e05b777-dc6b-443b-9cf0-c5500a2d0b06 -->

1. <!-- q: mcq id="94f778eb" -->
   Which machine would you use to make a slot in a steel block?

   - [ ] A lathe
   - [ ] A cylindrical grinder
   - [x] A vertical milling machine
   - [ ] A bench grinder

   <details><summary>Answer</summary>

   An end mill cuts with its sides, so it can move along and leave a slot.

   </details>

2. <!-- q: mcq id="82d90d6f" -->
   In which direction do the teeth move in down (climb) milling?

   - [x] With the feed
   - [ ] Against the feed
   - [ ] At right angles to the feed
   - [ ] They don't move

   <details><summary>Answer</summary>

   They move the same way as the feed. The surface is smoother, but a loose table screw lets the cutter grab the job.

   </details>

3. <!-- q: gap id="349b8719" answers="forward;return" -->
   A shaping machine cuts on the ___ stroke, and the ___ stroke is made faster, because it does no work.

   <details><summary>Answer</summary>

   Forward, then return. This is the quick-return mechanism.

   </details>

4. <!-- q: open id="4cc92055" -->
   You tap a new grinding wheel and hear a dull thud. What do you do?

   <details><summary>Answer</summary>

   Don't use it. A good wheel rings, and a dull sound means that it may be cracked. A cracked wheel can break into pieces at full speed.

   </details>

5. <!-- q: open id="d3d668fc" -->
   A part has been hardened and must be exact to 0.01 mm. Would you mill it or grind it? Why?

   <details><summary>Answer</summary>

   Grind it. Hardened steel would ruin a milling cutter, and grinding takes off very little at a time, so the size is exact.

   </details>

6. <!-- q: mcq id="b3f67627" -->
   What must you do first, before you change the disc on an angle grinder?

   - [ ] Put on gloves
   - [x] Disconnect the power
   - [ ] Loosen the guard
   - [ ] Oil the disc

   <details><summary>Answer</summary>

   If your finger touches the switch while you change the disc, the disc starts. Without power, it can't.

   </details>

## Check your understanding: worked problems
<!-- bite: fc400233-5a67-4c30-b6db-ffff1313eaff -->

1. <!-- q: exact id="4b87352e" answer="180" accept="180 mm/min" -->
   A cutter with 6 teeth turns at 200 rev/min and cuts 0.15 mm per tooth. Find the table feed in mm/min.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Table feed} &= \text{feed per tooth} \times \text{teeth} \times N &&\text{put the values in} \\
   &= 0.15 \times 6 \times 200 &&\text{multiply} \\
   &= \mathbf{180 \text{ mm/min}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="538fc7c0" answer="3" accept="3 minutes" -->
   The table must move 540 mm in all, at 180 mm/min. How many minutes does the cut take?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Time} &= \frac{\text{distance the table moves}}{\text{table feed}} &&\text{put the values in} \\
   &= \frac{540}{180} &&\text{divide} \\
   &= \mathbf{3 \text{ minutes}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="95fc0ce5" answer="5" accept="5 turns" -->
   You want 8 equal flats on a bar. How many turns of the dividing head's handle do you make between cuts?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Turns} &= \frac{40}{n} &&\text{put 8 in} \\
   &= \frac{40}{8} &&\text{divide} \\
   &= \mathbf{5 \text{ turns}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="d45caf4d" answer="23.6" accept="23.6 m/s" -->
   A 150 mm grinding wheel turns at 3000 rev/min. Find the speed of its edge in m/s, to one decimal place.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   V &= \frac{\pi D N}{60\,000} &&\text{put the values in} \\
   &= \frac{\pi \times 150 \times 3000}{60\,000} &&\text{work it out} \\
   &= \mathbf{23.6 \text{ m/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b5032b35-bf56-48ba-a66c-c6a29eacf807 -->

1. <!-- card: id="bca900d5" --> What is milling?

   <details><summary>Answer</summary>

   Cutting metal with a turning cutter that has many teeth, while the workpiece moves slowly past it.

   </details>

2. <!-- card: id="1736da9d" --> What is the difference between up milling and down milling?

   <details><summary>Answer</summary>

   In up milling the teeth move against the feed. In down milling they move with it.

   </details>

3. <!-- card: id="169b608c" --> State the formula for the table feed of a milling machine.

   <details><summary>Answer</summary>

   Feed per tooth × number of teeth × $N$.

   </details>

4. <!-- card: id="e929b87f" --> How many turns of the dividing head's handle give $n$ equal parts?

   <details><summary>Answer</summary>

   $\dfrac{40}{n}$

   </details>

5. <!-- card: id="c12d0c29" --> What is the quick return on a shaping machine?

   <details><summary>Answer</summary>

   The faster backward stroke of the ram, which does no cutting.

   </details>

6. <!-- card: id="e6dba97c" --> What is the ring test?

   <details><summary>Answer</summary>

   Tapping a grinding wheel to hear if it is cracked. A good wheel rings.

   </details>

7. <!-- card: id="6b2f01c1" --> What does CNC mean?

   <details><summary>Answer</summary>

   Computer numerical control: a program of numbers drives the machine.

   </details>

## Before moving on
<!-- bite: 829f1276-09af-477c-b78b-7d5ff9819c05 -->

You are done when you can, with the lesson closed:

- [ ] Sketch a milling machine and a shaping machine, with labels.
- [ ] Explain up milling and down milling with two small sketches.
- [ ] Work out the table feed, the time, and the turns for equal teeth.
- [ ] Check the speed of a grinding disc before you fit it.
- [ ] Choose a machine or a power tool for a job, and say why.

A CNC machine only needs the right list of numbers. Somebody has to write that list. **Next:** [[engineering-design-and-prototyping/29-cam-programming|CAM Programming]].

## Related
<!-- bite: c0879983-2261-4602-9e72-24bbf31a4859 -->

- [[engineering-drawing-and-workshop-practice/06-sheet-metal-and-surface-modelling|Sheet Metal and Surface Modelling]]: shaping metal that is too thin to machine
- [[engineering-design-and-prototyping/34-manufacturing-processes|Manufacturing Processes]]: every way of making a part, side by side

## About this lesson
<!-- bite: 4d513203-15b1-405c-8fd0-54a236e82dd1 -->

**Level:** Foundation. Part 2 of 2 on the machine shop. **Covers:** milling, indexing, shaping, grinding, portable power tools, their safety, and CNC. The speed limits in the examples (35 m/s for a bench wheel, 80 m/s for a cutting disc) are the ones commonly printed on such wheels; always read your own. Every answer is checked, and every picture drawn, by `scripts/diagrams/workshop.py`.
