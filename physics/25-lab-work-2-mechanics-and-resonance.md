---
id: 419a85f5-7085-46fd-8f21-af2a27680f07
---

# Lab Work 2: Mechanics and Resonance

**With a string, a spring, a ruler and a tube of water, you can measure gravity, a mass, friction and the speed of sound.**

## Before you start
<!-- bite: 2d0eea6f-8711-4024-bc30-ecb2845b03ac -->

- You can turn a formula into a straight line, and find its slope: [[physics/03-errors-and-graphs|Errors and Graphs]].
- You know how a lab report is laid out: [[physics/24-lab-work-1-meters-and-the-oscilloscope|Lab Work 1]].

**What you will be able to do after this lesson:**

1. Find $g$ with a simple pendulum.
2. Find the stiffness of a spring by timing it.
3. Find an unknown mass by balancing a ruler.
4. Find a coefficient of friction.
5. Find the speed of sound with a resonance tube, and read a resonance curve.

## What we do in a mechanics experiment
<!-- bite: 224ccb48-12ff-4445-a2e5-0a27388137cc -->

In every experiment here, the plan is the same. There is a formula with one unknown inside it. You change one thing, measure another, and plot them so that the graph is a straight line. The unknown is hiding in the slope.

> **An experiment finds an unknown quantity by comparing measured values with a known law.**

So for each one, look for four things: **the law**, **what to plot**, **what the slope means**, and **the precautions**.

First, a word that we need all through. An **oscillation**, also known as a **vibration**, is a movement that repeats, to and fro. The **period** $T$ is the time for one complete one: there **and** back. Many students count only "there", and get half.

## Experiment 1: the simple pendulum
<!-- bite: c13b8998-03e5-45dc-b3ec-75eecc279553 -->

A **simple pendulum** is a small heavy ball, the **bob**, on a light string.

![A pendulum at its two ends and in the middle. Its length is measured from the support to the middle of the bob, and the angle is small.](images/lab-pendulum.svg)

The law: for small swings, $T = 2\pi\sqrt{\dfrac lg}$. The mass is not in it, and the size of the swing is not in it. Only the length matters. Square both sides:

$$T^2 = \frac{4\pi^2}{g} \times l$$

So plot $T^2$ against $l$. The slope is $\dfrac{4\pi^2}{g}$.

## Experiment 1: method and precautions
<!-- bite: 142a2fce-5f9d-4078-93c7-ba3bdd8b986c -->

**Method:** set the length $l$ from the support to the **middle** of the bob. Pull it aside by less than 10°, and let go. Time 20 complete swings, and divide by 20. Repeat for five lengths.

**Precautions:** keep the angle small, or the formula is not true. Start counting as the bob passes the middle, where it moves fastest and your eye judges best. Count "zero" when you start the watch, not "one". Switch off the fan.

## Worked example 1: g from the pendulum
<!-- bite: f85511fa-432f-4ef8-a7a7-ed98f95e0993 -->

**Find $g$ from these readings, and compare it with 9.81 m/s².**

| $l$ (m) | 0.40 | 0.60 | 0.80 | 1.00 | 1.20 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Time for 20 swings (s) | 25.4 | 31.1 | 35.9 | 40.1 | 43.9 |
| $T^2$ (s²) | 1.61 | 2.42 | 3.22 | 4.02 | 4.82 |

The last row is ours. For the first column: $T = \dfrac{25.4}{20} = 1.27$ s, and $1.27^2 = 1.61$ s².

![T squared against length. The best line goes from the origin to (1.20 m, 4.82 s²).](images/lab-pend-graph.svg)

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{4.82 - 0}{1.20 - 0} &&\text{divide} \\
&= 4.02 \text{ s}^2/\text{m}
\end{aligned}$$

$$\begin{aligned}
m &= \frac{4\pi^2}{g} &&\text{multiply both sides by } g \text{, then divide by } m \\
g &= \frac{4\pi^2}{m} &&\text{put } m \text{ in} \\
&= \frac{4\pi^2}{4.02} &&\text{work it out} \\
&= \mathbf{9.82 \text{ m/s}^2}
\end{aligned}$$

$$\begin{aligned}
\text{Difference} &= \frac{\text{measured} - \text{accepted}}{\text{accepted}} \times 100\% &&\text{put the values in} \\
&= \frac{9.82 - 9.81}{9.81} \times 100\% &&\text{work it out} \\
&= \mathbf{0.1\%}
\end{aligned}$$

A string and a stopwatch did that!

## Experiment 2: a mass on a spring
<!-- bite: 8ad21cdb-dd7e-4858-9570-75bd15e072ae -->

Hang a mass $m$ on a spring, pull it down a little, and let go. It goes up and down.

![A mass on a spring at its highest point, at rest and at its lowest point.](images/lab-spring.svg)

The **stiffness** $k$, also known as the **spring constant**, is the force needed to stretch the spring by one metre. The law is $T = 2\pi\sqrt{\dfrac mk}$.

## Experiment 2: the spring has mass too
<!-- bite: 9e081621-7c57-465a-82f5-c6a2f846adf3 -->

But the spring itself also has to move, so it behaves as if a little extra mass $m_0$ were hanging there. Put it in, and square both sides:

$$T^2 = \frac{4\pi^2}{k} \times m + \frac{4\pi^2m_0}{k}$$

So plot $T^2$ against $m$. The slope is $\dfrac{4\pi^2}{k}$. The line does **not** pass through the origin, and the intercept tells you about $m_0$.

**Precautions:** use small pulls. Don't overload the spring. Let it move straight up and down, not sideways. Time 20 oscillations.

## Worked example 2: a line with an intercept
<!-- bite: 21ce3e13-8292-4da0-83b3-c91df8258a6c -->

**Find $k$ and the extra mass $m_0$ from these readings.**

| $m$ (kg) | 0.10 | 0.20 | 0.30 | 0.40 | 0.50 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Time for 20 (s) | 9.7 | 13.2 | 15.9 | 18.2 | 20.3 |
| $T^2$ (s²) | 0.24 | 0.44 | 0.63 | 0.83 | 1.03 |

![T squared against mass. The best line starts at 0.04 on the T squared axis and reaches (0.50 kg, 1.03 s²).](images/lab-spring-graph.svg)

The line cuts the axis at 0.04, and passes through $(0.50, 1.03)$.

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the points in} \\
&= \frac{1.03 - 0.04}{0.50 - 0} &&\text{work it out} \\
&= 1.98 \text{ s}^2/\text{kg}
\end{aligned}$$

$$\begin{aligned}
k &= \frac{4\pi^2}{\text{slope}} &&\text{put the slope in} \\
&= \frac{4\pi^2}{1.98} &&\text{work it out} \\
&= \mathbf{19.9 \text{ N/m}}
\end{aligned}$$

The intercept is the slope times $m_0$, so:

$$\begin{aligned}
m_0 &= \frac{\text{intercept}}{\text{slope}} &&\text{put the values in} \\
&= \frac{0.04}{1.98} &&\text{divide} \\
&= \mathbf{0.02 \text{ kg}}
\end{aligned}$$

If you had used only one mass and the simple formula, the extra 20 g would have spoiled your answer without telling you. The graph caught it.

## Experiment 3: balancing a ruler
<!-- bite: 231da636-b130-4ae3-b75c-1195f8a9d1d8 -->

Two children on a see-saw know this law. The heavy one sits near the middle, and the light one sits far out. The turning effect of a force is called its **moment**: force × distance from the turning point, the **pivot**.

> **The principle of moments: when a body is balanced, the sum of the clockwise moments about any point equals the sum of the anticlockwise moments about that point.**

**Method:** balance a metre rule on a knife edge with nothing on it, and note the mark. That is the **centre of gravity**, the point where the weight of the ruler acts. Keep the pivot there, so that the ruler's own weight has no moment. Hang the unknown mass on one side. Slide a known mass on the other side until the ruler is level.

**Precautions:** measure each distance from the pivot, not from the end of the ruler. Read the ruler from straight above.

## Worked example 3: an unknown mass
<!-- bite: f8e5ce65-308c-4ad9-806a-4810d8ad6c4e -->

**A metre rule balances at the 50 cm mark. An unknown mass $X$ hangs at the 20 cm mark, and a 100 g mass at the 74 cm mark brings it level again. Find $X$.**

![A metre rule on a pivot at 50 cm. X hangs 30 cm to the left and 100 g hangs 24 cm to the right.](images/lab-moments.svg)

The distances from the pivot are $50 - 20 = 30$ cm and $74 - 50 = 24$ cm.

$$\begin{aligned}
\text{Anticlockwise moment} &= \text{clockwise moment} &&\text{put the values in} \\
X \times 30 &= 100 \times 24 &&\text{multiply} \\
30X &= 2400 &&\text{divide both sides by 30} \\
X &= \mathbf{80 \text{ g}}
\end{aligned}$$

(Gravity pulls equally on both sides and cancels, so we can use grams instead of newtons.)

## Experiment 4: friction
<!-- bite: 1d349bc6-2a17-4f7a-9037-1c8356d3c40f -->

**Friction** is the force that tries to stop two surfaces from sliding. Press the surfaces together harder, and it grows.

![A block on a table. The pull goes right, friction goes left, the weight goes down and the normal force goes up.](images/lab-block.svg)

The table pushes up on the block with the **normal force** $N$. On a flat table, $N$ equals the weight.

> **The coefficient of friction, $\mu$, is the friction force divided by the normal force: $F = \mu N$.**

The symbol $\mu$ is "mew" again, but here it has nothing to do with a mean.

## Experiment 4: method and precautions
<!-- bite: 04d1917f-5e7b-4d72-bbec-85329b600dca -->

**Method:** pull the block along with a spring balance, at a slow, **steady** speed. At a steady speed the pull is exactly equal to the friction. Put more weight on the block, and repeat. Plot $F$ against $N$. The slope is $\mu$.

**Precautions:** keep the balance level. Read it while the block moves steadily, not when it jerks. Keep the surfaces clean and dry.

## Worked example 4: how rough is the table?
<!-- bite: bd6edf83-ccd7-40da-af18-c3fb7313c10c -->

**Find $\mu$ from these readings.**

| $N$ (N) | 2 | 4 | 6 | 8 | 10 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $F$ (N) | 0.6 | 1.2 | 1.7 | 2.4 | 3.0 |

![Friction against normal force. The best line goes from the origin to (10 N, 3.0 N).](images/lab-friction.svg)

$$\begin{aligned}
\mu &= \frac{F_2 - F_1}{N_2 - N_1} &&\text{put two points on the line in} \\
&= \frac{3.0 - 0}{10 - 0} &&\text{divide} \\
&= \mathbf{0.30}
\end{aligned}$$

Newtons divided by newtons leave nothing, so $\mu$ has **no unit**.

## What resonance is
<!-- bite: deb4d0f3-bef8-418e-a08b-38888f42f076 -->

Push a child on a swing. If you push each time they come back to you, small pushes build a big swing. Push at any odd moment, and you only disturb them.

![Two swings. Pushed in time, the swing grows. Pushed at any time, it stays small.](images/lab-swing.svg)

Everything that can vibrate has a rhythm of its own. That is its **natural frequency**. (Frequency is the number of oscillations in one second, $f = \dfrac1T$, in hertz.)

> **Resonance is the large vibration that happens when a body is driven at a frequency equal to its own natural frequency.**

A radio uses it: you tune the set until its natural frequency matches the station.

## Experiment 5: the resonance tube
<!-- bite: 35e60bbb-aced-4757-a8ca-dbd789a420e6 -->

Hold a ringing tuning fork over a tall tube of water, and slowly lower the water. At one length, the air in the tube suddenly sings loudly. Its natural frequency now matches the fork.

![Two tubes under a tuning fork. In the first, the air column holds a quarter of a wave. In the second, it holds three quarters.](images/lab-tube.svg)

Sound is a wave. Its **wavelength** $\lambda$ ("lambda") is the length of one complete wave, and its speed is $v = f\lambda$. The air can't move at the water, and it moves most at the open top. So the shortest length that sings holds $\dfrac\lambda4$, and the next one holds $\dfrac{3\lambda}{4}$.

## Experiment 5: the end correction
<!-- bite: d62c0c69-d875-401c-9a21-1c5377c2bacb -->

One small trouble: the wave sticks out of the top a little. That extra bit $c$ is the **end correction**. So $l_1 + c = \dfrac\lambda4$ and $l_2 + c = \dfrac{3\lambda}{4}$. Subtract the two, and $c$ disappears:

$$l_2 - l_1 = \frac\lambda2$$

**Precautions:** strike the fork on a rubber pad, not on the table. Hold it over the tube without touching the glass. Go past the loudest point and come back, to find it exactly.

## Worked example 5: the speed of sound
<!-- bite: 8290c341-61b6-4b85-81b6-c874f819e246 -->

**A 512 Hz fork gives its first resonance at 15.6 cm and its second at 48.9 cm. Find the speed of sound and the end correction.**

$$\begin{aligned}
l_2 - l_1 &= \frac\lambda2 &&\text{multiply both sides by 2} \\
\lambda &= 2(l_2 - l_1) &&\text{put the lengths in, in metres} \\
&= 2(0.489 - 0.156) &&\text{subtract} \\
&= 2 \times 0.333 &&\text{multiply} \\
&= 0.666 \text{ m}
\end{aligned}$$

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 512 \times 0.666 &&\text{multiply} \\
&= \mathbf{341 \text{ m/s}}
\end{aligned}$$

For the end correction, use $l_1 + c = \dfrac\lambda4$:

$$\begin{aligned}
c &= \frac\lambda4 - l_1 &&\text{put the values in, in cm} \\
&= \frac{66.6}{4} - 15.6 &&\text{divide} \\
&= 16.65 - 15.6 &&\text{subtract} \\
&= \mathbf{1.05 \text{ cm}}
\end{aligned}$$

The picture above is drawn with these two lengths.

## Worked example 6: many forks, one graph
<!-- bite: 296ad0f7-9f22-4c70-a592-38e2f2ab92ff -->

**Only the first resonance is found, with five forks. Find the speed of sound and the end correction.**

| $f$ (Hz) | 256 | 288 | 320 | 384 | 512 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| $l$ (m) | 0.322 | 0.285 | 0.256 | 0.211 | 0.156 |
| $\frac1f$ (thousandths of a s) | 3.91 | 3.47 | 3.12 | 2.60 | 1.95 |

We know $l + c = \dfrac\lambda4$ and $\lambda = \dfrac vf$. So:

$$\begin{aligned}
l &= \frac v4 \times \frac1f - c \\
y &= m \times x + c'
\end{aligned}$$

Plot $l$ against $\dfrac1f$. The slope is $\dfrac v4$, and the intercept is $-c$.

![Tube length against 1/f. The line cuts the length axis at −0.01 m and passes through (4, 0.33).](images/lab-tube-graph.svg)

The line passes through $(0, -0.01)$ and $(4, 0.33)$. On the $x$-axis, 4 means $0.004$ s.

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the points in} \\
&= \frac{0.33 - (-0.01)}{0.004 - 0} &&\text{subtract} \\
&= \frac{0.34}{0.004} &&\text{divide} \\
&= 85 \text{ m/s}
\end{aligned}$$

$$\begin{aligned}
v &= 4 \times \text{slope} &&\text{put the slope in} \\
&= 4 \times 85 &&\text{multiply} \\
&= \mathbf{340 \text{ m/s}}
\end{aligned}$$

The intercept is $-0.01$ m, so the end correction is $\mathbf{0.01 \text{ m}}$, or 1 cm.

## The resonance curve
<!-- bite: dc67e875-0aa8-4414-b937-e86be3791ade -->

Shake a spring and mass with a motor, and slowly change how fast the motor turns. At each driving frequency, measure the **amplitude**, the greatest distance that the mass moves from the middle. Far from the natural frequency, almost nothing happens. Near it, the amplitude shoots up.

A graph of amplitude against driving frequency is a **resonance curve**. Two things matter:

1. **Where the peak is.** That is the resonant frequency, $f_0$.
2. **How sharp it is.** Find the two frequencies, $f_1$ and $f_2$, where the amplitude is 0.707 of the peak. The distance between them is the **bandwidth**.

> **The quality factor, $Q = \dfrac{f_0}{f_2 - f_1}$, says how sharp a resonance is.**

A big $Q$ means a tall, thin peak and little friction. Extra friction, called **damping**, makes the peak low and wide. An electric circuit that is driven with an oscilloscope beside it gives a curve of exactly the same shape.

## Worked example 7: how sharp is it?
<!-- bite: 7a596fc9-8357-4903-a590-16a90ab7e4da -->

**Find the resonant frequency and the quality factor.**

| Frequency (Hz) | 1.0 | 1.2 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 2.0 | 2.2 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Amplitude (cm) | 1.6 | 2.4 | 4.5 | 7.1 | 10.0 | 7.1 | 4.5 | 2.4 | 1.6 |

![The resonance curve. The peak is 10 cm at 1.6 Hz, and the curve is at 0.707 of the peak at 1.5 and 1.7 Hz.](images/lab-resonance.svg)

The peak is at $\mathbf{f_0 = 1.6 \text{ Hz}}$, with an amplitude of 10.0 cm. Now $0.707 \times 10.0 = 7.07$ cm, and the table has 7.1 cm at 1.5 Hz and at 1.7 Hz.

$$\begin{aligned}
Q &= \frac{f_0}{f_2 - f_1} &&\text{put the values in} \\
&= \frac{1.6}{1.7 - 1.5} &&\text{subtract} \\
&= \frac{1.6}{0.2} &&\text{divide} \\
&= \mathbf{8}
\end{aligned}$$

Take more readings near the peak, as this table does. If you jump from 1.4 to 1.8, you miss it.

## Check your understanding
<!-- bite: e55400b8-d5b1-46b0-b78e-e3cadbbc791b -->

1. <!-- q: mcq id="22ae94e4" -->
   Which change makes a pendulum swing more slowly?

   - [ ] A heavier bob
   - [x] A longer string
   - [ ] A shorter string
   - [ ] A slightly smaller angle

   <details><summary>Answer</summary>

   $T = 2\pi\sqrt{\dfrac lg}$: only the length and $g$ matter. A longer string gives a longer period, so it swings more slowly.

   </details>

2. <!-- q: mcq id="3d86b1e7" -->
   In a resonance tube, why do we use the difference $l_2 - l_1$ and not only $l_1$?

   - [ ] It is easier to hear
   - [x] It removes the end correction
   - [ ] It doubles the frequency
   - [ ] It removes the temperature

   <details><summary>Answer</summary>

   The same end correction $c$ is in both lengths, so it cancels when you subtract.

   </details>

3. <!-- q: gap id="63281467" answers="natural" -->
   Resonance happens when the driving frequency equals the ___ frequency of the body.

   <details><summary>Answer</summary>

   Its natural frequency: the rhythm at which it vibrates when left alone.

   </details>

4. <!-- q: open id="f6d3d687" -->
   In the friction experiment, why must the block move at a steady speed when you read the spring balance?

   <details><summary>Answer</summary>

   At a steady speed the forces are balanced, so the pull equals the friction. If the block is speeding up, part of the pull is making it go faster, and the balance reads more than the friction.

   </details>

5. <!-- q: open id="18d7f0e8" -->
   A student counts "one" at the moment they start the stopwatch, and stops at "twenty". What is wrong, and what does it do to $g$?

   <details><summary>Answer</summary>

   They have timed only 19 swings but divide by 20, so $T$ comes out too small. $g = \dfrac{4\pi^2l}{T^2}$ has $T$ on the bottom, so $g$ comes out too big, by about 11%. Start the count at "zero".

   </details>

## Check your understanding: worked problems
<!-- bite: 97541991-f5ab-4ea6-91d1-98df25464c5a -->

1. <!-- q: exact id="be041954" answer="9.7478" sigfigs="2" accept="9.7 m/s²" -->
   A graph of $T^2$ against $l$ for a pendulum has a slope of 4.05 s²/m. Find $g$ in m/s².

   <details><summary>Answer</summary>

   $$\begin{aligned}
   g &= \frac{4\pi^2}{m} &&\text{put } m \text{ in} \\
   &= \frac{4\pi^2}{4.05} &&\text{work it out} \\
   &= \mathbf{9.75 \text{ m/s}^2}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="efe847b1" answer="50" accept="50 g" -->
   A metre rule balances at its middle. An unknown mass 24 cm from the pivot is balanced by a 60 g mass 20 cm from the pivot, on the other side. What is the unknown mass, in grams?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Anticlockwise moment} &= \text{clockwise moment} &&\text{put the values in} \\
   X \times 24 &= 60 \times 20 &&\text{multiply} \\
   24X &= 1200 &&\text{divide both sides by 24} \\
   X &= \mathbf{50 \text{ g}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="82ceb42b" answer="338.8" sigfigs="2" accept="339 m/s" -->
   A 440 Hz fork gives resonances at 18.5 cm and 57.0 cm. What is the speed of sound in m/s?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \lambda &= 2(l_2 - l_1) &&\text{put the lengths in, in metres} \\
   &= 2(0.570 - 0.185) &&\text{subtract, and multiply} \\
   &= 0.770 \text{ m}
   \end{aligned}$$

   $$\begin{aligned}
   v &= f\lambda &&\text{put the values in} \\
   &= 440 \times 0.770 &&\text{multiply} \\
   &= \mathbf{339 \text{ m/s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="92899a35" answer="20" -->
   A circuit resonates at 500 Hz. Its response is 0.707 of the peak at 487.5 Hz and at 512.5 Hz. What is its quality factor?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   Q &= \frac{f_0}{f_2 - f_1} &&\text{put the values in} \\
   &= \frac{500}{512.5 - 487.5} &&\text{subtract} \\
   &= \frac{500}{25} &&\text{divide} \\
   &= \mathbf{20}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="3d39dd19" answer="0.3" -->
   A crate that presses on the floor with 40 N needs a steady pull of 12 N. What is the coefficient of friction?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   F &= \mu N &&\text{divide both sides by } N \\
   \mu &= \frac FN &&\text{put the values in} \\
   &= \frac{12}{40} &&\text{divide} \\
   &= \mathbf{0.3}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 4de7244a-d451-4f7f-bf60-d5b5a8df3dd4 -->

1. <!-- card: id="b9454b78" --> For a pendulum, what do you plot, and what is the slope?

   <details><summary>Answer</summary>

   $T^2$ against $l$. The slope is $\dfrac{4\pi^2}{g}$.

   </details>

2. <!-- card: id="ea35da99" --> Give three precautions in the pendulum experiment.

   <details><summary>Answer</summary>

   Keep the angle small, time at least 20 swings, and count as the bob passes the middle. (Also: no wind, and measure to the middle of the bob.)

   </details>

3. <!-- card: id="ff5b05fe" --> State the principle of moments.

   <details><summary>Answer</summary>

   For a balanced body, the clockwise moments about any point add up to the same as the anticlockwise moments.

   </details>

4. <!-- card: id="f53de0e5" --> What is resonance?

   <details><summary>Answer</summary>

   The large vibration that happens when a body is driven at its own natural frequency.

   </details>

5. <!-- card: id="666fe3c7" --> How do the first two resonances of a tube give the wavelength?

   <details><summary>Answer</summary>

   $\lambda = 2(l_2 - l_1)$. The end correction cancels.

   </details>

6. <!-- card: id="1524593c" --> What is the quality factor?

   <details><summary>Answer</summary>

   $Q = \dfrac{f_0}{f_2 - f_1}$, where $f_1$ and $f_2$ are the frequencies at 0.707 of the peak.

   </details>

## Before moving on
<!-- bite: 39d8a2b0-2e8c-4dd7-a893-4d34cccd8100 -->

You are done when you can, with the lesson closed:

- [ ] Describe the pendulum experiment: method, graph, slope and precautions.
- [ ] Find a mass with a ruler, and $\mu$ with a spring balance.
- [ ] Find the speed of sound from two tube lengths.

Everything here moved. On the next bench, things get hot. **Next:** [[physics/26-lab-work-3-heat|Lab Work 3: Heat]].

## Related
<!-- bite: 6226ab6f-7f9f-4eed-8202-990c26be6eaa -->

- [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]]: where the pendulum formula comes from
- [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]]: the theory of the resonance curve

## About this lesson
<!-- bite: 9cdb98d6-b24c-4cf3-8ed2-4065e7841402 -->

**Level:** Foundation. Part 2 of 4 on lab work. **Covers:** the simple pendulum, a mass on a spring, the principle of moments, the coefficient of friction, the resonance tube with its end correction, and the resonance curve with its quality factor. The readings are made up to behave like real ones. Every answer is checked, and every picture drawn, by `scripts/diagrams/lab_100.py`.
