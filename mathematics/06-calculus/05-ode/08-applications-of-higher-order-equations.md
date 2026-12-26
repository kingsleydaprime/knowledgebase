---
id: 96c58fc8-a97d-44aa-97a0-62a86178be32
---

# Applications of Higher-Order Equations

**A trolley on a spring and a circuit in a radio can obey the very same equation, with only the letters changed.**

## Before you start
<!-- bite: 32271c99-e739-4afe-a7d6-f35ecb4e1448 -->

- You can solve $ay'' + by' + cy = g$, with a start: [[mathematics/06-calculus/05-ode/06-constant-coefficients-1|Constant Coefficients 1]].
- You know Newton's second law, $F = ma$, and that a spring pulls with $kx$: [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].
- You know that the voltages round a loop add up to zero: [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

**After this lesson you will be able to:**

1. Write the second-order equation of a spring system and of a circuit.
2. Find the free response, the forced response and the total response.
3. Say which part dies away and which part stays.

## What a second-order model is
<!-- bite: e9f6879c-1432-4beb-99a0-bbb229e72519 -->

Push a loaded shopping trolley. It doesn't jump to a new speed at once, because it is heavy. If a spring holds it too, there are two places where energy can hide: in the **movement** and in the **spring**. The energy runs from one to the other.

> **A second-order system is a system whose behaviour is described by a second-order differential equation. It can store energy in two separate ways.**

Two stores, two starting facts, two constants. It is the same 2 every time.

The unknown is no longer $y$ of $x$. Time runs now, so we write $x(t)$ for a place, $q(t)$ for a charge, and

$$\dot{x} = \dfrac{dx}{dt} \qquad\qquad \ddot{x} = \dfrac{d^2x}{dt^2}$$

One dot is a speed, and two dots are an acceleration.

![A trolley between two pictures of energy: in the movement when it is fast, and in the spring when it is stretched.](../../images/ode-stores.svg)

## Think of it like this
<!-- bite: 4664e7aa-f56e-47b4-b0c4-166cc1d8b842 -->

You had ₦4,000 left from last month, and it is getting smaller every day. This month's money also comes in. What you have today is **what is left of the old money** plus **what has come from the new money**.

You can work out the two separately, and add them at the end. A linear system lets you do the same: one part comes from **how it started**, and the other from **what pushes it**.

Where it stops matching: money can't swing, and it can't be at −20 cm. A trolley can.

![Two buckets, old money and new money, pour into one bucket: what you have today.](../../images/ode-money.svg)

## The equation of a trolley
<!-- bite: e4dc7933-10fa-436e-b8bd-bd34d8fa24b3 -->

A trolley of mass $m$ rolls on a floor. A spring $k$ and a damper $b$ join it to the wall, and a force $F(t)$ pulls it. Measure $x$ from the place where the spring is relaxed.

Three forces act: $F$ pulls to the right, the spring pulls back with $kx$, and the damper (a piston in oil) pulls back with $b\dot{x}$.

$$\begin{aligned}
m\ddot{x} &= F - b\dot{x} - kx &&\text{add } b\dot{x} \text{ to both sides} \\
m\ddot{x} + b\dot{x} &= F - kx &&\text{add } kx \text{ to both sides} \\
m\ddot{x} + b\dot{x} + kx &= \mathbf{F(t)}
\end{aligned}$$

All of the trolley stands on the left, and the outside world stands on the right.

If the mass **hangs** from the spring, measure $x$ from the place where it hangs at rest. Then its weight cancels, and the equation is the same.

![A trolley joined to a wall by a spring and a damper. F pulls to the right, and k x and b x dot pull back.](../../images/ode-trolley.svg)

## The equation of a circuit
<!-- bite: 91f4278c-e3a1-4d51-8f23-9a9b098cbb3b -->

Now a battery $E$, a coil $L$, a resistor $R$ and a capacitor $C$ in one loop. Let $q$ be the charge on the capacitor. The current is how fast it grows: $i = \dot{q}$.

Go once round the loop. The three drops use up what the battery gives:

1. the coil takes $L\,\dfrac{di}{dt} = L\ddot{q}$,
2. the resistor takes $Ri = R\dot{q}$,
3. the capacitor takes $\dfrac{q}{C}$.

$$L\ddot{q} + R\dot{q} + \dfrac{1}{C}\,q = E(t)$$

Put it beside the trolley's equation. Only the letters are different!

| Trolley | Circuit | Its job |
| :---: | :---: | :--- |
| $x$, $\dot{x}$ | $q$, $i$ | what moves, and how fast |
| $m$ | $L$ | is slow to change |
| $b$ | $R$ | eats the energy |
| $k$ | $\dfrac1C$ | pushes back |
| $F$ | $E$ | pushes from outside |

![A loop with a battery, a coil L, a resistor R and a capacitor C. The current i goes round.](../../images/ode-rlc.svg)

## Free, forced and total response
<!-- bite: 70d4077f-e89b-4e25-82aa-a70810065fca -->

> **The free response is what a system does because of its starting state alone, with no input. It is also called the zero-input response.**

> **The forced response is what a system does because of its input alone, when it starts from rest at zero. It is also called the zero-state response.**

> **The total response of a linear system is the free response plus the forced response.**

An **input** is anything that pushes from outside: $F(t)$ or $E(t)$. The **starting state** is the place and the speed at $t = 0$.

Why may we just add them? Superposition. Put the sum into the equation: the free part gives 0, and the forced part gives $F$. At $t = 0$ the free part brings the real start, and the forced part brings 0 and 0. So the sum has the right input **and** the right start.

![Two experiments and their sum. Pulled and let go with no push. Pushed from rest. Pulled and pushed at the same time.](../../images/ode-fft.svg)

## Two ways to cut the same answer
<!-- bite: 7137b615-fb49-4876-acdc-a2e35349d395 -->

Is the free response the same as $x_h$? No! Be careful, because exams love this one. You can cut the total by its cause, or by its shape:

| Cut | First part | Second part |
| :--- | :--- | :--- |
| by its **cause** | free: from the start | forced: from the input |
| by its **shape** | $x_h$: the exponentials | $x_p$: the shape of the input |

The forced response has exponentials too! It begins at rest, so it needs its own $x_h$ to get from 0 to $x_p$.

In a system that settles, $x_h$ dies away. So there is a third pair of names:

> **The transient is the part of the response that dies away, and the steady state is the part that remains.**

The whole free response is transient. The forced response is a bit of both. More on transients is in [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

![The total response cut in two ways: free and forced on the left, x h and x p on the right. Both add up to the same curve.](../../images/ode-twocuts.svg)

## The method on one page
<!-- bite: d75e732d-84fe-49fe-9d27-a4f5409ad719 -->

1. **Model:** write $m\ddot{x} + b\dot{x} + kx = F$ (or its twin), and divide by $m$.
2. **Characteristic equation:** find the roots, and write $x_h$.
3. **Free response:** put $F = 0$. Use $x_h$ alone, with the **real** start.
4. **Forced response:** find $x_p$. Use $x_h + x_p$, with a start of **zero and zero**.
5. **Total:** add the two.
6. **Check** at $t = 0$, and for a very long time.

**Shortcut.** For a constant push $F$, $x_p = \dfrac{F}{k}$, because at rest only the spring holds.

**Want only the total?** Then use $x_h + x_p$ with the real start in one go. It's shorter.

![Six boxes in a row: model, roots, free, forced, total, check.](../../images/ode-applist.svg)

## Worked example 1: pulled and let go
<!-- bite: c8280392-2c05-406c-ab1d-b0532246601d -->

A 2 kg trolley has a spring of 10 N/m and a damper of 12 N·s/m. It is pulled 0.4 m from rest and let go, with no speed. Find its free response.

**What we know:** $m = 2$ kg, $b = 12$ N·s/m, $k = 10$ N/m, $F = 0$, $x(0) = 0.4$ m, $\dot{x}(0) = 0$. **What we want:** $r = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
mr^2 + br + k &= 0 &&\text{put the values in} \\
2r^2 + 12r + 10 &= 0 &&\text{divide both sides by 2} \\
r^2 + 6r + 5 &= 0 &&\text{factorise} \\
(r + 1)(r + 5) &= 0
\end{aligned}$$

So $r = \mathbf{-1}$ or $\mathbf{-5}$, and $x = C_1e^{-t} + C_2e^{-5t}$. The start gives $C_1 + C_2 = 0.4$ and $-C_1 - 5C_2 = 0$.

$$\begin{aligned}
C_1 + C_2 &= 0.4 &&\text{add } -C_1 - 5C_2 = 0 \text{ to it} \\
-4C_2 &= 0.4 &&\text{divide both sides by } -4 \\
C_2 &= \mathbf{-0.1}
\end{aligned}$$

$$\begin{aligned}
C_1 + C_2 &= 0.4 &&\text{put } C_2 = -0.1 \text{ in} \\
C_1 - 0.1 &= 0.4 &&\text{add 0.1 to both sides} \\
C_1 &= \mathbf{0.5}
\end{aligned}$$

$$\mathbf{x_\text{free} = 0.5e^{-t} - 0.1e^{-5t}} \text{ metres}$$

After 1 second it is at 0.183 m. It creeps home and never crosses the middle.

![The free response starts at 0.4 m with a flat top and creeps down, through 0.183 m at 1 second.](../../images/ode-ex81.svg)

## Worked example 2: pushed from rest
<!-- bite: 7665c18f-be4c-4fd1-a621-e4c360151e1a -->

The same trolley stands still at $x = 0$. At $t = 0$ a steady pull of 8 N begins. Find its forced response.

**What we know:** $F = 8$ N, $k = 10$ N/m, the same roots, $x(0) = 0$, $\dot{x}(0) = 0$. **What we want:** $x_p = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
x_p &= \dfrac{F}{k} &&\text{put the values in} \\
x_p &= \dfrac{8}{10} &&\text{divide} \\
x_p &= \mathbf{0.8 \text{ m}}
\end{aligned}$$

So $x = C_1e^{-t} + C_2e^{-5t} + 0.8$. The start gives $C_1 + C_2 = -0.8$ and $-C_1 - 5C_2 = 0$.

$$\begin{aligned}
C_1 + C_2 &= -0.8 &&\text{add } -C_1 - 5C_2 = 0 \text{ to it} \\
-4C_2 &= -0.8 &&\text{divide both sides by } -4 \\
C_2 &= \mathbf{0.2}
\end{aligned}$$

$$\begin{aligned}
C_1 + C_2 &= -0.8 &&\text{put } C_2 = 0.2 \text{ in} \\
C_1 + 0.2 &= -0.8 &&\text{take 0.2 from both sides} \\
C_1 &= \mathbf{-1}
\end{aligned}$$

$$\mathbf{x_\text{forced} = 0.8 - e^{-t} + 0.2e^{-5t}} \text{ metres}$$

After 1 second it is at 0.433 m, and in the end it rests at 0.8 m. There the spring pulls back with $10 \times 0.8 = 8$ N, exactly as much as we pull.

![The forced response starts at 0 with a flat foot and climbs towards 0.8 m, through 0.433 m at 1 second.](../../images/ode-ex82.svg)

## Worked example 3: both at once
<!-- bite: 7f713f15-ba69-4de9-8592-c2905d7ca856 -->

Now the trolley is pulled out to 0.4 m **and** the 8 N pull begins when we let go. Find the total response, and check it.

**What we know:** the free and the forced response of examples 1 and 2. **What we want:** $x_\text{total} = ?$

$$\begin{aligned}
x_\text{total} &= x_\text{free} + x_\text{forced} &&\text{put both in} \\
x_\text{total} &= 0.5e^{-t} - 0.1e^{-5t} + 0.8 - e^{-t} + 0.2e^{-5t} &&\text{collect the } e^{-t} \text{ terms} \\
x_\text{total} &= -0.5e^{-t} - 0.1e^{-5t} + 0.8 + 0.2e^{-5t} &&\text{collect the } e^{-5t} \text{ terms} \\
x_\text{total} &= \mathbf{0.8 - 0.5e^{-t} + 0.1e^{-5t}}
\end{aligned}$$

**Check at the start:** $0.8 - 0.5 + 0.1 = 0.4$ m. Good. **Check at the end:** both exponentials die, and 0.8 m is left. Good. At 1 second it is at 0.617 m, which is $0.183 + 0.433$ (rounded).

**Your turn.** The trolley starts at 0.4 m again, but now the pull is only 4 N. What does it do? Think before you calculate.

<details><summary>Check</summary>

It stays where it is! Now $x_p = \dfrac{4}{10}$, which is 0.4 m, and it is already there, with no speed. The free response goes down exactly as fast as the forced response comes up.

</details>

![Three curves: the free one falls from 0.4, the forced one climbs from 0, and their sum climbs from 0.4 to 0.8.](../../images/ode-ex83.svg)

## Worked example 4: a circuit that swings
<!-- bite: 9de63157-aedb-44f7-8960-a6bb9455095e -->

A 10 V battery is switched onto a coil of 1 H, a resistor of 6 Ω and a big capacitor of 0.04 F, all in one loop. Nothing is charged at the start, and no current flows. Find $q(t)$.

**What we know:** $L = 1$ H, $R = 6$ Ω, $\dfrac1C = 25$, $E = 10$ V, $q(0) = 0$, $\dot{q}(0) = 0$. **What we want:** $r = ?$, $q_p = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
r &= \dfrac{-R \pm \sqrt{R^2 - 4L/C}}{2L} &&\text{put the values in} \\
r &= \dfrac{-6 \pm \sqrt{6^2 - 4 \times 1 \times 25}}{2 \times 1} &&\text{square the 6} \\
r &= \dfrac{-6 \pm \sqrt{36 - 4 \times 1 \times 25}}{2 \times 1} &&\text{multiply under the root} \\
r &= \dfrac{-6 \pm \sqrt{36 - 100}}{2 \times 1} &&\text{subtract under the root} \\
r &= \dfrac{-6 \pm \sqrt{-64}}{2 \times 1} &&\text{take the root} \\
r &= \dfrac{-6 \pm 8i}{2 \times 1} &&\text{divide both terms by 2} \\
r &= \mathbf{-3 \pm 4i}
\end{aligned}$$

In the end nothing moves, and the capacitor alone holds the battery's 10 V:

$$\begin{aligned}
\dfrac{1}{C}\,q_p &= E &&\text{put the values in} \\
25q_p &= 10 &&\text{divide both sides by 25} \\
q_p &= \mathbf{0.4 \text{ C}}
\end{aligned}$$

Therefore $q = e^{-3t}(C_1\cos 4t + C_2\sin 4t) + 0.4$.

At $t = 0$: $C_1 + 0.4 = 0$, so $C_1 = \mathbf{-0.4}$. The current at $t = 0$ is $-3C_1 + 4C_2$:

$$\begin{aligned}
\dot{q}(0) &= -3C_1 + 4C_2 &&\text{put the values in} \\
0 &= -3(-0.4) + 4C_2 &&\text{multiply} \\
0 &= 1.2 + 4C_2 &&\text{take 1.2 from both sides} \\
-1.2 &= 4C_2 &&\text{divide both sides by 4} \\
\mathbf{-0.3} &= C_2
\end{aligned}$$

$$\mathbf{q = 0.4 - e^{-3t}(0.4\cos 4t + 0.3\sin 4t)} \text{ coulombs}$$

It started at zero, so this is a forced response. It climbs a little **past** 0.4 C, to 0.438 C at 0.79 s, and then settles.

![The charge climbs from 0, passes 0.4 a little, reaches 0.438 coulombs at 0.79 seconds, and settles at 0.4.](../../images/ode-ex84.svg)

## Worked example 5: a push that never stops
<!-- bite: 2cfbf9cc-21cf-422e-8643-749d543304a5 -->

A pump shakes the stand it is bolted to. With $x$ in millimetres, the stand obeys $\ddot{x} + 4\dot{x} + 3x = 20\cos t$, and it starts from rest. Find $x(t)$.

**What we know:** $r^2 + 4r + 3 = 0$ gives $r = -1$ and $-3$. Guess $x_p = A\cos t + B\sin t$. **What we want:** $A = ?$, $B = ?$, then $C_1 = ?$, $C_2 = ?$

Put the guess in. The cosines give $-A + 4B + 3A = 20$, so $2A + 4B = 20$. The sines give $-B - 4A + 3B = 0$, so $B = 2A$.

$$\begin{aligned}
2A + 4B &= 20 &&\text{put } B = 2A \text{ in} \\
2A + 8A &= 20 &&\text{collect like terms} \\
10A &= 20 &&\text{divide both sides by 10} \\
A &= \mathbf{2}
\end{aligned}$$

So $B = \mathbf{4}$, and $x = C_1e^{-t} + C_2e^{-3t} + 2\cos t + 4\sin t$. The start from rest gives $C_1 + C_2 = -2$ and $-C_1 - 3C_2 + 4 = 0$, which is $-C_1 - 3C_2 = -4$.

$$\begin{aligned}
C_1 + C_2 &= -2 &&\text{add } -C_1 - 3C_2 = -4 \text{ to it} \\
-2C_2 &= -6 &&\text{divide both sides by } -2 \\
C_2 &= \mathbf{3}
\end{aligned}$$

$$\begin{aligned}
C_1 + C_2 &= -2 &&\text{put } C_2 = 3 \text{ in} \\
C_1 + 3 &= -2 &&\text{take 3 from both sides} \\
C_1 &= \mathbf{-5}
\end{aligned}$$

$$x = \underbrace{-5e^{-t} + 3e^{-3t}}_{\text{transient}} + \underbrace{2\cos t + 4\sin t}_{\text{steady state}} \text{ millimetres}$$

After 5 seconds the transient is only 0.03 mm. The steady shaking goes on with the pump's rhythm, 4.47 mm to each side.

![The whole motion and its steady part. They are different for the first 3 seconds, and then the two curves lie on each other.](../../images/ode-ex85.svg)

## Worked example 6: a tablet
<!-- bite: e1ae40bc-4674-4c7d-a1aa-2eb5e7a00936 -->

You swallow a tablet with 80 mg of medicine. It goes from the stomach into the blood, and the body cleans it out of the blood. Suppose that both happen at a rate of 0.5 per hour. How much is in the blood, and when is it most?

Let $s$ be the amount in the stomach and $b$ the amount in the blood. In minus out gives $\dot{s} = -0.5s$ and $\dot{b} = 0.5s - 0.5b$. The second says $0.5s = \dot{b} + 0.5b$. Differentiate it once more, and put both in:

$$\begin{aligned}
\ddot{b} &= 0.5\dot{s} - 0.5\dot{b} &&\text{put } \dot{s} = -0.5s \text{ in} \\
\ddot{b} &= -0.5(0.5s) - 0.5\dot{b} &&\text{put } 0.5s = \dot{b} + 0.5b \text{ in} \\
\ddot{b} &= -0.5(\dot{b} + 0.5b) - 0.5\dot{b} &&\text{open the bracket} \\
\ddot{b} &= -0.5\dot{b} - 0.25b - 0.5\dot{b} &&\text{collect like terms} \\
\ddot{b} &= -\dot{b} - 0.25b &&\text{bring all to the left} \\
\ddot{b} + \dot{b} + 0.25b &= 0
\end{aligned}$$

**What we know:** $r^2 + r + 0.25 = (r + 0.5)^2 = 0$, so $r = -0.5$ twice. $b(0) = 0$. At the start all 80 mg are in the stomach, and half of that per hour moves on, so $\dot{b}(0) = 40$ mg per hour. **What we want:** $C_1 = ?$, $C_2 = ?$

$b = (C_1 + C_2t)e^{-0.5t}$. From $b(0) = 0$, $C_1 = \mathbf{0}$. Then the slope at 0 is $C_2$, so $C_2 = \mathbf{40}$.

$$\mathbf{b = 40t\,e^{-0.5t}} \text{ milligrams}$$

It is highest where the slope is 0:

$$\begin{aligned}
\dot{b} &= 40e^{-0.5t} - 20te^{-0.5t} &&\text{put } \dot{b} = 0 \text{ in} \\
0 &= 40e^{-0.5t} - 20te^{-0.5t} &&\text{divide both sides by } 20e^{-0.5t} \\
0 &= 2 - t &&\text{add } t \text{ to both sides} \\
t &= \mathbf{2 \text{ hours}}
\end{aligned}$$

$$\begin{aligned}
b &= 40t\,e^{-0.5t} &&\text{put } t = 2 \text{ in} \\
b &= 80\,e^{-1} &&\text{work out } e^{-1} \\
b &= 80 \times 0.3679 &&\text{multiply} \\
b &= \mathbf{29.4 \text{ mg}}
\end{aligned}$$

No spring and no wire anywhere, and still second order: the two stores are the stomach and the blood. (The numbers are only for practice. For a real tablet, ask the pharmacist.)

![The stomach empties while the blood fills. The blood is highest at 2 hours with 29.4 mg.](../../images/ode-ex86.svg)

## Read the behaviour from the roots
<!-- bite: 83f04f8a-ce33-4767-b549-fec67d1f8471 -->

You have now met all three rows of the root table on real things:

| Roots | Example | The free response |
| :--- | :--- | :--- |
| $-1$ and $-5$ | the trolley | creeps home |
| $-0.5$ twice | the tablet | one hump, no swing |
| $-3 \pm 4i$ | the circuit | swings, and dies |

Physics has names for these three (heavy, critical and light damping), and it shows how to choose the damper: [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

**And if the push has the system's own rhythm?** Without a damper, $\ddot{x} + 4x = 4\cos 2t$ has the roots $\pm 2i$, and $\cos 2t$ is already in $x_h$. That is a **clash**. So the answer has an extra $t$, $x_p = t\sin 2t$, and it grows and grows. The clash on paper is **resonance** in real life.

![The curve t sin 2t. It swings between two straight lines that open like a V.](../../images/ode-clash.svg)

## Common pitfalls
<!-- bite: c0d2dbb9-fd6e-4042-be3c-a01d10ac4fa6 -->

1. **Starting the forced response from the real start.** It always starts from zero and zero.
2. **Calling $x_h$ the free response.** The forced response has exponentials too.
3. **Forgetting to divide $F$ by $m$** when you divide the left side.
4. **Mixing units.** Centimetres in $x$ and metres in $k$ give nonsense.
5. **Using $C$ instead of $\dfrac1C$** in the circuit.
6. **Adding responses of a system that isn't linear.** Superposition is then not true.

## Check your understanding
<!-- bite: 57bf98fc-b3e7-4321-a4cd-900855c7ccf3 -->

1. <!-- q: mcq id="a8d8c593" -->
   A drone hangs still in the air. Then a gust of wind pushes it. Its movement after the gust begins is

   - [ ] a free response
   - [x] a forced response
   - [ ] neither of the two

   <details><summary>Answer</summary>

   It starts from rest at its place, and an input from outside, the wind, moves it.

   </details>

2. <!-- q: mcq id="ecda676b" -->
   In the twin equations of a trolley and a circuit, which part of the circuit does the job of the damper?

   - [ ] the coil
   - [x] the resistor
   - [ ] the capacitor

   <details><summary>Answer</summary>

   The resistor. Both turn energy into heat, and both stand in front of the speed: $b\dot{x}$ and $R\dot{q}$.

   </details>

3. <!-- q: gap id="ffdece2f" answers="free|zero-input;forced|zero-state" -->
   The ___ response comes from the starting state alone. The ___ response comes from the input alone.

   <details><summary>Answer</summary>

   Free, forced.

   </details>

4. <!-- q: open id="daed9064" -->
   Why may we find the free and the forced response separately and then add them? When may we not?

   <details><summary>Answer</summary>

   The equation is linear, so superposition holds. The free part gives 0 on the right side, and the forced part gives the input, so together they give the input. Their starts add up to the real start too. If the system isn't linear, for example with drag that grows with the square of the speed, the sum is no longer a solution.

   </details>

## Check your understanding: worked problems
<!-- bite: e6488d0f-438c-4c24-a2aa-5148a21f21d6 -->

1. <!-- q: exact id="809dbeeb" answer="0.5" -->
   A 1 kg mass has a damper of 7 N·s/m and a spring of 10 N/m. It is pulled 0.3 m and let go, with no speed. Its free response is $C_1e^{-2t} + C_2e^{-5t}$. What is $C_1$?

   <details><summary>Answer</summary>

   **What we know:** $C_1 + C_2 = 0.3$, and $-2C_1 - 5C_2 = 0$. **What we want:** $C_1 = ?$

   $$\begin{aligned}
   C_1 + C_2 &= 0.3 &&\text{multiply both sides by 5} \\
   5C_1 + 5C_2 &= 1.5 &&\text{add } -2C_1 - 5C_2 = 0 \text{ to it} \\
   3C_1 &= 1.5 &&\text{divide both sides by 3} \\
   C_1 &= \mathbf{0.5}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="47c950ae" answer="0.4" -->
   $3\ddot{x} + 9\dot{x} + 50x = 20$, with $x$ in metres. At which $x$ does the system come to rest?

   <details><summary>Answer</summary>

   **What we know:** $F = 20$ N, $k = 50$ N/m. **What we want:** $x_p = ?$

   $$\begin{aligned}
   x_p &= \dfrac{F}{k} &&\text{put the values in} \\
   x_p &= \dfrac{20}{50} &&\text{divide} \\
   x_p &= \mathbf{0.4 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="9b89f825" answer="-5" -->
   A loop has a coil of 0.5 H, a resistor of 5 Ω and a capacitor with $\dfrac1C = 12.5$. Its characteristic equation has one repeated root. Which one?

   <details><summary>Answer</summary>

   **What we know:** $L = 0.5$ H, $R = 5$ Ω, $\dfrac1C = 12.5$. **What we want:** $r = ?$

   $$\begin{aligned}
   Lr^2 + Rr + \tfrac1C &= 0 &&\text{put the values in} \\
   0.5r^2 + 5r + 12.5 &= 0 &&\text{multiply both sides by 2} \\
   r^2 + 10r + 25 &= 0 &&\text{factorise} \\
   (r + 5)^2 &= 0
   \end{aligned}$$

   So $r = \mathbf{-5}$.

   </details>

4. <!-- q: exact id="67141345" answer="22.07277" sigfigs="3" -->
   A medicine in the blood obeys $\ddot{b} + 2\dot{b} + b = 0$ with $b(0) = 0$ and $\dot{b}(0) = 60$ mg per hour. How many milligrams are in the blood after 1 hour? Take $e^{-1} = 0.36788$.

   <details><summary>Answer</summary>

   **What we know:** $r = -1$ twice, so $b = (C_1 + C_2t)e^{-t}$. $b(0) = 0$ gives $C_1 = 0$, and then $\dot{b}(0) = C_2 = 60$. **What we want:** $b(1) = ?$

   $$\begin{aligned}
   b &= 60te^{-t} &&\text{put } t = 1 \text{ in} \\
   b &= 60 \times 0.36788 &&\text{multiply} \\
   b &= \mathbf{22.07 \text{ mg}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="81f49c23" answer="2.735759" sigfigs="3" -->
   A system has the free response $4e^{-2t}$ and the forced response $2(1 - e^{-2t})$. What is its total response at $t = 0.5$? Take $e^{-1} = 0.36788$, and round to 2 decimal places.

   <details><summary>Answer</summary>

   **What we know:** both parts, and $t = 0.5$, so $e^{-2t}$ is $e^{-1}$, or 0.36788. **What we want:** $x_\text{total} = ?$

   $$\begin{aligned}
   x_\text{total} &= 4e^{-2t} + 2(1 - e^{-2t}) &&\text{open the bracket} \\
   x_\text{total} &= 4e^{-2t} + 2 - 2e^{-2t} &&\text{collect like terms} \\
   x_\text{total} &= 2 + 2e^{-2t} &&\text{put the value in} \\
   x_\text{total} &= 2 + 2 \times 0.36788 &&\text{multiply} \\
   x_\text{total} &= 2 + 0.73576 &&\text{add} \\
   x_\text{total} &= \mathbf{2.74}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 6c77a8c0-56b5-4121-b849-f7956c7f78ba -->

1. <!-- card: id="f8db7f0f" --> What is the free response?

   <details><summary>Answer</summary>

   What a system does because of its starting state alone, with no input. Also called the zero-input response.

   </details>

2. <!-- card: id="069dd626" --> What is the forced response?

   <details><summary>Answer</summary>

   What a system does because of its input alone, from a start of zero. Also called the zero-state response.

   </details>

3. <!-- card: id="c9ed8ebf" --> What is the equation of a mass with a spring and a damper?

   <details><summary>Answer</summary>

   $m\ddot{x} + b\dot{x} + kx = F(t)$.

   </details>

4. <!-- card: id="7e08c171" --> What is the equation of a coil, a resistor and a capacitor in one loop?

   <details><summary>Answer</summary>

   $L\ddot{q} + R\dot{q} + \dfrac{q}{C} = E(t)$.

   </details>

5. <!-- card: id="e6859262" --> Where does a mass on a spring come to rest under a constant push $F$?

   <details><summary>Answer</summary>

   At $x = \dfrac{F}{k}$, where the spring pulls back exactly as hard.

   </details>

6. <!-- card: id="491b3608" --> What is the difference between transient and steady state?

   <details><summary>Answer</summary>

   The transient dies away, and the steady state remains.

   </details>

## Practice — independent task
<!-- bite: 7a9ded37-33dd-4e35-88c1-460e4584a2a3 -->

1. Hang something heavy, such as a full water bottle, from a rubber band.
2. Measure how far the band stretches, and find $k = \dfrac{mg}{\text{stretch}}$.
3. Write its equation without a damper, and find the roots.
4. Predict how long 10 swings take: one swing takes $\dfrac{2\pi}{\beta}$ seconds.
5. Pull the bottle down 2 cm, let go, and time 10 swings.

**Done when:** you have a predicted and a measured time side by side, and one reason why they differ.

## Before moving on
<!-- bite: c4d47a68-81b7-4935-a5c7-93f2b478e907 -->

You are done when you can, with the lesson closed:

- [ ] Write the equation of a trolley and of a circuit, and match their letters.
- [ ] Find the free, the forced and the total response.
- [ ] Say why the free response isn't simply $x_h$.
- [ ] Name the transient and the steady state in an answer.

In all of this, the mass stayed the same and the spring never got tired. But a rocket gets lighter while it flies, so its numbers change with time. **Next:** [[mathematics/06-calculus/05-ode/09-variable-coefficients-and-cauchy-euler-equations|Variable Coefficients and Cauchy–Euler Equations]].

## Related
<!-- bite: 2d61501e-196d-4416-be6d-eb2b3a0a2bde -->

- [[control-theory/56-state-space-1|State Space 1]]: the same trolley as two first-order equations
- [[mechatronics/14-translational-systems|Translational Systems]]: equations for several masses at once
- [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]]: how to choose the damper, and what resonance does

## About this lesson
<!-- bite: 0265321a-a303-4da1-803a-3fec5eaf1b7d -->

**Level:** Intermediate in higher-order ODEs. **Covers:** second-order models of a spring system, a circuit and a tablet; the free, forced and total response; transient and steady state; and constant and swinging inputs. From the GEG 219 (Ordinary Differential Equations) outline, and "Solving the free and forced response of linear systems" in LAG-SSG 555. Every worked number is checked, and every picture drawn, by `scripts/diagrams/ode_lessons.py`.
