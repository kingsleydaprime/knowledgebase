---
id: 6089d73a-8db4-4dfa-a71e-a9c876364306
kind: exam
minutes: 120
choose: 4
---

# PHY 107 Mock Exam 2

This mock covers all of PHY 107 again, with fresh questions: the area of a plate, how many readings you need, the brightness of a lamp, a multimeter, two signals, friction with an unknown block, a careless pendulum, a tube, a heated metal, a lens and four glass balls. Sit it closed book, on paper, in one go. You need a calculator, a ruler and graph paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A metal plate
<!-- q: open id="22c187d3" marks="8" -->

A plate is $12.0 \pm 0.1$ cm long and $8.0 \pm 0.1$ cm wide. Find, with their maximum errors, (i) its area and (ii) its perimeter, the distance all the way round. (iii) Which one is known better, as a percentage? (8 marks)

<details><summary>Solution</summary>

**(i)** Area $= 12.0 \times 8.0 = 96$ cm² (1 mark). The percentage errors are $\dfrac{0.1}{12.0} = 0.83\%$ and $\dfrac{0.1}{8.0} = 1.25\%$ (1 mark).

$$\begin{aligned}
\frac{\Delta A}{A} &= \frac{\Delta l}{l} + \frac{\Delta w}{w} &&\text{put the percentages in} \\
&= 0.83\% + 1.25\% &&\text{add} \\
&= 2.08\%
\end{aligned}$$

This earns (1 mark). $2.08\%$ of 96 is 2.0, so $A = \mathbf{96 \pm 2 \text{ cm}^2}$ (1 mark).

**(ii)** Perimeter $= 2(12.0 + 8.0) = 40.0$ cm (1 mark). Here the sides are **added**, so add the absolute errors:

$$\begin{aligned}
\Delta p &= 2(\Delta l + \Delta w) &&\text{put the errors in} \\
&= 2(0.1 + 0.1) &&\text{work it out} \\
&= 0.4 \text{ cm}
\end{aligned}$$

So $p = \mathbf{40.0 \pm 0.4 \text{ cm}}$ (2 marks).

**(iii)** The perimeter: $\dfrac{0.4}{40.0} = 1\%$, against 2.08% for the area (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

</details>

### (b) How many readings?
<!-- q: open id="a065d53b" marks="7" -->

Repeated weighings of a sample have a mean of 50.0 g and a standard deviation of 0.6 g. (i) Find the standard error of the mean of 9 weighings. (ii) How many weighings are needed for a standard error of 0.1 g? (iii) Between which two values do about 95% of single weighings fall? (iv) Name one kind of error that more weighings will not remove. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
s_m &= \frac{s}{\sqrt n} &&\text{put the values in} \\
&= \frac{0.6}{\sqrt9} &&\text{work it out} \\
&= \mathbf{0.2 \text{ g}}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
n &= \left(\frac{s}{s_m}\right)^2 &&\text{put the values in} \\
&= \left(\frac{0.6}{0.1}\right)^2 &&\text{divide, then square} \\
&= \mathbf{36}
\end{aligned}$$

This earns (2 marks).

**(iii)** 95% lie within $2\sigma = 1.2$ g of the mean, so between **48.8 g** and **51.2 g** (2 marks).

**(iv)** A systematic error, such as a zero error of the balance (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]].

</details>

## Question 2

### (a) A lamp far away
<!-- q: open id="b0b669af" marks="9" -->

The brightness $B$ of a small lamp is measured at different distances $d$. The law is thought to be $B = \dfrac{k}{d^2}$.

| $d$ (m) | 0.20 | 0.25 | 0.40 | 0.50 |
| :--- | :-: | :-: | :-: | :-: |
| $B$ (lux) | 498 | 322 | 124 | 81 |

(i) What should be plotted? (ii) Draw the graph. Does it support the law? (iii) Find $k$, and the brightness at 1 m. (9 marks)

<details><summary>Solution</summary>

**(i)** $B = k \times \dfrac{1}{d^2}$, so plot $B$ against $\dfrac{1}{d^2}$. The slope is $k$ (1 mark).

**(ii)** The table earns (2 marks), and the graph earns (2 marks).

| $\frac{1}{d^2}$ (per m²) | 25 | 16 | 6.25 | 4 |
| :--- | :-: | :-: | :-: | :-: |
| $B$ (lux) | 498 | 322 | 124 | 81 |

![Brightness against 1/d²: a straight line from the origin to (25, 500).](../../physics/images/phy107-m2-light.svg)

Yes: the points lie on a straight line through the origin, so $B$ is directly proportional to $\dfrac{1}{d^2}$ (1 mark).

**(iii)**

$$\begin{aligned}
k &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{500 - 0}{25 - 0} &&\text{divide} \\
&= \mathbf{20 \text{ lux m}^2}
\end{aligned}$$

This earns (2 marks). At 1 m, $\dfrac{1}{d^2} = 1$, so $B = \mathbf{20 \text{ lux}}$ (1 mark).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) Speed against time
<!-- q: open id="741d66f1" marks="6" -->

The best line of a cyclist's speed (in m/s) against time (in s) passes through $(0, 2)$ and $(6, 11)$. Find (i) the slope with its unit, and say what it means, (ii) the intercept, and say what it means, (iii) the speed at 5 s. (iv) Why should you not use this line to find the speed at 60 s? (6 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the points in} \\
&= \frac{11 - 2}{6 - 0} &&\text{work it out} \\
&= \mathbf{1.5 \text{ m/s}^2}
\end{aligned}$$

It is the acceleration: the speed grows by 1.5 m/s every second (2 marks).

**(ii)** $\mathbf{2 \text{ m/s}}$, the speed at the moment the clock started (1 mark).

**(iii)**

$$\begin{aligned}
v &= mt + c &&\text{put the values in} \\
&= 1.5 \times 5 + 2 &&\text{multiply, then add} \\
&= \mathbf{9.5 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iv)** It is a long way beyond the readings. The line would say 92 m/s, which no cyclist can reach (1 mark).

**Revise:** [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

## Question 3

### (a) Using a multimeter
<!-- q: open id="d0153689" marks="7" -->

(i) How do you set and connect a multimeter to measure the current from a battery, the voltage of a lamp, and the resistance of a resistor? (ii) On the 50 mA range, a pointer stands at 4.5 on a scale of 0 to 5. The voltage across the resistor is 9.0 V. Find the current and the resistance. (7 marks)

<details><summary>Solution</summary>

**(i)** One mark each (3 marks):

- **Current:** DC amperes, highest range first, **in series** with the circuit.
- **Voltage:** volts, highest range first, **in parallel** with the lamp.
- **Resistance:** ohms, with the resistor taken out of the circuit or the power switched off, because the meter uses its own battery.

**(ii)**

$$\begin{aligned}
I &= \text{range} \times \frac{\text{divisions shown}}{\text{full scale}} &&\text{put the values in} \\
&= 50 \times \frac{4.5}{5} &&\text{work it out} \\
&= \mathbf{45 \text{ mA}}
\end{aligned}$$

This earns (2 marks). That is 0.045 A.

$$\begin{aligned}
R &= \frac VI &&\text{put the values in} \\
&= \frac{9.0}{0.045} &&\text{divide} \\
&= \mathbf{200\ \Omega}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

### (b) Two signals
<!-- q: open id="de8ddaf1" marks="8" -->

Two signals are shown at 1 V/div and 1 ms/div. Find (i) the peak-to-peak voltage of each, (ii) their frequency, (iii) the phase difference, and say which one is ahead. (iv) The picture will not stand still. Which control do you use? (8 marks)

![Two sine waves. P has a peak of 3 divisions, Q has a peak of 1.5, and both have a cycle of 4 divisions. Q is 1 division later.](../../physics/images/phy107-m2-scope.svg)

<details><summary>Solution</summary>

**(i)** Peak to peak is twice the peak. For $P$: $2 \times 3 \times 1 = \mathbf{6 \text{ V}}$. For $Q$: $2 \times 1.5 \times 1 = \mathbf{3 \text{ V}}$ (2 marks).

**(ii)** One cycle is 4 divisions, so $T = 4 \times 1 = 4$ ms $= 0.004$ s (1 mark).

$$\begin{aligned}
f &= \frac1T &&\text{put } T \text{ in} \\
&= \frac{1}{0.004} &&\text{divide} \\
&= \mathbf{250 \text{ Hz}}
\end{aligned}$$

This earns (1 mark).

**(iii)**

$$\begin{aligned}
\phi &= \frac{\text{divisions late}}{\text{divisions in one cycle}} \times 360° &&\text{put the values in} \\
&= \frac14 \times 360° &&\text{work it out} \\
&= \mathbf{90°}
\end{aligned}$$

This earns (2 marks). $P$ reaches each point first, so $P$ is ahead (1 mark).

**(iv)** The **trigger**, which starts every sweep at the same point of the wave (1 mark).

**Revise:** [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

</details>

## Question 4

### (a) A block of unknown weight
<!-- q: open id="97c4de7f" marks="8" -->

A block of weight $W$ is pulled at a steady speed with extra loads $L$ on top of it, so the friction is $F = \mu(W + L)$.

| $L$ (N) | 2 | 4 | 6 | 8 | 10 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $F$ (N) | 2.8 | 3.6 | 4.4 | 5.2 | 6.0 |

Plot $F$ against $L$, and find $\mu$ and $W$. (8 marks)

<details><summary>Solution</summary>

Open the bracket: $F = \mu L + \mu W$. The slope is $\mu$, and the intercept is $\mu W$ (2 marks). The graph earns (2 marks).

![Friction against added load. The line cuts the axis at 2 N and passes through (10 N, 6 N).](../../physics/images/phy107-m2-friction.svg)

$$\begin{aligned}
\mu &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{6 - 2}{10 - 0} &&\text{work it out} \\
&= \mathbf{0.4}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\mu W &= \text{intercept} &&\text{divide both sides by } \mu \\
W &= \frac{\text{intercept}}{\mu} &&\text{put the values in} \\
&= \frac{2}{0.4} &&\text{divide} \\
&= \mathbf{5 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

### (b) A careless pendulum
<!-- q: open id="99bbae93" marks="7" -->

A pendulum's true length is 0.80 m, and 20 swings take 36.0 s. (i) Find $g$. (ii) A student measures the length only to the **top** of the bob, and gets 0.79 m. What value of $g$ do they find? (iii) Is that a random or a systematic error? How would a graph of $T^2$ against $l$ protect them? (7 marks)

<details><summary>Solution</summary>

**(i)** $T = \dfrac{36.0}{20} = 1.80$ s (1 mark).

$$\begin{aligned}
g &= \frac{4\pi^2l}{T^2} &&\text{put the values in} \\
&= \frac{4\pi^2 \times 0.80}{1.80^2} &&\text{work it out} \\
&= \mathbf{9.75 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
g &= \frac{4\pi^2l}{T^2} &&\text{put 0.79 in} \\
&= \frac{4\pi^2 \times 0.79}{1.80^2} &&\text{work it out} \\
&= \mathbf{9.63 \text{ m/s}^2}
\end{aligned}$$

This earns (1 mark).

**(iii)** Systematic: every length is 1 cm too short (1 mark). On the graph, every point moves 1 cm to the left. The line has the same slope, so $g$ is still right, and only the intercept changes (2 marks).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

## Question 5

### (a) The third resonance
<!-- q: open id="ed564696" marks="8" -->

A 480 Hz fork makes a tube closed at one end resonate at 17.0 cm and again at 52.5 cm. Find (i) the speed of sound, (ii) the end correction, (iii) the length for the next resonance. (iv) Why is the first resonance length alone not enough? (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\lambda &= 2(l_2 - l_1) &&\text{put the lengths in, in metres} \\
&= 2(0.525 - 0.170) &&\text{subtract, then multiply} \\
&= 0.710 \text{ m}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 480 \times 0.710 &&\text{multiply} \\
&= \mathbf{341 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**(ii)**

$$\begin{aligned}
c &= \frac\lambda4 - l_1 &&\text{put the values in, in cm} \\
&= \frac{71.0}{4} - 17.0 &&\text{work it out} \\
&= \mathbf{0.75 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

**(iii)** Resonances are half a wavelength apart, and $\dfrac\lambda2 = 35.5$ cm. So the next is at $52.5 + 35.5 = \mathbf{88.0 \text{ cm}}$ (2 marks).

**(iv)** $l_1 + c = \dfrac\lambda4$ has two unknowns, $c$ and $\lambda$. The second length removes $c$ (1 mark).

**Revise:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

</details>

### (b) Heat that escapes
<!-- q: open id="b58e708a" marks="7" -->

A 40 W heater warms a 0.80 kg metal block by 39 °C in 300 s. (i) Find the specific heat capacity, assuming that no heat escapes. (ii) In fact, 10% of the heat escaped. What is the true value? (iii) State one thing that would reduce the escape. (7 marks)

<details><summary>Solution</summary>

**(i)** The heat supplied is $40 \times 300 = 12\,000$ J (1 mark).

$$\begin{aligned}
Q &= mc\,\Delta\theta &&\text{divide both sides by } m\,\Delta\theta \\
c &= \frac{Q}{m\,\Delta\theta} &&\text{put the values in} \\
&= \frac{12\,000}{0.80 \times 39} &&\text{work it out} \\
&= \mathbf{385 \text{ J/kg °C}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Only 90% went into the block: $0.90 \times 12\,000 = 10\,800$ J (1 mark).

$$\begin{aligned}
c &= \frac{Q}{m\,\Delta\theta} &&\text{put the values in} \\
&= \frac{10\,800}{0.80 \times 39} &&\text{work it out} \\
&= \mathbf{346 \text{ J/kg °C}}
\end{aligned}$$

This earns (1 mark).

**(iii)** Wrap the block in foam or cotton wool. Also accepted: start below room temperature and stop as far above it (1 mark).

**Revise:** [[physics/26-lab-work-3-heat|Lab Work 3]].

</details>

## Question 6

### (a) Three times as tall
<!-- q: open id="b4161b4f" marks="7" -->

An object 2.0 cm tall stands 16 cm from a converging lens, and its image on a screen is 6.0 cm tall. (i) Find the image distance and the focal length. (ii) Describe a quick way to estimate the focal length of a lens in a classroom, and say why it works. (7 marks)

<details><summary>Solution</summary>

**(i)** The magnification is $\dfrac{6.0}{2.0} = 3$ (1 mark).

$$\begin{aligned}
M &= \frac vu &&\text{multiply both sides by } u \\
v &= Mu &&\text{put the values in} \\
&= 3 \times 16 &&\text{multiply} \\
&= \mathbf{48 \text{ cm}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\frac1f &= \frac1u + \frac1v &&\text{put the values in} \\
&= \frac{1}{16} + \frac{1}{48} &&\text{use a common bottom} \\
&= \frac{3}{48} + \frac{1}{48} &&\text{add} \\
&= \frac{4}{48} &&\text{turn both sides upside down} \\
f &= \mathbf{12 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Hold the lens so that a far window or tree makes a sharp image on the wall, and measure from the lens to the wall (1 mark). For a far object, $\dfrac1u$ is almost 0, so $\dfrac1v = \dfrac1f$ and $v = f$ (1 mark).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]].

</details>

### (b) Glass balls in glycerine
<!-- q: open id="072fdaa2" marks="8" -->

Glass balls fall through glycerine at terminal velocity $v$.

| $r$ (mm) | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: |
| $v$ (m/s) | 0.0081 | 0.0179 | 0.0322 | 0.0499 |

The law is $v = \dfrac{2g(\rho_s - \rho_l)}{9\eta}\,r^2$, with $\rho_s - \rho_l = 1240$ kg/m³ and $g = 9.8$ m/s². Find $\eta$ from a graph. What does it tell you that the line passes through the origin and is straight? (8 marks)

<details><summary>Solution</summary>

Plot $v$ against $r^2$, with $r^2 = 4$, $9$, $16$ and $25$ mm² (1 mark). The graph earns (2 marks).

![Terminal speed against radius squared: a straight line from the origin to (25 mm², 0.050 m/s).](../../physics/images/phy107-m2-stokes.svg)

$25$ mm² is $25 \times 10^{-6}$ m² (1 mark).

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{0.050 - 0}{25 \times 10^{-6} - 0} &&\text{divide} \\
&= 2000
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\eta &= \frac{2g(\rho_s - \rho_l)}{9 \times \text{slope}} &&\text{put the values in} \\
&= \frac{2 \times 9.8 \times 1240}{9 \times 2000} &&\text{work it out} \\
&= \mathbf{1.35 \text{ Pa s}}
\end{aligned}$$

This earns (2 marks). The law holds, and every ball had reached its terminal velocity before it was timed (1 mark).

**Revise:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]], [[physics/03-errors-and-graphs|Errors and Graphs]].

</details>

## About this mock exam

We hold no past paper for PHY 107, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The real course is examined mostly in the lab; this paper tests the same skills with readings that are given to you. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_practical_mocks.py`.
