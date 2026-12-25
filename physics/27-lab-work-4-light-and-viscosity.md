---
id: 8012dbb6-7555-4bf0-8a74-a6ca7b4ca7f4
---

# Lab Work 4: Light and Viscosity

**Glass bends light by an amount you can measure with pins, and a thick liquid slows a ball by an amount you can time.**

## Before you start
<!-- bite: a15c11ff-c219-4cb1-9a29-7f0febcb43ab -->

- You can turn a formula into a straight line, and find its slope: [[physics/03-errors-and-graphs|Errors and Graphs]].
- You can find a sine on your calculator (set it to degrees), and add fractions.

**What you will be able to do after this lesson:**

1. Find the refractive index of glass.
2. Find the focal length of a lens, from one reading and from a graph.
3. Find the viscosity of a liquid with a falling ball.

## What refraction is
<!-- bite: 67965520-ab68-44e9-be59-c0023c7a0a5f -->

A straw in a glass of water looks broken at the surface. Light travels more slowly in water or glass than in air, and when it enters at a slant, it changes direction.

![A ray enters a glass block, bends towards the normal, crosses the block, and leaves parallel to the way it came.](images/lab-refraction.svg)

## Snell's law
<!-- bite: b58b8294-fc80-47d1-812a-5559e1d4c01d -->

Three names describe the bend:

1. **Normal**: This is an imaginary line at 90° to the surface, where the ray hits it.
2. **Angle of incidence** ($i$): This is the angle between the incoming ray and the normal.
3. **Angle of refraction** ($r$): This is the angle between the bent ray and the normal.

> **Snell's law: for two given materials, $\dfrac{\sin i}{\sin r}$ is a constant, called the refractive index, $n$.**

Measure angles from the **normal**, never from the surface of the glass.

## Experiment 1: a glass block and pins
<!-- bite: ab577151-a354-4daf-bc1a-97ff7161e49e -->

**Method:** draw round the block on white paper. Stick two pins in a slanting line on one side. Look through the other side, and place two more pins so that all four seem to stand in one line. Take the block away and join the marks. Measure $i$ and $r$ with a protractor. Repeat for five angles.

Snell's law gives $\sin i = n \times \sin r + 0$. So plot $\sin i$ against $\sin r$. The slope is $n$.

**Precautions:** keep the pins upright, and look at their feet, not their heads. Put each pair of pins at least 5 cm apart. Use a sharp pencil.

## Worked example 1: the refractive index of glass
<!-- bite: 6c8c38df-13fb-4469-8314-207b465bb4ad -->

**Find $n$ from these readings.**

| $i$ | 20° | 30° | 40° | 50° | 60° |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $r$ | 13.0° | 19.5° | 25.5° | 30.5° | 35.5° |
| $\sin i$ | 0.342 | 0.500 | 0.643 | 0.766 | 0.866 |
| $\sin r$ | 0.225 | 0.334 | 0.431 | 0.508 | 0.581 |

![sin i against sin r. The best line goes from the origin to (0.60, 0.90).](images/lab-snell-graph.svg)

$$\begin{aligned}
n &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{0.90 - 0}{0.60 - 0} &&\text{divide} \\
&= \mathbf{1.5}
\end{aligned}$$

A sine is a ratio, so $n$ has no unit. If you plot the angles themselves, you get a curve. It must be the sines.

## What a lens does
<!-- bite: 9b50c257-2696-43bd-97f0-963f12c380ba -->

A **converging lens** is thicker in the middle. It bends the light from one point so that it meets again at another point, and makes an **image**.

## The lens formula
<!-- bite: 90eaa260-6e0c-4cb3-8af5-a8612a5328ae -->

Three distances describe a lens at work:

![An arrow 30 cm in front of a lens. Its image is 60 cm behind the lens, upside down and twice as tall.](images/lab-lens.svg)

1. **Focal length** ($f$): This is the distance from the lens to the point where light from far away meets.
2. **Object distance** ($u$): This is the distance from the object to the lens.
3. **Image distance** ($v$): This is the distance from the lens to the sharp image.

> **The lens formula is $\dfrac1f = \dfrac1u + \dfrac1v$.**

The **magnification** is how many times bigger the image is: $M = \dfrac vu$.

**Quick check in any room:** hold the lens so that a far window makes a sharp picture on the wall. The distance from the lens to the wall is about $f$.

## Worked example 2: one pair of readings
<!-- bite: 9496c8ed-5871-4d08-aaef-350604167bbf -->

**An object is 30 cm from a lens, and a sharp image forms 60 cm behind it. Find the focal length and the magnification.**

$$\begin{aligned}
\frac1f &= \frac1u + \frac1v &&\text{put the values in} \\
&= \frac{1}{30} + \frac{1}{60} &&\text{use a common bottom} \\
&= \frac{2}{60} + \frac{1}{60} &&\text{add} \\
&= \frac{3}{60} &&\text{turn both sides upside down} \\
f &= \mathbf{20 \text{ cm}}
\end{aligned}$$

$$\begin{aligned}
M &= \frac vu &&\text{put the values in} \\
&= \frac{60}{30} &&\text{divide} \\
&= \mathbf{2}
\end{aligned}$$

The picture above is drawn to these numbers. The step that people forget is the last one: $\dfrac{3}{60}$ is $\dfrac1f$, not $f$.

## Experiment 2: the focal length from a graph
<!-- bite: 4b29e0af-ed89-459d-8986-e17deaf6afd1 -->

**Method:** put a lamp, a lens and a white screen in one line. Set $u$, move the screen until the image is sharp, and measure $v$. Repeat for five values of $u$.

Rearrange the formula: $\dfrac1v = -1 \times \dfrac1u + \dfrac1f$. So plot $\dfrac1v$ against $\dfrac1u$. The slope should be $-1$, and the line cuts **both** axes at $\dfrac1f$.

**Precautions:** keep the lamp, the lens and the screen at the same height. Work in a dim room. Move the screen past the sharp point and back again. $u$ must be bigger than $f$, or no image will land on the screen.

## Worked example 3: both intercepts
<!-- bite: eaf2a98b-b592-45e5-90c2-2ec2dcd83918 -->

**Find the focal length from these readings.**

| $u$ (cm) | 15 | 20 | 25 | 30 | 40 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $v$ (cm) | 30.0 | 20.0 | 16.7 | 15.0 | 13.3 |
| $\frac1u$ (per cm) | 0.067 | 0.050 | 0.040 | 0.033 | 0.025 |
| $\frac1v$ (per cm) | 0.033 | 0.050 | 0.060 | 0.067 | 0.075 |

![1/v against 1/u. The line falls and cuts both axes at 0.10 per centimetre.](images/lab-lens-graph.svg)

The line cuts each axis at 0.10, so $\dfrac1f = 0.10$ per cm.

$$\begin{aligned}
f &= \frac{1}{\text{intercept}} &&\text{put the intercept in} \\
&= \frac{1}{0.10} &&\text{divide} \\
&= \mathbf{10 \text{ cm}}
\end{aligned}$$

If the two intercepts come out a little different, take their mean.

## What viscosity is
<!-- bite: 94ddbc88-93c5-41c1-b5e0-072005445eb2 -->

Pour water, and then pour honey. Honey takes its time.

> **Viscosity, $\eta$, is a measure of how strongly a liquid resists flowing. Its unit is the pascal second (Pa s).**

## Terminal velocity
<!-- bite: 50cffc5a-9515-4656-832d-5f50e7ee4817 -->

The symbol is "eta". Drop a small ball into a thick liquid. Three forces act on it: its **weight** pulls down, the **upthrust** of the liquid pushes up, and the **viscous drag** of the liquid pushes up too. The drag grows as the ball speeds up. Soon the forces balance, and the ball stops speeding up. From there on it falls at a steady speed, the **terminal velocity**.

![A ball falls through a thick liquid. It is timed between two marks, below the part where it is still speeding up. Weight acts down, upthrust and drag act up.](images/lab-stokes.svg)

A man called Stokes worked out the drag on a small ball. Setting weight = upthrust + drag gives:

$$v = \frac{2r^2g(\rho_s - \rho_l)}{9\eta}$$

- $v$ is the terminal velocity, and $r$ is the radius of the ball.
- $\rho_s$ is the density of the solid ball, and $\rho_l$ is that of the liquid, in kg/m³.

## Experiment 3: the falling ball
<!-- bite: 8481c4ee-7216-45d7-8242-6759a9e4cc60 -->

**Method:** put two marks on a tall jar of glycerine or engine oil. The top mark must be well below the surface, so that the ball has already reached its steady speed. Measure the diameter of the ball with a micrometer, and halve it. Drop the ball down the middle, and time it between the marks.

**Precautions:** wet the ball with the liquid first, so that no air bubble sticks to it. Drop it in the centre of a wide jar, away from the walls. Record the temperature, because a warm liquid is thinner. Use small balls, so that the fall is slow and smooth.

## Worked example 4: the viscosity of glycerine
<!-- bite: f0f5b9fd-6f8f-4be3-94c0-ec255d1231f4 -->

**A steel ball of radius 1.0 mm falls 0.200 m through glycerine in 20.0 s. Steel has a density of 7800 and glycerine 1260 kg/m³. Take $g = 9.8$ m/s². Find $\eta$.**

$$\begin{aligned}
v &= \frac{\text{distance}}{\text{time}} &&\text{put the values in} \\
&= \frac{0.200}{20.0} &&\text{divide} \\
&= 0.0100 \text{ m/s}
\end{aligned}$$

$r = 1.0$ mm $= 0.001$ m, and $\rho_s - \rho_l = 7800 - 1260 = 6540$ kg/m³.

$$\begin{aligned}
v &= \frac{2r^2g(\rho_s - \rho_l)}{9\eta} &&\text{swap } v \text{ and } \eta \\
\eta &= \frac{2r^2g(\rho_s - \rho_l)}{9v} &&\text{put the values in} \\
&= \frac{2 \times 0.001^2 \times 9.8 \times 6540}{9 \times 0.0100} &&\text{multiply the top and the bottom} \\
&= \frac{0.128}{0.0900} &&\text{divide} \\
&= \mathbf{1.42 \text{ Pa s}}
\end{aligned}$$

Water is about 0.001 Pa s, so glycerine is more than a thousand times thicker. The picture above shows this fall.

## Worked example 5: four balls and a graph
<!-- bite: 4316910b-3a8c-479e-adab-b5d12a4252cf -->

**Steel balls of four sizes fall through the same glycerine. Use a graph to find $\eta$.**

| $r$ (mm) | 1.0 | 1.5 | 2.0 | 2.5 |
| :--- | :-: | :-: | :-: | :-: |
| $r^2$ (mm²) | 1.00 | 2.25 | 4.00 | 6.25 |
| $v$ (m/s) | 0.0100 | 0.0226 | 0.0400 | 0.0624 |

The law says $v = \dfrac{2g(\rho_s - \rho_l)}{9\eta} \times r^2$. So plot $v$ against $r^2$.

![Terminal speed against radius squared. The best line goes from the origin to (6 mm², 0.060 m/s).](images/lab-stokes-graph.svg)

A square millimetre is $0.001 \times 0.001 = 0.000001$ m², so 6 mm² is 0.000006 m².

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{0.060 - 0}{0.000006 - 0} &&\text{divide} \\
&= 10\,000
\end{aligned}$$

$$\begin{aligned}
\text{slope} &= \frac{2g(\rho_s - \rho_l)}{9\eta} &&\text{swap the slope and } \eta \\
\eta &= \frac{2g(\rho_s - \rho_l)}{9 \times \text{slope}} &&\text{put the values in} \\
&= \frac{2 \times 9.8 \times 6540}{9 \times 10\,000} &&\text{work it out} \\
&= \mathbf{1.42 \text{ Pa s}}
\end{aligned}$$

A straight line through the origin also proves something: the balls really had reached their steady speed. If the big ones were still speeding up, the last points would bend below the line.

## Check your understanding
<!-- bite: 81df5d44-9837-41ec-9d10-27c05208344e -->

1. <!-- q: mcq id="e73698fd" -->
   For a glass block, which graph is a straight line through the origin?

   - [ ] $i$ against $r$
   - [x] $\sin i$ against $\sin r$
   - [ ] $\sin i$ against $r$
   - [ ] $i$ against $\sin r$

   <details><summary>Answer</summary>

   Snell's law says that $\sin i = n\sin r$. The slope is $n$.

   </details>

2. <!-- q: gap id="d57fd027" answers="weight;upthrust|drag|viscous drag;drag|viscous drag|upthrust" -->
   At terminal velocity, the ___ of the ball is balanced by the ___ and the ___.

   <details><summary>Answer</summary>

   The weight is balanced by the upthrust and the viscous drag. With no force left over, the speed stays constant.

   </details>

3. <!-- q: open id="ce649d78" -->
   In the falling-ball experiment, why is the first timing mark placed well below the surface of the liquid?

   <details><summary>Answer</summary>

   The ball starts from rest and speeds up at first. The formula is true only at the terminal velocity, so timing must start after the ball has reached its steady speed.

   </details>

4. <!-- q: mcq id="2b407912" -->
   In the lens experiment, no sharp image appears on the screen, wherever you put it. What is the most likely reason?

   - [x] The object is closer to the lens than the focal length
   - [ ] The room is too dark
   - [ ] The screen is white
   - [ ] The object is too far away

   <details><summary>Answer</summary>

   When $u$ is smaller than $f$, the light spreads out after the lens and never meets, so no image can fall on a screen. Move the object back.

   </details>

## Check your understanding: worked problems
<!-- bite: 10a90740-628b-403b-8678-f1d2ec8b26b7 -->

1. <!-- q: exact id="93461c9a" answer="1.50617" sigfigs="2" -->
   A ray enters a block at 45° to the normal, and is bent to 28°. What is the refractive index?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   n &= \frac{\sin i}{\sin r} &&\text{put the angles in} \\
   &= \frac{\sin 45°}{\sin 28°} &&\text{find the sines} \\
   &= \frac{0.7071}{0.4695} &&\text{divide} \\
   &= \mathbf{1.51}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="e4b92d34" answer="8" accept="8 cm" -->
   An object is 24 cm from a converging lens, and its image is 12 cm behind the lens. What is the focal length in cm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac1f &= \frac1u + \frac1v &&\text{put the values in} \\
   &= \frac{1}{24} + \frac{1}{12} &&\text{use a common bottom} \\
   &= \frac{1}{24} + \frac{2}{24} &&\text{add} \\
   &= \frac{3}{24} &&\text{turn both sides upside down} \\
   f &= \mathbf{8 \text{ cm}}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="151c8f0c" -->
   One steel ball has twice the radius of another. In the same thick liquid, how does its terminal velocity compare?

   - [ ] The same
   - [ ] 2 times
   - [x] 4 times
   - [ ] 8 times

   <details><summary>Answer</summary>

   $v$ is proportional to $r^2$, and $2^2 = 4$.

   </details>

## Flashcards
<!-- bite: e7997d65-0244-4c29-81b4-582cd0e572d1 -->

1. <!-- card: id="06218a81" --> State Snell's law.

   <details><summary>Answer</summary>

   For two given materials, $\dfrac{\sin i}{\sin r} = n$, a constant. Both angles are measured from the normal.

   </details>

2. <!-- card: id="57f3cbc1" --> What does the graph of $\dfrac1v$ against $\dfrac1u$ give?

   <details><summary>Answer</summary>

   A line of slope $-1$ that cuts both axes at $\dfrac1f$.

   </details>

3. <!-- card: id="a0375646" --> What is terminal velocity?

   <details><summary>Answer</summary>

   The steady speed of a falling body when its weight is balanced by the upthrust and the drag.

   </details>

4. <!-- card: id="8ac7d8c5" --> Give three precautions in the falling-ball experiment.

   <details><summary>Answer</summary>

   Start timing well below the surface, drop the ball in the centre of a wide jar, and record the temperature. (Also: wet the ball first.)

   </details>

## Before moving on
<!-- bite: 3edb4af2-b080-46cb-a899-b85490b0f4ac -->

You are done when you can, with the lesson closed:

- [ ] Find $n$ and $f$ from straight-line graphs.
- [ ] Describe the falling-ball experiment, with its precautions.
- [ ] Say what the slope is in each graph.

You now have a whole lab in your head: errors, graphs, meters and the classic experiments. **Next:** test yourself on paper with a mock exam from [[old-unilag-systems-engineering/100l/phs-123-physics-practical|PHS 123]] or [[unilag-ccmas-systems-engineering/100l/phy-107-general-physics-practical-i|PHY 107]].

## Related
<!-- bite: 5d8f8766-76bc-4066-8078-38f7e83ab582 -->

- [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]]: how lenses make images
- [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]]: why light bends

## About this lesson
<!-- bite: da5ecc4d-9993-4431-ab61-c223ad04c77b -->

**Level:** Foundation. Part 4 of 4 on lab work. **Covers:** the refractive index with a glass block, the focal length of a converging lens, and viscosity by the falling ball. The readings are made up to behave like real ones. Every answer is checked, and every picture drawn, by `scripts/diagrams/lab_100.py`.
