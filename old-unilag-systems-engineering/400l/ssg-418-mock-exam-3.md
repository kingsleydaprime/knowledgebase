---
id: 6c05b829-e82f-4fe6-9dd8-f0080e555ceb
kind: exam
minutes: 120
choose: 4
---

# SSG 418 Mock Exam 3: Queues, Random Numbers and Continuous Systems

This is a practice paper for SSG 418 (Systems Simulation I). It tests the topics in the course outline that the past papers we hold don't ask: a queue worked by hand, random numbers, Monte Carlo simulation, and stepping a continuous system through time. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any four of the five questions**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes for each question. The app counts your best four questions. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

A kiosk sells cold drinks. One person serves, and the first to arrive is served first. Six customers come:

| Customer | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Arrives at (min) | 0 | 3 | 4 | 9 | 19 | 20 |
| Service takes (min) | 5 | 4 | 3 | 4 | 3 | 2 |

### (a) The simulation table
<!-- q: open id="731ca750" marks="6" -->

Simulate the kiosk by hand. For each customer, find when service starts, when they leave, and how long they wait. (6 marks)

<details><summary>Solution</summary>

A customer starts at the **later** of two times: when they arrive, and when the customer before them leaves.

$$\begin{aligned}
\text{start} &= \max(\text{arrival},\ \text{previous leaving time}) \\
\text{leaves} &= \text{start} + \text{service time} \\
\text{wait} &= \text{start} - \text{arrival}
\end{aligned}$$

One mark for each row **(6 marks)**:

| Customer | Arrives | Starts | Service | Leaves | Waits |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 5 | 5 | 0 |
| 2 | 3 | 5 | 4 | 9 | 2 |
| 3 | 4 | 9 | 3 | 12 | 5 |
| 4 | 9 | 12 | 4 | 16 | 3 |
| 5 | 19 | 19 | 3 | 22 | 0 |
| 6 | 20 | 22 | 2 | 24 | 2 |

![A timeline of the six customers from minute 0 to 24. Customer 2 waits from 3 to 5, customer 3 from 4 to 9, customer 4 from 9 to 12 and customer 6 from 20 to 22. The server is idle from 16 to 19](../../systems-simulation/images/ssg418-m3-kiosk.svg)

Customer 5 is the one to watch. The server is free from minute 16, but nobody is there, so service starts when customer 5 arrives at 19.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|Measuring a Queue 1: The Performance Measures]], [[systems-simulation/11-discrete-event-simulation|Discrete-Event Simulation]].

</details>

### (b) How well the kiosk did
<!-- q: open id="90ec38ee" marks="6" -->

Find the mean wait, the mean time in the system, and the utilisation of the server up to the moment the last customer leaves. (6 marks)

<details><summary>Solution</summary>

**Mean wait (2 marks):**

$$\begin{aligned}
\text{mean wait} &= \frac{\text{sum of the waits}}{n} &&\text{put the values in} \\
\text{mean wait} &= \frac{0 + 2 + 5 + 3 + 0 + 2}{6} &&\text{add} \\
\text{mean wait} &= \frac{12}{6} &&\text{divide} \\
\text{mean wait} &= \mathbf{2\ minutes}
\end{aligned}$$

**Mean time in the system (2 marks).** This is each customer's leaving time minus their arrival time:

$$\begin{aligned}
\text{mean time} &= \frac{\text{sum of (leaves} - \text{arrives)}}{n} &&\text{put the values in} \\
\text{mean time} &= \frac{5 + 6 + 8 + 7 + 3 + 4}{6} &&\text{add} \\
\text{mean time} &= \frac{33}{6} &&\text{divide} \\
\text{mean time} &= \mathbf{5.5\ minutes}
\end{aligned}$$

**Utilisation (2 marks).** $B$ is the time the server is busy, and $T$ is the whole time:

$$\begin{aligned}
\rho &= \frac{B}{T} &&\text{put the values in} \\
\rho &= \frac{5 + 4 + 3 + 4 + 3 + 2}{24} &&\text{add} \\
\rho &= \frac{21}{24} &&\text{divide} \\
\rho &= \mathbf{0.875}
\end{aligned}$$

**A quick check:** the mean service time is $21/6 = 3.5$ minutes, and $2 + 3.5 = 5.5$, which is the mean time in the system.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|Measuring a Queue 1: The Performance Measures]], [[systems-simulation/15-measuring-a-queue-2|Measuring a Queue 2]].

</details>

### (c) Naming the queue
<!-- q: open id="20de2ed0" marks="3" -->

What is this queue's configuration? Name its three major events. (3 marks)

<details><summary>Solution</summary>

**Single queue, single server (1 mark).**

**The three events (2 marks):** a customer **arrives**, a customer's **service starts**, and a customer **departs**. One mark if you have only two.

**Revise:** [[systems-simulation/12-queueing-systems-1|Queueing Systems 1: Configurations and Characteristics]].

</details>

## Question 2

A linear congruential generator makes random numbers with $X_{i+1} = (13X_i + 11) \bmod 32$ and the seed $X_0 = 5$.

### (a) The first five numbers
<!-- q: open id="bcb89540" marks="6" -->

Find $X_1$ to $X_5$ and turn each into a random number $R_i$ between 0 and 1. (6 marks)

<details><summary>Solution</summary>

"mod 32" means **divide by 32 and keep the remainder**. The first one, step by step:

$$\begin{aligned}
X_1 &= (13X_0 + 11) \bmod 32 &&\text{put in } X_0 = 5 \\
X_1 &= (13 \times 5 + 11) \bmod 32 &&\text{multiply, then add} \\
X_1 &= 76 \bmod 32 &&\text{take away 32 as often as you can: } 76 - 64 \\
X_1 &= \mathbf{12}
\end{aligned}$$

Then $R_i = \dfrac{X_i}{32}$. One mark for each row, and one for dividing by 32 **(6 marks)**:

| $i$ | $13X_{i-1} + 11$ | $X_i$ | $R_i$ |
| --- | --- | --- | --- |
| 1 | 76 | 12 | 0.3750 |
| 2 | 167 | 7 | 0.2188 |
| 3 | 102 | 6 | 0.1875 |
| 4 | 89 | 25 | 0.7813 |
| 5 | 336 | 16 | 0.5000 |

**Revise:** [[systems-simulation/19-random-numbers-2|Random Numbers 2]].

</details>

### (b) How long before it repeats?
<!-- q: open id="7137c9e4" marks="4" -->

What is the longest period this generator could have? Does it reach it? Show why. (4 marks)

<details><summary>Solution</summary>

**The longest it could be is 32 (1 mark),** because there are only 32 different remainders, 0 to 31.

It is a mixed generator, since $c = 11$ isn't 0, and $m = 32 = 2^5$. It reaches the full period if two things are true:

- **$c$ and $m$ share no common factor (1 mark).** 11 and 32 share only 1. True.
- **$a = 1 + 4k$ for a whole number $k$ (1 mark).** $13 = 1 + 4 \times 3$. True.

**So its period is 32 (1 mark):** it gives every number from 0 to 31 once before it repeats.

![All 32 values of the generator plotted in order. Every value from 0 to 31 appears exactly once, and the 33rd would be the seed, 5, again](../../systems-simulation/images/ssg418-m3-period.svg)

A real simulation needs a far longer period, so it uses a much bigger $m$.

**Revise:** [[systems-simulation/20-random-numbers-3|Random Numbers 3]].

</details>

### (c) What makes random numbers good
<!-- q: open id="35e3ae71" marks="5" -->

State the two properties a sequence of random numbers must have. Then explain why these numbers are called pseudo-random, and why getting the same numbers again is useful. (5 marks)

<details><summary>Solution</summary>

**The two properties (2 marks, 1 each):**

1. **Uniformity:** each number is equally likely to fall anywhere between 0 and 1.
2. **Independence:** knowing one number tells you nothing about the next.

**Pseudo-random (1 mark)** means "false random". The numbers look random, but a formula makes them, so anyone with the formula and the seed can work them all out.

**Why the same numbers again are useful (2 marks, 1 each):**

- **Finding mistakes:** you can run the same day again and see where the program goes wrong.
- **A fair comparison:** two designs can be tested on exactly the same customers, so a difference comes from the design and not from luck.

**Revise:** [[systems-simulation/18-random-numbers-1|Random Numbers 1]], [[systems-simulation/20-random-numbers-3|Random Numbers 3]].

</details>

## Question 3

### (a) A bakery's five days
<!-- q: open id="923f4b66" marks="7" -->

A bakery makes 40 cakes each morning. A cake costs ₦600 to make and sells for ₦1,000. Cakes left at closing time are sold off at ₦200 each. The daily demand is 30 cakes with probability 0.2, 40 with probability 0.5, and 50 with probability 0.3. Use the two-digit random numbers 43, 08, 91, 65 and 17 to simulate five days, and find the mean daily profit. (7 marks)

<details><summary>Solution</summary>

**Share out the random numbers 00 to 99 (1 mark).** 20 of them mean a demand of 30, 50 mean 40, and 30 mean 50:

| Demand | Probability | Random numbers |
| --- | --- | --- |
| 30 | 0.2 | 00 to 19 |
| 40 | 0.5 | 20 to 69 |
| 50 | 0.3 | 70 to 99 |

**The profit for each day (5 marks, 1 each):** profit = sales + sell-off − cost. The cost is always $40 \times 600 = 24{,}000$.

| Day | Random number | Demand | Sales (₦) | Sell-off (₦) | Cost (₦) | Profit (₦) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 43 | 40 | 40,000 | 0 | 24,000 | 16,000 |
| 2 | 08 | 30 | 30,000 | 2,000 | 24,000 | 8,000 |
| 3 | 91 | 50 | 40,000 | 0 | 24,000 | 16,000 |
| 4 | 65 | 40 | 40,000 | 0 | 24,000 | 16,000 |
| 5 | 17 | 30 | 30,000 | 2,000 | 24,000 | 8,000 |

On day 3, 50 people want a cake, but only 40 can be sold.

**The mean (1 mark):**

$$\begin{aligned}
\text{mean profit} &= \frac{\text{sum of the profits}}{\text{number of days}} &&\text{put the values in} \\
\text{mean profit} &= \frac{64000}{5} &&\text{divide} \\
\text{mean profit} &= \mathbf{12{,}800\ naira}
\end{aligned}$$

![Bars of the profit on the five simulated days: 16, 8, 16, 16 and 8 thousand naira, with a line at the simulated mean of 12.8 thousand and another at the true mean of 14.4 thousand](../../systems-simulation/images/ssg418-m3-bakery.svg)

The true mean is $0.2 \times 8000 + 0.8 \times 16000 = 14{,}400$ naira. Five days is too few to get close to it.

**Revise:** [[systems-simulation/24-monte-carlo-simulation|Monte Carlo Simulation]], [[systems-simulation/23-generating-random-variates|Generating Random Variates]].

</details>

### (b) An area from random points
<!-- q: open id="341ad41a" marks="5" -->

Use Monte Carlo simulation, with the random numbers 0.2, 0.5, 0.9 and 0.4, to estimate the area under $f(x) = x^2 + 1$ from $x = 0$ to $x = 3$. The true area is 12. How far out is your estimate? (5 marks)

<details><summary>Solution</summary>

**Turn each random number into an $x$, then find the height there (2 marks).** Here $a = 0$ and $b = 3$, so $x = a + (b - a)R = 3R$:

| $R$ | $x = 3R$ | $f(x) = x^2 + 1$ |
| --- | --- | --- |
| 0.2 | 0.6 | 1.36 |
| 0.5 | 1.5 | 3.25 |
| 0.9 | 2.7 | 8.29 |
| 0.4 | 1.2 | 2.44 |

**The area is the width times the mean height (2 marks):**

$$\begin{aligned}
\text{area} &= (b - a) \times \text{mean of } f(x) &&\text{put the values in} \\
\text{area} &= (3 - 0) \times \frac{1.36 + 3.25 + 8.29 + 2.44}{4} &&\text{add, then divide} \\
\text{area} &= 3 \times 3.835 &&\text{multiply} \\
\text{area} &= \mathbf{11.505}
\end{aligned}$$

**The error (1 mark):** $11.505 - 12 = \mathbf{-0.495}$, about 4% too low.

![The curve x squared plus 1 from 0 to 3 with its area shaded, and the four random points marked on it at x = 0.6, 1.2, 1.5 and 2.7. A rectangle 3 wide and 3.835 high has the estimated area, 11.505](../../systems-simulation/images/ssg418-m3-area.svg)

The dashed box is 3 wide and as high as the mean height, so its area is the estimate.

**Revise:** [[systems-simulation/24-monte-carlo-simulation|Monte Carlo Simulation]].

</details>

### (c) A smaller error
<!-- q: open id="656fa77d" marks="3" -->

A Monte Carlo study with 50 runs gives an answer that is good to ±0.8. How many runs are needed for ±0.2? (3 marks)

<details><summary>Solution</summary>

The error falls with the **square root** of the number of runs, so to divide the error by $k$ you need $k^2$ times as many runs.

$$\begin{aligned}
k &= \frac{\text{old error}}{\text{new error}} &&\text{put the values in} \\
k &= \frac{0.8}{0.2} &&\text{divide} \\
k &= \mathbf{4}
\end{aligned}$$

That is **(1 mark)**. Then the number of runs **(2 marks)**:

$$\begin{aligned}
n_{new} &= k^2 \times n_{old} &&\text{put the values in} \\
n_{new} &= 4^2 \times 50 &&\text{square, then multiply} \\
n_{new} &= \mathbf{800\ runs}
\end{aligned}$$

Answering 200 is the usual mistake. Four times the runs only halves the error.

**Revise:** [[systems-simulation/24-monte-carlo-simulation|Monte Carlo Simulation]], [[systems-simulation/36-output-analysis|Output Analysis]].

</details>

## Question 4

A cup of tea at 90 °C is left in a room at 30 °C. It cools at the rate $\dfrac{dT}{dt} = -0.2(T - 30)$, where $T$ is in °C and $t$ is in minutes.

### (a) Three Euler steps
<!-- q: open id="c6d95eee" marks="6" -->

Use Euler's method with a step of $h = 2$ minutes to find the temperature after 2, 4 and 6 minutes. (6 marks)

<details><summary>Solution</summary>

Euler's method walks along the slope you have now for one step, then works out the slope again. Two marks for each step **(6 marks)**.

**After 2 minutes:**

$$\begin{aligned}
T_1 &= T_0 + h \times (-0.2)(T_0 - 30) &&\text{put in } T_0 = 90,\ h = 2 \\
T_1 &= 90 + 2 \times (-0.2)(90 - 30) &&\text{work out the slope} \\
T_1 &= 90 + 2 \times (-12) &&\text{multiply, then add} \\
T_1 &= \mathbf{66\ ^\circ C}
\end{aligned}$$

**After 4 minutes:**

$$\begin{aligned}
T_2 &= T_1 + h \times (-0.2)(T_1 - 30) &&\text{put in } T_1 = 66 \\
T_2 &= 66 + 2 \times (-0.2)(66 - 30) &&\text{work out the slope} \\
T_2 &= 66 + 2 \times (-7.2) &&\text{multiply, then add} \\
T_2 &= \mathbf{51.6\ ^\circ C}
\end{aligned}$$

**After 6 minutes:**

$$\begin{aligned}
T_3 &= T_2 + h \times (-0.2)(T_2 - 30) &&\text{put in } T_2 = 51.6 \\
T_3 &= 51.6 + 2 \times (-0.2)(51.6 - 30) &&\text{work out the slope} \\
T_3 &= 51.6 + 2 \times (-4.32) &&\text{multiply, then add} \\
T_3 &= \mathbf{42.96\ ^\circ C}
\end{aligned}$$

**Revise:** [[systems-simulation/47-simulating-continuous-systems|Simulating Continuous Systems]].

</details>

### (b) How far out is it?
<!-- q: open id="15faa383" marks="4" -->

The exact answer is $T = 30 + 60e^{-0.2t}$. Find the error of Euler's method after 6 minutes. Explain why it is too low, and how to make it smaller. (4 marks)

<details><summary>Solution</summary>

**The exact temperature (1 mark):**

$$\begin{aligned}
T &= 30 + 60e^{-0.2t} &&\text{put in } t = 6 \\
T &= 30 + 60e^{-1.2} &&\text{work it out} \\
T &= \mathbf{48.07\ ^\circ C}
\end{aligned}$$

**The error (1 mark):** $42.96 - 48.07 = \mathbf{-5.11\ ^\circ C}$.

**Why it is too low (1 mark).** The tea cools fastest at the start of each step and slows down after that. Euler keeps the fast starting slope for the whole step, so it drops too far.

**How to make it smaller (1 mark):** use a smaller step, so the slope is worked out more often, or a better method such as RK4.

![The exact cooling curve from 90 down towards 30 degrees, with the Euler points 90, 66, 51.6 and 42.96 at 0, 2, 4 and 6 minutes below it. At 6 minutes the exact value is 48.07, so Euler is 5.11 too low](../../systems-simulation/images/ssg418-m3-cooling.svg)

**Revise:** [[systems-simulation/47-simulating-continuous-systems|Simulating Continuous Systems]].

</details>

### (c) A step that is too big
<!-- q: open id="ab23f795" marks="5" -->

Take two Euler steps with $h = 12$ minutes instead. What goes wrong, and why? (5 marks)

<details><summary>Solution</summary>

**The first step (1 mark):**

$$\begin{aligned}
T_1 &= T_0 + h \times (-0.2)(T_0 - 30) &&\text{put in } T_0 = 90,\ h = 12 \\
T_1 &= 90 + 12 \times (-12) &&\text{multiply, then add} \\
T_1 &= \mathbf{-54\ ^\circ C}
\end{aligned}$$

**The second step (1 mark):**

$$\begin{aligned}
T_2 &= T_1 + h \times (-0.2)(T_1 - 30) &&\text{put in } T_1 = -54 \\
T_2 &= -54 + 12 \times (-0.2)(-84) &&\text{work out the slope} \\
T_2 &= -54 + 12 \times 16.8 &&\text{multiply, then add} \\
T_2 &= \mathbf{147.6\ ^\circ C}
\end{aligned}$$

**What goes wrong (1 mark):** the tea freezes, then boils. The numbers swing from side to side and get further from 30 each time, so the run is **unstable**.

**Why (2 marks).** Each step multiplies the distance from 30 °C by $1 - 0.2h$. With $h = 12$ that is $1 - 2.4 = -1.4$. The minus sign flips the side, and 1.4 is bigger than 1, so the distance grows. To shrink it, $h$ must be less than 10 minutes.

![Euler with a 12-minute step: the temperature goes from 90 to minus 54 to 147.6 degrees, swinging wider each time about the room's 30 degrees, while the exact curve falls smoothly to 30](../../systems-simulation/images/ssg418-m3-unstable.svg)

**Revise:** [[systems-simulation/47-simulating-continuous-systems|Simulating Continuous Systems]].

</details>

## Question 5

### (a) Two families of simulation language
<!-- q: open id="1a8e726c" marks="4" -->

What is a continuous system simulation language? How does it differ from a language like GPSS/H? (4 marks)

<details><summary>Solution</summary>

A **continuous system simulation language** is a language for models written as differential equations. You state how fast each variable changes, and the language steps them all through time. CSMP is the classic one, and Simulink is a modern relative **(1 mark)**.

**The differences (3 marks, 1 each):**

| | Continuous language | GPSS/H |
| --- | --- | --- |
| **The model is made of** | equations, with an integrator for each state | blocks that transactions move through |
| **Time moves** | in small steps of $h$ | by jumping from one event to the next |
| **Good for** | tanks, circuits, moving cars | banks, workshops, traffic queues |

**Revise:** [[systems-simulation/48-continuous-system-simulation-languages|Continuous System Simulation Languages]], [[systems-simulation/25-gpss-1|GPSS/H 1: Transactions, Resources and Blocks]].

</details>

### (b) A block on a spring
<!-- q: sketch id="3e470866" marks="7" -->

A block on a spring with a damper is pushed by a force $F$. Its position $x$ follows $2\ddot x + 6\dot x + 8x = F$. Rearrange the equation for $\ddot x$, then draw the integrator diagram a continuous language would use to find $x$. (7 marks)

<details><summary>Solution</summary>

**Rearrange (2 marks).** Get the highest derivative alone:

$$\begin{aligned}
2\ddot x + 6\dot x + 8x &= F &&\text{take } 6\dot x \text{ and } 8x \text{ to the right} \\
2\ddot x &= F - 6\dot x - 8x &&\text{divide both sides by 2} \\
\ddot x &= \mathbf{0.5F - 3\dot x - 4x}
\end{aligned}$$

![Integrator diagram: 0.5F enters a summing point whose output is x double dot. One integrator turns it into x dot, and a second turns that into x. x dot is fed back through a gain of 3, and x through a gain of 4, both subtracted at the summing point](../../systems-simulation/images/ssg418-m3-integrators.svg)

One mark for each point in the list **(5 marks)**.

**What to check in your drawing:**

- **Two** integrators in a row, because the equation has a second derivative.
- $\ddot x$ goes into the first, $\dot x$ comes out of it and into the second, and $x$ comes out of the second.
- A summing point makes $\ddot x$, and $F$ enters it through a gain of 0.5.
- $\dot x$ is fed back through 3 with a minus sign.
- $x$ is fed back through 4 with a minus sign.

**Revise:** [[systems-simulation/48-continuous-system-simulation-languages|Continuous System Simulation Languages]].

</details>

### (c) Which language?
<!-- q: open id="f29d6333" marks="4" -->

For each system, choose a continuous language or GPSS/H, and give a reason: (i) cars at a car wash; (ii) the charge on a phone's battery; (iii) patients in a clinic; (iv) the water behind a dam. (4 marks)

<details><summary>Solution</summary>

One mark each, only if the reason is given **(4 marks)**.

1. **Cars at a car wash: GPSS/H.** Cars come and go one at a time and wait for the wash.
2. **A battery's charge: continuous.** It rises and falls smoothly.
3. **Patients in a clinic: GPSS/H.** Each patient is a transaction that waits for a doctor.
4. **Water behind a dam: continuous.** The level changes smoothly with the rain and the outflow.

Ask one question: does the thing you are measuring **jump** or **flow**?

**Revise:** [[systems-simulation/03-systems-and-their-components|Systems and Their Components]], [[systems-simulation/48-continuous-system-simulation-languages|Continuous System Simulation Languages]].

</details>

## About this mock exam

This paper is ours. It covers topics in the SSG 418 outline that the past papers we hold don't ask, in the same format as Mock Exams 1 and 2: any four of five questions, 15 marks each, in 2 hours. No SSG 418 marks survive, so that format follows the SSG 517 paper. Every number is checked in `scripts/diagrams/ssg418_mocks.py`, which also draws the new pictures.
