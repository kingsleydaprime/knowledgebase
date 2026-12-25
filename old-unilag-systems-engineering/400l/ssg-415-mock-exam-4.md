---
id: a0045c8e-19f5-4cdc-84bb-5f20289054e9
kind: exam
minutes: 120
choose: 4
---

# SSG 415 Mock Exam 4: Measurement and Signals

This is a practice paper in the style of the 2025/2026 SSG 415 (Mechatronics and Robotic Systems) exam. It tests the measurement half of the course outline, which the past papers leave out: open and closed loop, temperature, vibration, pressure, flow, strain, amplifiers, sampling and block diagrams. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Questions 1 and 2, and any two of Questions 3 to 6**, four questions in all. Questions 1 and 2 carry 20 marks each and the others 15 each, so the paper is out of 70 marks. Time allowed: **2 hours**, about 35 minutes for each of the first two questions and 25 minutes for each of the others. The app counts your best four questions, so make sure Questions 1 and 2 are among them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Filling a tank, open loop and closed loop
<!-- q: sketch id="4dbe048f" marks="4" -->

A pump fills a rooftop water tank. Draw a block diagram of an open-loop way and a closed-loop way of keeping the tank full, and explain the difference. (4 marks)

<details><summary>Solution</summary>

**The diagrams (2 marks, 1 each):**

![Top, open loop: a timer drives the pump, the pump fills the tank, and nothing comes back. Bottom, closed loop: the wanted level meets a summing point, the error goes to the controller, then the pump, then the tank, and a level sensor feeds the measured level back to the summing point with a minus sign](../../mechatronics/images/ssg415-m4-loops.svg)

**The difference (2 marks).** The open loop runs the pump for a fixed time and never checks the level. If people use more water than usual, the tank ends up low, and the system doesn't know. The closed loop **measures** the level, **compares** it with the wanted level, and **corrects** the difference, so it copes with changes in use.

**What to check in your drawing:**

- The open loop has no arrow going back.
- The closed loop has a sensor in the return path.
- The measured level meets the wanted level at a summing point, with a minus sign.

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is]].

</details>

### (b) The measurement system of an incubator
<!-- q: sketch id="0a4c8cd4" marks="4" -->

With the aid of a diagram, describe the parts of a mechatronic measurement system, using a chick incubator held at a set temperature as your example. (4 marks)

<details><summary>Solution</summary>

**The diagram (2 marks):**

![A mechatronic measurement system: the source feeds a sensor, then signal conditioning, then a display, while a feedback sensor and controller act back on the source](../../mechatronics/images/mecha-measurement-loop.svg)

**The parts in the incubator (2 marks):**

1. **Source:** the warm air, whose temperature is being measured.
2. **Sensor:** a thermistor, which turns temperature into resistance.
3. **Signal conditioning:** a divider and an amplifier, which turn the resistance into a clean voltage.
4. **Display:** a screen that shows the temperature.
5. **Controller with feedback:** it compares the reading with the set temperature and switches the heater.

**What to check in your drawing:**

- The order is source, sensor, signal conditioning, display.
- A feedback path goes through the controller and back to the source.

**Revise:** [[mechatronics/05-sensors-and-transducers|Sensors and Transducers]].

</details>

### (c) Which sensor is accurate, and which is precise?
<!-- q: open id="bc5e0e44" marks="4" -->

A water bath is truly at 25.0 °C. Two sensors each read it five times:

| Reading | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Sensor P | 25.9 | 26.0 | 26.1 | 26.0 | 26.0 |
| Sensor Q | 24.2 | 25.9 | 25.1 | 24.4 | 25.4 |

Find the mean and the spread (largest minus smallest) of each sensor. Say which one is more accurate and which is more precise, and which one can be corrected by calibration. (4 marks)

<details><summary>Solution</summary>

**Means and spreads (2 marks):**

| Sensor | Mean | Spread |
| --- | --- | --- |
| P | $130.0/5 = \mathbf{26.0}$ °C | $26.1 - 25.9 = \mathbf{0.2}$ °C |
| Q | $125.0/5 = \mathbf{25.0}$ °C | $25.9 - 24.2 = \mathbf{1.7}$ °C |

**Comparison (1 mark).** P is more **precise**, because its readings are close together, but it always reads about 1 °C high. Q is more **accurate on average**, but any single reading can be far off.

**Calibration (1 mark)** can correct **P**: its error is steady, so subtract 1.0 °C. Q's scatter is random, so no fixed correction removes it.

**Revise:** [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]].

</details>

### (d) Sensitivity of a level sensor
<!-- q: open id="ce890cd5" marks="3" -->

A level sensor gives 0.6 V at 10 cm and 3.0 V at 90 cm. Find its sensitivity, and the output change when the level rises by 25 cm. (3 marks)

<details><summary>Solution</summary>

**Sensitivity (2 marks):**

$$\begin{aligned}
S &= \frac{\Delta\,\text{output}}{\Delta\,\text{input}} &&\text{put the values in} \\
S &= \frac{3.0 - 0.6}{90 - 10} &&\text{subtract} \\
S &= \frac{2.4}{80} &&\text{divide} \\
S &= \mathbf{0.03\ V/cm}
\end{aligned}$$

**Output change (1 mark):**

$$\begin{aligned}
\Delta V &= S \times \Delta h &&\text{put the values in} \\
\Delta V &= 0.03 \times 25 &&\text{multiply} \\
\Delta V &= \mathbf{0.75\ V}
\end{aligned}$$

**Revise:** [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]].

</details>

### (e) Three temperature sensors
<!-- q: open id="8b9fbf6e" marks="3" -->

Compare a thermocouple, a resistance thermometer (Pt100) and a thermistor: say what each one produces when it gets hotter, and give one strength of each. (3 marks)

<details><summary>Solution</summary>

One mark each **(3 marks)**:

| Sensor | When it gets hotter | Strength |
| --- | --- | --- |
| Thermocouple | its **voltage** rises with the difference between its two junctions | works at very high temperatures and needs no supply |
| Pt100 | its **resistance rises** steadily, from 100 Ω at 0 °C | accurate, and almost a straight line |
| Thermistor (NTC) | its **resistance falls** steeply | very sensitive over a small range |

**Revise:** [[mechatronics/09-measuring-temperature|Measuring Temperature]].

</details>

### (f) What aliasing is
<!-- q: open id="43fa58a2" marks="2" -->

Define aliasing, and state the rule that prevents it. (2 marks)

<details><summary>Solution</summary>

**Aliasing is when a signal is sampled too slowly, so a high frequency shows up as a lower frequency that was never there (1 mark).** It is why a car's wheels can seem to turn backwards in a video.

**The rule (1 mark):** sample at more than twice the highest frequency in the signal, $f_s > 2f_{max}$.

**Revise:** [[digital-signal-processing/02-sampling-and-aliasing|Sampling and Aliasing]].

</details>

## Question 2

The speed of a conveyor belt is controlled like this. The wanted speed $R(s)$ meets the first summing point, where the measured speed $C(s)$ is subtracted. The result goes through an amplifier of gain 4 to a second summing point, then through the motor, $\dfrac{1}{s + 2}$. The motor's output is fed back through a gain of 3 and subtracted at the second summing point. It also goes on through the belt, $\dfrac{1}{s + 1}$, which gives the belt speed $C(s)$.

### (a) The block diagram
<!-- q: sketch id="cc8142db" marks="5" -->

Draw the block diagram of the system. (5 marks)

<details><summary>Solution</summary>

![Block diagram: R meets a summing point, then the block 4, then a second summing point, then the block 1/(s + 2), then the block 1/(s + 1), then C. A block 3 feeds the motor's output back to the second summing point with a minus sign. C is fed back to the first summing point with a minus sign](../../mechatronics/images/ssg415-m4-belt.svg)

Two marks for the forward path, two for the inner loop and one for the outer loop **(5 marks)**.

**What to check in your drawing:**

- The forward path runs 4, then $1/(s+2)$, then $1/(s+1)$.
- The block 3 takes its signal **between** the motor and the belt, not from $C$.
- The inner loop returns to the second summing point and the outer loop to the first, both with minus signs.

**Revise:** [[mechatronics/17-block-diagram-reduction|Block Diagram Reduction]].

</details>

### (b) Reduce it to one block
<!-- q: open id="0cd63f62" marks="8" -->

Reduce the block diagram and find $\dfrac{C(s)}{R(s)}$. (8 marks)

<details><summary>Solution</summary>

Start with the innermost loop. A forward block $G$ with negative feedback $H$ becomes $\dfrac{G}{1 + GH}$.

**The inner loop (3 marks):**

$$\begin{aligned}
G_i &= \frac{G}{1 + GH} &&\text{put in } G = \frac{1}{s + 2},\ H = 3 \\
G_i &= \frac{\frac{1}{s + 2}}{1 + \frac{3}{s + 2}} &&\text{multiply top and bottom by } (s + 2) \\
G_i &= \frac{1}{s + 2 + 3} &&\text{add} \\
G_i &= \mathbf{\frac{1}{s + 5}}
\end{aligned}$$

**The blocks in series (2 marks):**

$$\begin{aligned}
G_f &= 4 \times G_i \times \frac{1}{s + 1} &&\text{put in } G_i \\
G_f &= 4 \times \frac{1}{s + 5} \times \frac{1}{s + 1} &&\text{multiply} \\
G_f &= \mathbf{\frac{4}{(s + 5)(s + 1)}}
\end{aligned}$$

**The outer loop, with $H = 1$ (3 marks):**

$$\begin{aligned}
\frac{C}{R} &= \frac{G_f}{1 + G_f} &&\text{put in } G_f \text{, then multiply top and bottom by } (s + 5)(s + 1) \\
\frac{C}{R} &= \frac{4}{(s + 5)(s + 1) + 4} &&\text{open the brackets} \\
\frac{C}{R} &= \frac{4}{s^2 + 6s + 5 + 4} &&\text{add} \\
\frac{C}{R} &= \mathbf{\frac{4}{s^2 + 6s + 9}}
\end{aligned}$$

![The reduction in three stages: the inner loop becomes 1/(s + 5), then the series blocks become 4/((s + 5)(s + 1)), then the outer loop closes to 4/(s squared + 6s + 9)](../../mechatronics/images/ssg415-m4-reduced.svg)

**Revise:** [[mechatronics/17-block-diagram-reduction|Block Diagram Reduction]].

</details>

### (c) Where the belt speed settles
<!-- q: open id="365c172b" marks="4" -->

The wanted speed is stepped to 0.9 m/s and held. Find the speed at which the belt settles, and the steady error. (4 marks)

<details><summary>Solution</summary>

At steady state nothing is changing, so put $s = 0$ in the transfer function.

**The settled speed (3 marks):**

$$\begin{aligned}
C &= \frac{4}{s^2 + 6s + 9} \times R &&\text{put in } s = 0,\ R = 0.9 \\
C &= \frac{4}{9} \times 0.9 &&\text{multiply} \\
C &= \mathbf{0.4\ m/s}
\end{aligned}$$

**The error (1 mark):**

$$\begin{aligned}
e &= R - C &&\text{put the values in} \\
e &= 0.9 - 0.4 &&\text{subtract} \\
e &= \mathbf{0.5\ m/s}
\end{aligned}$$

This is a big error, because a gain of 4 is too small. More gain, or an integrator, would reduce it.

**Revise:** [[mechatronics/15-transfer-functions|Transfer Functions]], [[mechatronics/17-block-diagram-reduction|Block Diagram Reduction]].

</details>

### (d) What the inner loop does
<!-- q: open id="9f3246c8" marks="3" -->

Explain what the inner loop does to the motor's speed of response. (3 marks)

<details><summary>Solution</summary>

**Before and after (2 marks).** Alone, the motor is $\dfrac{1}{s + 2}$, with its pole at $s = -2$ and a time constant of $1/2 = 0.5$ s. With the inner loop it is $\dfrac{1}{s + 5}$, with its pole at $s = -5$ and a time constant of $1/5 = 0.2$ s.

**So (1 mark)** the motor answers 2.5 times faster. The price is a smaller output for the same input: its steady gain falls from $1/2$ to $1/5$.

**Revise:** [[mechatronics/17-block-diagram-reduction|Block Diagram Reduction]], [[mechatronics/15-transfer-functions|Transfer Functions]].

</details>

## Question 3

### (a) A Pt100 in a cold-water tank
<!-- q: open id="3a943d99" marks="4" -->

A Pt100 follows $R = 100(1 + 0.00385T)$, with $R$ in ohms and $T$ in °C. It measures 123.1 Ω. Find the temperature. (4 marks)

<details><summary>Solution</summary>

**(4 marks)**, one for each step after the formula:

$$\begin{aligned}
R &= 100(1 + 0.00385T) &&\text{put in } R = 123.1 \\
123.1 &= 100(1 + 0.00385T) &&\text{divide both sides by 100} \\
1.231 &= 1 + 0.00385T &&\text{subtract 1 from both sides} \\
0.231 &= 0.00385T &&\text{divide both sides by 0.00385} \\
T &= \mathbf{60\ ^\circ C}
\end{aligned}$$

**Revise:** [[mechatronics/09-measuring-temperature|Measuring Temperature]].

</details>

### (b) A thermocouple in an oven
<!-- q: open id="3df7e856" marks="5" -->

A thermocouple gives 41 µV for each °C of difference between its junctions. Its output is 4.92 mV, and its reference junction is at 30 °C. Find the oven's temperature. (5 marks)

<details><summary>Solution</summary>

**The difference (3 marks).** Change the units first: $4.92$ mV $= 4920$ µV.

$$\begin{aligned}
V &= S \times \Delta T &&\text{divide both sides by } S \\
\Delta T &= \frac{V}{S} &&\text{put the values in} \\
\Delta T &= \frac{4920}{41} &&\text{divide} \\
\Delta T &= \mathbf{120\ ^\circ C}
\end{aligned}$$

**The hot junction (2 marks):**

$$\begin{aligned}
T_{hot} &= T_{ref} + \Delta T &&\text{put the values in} \\
T_{hot} &= 30 + 120 &&\text{add} \\
T_{hot} &= \mathbf{150\ ^\circ C}
\end{aligned}$$

Stopping at 120 °C is the usual mistake. A thermocouple gives the **difference**, not the temperature.

**Revise:** [[mechatronics/09-measuring-temperature|Measuring Temperature]].

</details>

### (c) A thermistor in a divider
<!-- q: open id="da512622" marks="4" -->

A thermistor sits between a 5 V supply and an output point, and a fixed 10 kΩ resistor joins that point to ground. The output is 4 V. Find the thermistor's resistance. (4 marks)

<details><summary>Solution</summary>

$R_f$ is the fixed resistor and $R_t$ is the thermistor **(4 marks)**.

$$\begin{aligned}
V &= V_s \times \frac{R_f}{R_t + R_f} &&\text{put the values in} \\
4 &= 5 \times \frac{10}{R_t + 10} &&\text{multiply} \\
4 &= \frac{50}{R_t + 10} &&\text{multiply both sides by } (R_t + 10) \\
4(R_t + 10) &= 50 &&\text{divide both sides by 4} \\
R_t + 10 &= 12.5 &&\text{subtract 10 from both sides} \\
R_t &= \mathbf{2.5\ k\Omega}
\end{aligned}$$

**Revise:** [[mechatronics/09-measuring-temperature|Measuring Temperature]].

</details>

### (d) Choosing one for a furnace
<!-- q: open id="895d03c5" marks="2" -->

Which of the three sensors would you put in a furnace at 900 °C, and why? (2 marks)

<details><summary>Solution</summary>

A **thermocouple (1 mark)**. It is just two metal wires joined together, so it survives heat that would damage a thermistor or an ordinary Pt100, and it makes its own voltage **(1 mark)**. Its signal is only millivolts, so it needs an amplifier and a known reference temperature.

**Revise:** [[mechatronics/09-measuring-temperature|Measuring Temperature]].

</details>

## Question 4

### (a) Vibration on a generator
<!-- q: open id="0e2ba410" marks="5" -->

An accelerometer with a sensitivity of 200 mV/g is fixed to a generator. Its output is a sine wave with a peak of 0.9 V. Find the peak acceleration and the RMS acceleration, both in g. (5 marks)

<details><summary>Solution</summary>

**The peak (3 marks).** Change the units first: $0.9$ V $= 900$ mV.

$$\begin{aligned}
a &= \frac{V}{S} &&\text{put the values in} \\
a &= \frac{900}{200} &&\text{divide} \\
a &= \mathbf{4.5\ g}
\end{aligned}$$

**The RMS (2 marks):**

$$\begin{aligned}
a_{rms} &= \frac{a}{\sqrt2} &&\text{put the values in} \\
a_{rms} &= \frac{4.5}{1.4142} &&\text{divide} \\
a_{rms} &= \mathbf{3.18\ g}
\end{aligned}$$

**Revise:** [[mechatronics/10-measuring-vibration-and-acceleration|Measuring Vibration and Acceleration]].

</details>

### (b) Is the reading safe from resonance?
<!-- q: open id="3d86e461" marks="2" -->

The accelerometer's mounted resonance is 25 kHz. A signal should stay below one fifth of it. Can it measure a 3 kHz vibration properly? (2 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
f_{max} &= \frac{f_{res}}{5} &&\text{put the value in} \\
f_{max} &= \frac{25}{5} &&\text{divide} \\
f_{max} &= \mathbf{5\ kHz}
\end{aligned}$$

**(1 mark)** Since 3 kHz is below 5 kHz, **yes (1 mark)**. Near the resonance the sensor itself shakes, and the reading comes out too big.

**Revise:** [[mechatronics/10-measuring-vibration-and-acceleration|Measuring Vibration and Acceleration]].

</details>

### (c) Pressure from a bridge sensor
<!-- q: open id="75552195" marks="4" -->

A pressure sensor is rated 3 mV/V at 20 bar, and it is supplied with 10 V. Its output is 12 mV. Find the pressure. (4 marks)

<details><summary>Solution</summary>

**The output at full pressure (2 marks):**

$$\begin{aligned}
V_{full} &= \text{rating} \times V_s &&\text{put the values in} \\
V_{full} &= 3 \times 10 &&\text{multiply} \\
V_{full} &= \mathbf{30\ mV}
\end{aligned}$$

**The pressure (2 marks).** The output rises in proportion to the pressure:

$$\begin{aligned}
P &= \frac{V}{V_{full}} \times P_{full} &&\text{put the values in} \\
P &= \frac{12}{30} \times 20 &&\text{divide} \\
P &= 0.4 \times 20 &&\text{multiply} \\
P &= \mathbf{8\ bar}
\end{aligned}$$

**Revise:** [[mechatronics/11-measuring-pressure-and-flow|Measuring Pressure and Flow]].

</details>

### (d) Flow through an orifice
<!-- q: open id="551e24a1" marks="4" -->

The flow through an orifice plate is $Q = C_dA\sqrt{2\Delta p/\rho}$. It is 0.8 L/s when the pressure drop is 4 kPa. Find the flow when the pressure drop is 36 kPa, with everything else unchanged. (4 marks)

<details><summary>Solution</summary>

Only $\Delta p$ changes, so $Q$ is proportional to $\sqrt{\Delta p}$ **(1 mark)**. Compare the two flows **(3 marks)**:

$$\begin{aligned}
Q_2 &= Q_1\sqrt{\frac{\Delta p_2}{\Delta p_1}} &&\text{put the values in} \\
Q_2 &= 0.8\sqrt{\frac{36}{4}} &&\text{divide} \\
Q_2 &= 0.8\sqrt{9} &&\text{take the root} \\
Q_2 &= 0.8 \times 3 &&\text{multiply} \\
Q_2 &= \mathbf{2.4\ L/s}
\end{aligned}$$

Nine times the pressure drop gives only three times the flow.

**Revise:** [[mechatronics/11-measuring-pressure-and-flow|Measuring Pressure and Flow]].

</details>

## Question 5

### (a) Strain in a crane's cable
<!-- q: open id="f1ebd1a6" marks="3" -->

A steel cable 8 m long stretches by 4 mm when a crane lifts a load. Find the strain, and give it in microstrain. (3 marks)

<details><summary>Solution</summary>

**(3 marks)**. Use the same unit for both lengths: $8$ m $= 8000$ mm.

$$\begin{aligned}
\varepsilon &= \frac{\Delta L}{L} &&\text{put the values in} \\
\varepsilon &= \frac{4}{8000} &&\text{divide} \\
\varepsilon &= 0.0005 &&\text{multiply by } 10^6 \text{ for microstrain} \\
\varepsilon &= \mathbf{500\ \mu\varepsilon}
\end{aligned}$$

**Revise:** [[continuum-mechanics/09-strain-measures|Strain Measures]].

</details>

### (b) An amplifier for a small signal
<!-- q: sketch id="008958c7" marks="7" -->

A bridge sensor gives 0 to 50 mV, and the converter needs 0 to 5 V. Choose the gain, find $R_f$ for a non-inverting op-amp amplifier with $R_1 = 1$ kΩ, and draw the circuit. (7 marks)

<details><summary>Solution</summary>

**The gain (2 marks).** Change 5 V to 5000 mV:

$$\begin{aligned}
A &= \frac{V_{out}}{V_{in}} &&\text{put the values in} \\
A &= \frac{5000}{50} &&\text{divide} \\
A &= \mathbf{100}
\end{aligned}$$

**The feedback resistor (2 marks):**

$$\begin{aligned}
A &= 1 + \frac{R_f}{R_1} &&\text{subtract 1, then multiply both sides by } R_1 \\
R_f &= (A - 1)R_1 &&\text{put the values in} \\
R_f &= (100 - 1) \times 1 &&\text{multiply} \\
R_f &= \mathbf{99\ k\Omega}
\end{aligned}$$

**The circuit (3 marks):**

![Non-inverting amplifier: the sensor goes to the plus input. R1 = 1 kilohm joins the minus input to ground, and Rf = 99 kilohms joins the output back to the minus input. 50 mV in gives 5 V out](../../mechatronics/images/ssg415-m4-opamp.svg)

**What to check in your drawing:**

- The signal goes into the **plus** input.
- $R_f$ joins the output to the **minus** input.
- $R_1$ joins the minus input to ground.

**Revise:** [[mechatronics/21-analogue-signal-processing|Analogue Signal Processing]], [[control-theory/05-modelling-3|Operational Amplifiers]].

</details>

### (c) A filter for the noise
<!-- q: open id="7225a147" marks="3" -->

The amplified signal passes through a low-pass filter with $R = 8.2$ kΩ and $C = 2.2$ µF. Find its cut-off frequency. (3 marks)

<details><summary>Solution</summary>

**(3 marks)**

$$\begin{aligned}
f_c &= \frac{1}{2\pi RC} &&\text{put the values in} \\
f_c &= \frac{1}{2\pi \times 8200 \times 2.2 \times 10^{-6}} &&\text{multiply} \\
f_c &= \frac{1}{0.11335} &&\text{divide} \\
f_c &= \mathbf{8.82\ Hz}
\end{aligned}$$

**Revise:** [[mechatronics/21-analogue-signal-processing|Analogue Signal Processing]].

</details>

### (d) Will mains hum get through?
<!-- q: open id="f6a12ad8" marks="2" -->

The strain changes slowly, about once a second. Explain what the filter in part (c) does to the strain signal and to 50 Hz mains hum. (2 marks)

<details><summary>Solution</summary>

The strain signal is at about 1 Hz, far **below** 8.82 Hz, so it passes almost unchanged **(1 mark)**. The hum is at 50 Hz, far **above** 8.82 Hz, so it is made much smaller, but it isn't removed completely **(1 mark)**.

**Revise:** [[mechatronics/21-analogue-signal-processing|Analogue Signal Processing]].

</details>

## Question 6

### (a) The smallest step a converter can show
<!-- q: open id="f3c3718a" marks="4" -->

A temperature chain gives 50 mV for each °C, and feeds a 12-bit converter with a range of 0 to 5 V. Find the size of one step in millivolts and in °C. (4 marks)

<details><summary>Solution</summary>

**In millivolts (2 marks).** The range is 5000 mV:

$$\begin{aligned}
\Delta V &= \frac{\text{range}}{2^n - 1} &&\text{put the values in} \\
\Delta V &= \frac{5000}{4096 - 1} &&\text{subtract} \\
\Delta V &= \frac{5000}{4095} &&\text{divide} \\
\Delta V &= \mathbf{1.22\ mV}
\end{aligned}$$

**In degrees (2 marks):**

$$\begin{aligned}
\Delta T &= \frac{\Delta V}{S} &&\text{put the values in} \\
\Delta T &= \frac{1.22}{50} &&\text{divide} \\
\Delta T &= \mathbf{0.024\ ^\circ C}
\end{aligned}$$

Rounding to the nearest step like this is called **quantisation**.

**Revise:** [[mechatronics/12-designing-a-sensor-system|Designing a Sensor System]], [[hardware/02-digital-and-analog|Digital and Analog]].

</details>

### (b) A vibration that pretends to be slow
<!-- q: sketch id="efb11e40" marks="5" -->

A machine vibrates at 170 Hz, but the signal is sampled only 200 times a second. Find the frequency that the computer sees, and sketch the true wave, the samples and the false wave over 0.1 s. (5 marks)

<details><summary>Solution</summary>

**The check (1 mark).** Half the sampling rate is $200/2 = 100$ Hz. Since 170 Hz is above it, aliasing happens.

**The false frequency (2 marks).** The signal folds back from the sampling rate:

$$\begin{aligned}
f_a &= |f_s - f| &&\text{put the values in} \\
f_a &= |200 - 170| &&\text{subtract} \\
f_a &= \mathbf{30\ Hz}
\end{aligned}$$

**The sketch (2 marks):**

![A 170 Hz wave drawn over 0.1 seconds, sampled 200 times a second. The 21 sample points also lie exactly on a slower 30 Hz wave, so the computer sees 30 Hz](../../mechatronics/images/ssg415-m4-alias.svg)

**What to check in your drawing:**

- The true wave makes 17 cycles in 0.1 s, and the false one makes 3.
- The samples are evenly spaced, 5 ms apart.
- Every sample lies on **both** waves.

**Revise:** [[digital-signal-processing/02-sampling-and-aliasing|Sampling and Aliasing]].

</details>

### (c) How to prevent it
<!-- q: open id="095133e4" marks="2" -->

State two things that would prevent this aliasing. (2 marks)

<details><summary>Solution</summary>

One mark each **(2 marks)**:

1. **Sample faster:** more than $2 \times 170 = 340$ times a second, for example 1000.
2. **Put an anti-aliasing filter before the converter:** a low-pass filter that removes everything above half the sampling rate. It must come **before** sampling, because afterwards the false frequency looks exactly like a real one.

**Revise:** [[digital-signal-processing/02-sampling-and-aliasing|Sampling and Aliasing]].

</details>

### (d) The error budget
<!-- q: open id="7a31790d" marks="4" -->

The sensor's error is ±0.6 °C, the amplifier's is ±0.3 °C and the converter's is ±0.2 °C. They are independent. Find the total error, and say which part to improve first. (4 marks)

<details><summary>Solution</summary>

**The total (3 marks):**

$$\begin{aligned}
\delta &= \sqrt{\delta_1^2 + \delta_2^2 + \delta_3^2} &&\text{put the values in} \\
\delta &= \sqrt{0.6^2 + 0.3^2 + 0.2^2} &&\text{square} \\
\delta &= \sqrt{0.36 + 0.09 + 0.04} &&\text{add} \\
\delta &= \sqrt{0.49} &&\text{take the root} \\
\delta &= \mathbf{0.7\ ^\circ C}
\end{aligned}$$

**Improve the sensor first (1 mark).** It gives 0.36 of the 0.49 under the root. Even a perfect converter would only bring the total down to $\sqrt{0.45} = 0.67$ °C.

**Revise:** [[mechatronics/12-designing-a-sensor-system|Designing a Sensor System]], [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty]].

</details>

## About this mock exam

This paper is ours. It follows the 2025/2026 paper's format: two compulsory questions of 20 marks, then any two of four questions of 15 marks, in 2 hours. It covers topics in the course outline that the four past papers don't ask. Every number is checked in `scripts/diagrams/ssg415_mocks.py`, which also draws the new pictures.
