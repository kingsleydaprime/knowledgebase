---
id: 90ad2a55-16ce-4370-a37b-877366ee3dc9
kind: exam
minutes: 120
choose: 4
---

# SSG 418 Mock Exam 2: Models, Circuits and GPSS/H

This is a practice paper for SSG 418 (Systems Simulation I). It is built from the questions of the 2021/2022 exam that survive, with new numbers and a few parts of our own. It isn't the full 2021/2022 paper, because part of that paper is lost. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any four of the five questions**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes for each question. Take $g = 9.81$ m/s². The app counts your best four questions. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Model, simulation and the real thing
<!-- q: open id="53a61cdb" marks="5" -->

Define a model and a simulation. Then compare experimenting on the real system with simulating it, giving three differences. (5 marks)

<details><summary>Solution</summary>

**The definitions (2 marks, 1 each):**

- A **model** is a representation of something, real or imagined, used in place of the real thing to understand it better.
- A **simulation** is the imitation of how a real-world process or system operates over a period of time.

So the model is what you build, and the simulation is what happens when you set it running.

**Three differences (3 marks, 1 each),** any three:

| | Experiment on the real system | Simulate it |
| --- | --- | --- |
| **Cost and risk** | can be expensive or dangerous | cheap and safe |
| **Time** | runs at the speed of real life | a year can pass in seconds |
| **Repeating it** | the same day never comes twice | the same random numbers give the same day again |
| **Truth** | the answer is about the real thing | the answer is only as good as the model and its data |

**Revise:** [[systems-simulation/01-what-simulation-is|What Simulation Is]], [[systems-simulation/02-when-to-simulate|When to Simulate]].

</details>

### (b) The ways to study a system
<!-- q: sketch id="c842f6ed" marks="4" -->

Draw a tree that shows the ways to study a system. (4 marks)

<details><summary>Solution</summary>

![A tree of the ways to study a system: experiment with the actual system or with a model; a model is physical or mathematical; a mathematical model is solved by an analytical solution or by simulation](../../systems-simulation/images/ss-ways-to-study.svg)

One mark for each point in the list **(4 marks)**.

**What to check in your drawing:**

- The system is at the top, and everything branches from it.
- The first split is **the actual system** or **a model** of it.
- The model splits into **physical** or **mathematical**.
- The mathematical model splits into **an analytical solution** (a formula) or **simulation**.

**Revise:** [[systems-simulation/01-what-simulation-is|What Simulation Is]].

</details>

### (c) Three systems, taken apart
<!-- q: open id="3a168ba2" marks="6" -->

For an inventory (a shop's store of rice), a production line that fills bottles, and a bank, give one entity, one attribute, one activity, one event and one state variable each. (6 marks)

<details><summary>Solution</summary>

Two marks for each system **(6 marks, 2 each)**: 2 if all five are right, 1 if three or four are.

| System | Entity | Attribute | Activity | Event | State variable |
| --- | --- | --- | --- | --- | --- |
| **Inventory** | a bag of rice | its weight | taking bags out | a customer's order comes in | the number of bags left |
| **Production line** | a bottle | its size | filling | a bottle is full | the number of bottles waiting |
| **Bank** | a customer | their account type | being served | a customer arrives | the number of customers waiting |

Other answers are fine if they pass two tests:

- An **attribute** belongs to one entity. A **state variable** describes the whole system at one moment.
- An **activity** lasts for a time. An **event** happens at an instant.

**Revise:** [[systems-simulation/03-systems-and-their-components|Systems and Their Components]].

</details>

## Question 2

### (a) Two principles and a procedure
<!-- q: open id="76a1d1f3" marks="5" -->

State the two kinds of relationship used to build a mathematical model from first principles, with an example of each. Then give the procedure for building one. (5 marks)

<details><summary>Solution</summary>

**The two principles (2 marks, 1 each):**

1. **Conservation laws:** what goes in, less what comes out, is what builds up. Example: the water in a tank, or Kirchhoff's laws in a circuit.
2. **Constitutive relationships:** a rule that links two variables at every instant. Example: Ohm's law, $V = IR$.

**The procedure (3 marks, 1 each):**

1. Write the balance equations.
2. Add constitutive relationships to link the variables.
3. Check the units: every term that is added must have the same unit, and so must both sides.

**Revise:** [[systems-simulation/05-modelling-2|Modelling 2: Mathematical Models From First Principles]].

</details>

### (b) Discrete or continuous?
<!-- q: open id="5974f17c" marks="4" -->

Say whether each is discrete or continuous, with a reason: dropping bombs on a target, tossing a coin, water running from a tap, light from a bulb. (4 marks)

<details><summary>Solution</summary>

One mark each, only if the reason is given **(4 marks)**.

1. **Dropping bombs: discrete.** Bombs fall one at a time, and the number of hits goes 0, 1, 2. It is never 1.5.
2. **Tossing a coin: discrete.** Each toss is a separate event with a separate result.
3. **Water from a tap: continuous.** The amount in the bucket rises smoothly, at every instant.
4. **Light from a bulb: continuous.** The bulb gives out light all the time it is on. (Switching it on is a discrete event.)

**Revise:** [[systems-simulation/03-systems-and-their-components|Systems and Their Components]].

</details>

### (c) A tank with a leak
<!-- q: open id="31c24bd6" marks="6" -->

A tank has a floor area of 2 m². Water runs in at a steady 0.006 m³/s. It leaks out at $\dfrac{h}{250}$ m³/s, where $h$ is the depth in metres. Use the procedure to build the model of the depth, then find the depth at which it settles. (6 marks)

<details><summary>Solution</summary>

$A$ is the floor area, so the volume of water is $V = Ah$.

**The balance and the link (4 marks):**

$$\begin{aligned}
\frac{dV}{dt} &= q_{in} - q_{out} &&\text{put in } V = Ah \\
A\frac{dh}{dt} &= q_{in} - q_{out} &&\text{put in } A = 2,\ q_{in} = 0.006,\ q_{out} = \frac{h}{250} \\
2\frac{dh}{dt} &= \mathbf{0.006 - \frac{h}{250}}
\end{aligned}$$

**The units (1 mark):** m² × m/s = m³/s on the left, and both terms on the right are m³/s. They match.

**Where it settles (1 mark).** When the depth stops changing, $\dfrac{dh}{dt} = 0$:

$$\begin{aligned}
0 &= 0.006 - \frac{h}{250} &&\text{add } \frac{h}{250} \text{ to both sides} \\
\frac{h}{250} &= 0.006 &&\text{multiply both sides by 250} \\
h &= \mathbf{1.5\ m}
\end{aligned}$$

![The leaking tank, with 0.006 cubic metres a second running in and h over 250 leaking out, beside a graph of its depth rising from 0 and flattening out at 1.5 metres](../../systems-simulation/images/ssg418-m2-tank.svg)

The graph is the model solved from an empty tank. The deeper the water, the faster it leaks, so the depth slows down as it nears 1.5 m.

**Revise:** [[systems-simulation/05-modelling-2|Modelling 2: Mathematical Models From First Principles]].

</details>

## Question 3

A bob of mass $m$ hangs on a light rod of length $l$. The rod hangs from a support that moves sideways, and $u$ is the sideways position of the support. The rod makes an angle $\theta$ with the vertical, and there is no friction.

### (a) The forces
<!-- q: sketch id="59bc5ac4" marks="4" -->

Draw the pendulum, showing $u$, $l$, $\theta$ and the forces on the bob. Then write the bob's sideways position $y$ and its height $z$, measured from the support's level. (4 marks)

<details><summary>Solution</summary>

![A pendulum hanging from a support that moves sideways: the support is at u, the bob at y, the rod of length l makes angle theta with the vertical, and the rod tension F and the weight mg act on the bob](../../systems-simulation/images/ss-05a-pendulum.svg)

**What to check in your drawing (2 marks):**

- The support at $u$, the rod of length $l$, and the angle $\theta$ measured from the **vertical**.
- Two forces on the bob: the tension $F$ along the rod, towards the support, and the weight $mg$, straight down.

**The positions (2 marks, 1 each):** $y = u + l\sin\theta$ and $z = -l\cos\theta$. The height is negative because the bob hangs below the support.

**Revise:** [[systems-simulation/06-models-of-technical-systems|Models of Technical Systems: Second-Order Circuits and the Moving Pendulum]].

</details>

### (b) The equation of motion
<!-- q: open id="1d82c3cb" marks="7" -->

Derive the equation of motion of the pendulum, in terms of $\theta$ and $u$ only. (7 marks)

<details><summary>Solution</summary>

A dot means "rate of change", so $\ddot y$ is the bob's sideways acceleration.

**Newton's second law, both ways (2 marks):**

$$\begin{aligned}
m\ddot y &= -F\sin\theta \\
m\ddot z &= F\cos\theta - mg
\end{aligned}$$

**Get rid of $F$ (2 marks).** Multiply the first by $\cos\theta$ and the second by $\sin\theta$, then add. The two $F$ terms cancel:

$$\begin{aligned}
m\ddot y\cos\theta + m\ddot z\sin\theta &= -mg\sin\theta &&\text{divide both sides by } m \\
\ddot y\cos\theta + \ddot z\sin\theta &= -g\sin\theta
\end{aligned}$$

**The accelerations (2 marks).** Differentiate $y = u + l\sin\theta$ and $z = -l\cos\theta$ twice:

$$\begin{aligned}
\ddot y &= \ddot u + l\ddot\theta\cos\theta - l\dot\theta^2\sin\theta \\
\ddot z &= l\ddot\theta\sin\theta + l\dot\theta^2\cos\theta
\end{aligned}$$

**Put them in (1 mark).** The $\dot\theta^2$ terms cancel:

$$\begin{aligned}
\ddot u\cos\theta + l\ddot\theta(\cos^2\theta + \sin^2\theta) &= -g\sin\theta &&\text{use } \cos^2\theta + \sin^2\theta = 1 \\
\ddot u\cos\theta + l\ddot\theta &= -g\sin\theta &&\text{collect the } \theta \text{ terms on the left} \\
l\ddot\theta + g\sin\theta &= \mathbf{-\ddot u\cos\theta}
\end{aligned}$$

The mass has gone, so a heavy bob and a light one swing the same way.

**Revise:** [[systems-simulation/06-models-of-technical-systems|Models of Technical Systems: Second-Order Circuits and the Moving Pendulum]].

</details>

### (c) Small swings
<!-- q: open id="9bad8e38" marks="4" -->

Linearise the equation for small swings and write it in terms of $y$ and $u$. Then find the natural frequency and the period of a pendulum 0.8 m long. (4 marks)

<details><summary>Solution</summary>

**Linearise (2 marks).** For small $\theta$, $\sin\theta \approx \theta$ and $\cos\theta \approx 1$. From $y = u + l\sin\theta$, $\theta \approx \dfrac{y - u}{l}$, so $l\ddot\theta = \ddot y - \ddot u$:

$$\begin{aligned}
l\ddot\theta + g\theta &= -\ddot u &&\text{put in } l\ddot\theta = \ddot y - \ddot u \text{ and } \theta = \frac{y - u}{l} \\
\ddot y - \ddot u + \frac{g}{l}(y - u) &= -\ddot u &&\text{add } \ddot u \text{ to both sides} \\
\ddot y + \frac{g}{l}(y - u) &= 0 &&\text{move the second term to the right} \\
\ddot y &= \mathbf{\frac{g}{l}(u - y)}
\end{aligned}$$

**The natural frequency (1 mark):**

$$\begin{aligned}
\omega_n &= \sqrt{\frac{g}{l}} &&\text{put the values in} \\
\omega_n &= \sqrt{\frac{9.81}{0.8}} &&\text{divide, then take the square root} \\
\omega_n &= \mathbf{3.50\ rad/s}
\end{aligned}$$

**The period (1 mark):**

$$\begin{aligned}
T &= \frac{2\pi}{\omega_n} &&\text{put in } \omega_n \\
T &= \frac{2\pi}{3.50} &&\text{divide} \\
T &= \mathbf{1.79\ s}
\end{aligned}$$

**Revise:** [[systems-simulation/06-models-of-technical-systems|Models of Technical Systems: Second-Order Circuits and the Moving Pendulum]].

</details>

## Question 4

A voltage source $V_a$ feeds a resistor $R$. The resistor is in series with an inductor $L$ and a capacitor $C$, which are in parallel with each other.

### (a) The circuit
<!-- q: sketch id="0ae12958" marks="3" -->

Draw the circuit. Mark the source current $i$, the inductor current $i_L$, and the voltage $v$ across the parallel pair. (3 marks)

<details><summary>Solution</summary>

![The circuit: the source Va in series with the resistor R, then the capacitor C and the inductor L side by side between the same two points. The current i flows through R, iL flows down through L, and v is the voltage across both C and L](../../systems-simulation/images/ssg418-m2-circuit.svg)

One mark for each point in the list **(3 marks)**.

**What to check in your drawing:**

- $V_a$, $R$ and the pair form one loop, and $i$ flows through $R$.
- $L$ and $C$ join the same two points, so they share the voltage $v$.
- $i_L$ flows through $L$ only.

**Revise:** [[systems-simulation/06-models-of-technical-systems|Models of Technical Systems: Second-Order Circuits and the Moving Pendulum]].

</details>

### (b) The model for the inductor current
<!-- q: open id="0e53a928" marks="6" -->

Derive the differential equation for $i_L$. (6 marks)

<details><summary>Solution</summary>

**Three equations (3 marks, 1 each):**

1. **Voltages round the loop:** $V_a = Ri + v$.
2. **Currents where the pair joins:** $i = C\dot v + i_L$.
3. **The inductor:** $v = L\dot i_L$. Differentiate it: $\dot v = L\ddot i_L$.

**Put them together (3 marks):**

$$\begin{aligned}
V_a &= Ri + v &&\text{put in } i = C\dot v + i_L \\
V_a &= R(C\dot v + i_L) + v &&\text{put in } v = L\dot i_L \text{ and } \dot v = L\ddot i_L \\
V_a &= R(LC\,\ddot i_L + i_L) + L\dot i_L &&\text{open the bracket and put the terms in order} \\
V_a &= \mathbf{RLC\,\ddot i_L + L\,\dot i_L + R\,i_L}
\end{aligned}$$

**Revise:** [[systems-simulation/06-models-of-technical-systems|Models of Technical Systems: Second-Order Circuits and the Moving Pendulum]].

</details>

### (c) Switching it on
<!-- q: open id="3df01827" marks="6" -->

The values are $R = 125\ \Omega$, $L = 0.1$ H, $C = 10\ \mu$F and $V_a = 25$ V, and the source is switched on at $t = 0$ with no current flowing. The model divided by $RLC$ has $\omega_n^2 = \dfrac{1}{LC}$ and $2\zeta\omega_n = \dfrac{1}{RC}$. Find $\omega_n$, $\zeta$, the final inductor current, and its peak. The overshoot is $e^{-\zeta\pi/\sqrt{1 - \zeta^2}}$ of the final value. (6 marks)

<details><summary>Solution</summary>

**Natural frequency (1 mark):**

$$\begin{aligned}
\omega_n &= \frac{1}{\sqrt{LC}} &&\text{put the values in} \\
\omega_n &= \frac{1}{\sqrt{0.1 \times 10^{-5}}} &&\text{work it out} \\
\omega_n &= \mathbf{1000\ rad/s}
\end{aligned}$$

**Damping ratio (2 marks):**

$$\begin{aligned}
2\zeta\omega_n &= \frac{1}{RC} &&\text{divide both sides by } 2\omega_n \\
\zeta &= \frac{1}{2\omega_n RC} &&\text{put the values in} \\
\zeta &= \frac{1}{2 \times 1000 \times 125 \times 10^{-5}} &&\text{multiply out the bottom} \\
\zeta &= \frac{1}{2.5} &&\text{divide} \\
\zeta &= \mathbf{0.4}
\end{aligned}$$

**Final current (1 mark).** In the end nothing changes, so $\dot i_L$ and $\ddot i_L$ are 0:

$$\begin{aligned}
R\,i_L &= V_a &&\text{divide both sides by } R \\
i_L &= \frac{V_a}{R} &&\text{put the values in} \\
i_L &= \frac{25}{125} &&\text{divide} \\
i_L &= \mathbf{0.2\ A}
\end{aligned}$$

**The peak (2 marks):**

$$\begin{aligned}
\text{overshoot} &= e^{-\zeta\pi/\sqrt{1 - \zeta^2}} &&\text{put in } \zeta = 0.4 \\
\text{overshoot} &= e^{-0.4\pi/0.9165} &&\text{work it out} \\
\text{overshoot} &= \mathbf{0.254}
\end{aligned}$$

$$\begin{aligned}
\text{peak} &= \text{final} \times (1 + \text{overshoot}) &&\text{put the values in} \\
\text{peak} &= 0.2 \times 1.254 &&\text{multiply} \\
\text{peak} &= \mathbf{0.251\ A}
\end{aligned}$$

![The inductor current against time. It rises from 0 to a peak of 0.251 ampere at 3.4 milliseconds, then swings about 0.2 ampere and settles there](../../systems-simulation/images/ssg418-m2-current.svg)

The graph is the model stepped through time on a computer. It peaks and settles where the formulas say.

**Revise:** [[systems-simulation/06-models-of-technical-systems|Models of Technical Systems: Second-Order Circuits and the Moving Pendulum]].

</details>

## Question 5

One repairman runs a TV repair shop. Three kinds of job come in:

| Job | Arrives every | Takes | Rule |
| --- | --- | --- | --- |
| Overhaul | $40 \pm 8$ hours | $10 \pm 1$ hours | lowest priority |
| Customer's own set | $5 \pm 1$ hours | $120 \pm 30$ minutes | goes before overhauls |
| On-the-spot repair | $90 \pm 10$ minutes | $15 \pm 5$ minutes | done at once: he drops any other kind of job, then goes back to it |

All the times are uniform.

### (a) Waiting or interrupting
<!-- q: open id="41f05190" marks="4" -->

Explain the difference between the GPSS/H blocks `SEIZE` and `PREEMPT`. Then use it: the repairman starts a customer's set at 9:00 that needs 120 minutes of work. An on-the-spot job comes in at 10:00 and takes 15 minutes. When is the customer's set finished? (4 marks)

<details><summary>Solution</summary>

**SEIZE (1 mark)** takes a facility if it is free. If it is busy, the new job waits, however important it is.

**PREEMPT (1 mark)** takes the facility even when it is busy. The job being done is stopped and set aside, and `RETURN` gives the facility back so that it can carry on. With `PR` written after the name, as in `PREEMPT MAN,PR`, only a job of higher priority may interrupt.

**The set (2 marks).** By 10:00 he has done 60 minutes of the 120. He stops for 15 minutes, starts again at 10:15, and does the 60 minutes that are left. The set is finished at **11:15**.

![A timeline from 9:00 to 11:15: the customer's set is worked on from 9:00 to 10:00, the on-the-spot job from 10:00 to 10:15, then the customer's set again from 10:15 to 11:15](../../systems-simulation/images/ssg418-m2-interrupt.svg)

The set doesn't start again from the beginning. It only does the work that was left.

**Revise:** [[systems-simulation/25-gpss-1|GPSS/H 1: Transactions, Resources and Blocks]], [[systems-simulation/50-gpss-3|GPSS/H 3]].

</details>

### (b) The GPSS/H model
<!-- q: open id="d77547fa" marks="8" -->

Write a GPSS/H model of the shop that runs for 2000 working hours. (8 marks)

<details><summary>Solution</summary>

Use **one time unit, the minute**, for everything: 40 hours is 2400 minutes, and 2000 hours is 120000 minutes. The fifth operand of `GENERATE` is the **priority**. The empty places between the commas are operands left at their usual values.

```text
        SIMULATE
* Overhauls: priority 1
        GENERATE   2400,480,,,1
        QUEUE      OVERQ
        SEIZE      MAN
        DEPART     OVERQ
        ADVANCE    600,60
        RELEASE    MAN
        TERMINATE
* Customers' own sets: priority 2
        GENERATE   300,60,,,2
        QUEUE      SETQ
        SEIZE      MAN
        DEPART     SETQ
        ADVANCE    120,30
        RELEASE    MAN
        TERMINATE
* On-the-spot repairs: priority 3, and they interrupt
        GENERATE   90,10,,,3
        QUEUE      SPOTQ
        PREEMPT    MAN,PR
        DEPART     SPOTQ
        ADVANCE    15,5
        RETURN     MAN
        TERMINATE
* The timer: one transaction ends the run
        GENERATE   120000
        TERMINATE  1
        START      1
        END
```

![Block diagram of the shop as three columns and a timer. Overhauls and customers' sets each go through GENERATE, QUEUE, SEIZE, DEPART, ADVANCE, RELEASE and TERMINATE. On-the-spot repairs use PREEMPT and RETURN in place of SEIZE and RELEASE. The timer is GENERATE 120000 then TERMINATE 1](../../systems-simulation/images/ssg418-m2-shop.svg)

- One segment for each kind of job, all using the same `MAN` **(2 marks)**.
- The right times, all in minutes **(2 marks)**.
- The priorities, in the right order **(1 mark)**.
- `PREEMPT` and `RETURN` for the on-the-spot jobs **(2 marks)**.
- The timer, with `TERMINATE 1` there and a plain `TERMINATE` everywhere else **(1 mark)**.

If the jobs also had `TERMINATE 1`, the first one finished would end the run.

**Revise:** [[systems-simulation/25-gpss-1|GPSS/H 1: Transactions, Resources and Blocks]], [[systems-simulation/26-gpss-2|GPSS/H 2: Two Complete Models]], [[systems-simulation/50-gpss-3|GPSS/H 3]].

</details>

### (c) Can one man cope?
<!-- q: open id="5f6ec5d7" marks="3" -->

What fraction of the time do you expect the repairman to be busy? Can he cope? (3 marks)

<details><summary>Solution</summary>

Each kind of job keeps him busy for its mean time divided by the mean gap between arrivals. Add the three **(2 marks)**:

$$\begin{aligned}
\rho &= \rho_{overhaul} + \rho_{set} + \rho_{spot} &&\text{put in mean time over mean gap, in minutes} \\
\rho &= \frac{600}{2400} + \frac{120}{300} + \frac{15}{90} &&\text{divide} \\
\rho &= 0.25 + 0.4 + 0.167 &&\text{add} \\
\rho &= \mathbf{0.817}
\end{aligned}$$

**Yes, he can cope (1 mark).** He is busy about 82% of the time, which is below 1, so the work doesn't pile up for ever. The overhauls will wait longest, because every other job goes first.

If the report from the model gave a utilisation far from 0.817, look for a mistake, such as hours and minutes mixed up.

**Revise:** [[systems-simulation/26-gpss-2|GPSS/H 2: Two Complete Models]], [[systems-simulation/14-measuring-a-queue-1|Measuring a Queue 1: The Performance Measures]].

</details>

## About this mock exam

This paper is ours. These parts come from the 2021/2022 SSG 418 paper: all of Question 1, Question 2 (a) and (b), the pendulum in Question 3, the circuit in Question 4 and the repair shop in Question 5. We added the leaking tank, the lengths and circuit values, the 9:00 job, the 2000 hours and the repairman's load, and the wording and marks are ours. The "any four of five in 2 hours" rule follows the SSG 517 paper. The GPSS/H model hasn't been run in GPSS/H; a Python simulation of the same shop agrees with the 0.817. Every number is checked in `scripts/diagrams/ssg418_mocks.py`, which also draws the new pictures.
