---
id: 0f37530f-c871-409f-9435-32b2dd47c306
kind: exam
minutes: 120
choose: 4
---

# PHY 107 Mock Exam 3

This mock covers all of PHY 107 a third time: a dropped ball, the probable error, the power of a heater, a slope with its error, two cells, a transformer on a screen, a mystery mass, friction, a radio circuit, soup, a glass block and a ball in glycerine. Sit it closed book, on paper, in one go. You need a calculator, a ruler and graph paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A dropped ball
<!-- q: open id="849b1aeb" marks="8" -->

A ball falls $s = 2.00 \pm 0.01$ m from rest in $t = 0.64 \pm 0.01$ s. (i) Find $g$ from $g = \dfrac{2s}{t^2}$, with its maximum error. (ii) Which measurement limits the result? Suggest an improvement. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
g &= \frac{2s}{t^2} &&\text{put the values in} \\
&= \frac{2 \times 2.00}{0.64^2} &&\text{work it out} \\
&= 9.77 \text{ m/s}^2
\end{aligned}$$

This earns (2 marks). The percentage errors are $\dfrac{0.01}{2.00} = 0.5\%$ in $s$, and $\dfrac{0.01}{0.64} = 1.6\%$ in $t$ (2 marks).

$$\begin{aligned}
\frac{\Delta g}{g} &= \frac{\Delta s}{s} + 2\frac{\Delta t}{t} &&\text{put the percentages in} \\
&= 0.5\% + 2(1.6\%) &&\text{multiply, and add} \\
&= 3.7\%
\end{aligned}$$

This earns (1 mark). $3.7\%$ of 9.77 is 0.4, so $g = \mathbf{9.8 \pm 0.4 \text{ m/s}^2}$ (1 mark).

**(ii)** The **time**: it brings 3.2% of the 3.7% (1 mark). Drop the ball from higher, so that the same 0.01 s is a smaller part of the time, or use an electronic timer (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

</details>

### (b) The probable error
<!-- q: open id="cdd7836d" marks="7" -->

Six readings of a voltage are 4.8, 5.0, 5.2, 5.0, 4.9 and 5.1 V. Find the mean, the standard deviation, the result with its standard error, and the probable error of one reading. What does the probable error mean? (7 marks)

<details><summary>Solution</summary>

The mean is $\dfrac{30.0}{6} = 5.00$ V (1 mark). The deviations are $-0.2$, $0$, $0.2$, $0$, $-0.1$ and $0.1$, and their squares add up to 0.10 (1 mark).

$$\begin{aligned}
s &= \sqrt{\frac{\sum(V - \bar V)^2}{n - 1}} &&\text{put the values in} \\
&= \sqrt{\frac{0.10}{5}} &&\text{work it out} \\
&= 0.141 \text{ V}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
s_m &= \frac{s}{\sqrt n} &&\text{put the values in} \\
&= \frac{0.141}{\sqrt6} &&\text{work it out} \\
&= 0.06 \text{ V}
\end{aligned}$$

So $V = \mathbf{5.00 \pm 0.06 \text{ V}}$ (2 marks).

$$\begin{aligned}
\text{Probable error} &= 0.6745 \times s &&\text{put } s \text{ in} \\
&= 0.6745 \times 0.141 &&\text{multiply} \\
&= \mathbf{0.095 \text{ V}}
\end{aligned}$$

This earns (1 mark). Half of all readings are expected to lie within 0.095 V of the mean (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]].

</details>

## Question 2

### (a) Power and voltage
<!-- q: open id="63de0136" marks="9" -->

The power $P$ of a heater is measured at four voltages. The law is $P = kV^n$.

| $V$ (V) | 2 | 4 | 6 | 8 |
| :--- | :-: | :-: | :-: | :-: |
| $P$ (W) | 0.8 | 3.2 | 7.2 | 12.8 |

Use a graph of logarithms to find $n$ and $k$. The theory says $P = \dfrac{V^2}{R}$. Does $n$ agree, and what is $R$? (9 marks)

<details><summary>Solution</summary>

$\log P = n\log V + \log k$, so plot $\log P$ against $\log V$: the slope is $n$, and the intercept is $\log k$ (1 mark).

| $\log V$ | 0.301 | 0.602 | 0.778 | 0.903 |
| :--- | :-: | :-: | :-: | :-: |
| $\log P$ | $-0.097$ | 0.505 | 0.857 | 1.107 |

The table earns (2 marks), and the graph earns (2 marks).

![log P against log V: a straight line that cuts the axis at −0.699 and passes through (0.903, 1.107).](../../physics/images/phy107-m3-log.svg)

$$\begin{aligned}
n &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{1.107 - (-0.097)}{0.903 - 0.301} &&\text{subtract} \\
&= \frac{1.204}{0.602} &&\text{divide} \\
&= \mathbf{2}
\end{aligned}$$

This earns (2 marks). The intercept is $\log k = -0.699$, so $k = 10^{-0.699} = \mathbf{0.2}$ (1 mark).

$n = 2$ agrees with the theory. $k = \dfrac1R$, so $R = \dfrac{1}{0.2} = 5\ \Omega$ (1 mark).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Is it a 50 ohm resistor?
<!-- q: open id="09044aad" marks="6" -->

The best slope of a graph of $V$ against $I$ is 47 Ω. The steepest and the shallowest lines that fit the error bars have slopes 49.5 Ω and 45.5 Ω. (i) Write $R$ with its error and its percentage error. (ii) The label says 50 Ω. Does your result agree? (6 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\Delta m &= \frac{m_{\text{steepest}} - m_{\text{shallowest}}}{2} &&\text{put the slopes in} \\
&= \frac{49.5 - 45.5}{2} &&\text{work it out} \\
&= 2\ \Omega
\end{aligned}$$

This earns (2 marks). So $R = \mathbf{47 \pm 2\ \Omega}$ (1 mark), and the percentage error is $\dfrac{2}{47} \times 100\% = \mathbf{4.3\%}$ (1 mark).

**(ii)** The difference is $50 - 47 = 3\ \Omega$, which is $\dfrac32 = 1.5$ errors (1 mark). That is less than 2, so the two **agree** (1 mark).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]].

</details>

## Question 3

### (a) Two cells in a torch
<!-- q: open id="f9c9f444" marks="8" -->

The voltage across a pair of torch cells is measured for different currents.

| $I$ (A) | 0.1 | 0.3 | 0.5 | 0.7 | 0.9 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $V$ (V) | 2.90 | 2.71 | 2.50 | 2.30 | 2.09 |

(i) Describe how the readings are taken. (ii) Use $V = E - Ir$ and a graph to find $E$ and $r$. (iii) Why does the bulb glow less as the cells get old? (8 marks)

<details><summary>Solution</summary>

**(i)** Connect the cells, a switch, an ammeter and a variable resistor in one loop, and the voltmeter across the cells (1 mark). Change the variable resistor, and read $I$ and $V$ together each time, opening the switch in between (1 mark).

**(ii)** The graph earns (2 marks).

![Voltage against current. The line falls from 3.0 V at zero current to 2.0 V at 1.0 A.](../../physics/images/phy107-m3-cell.svg)

The intercept is $E = \mathbf{3.0 \text{ V}}$ (1 mark). The slope is $-r$:

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{2.0 - 3.0}{1.0 - 0} &&\text{work it out} \\
&= -1.0 \text{ V/A}
\end{aligned}$$

So $r = \mathbf{1.0\ \Omega}$ (2 marks).

**(iii)** The resistance inside an old cell grows, so more of the voltage is lost inside it and less reaches the bulb (1 mark).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) The output of a transformer
<!-- q: open id="71454926" marks="7" -->

The output of a small transformer is shown at 5 V/div and 5 ms/div. (i) Find the peak voltage, the RMS voltage and the frequency. (ii) What would an AC voltmeter read? (iii) Name the plates that move the spot up and down, and the control that sets how fast it crosses the screen. (7 marks)

![A sine wave with a peak of 3.4 divisions and a cycle of 4 divisions.](../../physics/images/phy107-m3-scope.svg)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
V_0 &= \text{divisions up} \times \text{volts per division} &&\text{put the values in} \\
&= 3.4 \times 5 &&\text{multiply} \\
&= \mathbf{17 \text{ V}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
V_{\text{rms}} &= \frac{V_0}{\sqrt2} &&\text{put } V_0 \text{ in} \\
&= \frac{17}{\sqrt2} &&\text{work it out} \\
&= \mathbf{12.0 \text{ V}}
\end{aligned}$$

This earns (1 mark). $T = 4 \times 5 = 20$ ms $= 0.020$ s (1 mark).

$$\begin{aligned}
f &= \frac1T &&\text{put } T \text{ in} \\
&= \frac{1}{0.020} &&\text{divide} \\
&= \mathbf{50 \text{ Hz}}
\end{aligned}$$

This earns (1 mark).

**(ii)** 12.0 V, because an AC voltmeter shows the RMS value (1 mark).

**(iii)** The **Y plates** (1 mark), and the **time base**, or time/div (1 mark).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

## Question 4

### (a) A mystery mass
<!-- q: open id="67a0864a" marks="8" -->

A 0.200 kg mass on a light spring makes 20 oscillations in 18.0 s. An unknown mass on the same spring makes 20 in 27.0 s. Use $T = 2\pi\sqrt{\dfrac mk}$ to find (i) the stiffness of the spring, (ii) the unknown mass. (iii) Give two precautions. (8 marks)

<details><summary>Solution</summary>

**(i)** $T_1 = \dfrac{18.0}{20} = 0.90$ s (1 mark).

$$\begin{aligned}
T^2 &= \frac{4\pi^2m}{k} &&\text{swap } T^2 \text{ and } k \\
k &= \frac{4\pi^2m}{T^2} &&\text{put the values in} \\
&= \frac{4\pi^2 \times 0.200}{0.90^2} &&\text{work it out} \\
&= \mathbf{9.7 \text{ N/m}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $T_2 = \dfrac{27.0}{20} = 1.35$ s (1 mark). $T^2$ is proportional to $m$, so:

$$\begin{aligned}
\frac{m_2}{m_1} &= \left(\frac{T_2}{T_1}\right)^2 &&\text{put the values in} \\
\frac{m_2}{0.200} &= \left(\frac{1.35}{0.90}\right)^2 &&\text{divide, then square} \\
\frac{m_2}{0.200} &= 2.25 &&\text{multiply both sides by 0.200} \\
m_2 &= \mathbf{0.45 \text{ kg}}
\end{aligned}$$

This earns (2 marks).

**(iii)** Any two (2 marks): use small pulls, so that the spring isn't overstretched; let it move straight up and down; time many oscillations; count from "zero" as the mass passes the middle.

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

### (b) A crate on a floor
<!-- q: open id="1b995ffc" marks="7" -->

Describe how to measure the coefficient of friction between a wooden block and a table. A steady pull of 4.5 N moves a block of weight 15 N. Find $\mu$. What steady pull is needed when a 5 N book is put on the block? (7 marks)

<details><summary>Solution</summary>

Pull the block along with a level spring balance at a slow, steady speed, and read the balance while it moves (1 mark). Add weights to the block and repeat (1 mark). Plot friction against normal force: the slope is $\mu$ (1 mark).

$$\begin{aligned}
\mu &= \frac FN &&\text{put the values in} \\
&= \frac{4.5}{15} &&\text{divide} \\
&= \mathbf{0.30}
\end{aligned}$$

This earns (2 marks). With the book, $N = 15 + 5 = 20$ N:

$$\begin{aligned}
F &= \mu N &&\text{put the values in} \\
&= 0.30 \times 20 &&\text{multiply} \\
&= \mathbf{6 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

## Question 5

### (a) Tuning a circuit
<!-- q: open id="ce78fd43" marks="8" -->

The response of a tuned circuit is measured on an oscilloscope at different frequencies.

| Frequency (Hz) | 160 | 180 | 190 | 195 | 200 | 205 | 210 | 220 | 240 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Response (V) | 2.9 | 5.4 | 8.5 | 10.7 | 12.0 | 10.7 | 8.5 | 5.4 | 2.9 |

(i) Draw the resonance curve. (ii) Find the resonant frequency, the bandwidth and the quality factor. (iii) Why is a sharp curve good in a radio? (8 marks)

<details><summary>Solution</summary>

**(i)** The curve earns (3 marks).

![The curve has its peak of 12.0 V at 200 Hz, and falls to 8.5 V at 190 and 210 Hz.](../../physics/images/phy107-m3-resonance.svg)

**What to check in your drawing:** a smooth curve, not joined dots; the peak at 200 Hz; about the same shape on both sides.

**(ii)** $f_0 = \mathbf{200 \text{ Hz}}$ (1 mark). $0.707 \times 12.0 = 8.5$ V, which is reached at 190 and 210 Hz. The bandwidth is $210 - 190 = 20$ Hz (1 mark).

$$\begin{aligned}
Q &= \frac{f_0}{f_2 - f_1} &&\text{put the values in} \\
&= \frac{200}{20} &&\text{divide} \\
&= \mathbf{10}
\end{aligned}$$

This earns (2 marks).

**(iii)** It answers strongly to one station and hardly at all to the station beside it (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

### (b) Hot soup
<!-- q: open id="5c0c708a" marks="7" -->

Soup at 90 °C stands in a room at 30 °C. After 6 minutes it is at 60 °C. (i) What will its temperature be after 12 minutes? (ii) When will it reach 37.5 °C? (iii) Sketch the cooling curve. (iv) What does a lid change? (7 marks)

<details><summary>Solution</summary>

**(i)** The excess is $90 - 30 = 60$ °C at the start, and $60 - 30 = 30$ °C after 6 minutes. It halves every 6 minutes (1 mark). After 12 minutes it is 15 °C:

$$\begin{aligned}
\text{Temperature} &= \text{room} + \text{excess} &&\text{put the values in} \\
&= 30 + 15 &&\text{add} \\
&= \mathbf{45 \text{ °C}}
\end{aligned}$$

This earns (1 mark).

**(ii)** At 37.5 °C the excess is 7.5 °C. $60 \to 30 \to 15 \to 7.5$ is three halvings, so it takes $3 \times 6 = \mathbf{18 \text{ minutes}}$ (2 marks).

**(iii)** The sketch earns (2 marks).

![A cooling curve from 90 °C towards 30 °C, through 60 °C at 6 minutes, 45 °C at 12 and 37.5 °C at 18.](../../physics/images/phy107-m3-cool.svg)

**What to check in your drawing:** it is steep at first, gets flatter, and never goes below the room temperature.

**(iv)** Less heat escapes, so the excess takes longer than 6 minutes to halve (1 mark).

**Revise:** [[physics/26-lab-work-3-heat|Lab Work 3]].

</details>

## Question 6

### (a) One ray, then another
<!-- q: open id="b3b76c55" marks="7" -->

A ray enters a glass block at $i = 35°$ and is refracted at $r = 22.5°$. (i) Find the refractive index. (ii) Predict $r$ when $i = 50°$. (iii) Give two precautions in the pin experiment. (iv) From which line are both angles measured? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
n &= \frac{\sin i}{\sin r} &&\text{put the angles in} \\
&= \frac{\sin 35°}{\sin 22.5°} &&\text{find the sines} \\
&= \frac{0.574}{0.383} &&\text{divide} \\
&= \mathbf{1.50}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
\sin r &= \frac{\sin i}{n} &&\text{put the values in} \\
&= \frac{\sin 50°}{1.50} &&\text{work it out} \\
&= 0.511 &&\text{find the angle with this sine} \\
r &= \mathbf{30.7°}
\end{aligned}$$

This earns (2 marks).

**(iii)** Any two (2 marks): keep the pins upright and look at their feet; put each pair at least 5 cm apart; use a sharp pencil; don't let the block move.

**(iv)** The normal, the line at 90° to the surface (1 mark).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]].

</details>

### (b) Viscosity with its error
<!-- q: open id="08b3d9b0" marks="8" -->

A steel ball of radius 1.5 mm falls 0.40 m through glycerine in 10.0 s at a steady speed. (i) Find the viscosity from $\eta = \dfrac{2r^2g(\rho_s - \rho_l)}{9v}$. (Steel: 7800, glycerine: 1260 kg/m³, $g = 9.8$ m/s².) (ii) $r$ is known to 2% and $v$ to 3%. Find the maximum error in $\eta$. (iii) Why must the ball be dropped in the middle of the jar? (8 marks)

<details><summary>Solution</summary>

**(i)** $v = \dfrac{0.40}{10.0} = 0.040$ m/s (1 mark). $r = 0.0015$ m, and $\rho_s - \rho_l = 6540$ kg/m³ (1 mark).

$$\begin{aligned}
\eta &= \frac{2r^2g(\rho_s - \rho_l)}{9v} &&\text{put the values in} \\
&= \frac{2 \times 0.0015^2 \times 9.8 \times 6540}{9 \times 0.040} &&\text{multiply the top and the bottom} \\
&= \frac{0.288}{0.36} &&\text{divide} \\
&= 0.80 \text{ Pa s}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
\frac{\Delta\eta}{\eta} &= 2\frac{\Delta r}{r} + \frac{\Delta v}{v} &&\text{put the percentages in} \\
&= 2(2\%) + 3\% &&\text{work it out} \\
&= 7\%
\end{aligned}$$

This earns (2 marks). $7\%$ of 0.80 is 0.06, so $\eta = \mathbf{0.80 \pm 0.06 \text{ Pa s}}$ (1 mark).

**(iii)** Near a wall the liquid can't get out of the way so easily, so the drag is bigger and the ball falls too slowly (1 mark).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

</details>

## About this mock exam

We hold no past paper for PHY 107, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The real course is examined mostly in the lab; this paper tests the same skills with readings that are given to you. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_practical_mocks.py`.
