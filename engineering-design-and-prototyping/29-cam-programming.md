---
id: 2d68e8c9-562d-4c0a-aca6-38f81a7fee1f
---

# CAM Programming

**CAM programming is planning every move a cutting machine will make, so that it can cut your part out of solid material by itself.**

## Before you start
<!-- bite: 8b9ea9a0-7e8a-448f-8111-b3c1708b7df7 -->

You should know what CNC machining is ([[engineering-design-and-prototyping/28-rapid-prototyping|lesson 28]]) and what a CAD model is ([[engineering-design-and-prototyping/20-cad-and-simulation|lesson 20]]).

After this lesson you will be able to:

1. list the steps from a CAD model to a finished part;
2. work out the spindle speed, the feed rate and the cutting time;
3. read a short G-code program, and write one for a simple plate.

## What CAM programming is
<!-- bite: dca00157-0aa5-442a-a323-6adb3c22e3ab -->

In rapid prototyping we said, "send the CAD file to the machine, and the machine cuts it." That was a small lie. A CNC machine can't read a CAD model at all!

The CAD model says what the finished part **looks like**. The machine needs to know how to **move**: go here, go down 2 mm, cut to there at this speed, come back up. Somebody has to turn the shape into those moves.

That job is **CAM**, which stands for computer-aided manufacturing. You use CAM software to choose the tool, the path and the speeds, and it writes the moves as a list of short commands. The language of those commands is called **G-code**.

> **CAM programming is the use of computer-aided manufacturing software to generate, from a CAD model, the toolpaths and cutting parameters for a part, and to convert them into the G-code that controls a CNC machine.**

Yes, that's a mouthful. A **toolpath** is the line the cutter follows, and the **cutting parameters** are the numbers: how fast it spins, how fast it moves and how deep it cuts. You already know the rest.

## Think of it like this
<!-- bite: d6ab9c83-c7d3-44c4-8584-1e97fddda380 -->

You ask a small boy to buy bread. "Bread" is what you want at the end. But he's never been to the shop, so you tell him: "Go out of the gate. Turn left. Walk to the second junction. The shop is on your right."

The CAD model is the bread. G-code is the directions. CAM programming is working out good directions: the shortest way, avoiding the gutter, not too fast.

**Where the picture stops working:** a boy who sees a parked car walks round it. The machine won't. If your directions go through the metal clamp holding the part, the machine will drive the cutter straight into it.

## The part we'll make
<!-- bite: 067faf8a-566f-4c04-8260-8c859a97b7b6 -->

The study desk stand folds, so it needs a hinge plate. Ours is aluminium, 60 mm long, 40 mm wide and 5 mm thick, with one 6 mm hole in the middle.

![The hinge plate seen from above, 60 mm by 40 mm, with the corner marked X0 Y0 at the bottom left and a 6 mm hole at X30 Y20](images/cam-plate.svg)

Look at the bottom left corner. We call it **zero**, and every position is measured from it:

- **X** is how far to the right.
- **Y** is how far up the page (away from you, on the machine).
- **Z** is height. Z0 is the top of the metal, and going down into the metal is negative, so Z-2 is 2 mm deep.

So the hole is at X30 Y20.

## From CAD model to finished part
<!-- bite: c13dbdaa-fe31-4ace-8cd1-5147279eb620 -->

1. **Import the CAD model** into the CAM software. Many CAD packages have CAM built in.
2. **Set up the job:** the size of the raw block (called the **stock**), and where zero is.
3. **Choose the tool:** which cutter, and how wide.
4. **Choose the operations** and their speeds: drill the hole, then cut round the outside.
5. **Simulate:** watch the cutter move on the screen, and look for crashes.
6. **Post-process:** turn the moves into G-code for your own machine.
7. **Cut** the part, and measure it.

![Seven boxes in order: CAD model, job set-up, choose the tool, choose the operations, simulate, post-process to G-code, and cut and measure, with an arrow from simulate back to the operations](images/cam-steps.svg)

If the simulation shows a problem, go back and change the operations. A crash on the screen costs nothing.

## Terms used in CAM
<!-- bite: e5f1b302-19b9-4e6f-9de9-6a23c4c80d9b -->

1. **Spindle**: This is the motor that spins the cutter.
2. **End mill**: This is a cutter that looks like a drill bit but can cut sideways too. Its cutting edges are called **teeth** or **flutes**.
3. **Toolpath**: This is the line that the centre of the cutter follows.
4. **Spindle speed**: This is how fast the cutter spins, in turns per minute (rev/min).
5. **Feed rate**: This is how fast the cutter moves along the path, in mm per minute.
6. **Depth of cut**: This is how deep the cutter goes in one round. Each round is called a **pass**.
7. **Post-processor**: This is a small program that writes the G-code in the style of one particular machine, because machines differ a little, like accents.

## Kinds of toolpath
<!-- bite: 5a59a81e-889c-48eb-aced-dc2277677780 -->

| Toolpath | What it does | Everyday picture |
| --- | --- | --- |
| **Facing** | Skims the top so it's flat | Scraping the top of a cup of garri level |
| **Contour** (or profile) | Follows the edge of a shape | Cutting round a drawing with scissors |
| **Pocket** | Clears out a hollow with a floor | Digging a shallow tray |
| **Drilling** | Goes straight down | Pushing a pencil through paper |

Big jobs are done in two stages. **Roughing** removes most of the metal quickly and leaves a little extra. **Finishing** takes that last thin layer slowly, for a smooth and exact surface.

Our plate needs one drilling move and one contour.

## The cutting numbers, on one page
<!-- bite: 1c280b2a-7662-413f-bdbf-d90f0a987de0 -->

Spin too fast and the cutter burns. Move too fast and it snaps. Four formulas keep you safe.

1. **Spindle speed**, from the cutting speed $V$ (metres per minute, from the cutter maker's table) and the cutter's diameter $D$ (mm):

$$N = \frac{1000 \times V}{\pi \times D}$$

2. **Feed rate**, from the bite each tooth takes $f$ (mm), the number of teeth $z$ and the speed $N$:

$$F = f \times z \times N$$

3. **Passes:** total depth ÷ depth of cut, rounded **up**.
4. **Time:**

$$T = \frac{\text{length of one pass} \times \text{passes}}{F}$$

**Traps:**

- The 1000 turns metres into millimetres.
- A **smaller** cutter must spin **faster**.
- If $N$ comes out higher than your machine can spin, use the machine's top speed, and work out $F$ again with it.

## Worked example 1: the spindle speed
<!-- bite: 48bc0d55-e612-48e7-b486-052f5fd7b721 -->

**Question:** we're cutting aluminium with a 6 mm end mill. The maker's table says 200 metres per minute. How fast should it spin?

![A round cutter 6 mm wide seen from above, with its edge unrolled into a straight line 18.85 mm long, the distance the edge travels in one turn](images/cam-spindle.svg)

In one turn, a tooth travels once round the circle, which is $\pi \times D$. We need enough turns to cover 200 metres every minute.

**What we know:** $V = 200$, $D = 6$, $\pi = 3.1416$. **What we want:** $N = ?$

$$\begin{aligned}
N &= \frac{1000 \times V}{\pi \times D} &&\text{put the values in} \\
N &= \frac{1000 \times 200}{3.1416 \times 6} &&\text{multiply on top} \\
N &= \frac{200000}{3.1416 \times 6} &&\text{multiply below} \\
N &= \frac{200000}{18.85} &&\text{divide} \\
N &= 10610 \text{ rev/min}
\end{aligned}$$

We'll set the machine to a round **10,600 rev/min**.

## Your turn: a steel drill
<!-- bite: 4b2adb11-85c2-400c-937e-f5979132a409 -->

Steel is harder, so it must be cut more slowly. A 12 mm drill in steel has a cutting speed of 25 metres per minute. What spindle speed do you set?

<details><summary>Check</summary>

$$\begin{aligned}
N &= \frac{1000 \times V}{\pi \times D} &&\text{put the values in} \\
N &= \frac{1000 \times 25}{3.1416 \times 12} &&\text{multiply on top} \\
N &= \frac{25000}{3.1416 \times 12} &&\text{multiply below} \\
N &= \frac{25000}{37.70} &&\text{divide} \\
N &= 663 \text{ rev/min}
\end{aligned}$$

About **660 rev/min**. A bigger tool and a harder metal both bring the speed down.

</details>

## Worked example 2: the feed rate
<!-- bite: 95c1bdd5-ba23-4e5e-9dd6-0a7e5dd4ea05 -->

**Question:** our end mill has 2 teeth, and each tooth should bite off 0.05 mm. It spins at 10,600 rev/min. How fast should it move along the path?

![A cutter with two teeth moving to the right, each tooth taking a slice 0.05 mm thick, so one turn moves it 0.1 mm](images/cam-feed.svg)

**What we know:** $f = 0.05$, $z = 2$, $N = 10600$. **What we want:** $F = ?$

$$\begin{aligned}
F &= f \times z \times N &&\text{put the values in} \\
F &= 0.05 \times 2 \times 10600 &&\text{multiply the first two} \\
F &= 0.1 \times 10600 &&\text{multiply} \\
F &= 1060 \text{ mm/min}
\end{aligned}$$

So the feed rate is **1,060 mm per minute**, a bit more than one metre every minute.

## Worked example 3: the path is not the edge
<!-- bite: 05ed71c2-d140-4894-a768-c8d1e3c145fa -->

**Question:** the plate is 60 mm by 40 mm and the cutter is 6 mm wide. Where does the centre of the cutter go?

If the centre runs along the edge of the plate, half of the cutter is *inside* the plate, and the part comes out too small. So the path must stay outside by half the cutter's width, which is its radius.

![The 60 by 40 mm plate with a dashed path 3 mm outside it on every side, running from X minus 3 to X 63 and from Y minus 3 to Y 43](images/cam-offset.svg)

**The radius:**

$$\begin{aligned}
r &= \frac{D}{2} &&\text{put the value in} \\
r &= \frac{6}{2} &&\text{divide} \\
r &= 3 \text{ mm}
\end{aligned}$$

**Move each side out by 3 mm:**

| Side of the plate | Edge | Path |
| --- | --- | --- |
| Left | X0 | 0 − 3 = **X-3** |
| Right | X60 | 60 + 3 = **X63** |
| Bottom | Y0 | 0 − 3 = **Y-3** |
| Top | Y40 | 40 + 3 = **Y43** |

This is called **tool radius compensation** (or cutter offset). For a hole or a pocket it goes the other way: the path moves **inside** the edge by the radius.

## Reading G-code
<!-- bite: c7529708-13ab-449b-b49d-cde922732472 -->

Each line of G-code is one order. A letter says what kind, and the number after it says which one or how much.

| Code | Meaning |
| --- | --- |
| `G21` | Work in millimetres |
| `G90` | Measure every position from zero |
| `G0` | Move fast, in the air. **Never** while cutting |
| `G1` | Move in a straight line at the feed rate, cutting |
| `G2`, `G3` | Move in a curve: `G2` clockwise, `G3` anticlockwise |
| `X`, `Y`, `Z` | Where to go |
| `F` | Feed rate, in mm per minute |
| `S` | Spindle speed, in rev/min |
| `M3`, `M5` | Spindle on (clockwise), spindle off |
| `M30` | End of program |

So `G1 X63 Y43 F1060` says: "cut in a straight line to the point X63 Y43, at 1,060 mm per minute."

Anything in brackets, like `(cut the hole)`, is a note for people. The machine skips it.

## Worked example 4: the whole program
<!-- bite: 5974ca5f-1b10-4b2a-8267-9bafba89d3a0 -->

**Question:** write the program for the hinge plate.

The plan: cut the hole first, while the metal is still held firmly. Then go round the outside three times: 2 mm deep, 4 mm deep, then 5.2 mm. The extra 0.2 mm goes into a scrap board underneath, so the plate comes free.

```gcode
(hinge plate, 6 mm end mill, Z0 = top of the metal)
G21
G90
S10600 M3
G0 Z5
(the hole)
G0 X30 Y20
G1 Z-5.2 F100
G0 Z5
(round the outside, pass 1)
G0 X-3 Y-3
G1 Z-2 F100
G1 Y43 F1060
G1 X63
G1 Y-3
G1 X-3
(pass 2)
G1 Z-4 F100
G1 Y43 F1060
G1 X63
G1 Y-3
G1 X-3
(pass 3)
G1 Z-5.2 F100
G1 Y43 F1060
G1 X63
G1 Y-3
G1 X-3
(finish)
G0 Z50
M5
M30
```

If a letter is missing, the machine keeps its old value. That's why `G1 X63` is enough: Y is still 43, and the feed is still 1060.

## Seeing the program run
<!-- bite: 171beedd-05b6-44bb-bedd-e615b8425215 -->

![The path of the program from above: a dashed fast move from the hole at X30 Y20 to the corner at X-3 Y-3, then a solid cutting path up the left side, across the top, down the right side and back along the bottom](images/cam-program.svg)

Follow it with your finger. Dashed lines are `G0`, fast in the air. Solid lines are `G1`, cutting.

- **Why Z5 first?** To lift the cutter above the metal before moving across. Forget it and `G0` drags the cutter through your part.
- **Why F100 going down?** An end mill cuts much better sideways than straight down, so it goes down slowly.
- **Why a 6 mm hole with one move?** The cutter is exactly 6 mm wide, so going straight down makes the hole. (It must be a *centre-cutting* end mill, the kind that can cut with its tip.)

## Cutting a curve
<!-- bite: 725e1657-5249-4d69-a89f-452ab0d54601 -->

Say the top left corner of the plate should be round, with a radius of 10 mm, so nobody cuts a finger on it.

![The top left corner of the plate rounded with a 10 mm radius, and the cutter path round it with a 13 mm radius, from X-3 Y30 to X10 Y43](images/cam-arc.svg)

The path stays 3 mm outside the edge, so its radius is $10 + 3 = 13$ mm. Replace the sharp corner with these lines:

```gcode
G1 Y30
G2 X10 Y43 R13
G1 X63
```

In plain words: go up to Y30, turn clockwise to the point X10 Y43 on a curve of radius 13 mm, then carry on along the top.

## Worked example 5: how long will it take?
<!-- bite: dec1ad31-e00f-4440-82b1-4f1790507ae8 -->

**Question:** how long does the outside of the plate take to cut, at 1,060 mm per minute? The depth is 5.2 mm, and each pass is at most 2 mm deep.

![A side view of the cut: three passes at 2 mm, 4 mm and 5.2 mm deep, the last going 0.2 mm into the scrap board under the 5 mm plate](images/cam-passes.svg)

**The number of passes:**

$$\begin{aligned}
\text{passes} &= \frac{\text{total depth}}{\text{depth of cut}} &&\text{put the values in} \\
\text{passes} &= \frac{5.2}{2} &&\text{divide} \\
\text{passes} &= 2.6 &&\text{round up} \\
\text{passes} &= 3
\end{aligned}$$

**The length of one pass.** The path runs from −3 to 63, which is 66 mm, and from −3 to 43, which is 46 mm:

$$\begin{aligned}
L &= 2 \times (\text{length} + \text{width}) &&\text{put the values in} \\
L &= 2 \times (66 + 46) &&\text{add} \\
L &= 2 \times 112 &&\text{multiply} \\
L &= 224 \text{ mm}
\end{aligned}$$

**The time:**

$$\begin{aligned}
T &= \frac{L \times \text{passes}}{F} &&\text{put the values in} \\
T &= \frac{224 \times 3}{1060} &&\text{multiply on top} \\
T &= \frac{672}{1060} &&\text{divide} \\
T &= 0.634 \text{ minutes}
\end{aligned}$$

That's **about 38 seconds** ($0.634 \times 60$). The real job takes a little longer, because of the hole, the slow moves down and the moves in the air.

## Before you press start
<!-- bite: 675b06b5-fc8f-49cc-baac-4af47f696b90 -->

A CNC machine is strong, fast and blind. So:

1. **Simulate** the whole program on the screen first.
2. **Check zero.** If you set zero in the wrong place, every single move is wrong.
3. **Do an air cut:** run the program with the cutter held well above the metal, and watch where it goes.
4. **Hold the metal down** firmly, and check that no clamp is in the path.
5. **Wear eye protection**, keep hands, sleeves and hair away, and stay near the emergency stop button.

Your first cuts should be done with someone trained on that machine.

## Common pitfalls
<!-- bite: 76c5f911-d7c6-49c1-b621-2f1f8893a473 -->

1. **Running the cutter's centre along the edge.** Move the path out by the radius, or the part comes out too small.
2. **Moving with `G0` inside the metal.** That breaks the cutter. Lift first.
3. **Cutting the outside first.** The part comes loose, and then the hole can't be cut accurately.
4. **Using another machine's G-code.** Pick the right post-processor for yours.
5. **Rounding the passes down.** 2.6 passes means 3, because 2 passes would not go all the way through.
6. **Designing sharp inside corners.** A round cutter can't make them. Give every inside corner a radius a little bigger than the cutter's.

## Check your understanding
<!-- bite: 4aa0d627-c31f-4556-b6ae-d9170a3fc4cf -->

Try each one before you open the answer.

1. <!-- q: mcq id="d36a5b3d" -->
   Which command moves the cutter fast through the air, and must never be used while cutting?

   - [x] `G0`
   - [ ] `G1`
   - [ ] `G2`
   - [ ] `M3`

   <details><summary>Answer</summary>

   `G0` is the fast move. `G1` cuts in a straight line at the feed rate, `G2` cuts a clockwise curve, and `M3` starts the spindle.

   </details>

2. <!-- q: mcq id="01c51b15" -->
   A workshop buys a second CNC machine of a different make. The old G-code files don't run properly on it. What should they do?

   - [ ] Draw the CAD models again
   - [ ] Use a smaller cutter
   - [x] Create the G-code again with the new machine's post-processor
   - [ ] Double the spindle speed

   <details><summary>Answer</summary>

   Create the G-code again with the right post-processor. Machines understand slightly different G-code, and the post-processor writes it for one particular machine.

   </details>

3. <!-- q: gap id="b7c595d5" answers="toolpath|tool path;G-code|gcode|g code" -->
   In CAM software, the line that the centre of the cutter follows is called the ___. The commands sent to the machine are written in a language called ___.

   <details><summary>Answer</summary>

   The toolpath, and G-code.

   </details>

4. <!-- q: open id="75c48466" -->
   A bracket has two holes and an outside edge to cut from one sheet of aluminium. Which should be cut first, and why?

   <details><summary>Answer</summary>

   The holes. While the bracket is still part of the sheet, it's held firmly, so the holes come out in the right place. Once the outside edge is cut, the bracket is loose. It can move or fly out, and the holes would be wrong.

   </details>

5. <!-- q: mcq id="f9b479ba" -->
   A machine runs these lines in order: `G0 X10 Y10`, then `G1 Z-2 F100`, then `G1 X50 F800`. Where is the cutter at the end?

   - [ ] X50 Y0 Z0
   - [ ] X50 Y0 Z-2
   - [x] X50 Y10 Z-2
   - [ ] X60 Y10 Z-2

   <details><summary>Answer</summary>

   X50 Y10 Z-2. The last line changes only X, so Y stays at 10 and Z stays at −2.

   </details>

## Check your understanding: worked problems
<!-- bite: 1add711c-5396-46c4-8a0d-58a1179bf826 -->

1. <!-- q: exact id="11620d8b" answer="3183.0989" sigfigs="2" -->
   A 10 mm end mill cuts plywood at a cutting speed of 100 metres per minute. What spindle speed is needed, in rev/min? Use $\pi = 3.1416$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   N &= \frac{1000 \times V}{\pi \times D} &&\text{put the values in} \\
   N &= \frac{1000 \times 100}{3.1416 \times 10} &&\text{multiply on top} \\
   N &= \frac{100000}{3.1416 \times 10} &&\text{multiply below} \\
   N &= \frac{100000}{31.416} &&\text{divide} \\
   N &= 3183 \text{ rev/min}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="98df880c" answer="600" -->
   A cutter with 4 teeth spins at 1,500 rev/min. Each tooth bites off 0.1 mm. What is the feed rate, in mm per minute?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   F &= f \times z \times N &&\text{put the values in} \\
   F &= 0.1 \times 4 \times 1500 &&\text{multiply the first two} \\
   F &= 0.4 \times 1500 &&\text{multiply} \\
   F &= 600 \text{ mm/min}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="50029085" answer="1440" -->
   The formula asks for 53,000 rev/min for a small cutter, but the machine's top speed is 24,000 rev/min. The cutter has 2 teeth and each bites off 0.03 mm. What feed rate should you use, in mm per minute?

   <details><summary>Answer</summary>

   The machine can't reach 53,000, so use its top speed, $N = 24000$, and work out the feed with that.

   $$\begin{aligned}
   F &= f \times z \times N &&\text{put the values in} \\
   F &= 0.03 \times 2 \times 24000 &&\text{multiply the first two} \\
   F &= 0.06 \times 24000 &&\text{multiply} \\
   F &= 1440 \text{ mm/min}
   \end{aligned}$$

   </details>

4. <!-- q: points id="e54492db" xmin="-2" xmax="11" ymin="-2" ymax="8" step="1" snap="1" answer="-1,-1 -1,6 9,6 9,-1" labels="P,Q,R,S" ghost="0,0 0,5 8,5 8,0" polygon="true" -->
   A small tile is 8 units long and 5 units wide, with one corner at zero (drawn faintly). A cutter 2 units wide cuts round the outside. Place the four corners of the path of the cutter's centre, starting at the bottom left (P) and going clockwise: Q top left, R top right, S bottom right.

   <details><summary>Answer</summary>

   The radius is $2 \div 2 = 1$ unit, so every side moves out by 1. The corners are P (−1, −1), Q (−1, 6), R (9, 6) and S (9, −1).

   </details>

5. <!-- q: exact id="6c62be8c" answer="4" -->
   A board is 7 mm thick, and each pass can be at most 2 mm deep. How many passes are needed to cut 7 mm deep?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{passes} &= \frac{\text{total depth}}{\text{depth of cut}} &&\text{put the values in} \\
   \text{passes} &= \frac{7}{2} &&\text{divide} \\
   \text{passes} &= 3.5 &&\text{round up} \\
   \text{passes} &= 4
   \end{aligned}$$

   </details>

6. <!-- q: exact id="f31daa43" answer="1.5" -->
   One pass round a part is 300 mm long. It needs 4 passes, at a feed rate of 800 mm per minute. How many minutes does the cutting take?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T &= \frac{L \times \text{passes}}{F} &&\text{put the values in} \\
   T &= \frac{300 \times 4}{800} &&\text{multiply on top} \\
   T &= \frac{1200}{800} &&\text{divide} \\
   T &= 1.5 \text{ minutes}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 03756946-6bce-4e14-af10-2bd7cf70150c -->

1. <!-- card: id="783f5c67" --> What does CAM software do that CAD software doesn't?

   <details><summary>Answer</summary>

   CAD describes the shape of the part. CAM plans how a machine will move to cut it, and writes the G-code.

   </details>

2. <!-- card: id="8e07ebc6" --> State the formula for the spindle speed.

   <details><summary>Answer</summary>

   $N = \frac{1000 \times V}{\pi \times D}$, with $V$ in metres per minute and $D$ in mm.

   </details>

3. <!-- card: id="e142c1da" --> State the formula for the feed rate.

   <details><summary>Answer</summary>

   $F = f \times z \times N$: the bite per tooth, times the number of teeth, times the spindle speed.

   </details>

4. <!-- card: id="f84acf03" --> What is the difference between `G0` and `G1`?

   <details><summary>Answer</summary>

   `G0` moves fast through the air. `G1` moves in a straight line at the feed rate, cutting.

   </details>

5. <!-- card: id="e79529e0" --> Why does the toolpath sit away from the edge of the part?

   <details><summary>Answer</summary>

   The cutter has width. Its centre must stay one radius away, or it cuts into the part.

   </details>

6. <!-- card: id="63e3ba1b" --> What is a post-processor for?

   <details><summary>Answer</summary>

   It writes the G-code in the form one particular machine understands.

   </details>

## Practice — independent task
<!-- bite: 90a5e6cd-2024-4a39-bc1e-05285a267643 -->

Write the program for a new plate, and watch it run on the screen. You don't need a machine.

- The plate is 80 mm by 50 mm and 3 mm thick, with a 6 mm hole at X40 Y25.
- Use a 6 mm cutter, 10,600 rev/min, a feed of 1,060 mm per minute, and passes no deeper than 2 mm. Go 0.2 mm into the scrap board.

1. Work out the four sides of the path.
2. Work out the number of passes.
3. Write the G-code, with the hole first.
4. Open it in a free G-code simulator, such as CAMotics or NC Viewer.
5. Work out the cutting time for the outside.

**Done when** the simulator shows one hole and a rectangle from X-3 to X83 and from Y-3 to Y53, cut in 2 passes, with no fast move inside the metal.

<details><summary>Check your numbers</summary>

The passes: $3.2 \div 2 = 1.6$, so 2 passes, at Z-2 and Z-3.2. One pass is $2 \times (86 + 56) = 284$ mm. The time is $(284 \times 2) \div 1060 = 0.536$ minutes, about 32 seconds.

</details>

## Before moving on
<!-- bite: a5bf6017-eac9-4a16-9736-b6b5d4117f09 -->

You can say how a CAD model becomes G-code, work out the speed, feed, passes and time, and read a short program. **Next:** [[engineering-design-and-prototyping/30-failure-mode-and-effects-analysis|30 — Failure Mode and Effects Analysis]]. We have a real part in our hands now, so let's ask how it could fail before a user finds out for us.

## Related
<!-- bite: 4d9239d9-fbef-4df1-8a05-591a027ab06a -->

- [[engineering-design-and-prototyping/index|Engineering design and prototyping map]]

## About this lesson
<!-- bite: 80027fcb-ed98-436f-aa46-e9e5da87d0d6 -->

**Level:** Intermediate. **Covers:** the steps from CAD to a machined part, kinds of toolpath, spindle speed, feed rate, passes and cutting time, tool radius compensation, and reading and writing basic G-code.

**Where it sits:** in part 7 (prototyping and fabrication).

**Source:** written from general engineering knowledge; the topic is on the official SSG 532 course outline, but not in the lecture notes. The cutting speeds are typical teaching values, so use your own cutter maker's table on a real machine. `scripts/diagrams/edp_optimisation_and_cam.py` reads the program out of this lesson, follows it move by move, and checks its path, passes and cutting time. It hasn't been run on a real machine.
