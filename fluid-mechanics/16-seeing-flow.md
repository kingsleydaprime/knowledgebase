---
id: 183bf815-d30c-4c44-a37f-46c0e3ed79bb
---

# Seeing Flow

**A puff of smoke can show you in one second what a page of numbers hides.**

## Before you start
<!-- bite: 90f96ef0-44c1-4e40-b162-7e00d0510954 -->

- You know streamlines, and the speeds $u$ and $v$: [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].
- You know why engineers cut a flow into small cells, and how long a time step may be: [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].
- For the program, you can read a little Python.

**After this lesson you will be able to:**

1. Tell a streamline, a pathline, a streakline and a timeline apart.
2. Measure a speed from two photographs.
3. Turn numbers on a grid into a picture that doesn't lie, and into an animation.
4. Say what a virtual laboratory must have before you may trust it.

## What flow visualisation is
<!-- bite: 7c5ac93d-75f8-4c24-9d42-ffb7e8f5bd00 -->

We have drawn streamlines round tanks and through pumps as if we could see them. But air is invisible, and clean water looks the same whether it moves or not. So who has ever seen a streamline?

> **Flow visualisation is making the movement of a fluid visible, either by adding or lighting something in a real fluid, or by drawing the numbers that a computer has worked out.**

So there are two roads to the same picture:

1. **From the real thing**: smoke, dye, small threads, lasers.
2. **From numbers**: arrows, coloured maps, moving dots.

Put the second road on a screen, let a student turn the knobs, and you have a **virtual laboratory**. That is where this lesson ends.

![Two roads to one picture of the flow round a tank: on top a wind tunnel with smoke and a camera, below a computer that solves the flow on a grid.](images/see-two.svg)

## Think of it like this
<!-- bite: ca807772-2f89-477d-9f53-56a05b6b4e46 -->

It is evening, and the suya man fans his fire. You can't see the wind. But you see the smoke go up, bend towards the road and curl round the corner of the kiosk. Without any instrument you now know where the wind goes, where it is fast, and where it whirls.

Where it stops matching: the smoke that you see now left the fire at different times. If the wind has changed in between, then the line of smoke is not the way that any single puff has gone. That sounds like a small thing. It fools even engineers, so we begin there.

## Four lines that people mix up
<!-- bite: 0cb14e5f-a782-4268-8885-095111f7a992 -->

1. **Streamline**: This is a line that follows the arrows of the flow **at one moment**. Freeze time, and draw along the arrows.
2. **Pathline**: This is the road that **one** particle has travelled. Take a photograph of one glowing dust grain with the camera left open for five seconds.
3. **Streakline**: This is the line of all the particles that have passed **one place**. Smoke from a chimney, or dye from a needle, draws a streakline.
4. **Timeline**: This is a line of particles that were let go **together**, side by side, a moment ago. It shows which part of the flow runs ahead.

> **In a steady flow, the streamlines, the pathlines and the streaklines are the same lines. In an unsteady flow they are three different lines.**

**Steady** means that at each place the flow never changes with time. If it does change, ask of every picture: which line am I looking at?

![Four small pictures. Arrows with a line along them, one grain with its road behind it, a chimney with a line of smoke, and a row of grains that is bent in the middle.](images/see-lines.svg)

## Worked example 1: the wind turns
<!-- bite: 12f532a8-91e8-43b7-bc81-545d9f55f3b5 -->

A chimney gives a puff every second. For the first 3 seconds the wind blows to the east at 2 m/s. Then it turns, and blows to the north at 2 m/s. Where are the puffs at $t = 5$ s? Draw the pathline of the first puff, and the streakline.

Follow each puff on its own. A puff that is born at the time $b$ goes east until $t = 3$, and north after that:

$$x = 2\,(3 - b), \qquad y = 2\,(T - 3)$$

where $T$ is the time of the picture.

**What we know:** 2 m/s, the turn at 3 s, $T = 5$ s. **What we want:** $x = ?$, $y = ?$ of the first puff ($b = 0$)

$$\begin{aligned}
x &= 2\,(3 - b) &&\text{put $b = 0$ in} \\
x &= 2 \times (3 - 0) &&\text{subtract} \\
x &= 2 \times 3 &&\text{multiply} \\
x &= \mathbf{6 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
y &= 2\,(T - 3) &&\text{put $T = 5$ in} \\
y &= 2 \times (5 - 3) &&\text{subtract} \\
y &= 2 \times 2 &&\text{multiply} \\
y &= \mathbf{4 \text{ m}}
\end{aligned}$$

The same for the others. A puff that is born after the turn only goes north:

| Born at (s) | 0 | 1 | 2 | 3 | 4 | 5 |
| :-- | --: | --: | --: | --: | --: | --: |
| Place at 5 s (m) | (6, 4) | (4, 4) | (2, 4) | (0, 4) | (0, 2) | (0, 0) |

- **The pathline** of the first puff goes 6 m east, and then 4 m north.
- **The streakline** goes 4 m north from the chimney, and then 6 m east. This is what your eye sees.
- **The streamlines** at $t = 5$ s are straight lines to the north.

Three different answers to "how does the wind blow?", and all of them are true.

![The chimney at the origin. The road of the first puff goes east and then north. The line of smoke at 5 seconds goes north and then east. Small arrows show the wind, all to the north.](images/see-ex1.svg)

## Making a real flow visible
<!-- bite: 200f89fd-a4a8-4de8-be63-bfb401f3d92d -->

| Way | What you do | What you see | Good for |
| :-- | :-- | :-- | :-- |
| **Dye** | let ink out of a thin needle in water | a streakline | slow water; Reynolds did this in 1883 |
| **Smoke** | let thin lines of smoke into a wind tunnel | streaklines | air round cars and buildings |
| **Tufts** | glue short threads on the surface | the direction at the wall | a wing or a real car: a thread that shakes shows where the flow lets go |
| **Oil film** | paint the surface with coloured oil | marks that the flow has rubbed | the thin layer at the wall |
| **Bubbles** | make tiny hydrogen bubbles on a wire | timelines | how the speed grows away from a wall |
| **Schlieren** | shine light past the flow at a sharp edge | places where the density changes | hot air and shock waves |

One warning for all of them. What you add must be so small and light that it goes **with** the flow. A grain of sand falls. A drop of smoke doesn't.

![A model car in a wind tunnel with smoke lines over it. Short threads lie flat on the roof and shake at the back, where the flow lets go.](images/see-tunnel.svg)

## From seeing to measuring: PIV
<!-- bite: efbbbe04-750d-49e1-87ec-d531cce3629f -->

Can a picture also give numbers? Put tiny shiny grains in the water. Light one thin slice of it with a laser. Take two photographs, a very short time $\Delta t$ apart. The computer cuts the picture into small windows, and in each window it finds how far the grains have moved together. This is **particle image velocimetry**, or PIV.

$$v = \dfrac{n\,s}{\Delta t}$$

- $n$ is how many pixels the grains moved.
- $s$ is the scale: how many metres one pixel shows.

Do it for a thousand windows, and you have a thousand arrows from one flash.

![Two photographs of the same window, 2 milliseconds apart. The pattern of grains has moved 8 pixels to the right.](images/see-piv.svg)

## Worked example 2: a speed from two photographs
<!-- bite: bff23c81-c1d3-4905-8757-86f638747e5e -->

In one window the grains moved 8 pixels. One pixel shows 0.1 mm of water, and the photographs were 2 ms apart. How fast is the water?

**What we know:** $n = 8$, $s = 0.1$ mm $= 0.0001$ m, $\Delta t = 2$ ms $= 0.002$ s. **What we want:** $v = ?$

$$\begin{aligned}
v &= \dfrac{n\,s}{\Delta t} &&\text{put the values in} \\
v &= \dfrac{8 \times 0.0001}{0.002} &&\text{multiply on top} \\
v &= \dfrac{0.0008}{0.002} &&\text{divide} \\
v &= \mathbf{0.4 \text{ m/s}}
\end{aligned}$$

**Your turn.** Next to the wall, the same photographs show a movement of only 1.5 pixels. How fast is the water there?

<details><summary>Check</summary>

**What we know:** $n = 1.5$, $s = 0.0001$ m, $\Delta t = 0.002$ s. **What we want:** $v = ?$

$$\begin{aligned}
v &= \dfrac{n\,s}{\Delta t} &&\text{put the values in} \\
v &= \dfrac{1.5 \times 0.0001}{0.002} &&\text{multiply on top} \\
v &= \dfrac{0.00015}{0.002} &&\text{divide} \\
v &= \mathbf{0.075 \text{ m/s}}
\end{aligned}$$

</details>

## From numbers to a picture
<!-- bite: e84f4dc6-4e16-463c-8037-3eb1ebffdf29 -->

A flow program gives you millions of numbers: at each point of a grid $u$, $v$ and the pressure. Nobody can read that. Choose the picture that fits your question:

| You ask | Draw |
| :-- | :-- |
| Which way, and how fast? | **arrows** on a thin grid (every tenth point is enough) |
| Where does the air go? | **streamlines** from a few chosen starting points |
| Where is the pressure high? | a **colour map**, or **contour lines** |
| Where are the whirls? | a colour map of the vorticity |
| What does it look like in 3D? | a **cut** through the flow, or a **surface** on which one value is the same |

Free programs such as ParaView do all of these. But the program can't choose for you, and too much on one picture shows nothing.

![The same flow behind a post drawn three ways: arrows, streamlines, and a colour map of the vorticity with whirls that turn left and right.](images/see-three.svg)

## A colour map can lie
<!-- bite: d0df69cc-d7e4-4d0f-a101-8b5ec0142bcc -->

You draw a pressure that falls smoothly from left to right. With the rainbow colours, your eye sees a sharp edge at the yellow. There is no edge. The colours made it. So:

1. **Use colours that go steadily from dark to light.** Then a bigger number always looks brighter, also in a black-and-white print, and also to somebody who can't tell red from green.
2. **For plus and minus**, use two colours with white at zero.
3. **Always draw the colour bar**, with units.
4. **Keep the same scale** when you compare two pictures. Otherwise the small flow looks as wild as the big one.

![The same smooth ramp drawn twice. The rainbow seems to have stripes. The steady map goes evenly from dark to light.](images/see-colour.svg)

## Worked example 3: the speed between the grid points
<!-- bite: 16f8e868-93b1-4969-adc7-a38047040668 -->

The program knows the speed only at the grid points. A moving dot is nearly always **between** them. So we must guess: we mix the four corners of the cell, and the nearer corner counts more. This is **bilinear interpolation**. It is only a straight-line mix, done three times: along the bottom, along the top, and then between the two.

$$v = v_{\text{left}} + f\,(v_{\text{right}} - v_{\text{left}})$$

where $f$ is how far across you are, from 0 to 1.

At the bottom corners of a cell the speeds are 2 and 4 m/s, and at the top corners 3 and 7 m/s. The dot is a quarter of the way across, and half of the way up.

**What we know:** bottom 2 and 4, top 3 and 7, $f_x = 0.25$, $f_y = 0.5$. **What we want:** $v = ?$

$$\begin{aligned}
v_{\text{bottom}} &= v_{\text{left}} + f_x\,(v_{\text{right}} - v_{\text{left}}) &&\text{put the values in} \\
v_{\text{bottom}} &= 2 + 0.25 \times (4 - 2) &&\text{subtract} \\
v_{\text{bottom}} &= 2 + 0.25 \times 2 &&\text{multiply} \\
v_{\text{bottom}} &= 2 + 0.5 &&\text{add} \\
v_{\text{bottom}} &= 2.5 \text{ m/s}
\end{aligned}$$

$$\begin{aligned}
v_{\text{top}} &= v_{\text{left}} + f_x\,(v_{\text{right}} - v_{\text{left}}) &&\text{put the values in} \\
v_{\text{top}} &= 3 + 0.25 \times (7 - 3) &&\text{subtract} \\
v_{\text{top}} &= 3 + 0.25 \times 4 &&\text{multiply} \\
v_{\text{top}} &= 3 + 1 &&\text{add} \\
v_{\text{top}} &= 4 \text{ m/s}
\end{aligned}$$

$$\begin{aligned}
v &= v_{\text{bottom}} + f_y\,(v_{\text{top}} - v_{\text{bottom}}) &&\text{put the values in} \\
v &= 2.5 + 0.5 \times (4 - 2.5) &&\text{subtract} \\
v &= 2.5 + 0.5 \times 1.5 &&\text{multiply} \\
v &= 2.5 + 0.75 &&\text{add} \\
v &= \mathbf{3.25 \text{ m/s}}
\end{aligned}$$

![A square cell with 2 and 4 at the bottom corners and 3 and 7 at the top corners. On the bottom edge 2.5 is marked, on the top edge 4, and between them the dot with 3.25.](images/see-ex3.svg)

## Worked example 4: moving a dot, and why the easy way is wrong
<!-- bite: 5478380f-392b-4264-9f2f-4448570331da -->

To animate a flow, drop some dots in it and move them in small steps. The easy way is **Euler's method**: read the speed where the dot is, and go straight on for a time $\Delta t$.

$$x_{\text{new}} = x + u\,\Delta t, \qquad y_{\text{new}} = y + v\,\Delta t$$

Try it on water that turns in a circle, $u = -y$ and $v = x$. The dot starts at $(1, 0)$, and $\Delta t = 0.5$ s. In truth it must stay exactly 1 m from the middle.

**What we know:** $x = 1$, $y = 0$, so $u = 0$ and $v = 1$; $\Delta t = 0.5$ s. **What we want:** $y_{\text{new}} = ?$, the distance $r = ?$

$$\begin{aligned}
y_{\text{new}} &= y + v\,\Delta t &&\text{put the values in} \\
y_{\text{new}} &= 0 + 1 \times 0.5 &&\text{multiply} \\
y_{\text{new}} &= 0 + 0.5 &&\text{add} \\
y_{\text{new}} &= \mathbf{0.5 \text{ m}}
\end{aligned}$$

$x$ stays 1, because $u = 0$. So

$$\begin{aligned}
r &= \sqrt{x^2 + y^2} &&\text{put the values in} \\
r &= \sqrt{1^2 + 0.5^2} &&\text{square the first} \\
r &= \sqrt{1 + 0.5^2} &&\text{square the second} \\
r &= \sqrt{1 + 0.25} &&\text{add} \\
r &= \sqrt{1.25} &&\text{take the square root} \\
r &= \mathbf{1.118 \text{ m}}
\end{aligned}$$

After one step the dot is already 12% too far out, and every step throws it further. On the screen you would see water spiral outwards, and the water doesn't do that.

**The cure:** go **half** a step, read the speed **there**, come back, and use that speed for the whole step. This is the **midpoint method**. Halfway the dot is at $(1, 0.25)$, where $u = -0.25$ and $v = 1$. Use these from the start:

$$\begin{aligned}
x_{\text{new}} &= x + u\,\Delta t &&\text{put the values in} \\
x_{\text{new}} &= 1 + (-0.25) \times 0.5 &&\text{multiply} \\
x_{\text{new}} &= 1 - 0.125 &&\text{subtract} \\
x_{\text{new}} &= \mathbf{0.875 \text{ m}}
\end{aligned}$$

Now the dot is at $(0.875, 0.5)$, which is 1.008 m from the middle. The error fell from 12% to less than 1%.

![A circle of radius 1. Euler's step goes straight up to (1, 0.5), outside the circle. The midpoint step ends at (0.875, 0.5), almost on the circle.](images/see-ex4.svg)

## A program that moves a dot
<!-- bite: ded2d59c-83d3-4eec-8154-b37e6dce48df -->

Save this as `flow_lab.py`, and run it with `python3 flow_lab.py`:

```python
# flow_lab.py: carry a dot once round a whirl, in two ways
import math


def speed(x, y):
    """The flow: water that turns like a wheel, once in 2 pi seconds."""
    return -y, x


def euler(x, y, dt):
    u, v = speed(x, y)
    return x + u * dt, y + v * dt


def midpoint(x, y, dt):
    u, v = speed(x, y)
    u, v = speed(x + u * dt / 2, y + v * dt / 2)   # the speed halfway
    return x + u * dt, y + v * dt


def after_one_turn(step, n):
    """Start 1 m from the middle, take n steps, and say how far out the dot is."""
    x, y = 1.0, 0.0
    for _ in range(n):
        x, y = step(x, y, 2 * math.pi / n)
    return math.hypot(x, y)


print("steps   euler   midpoint   (the truth is 1.000)")
for n in (20, 100, 500):
    print(f"{n:5}  {after_one_turn(euler, n):6.3f}  {after_one_turn(midpoint, n):9.3f}")
```

It should print:

```text
steps   euler   midpoint   (the truth is 1.000)
   20   2.563      1.025
  100   1.218      1.000
  500   1.040      1.000
```

With 20 steps, Euler's dot ends more than twice as far out as it should. Even 500 of his steps are worse than 100 steps of the midpoint. To see a different flow, change only `speed`.

## Worked example 5: how many pictures?
<!-- bite: 37b08604-f125-444e-b023-3f33088437b6 -->

Air at 10 m/s passes a round post that is 0.5 m wide. Whirls leave the post on the left and on the right in turn, and each pair takes 0.25 s. We want to show this **eight times slower**, at 25 pictures a second. The cells of the grid are 0.01 m wide, and the fastest air goes at 20 m/s.

**What we know:** real time 0.25 s, 8 times slower, 25 pictures/s, $\Delta x = 0.01$ m, $u_{\max} = 20$ m/s. **What we want:** pictures $n = ?$, time between pictures $T = ?$, the longest step $\Delta t = ?$, steps for each picture $k = ?$

$$\begin{aligned}
n &= \text{real time} \times \text{slowing} \times \text{pictures a second} &&\text{put the values in} \\
n &= 0.25 \times 8 \times 25 &&\text{multiply the first two} \\
n &= 2 \times 25 &&\text{multiply} \\
n &= \mathbf{50}
\end{aligned}$$

$$\begin{aligned}
T &= \dfrac{\text{real time}}{n} &&\text{put the values in} \\
T &= \dfrac{0.25}{50} &&\text{divide} \\
T &= \mathbf{0.005 \text{ s}}
\end{aligned}$$

But the program may not go on so far in one step. No bit of air may jump over a whole cell:

$$\begin{aligned}
\Delta t &= \dfrac{\Delta x}{u_{\max}} &&\text{put the values in} \\
\Delta t &= \dfrac{0.01}{20} &&\text{divide} \\
\Delta t &= \mathbf{0.0005 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
k &= \dfrac{T}{\Delta t} &&\text{put the values in} \\
k &= \dfrac{0.005}{0.0005} &&\text{divide} \\
k &= \mathbf{10}
\end{aligned}$$

So calculate ten small steps, then draw one picture. The step belongs to the **calculation**, and the picture belongs to the **eye**. Don't mix the two.

![A time line of 0.25 seconds with 50 pictures. One gap between two pictures is blown up and shows ten small steps of 0.0005 seconds.](images/see-frames.svg)

## Virtual laboratories
<!-- bite: 427413b9-c69f-4dc8-b0f8-8c49dac3a48e -->

A pump test rig costs a lot, and forty students can't stand round it. A phone each, they have.

> **A virtual laboratory is a computer model of an experiment in which the learner changes the conditions, watches what happens and takes readings, as in a real laboratory.**

A good one has five parts:

1. **A real model behind it.** The equations move the picture, not an artist.
2. **Knobs**: the speed, the size, the fluid.
3. **Instruments** that the student reads: a ruler, a pressure gauge, a clock.
4. **A task**: "find the speed at which the smoke begins to whirl".
5. **A place to compare** with a real measurement.

| It is good at | It can't do |
| :-- | :-- |
| danger: a dam that breaks, a gas that leaks | teach your hands to fix a leak |
| things too small, too fast or too big | surprise its maker: what isn't in the model never happens |
| trying a hundred times for free | give you the honest mess of real readings |

So use both. First the virtual one, to learn what to look for. Then the real one, to learn whether it is true.

![The screen of a virtual laboratory: a post in a stream of smoke, a slider for the speed, a gauge for the pressure and a table for the readings.](images/see-vlab.svg)

## Worked example 6: may we trust this virtual lab?
<!-- bite: 87cf268d-0d23-47b9-88c9-c0b6fe4e6777 -->

A virtual pipe says that the water in the middle moves at 0.42 m/s. In the real pipe, PIV measures 0.40 m/s, and the students know that PIV may be wrong by 3%. The class will accept a model that is within 10%.

**What we know:** model 0.42 m/s, real 0.40 m/s. **What we want:** the error $e = ?$ in per cent

$$\begin{aligned}
e &= \dfrac{\text{model} - \text{real}}{\text{real}} \times 100 &&\text{put the values in} \\
e &= \dfrac{0.42 - 0.40}{0.40} \times 100 &&\text{subtract} \\
e &= \dfrac{0.02}{0.40} \times 100 &&\text{divide} \\
e &= 0.05 \times 100 &&\text{multiply} \\
e &= \mathbf{5\%}
\end{aligned}$$

So we accept it, **for flows like this one**. The error is bigger than the 3% of the measurement, so the model really is a little too fast. This comparison is **validation**. Before it, the makers must also do **verification**: use smaller cells and smaller steps, and see that the answer stops changing.

![Two points with their bars: the measurement at 0.40 with a bar of 0.012, and the model at 0.42 outside that bar but inside the band of ten per cent.](images/see-ex6.svg)

## Seeing flow on one page
<!-- bite: 7eef4eaa-04cc-4fba-a18f-cb9bc32b6441 -->

1. **Streamline**: one moment. **Pathline**: one particle. **Streakline**: one place. **Timeline**: let go together.
2. Steady flow: the first three are the same. Unsteady: ask which one you see.
3. **PIV:** $v = \dfrac{n\,s}{\Delta t}$.
4. **Between grid points:** mix along the bottom, along the top, then between them.
5. **Move the dots** with the midpoint method. Euler throws them outwards.
6. **Step** for the calculation: $\Delta t \le \dfrac{\Delta x}{u_{\max}}$. **Picture** for the eye: about 25 a second.
7. **Colours** go steadily from dark to light, with a bar and units.
8. **Virtual lab:** verify it (smaller cells), then validate it (a real measurement).

## Common pitfalls
<!-- bite: 775956e8-5f7d-42fd-bdfa-386eb8a720e4 -->

1. **Calling smoke a streamline** in a wind that changes. It is a streakline.
2. **Using grains that are too heavy.** They show where the grains go, and not where the water goes.
3. **Drawing every arrow.** You get a black carpet.
4. **Two pictures with two different scales**, side by side.
5. **Believing a beautiful animation.** Beauty is no proof. Ask for the comparison with a measurement.

## Check your understanding
<!-- bite: a384bc05-a7cb-465b-bea4-d0005c3cd938 -->

1. <!-- q: mcq id="9c36e452" -->
   Dye flows out of a needle that is fixed in a river, and you take one photograph. The river's flow keeps changing. Which line does the dye show?

   - [ ] A streamline
   - [ ] A pathline
   - [x] A streakline
   - [ ] A timeline

   <details><summary>Answer</summary>

   A streakline: all the water that has passed one place, the needle.

   </details>

2. <!-- q: gap id="8fd64134" answers="steady" -->
   Streamlines, pathlines and streaklines are the same lines when the flow is ___.

   <details><summary>Answer</summary>

   Steady: at each place the flow never changes with time.

   </details>

3. <!-- q: mcq id="9e9ee6cf" -->
   Threads are glued on the roof of a car in a wind tunnel. At the back they shake and point in all directions. What does that tell you?

   - [ ] The air there is very fast and smooth
   - [x] The flow has let go of the surface there
   - [ ] The threads are too light
   - [ ] The pressure there is the highest

   <details><summary>Answer</summary>

   The flow has separated. Where the flow holds on to the surface, the threads lie flat and point along it.

   </details>

4. <!-- q: open id="1c933f1e" -->
   Give two reasons for not using rainbow colours on a map of the pressure.

   <details><summary>Answer</summary>

   They make edges that aren't in the numbers, for example at the yellow. And their brightness goes up and down, so they can't be read in a black-and-white print or by somebody who is colour-blind.

   </details>

5. <!-- q: open id="821967e0" -->
   What is the difference between verifying and validating a virtual laboratory?

   <details><summary>Answer</summary>

   Verifying asks whether the equations are solved correctly: use smaller cells and steps, and see that the answer stops changing. Validating asks whether they are the right equations: compare with a real measurement.

   </details>

## Check your understanding: worked problems
<!-- bite: 646b2b02-1e8a-40ed-a8d1-f590805c1f1b -->

1. <!-- q: exact id="d68c756f" answer="1.5" -->
   Two PIV photographs are 1 ms apart. The grains in one window moved 6 pixels, and one pixel shows 0.25 mm. Find the speed in m/s.

   <details><summary>Answer</summary>

   **What we want:** $v = ?$

   $$\begin{aligned}
   v &= \dfrac{n\,s}{\Delta t} &&\text{put the values in} \\
   v &= \dfrac{6 \times 0.00025}{0.001} &&\text{multiply on top} \\
   v &= \dfrac{0.0015}{0.001} &&\text{divide} \\
   v &= \mathbf{1.5 \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: points id="387c7c47" xmin="0" xmax="8" ymin="0" ymax="8" step="1" snap="1" answer="4,3 2,3 0,3" -->
   A chimney stands at $(0, 0)$ and gives a puff each second. The wind blows east at 2 m/s until $t = 2$ s, and then north at 1 m/s. Mark where the puffs born at $t = 0$, $1$ and $2$ s are at $t = 5$ s.

   <details><summary>Answer</summary>

   Each one goes north for 3 s, which is 3 m. Before that, they go east for 2 s, 1 s and 0 s, which is 4, 2 and 0 m. So the places are $(4, 3)$, $(2, 3)$ and $(0, 3)$.

   </details>

3. <!-- q: exact id="a25f960e" answer="5" -->
   At the bottom corners of a cell the pressure is 4 Pa and 8 Pa, and at the top corners 2 Pa and 6 Pa. Find the pressure exactly in the middle of the cell, in Pa.

   <details><summary>Answer</summary>

   **What we want:** $p = ?$ The middle has $f_x = 0.5$ and $f_y = 0.5$. Halfway along the bottom is 6, and halfway along the top is 4.

   $$\begin{aligned}
   p &= p_{\text{bottom}} + f_y\,(p_{\text{top}} - p_{\text{bottom}}) &&\text{put the values in} \\
   p &= 6 + 0.5 \times (4 - 6) &&\text{subtract} \\
   p &= 6 + 0.5 \times (-2) &&\text{multiply} \\
   p &= 6 - 1 &&\text{subtract} \\
   p &= \mathbf{5 \text{ Pa}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="54052a96" answer="0.2" -->
   A flow has $u = -y$ and $v = x$ (in m/s and m). A dot is at $(2, 0)$. Where is it on the $y$ axis after one Euler step of 0.1 s, in metres?

   <details><summary>Answer</summary>

   **What we want:** $y_{\text{new}} = ?$ At $(2, 0)$ the speed is $v = 2$.

   $$\begin{aligned}
   y_{\text{new}} &= y + v\,\Delta t &&\text{put the values in} \\
   y_{\text{new}} &= 0 + 2 \times 0.1 &&\text{multiply} \\
   y_{\text{new}} &= 0 + 0.2 &&\text{add} \\
   y_{\text{new}} &= \mathbf{0.2 \text{ m}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="b4a0eaae" answer="0.001" -->
   The cells of a grid are 0.03 m wide, and the fastest water moves at 30 m/s. What is the longest time step in which no water jumps over a cell, in seconds?

   <details><summary>Answer</summary>

   **What we want:** $\Delta t = ?$

   $$\begin{aligned}
   \Delta t &= \dfrac{\Delta x}{u_{\max}} &&\text{put the values in} \\
   \Delta t &= \dfrac{0.03}{30} &&\text{divide} \\
   \Delta t &= \mathbf{0.001 \text{ s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 5025d6ce-c2f9-40f7-815d-653f44e60028 -->

1. <!-- card: id="79d36622" --> What is a streakline?

   <details><summary>Answer</summary>

   The line of all the particles that have passed one place, such as smoke from a chimney.

   </details>

2. <!-- card: id="009bd143" --> What is a pathline?

   <details><summary>Answer</summary>

   The road that one single particle has travelled.

   </details>

3. <!-- card: id="084d08a2" --> How does PIV measure a speed?

   <details><summary>Answer</summary>

   It takes two photographs a short time apart, finds how far the grains in a window moved, and divides by the time.

   </details>

4. <!-- card: id="9e764a05" --> What does the midpoint method do differently from Euler's?

   <details><summary>Answer</summary>

   It goes half a step, reads the speed there, and uses that speed for the whole step.

   </details>

5. <!-- card: id="93dc014c" --> What is a virtual laboratory?

   <details><summary>Answer</summary>

   A computer model of an experiment in which the learner changes the conditions, watches and takes readings.

   </details>

## Practice — independent task
<!-- bite: 644534e2-fbbe-4e2b-bedb-57d5f0c7479e -->

Make your own flow visible. You need a wide tray, water, a little milk or food colour, a pen and a phone.

1. Fill the tray 1 cm deep, and let the water rest for five minutes.
2. Let a line of drops fall across the tray. Pull the pen, standing upright, slowly through the line, and film from above.
3. Find in your film: a place where the flow holds on to the pen, the place where it lets go, and two whirls that turn in opposite directions.
4. Measure. Put a ruler in the picture, choose two frames, and work out how fast one whirl moves with $v = \dfrac{n\,s}{\Delta t}$.
5. In `flow_lab.py`, change `speed` to `return x, -y`. Start the dot at $(0.1, 2)$, and print its place after each of 20 steps of 0.1 s. Which flow of lesson 11 is this?

**Done when:** you have one photograph with three labels, one speed with its unit, and a list of 20 places whose product $xy$ hardly changes. (That product is the stream function, so the dot stays on its streamline.)

## Before moving on
<!-- bite: ba16a4c8-19bc-4482-acd0-81b235747892 -->

You are done when you can, with the lesson closed:

- [ ] Draw a pathline and a streakline for a wind that turns.
- [ ] Get a speed out of two photographs.
- [ ] Mix the corners of a cell, and move a dot with the midpoint method.
- [ ] Say how you would test a virtual laboratory.

You can now ask any flow to show itself. **Next:** this is the last lesson of the subject. Where the flow must be calculated cell by cell, go on with [[finite-element-method/index|The Finite Element Method]].

## Related
<!-- bite: 943478b6-b939-444f-9e90-9149309d72b1 -->

- [[computer-graphics/index|Computer Graphics]]: how the pictures are drawn on the screen
- [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]]: the equations behind the numbers

## About this lesson
<!-- bite: e98358ea-0c64-4d7a-b06c-0691fa772204 -->

- **Not run yet:** `flow_lab.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** streamlines, pathlines, streaklines and timelines, dye, smoke, tufts, oil, bubbles and schlieren, particle image velocimetry, arrows, streamlines and colour maps, honest colours, bilinear interpolation, Euler's and the midpoint method, time steps and frames, and virtual laboratories. Part of the LAG-SSG 569 (Computational Thermo-fluid Mechanics) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. Every worked number is checked, and every picture drawn, by `scripts/diagrams/seeing_flow.py`.
