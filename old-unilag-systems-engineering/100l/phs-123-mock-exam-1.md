---
id: 69a93e55-e57f-4a0c-9280-73bc5a5eba77
kind: exam
minutes: 120
choose: 4
---

# PHS 123 Mock Exam 1

This mock covers all of PHS 123: the treatment of errors, graphs with their slope and intercept, reading meters and the oscilloscope, and the classic experiments in mechanics, resonance, heat, light and viscosity. Sit it closed book, on paper, in one go. You need a calculator, a ruler and graph paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The density of a cylinder
<!-- q: open id="a58a922d" marks="8" -->

A metal cylinder has mass $m = 176 \pm 1$ g, diameter $d = 2.00 \pm 0.02$ cm and height $h = 8.00 \pm 0.04$ cm. Its density is $\rho = \dfrac{4m}{\pi d^2h}$. (i) Find the density with its maximum error. (ii) Which measurement should be improved first, and why? (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\rho &= \frac{4m}{\pi d^2h} &&\text{put the values in} \\
&= \frac{4 \times 176}{\pi \times 2.00^2 \times 8.00} &&\text{work it out} \\
&= 7.00 \text{ g/cm}^3
\end{aligned}$$

This earns (2 marks). The percentage errors are:

- mass: $\frac{1}{176} = 0.57\%$ (1 mark)
- diameter: $\frac{0.02}{2.00} = 1\%$, and height: $\frac{0.04}{8.00} = 0.5\%$ (1 mark)

$$\begin{aligned}
\frac{\Delta\rho}{\rho} &= \frac{\Delta m}{m} + 2\frac{\Delta d}{d} + \frac{\Delta h}{h} &&\text{put the percentages in} \\
&= 0.57\% + 2(1\%) + 0.5\% &&\text{add} \\
&= 3.07\%
\end{aligned}$$

This earns (1 mark), with the 2 because $d$ is squared.

$$\begin{aligned}
\Delta\rho &= 3.07\% \times \rho &&\text{put } \rho \text{ in} \\
&= 0.0307 \times 7.00 &&\text{multiply} \\
&= 0.2 \text{ g/cm}^3
\end{aligned}$$

So the density is $\mathbf{7.0 \pm 0.2 \text{ g/cm}^3}$ (1 mark).

**(ii)** The **diameter** (1 mark). It gives 2% of the 3.07%, because its error is counted twice. Use a micrometer (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

</details>

### (b) Six timings
<!-- q: open id="07799b32" marks="7" -->

Six timings of the same event are 12.3, 12.6, 12.4, 12.5, 12.2 and 12.4 s. Find the mean, the standard deviation and the standard error of the mean, and write the final result. (7 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\bar t &= \frac{\text{sum of the readings}}{\text{number of readings}} &&\text{put the readings in} \\
&= \frac{74.4}{6} &&\text{divide} \\
&= \mathbf{12.4 \text{ s}}
\end{aligned}$$

This earns (1 mark). The deviations are $-0.1$, $0.2$, $0$, $0.1$, $-0.2$ and $0$. Their squares are 0.01, 0.04, 0, 0.01, 0.04 and 0, which add up to 0.10 (2 marks).

$$\begin{aligned}
s &= \sqrt{\frac{\sum(t - \bar t)^2}{n - 1}} &&\text{put the values in} \\
&= \sqrt{\frac{0.10}{5}} &&\text{work it out} \\
&= \mathbf{0.14 \text{ s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
s_m &= \frac{s}{\sqrt n} &&\text{put the values in} \\
&= \frac{0.141}{\sqrt6} &&\text{work it out} \\
&= 0.06 \text{ s}
\end{aligned}$$

This earns (1 mark). So $t = \mathbf{12.40 \pm 0.06 \text{ s}}$ (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]].

</details>

## Question 2

### (a) Squeezing air
<!-- q: open id="3dcbba60" marks="9" -->

The pressure $P$ of a fixed amount of air is measured at different volumes $V$. The law is thought to be $PV = k$, where $k$ is a constant.

| $V$ (cm³) | 10 | 12.5 | 16 | 20 | 25 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $P$ (kPa) | 200 | 160 | 126 | 99 | 80 |

(i) What should you plot to get a straight line? (ii) Complete a table and draw the graph. (iii) Find $k$. (iv) Use it to predict $P$ when $V = 40$ cm³, and say why this is risky. (9 marks)

<details><summary>Solution</summary>

**(i)** $P = k \times \dfrac1V$, so plot $P$ against $\dfrac1V$. The slope is $k$ (1 mark).

**(ii)** The table (2 marks):

| $\frac1V$ (per cm³) | 0.100 | 0.080 | 0.0625 | 0.050 | 0.040 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $P$ (kPa) | 200 | 160 | 126 | 99 | 80 |

![Pressure against 1/V. The best line goes from the origin to (0.100, 200).](../../physics/images/phs123-m1-boyle.svg)

**What to check in your drawing** (3 marks): both axes have a name and a unit; the scales are easy and fill the paper; the points are small crosses with one straight line through them and the origin.

**(iii)**

$$\begin{aligned}
k &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{200 - 0}{0.100 - 0} &&\text{divide} \\
&= \mathbf{2000 \text{ kPa cm}^3}
\end{aligned}$$

This earns (2 marks).

**(iv)** $P = \dfrac{2000}{40} = \mathbf{50 \text{ kPa}}$. It is an extrapolation: no reading was taken beyond 25 cm³, so nobody knows that the line continues (1 mark).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) The error in a slope
<!-- q: open id="697e70c2" marks="6" -->

For a pendulum, the best slope of $T^2$ against $l$ is 4.02 s²/m. The steepest line that fits the error bars has slope 4.10, and the shallowest has 3.94. The slope is $\dfrac{4\pi^2}{g}$. Find $g$ with its error. (6 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
g &= \frac{4\pi^2}{m} &&\text{put } m \text{ in} \\
&= \frac{4\pi^2}{4.02} &&\text{work it out} \\
&= 9.82 \text{ m/s}^2
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\Delta m &= \frac{m_{\text{steepest}} - m_{\text{shallowest}}}{2} &&\text{put the slopes in} \\
&= \frac{4.10 - 3.94}{2} &&\text{work it out} \\
&= 0.08 \text{ s}^2/\text{m}
\end{aligned}$$

This earns (1 mark). As a percentage, $\frac{0.08}{4.02} = 2\%$ (1 mark). $g$ is a number divided by $m$, so it has the same percentage error (1 mark). $2\%$ of $9.82$ is $0.2$, so $g = \mathbf{9.8 \pm 0.2 \text{ m/s}^2}$ (1 mark).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

</details>

## Question 3

### (a) Measuring a resistance
<!-- q: open id="9450889c" marks="8" -->

(i) Draw the circuit you would use to measure the resistance of a wire with an ammeter and a voltmeter. (ii) Find the resistance from these readings, using a graph. (iii) State two precautions, with reasons. (8 marks)

| $I$ (A) | 0.05 | 0.10 | 0.15 | 0.20 | 0.25 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $V$ (V) | 1.1 | 1.9 | 3.0 | 4.1 | 4.9 |

<details><summary>Solution</summary>

**(i)**

![The battery, a variable resistor, the ammeter and the wire R are in one loop. The voltmeter is across R.](../../physics/images/mock-circuit.svg)

**What to check in your drawing** (2 marks): the ammeter is in series; the voltmeter is in parallel with $R$ only; there is a variable resistor to change the current.

**(ii)** Plot $V$ against $I$ (2 marks).

![Voltage against current. The best line goes from the origin to (0.25 A, 5.0 V).](../../physics/images/phs123-m1-ohm.svg)

$$\begin{aligned}
R &= \frac{V_2 - V_1}{I_2 - I_1} &&\text{put two points on the line in} \\
&= \frac{5.0 - 0}{0.25 - 0} &&\text{divide} \\
&= \mathbf{20\ \Omega}
\end{aligned}$$

This earns (2 marks).

**(iii)** Any two (2 marks): open the switch between readings, because a hot wire has a bigger resistance; look at each pointer from straight above, to avoid parallax; check the zero of both meters, because a zero error shifts every reading; tighten the connections, because a loose one adds resistance.

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Reading a screen
<!-- q: open id="1af8d1fe" marks="7" -->

The picture shows an oscilloscope set to 0.2 V/div and 0.4 ms/div. Find the peak voltage, the period, the frequency and the RMS voltage. (7 marks)

![A sine wave on a screen. Its peak is 3.5 divisions above the middle, and one cycle is 5 divisions long.](../../physics/images/phs123-m1-scope.svg)

<details><summary>Solution</summary>

The top is 3.5 divisions above the middle, and one cycle takes 5 divisions (1 mark).

$$\begin{aligned}
V_0 &= \text{divisions up} \times \text{volts per division} &&\text{put the values in} \\
&= 3.5 \times 0.2 &&\text{multiply} \\
&= \mathbf{0.7 \text{ V}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
T &= \text{divisions along} \times \text{time per division} &&\text{put the values in} \\
&= 5 \times 0.4 &&\text{multiply} \\
&= \mathbf{2 \text{ ms}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
f &= \frac1T &&\text{put } T \text{ in seconds in} \\
&= \frac{1}{0.002} &&\text{divide} \\
&= \mathbf{500 \text{ Hz}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
V_{\text{rms}} &= \frac{V_0}{\sqrt2} &&\text{put } V_0 \text{ in} \\
&= \frac{0.7}{\sqrt2} &&\text{work it out} \\
&= \mathbf{0.49 \text{ V}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

## Question 4

### (a) The simple pendulum
<!-- q: open id="1e4fed39" marks="9" -->

A student times 20 swings of a pendulum for five lengths.

| $l$ (m) | 0.25 | 0.36 | 0.49 | 0.64 | 0.81 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Time for 20 swings (s) | 20.1 | 24.1 | 28.1 | 32.1 | 36.1 |

(i) Tabulate $T^2$. (ii) Plot $T^2$ against $l$, and find the slope. (iii) Find $g$ from $T = 2\pi\sqrt{\dfrac lg}$. (iv) Why are 20 swings timed, and not one? (9 marks)

<details><summary>Solution</summary>

**(i)** Divide each time by 20, and square it (2 marks):

| $T$ (s) | 1.005 | 1.205 | 1.405 | 1.605 | 1.805 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $T^2$ (s²) | 1.01 | 1.45 | 1.97 | 2.58 | 3.26 |

**(ii)** The graph earns (2 marks).

![T squared against length. The best line goes from the origin to (0.81 m, 3.26 s²).](../../physics/images/phs123-m1-pend.svg)

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{3.26 - 0}{0.81 - 0} &&\text{divide} \\
&= 4.02 \text{ s}^2/\text{m}
\end{aligned}$$

This earns (2 marks).

**(iii)** Squaring the formula gives $T^2 = \dfrac{4\pi^2}{g}\,l$, so:

$$\begin{aligned}
m &= \frac{4\pi^2}{g} &&\text{multiply both sides by } g \text{, then divide by } m \\
g &= \frac{4\pi^2}{m} &&\text{put } m \text{ in} \\
&= \frac{4\pi^2}{4.02} &&\text{work it out} \\
&= \mathbf{9.82 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**(iv)** The thumb is wrong by about 0.2 s, however long the timing is. Shared over 20 swings, the error in one period is 20 times smaller (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Weighing with a ruler
<!-- q: open id="85bac71f" marks="6" -->

A uniform rule balances by itself at the 49 cm mark. With the pivot still there, an unknown mass at the 10 cm mark is balanced by 150 g at the 75 cm mark. State the principle of moments, and find the mass. Why is the pivot kept at 49 cm? (6 marks)

<details><summary>Solution</summary>

**Principle of moments:** for a body in balance, the sum of the clockwise moments about any point equals the sum of the anticlockwise moments about that point (2 marks).

The distances are $49 - 10 = 39$ cm and $75 - 49 = 26$ cm (1 mark).

$$\begin{aligned}
\text{Anticlockwise moment} &= \text{clockwise moment} &&\text{put the values in} \\
X \times 39 &= 150 \times 26 &&\text{multiply} \\
39X &= 3900 &&\text{divide both sides by 39} \\
X &= \mathbf{100 \text{ g}}
\end{aligned}$$

This earns (2 marks). The rule's own weight acts at 49 cm. With the pivot there, that weight has no moment, so it can be left out (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

## Question 5

### (a) The speed of sound
<!-- q: open id="6e307f55" marks="8" -->

A 384 Hz tuning fork is held over a tube of water. The air column resonates first at 21.5 cm and next at 66.5 cm. (i) Find the wavelength and the speed of sound. (ii) Find the end correction. (iii) Give two precautions. (8 marks)

<details><summary>Solution</summary>

**(i)** The two lengths differ by half a wavelength (1 mark).

$$\begin{aligned}
\lambda &= 2(l_2 - l_1) &&\text{put the lengths in, in metres} \\
&= 2(0.665 - 0.215) &&\text{subtract} \\
&= 2 \times 0.450 &&\text{multiply} \\
&= \mathbf{0.90 \text{ m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 384 \times 0.90 &&\text{multiply} \\
&= \mathbf{346 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**(ii)**

$$\begin{aligned}
c &= \frac\lambda4 - l_1 &&\text{put the values in, in cm} \\
&= \frac{90}{4} - 21.5 &&\text{divide, then subtract} \\
&= \mathbf{1.0 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

**(iii)** Any two (2 marks): strike the fork on a rubber pad, so that it gives a clean note; don't let the fork touch the tube; move the water past the loudest point and back, to find it exactly; note the temperature, because the speed of sound depends on it.

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

### (b) The method of mixtures
<!-- q: open id="06f9c9f6" marks="7" -->

A 0.300 kg metal block at 100 °C is put into 0.200 kg of water at 24 °C, in a copper calorimeter of mass 0.120 kg. The highest temperature reached is 34 °C. Find the specific heat capacity of the metal. (Water: 4200, copper: 400 J/kg °C.) Say how heat lost to the room would affect your answer. (7 marks)

<details><summary>Solution</summary>

The block cools by $100 - 34 = 66$ °C. The water and the cup warm by $34 - 24 = 10$ °C (1 mark).

$$\begin{aligned}
\text{Heat lost} &= \text{heat gained} &&\text{put the values in} \\
0.300 \times c \times 66 &= 0.200 \times 4200 \times 10 + 0.120 \times 400 \times 10 &&\text{multiply} \\
19.8c &= 8400 + 480 &&\text{add} \\
19.8c &= 8880 &&\text{divide both sides by 19.8} \\
c &= \mathbf{448 \text{ J/kg °C}}
\end{aligned}$$

The equation earns (2 marks), the cup earns (1 mark), and the answer earns (1 mark).

If heat escapes, the final temperature is too low. Then the water seems to gain less heat, and $c$ comes out **too small** (2 marks).

**Revise:** [[physics/26-lab-work-3-heat|Lab Work 3]].

</details>

## Question 6

### (a) A converging lens
<!-- q: open id="c712e89a" marks="7" -->

An object 20 cm from a converging lens gives a sharp image on a screen 30 cm from the lens. (i) Find the focal length and the magnification. (ii) The object is moved to 36 cm from the lens. Where must the screen be now? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\frac1f &= \frac1u + \frac1v &&\text{put the values in} \\
&= \frac{1}{20} + \frac{1}{30} &&\text{use a common bottom} \\
&= \frac{3}{60} + \frac{2}{60} &&\text{add} \\
&= \frac{5}{60} &&\text{turn both sides upside down} \\
f &= \mathbf{12 \text{ cm}}
\end{aligned}$$

This earns (3 marks). $M = \dfrac vu = \dfrac{30}{20} = \mathbf{1.5}$ (1 mark).

**(ii)**

$$\begin{aligned}
\frac1f &= \frac1u + \frac1v &&\text{subtract } \frac1u \text{ from both sides} \\
\frac1v &= \frac1f - \frac1u &&\text{put the values in} \\
&= \frac{1}{12} - \frac{1}{36} &&\text{use a common bottom} \\
&= \frac{3}{36} - \frac{1}{36} &&\text{subtract} \\
&= \frac{2}{36} &&\text{turn both sides upside down} \\
v &= \mathbf{18 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]].

</details>

### (b) A ball in oil
<!-- q: open id="2913694e" marks="8" -->

A steel ball of radius 1.5 mm falls at a steady speed through oil, and covers 0.300 m in 8.0 s. (i) Find the viscosity of the oil from $\eta = \dfrac{2r^2g(\rho_s - \rho_l)}{9v}$. Take $\rho_s = 7800$ kg/m³, $\rho_l = 900$ kg/m³ and $g = 9.8$ m/s². (ii) Give three precautions, with reasons. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
v &= \frac{\text{distance}}{\text{time}} &&\text{put the values in} \\
&= \frac{0.300}{8.0} &&\text{divide} \\
&= 0.0375 \text{ m/s}
\end{aligned}$$

This earns (1 mark). $r = 0.0015$ m and $\rho_s - \rho_l = 6900$ kg/m³ (1 mark).

$$\begin{aligned}
\eta &= \frac{2r^2g(\rho_s - \rho_l)}{9v} &&\text{put the values in} \\
&= \frac{2 \times 0.0015^2 \times 9.8 \times 6900}{9 \times 0.0375} &&\text{multiply the top and the bottom} \\
&= \frac{0.304}{0.3375} &&\text{divide} \\
&= \mathbf{0.90 \text{ Pa s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Three of these (3 marks): put the first mark well below the surface, so that the ball has reached its terminal velocity; drop it down the middle of a wide jar, because the walls slow it; wet it with oil first, so that no air bubble lifts it; record the temperature, because warm oil is thinner.

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]].

</details>

## About this mock exam

We hold no past paper for PHS 123, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The real course is examined mostly in the lab; this paper tests the same skills with readings that are given to you. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_practical_mocks.py`.
