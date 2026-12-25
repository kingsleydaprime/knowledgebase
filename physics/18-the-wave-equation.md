---
id: 6184bbb2-8368-4787-8d31-688115634ad4
---

# The Wave Equation

**One short equation tells which shapes can travel along a string, over a drum, or through a room.**

## Before you start
<!-- bite: 4cbc2bdd-abf6-4409-b8bc-292c2a2a4dd3 -->

- You know $y = A\sin(\omega t - kx)$ and $v = \dfrac{\omega}{k}$: [[physics/16-waves|Waves]].
- You know stationary waves on a string: [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].
- You can find a partial derivative: [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]].

**What you will be able to do after this lesson:**

1. Say what the wave equation means.
2. Test if a function is a wave, and find its speed.
3. Use the equation in two and three dimensions.
4. Find the notes of a drum.

## What the wave equation is
<!-- bite: 6b8179bc-981b-40da-9187-84d72f44c323 -->

> **The wave equation is $\dfrac{\partial^2y}{\partial x^2} = \dfrac{1}{v^2}\dfrac{\partial^2y}{\partial t^2}$. Every wave on a string obeys it, and $v$ is the speed of the wave.**

Yh, I know, those curly d's look like a snake farm. But each side is something that you can see:

- **Left:** $\dfrac{\partial^2y}{\partial x^2}$ says how **bent** the string is at a place. Take a photo, and look at the curve.
- **Right:** $\dfrac{\partial^2y}{\partial t^2}$ is the **acceleration** of that bit of string. Watch one point, and forget the rest.

So the equation only says: **the more bent, the more it accelerates.**

![A string: strongly bent at the top with a long arrow, and flat with no arrow.](images/weq-bend.svg)

## Why the curly d?
<!-- bite: 1c9951fd-86c3-4c88-a67f-8ec322ab70ba -->

The height $y$ depends on **two** things: the place $x$ and the time $t$.

> **A partial derivative is a derivative with one variable changing, while all the others are held still.**

- $\dfrac{\partial y}{\partial x}$: stop the clock, and walk along the string. It is the slope.
- $\dfrac{\partial y}{\partial t}$: stand still, and let the clock run. It is the speed of that bit, up or down.

![Left: a photo of the whole string. Right: one point against time.](images/weq-partial.svg)

## Where does it come from?
<!-- bite: c8f6d854-c239-459d-bc43-9cad5952b933 -->

Take a tiny piece of string of length $\Delta x$. The tension $T$ pulls both its ends. If the piece is straight, the two pulls cancel. If it is bent, one end pulls up or down more than the other. For small slopes, the pull up at an end is $T$ times the slope there.

$$\begin{aligned}
F &= ma &&\text{put in the two pulls, and the mass μΔx} \\
T(\text{slope}_2 - \text{slope}_1) &= \mu\,\Delta x\,\frac{\partial^2y}{\partial t^2} &&\text{divide both sides by TΔx} \\
\frac{\text{slope}_2 - \text{slope}_1}{\Delta x} &= \frac\mu T\,\frac{\partial^2y}{\partial t^2} &&\text{the left side is the change of slope with x} \\
\frac{\partial^2y}{\partial x^2} &= \frac\mu T\,\frac{\partial^2y}{\partial t^2}
\end{aligned}$$

Compare it with the wave equation: $\dfrac{1}{v^2} = \dfrac\mu T$, so $v = \sqrt{\dfrac T\mu}$. That is the formula from [[physics/16-waves|Waves]], and now you know why.

![A small bent piece of string with the two pulls T at its ends.](images/weq-derive.svg)

## Any shape that slides is a wave
<!-- bite: ab4568ef-1ab6-4c2f-8080-1a3535fdc06d -->

The equation doesn't ask for a sine. Take any shape $f$, and let it slide to the right with the speed $v$:

> **$y = f(x - vt)$ and $y = g(x + vt)$ both obey the wave equation, for any smooth shapes $f$ and $g$.**

Minus: it goes right. Plus: it goes left. Every solution is one of each, added.

![A bump at t = 0 and the same bump farther right later.](images/weq-slide.svg)

## How to test a function
<!-- bite: bc540c75-89b5-4ad8-a1eb-2f3521b0d3c5 -->

1. Differentiate it **twice** with $x$, and treat $t$ as a number.
2. Differentiate it **twice** with $t$, and treat $x$ as a number.
3. Divide: if $\dfrac{\text{second } t\text{-derivative}}{\text{second } x\text{-derivative}}$ is a constant, it is a wave, and the constant is $v^2$.

![Three steps: twice with x, twice with t, divide to get v².](images/weq-test.svg)

## Worked example 1: a sine
<!-- bite: cde227f8-9ccb-4c9f-9af3-e23dd31b43a7 -->

**Show that $y = 0.02\sin(3x - 12t)$ obeys the wave equation, and find its speed.** (Metres and seconds.)

With $x$, each step brings out a 3:

$\frac{\partial^2y}{\partial x^2} = ?$.

$$\begin{aligned}
\frac{\partial y}{\partial x} &= 0.02 \times 3\cos(3x - 12t) &&\text{differentiate again: another 3 comes out, and cos becomes −sin} \\
\frac{\partial^2y}{\partial x^2} &= -0.02 \times 3 \times 3\sin(3x - 12t) &&\text{multiply 3 by 3} \\
&= -9 \times 0.02\sin(3x - 12t) &&\text{write y for 0.02 sin(3x − 12t)} \\
&= -9y
\end{aligned}$$

With $t$, each step brings out a $-12$:

$\frac{\partial^2y}{\partial t^2} = ?$.

$$\begin{aligned}
\frac{\partial y}{\partial t} &= 0.02 \times (-12)\cos(3x - 12t) &&\text{differentiate again: another −12 comes out, and cos becomes −sin} \\
\frac{\partial^2y}{\partial t^2} &= -0.02 \times (-12) \times (-12)\sin(3x - 12t) &&\text{multiply −12 by −12} \\
&= -144 \times 0.02\sin(3x - 12t) &&\text{write y for 0.02 sin(3x − 12t)} \\
&= -144y
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = -144y$, $\frac{\partial^2y}{\partial x^2} = -9y$, $v = ?$.

$$\begin{aligned}
\frac{\partial^2y}{\partial t^2} &= v^2\,\frac{\partial^2y}{\partial x^2} &&\text{divide both sides by the second derivative with x} \\
v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the two results in} \\
&= \frac{-144y}{-9y} &&\text{divide; y cancels} \\
&= 16 &&\text{take the square root of both sides} \\
v &= \mathbf{4 \text{ m/s}}
\end{aligned}$$

The ratio is a constant, so it **is** a wave.

![The sine at t = 0 and 0.1 s later: it has moved 0.4 m.](images/weq-ex1.svg)

## Worked example 2: not a sine at all
<!-- bite: 9cbddd83-7308-4b6a-90aa-097599eb5006 -->

**Is $y = (x - 5t)^2$ a solution?**

$\frac{\partial^2y}{\partial x^2} = ?$.

$$\begin{aligned}
\frac{\partial y}{\partial x} &= 2(x - 5t) &&\text{differentiate again} \\
\frac{\partial^2y}{\partial x^2} &= 2
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = ?$.

$$\begin{aligned}
\frac{\partial y}{\partial t} &= 2(x - 5t)(-5) &&\text{multiply 2 by −5} \\
&= -10(x - 5t) &&\text{differentiate again: another −5 comes out} \\
\frac{\partial^2y}{\partial t^2} &= -10 \times (-5) &&\text{multiply} \\
&= 50
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = 50$, $\frac{\partial^2y}{\partial x^2} = 2$, $v = ?$.

$$\begin{aligned}
\frac{\partial^2y}{\partial t^2} &= v^2\,\frac{\partial^2y}{\partial x^2} &&\text{divide both sides by the second derivative with x} \\
v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the two results in} \\
&= \frac{50}{2} &&\text{divide} \\
&= 25 &&\text{take the square root of both sides} \\
v &= \mathbf{5}
\end{aligned}$$

Yes: it is a U-shape that slides to the right.

But $y = x^2 - 5t$ is **not** a wave. Its second derivatives are 2 and 0, and nothing slides.

![A U-shape at two times, moving right.](images/weq-ex2.svg)

## Worked example 3: a standing wave
<!-- bite: 07e0c329-6584-4e25-bb3c-9c694fe4adc0 -->

**Show that $y = 0.04\sin 2x\,\cos 10t$ obeys the wave equation, and find $v$.**

$\frac{\partial^2y}{\partial x^2} = ?$.

$$\begin{aligned}
y &= 0.04\sin 2x\,\cos 10t &&\text{differentiate twice with x: 2 comes out each time, and sin becomes −sin} \\
\frac{\partial^2y}{\partial x^2} &= -2^2 \times 0.04\sin 2x\,\cos 10t &&\text{square 2} \\
&= -4 \times 0.04\sin 2x\,\cos 10t &&\text{write y for the rest} \\
&= -4y
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = ?$.

$$\begin{aligned}
y &= 0.04\sin 2x\,\cos 10t &&\text{differentiate twice with t: 10 comes out each time, and cos becomes −cos} \\
\frac{\partial^2y}{\partial t^2} &= -10^2 \times 0.04\sin 2x\,\cos 10t &&\text{square 10} \\
&= -100 \times 0.04\sin 2x\,\cos 10t &&\text{write y for the rest} \\
&= -100y
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = -100y$, $\frac{\partial^2y}{\partial x^2} = -4y$, $v = ?$.

$$\begin{aligned}
\frac{\partial^2y}{\partial t^2} &= v^2\,\frac{\partial^2y}{\partial x^2} &&\text{divide both sides by the second derivative with x} \\
v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the two results in} \\
&= \frac{-100y}{-4y} &&\text{divide; y cancels} \\
&= 25 &&\text{take the square root of both sides} \\
v &= \mathbf{5 \text{ m/s}}
\end{aligned}$$

It doesn't travel, but it is made of two waves that do, at 5 m/s each way.

![The standing wave at several times between its highest and lowest shapes.](images/weq-ex3.svg)

## Two dimensions: a drum
<!-- bite: f8a8933d-8d55-409a-bb10-a70004256795 -->

The skin of a drum can bend along $x$ **and** along $y$. So both bends count. Call the height $z$:

$$\frac{\partial^2z}{\partial x^2} + \frac{\partial^2z}{\partial y^2} = \frac{1}{v^2}\frac{\partial^2z}{\partial t^2}$$

A straight wave over a surface is $z = A\sin(k_xx + k_yy - \omega t)$. Its two wave numbers join by Pythagoras: $k = \sqrt{k_x^2 + k_y^2}$, and $v = \dfrac\omega k$ as before.

![Straight wave crests that cross a surface at a slant, with k along x and y.](images/weq-2d.svg)

## Three dimensions: a room
<!-- bite: 57234ec8-1f42-46ba-b624-dcbecfe630c1 -->

Sound fills a room, so the pressure $p$ can change along three directions:

$$\frac{\partial^2p}{\partial x^2} + \frac{\partial^2p}{\partial y^2} + \frac{\partial^2p}{\partial z^2} = \frac{1}{v^2}\frac{\partial^2p}{\partial t^2}$$

People are lazy, so they write the left side as $\nabla^2p$ ("del squared $p$"). It means only: add the bends in all directions.

- $k = \sqrt{k_x^2 + k_y^2 + k_z^2}$.
- A small source makes **spherical waves**, balls that grow: $p = \dfrac Ar\sin(kr - \omega t)$. The $\dfrac1r$ makes the amplitude fall, and so the intensity falls as $\dfrac1{r^2}$.

![Flat waves in a box, and round waves from a point.](images/weq-3d.svg)

## Worked example 4: a wave on a pond
<!-- bite: 6cd3c1f5-8266-4755-be60-fbe9498a4caf -->

**A wave is $z = 0.01\sin(3x + 4y - 20t)$. Find its wave number, its speed and its wavelength.**

$k_x = 3$ rad/m, $k_y = 4$ rad/m, $k = ?$.

$$\begin{aligned}
k &= \sqrt{k_x^2 + k_y^2} &&\text{put the values in} \\
&= \sqrt{3^2 + 4^2} &&\text{square 3} \\
&= \sqrt{9 + 4^2} &&\text{square 4} \\
&= \sqrt{9 + 16} &&\text{add under the root} \\
&= \sqrt{25} &&\text{take the square root} \\
&= \mathbf{5 \text{ rad/m}}
\end{aligned}$$

$\omega = 20$ rad/s, $k = 5$ rad/m, $v = ?$.

$$\begin{aligned}
v &= \frac\omega k &&\text{put the values in} \\
&= \frac{20}{5} &&\text{divide} \\
&= \mathbf{4 \text{ m/s}}
\end{aligned}$$

$k = 5$ rad/m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac{2\pi}{k} &&\text{put k in} \\
&= \frac{2\pi}{5} &&\text{multiply on top} \\
&= \frac{6.283}{5} &&\text{divide} \\
&= \mathbf{1.26 \text{ m}}
\end{aligned}$$

![3 and 4 make a wave number of 5.](images/weq-ex4.svg)

## Worked example 5: a sound in a room
<!-- bite: 0adf9869-f4b6-46b2-9da3-cef79a703056 -->

**A sound in air is $p = 2\sin(2x + 3y + 6z - \omega t)$, in pascals. Sound travels at 340 m/s. Find its frequency.**

$k_x = 2$ rad/m, $k_y = 3$ rad/m, $k_z = 6$ rad/m, $k = ?$.

$$\begin{aligned}
k &= \sqrt{k_x^2 + k_y^2 + k_z^2} &&\text{put the values in} \\
&= \sqrt{2^{2} + 3^{2} + 6^{2}} &&\text{square 2} \\
&= \sqrt{4 + 3^{2} + 6^{2}} &&\text{square 3} \\
&= \sqrt{4 + 9 + 6^{2}} &&\text{square 6} \\
&= \sqrt{4 + 9 + 36} &&\text{add 9 under the root} \\
&= \sqrt{13 + 36} &&\text{add under the root} \\
&= \sqrt{49} &&\text{take the square root} \\
&= 7 \text{ rad/m}
\end{aligned}$$

$v = 340$ m/s, $k = 7$ rad/m, $\omega = ?$.

$$\begin{aligned}
\omega &= vk &&\text{put the values in} \\
&= 340 \times 7 &&\text{multiply} \\
&= 2380 \text{ rad/s}
\end{aligned}$$

$\omega = 2380$ rad/s, $f = ?$.

$$\begin{aligned}
f &= \frac{\omega}{2\pi} &&\text{put ω in} \\
&= \frac{2380}{2\pi} &&\text{multiply below} \\
&= \frac{2380}{6.283} &&\text{divide} \\
&= \mathbf{379 \text{ Hz}}
\end{aligned}$$

![A box with sides 2, 3 and 6 has the long diagonal 7.](images/weq-ex5.svg)

## The notes of a square drum
<!-- bite: 1e130531-3dd0-4fe4-ac32-9a2c70994644 -->

A drum skin is tied all round its edge. It must hold $m$ half waves along one side $a$, and $n$ half waves along the other side $b$. Then

$$f_{mn} = \frac v2\sqrt{\left(\frac ma\right)^2 + \left(\frac nb\right)^2}$$

For a string, only one of the two is there, and you get $\dfrac{mv}{2a}$ back.

The notes of a string are 1, 2, 3 … times the first one, and they fit together. The notes of a drum don't. That's why a guitar sings and a drum goes "gbim".

![Three modes of a rectangular drum skin, with plus and minus areas.](images/weq-drum.svg)

## Worked example 6: a small drum
<!-- bite: aeb04202-47e1-415f-aae6-efdf8e285500 -->

**A drum skin is 0.30 m by 0.40 m, and waves run on it at 24 m/s. Find $f_{11}$ and $f_{21}$.**

$v = 24$ m/s, $a = 0.30$ m, $b = 0.40$ m, $f_{11} = ?$.

$$\begin{aligned}
f_{11} &= \frac v2\sqrt{\left(\frac1a\right)^2 + \left(\frac1b\right)^2} &&\text{put the values in} \\
&= \frac{24}{2} \sqrt{\left(\frac{1}{0.30}\right)^{2} + \left(\frac{1}{0.40}\right)^{2}} &&\text{divide 24 by 2} \\
&= 12 \sqrt{\left(\frac{1}{0.30}\right)^{2} + \left(\frac{1}{0.40}\right)^{2}} &&\text{divide 1 by 0.30} \\
&= 12 \sqrt{3.333^{2} + \left(\frac{1}{0.40}\right)^{2}} &&\text{square 3.333} \\
&= 12 \sqrt{11.11 + \left(\frac{1}{0.40}\right)^{2}} &&\text{divide 1 by 0.40} \\
&= 12 \sqrt{11.11 + 2.5^{2}} &&\text{square 2.5} \\
&= 12 \sqrt{11.11 + 6.25} &&\text{add under the root} \\
&= 12 \sqrt{17.36} &&\text{take the square root} \\
&= 12 \times 4.167 &&\text{multiply} \\
&= \mathbf{50 \text{ Hz}}
\end{aligned}$$

$v = 24$ m/s, $a = 0.30$ m, $b = 0.40$ m, $f_{21} = ?$.

$$\begin{aligned}
f_{21} &= \frac v2\sqrt{\left(\frac2a\right)^2 + \left(\frac1b\right)^2} &&\text{put the values in} \\
&= \frac{24}{2} \sqrt{\left(\frac{2}{0.30}\right)^{2} + \left(\frac{1}{0.40}\right)^{2}} &&\text{divide 24 by 2} \\
&= 12 \sqrt{\left(\frac{2}{0.30}\right)^{2} + \left(\frac{1}{0.40}\right)^{2}} &&\text{divide 2 by 0.30} \\
&= 12 \sqrt{6.667^{2} + \left(\frac{1}{0.40}\right)^{2}} &&\text{square 6.667} \\
&= 12 \sqrt{44.45 + \left(\frac{1}{0.40}\right)^{2}} &&\text{divide 1 by 0.40} \\
&= 12 \sqrt{44.45 + 2.5^{2}} &&\text{square 2.5} \\
&= 12 \sqrt{44.45 + 6.25} &&\text{add under the root} \\
&= 12 \sqrt{50.7} &&\text{take the square root} \\
&= 12 \times 7.120 &&\text{multiply} \\
&= \mathbf{85.4 \text{ Hz}}
\end{aligned}$$

Divide: $\dfrac{85.4}{50} = 1.71$. It isn't a whole number, so the two notes don't fit together.

![The two modes, at 50 Hz and 85.4 Hz.](images/weq-ex6.svg)

## Common pitfalls
<!-- bite: bcb5bfdc-7022-4fe7-b776-f9adda9fc5de -->

- **Forgetting the second minus.** $\sin$ twice gives $-\sin$ again.
- **Dividing the wrong way round.** $v^2$ is the $t$ one over the $x$ one.
- **Treating $t$ as a variable in $\dfrac{\partial y}{\partial x}$.** It is held still, like a number.
- **Adding $k_x$ and $k_y$.** Use Pythagoras: 3 and 4 make 5, not 7.
- **"Only sines are waves."** Any smooth shape in $x - vt$ will do.

## Check your understanding
<!-- bite: ff941ea3-374b-4172-88bf-84c94ccaa97f -->

1. <!-- q: mcq id="d081503b" -->
   What does $\dfrac{\partial^2y}{\partial t^2}$ mean for a string?

   - [ ] its slope
   - [ ] its speed along the string
   - [x] the acceleration of one bit of it
   - [ ] its tension

   <details><summary>Answer</summary>

   It is the second time derivative at one place: how the up-and-down speed of that bit changes.

   </details>

2. <!-- q: mcq id="1cbee3d6" -->
   Which one is a wave that travels to the left at 3 m/s?

   - [ ] $f(x - 3t)$
   - [x] $f(x + 3t)$
   - [ ] $f(3x - t)$
   - [ ] $f(x) + 3t$

   <details><summary>Answer</summary>

   A plus means left, and the 3 stands with $t$ when $x$ has a 1.

   </details>

3. <!-- q: open id="c971bd38" -->
   Say the wave equation of a string in words, with no symbols.

   <details><summary>Answer</summary>

   The acceleration of each bit of the string goes with how strongly the string is bent there: the more bent, the faster it is pulled back.

   </details>

4. <!-- q: mcq id="951c9893" -->
   How many second derivatives with respect to place are in the wave equation for sound in a room?

   - [ ] 1
   - [ ] 2
   - [x] 3
   - [ ] 4

   <details><summary>Answer</summary>

   One for each direction: $x$, $y$ and $z$.

   </details>

## Check your understanding: worked problems
<!-- bite: 275d90fb-e4ae-4a06-8100-b394932c0143 -->

1. <!-- q: exact id="dc4a9dcf" answer="8" -->
   A wave is $y = 0.1\sin(5x - 40t)$, in metres and seconds. Find its speed in m/s.

   <details><summary>Answer</summary>

   The second derivatives are $-25y$ and $-1600y$.

   $\frac{\partial^2y}{\partial t^2} = -1600y$, $\frac{\partial^2y}{\partial x^2} = -25y$, $v = ?$.

   $$\begin{aligned}
   \frac{\partial^2y}{\partial t^2} &= v^2\,\frac{\partial^2y}{\partial x^2} &&\text{divide both sides by the second derivative with x} \\
   v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the two results in} \\
   &= \frac{-1600y}{-25y} &&\text{divide; y cancels} \\
   &= 64 &&\text{take the square root of both sides} \\
   v &= \mathbf{8 \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="f9f06c7d" -->
   Is $y = (x + 2t)^3$ a solution of the wave equation? If yes, give its speed and direction.

   <details><summary>Answer</summary>

   $y = (x + 2t)^3$, $\frac{\partial^2y}{\partial x^2} = ?$, $\frac{\partial^2y}{\partial t^2} = ?$.

   $$\begin{aligned}
   \frac{\partial y}{\partial x} &= 3(x + 2t)^2 &&\text{differentiate again} \\
   \frac{\partial^2y}{\partial x^2} &= 6(x + 2t) &&\text{now with t: a 2 comes out} \\
   \frac{\partial y}{\partial t} &= 3(x + 2t)^2 \times 2 &&\text{multiply 3 by 2} \\
   &= 6(x + 2t)^2 &&\text{differentiate again: another 2 comes out} \\
   \frac{\partial^2y}{\partial t^2} &= 12(x + 2t) \times 2 &&\text{multiply 12 by 2} \\
   &= 24(x + 2t)
   \end{aligned}$$

   $\frac{\partial^2y}{\partial t^2} = 24(x + 2t)$, $\frac{\partial^2y}{\partial x^2} = 6(x + 2t)$, $v = ?$.

   $$\begin{aligned}
   \frac{\partial^2y}{\partial t^2} &= v^2\,\frac{\partial^2y}{\partial x^2} &&\text{divide both sides by the second derivative with x} \\
   v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the two results in} \\
   &= \frac{24(x + 2t)}{6(x + 2t)} &&\text{divide; the brackets cancel} \\
   &= 4 &&\text{take the square root of both sides} \\
   v &= \mathbf{2}
   \end{aligned}$$

   **Yes**, it is a wave with a speed of 2, and it goes to the **left**, because of the plus.

   </details>

3. <!-- q: exact id="3f43e5da" answer="2" -->
   A wave on water is $z = 0.02\sin(6x + 8y - 20t)$, in metres and seconds. Find its speed in m/s.

   <details><summary>Answer</summary>

   $k_x = 6$ rad/m, $k_y = 8$ rad/m, $k = ?$.

   $$\begin{aligned}
   k &= \sqrt{k_x^2 + k_y^2} &&\text{put the values in} \\
   &= \sqrt{6^{2} + 8^{2}} &&\text{square 6} \\
   &= \sqrt{36 + 8^{2}} &&\text{square 8} \\
   &= \sqrt{36 + 64} &&\text{add under the root} \\
   &= \sqrt{100} &&\text{take the square root} \\
   &= 10 \text{ rad/m}
   \end{aligned}$$

   $\omega = 20$ rad/s, $k = 10$ rad/m, $v = ?$.

   $$\begin{aligned}
   v &= \frac\omega k &&\text{put the values in} \\
   &= \frac{20}{10} &&\text{divide} \\
   &= \mathbf{2 \text{ m/s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="7e39a6ae" answer="100" -->
   A square skin has sides of 0.50 m, and waves run on it at 70.71 m/s. Find $f_{11}$ in Hz, to the nearest whole number.

   <details><summary>Answer</summary>

   $v = 70.71$ m/s, $a = 0.50$ m, $b = 0.50$ m, $f_{11} = ?$.

   $$\begin{aligned}
   f_{11} &= \frac v2\sqrt{\left(\frac1a\right)^2 + \left(\frac1b\right)^2} &&\text{put the values in} \\
   &= \frac{70.71}{2} \sqrt{\left(\frac{1}{0.50}\right)^{2} + \left(\frac{1}{0.50}\right)^{2}} &&\text{divide 70.71 by 2} \\
   &= 35.355 \sqrt{\left(\frac{1}{0.50}\right)^{2} + \left(\frac{1}{0.50}\right)^{2}} &&\text{divide 1 by 0.50} \\
   &= 35.355 \sqrt{2^{2} + \left(\frac{1}{0.50}\right)^{2}} &&\text{square 2} \\
   &= 35.355 \sqrt{4 + \left(\frac{1}{0.50}\right)^{2}} &&\text{divide 1 by 0.50} \\
   &= 35.355 \sqrt{4 + 2^{2}} &&\text{square 2} \\
   &= 35.355 \sqrt{4 + 4} &&\text{add under the root} \\
   &= 35.355 \sqrt{8} &&\text{take the square root} \\
   &= 35.355 \times 2.828 &&\text{multiply} \\
   &= \mathbf{100 \text{ Hz}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 78b670d3-423b-47b5-822f-835fe6636758 -->

1. <!-- card: id="d1555961" --> State the wave equation in one dimension.

   <details><summary>Answer</summary>

   $\frac{\partial^2y}{\partial x^2} = \frac{1}{v^2}\frac{\partial^2y}{\partial t^2}$.

   </details>

2. <!-- card: id="08b6dd4c" --> What does the left side of the wave equation measure?

   <details><summary>Answer</summary>

   How strongly the string is bent at that place.

   </details>

3. <!-- card: id="dfd1fb4d" --> What does the right side measure?

   <details><summary>Answer</summary>

   The acceleration of that bit of string (divided by $v^2$).

   </details>

4. <!-- card: id="4e9f83a8" --> Which functions solve the wave equation?

   <details><summary>Answer</summary>

   $f(x - vt)$ and $g(x + vt)$, for any smooth shape.

   </details>

5. <!-- card: id="fadfe058" --> What is $\nabla^2p$?

   <details><summary>Answer</summary>

   The sum of the second derivatives of $p$ in all directions.

   </details>

6. <!-- card: id="b88aece0" --> How do wave numbers join in three dimensions?

   <details><summary>Answer</summary>

   $k = \sqrt{k_x^2 + k_y^2 + k_z^2}$.

   </details>

7. <!-- card: id="5f62e451" --> How does the amplitude of a spherical wave fall?

   <details><summary>Answer</summary>

   As $\frac1r$, so the intensity falls as $\frac1{r^2}$.

   </details>

## Before moving on
<!-- bite: 147854a3-07be-47e8-ad02-abe860242b0b -->

You are done when you can, with the lesson closed:

- [ ] Say what each side of the wave equation means.
- [ ] Test a function in three steps.
- [ ] Write the equation in one, two and three dimensions.

In this equation every wave has the same $v$, whatever its length. Real life isn't always so kind. On the sea, long waves outrun short ones, and then a group of waves has a speed of its own. **Next:** [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]].

## Related
<!-- bite: 14e64215-2cf2-4f4e-8aed-fac52136e276 -->

- [[mathematics/06-calculus/06-pde/02-separation-of-variables|Separation of Variables]]: how to solve the wave equation from nothing
- [[mathematics/06-calculus/06-pde/04-maxwells-equations|Maxwell's Equations]]: the wave equation of light

## About this lesson
<!-- bite: c682ad6a-cdda-472b-ab8d-746c526100c2 -->

**Level:** Foundation. **Covers:** the wave equation in one, two and three dimensions, its derivation for a string, travelling and standing solutions, plane and spherical waves, and the modes of a rectangular skin. Every answer is checked, and every picture drawn, by `scripts/diagrams/waves_104.py`.
