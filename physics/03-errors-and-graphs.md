---
id: cffea18b-6964-45f3-9a7c-e9c6d67e16d9
---

# Errors and Graphs

**A graph uses all your readings at the same time, shows you which one went wrong, and gives you the answer from its slope.**

## Before you start
<!-- bite: e0389718-4e27-4a16-aa6e-3bdd9f384e96 -->

- You can put points on a graph from a table.
- You know what an error is, and how to combine errors: [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

**What you will be able to do after this lesson:**

1. Choose axes and scales, and draw the best straight line.
2. Find the slope and the intercept, with their units, and say what they mean.
3. Turn a curve into a straight line.
4. Use logarithms to find an unknown power.
5. Find the error in a slope.

## What a graph does in the lab
<!-- bite: ecbdc441-3ec7-46e2-8e90-ca1384f5fd14 -->

You hang loads on a spring and write down how far it stretches each time. You get twelve numbers in a table. Quick: is the spring behaving? Did you make a mistake at the third load? You can't tell. Now draw them, and in one second your eye sees a straight line with one point off it.

> **Graphical analysis is finding a result from the slope and the intercept of the straight line that best fits a set of readings.**

A slope found from a line through six points is far better than an answer from one pair of numbers, because the line passes between the random errors. It is an average that you can see.

## Think of it like this
<!-- bite: e38b43b9-0d81-402c-a51b-8c1735adf1ec -->

You ask six people the way to the bus stop. Each one points in a slightly different direction. You don't follow only the last person. You look at all the arms, and walk down the middle of them. The best line is that middle.

**Where the picture stops working.** People can all be wrong together, and so can readings. If your instrument has a zero error, the whole line moves. But as you will see, the slope often survives.

## Setting up the graph
<!-- bite: 2dfb7e7a-e10d-4fad-9577-518373bf69e8 -->

You change one thing on purpose, and measure what it does.

1. **Independent variable**: This is the quantity you choose, such as the load. It goes along the bottom, on the $x$-axis.
2. **Dependent variable**: This is the quantity that answers, such as the extension. It goes up the side, on the $y$-axis.

When a question says "plot $A$ against $B$", $A$ goes up and $B$ goes along.

## Choosing a good scale
<!-- bite: f7bdc287-e051-4cf1-9adc-fc15667367f4 -->

Now prepare the paper:

- Write the name and the unit on each axis: "load (N)".
- Choose steps that are easy to read: 1, 2 or 5 for each big square. Never 3 or 7.
- Choose a scale that makes the points fill more than half of the paper.
- Mark each point with a small, sharp cross.

![The same six readings drawn twice. On the left they are squeezed into a corner. On the right they fill the paper.](images/graph-scales.svg)

## Drawing the best line
<!-- bite: 719e5667-10c8-467f-bf89-66ca7469d1ce -->

The **best line**, also known as the **line of best fit**, is the one straight line that passes as close as possible to all the points, with about as many above it as below it.

- Use a long, clear ruler and a sharp pencil.
- Do **not** join the points one to the next like a zigzag.
- Do **not** force the line through the first and last points, or through $(0, 0)$, unless the points agree.
- If one point is far from the line, go back and measure it again. If you can't, leave it out, and say so.

(There is a way to calculate the best line exactly, called least squares: see [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]]. On exam graph paper, your eye and a ruler are enough.)

## The slope and the intercept
<!-- bite: 132b1ac7-b8a4-4fdb-b785-f9cc9b6c6e27 -->

Every straight line has the same equation:

> **$y = mx + c$, where $m$ is the slope and $c$ is the intercept.**

- The **slope**, also known as the **gradient**, says how much $y$ goes up when $x$ goes along by 1.
- The **intercept** is the value of $y$ where the line cuts the $y$-axis, that is, at $x = 0$.

$$m = \frac{y_2 - y_1}{x_2 - x_1} = \frac{\text{up}}{\text{across}}$$

![A straight line. The intercept c is where it cuts the y-axis. A triangle shows the up and the across of the slope.](images/graph-mxc.svg)

## Three rules for a good slope
<!-- bite: c19a03c9-76bc-42cf-b84d-6215ec2993e5 -->

Three rules that examiners look for:

1. Take the two points **from the line**, not from your table.
2. Take them **far apart**, more than half the length of the line, so that a small reading error matters less.
3. Give the slope its **unit**: the unit of $y$ divided by the unit of $x$.

## Worked example 1: a spring
<!-- bite: 98e1c3be-de17-443d-a8a3-7768eff2cb1a -->

**Loads are hung on a spring. Find the slope of the graph of extension against load, and the stiffness $k = \dfrac{\text{load}}{\text{extension}}$ of the spring.**

| Load (N) | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Extension (cm) | 0 | 2.1 | 3.9 | 6.0 | 8.1 | 10.0 |

![The extension against the load, with a straight line from the origin to (5, 10).](images/graph-spring.svg)

The best line passes through $(0, 0)$ and $(5, 10)$.

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the points in} \\
&= \frac{10 - 0}{5 - 0} &&\text{subtract} \\
&= \frac{10}{5} &&\text{divide} \\
&= \mathbf{2 \text{ cm/N}}
\end{aligned}$$

So each newton stretches it by 2 cm. The stiffness is load over extension, which is the slope upside down:

$$\begin{aligned}
k &= \frac1m &&\text{put } m \text{ in} \\
&= \frac12 &&\text{divide} \\
&= \mathbf{0.5 \text{ N/cm}}
\end{aligned}$$

That is 50 N/m, because 1 m is 100 cm. A line through the origin means that $y$ is **directly proportional** to $x$: double the load, double the stretch.

## Worked example 2: a line that doesn't start at 0
<!-- bite: b86904c9-e10a-4fb4-b3b4-2ac59a4e55a7 -->

**A cell drives a current $I$, and the voltage $V$ across it is measured. The theory says $V = E - Ir$, where $E$ is the voltage of the cell when no current flows, and $r$ is the resistance inside the cell. Find $E$ and $r$.**

| $I$ (A) | 0.2 | 0.4 | 0.6 | 0.8 | 1.0 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $V$ (V) | 1.40 | 1.31 | 1.19 | 1.10 | 1.00 |

First, put the theory side by side with the equation of a line:

$$\begin{aligned}
V &= -r\,I + E \\
y &= m\,x + c
\end{aligned}$$

So if you plot $V$ against $I$, the slope is $-r$ and the intercept is $E$.

![The voltage against the current. The line falls from 1.5 V at zero current to 1.0 V at 1 A.](images/graph-cell.svg)

The best line passes through $(0.2, 1.40)$ and $(1.0, 1.00)$.

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the points in} \\
&= \frac{1.00 - 1.40}{1.0 - 0.2} &&\text{subtract} \\
&= \frac{-0.40}{0.8} &&\text{divide} \\
&= -0.5 \text{ V/A}
\end{aligned}$$

The slope is $-r$, so $\mathbf{r = 0.5\ \Omega}$ (volts per ampere are ohms). Run the line back to $I = 0$, and it cuts the axis at 1.5, so $\mathbf{E = 1.5 \text{ V}}$.

A line that falls has a **negative** slope. Don't lose the minus sign.

## Turning a curve into a straight line
<!-- bite: e6bf15dd-7b17-490a-805c-03d2335b321c -->

Drop a ball, and time how long it takes to fall different distances. The theory says $s = \frac12gt^2$. Plot $s$ against $t$, and you get this:

![Distance against time for a falling ball. The points lie on a curve that gets steeper.](images/graph-fall-curve.svg)

## Linearising: the recipe
<!-- bite: 9c6ba0ee-86ff-49bf-a8a2-1ca8d22d1b31 -->

A curve. Nobody can draw "the best curve" by eye, and a curve has no single slope. So we play a trick: don't plot $t$. Plot $t^2$.

$$\begin{aligned}
s &= \tfrac12g \times t^2 + 0 \\
y &= m \times x + c
\end{aligned}$$

Now $x$ is $t^2$, and the slope is $\frac12g$. This trick is called **linearising**: choosing what to plot, so that the graph comes out straight. The recipe:

1. Write the theory, and find the two things you measured.
2. Rearrange it until it looks like $y = mx + c$, where $x$ and $y$ contain only things you measured.
3. Read off what $m$ and $c$ stand for.

## Common formulas and what to plot
<!-- bite: c99e35ae-2d0f-41b6-8e02-cea209719fca -->

| The theory | Plot | Slope | Intercept |
| :--- | :--- | :--- | :--- |
| $s = \frac12gt^2$ | $s$ against $t^2$ | $\frac12g$ | 0 |
| $T = 2\pi\sqrt{\dfrac lg}$ | $T^2$ against $l$ | $\dfrac{4\pi^2}{g}$ | 0 |
| $V = E - Ir$ | $V$ against $I$ | $-r$ | $E$ |
| $PV = k$ | $P$ against $\dfrac1V$ | $k$ | 0 |
| $\dfrac1u + \dfrac1v = \dfrac1f$ | $\dfrac1v$ against $\dfrac1u$ | $-1$ | $\dfrac1f$ |
| $y = kx^n$ | $\log y$ against $\log x$ | $n$ | $\log k$ |

You don't need to memorise it. Cover the right side, and try to get each line with the recipe.

## Worked example 3: g from a falling ball
<!-- bite: dae79582-d011-460b-aacf-2997a01f4eb6 -->

**A ball falls a distance $s$ in a time $t$. Find $g$ from a straight-line graph.**

| $s$ (m) | 0.20 | 0.40 | 0.60 | 0.80 | 1.00 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $t$ (s) | 0.202 | 0.286 | 0.350 | 0.404 | 0.452 |
| $t^2$ (s²) | 0.041 | 0.082 | 0.122 | 0.163 | 0.204 |

The last row is ours: we squared each time. Now plot $s$ against $t^2$.

![Distance against time squared. The points now lie on a straight line through the origin and (0.204, 1.00).](images/graph-fall-line.svg)

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the points in} \\
&= \frac{1.00 - 0}{0.204 - 0} &&\text{divide} \\
&= 4.90 \text{ m/s}^2
\end{aligned}$$

$$\begin{aligned}
m &= \tfrac12g &&\text{multiply both sides by 2} \\
g &= 2m &&\text{put } m \text{ in} \\
&= 2 \times 4.90 &&\text{multiply} \\
&= \mathbf{9.8 \text{ m/s}^2}
\end{aligned}$$

## When you don't know the power
<!-- bite: aeb2d53e-8e95-4ff6-bb38-f3cfd814f7da -->

Sometimes you know only that $y = kx^n$, and you must find $n$ itself. What will you square, if you don't know the power? Take logarithms of both sides:

$$\begin{aligned}
y &= kx^n &&\text{take } \log \text{ of both sides} \\
\log y &= \log(kx^n) &&\text{the log of a product is a sum} \\
\log y &= \log k + \log x^n &&\text{bring the power down} \\
\log y &= n\log x + \log k
\end{aligned}$$

That is a straight line. Plot $\log y$ against $\log x$: the slope **is** the power $n$, and the intercept is $\log k$. (The log button on your calculator is the one to base 10.)

## Worked example 4: a ruler over the edge of a table
<!-- bite: 77ed677f-87a2-4b4e-9fc4-7ae17b319600 -->

**A ruler sticks out a length $L$ over the edge of a table, with a small mass at its end. The end sags by $y$. Theory says $y = kL^n$. Find $n$ and $k$.**

| $L$ (cm) | 10 | 20 | 30 | 40 |
| :--- | :-: | :-: | :-: | :-: |
| $y$ (mm) | 0.5 | 4.0 | 13.5 | 32.0 |
| $\log L$ | 1.000 | 1.301 | 1.477 | 1.602 |
| $\log y$ | $-0.301$ | 0.602 | 1.130 | 1.505 |

![log y against log L is a straight line from (1, −0.301) to (1.602, 1.505).](images/graph-log.svg)

$$\begin{aligned}
n &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the points in} \\
&= \frac{1.505 - (-0.301)}{1.602 - 1.000} &&\text{subtract} \\
&= \frac{1.806}{0.602} &&\text{divide} \\
&= \mathbf{3}
\end{aligned}$$

The line doesn't show $\log L = 0$, so find the intercept from a point on the line, here $(1, -0.301)$:

$$\begin{aligned}
y &= nx + \log k &&\text{put the point and } n \text{ in} \\
-0.301 &= 3 \times 1 + \log k &&\text{subtract 3 from both sides} \\
-3.301 &= \log k &&\text{raise 10 to both sides} \\
k &= 10^{-3.301} &&\text{work it out} \\
&= \mathbf{0.0005}
\end{aligned}$$

So $y = 0.0005L^3$. Twice the length gives $2^3 = 8$ times the sag. Check in the table: 0.5 mm at 10 cm, 4.0 mm at 20 cm. ✓

## The error in a slope
<!-- bite: f0d0f268-3b5c-45b9-9ae9-680574f47aa0 -->

Your points have errors, so the slope has one too. Draw each point with a small bar that shows its error. This is an **error bar**. Then draw two more lines that still pass through all the bars:

- the **steepest** line that is possible, and
- the **shallowest** line that is possible.

> **The error in a slope is half of the difference between the steepest and the shallowest possible slopes.**

$$\Delta m = \frac{m_{\text{steepest}} - m_{\text{shallowest}}}{2}$$

It is the half-range of part 1 again, this time for lines.

## Worked example 5: how good is that g?
<!-- bite: c378f74f-2b8a-4cfe-b7e9-18a5fb5437dd -->

**In the falling ball experiment, the best slope is 4.9, the steepest possible is 5.1 and the shallowest possible is 4.7 m/s². Find $g$ with its error.**

![The same points with error bars, and three lines: the steepest, the best and the shallowest.](images/graph-slope-error.svg)

$$\begin{aligned}
\Delta m &= \frac{m_{\text{steepest}} - m_{\text{shallowest}}}{2} &&\text{put the slopes in} \\
&= \frac{5.1 - 4.7}{2} &&\text{work it out} \\
&= 0.2 \text{ m/s}^2
\end{aligned}$$

$g = 2m$, and a pure number multiplies the error too:

$$\begin{aligned}
\Delta g &= 2 \times \Delta m &&\text{put the value in} \\
&= 2 \times 0.2 &&\text{multiply} \\
&= 0.4 \text{ m/s}^2
\end{aligned}$$

So $\mathbf{g = 9.8 \pm 0.4 \text{ m/s}^2}$.

## Reading between the points, and beyond them
<!-- bite: 753db763-35b5-4910-93cf-1b867f5e1906 -->

A line also answers questions you didn't measure.

- **Interpolation** is reading a value **between** your points. It is safe.
- **Extrapolation** is running the line on **beyond** your points. It is a guess that nothing changes out there.

## Worked example 6: 3.5 N, and 8 N
<!-- bite: a4eb7554-e274-4b09-9a6a-3b00eca78b7e -->

**For the spring of example 1, use the line to find the extension for 3.5 N. Can you do the same for 8 N?**

$$\begin{aligned}
y &= mx + c &&\text{put } m = 2 \text{, } x = 3.5 \text{ and } c = 0 \text{ in} \\
&= 2 \times 3.5 + 0 &&\text{multiply} \\
&= \mathbf{7 \text{ cm}}
\end{aligned}$$

For 8 N the line says 16 cm. But nobody tested the spring beyond 5 N. It may stretch out of shape and never come back.

![The line is solid up to 5 N. The point at 3.5 N is safe. Beyond 5 N the line is dashed, and 8 N is a guess.](images/graph-between.svg)

## Check your understanding
<!-- bite: 62fbe270-3384-4f9b-841b-34fcdee6bbf1 -->

1. <!-- q: mcq id="b388c6ee" -->
   A question says "plot a graph of temperature against time". What goes on the $y$-axis?

   - [ ] Time
   - [x] Temperature
   - [ ] Either one
   - [ ] The slope

   <details><summary>Answer</summary>

   "$A$ against $B$" puts $A$ up the side. Time is the one you choose, so it goes along the bottom.

   </details>

2. <!-- q: mcq id="1dd5104e" -->
   Which two points should you use for the slope?

   - [ ] The first two readings in the table
   - [ ] Two readings that are close together
   - [x] Two points on the best line, far apart
   - [ ] Any two readings

   <details><summary>Answer</summary>

   The line has averaged out the errors, and the single readings have not. Far apart, a small error in reading a point matters less.

   </details>

3. <!-- q: gap id="7cf222cb" answers="T^2|T²|T squared;l|length" -->
   For a pendulum, $T = 2\pi\sqrt{\dfrac lg}$. To get a straight line, plot ___ against ___.

   <details><summary>Answer</summary>

   Square both sides: $T^2 = \dfrac{4\pi^2}{g}\,l$. So plot $T^2$ against $l$, and the slope is $\dfrac{4\pi^2}{g}$.

   </details>

4. <!-- q: open id="f0cad51d" -->
   A student's balance has a zero error of $+2$ g, so every mass on the $x$-axis is 2 g too big. What does this do to the slope and to the intercept?

   <details><summary>Answer</summary>

   Every point moves 2 g to the right. The line keeps its tilt, so the **slope doesn't change**. The line moves sideways, so the **intercept changes**. This is one more reason to like graphs: a zero error shows up in the intercept and leaves the slope alone.

   </details>

## Check your understanding: worked problems
<!-- bite: 8ba4d2eb-c7a1-46d3-86dc-984802ccca3d -->

1. <!-- q: exact id="500d3deb" answer="2" -->
   A best line passes through $(0, 2)$ and $(5, 12)$. What is its slope?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the points in} \\
   &= \frac{12 - 2}{5 - 0} &&\text{subtract} \\
   &= \frac{10}{5} &&\text{divide} \\
   &= \mathbf{2}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="c1745a82" answer="5" accept="5 cm" -->
   A spring's length $y$ (cm) is measured for loads $x$ (N): $(1, 7)$, $(2, 9)$, $(3, 11)$, $(4, 13)$. How long is the spring with no load, in cm?

   <details><summary>Answer</summary>

   The slope is $\dfrac{13 - 7}{4 - 1} = 2$ cm/N. Use the point $(1, 7)$:

   $$\begin{aligned}
   y &= mx + c &&\text{put the values in} \\
   7 &= 2 \times 1 + c &&\text{subtract 2 from both sides} \\
   c &= \mathbf{5 \text{ cm}}
   \end{aligned}$$

   The intercept is the length at no load.

   </details>

3. <!-- q: exact id="8b835fb4" answer="9.8696" sigfigs="2" accept="9.9 m/s²" -->
   A graph of $T^2$ (s²) against $l$ (m) for a pendulum has a slope of 4.0 s²/m. The slope is $\dfrac{4\pi^2}{g}$. Find $g$ in m/s².

   <details><summary>Answer</summary>

   $$\begin{aligned}
   m &= \frac{4\pi^2}{g} &&\text{multiply both sides by } g \\
   mg &= 4\pi^2 &&\text{divide both sides by } m \\
   g &= \frac{4\pi^2}{m} &&\text{put } m \text{ in} \\
   &= \frac{4\pi^2}{4.0} &&\text{work it out} \\
   &= \mathbf{9.9 \text{ m/s}^2}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="b1b90ad0" -->
   A graph of $\log y$ against $\log x$ is a straight line with slope 0.5. How does $y$ depend on $x$?

   - [ ] $y$ is proportional to $x^2$
   - [x] $y$ is proportional to $\sqrt x$
   - [ ] $y = 0.5x$
   - [ ] $y = x + 0.5$

   <details><summary>Answer</summary>

   The slope of a log–log graph is the power, so $y = kx^{0.5} = k\sqrt x$.

   </details>

5. <!-- q: open id="cd01fe49" -->
   The steepest line through a set of error bars has a slope of 21 V/A, and the shallowest has a slope of 19 V/A. The best line has a slope of 20 V/A. Write the resistance with its error, and find the percentage error.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \Delta m &= \frac{m_{\text{steepest}} - m_{\text{shallowest}}}{2} &&\text{put the slopes in} \\
   &= \frac{21 - 19}{2} &&\text{work it out} \\
   &= 1\ \Omega
   \end{aligned}$$

   So $R = \mathbf{20 \pm 1\ \Omega}$. The percentage error is $\dfrac{1}{20} \times 100\% = \mathbf{5\%}$.

   </details>

## Flashcards
<!-- bite: 971ef308-34be-401f-a9ec-cb57906d53ae -->

1. <!-- card: id="e95a9b6d" --> Which variable goes on the $x$-axis?

   <details><summary>Answer</summary>

   The independent one: the one you choose and change.

   </details>

2. <!-- card: id="6a9533f2" --> How do you find the slope of a best line?

   <details><summary>Answer</summary>

   Take two points far apart **on the line**, and work out $\dfrac{y_2 - y_1}{x_2 - x_1}$, with its unit.

   </details>

3. <!-- card: id="05d870ae" --> What is linearising?

   <details><summary>Answer</summary>

   Choosing what to plot, so that a curved relationship gives a straight line $y = mx + c$.

   </details>

4. <!-- card: id="ddf9d0f2" --> For $y = kx^n$, what do the slope and the intercept of the log–log graph give?

   <details><summary>Answer</summary>

   The slope is $n$, and the intercept is $\log k$.

   </details>

5. <!-- card: id="2aea9ebf" --> How do you find the error in a slope?

   <details><summary>Answer</summary>

   Half of (steepest possible slope − shallowest possible slope).

   </details>

6. <!-- card: id="f890716b" --> What is extrapolation, and why is it risky?

   <details><summary>Answer</summary>

   Running the line beyond the readings. Nobody has checked that the straight line continues there.

   </details>

## Before moving on
<!-- bite: efb3836e-d8b7-44e4-acbe-17c8d209e838 -->

You are done when you can, with the lesson closed:

- [ ] Plot the falling ball as a straight line, and get $g$ from it.
- [ ] Say what the slope and the intercept mean for $V = E - Ir$.
- [ ] Find a power $n$ from a log–log graph.

You can now treat a table of readings. But where do the readings come from? In the lab somebody has to connect the meter and read it. **Next:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1: Meters and the Oscilloscope]].

## Related
<!-- bite: e2ef3f8b-7f68-42d8-a986-02fb2f8462bb -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]]: the errors of repeated readings
- [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]]: the best line by calculation

## About this lesson
<!-- bite: b848767c-1526-48e6-b7c3-974d654b2aa3 -->

**Level:** Foundation. **Covers:** choosing axes and scales, the best straight line, slope and intercept with units, linearising a formula, log–log graphs, the error in a slope, interpolation and extrapolation. Every answer is checked, and every picture drawn, by `scripts/diagrams/lab_100.py`.
