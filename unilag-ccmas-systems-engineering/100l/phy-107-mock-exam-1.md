---
id: 68d05743-cfe3-4188-a623-3fdbca1da66b
kind: exam
minutes: 120
choose: 4
---

# PHY 107 Mock Exam 1

This mock covers all of PHY 107: the treatment of measurement errors, graphical analysis, and experiments with meters, the oscilloscope, mechanical and resonant systems, heat, light and viscosity. Sit it closed book, on paper, in one go. You need a calculator, a ruler and graph paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Resistance and power
<!-- q: open id="e932f9f7" marks="8" -->

A resistor has $V = 6.0 \pm 0.1$ V across it and $I = 0.50 \pm 0.01$ A through it. Find, with their maximum errors, (i) the resistance $R = \dfrac VI$ and (ii) the power $P = VI$. (iii) Why do $R$ and $P$ have the same percentage error? (8 marks)

<details><summary>Solution</summary>

The percentage errors are $\dfrac{0.1}{6.0} = 1.7\%$ in $V$ and $\dfrac{0.01}{0.50} = 2\%$ in $I$ (2 marks).

**(i)** $R = \dfrac{6.0}{0.50} = 12.0\ \Omega$ (1 mark).

$$\begin{aligned}
\frac{\Delta R}{R} &= \frac{\Delta V}{V} + \frac{\Delta I}{I} &&\text{put the percentages in} \\
&= 1.7\% + 2\% &&\text{add} \\
&= 3.7\%
\end{aligned}$$

This earns (1 mark). $3.7\%$ of 12.0 is 0.4, so $R = \mathbf{12.0 \pm 0.4\ \Omega}$ (1 mark).

**(ii)** $P = 6.0 \times 0.50 = 3.0$ W (1 mark). $3.7\%$ of 3.0 is 0.1, so $P = \mathbf{3.0 \pm 0.1 \text{ W}}$ (1 mark).

**(iii)** Percentage errors are added when you multiply **and** when you divide, so $VI$ and $\dfrac VI$ get the same total (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

</details>

### (b) A micrometer that reads low
<!-- q: open id="fcd73213" marks="7" -->

A micrometer reads $-0.02$ mm when its jaws are closed. Five readings of a wire are 3.46, 3.48, 3.47, 3.49 and 3.45 mm. Find the mean, the standard deviation, the standard error, and the corrected diameter with its error. (7 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\bar d &= \frac{\text{sum of the readings}}{\text{number of readings}} &&\text{put the readings in} \\
&= \frac{17.35}{5} &&\text{divide} \\
&= 3.47 \text{ mm}
\end{aligned}$$

This earns (1 mark). The deviations are $-0.01$, $0.01$, $0$, $0.02$ and $-0.02$, and their squares add up to 0.0010 (2 marks).

$$\begin{aligned}
s &= \sqrt{\frac{\sum(d - \bar d)^2}{n - 1}} &&\text{put the values in} \\
&= \sqrt{\frac{0.0010}{4}} &&\text{work it out} \\
&= 0.016 \text{ mm}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
s_m &= \frac{s}{\sqrt n} &&\text{put the values in} \\
&= \frac{0.0158}{\sqrt5} &&\text{work it out} \\
&= 0.007 \text{ mm}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{True value} &= \text{reading} - \text{zero error} &&\text{put the values in} \\
&= 3.47 - (-0.02) &&\text{two minus signs make a plus} \\
&= 3.49 \text{ mm}
\end{aligned}$$

This earns (1 mark). So $d = \mathbf{3.490 \pm 0.007 \text{ mm}}$ (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]].

</details>

## Question 2

### (a) A trolley on a slope
<!-- q: open id="f97412dc" marks="9" -->

A trolley starts from rest and rolls down a slope. The law is $s = \frac12at^2$.

| $t$ (s) | 1.0 | 1.5 | 2.0 | 2.5 | 3.0 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $s$ (m) | 0.41 | 0.89 | 1.60 | 2.52 | 3.60 |

(i) What shape would a graph of $s$ against $t$ have? (ii) Plot a graph that is a straight line. (iii) Find the acceleration $a$. (9 marks)

<details><summary>Solution</summary>

**(i)** A curve that gets steeper, because $s$ grows with the square of $t$ (1 mark).

**(ii)** Plot $s$ against $t^2$. The slope is $\frac12a$ (2 marks).

| $t^2$ (s²) | 1.00 | 2.25 | 4.00 | 6.25 | 9.00 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $s$ (m) | 0.41 | 0.89 | 1.60 | 2.52 | 3.60 |

The table earns (1 mark), and the graph earns (2 marks).

![Distance against time squared: a straight line from the origin to (9 s², 3.6 m).](../../physics/images/phy107-m1-trolley.svg)

**(iii)**

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{3.6 - 0}{9 - 0} &&\text{divide} \\
&= 0.4 \text{ m/s}^2
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
m &= \tfrac12a &&\text{multiply both sides by 2} \\
a &= 2m &&\text{put } m \text{ in} \\
&= 2 \times 0.4 &&\text{multiply} \\
&= \mathbf{0.8 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Marking a bad graph
<!-- q: open id="858af233" marks="6" -->

A student's graph has these faults. For each one, say what is wrong with it and what should be done. (i) The points are joined one to the next. (ii) Each big square is worth 3 units. (iii) The slope is found from the first two readings in the table. (iv) The slope is written as "4.2". (v) The points fill only one corner of the paper. (vi) The line is forced through the origin, although the points miss it. (6 marks)

<details><summary>Solution</summary>

1. Joining the dots draws the random errors. Draw **one straight best line**, with points on both sides of it (1 mark).
2. Thirds are hard to read. Use steps of **1, 2 or 5** (1 mark).
3. Single readings carry their own errors. Use two points **on the line, far apart** (1 mark).
4. A slope has a **unit**: that of $y$ divided by that of $x$ (1 mark).
5. A small graph can't be read well. Choose a scale that **fills more than half** of the paper (1 mark).
6. If the points miss the origin, there may be a zero error or a real **intercept**. Let the points decide (1 mark).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

## Question 3

### (a) Milliamperes
<!-- q: open id="0984e33d" marks="8" -->

(i) Draw a circuit to find the resistance of a resistor, with a way to change the current. (ii) Find the resistance from these readings, using a graph. (iii) Why should an ammeter have a very small resistance and a voltmeter a very large one? (8 marks)

| $V$ (V) | 0 | 1.5 | 3.0 | 4.5 | 6.0 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $I$ (mA) | 0 | 10.2 | 19.8 | 30.0 | 40.1 |

<details><summary>Solution</summary>

**(i)**

![A battery, a variable resistor, an ammeter and R in one loop, with the voltmeter across R.](../../physics/images/mock-circuit.svg)

**What to check in your drawing** (2 marks): the ammeter is in series; the voltmeter is across $R$; the variable resistor is in the loop.

**(ii)** Divide the milliamperes by 1000 to get amperes, and plot $V$ against $I$ (2 marks).

![Voltage against current: a straight line from the origin to (0.040 A, 6.0 V).](../../physics/images/phy107-m1-ohm.svg)

$$\begin{aligned}
R &= \frac{V_2 - V_1}{I_2 - I_1} &&\text{put two points on the line in} \\
&= \frac{6.0 - 0}{0.040 - 0} &&\text{divide} \\
&= \mathbf{150\ \Omega}
\end{aligned}$$

This earns (2 marks).

**(iii)** The current passes through the ammeter, so a small resistance hardly changes it (1 mark). The voltmeter sits beside the part, so a large resistance keeps the current from going through the meter instead (1 mark).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Spreading a wave
<!-- q: open id="9dcc715b" marks="7" -->

The screen is set to 5 V/div and 4 ms/div. Find (i) the peak and the RMS voltage, (ii) the frequency. (iii) The time base is now changed to 2 ms/div. How many divisions does one cycle take? Draw what you see. (7 marks)

![A sine wave with a peak of 2 divisions and a cycle of 2.5 divisions.](../../physics/images/phy107-m1-scope.svg)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
V_0 &= \text{divisions up} \times \text{volts per division} &&\text{put the values in} \\
&= 2 \times 5 &&\text{multiply} \\
&= \mathbf{10 \text{ V}}
\end{aligned}$$

This earns (1 mark). $V_{\text{rms}} = \dfrac{V_0}{\sqrt2} = \dfrac{10}{\sqrt2} = \mathbf{7.1 \text{ V}}$ (1 mark).

**(ii)** Four cycles fill the 10 divisions, so one takes 2.5 divisions, and $T = 2.5 \times 4 = 10$ ms (1 mark).

$$\begin{aligned}
f &= \frac1T &&\text{put } T \text{ in seconds in} \\
&= \frac{1}{0.010} &&\text{divide} \\
&= \mathbf{100 \text{ Hz}}
\end{aligned}$$

This earns (1 mark).

**(iii)** The signal hasn't changed: one cycle still takes 10 ms. $\dfrac{10}{2} = 5$, so it takes $\mathbf{5 \text{ divisions}}$ (1 mark).

![The same wave with the same height, but now one cycle is 5 divisions long.](../../physics/images/phy107-m1-scope2.svg)

**What to check in your drawing** (2 marks): the height is still 2 divisions; two full cycles fill the screen.

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

## Question 4

### (a) A spring, still and moving
<!-- q: open id="00c6574b" marks="9" -->

Loads are hung on a spring.

| Load (N) | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Extension (cm) | 4.1 | 7.9 | 12.0 | 16.1 | 20.0 |

(i) Find the stiffness $k$ in N/m from a graph. (ii) A 0.40 kg mass now oscillates on the spring. Predict the time for 20 oscillations from $T = 2\pi\sqrt{\dfrac mk}$. (iii) The measured time is a little longer. Suggest why. (9 marks)

<details><summary>Solution</summary>

**(i)** The graph earns (2 marks).

![Extension against load: a straight line from the origin to (5 N, 20 cm).](../../physics/images/phy107-m1-hooke.svg)

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{20 - 0}{5 - 0} &&\text{divide} \\
&= 4 \text{ cm/N}
\end{aligned}$$

This earns (1 mark). In metres, that is 0.04 m/N. The stiffness is load over extension, the slope upside down:

$$\begin{aligned}
k &= \frac{1}{\text{slope}} &&\text{put the slope in} \\
&= \frac{1}{0.04} &&\text{divide} \\
&= \mathbf{25 \text{ N/m}}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
T &= 2\pi\sqrt{\frac mk} &&\text{put the values in} \\
&= 2\pi\sqrt{\frac{0.40}{25}} &&\text{divide} \\
&= 2\pi\sqrt{0.016} &&\text{work it out} \\
&= 0.795 \text{ s}
\end{aligned}$$

This earns (2 marks). For 20: $20 \times 0.795 = \mathbf{15.9 \text{ s}}$ (1 mark).

**(iii)** The spring has mass too, and it also has to move, so the real period is a little longer (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Three masses
<!-- q: open id="f44d9483" marks="6" -->

A metre rule is pivoted at its centre of gravity, the 50 cm mark. A 50 g mass hangs at 10 cm and a 100 g mass at 30 cm. What mass at 90 cm keeps the rule level? State the principle that you use. (6 marks)

<details><summary>Solution</summary>

**Principle of moments:** for a balanced body, the sum of the clockwise moments about any point equals the sum of the anticlockwise moments about that point (2 marks).

The distances from the pivot are 40 cm, 20 cm and 40 cm (1 mark).

$$\begin{aligned}
\text{Clockwise moment} &= \text{anticlockwise moments} &&\text{put the values in} \\
X \times 40 &= 50 \times 40 + 100 \times 20 &&\text{multiply} \\
40X &= 2000 + 2000 &&\text{add} \\
40X &= 4000 &&\text{divide both sides by 40} \\
X &= \mathbf{100 \text{ g}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

## Question 5

### (a) What is resonance?
<!-- q: open id="7eeab9cf" marks="7" -->

(i) Explain resonance with one useful example and one dangerous one. (ii) In a tube closed at the bottom, the shortest resonating length is 19.0 cm and the end correction is 1.0 cm. The speed of sound is 340 m/s. Find the frequency of the fork. (7 marks)

<details><summary>Solution</summary>

**(i)** Every body that can vibrate has a natural frequency. When it is driven at that frequency, each push arrives at the right moment, and a very large vibration builds up. That is resonance (2 marks). Useful: a radio is tuned until its circuit resonates with one station (1 mark). Dangerous: soldiers who march in step on a light bridge can make it swing badly (1 mark).

**(ii)** The shortest length and the end correction together hold a quarter of a wave:

$$\begin{aligned}
\frac\lambda4 &= l_1 + c &&\text{multiply both sides by 4} \\
\lambda &= 4(l_1 + c) &&\text{put the values in, in metres} \\
&= 4(0.190 + 0.010) &&\text{add, then multiply} \\
&= 0.80 \text{ m}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
f &= \frac v\lambda &&\text{put the values in} \\
&= \frac{340}{0.80} &&\text{divide} \\
&= \mathbf{425 \text{ Hz}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

### (b) An unknown liquid
<!-- q: open id="9b4141d6" marks="8" -->

A 0.50 kg copper block at 90 °C is put into 0.25 kg of a liquid at 20 °C. The liquid is in a 0.10 kg copper calorimeter. The final temperature is 40 °C. (i) Find the specific heat capacity of the liquid. (Copper: 400 J/kg °C.) (ii) Give two precautions, with reasons. (8 marks)

<details><summary>Solution</summary>

**(i)** The block cools by 50 °C. The liquid and the cup warm by 20 °C (1 mark).

$$\begin{aligned}
\text{Heat lost} &= \text{heat gained} &&\text{put the values in} \\
0.50 \times 400 \times 50 &= 0.25 \times c \times 20 + 0.10 \times 400 \times 20 &&\text{multiply} \\
10\,000 &= 5c + 800 &&\text{subtract 800 from both sides} \\
9200 &= 5c &&\text{divide both sides by 5} \\
c &= \mathbf{1840 \text{ J/kg °C}}
\end{aligned}$$

The equation earns (2 marks), the cup's share earns (1 mark), and the answer earns (2 marks).

**(ii)** Any two (2 marks): move the block quickly, so that it doesn't cool on the way; wrap and cover the calorimeter, so that heat doesn't escape; stir, so that the whole liquid has one temperature; record the highest temperature, because after that it only falls.

**Revise:** [[physics/26-lab-work-3-heat|Lab Work 3]].

</details>

## Question 6

### (a) Dense glass
<!-- q: open id="24cd45a3" marks="8" -->

Rays of light enter a glass block.

| $i$ | 20° | 30° | 40° | 50° | 60° |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $r$ | 12.5° | 18° | 23.5° | 28.5° | 33° |

(i) Find the refractive index from a graph. (ii) How do you trace the ray through the block with four pins? (8 marks)

<details><summary>Solution</summary>

**(i)** Plot $\sin i$ against $\sin r$. By Snell's law, the slope is $n$.

| $\sin i$ | 0.342 | 0.500 | 0.643 | 0.766 | 0.866 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $\sin r$ | 0.216 | 0.309 | 0.399 | 0.477 | 0.545 |

The table earns (2 marks), and the graph earns (2 marks).

![sin i against sin r: a straight line from the origin to (0.50, 0.80).](../../physics/images/phy107-m1-snell.svg)

$$\begin{aligned}
n &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{0.80 - 0}{0.50 - 0} &&\text{divide} \\
&= \mathbf{1.6}
\end{aligned}$$

This earns (2 marks).

**(ii)** Draw round the block. Stand two pins in a slanting line on one side (1 mark). Look through the other side, and place two more pins so that all four seem to be in one line. Take the block away and join the marks (1 mark).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) How long will it take?
<!-- q: open id="fff03b31" marks="7" -->

A steel ball of radius 1.0 mm is dropped into oil of viscosity 0.80 Pa s. (i) Find its terminal velocity from $v = \dfrac{2r^2g(\rho_s - \rho_l)}{9\eta}$, with $\rho_s = 7800$ kg/m³, $\rho_l = 900$ kg/m³ and $g = 9.8$ m/s². (ii) How long does it take to fall 0.25 m at that speed? (iii) A second ball has twice the radius. How many times faster does it fall? (iv) What happens if the oil gets warmer? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
v &= \frac{2r^2g(\rho_s - \rho_l)}{9\eta} &&\text{put the values in} \\
&= \frac{2 \times 0.001^2 \times 9.8 \times 6900}{9 \times 0.80} &&\text{multiply the top and the bottom} \\
&= \frac{0.1352}{7.2} &&\text{divide} \\
&= \mathbf{0.0188 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)**

$$\begin{aligned}
\text{time} &= \frac{\text{distance}}{\text{speed}} &&\text{put the values in} \\
&= \frac{0.25}{0.0188} &&\text{divide} \\
&= \mathbf{13.3 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $v$ is proportional to $r^2$, and $2^2 = 4$, so it falls **4 times** faster (1 mark).

**(iv)** Warm oil is less viscous, so the ball falls faster. This is why the temperature must be recorded (1 mark).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]].

</details>

## About this mock exam

We hold no past paper for PHY 107, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The real course is examined mostly in the lab; this paper tests the same skills with readings that are given to you. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_practical_mocks.py`.
