---
id: 22dc0e6f-9dab-45aa-a44d-de40e33a9a55
kind: exam
minutes: 120
choose: 4
---

# PHS 123 Mock Exam 2

This mock covers all of PHS 123 again, with fresh questions: errors, the normal law, logarithmic graphs, an ammeter with several ranges, two waves on one screen, a spring, friction, resonance, electrical heating, refraction and viscosity. Sit it closed book, on paper, in one go. You need a calculator, a ruler and graph paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The wall of a pipe
<!-- q: open id="4fc6955f" marks="8" -->

A pipe has an outer diameter $D = 5.00 \pm 0.02$ cm and an inner diameter $d = 4.60 \pm 0.02$ cm. Its wall has thickness $t = \dfrac{D - d}{2}$. (i) Find $t$ with its maximum error and its percentage error. (ii) Say whether each fault gives a systematic or a random error: a stopwatch that runs slow; a reader whose head moves from reading to reading; a balance that shows 3 g when empty; a draught that shakes a pendulum. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
t &= \frac{D - d}{2} &&\text{put the values in} \\
&= \frac{5.00 - 4.60}{2} &&\text{work it out} \\
&= 0.20 \text{ cm}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\Delta t &= \frac{\Delta D + \Delta d}{2} &&\text{put the errors in} \\
&= \frac{0.02 + 0.02}{2} &&\text{work it out} \\
&= 0.02 \text{ cm}
\end{aligned}$$

This earns (2 marks). So $t = \mathbf{0.20 \pm 0.02 \text{ cm}}$. The percentage error is $\dfrac{0.02}{0.20} \times 100\% = \mathbf{10\%}$ (1 mark).

**(ii)** Slow stopwatch: **systematic**, every time is too short (1 mark). Moving head: **random** parallax (1 mark). Balance: **systematic**, a zero error (1 mark). Draught: **random** (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

</details>

### (b) The normal law
<!-- q: open id="9793977b" marks="7" -->

(i) State the normal law of errors in words. (ii) 400 readings of a length have a mean of 25.00 mm and a standard deviation of 0.05 mm. How many do you expect between 24.95 and 25.05 mm, and how many above 25.10 mm? (iii) One reading is 25.20 mm. What should you do? (7 marks)

<details><summary>Solution</summary>

**(i)** Random errors spread on both sides of the true value in a bell-shaped curve: small errors are common, large ones are rare, and errors up and down are equally likely (2 marks).

**(ii)** 24.95 to 25.05 is $1\sigma$ on each side, which holds 68%:

$$\begin{aligned}
\text{Number} &= 68\% \times 400 &&\text{multiply} \\
&= \mathbf{272}
\end{aligned}$$

This earns (2 marks). 25.10 is $2\sigma$ above. Outside $2\sigma$ there is $5\%$, and half of it is above: $2.5\%$.

$$\begin{aligned}
\text{Number} &= 2.5\% \times 400 &&\text{multiply} \\
&= \mathbf{10}
\end{aligned}$$

This earns (2 marks).

**(iii)** It is $\dfrac{25.20 - 25.00}{0.05} = 4$, so $\mathbf{4\sigma}$ from the mean. That almost never happens by chance, so look for a mistake and measure again (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]].

</details>

## Question 2

### (a) Water from a tap
<!-- q: open id="f106ef51" marks="9" -->

Water leaves a tank through a hole. The flow $Q$ depends on the depth $h$ as $Q = kh^n$.

| $h$ (cm) | 4 | 9 | 16 | 25 |
| :--- | :-: | :-: | :-: | :-: |
| $Q$ (cm³/s) | 10 | 15 | 20 | 25 |

(i) Show that a graph of $\log Q$ against $\log h$ is a straight line, and say what its slope and intercept are. (ii) Draw the graph. (iii) Find $n$ and $k$. (9 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
Q &= kh^n &&\text{take } \log \text{ of both sides} \\
\log Q &= \log k + \log h^n &&\text{bring the power down} \\
\log Q &= n\log h + \log k
\end{aligned}$$

This is $y = mx + c$: the slope is $n$ and the intercept is $\log k$ (2 marks).

**(ii)** The table earns (2 marks), and the graph earns (2 marks).

| $\log h$ | 0.602 | 0.954 | 1.204 | 1.398 |
| :--- | :-: | :-: | :-: | :-: |
| $\log Q$ | 1.000 | 1.176 | 1.301 | 1.398 |

![log Q against log h: a straight line that cuts the axis at 0.699 and passes through (1.398, 1.398).](../../physics/images/phs123-m2-log.svg)

**(iii)**

$$\begin{aligned}
n &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{1.398 - 1.000}{1.398 - 0.602} &&\text{subtract} \\
&= \frac{0.398}{0.796} &&\text{divide} \\
&= \mathbf{0.5}
\end{aligned}$$

This earns (2 marks). The line cuts the axis at $\log k = 0.699$, so $k = 10^{0.699} = \mathbf{5}$ (1 mark). So $Q = 5\sqrt h$.

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Inside a battery
<!-- q: open id="8563b7f2" marks="6" -->

The voltage $V$ across a battery falls as the current $I$ rises: $V = E - Ir$.

| $I$ (A) | 0.5 | 1.0 | 1.5 | 2.0 | 2.5 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $V$ (V) | 5.60 | 5.20 | 4.79 | 4.42 | 4.00 |

Plot $V$ against $I$, and find $E$ and $r$. (6 marks)

<details><summary>Solution</summary>

The graph earns (2 marks).

![Voltage against current. The line falls from 6.0 V at zero current to 4.0 V at 2.5 A.](../../physics/images/phs123-m2-cell.svg)

The intercept is $E = \mathbf{6.0 \text{ V}}$ (1 mark). The slope is $-r$:

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{4.0 - 6.0}{2.5 - 0} &&\text{subtract} \\
&= \frac{-2.0}{2.5} &&\text{divide} \\
&= -0.8 \text{ V/A}
\end{aligned}$$

This earns (2 marks), so $r = \mathbf{0.8\ \Omega}$ (1 mark).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]], [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

## Question 3

### (a) One ammeter, three ranges
<!-- q: open id="212f2af1" marks="7" -->

The picture shows an ammeter. (i) Write the current if the range is 1 A, 5 A and 100 mA. (ii) On the 5 A range, find the reading error and the percentage error. (iii) Why do you start with the largest range? (7 marks)

![An ammeter scale from 0 to 5, with ten small divisions in each main one. The pointer is at 2.6.](../../physics/images/phs123-m2-meter.svg)

<details><summary>Solution</summary>

**(i)** The pointer is at 2.6 out of 5.

$$\begin{aligned}
\text{Reading} &= \text{range} \times \frac{\text{divisions shown}}{\text{full scale}} &&\text{put the 1 A range in} \\
&= 1 \times \frac{2.6}{5} &&\text{work it out} \\
&= \mathbf{0.52 \text{ A}}
\end{aligned}$$

In the same way, $5 \times \dfrac{2.6}{5} = \mathbf{2.6 \text{ A}}$ and $100 \times \dfrac{2.6}{5} = \mathbf{52 \text{ mA}}$. One mark each (3 marks).

**(ii)** One small division is 0.1 A, so the reading error is half of it, 0.05 A (1 mark).

$$\begin{aligned}
\text{Percentage error} &= \frac{\Delta I}{I} \times 100\% &&\text{put the values in} \\
&= \frac{0.05}{2.6} \times 100\% &&\text{work it out} \\
&= \mathbf{1.9\%}
\end{aligned}$$

This earns (1 mark).

**(iii)** If the current is bigger than the range, the pointer hits the end stop and the meter can burn (1 mark). Start high, and then step down until the pointer is past the middle, where the percentage error is smallest (1 mark).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

</details>

### (b) Two waves
<!-- q: open id="a5a51604" marks="8" -->

Both waves in the picture are drawn at 10 V/div and 2 ms/div. Find (i) the peak and the RMS voltage of $X$, (ii) the frequency of both, (iii) the phase difference, and which one is behind. (8 marks)

![Two sine waves on one screen. X has a peak of 2.5 divisions and a cycle of 6 divisions. Y crosses the middle line 1 division later.](../../physics/images/phs123-m2-scope.svg)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
V_0 &= \text{divisions up} \times \text{volts per division} &&\text{put the values in} \\
&= 2.5 \times 10 &&\text{multiply} \\
&= \mathbf{25 \text{ V}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
V_{\text{rms}} &= \frac{V_0}{\sqrt2} &&\text{put } V_0 \text{ in} \\
&= \frac{25}{\sqrt2} &&\text{work it out} \\
&= \mathbf{17.7 \text{ V}}
\end{aligned}$$

This earns (2 marks).

**(ii)** One cycle is 6 divisions, so $T = 6 \times 2 = 12$ ms $= 0.012$ s (1 mark).

$$\begin{aligned}
f &= \frac1T &&\text{put } T \text{ in} \\
&= \frac{1}{0.012} &&\text{divide} \\
&= \mathbf{83 \text{ Hz}}
\end{aligned}$$

This earns (1 mark).

**(iii)**

$$\begin{aligned}
\phi &= \frac{\text{divisions late}}{\text{divisions in one cycle}} \times 360° &&\text{put the values in} \\
&= \frac16 \times 360° &&\text{work it out} \\
&= \mathbf{60°}
\end{aligned}$$

This earns (2 marks). $Y$ crosses the middle line later, so $Y$ is behind $X$ (1 mark).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

## Question 4

### (a) A mass on a spring
<!-- q: open id="b4ac6708" marks="9" -->

Masses are hung on a spring, and 20 oscillations are timed. The law is $T^2 = \dfrac{4\pi^2}{k}(m + m_0)$, where $m_0$ allows for the mass of the spring.

| $m$ (kg) | 0.2 | 0.4 | 0.6 | 0.8 | 1.0 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Time for 20 (s) | 9.5 | 13.0 | 15.8 | 18.1 | 20.2 |

Draw a suitable graph, and find $k$ and $m_0$. (9 marks)

<details><summary>Solution</summary>

Plot $T^2$ against $m$. The slope is $\dfrac{4\pi^2}{k}$ and the intercept is the slope times $m_0$ (1 mark).

| $m$ (kg) | 0.2 | 0.4 | 0.6 | 0.8 | 1.0 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $T^2$ (s²) | 0.23 | 0.42 | 0.62 | 0.82 | 1.02 |

The table earns (2 marks), and the graph earns (2 marks).

![T squared against mass. The line cuts the axis at 0.03 and passes through (1.0 kg, 1.02 s²).](../../physics/images/phs123-m2-spring.svg)

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{1.02 - 0.03}{1.0 - 0} &&\text{work it out} \\
&= 0.99 \text{ s}^2/\text{kg}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
k &= \frac{4\pi^2}{\text{slope}} &&\text{put the slope in} \\
&= \frac{4\pi^2}{0.99} &&\text{work it out} \\
&= \mathbf{39.9 \text{ N/m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
m_0 &= \frac{\text{intercept}}{\text{slope}} &&\text{put the values in} \\
&= \frac{0.03}{0.99} &&\text{divide} \\
&= \mathbf{0.03 \text{ kg}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Friction
<!-- q: open id="e9e73414" marks="6" -->

A block is pulled along a bench at a steady speed, with different loads on it.

| Normal force $N$ (N) | 5 | 10 | 15 | 20 |
| :--- | :-: | :-: | :-: | :-: |
| Friction $F$ (N) | 1.3 | 2.4 | 3.8 | 5.0 |

(i) Find the coefficient of friction from a graph. (ii) Why must the speed be steady? (iii) What is the unit of $\mu$? (6 marks)

<details><summary>Solution</summary>

**(i)** $F = \mu N$, so the slope of $F$ against $N$ is $\mu$. The graph earns (2 marks).

![Friction against normal force. The line goes from the origin to (20 N, 5.0 N).](../../physics/images/phs123-m2-friction.svg)

$$\begin{aligned}
\mu &= \frac{F_2 - F_1}{N_2 - N_1} &&\text{put two points on the line in} \\
&= \frac{5.0 - 0}{20 - 0} &&\text{divide} \\
&= \mathbf{0.25}
\end{aligned}$$

This earns (2 marks).

**(ii)** At a steady speed the pull is equal to the friction. If the block speeds up, part of the pull is making it go faster, and the balance reads too much (1 mark).

**(iii)** None: it is newtons divided by newtons (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

## Question 5

### (a) A resonance curve
<!-- q: open id="b89fcaaa" marks="7" -->

A metal strip is shaken at different frequencies, and its amplitude is measured.

| Frequency (Hz) | 44 | 46 | 48 | 49 | 50 | 51 | 52 | 54 | 56 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Amplitude (mm) | 2.5 | 3.6 | 5.7 | 7.2 | 8.0 | 7.2 | 5.7 | 3.6 | 2.5 |

(i) What is resonance? (ii) Draw the curve, and find the resonant frequency and the quality factor. (iii) How would the curve change with more damping? (7 marks)

<details><summary>Solution</summary>

**(i)** Resonance is the large vibration that happens when a body is driven at its own natural frequency (1 mark).

**(ii)** The curve earns (2 marks).

![The curve has its peak of 8.0 mm at 50 Hz, and falls to 5.66 mm at 48 and 52 Hz.](../../physics/images/phs123-m2-resonance.svg)

The peak is at $f_0 = \mathbf{50 \text{ Hz}}$. $0.707 \times 8.0 = 5.66$ mm, which is reached at 48 and 52 Hz (1 mark).

$$\begin{aligned}
Q &= \frac{f_0}{f_2 - f_1} &&\text{put the values in} \\
&= \frac{50}{52 - 48} &&\text{divide} \\
&= \mathbf{12.5}
\end{aligned}$$

This earns (2 marks).

**(iii)** The peak becomes lower and wider, so $Q$ is smaller (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

### (b) Heating oil
<!-- q: open id="d38973fe" marks="8" -->

A heater at 24 V and 2.5 A warms 0.50 kg of oil.

| Time (s) | 0 | 100 | 200 | 300 | 400 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Temperature (°C) | 20.0 | 26.1 | 31.9 | 38.0 | 44.0 |

(i) Show that a graph of temperature against time has slope $\dfrac{VI}{mc}$. (ii) Find $c$. (iii) If some heat escapes, is your value of $c$ too big or too small? (8 marks)

<details><summary>Solution</summary>

**(i)** The heat given in time $t$ is $VIt$, and it warms the oil from $\theta_0$ to $\theta$:

$$\begin{aligned}
VIt &= mc(\theta - \theta_0) &&\text{divide both sides by } mc \\
\frac{VI}{mc}\,t &= \theta - \theta_0 &&\text{add } \theta_0 \text{ to both sides} \\
\theta &= \frac{VI}{mc}\,t + \theta_0
\end{aligned}$$

This is $y = mx + c$ with slope $\dfrac{VI}{mc}$ (2 marks).

**(ii)** The graph earns (2 marks).

![Temperature against time: a straight line from (0, 20) to (400 s, 44 °C).](../../physics/images/phs123-m2-oil.svg)

The slope is $\dfrac{44 - 20}{400 - 0} = 0.06$ °C/s (1 mark).

$$\begin{aligned}
c &= \frac{VI}{m \times \text{slope}} &&\text{put the values in} \\
&= \frac{24 \times 2.5}{0.50 \times 0.06} &&\text{multiply the top and the bottom} \\
&= \frac{60}{0.03} &&\text{divide} \\
&= \mathbf{2000 \text{ J/kg °C}}
\end{aligned}$$

This earns (2 marks).

**(iii)** The oil warms more slowly than it should, so the slope is too small, and $c$ is **too big** (1 mark).

**Revise:** [[physics/26-lab-work-3-heat|Lab Work 3]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

## Question 6

### (a) Light into water
<!-- q: open id="4dfe311e" marks="8" -->

A ray enters water at an angle $i$ to the normal, and is bent to an angle $r$.

| $i$ | 20° | 30° | 40° | 50° | 60° |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $r$ | 15° | 22° | 29° | 35° | 40.5° |

State Snell's law. Draw a suitable graph, and find the refractive index of water. (8 marks)

<details><summary>Solution</summary>

**Snell's law:** for two given materials, $\dfrac{\sin i}{\sin r}$ is a constant, the refractive index $n$ (1 mark). So plot $\sin i$ against $\sin r$, and the slope is $n$ (1 mark).

| $\sin i$ | 0.342 | 0.500 | 0.643 | 0.766 | 0.866 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $\sin r$ | 0.259 | 0.375 | 0.485 | 0.574 | 0.649 |

The table earns (2 marks), and the graph earns (2 marks).

![sin i against sin r: a straight line from the origin to (0.60, 0.80).](../../physics/images/phs123-m2-snell.svg)

$$\begin{aligned}
n &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{0.80 - 0}{0.60 - 0} &&\text{divide} \\
&= \mathbf{1.33}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]].

</details>

### (b) Terminal velocity
<!-- q: open id="08b6051a" marks="7" -->

(i) What is terminal velocity? Draw the three forces on a ball that has reached it. (ii) A glass ball of radius 2.0 mm falls 0.25 m through glycerine in 12.5 s at its terminal velocity. Find the viscosity from $\eta = \dfrac{2r^2g(\rho_s - \rho_l)}{9v}$. (Glass: 2500, glycerine: 1260 kg/m³, $g = 9.8$ m/s².) (7 marks)

<details><summary>Solution</summary>

**(i)** It is the steady speed at which the weight is balanced by the upthrust and the drag (1 mark).

![A ball in a liquid. Its weight acts down. The upthrust and the drag act up.](../../physics/images/mock-ball.svg)

**What to check in your drawing** (2 marks): the weight points down; the upthrust and the drag both point up; the two upward arrows together are as long as the downward one.

**(ii)** $v = \dfrac{0.25}{12.5} = \mathbf{0.02 \text{ m/s}}$ (1 mark). $r = 0.002$ m, and $\rho_s - \rho_l = 1240$ kg/m³ (1 mark).

$$\begin{aligned}
\eta &= \frac{2r^2g(\rho_s - \rho_l)}{9v} &&\text{put the values in} \\
&= \frac{2 \times 0.002^2 \times 9.8 \times 1240}{9 \times 0.02} &&\text{multiply the top and the bottom} \\
&= \frac{0.0972}{0.18} &&\text{divide} \\
&= \mathbf{0.54 \text{ Pa s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]].

</details>

## About this mock exam

We hold no past paper for PHS 123, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The real course is examined mostly in the lab; this paper tests the same skills with readings that are given to you. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_practical_mocks.py`.
