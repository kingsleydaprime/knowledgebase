---
id: 546d93c1-5663-4961-a0ef-511b9fc2e93a
---

# Lab Work 1: Meters and the Oscilloscope

**A meter gives you one number for the electricity in a wire, and an oscilloscope draws you a picture of it.**

## Before you start
<!-- bite: 89bf4a62-a9dc-4667-a59a-8906b096d238 -->

- You can find a slope and its unit: [[physics/03-errors-and-graphs|Errors and Graphs]].
- You know the reading error of a scale: [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].

You need no electricity from before. We build it here.

**What you will be able to do after this lesson:**

1. Connect an ammeter and a voltmeter without burning them.
2. Read a meter that has several ranges.
3. Measure a resistance with a graph.
4. Read voltage, time and frequency from an oscilloscope.
5. Write up an experiment.

## What electrical measuring is
<!-- bite: 51fb9392-da5d-42fe-8dcf-27585b966bb3 -->

You can't see electricity. You see only what it does: a lamp shines, a pointer moves. So for electricity, the instrument is your eye. There are three things to measure.

Think of a water tank with a pipe. The height of the water **pushes**. The water **flows**. A narrow part of the pipe **resists** the flow.

![A water tank pushes water through a pipe with a narrow part. Push is like voltage, flow is like current, and the narrow part is like resistance.](images/lab-water.svg)

## Voltage, current and resistance
<!-- bite: 821407ed-9545-412c-a8c2-7653ed417542 -->

The push, the flow and the narrow part have electrical names.

1. **Voltage** ($V$), also known as **potential difference**: This is the push between two points. Its unit is the volt (V).
2. **Current** ($I$): This is how much electricity flows past a point each second. Its unit is the ampere (A). A thousandth of an ampere is a milliampere (mA).
3. **Resistance** ($R$): This is how hard it is for the current to pass. Its unit is the ohm (Ω).

> **Ohm's law: at a constant temperature, the current through a conductor is directly proportional to the voltage across it, $V = IR$.**

A **conductor** is anything that lets current pass, such as a copper wire. So the law says: double the push, and you double the flow.

**Where the picture stops working.** Cut a pipe, and the water pours out. Cut a wire, and the current simply stops, everywhere in the loop.

## Connecting the two meters
<!-- bite: 3f6e94bc-0b55-415a-a7c1-dd581309fd6a -->

To measure the flow, the flow must pass *through* the meter. To measure a push, you compare *two points*.

1. **Ammeter**: It measures current. Cut the circuit, and put it in the gap. This is called **in series**. Its own resistance is very small, so that it doesn't disturb the flow.
2. **Voltmeter**: It measures voltage. Touch it to the two ends of the part, without cutting anything. This is called **in parallel**. Its own resistance is very large, so that almost no current goes through it.

![A battery, a variable resistor, an ammeter and a resistor R in one loop. The voltmeter is connected across R.](images/lab-circuit.svg)

> **An ammeter is connected in series, and a voltmeter is connected in parallel.**

## Never swap the two meters
<!-- bite: da63020e-c599-4573-8808-06cf4264a16a -->

What if you put each one in the other's place? An ammeter straight across a battery is like a big open pipe: a huge current rushes through, and the fuse or the meter burns. Never do it.

## Reading a pointer meter
<!-- bite: d19fb5d6-cbff-40ab-84fb-ca5c55c798e6 -->

Many meters have one pointer and several **ranges**. The range is the largest value that the meter can show at that setting. You choose it with a knob or a socket.

$$\text{Reading} = \text{range} \times \frac{\text{divisions shown}}{\text{divisions in the full scale}}$$

## Four habits for a good reading
<!-- bite: f6ee28de-78eb-4384-b3c8-722c3439065c -->

A pointer meter is easy to misread, so do these every time:

- Start on the **biggest** range, so that a surprise can't bend the pointer. Then come down until the pointer is past the middle.
- Check that the pointer rests on 0 before you begin. If not, that is a zero error.
- Look from straight above. If you look from the side, the pointer seems to sit on another mark. This is called **parallax**.

![Three eyes look at one pointer. Only the eye straight above it reads the right mark.](images/lab-parallax.svg)

Good meters have a mirror behind the pointer. Move your head until the pointer hides its own reflection, and you are straight above.

## Worked example 1: one pointer, three ranges
<!-- bite: b828eb7d-c4c8-47e2-be1e-e1917d3f2942 -->

**The pointer of a voltmeter is at 3.2 on a scale marked 0 to 5. Each main division has 10 small ones. Find the voltage when the range is 5 V, 50 V and 0.5 V, and the reading error on the 5 V range.**

![A meter scale from 0 to 5, with a second row from 0 to 50. The pointer is at 3.2 on the first row, and 32 on the second.](images/lab-meter.svg)

$$\begin{aligned}
\text{Reading} &= \text{range} \times \frac{\text{divisions shown}}{\text{divisions in the full scale}} &&\text{put the values in} \\
&= 5 \times \frac{3.2}{5} &&\text{work it out} \\
&= \mathbf{3.2 \text{ V}}
\end{aligned}$$

On the other two, only the range changes:

- 50 V range: $50 \times \dfrac{3.2}{5} = \mathbf{32 \text{ V}}$
- 0.5 V range: $0.5 \times \dfrac{3.2}{5} = \mathbf{0.32 \text{ V}}$

On the 5 V range, one small division is $\frac{1}{10} = 0.1$ V. The reading error is half of it, so the voltage is $3.2 \pm 0.05$ V.

The same pointer, three different answers! Always write the range in your notebook before you write the reading.

## The multimeter
<!-- bite: 2adc0b56-61c1-48d3-82e1-f0c444b812b8 -->

A **multimeter** is one box that can be a voltmeter, an ammeter or an ohmmeter (a resistance meter). You turn a knob to choose. A digital one shows the number directly.

1. **V with a straight line** measures DC, direct current: the steady kind from a battery.
2. **V with a wave** measures AC, alternating current: the kind that keeps changing direction, as in a wall socket.
3. **A** or **mA** measures current. The red lead usually moves to a different socket, so check it.
4. **Ω** measures resistance. The meter pushes its own small current through the part. So take the part **out of the circuit**, or at least switch the power off, before you measure.

If the screen shows only a "1" or the letters `OL` (overload), the value is bigger than the range. Go up one range.

**Safety:** the wall socket in Nigeria is about 230 V, and it can kill. In this course you measure batteries and low-voltage supplies only.

## The experiment: finding a resistance
<!-- bite: 1dcc1d96-71cc-4d17-b174-318d5df39f74 -->

**Aim:** to find the resistance of a resistor with a graph.

**Method:**

1. Connect the battery, the switch, the variable resistor, the ammeter and the resistor $R$ in one loop. Connect the voltmeter across $R$.
2. Close the switch. Read $I$ and $V$ together.
3. Move the variable resistor to change the current. Read again. Get at least six pairs.
4. Open the switch between readings.
5. Plot $V$ against $I$. The slope is $R$, because $V = R \times I + 0$ has the shape $y = mx + c$.

**Precautions:** open the switch between readings, so that $R$ doesn't get hot (heat changes resistance). Avoid parallax. Check the zero of both meters. Clean and tighten the connections.

## Worked example 2: the resistance from the graph
<!-- bite: 23b952ee-d6b5-4043-ba00-4b276e96be97 -->

**These readings were taken. Find $R$.**

| $V$ (V) | 0 | 1.0 | 2.0 | 3.0 | 4.0 | 5.0 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| $I$ (mA) | 0 | 21 | 40 | 61 | 79 | 100 |

First change the milliamperes into amperes: divide by 1000. So 100 mA is 0.100 A.

![Voltage against current. The best line goes from the origin to (0.100 A, 5.0 V).](images/lab-ohm.svg)

$$\begin{aligned}
R &= \frac{V_2 - V_1}{I_2 - I_1} &&\text{put two points on the line in} \\
&= \frac{5.0 - 0}{0.100 - 0} &&\text{divide} \\
&= \mathbf{50\ \Omega}
\end{aligned}$$

The line is straight and passes through the origin, so this resistor obeys Ohm's law. If you forget to change mA into A, you get 0.05, and that is a thousand times too small.

## Worked example 3: a lamp that breaks the rule
<!-- bite: 1066f65c-2b44-4804-b418-811ed1d54b5d -->

**The same circuit is used with a torch lamp. Find its resistance at 0.5 V and at 6.0 V. Does it obey Ohm's law?**

| $V$ (V) | 0.5 | 1.0 | 2.0 | 4.0 | 6.0 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $I$ (A) | 0.10 | 0.15 | 0.25 | 0.40 | 0.50 |

At 0.5 V:

$$\begin{aligned}
R &= \frac VI &&\text{put the values in} \\
&= \frac{0.5}{0.10} &&\text{divide} \\
&= \mathbf{5\ \Omega}
\end{aligned}$$

At 6.0 V:

$$\begin{aligned}
R &= \frac VI &&\text{put the values in} \\
&= \frac{6.0}{0.50} &&\text{divide} \\
&= \mathbf{12\ \Omega}
\end{aligned}$$

![Current against voltage for the lamp. The curve bends over, below the straight line it would follow with a constant resistance.](images/lab-lamp.svg)

The resistance more than doubled, so the lamp does **not** obey Ohm's law. Its wire gets white-hot, and hot metal resists more. Remember the words "at a constant temperature" in the law? This is why they are there.

## What an oscilloscope is
<!-- bite: 9f5a1309-0cda-411f-9bf6-e58c7ea8c189 -->

A voltmeter gives you one number. But what if the voltage changes 50 times in one second? The pointer can't follow. You need a drawing.

> **An oscilloscope is an instrument that draws a graph of voltage against time on a screen.**

## Inside the oscilloscope
<!-- bite: a9d6460b-b1bc-42ac-8e06-39b1705910a9 -->

![Inside an oscilloscope: a gun sends electrons to a glowing screen. One pair of plates moves the spot up and down, and the other moves it from left to right.](images/lab-scope-tube.svg)

In the older kind, the **cathode ray oscilloscope** (CRO), a gun at the back shoots a thin beam of electrons at a screen that glows where it is hit. Two pairs of plates pull on the beam:

- The **Y plates** move the spot up and down. Your signal goes here.
- The **X plates** pull the spot from left to right at a steady speed, and then jump it back. This is the **time base**.

So up is voltage, and along is time. A digital oscilloscope has no beam, but its screen reads in exactly the same way.

## The controls
<!-- bite: f40a913b-a623-42a5-a79c-397c7a695080 -->

The screen is a grid. One big square is one **division** (div), usually 1 cm. Two knobs say what a division is worth:

1. **Volts per division** (V/div), also known as the **Y gain** or the **sensitivity**: This says how many volts one division up is worth.
2. **Time per division** (time/div), also known as the **time base**: This says how much time one division along is worth.
3. **Y shift and X shift**: These move the whole picture, to line it up with the grid. They don't change the size.
4. **Trigger**: This starts every sweep at the same place on the wave. Without it, the picture runs across the screen and won't stand still.

> **Voltage = divisions up × volts per division. Time = divisions along × time per division.**

## Words for a wave
<!-- bite: b8b8d640-db42-44d5-bda8-2cda03e4ef3f -->

An alternating voltage goes up, comes down, goes below zero, and comes back. One complete trip is a **cycle**.

1. **Peak voltage** ($V_0$), also known as the **amplitude**: This is the height from the middle to the top.
2. **Peak-to-peak voltage**: This is the height from the bottom to the top. It is twice the peak.
3. **Period** ($T$): This is the time for one cycle.
4. **Frequency** ($f$): This is the number of cycles in one second. Its unit is the hertz (Hz). It is $f = \dfrac1T$.
5. **RMS voltage** ($V_{\text{rms}}$), root mean square: This is the steady voltage that would heat a resistor just as much. For a smooth sine wave, $V_{\text{rms}} = \dfrac{V_0}{\sqrt2}$. An AC voltmeter shows this one, not the peak.

## Worked example 4: reading a wave
<!-- bite: b34ed105-6aab-40f8-bf6a-d15140969fda -->

**The screen shows this wave. The settings are 2 V/div and 5 ms/div. Find the peak voltage, the period, the frequency and the RMS voltage.**

![A wave on an oscilloscope screen. Its top is 3 divisions above the middle, and one cycle is 4 divisions long.](images/lab-scope-wave.svg)

$$\begin{aligned}
V_0 &= \text{divisions up} \times \text{volts per division} &&\text{put the values in} \\
&= 3 \times 2 &&\text{multiply} \\
&= \mathbf{6 \text{ V}}
\end{aligned}$$

$$\begin{aligned}
T &= \text{divisions along} \times \text{time per division} &&\text{put the values in} \\
&= 4 \times 5 &&\text{multiply} \\
&= \mathbf{20 \text{ ms}}
\end{aligned}$$

A millisecond (ms) is a thousandth of a second, so $T = 0.020$ s.

$$\begin{aligned}
f &= \frac1T &&\text{put } T \text{ in} \\
&= \frac{1}{0.020} &&\text{divide} \\
&= \mathbf{50 \text{ Hz}}
\end{aligned}$$

$$\begin{aligned}
V_{\text{rms}} &= \frac{V_0}{\sqrt2} &&\text{put } V_0 \text{ in} \\
&= \frac{6}{\sqrt2} &&\text{work it out} \\
&= \mathbf{4.2 \text{ V}}
\end{aligned}$$

50 Hz is the frequency of the Nigerian mains. This signal probably came from a small transformer plugged into the wall.

## Worked example 5: a battery on the screen
<!-- bite: b9284a39-6abb-4f51-9283-35edb6636796 -->

**With nothing connected, the line is in the middle. When a battery is connected, the line jumps up 2.5 divisions. The setting is 5 V/div. What is the voltage of the battery?**

![A flat line 2.5 divisions above the middle of the screen.](images/lab-scope-dc.svg)

$$\begin{aligned}
V &= \text{divisions up} \times \text{volts per division} &&\text{put the values in} \\
&= 2.5 \times 5 &&\text{multiply} \\
&= \mathbf{12.5 \text{ V}}
\end{aligned}$$

A battery doesn't change with time, so its graph is a flat line. Turn the battery round, and the line goes 2.5 divisions **down**. A car battery, perhaps.

## Worked example 6: one wave late behind another
<!-- bite: a790ad96-c7dd-402b-8ba4-2a73ffd14f18 -->

**Two waves have the same period. One cycle is 8 divisions long. The second wave reaches each point 1 division after the first. What is the phase difference between them?**

The **phase difference** says how far behind a wave is, as an angle. One whole cycle is 360°.

![Two waves on one screen. Each cycle is 8 divisions long, and the red wave crosses the middle line 1 division later.](images/lab-scope-phase.svg)

$$\begin{aligned}
\phi &= \frac{\text{divisions late}}{\text{divisions in one cycle}} \times 360° &&\text{put the values in} \\
&= \frac18 \times 360° &&\text{work it out} \\
&= \mathbf{45°}
\end{aligned}$$

You don't even need the time base here, because it cancels.

## Writing up an experiment
<!-- bite: 749b537d-64b7-44fb-a246-d51ea817ec73 -->

You did the work. Now somebody who was not there must be able to believe you. A **lab report** has these parts, in this order:

1. **Title and aim**: What you wanted to find, in one sentence.
2. **Apparatus**: The list of instruments, with a labelled diagram.
3. **Theory**: The formula, and what you will plot.
4. **Method**, also known as the **procedure**: What you did, step by step, in the past tense: "The switch was closed, and the ammeter was read."
5. **Readings**: A table with a unit in every heading. Repeat readings, and give the same number of decimal places down a column.
6. **Graph and calculation**: The slope, the intercept and the result.
7. **Errors and precautions**: What could go wrong, and what you did about it.
8. **Conclusion**: The result with its error, compared with the accepted value.

"Precautions" does not mean "I was careful". Say what you did **and why**: "The switch was opened between readings, so that the resistor did not heat up."

## Check your understanding
<!-- bite: 05baf16c-6eb5-4458-a248-ce0e26f9d3f8 -->

1. <!-- q: mcq id="f6cd4a4f" -->
   How do you connect a voltmeter to measure the voltage of a lamp?

   - [ ] In series with the lamp
   - [x] In parallel with the lamp
   - [ ] In place of the battery
   - [ ] In place of the lamp

   <details><summary>Answer</summary>

   It compares the two ends of the lamp, so it goes across them. The ammeter is the one that goes in series.

   </details>

2. <!-- q: mcq id="7e6e1a96" -->
   An oscilloscope picture is too tall for the screen. Which control do you turn, and which way?

   - [ ] Time/div, to a bigger value
   - [x] V/div, to a bigger value
   - [ ] V/div, to a smaller value
   - [ ] The trigger

   <details><summary>Answer</summary>

   If each division is worth more volts, the same signal needs fewer divisions, so the picture becomes shorter.

   </details>

3. <!-- q: gap id="c847e050" answers="time;voltage" -->
   On an oscilloscope screen, the horizontal direction shows ___ and the vertical direction shows ___.

   <details><summary>Answer</summary>

   Time along, voltage up.

   </details>

4. <!-- q: open id="781c2734" -->
   In a resistance experiment, why is the switch opened between readings?

   <details><summary>Answer</summary>

   A current heats the resistor, and a hot wire has a bigger resistance. Ohm's law holds only at a constant temperature. Opening the switch lets the resistor stay cool, and it also saves the battery.

   </details>

## Check your understanding: worked problems
<!-- bite: c351468e-36e8-432a-9813-88ecf13f4a0f -->

1. <!-- q: exact id="17c217df" answer="68" accept="68 mA" -->
   A milliammeter's scale goes from 0 to 5, and the pointer is at 3.4. The range is 100 mA. What is the current, in mA?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Reading} &= \text{range} \times \frac{\text{divisions shown}}{\text{divisions in the full scale}} &&\text{put the values in} \\
   &= 100 \times \frac{3.4}{5} &&\text{work it out} \\
   &= \mathbf{68 \text{ mA}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="caf65e06" answer="20" accept="20 ohms|20 Ω" -->
   The best line of $V$ against $I$ passes through $(0, 0)$ and $(0.4 \text{ A}, 8 \text{ V})$. What is the resistance in ohms?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   R &= \frac{V_2 - V_1}{I_2 - I_1} &&\text{put the points in} \\
   &= \frac{8 - 0}{0.4 - 0} &&\text{divide} \\
   &= \mathbf{20\ \Omega}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="46f71cfe" answer="1000" accept="1000 Hz|1 kHz" -->
   One cycle of a wave is 5 divisions long, and the time base is 0.2 ms/div. What is the frequency in hertz?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T &= \text{divisions along} \times \text{time per division} &&\text{put the values in} \\
   &= 5 \times 0.2 &&\text{multiply} \\
   &= 1 \text{ ms} = 0.001 \text{ s}
   \end{aligned}$$

   $$\begin{aligned}
   f &= \frac1T &&\text{put } T \text{ in} \\
   &= \frac{1}{0.001} &&\text{divide} \\
   &= \mathbf{1000 \text{ Hz}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="9ec56f65" answer="7.07107" sigfigs="2" -->
   A sine wave rises 2 divisions above the middle line at 5 V/div. What is its RMS voltage, in volts?

   <details><summary>Answer</summary>

   The peak is $2 \times 5 = 10$ V.

   $$\begin{aligned}
   V_{\text{rms}} &= \frac{V_0}{\sqrt2} &&\text{put } V_0 \text{ in} \\
   &= \frac{10}{\sqrt2} &&\text{work it out} \\
   &= \mathbf{7.1 \text{ V}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="0958ea52" answer="90" accept="90°|90 degrees" -->
   One cycle is 6 divisions long. A second wave is 1.5 divisions late. What is the phase difference, in degrees?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \phi &= \frac{\text{divisions late}}{\text{divisions in one cycle}} \times 360° &&\text{put the values in} \\
   &= \frac{1.5}{6} \times 360° &&\text{work it out} \\
   &= \mathbf{90°}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: cbef27d4-ba99-4766-ac27-d0b09e729705 -->

1. <!-- card: id="202ee7fd" --> How are an ammeter and a voltmeter connected?

   <details><summary>Answer</summary>

   The ammeter in series, the voltmeter in parallel.

   </details>

2. <!-- card: id="a82427de" --> State Ohm's law.

   <details><summary>Answer</summary>

   At a constant temperature, the current through a conductor is directly proportional to the voltage across it: $V = IR$.

   </details>

3. <!-- card: id="ccce0eef" --> What is parallax, and how do you avoid it?

   <details><summary>Answer</summary>

   Reading the wrong mark because you look from the side. Look from straight above the pointer.

   </details>

4. <!-- card: id="54c5b48a" --> What do the Y plates and the X plates of an oscilloscope do?

   <details><summary>Answer</summary>

   The Y plates move the spot up and down with the signal. The X plates sweep it from left to right with time.

   </details>

5. <!-- card: id="76f7a52e" --> How do you get a frequency from an oscilloscope screen?

   <details><summary>Answer</summary>

   Period = divisions in one cycle × time/div, and then $f = \dfrac1T$.

   </details>

6. <!-- card: id="081d778e" --> How is the RMS value of a sine wave related to its peak?

   <details><summary>Answer</summary>

   $V_{\text{rms}} = \dfrac{V_0}{\sqrt2}$

   </details>

## Before moving on
<!-- bite: ee8929b5-71c0-4eec-b0e6-8b853730d2d2 -->

You are done when you can, with the lesson closed:

- [ ] Draw the circuit for measuring a resistance, and list four precautions.
- [ ] Read a pointer on three ranges.
- [ ] Get the peak, the period and the frequency from a screen.

Electricity is one corner of the lab. On the next bench there is a pendulum, a spring and a tube that sings. **Next:** [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2: Mechanics and Resonance]].

## Related
<!-- bite: 90a755a9-11ee-4f9b-8999-428822458f4e -->

- [[circuit-theory/index|Circuit Theory]]: how circuits work, in depth
- [[electrical-measurement-and-instrumentation/index|Electrical Measurement and Instrumentation]]: what is inside each meter

## About this lesson
<!-- bite: 181cb372-b825-4f92-93c2-9b17e72d0bac -->

**Level:** Foundation. Part 1 of 4 on lab work. **Covers:** voltage, current and resistance, connecting and reading meters, the multimeter, finding a resistance from a graph, a lamp that does not obey Ohm's law, the oscilloscope and its controls, reading peak, period, frequency, RMS and phase, and writing a lab report. Every answer is checked, and every picture drawn, by `scripts/diagrams/lab_100.py`.
