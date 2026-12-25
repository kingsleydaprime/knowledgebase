---
id: fbdbf8ac-d1ae-4a20-9ea4-6bf50cfc58d9
kind: exam
minutes: 120
choose: 4
---

# PHS 123 Mock Exam 3

This mock covers all of PHS 123 a third time, with more explaining and describing: choosing what to plot, a lamp that breaks Ohm's law, a sound echo on a screen, a ruler with a graph, the pendulum method, five tuning forks, a cooling curve, a lens and a falling ball. Sit it closed book, on paper, in one go. You need a calculator, a ruler and graph paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Fifty swings
<!-- q: open id="9029ebf4" marks="8" -->

A pendulum of length $0.800 \pm 0.002$ m makes 50 swings in $89.8 \pm 0.3$ s. (i) Find $g$ from $g = \dfrac{4\pi^2l}{T^2}$ with its maximum error. (ii) If only one swing had been timed with the same stopwatch and thumb, what would the percentage error in $T$ have been? (8 marks)

<details><summary>Solution</summary>

**(i)** $T = \dfrac{89.8}{50} = 1.796$ s (1 mark).

$$\begin{aligned}
g &= \frac{4\pi^2l}{T^2} &&\text{put the values in} \\
&= \frac{4\pi^2 \times 0.800}{1.796^2} &&\text{work it out} \\
&= 9.79 \text{ m/s}^2
\end{aligned}$$

This earns (2 marks). The percentage errors are $\dfrac{0.002}{0.800} = 0.25\%$ in $l$, and $\dfrac{0.3}{89.8} = 0.33\%$ in $T$ (2 marks).

$$\begin{aligned}
\frac{\Delta g}{g} &= \frac{\Delta l}{l} + 2\frac{\Delta T}{T} &&\text{put the percentages in} \\
&= 0.25\% + 2(0.33\%) &&\text{multiply, and add} \\
&= 0.91\%
\end{aligned}$$

This earns (1 mark). $0.91\%$ of $9.79$ is $0.09$, so $g = \mathbf{9.79 \pm 0.09 \text{ m/s}^2}$ (1 mark).

**(ii)** $\dfrac{0.3}{1.796} \times 100\% = \mathbf{17\%}$, which is 50 times worse (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]], [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

### (b) Random errors together
<!-- q: open id="1c993864" marks="7" -->

(i) A heater has $I = 2.0$ A, known to 2%, and $R = 10\ \Omega$, known to 3%. The errors are random. Find the power $P = I^2R$ with its error, combining in quadrature. (ii) Two groups find the density of aluminium: $2.70 \pm 0.04$ and $2.64 \pm 0.03$ g/cm³ (standard errors). Do they agree? (7 marks)

<details><summary>Solution</summary>

**(i)** $P = 2.0^2 \times 10 = 40$ W (1 mark). $I$ is squared, so it brings $2 \times 2\% = 4\%$ (1 mark).

$$\begin{aligned}
\frac{\Delta P}{P} &= \sqrt{\left(2\frac{\Delta I}{I}\right)^2 + \left(\frac{\Delta R}{R}\right)^2} &&\text{put the percentages in} \\
&= \sqrt{4^2 + 3^2}\,\% &&\text{work it out} \\
&= 5\%
\end{aligned}$$

This earns (1 mark). $5\%$ of 40 is 2, so $P = \mathbf{40 \pm 2 \text{ W}}$ (1 mark).

**(ii)** The difference is $0.06$ (1 mark). Its error is $\sqrt{0.04^2 + 0.03^2} = 0.05$ (1 mark). The difference is $\dfrac{0.06}{0.05} = 1.2$ errors, less than 2, so **they agree** (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]].

</details>

## Question 2

### (a) What should I plot?
<!-- q: open id="5e618784" marks="8" -->

For each law, say what to plot on each axis to get a straight line, and what the slope and the intercept are. The unknowns are in brackets. (i) $T = 2\pi\sqrt{\dfrac mk}$ $(k)$; (ii) $\dfrac1f = \dfrac1u + \dfrac1v$ $(f)$; (iii) $VIt = mc(\theta - \theta_0)$, with $\theta$ measured at different times $t$ $(c)$; (iv) $y = kx^n$ $(k \text{ and } n)$. (8 marks)

<details><summary>Solution</summary>

Two marks each: one for the axes, one for the slope and the intercept.

**(i)** Square both sides: $T^2 = \dfrac{4\pi^2}{k}\,m$. Plot $T^2$ against $m$. Slope $\mathbf{\dfrac{4\pi^2}{k}}$, intercept 0 (2 marks).

**(ii)** $\dfrac1v = -\dfrac1u + \dfrac1f$. Plot $\dfrac1v$ against $\dfrac1u$. Slope $-1$, intercept $\mathbf{\dfrac1f}$ (2 marks).

**(iii)** $\theta = \dfrac{VI}{mc}\,t + \theta_0$. Plot $\theta$ against $t$. Slope $\mathbf{\dfrac{VI}{mc}}$, intercept $\theta_0$ (2 marks).

**(iv)** $\log y = n\log x + \log k$. Plot $\log y$ against $\log x$. Slope $\mathbf{n}$, intercept $\mathbf{\log k}$ (2 marks).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) How long is the spring?
<!-- q: open id="c1915272" marks="7" -->

The **length** of a spring (not its extension) is measured for five loads.

| Load (N) | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Length (cm) | 12.4 | 14.9 | 17.6 | 20.0 | 22.4 |

Plot length against load. Find (i) the length with no load, (ii) the stiffness in N/m, (iii) the load that makes it 16 cm long. (7 marks)

<details><summary>Solution</summary>

The graph earns (2 marks).

![Length against load. The line cuts the length axis at 10 cm and passes through (4 N, 20 cm).](../../physics/images/phs123-m3-length.svg)

**(i)** The intercept is the length with no load: $\mathbf{10 \text{ cm}}$ (1 mark).

**(ii)**

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{20 - 10}{4 - 0} &&\text{work it out} \\
&= 2.5 \text{ cm/N}
\end{aligned}$$

This earns (1 mark). The stiffness is load over extension: $k = \dfrac{1}{2.5} = 0.4$ N/cm $= \mathbf{40 \text{ N/m}}$ (1 mark).

**(iii)**

$$\begin{aligned}
\text{length} &= 2.5 \times \text{load} + 10 &&\text{put 16 in} \\
16 &= 2.5 \times \text{load} + 10 &&\text{subtract 10 from both sides} \\
6 &= 2.5 \times \text{load} &&\text{divide both sides by 2.5} \\
\text{load} &= \mathbf{2.4 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

## Question 3

### (a) A car lamp
<!-- q: open id="3b50c5f0" marks="8" -->

The current through a car lamp is measured at different voltages.

| $V$ (V) | 1 | 2 | 4 | 8 | 12 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $I$ (A) | 0.50 | 0.80 | 1.25 | 1.60 | 2.00 |

(i) Find the resistance at 1 V and at 12 V. (ii) Sketch $I$ against $V$. (iii) Does the lamp obey Ohm's law? Explain why. (iv) What would happen if the ammeter were connected across the battery? (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
R &= \frac VI &&\text{put the values at 1 V in} \\
&= \frac{1}{0.50} &&\text{divide} \\
&= \mathbf{2.0\ \Omega}
\end{aligned}$$

$$\begin{aligned}
R &= \frac VI &&\text{put the values at 12 V in} \\
&= \frac{12}{2.00} &&\text{divide} \\
&= \mathbf{6.0\ \Omega}
\end{aligned}$$

This earns (2 marks).

**(ii)** The sketch earns (2 marks).

![Current against voltage for the lamp. The curve climbs quickly at first and then bends over.](../../physics/images/phs123-m3-lamp.svg)

**What to check in your drawing:** it starts at the origin and gets less steep as the voltage grows.

**(iii)** It **does not** (1 mark). Ohm's law needs a constant temperature. The current heats the wire until it glows, and hot metal has more resistance (1 mark).

**(iv)** An ammeter has a very small resistance, so a very large current would flow (1 mark). It would blow the fuse or burn the meter (1 mark).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

### (b) An echo on the screen
<!-- q: open id="cb936452" marks="7" -->

(i) An oscilloscope is set to 0.5 V/div. When a cell is connected, the line moves 3 divisions **down**. What is the voltage, and what does "down" tell you? (ii) A click and its echo from a wall appear on the screen in the picture. Sound travels at 340 m/s. How far away is the wall? (7 marks)

![Two spikes on a screen at 1 ms/div. The click is at 1 division, and its echo is at 7 divisions.](../../physics/images/phs123-m3-scope.svg)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
V &= \text{divisions} \times \text{volts per division} &&\text{put the values in} \\
&= 3 \times 0.5 &&\text{multiply} \\
&= \mathbf{1.5 \text{ V}}
\end{aligned}$$

This earns (1 mark). "Down" means that the cell is connected the wrong way round, with its negative end to the input (1 mark).

**(ii)** The spikes are $7 - 1 = 6$ divisions apart (1 mark), so the time is $6 \times 1 = \mathbf{6 \text{ ms}} = 0.006$ s (1 mark).

$$\begin{aligned}
\text{distance travelled} &= \text{speed} \times \text{time} &&\text{put the values in} \\
&= 340 \times 0.006 &&\text{multiply} \\
&= 2.04 \text{ m}
\end{aligned}$$

This earns (1 mark). The sound went there **and** back, so the wall is $\dfrac{2.04}{2} = \mathbf{1.02 \text{ m}}$ away (2 marks).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

## Question 4

### (a) A ruler and a graph
<!-- q: open id="4707e5b1" marks="8" -->

A metre rule is pivoted at its centre of gravity. An unknown mass $X$ hangs at a distance $a$ from the pivot, and a 50 g mass on the other side balances it at a distance $b$.

| $a$ (cm) | 5 | 10 | 15 | 20 |
| :--- | :-: | :-: | :-: | :-: |
| $b$ (cm) | 8.0 | 16.1 | 23.9 | 32.0 |

(i) Show that $b = \dfrac{X}{50}\,a$. (ii) Plot $b$ against $a$, and find $X$. (iii) Why is a graph better than one pair of readings? (8 marks)

<details><summary>Solution</summary>

**(i)** By the principle of moments:

$$\begin{aligned}
50 \times b &= X \times a &&\text{divide both sides by 50} \\
b &= \frac{X}{50}\,a
\end{aligned}$$

This earns (2 marks).

**(ii)** The graph earns (2 marks).

![b against a: a straight line from the origin to (20 cm, 32 cm).](../../physics/images/phs123-m3-moments.svg)

The slope is $\dfrac{32 - 0}{20 - 0} = 1.6$ (1 mark).

$$\begin{aligned}
\text{slope} &= \frac{X}{50} &&\text{multiply both sides by 50} \\
X &= 50 \times \text{slope} &&\text{put the slope in} \\
&= 50 \times 1.6 &&\text{multiply} \\
&= \mathbf{80 \text{ g}}
\end{aligned}$$

This earns (2 marks).

**(iii)** The line averages the random errors of all four pairs, and a bad reading shows up as a point off the line (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Describe the pendulum experiment
<!-- q: open id="9d3a9530" marks="7" -->

Describe an experiment to find $g$ with a simple pendulum. Give the measurements, the graph, how $g$ is found from it, and three precautions with reasons. (7 marks)

<details><summary>Solution</summary>

- Hang a small heavy bob on a light string. Measure $l$ from the support to the **middle** of the bob (1 mark).
- Pull it aside by less than 10° and let go. Time 20 swings, and divide by 20 to get $T$. Repeat for at least five lengths (1 mark).
- $T = 2\pi\sqrt{\dfrac lg}$ gives $T^2 = \dfrac{4\pi^2}{g}\,l$, so plot $T^2$ against $l$ (1 mark).
- The slope is $m = \dfrac{4\pi^2}{g}$, so $g = \dfrac{4\pi^2}{m}$ (1 mark).

Three precautions (3 marks): keep the angle small, because the formula is true only for small swings; time many swings, to share out the error of the thumb; count as the bob passes the middle, where it moves fastest and is easiest to judge. Also accepted: switch off fans, because a draught disturbs the swing.

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

## Question 5

### (a) Five tuning forks
<!-- q: open id="1e1d382b" marks="8" -->

The shortest resonating length $l$ of a tube of air is found for five forks.

| $f$ (Hz) | 288 | 320 | 384 | 480 | 512 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $l$ (m) | 0.288 | 0.258 | 0.212 | 0.168 | 0.156 |

Use $l + c = \dfrac{v}{4f}$, where $c$ is the end correction. Draw a suitable graph, and find $v$ and $c$. (8 marks)

<details><summary>Solution</summary>

$l = \dfrac v4 \times \dfrac1f - c$, so plot $l$ against $\dfrac1f$. The slope is $\dfrac v4$ and the intercept is $-c$ (2 marks).

| $\frac1f$ (thousandths of a s) | 3.47 | 3.12 | 2.60 | 2.08 | 1.95 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $l$ (m) | 0.288 | 0.258 | 0.212 | 0.168 | 0.156 |

The table earns (1 mark), and the graph earns (2 marks).

![Tube length against 1/f. The line cuts the length axis at −0.012 m and passes through (4, 0.334).](../../physics/images/phs123-m3-tube.svg)

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{0.334 - (-0.012)}{0.004 - 0} &&\text{subtract, then divide} \\
&= 86.5 \text{ m/s}
\end{aligned}$$

This earns (1 mark). $v = 4 \times 86.5 = \mathbf{346 \text{ m/s}}$ (1 mark). The intercept is $-0.012$ m, so $c = \mathbf{1.2 \text{ cm}}$ (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Tea in a cold room
<!-- q: open id="2786e1fd" marks="7" -->

Tea cools in a room at 28 °C.

| Time (min) | 0 | 4 | 8 | 12 | 16 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Temperature (°C) | 88.0 | 76.0 | 66.4 | 58.7 | 52.6 |

(i) State Newton's law of cooling. (ii) Show that the readings fit it. (iii) Predict the temperature at 20 minutes. (7 marks)

<details><summary>Solution</summary>

**(i)** The rate at which a body loses heat is proportional to the difference between its temperature and that of its surroundings (2 marks).

**(ii)** The excess over 28 °C (1 mark):

| Time (min) | 0 | 4 | 8 | 12 | 16 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Excess (°C) | 60.0 | 48.0 | 38.4 | 30.7 | 24.6 |

Each value divided by the one before it is $\mathbf{0.80}$: $\dfrac{48.0}{60.0} = 0.80$, $\dfrac{38.4}{48.0} = 0.80$, $\dfrac{30.7}{38.4} = 0.80$, $\dfrac{24.6}{30.7} = 0.80$. Equal times always multiply the excess by the same number, as the law says (2 marks).

**(iii)**

$$\begin{aligned}
\text{Temperature} &= \text{room} + \text{excess} &&\text{put the values in} \\
&= 28 + 0.80 \times 24.6 &&\text{multiply} \\
&= 28 + 19.7 &&\text{add} \\
&= \mathbf{47.7 \text{ °C}}
\end{aligned}$$

This earns (2 marks).

![A cooling curve from 88 °C towards the room at 28 °C, with 47.7 °C at 20 minutes.](../../physics/images/phs123-m3-cool.svg)

**Revise:** [[physics/26-lab-work-3-heat|Lab Work 3]].

</details>

## Question 6

### (a) Both intercepts
<!-- q: open id="fddf9734" marks="8" -->

A lens gives these object distances $u$ and image distances $v$.

| $u$ (cm) | 20 | 25 | 30 | 45 | 60 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $v$ (cm) | 60 | 37.5 | 30 | 22.5 | 20 |

Draw a graph of $\dfrac1v$ against $\dfrac1u$ and find the focal length. What would you see on the screen if $u$ were 10 cm? (8 marks)

<details><summary>Solution</summary>

| $\frac1u$ (per cm) | 0.050 | 0.040 | 0.033 | 0.022 | 0.017 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $\frac1v$ (per cm) | 0.017 | 0.027 | 0.033 | 0.044 | 0.050 |

The table earns (2 marks), and the graph earns (2 marks).

![1/v against 1/u. The line falls and cuts both axes at 0.067 per centimetre.](../../physics/images/phs123-m3-lens.svg)

$\dfrac1v = -\dfrac1u + \dfrac1f$, so both intercepts are $\dfrac1f = 0.067$ per cm (1 mark).

$$\begin{aligned}
f &= \frac{1}{\text{intercept}} &&\text{put the intercept in} \\
&= \frac{1}{0.067} &&\text{divide} \\
&= \mathbf{15 \text{ cm}}
\end{aligned}$$

This earns (2 marks). At $u = 10$ cm the object is closer than the focal length, so no image forms on the screen at all (1 mark).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Four steel balls
<!-- q: open id="18f4b509" marks="7" -->

Steel balls of radius $r$ fall through oil at terminal velocity $v$.

| $r$ (mm) | 1.0 | 1.5 | 2.0 | 3.0 |
| :--- | :-: | :-: | :-: | :-: |
| $v$ (m/s) | 0.0252 | 0.0560 | 0.1005 | 0.2245 |

The law is $v = \dfrac{2g(\rho_s - \rho_l)}{9\eta}\,r^2$. Plot a suitable graph and find $\eta$. (Take $\rho_s - \rho_l = 6900$ kg/m³ and $g = 9.8$ m/s².) (7 marks)

<details><summary>Solution</summary>

Plot $v$ against $r^2$, with $r^2 = 1.00$, $2.25$, $4.00$ and $9.00$ mm² (1 mark). The graph earns (2 marks).

![Terminal speed against radius squared: a straight line from the origin to (8 mm², 0.200 m/s).](../../physics/images/phs123-m3-stokes.svg)

$8$ mm² is $8 \times 10^{-6}$ m² (1 mark).

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{0.200 - 0}{8 \times 10^{-6} - 0} &&\text{divide} \\
&= 25\,000
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\eta &= \frac{2g(\rho_s - \rho_l)}{9 \times \text{slope}} &&\text{put the values in} \\
&= \frac{2 \times 9.8 \times 6900}{9 \times 25\,000} &&\text{work it out} \\
&= \mathbf{0.60 \text{ Pa s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

## About this mock exam

We hold no past paper for PHS 123, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The real course is examined mostly in the lab; this paper tests the same skills with readings that are given to you. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_practical_mocks.py`.
