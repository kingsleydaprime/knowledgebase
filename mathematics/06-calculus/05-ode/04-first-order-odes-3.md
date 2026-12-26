---
id: 5c845961-f899-455a-9098-65c20a022e35
---

# First-Order ODEs 3: Picard's Method and Applications

**When no formula comes out, you can guess the answer and let the equation itself correct your guess.**

## Before you start
<!-- bite: ae9cedf2-2e8a-4b73-8ea9-5b64d5579fd7 -->

- You can separate variables: [[mathematics/06-calculus/05-ode/02-first-order-odes-1|First-Order ODEs 1]].
- You can use an integrating factor: [[mathematics/06-calculus/05-ode/03-first-order-odes-2|First-Order ODEs 2]].

**After this lesson you will be able to:**

1. Turn a differential equation with a starting value into an integral equation.
2. Improve a guess step by step with Picard's method.
3. Say when a solution exists, and when it is the only one.
4. Write and solve the equation of a thing that cools, mixes, charges or grows.

## What Picard's method is
<!-- bite: de2781f5-785a-46e6-ab0e-c76f800e44e1 -->

All our methods so far need a kind equation. $\dfrac{dy}{dx} = x + y^2$ is not kind. It doesn't separate, it isn't linear, and it isn't homogeneous. Yet water would still flow and tea would still cool if they followed it, so a solution must be there. We only can't write it down.

Émile Picard had an idea around 1890: **start with a bad guess, and repair it again and again.**

> **Picard's iterative method solves $\dfrac{dy}{dx} = f(x, y)$, $y(x_0) = y_0$, by building a sequence of functions $y_0, y_1, y_2, \ldots$, where each one is found by integrating the equation with the one before it.**

"Iterative" sounds like a disease. It only means "done again and again". And a **sequence** is a row of things in order: guess 0, guess 1, guess 2.

![Three guesses, each one closer to the thick true curve. The first is a flat line.](../../images/ode-picard.svg)

## Think of it like this
<!-- bite: a4410e5a-5281-4715-87c0-dde295397779 -->

You go to a tailor. The first cut is only a rough one, from your measurements. You try it on, they mark it with chalk and sew again. You try it once more, and there is less chalk this time. After three or four fittings it sits well, and nobody asks for a fifth.

The first cut is your first guess. **Trying it on is putting the guess into the equation.** The chalk marks are the difference.

Where it stops matching: a tailor can lose patience or finish the cloth. Under a condition that you will meet below, Picard's fittings always come closer, as near as you want.

## Turn it into an integral
<!-- bite: ba4b1e5d-959d-4cd6-bcf2-90b985696706 -->

Here is the step that makes it possible. Start from the equation, and integrate both sides from $x_0$ to $x$:

$$\begin{aligned}
\dfrac{dy}{dx} &= f(x, y) &&\text{integrate both sides from } x_0 \text{ to } x \\
y(x) - y_0 &= \int_{x_0}^{x} f(t, y(t))\,dt &&\text{add } y_0 \text{ to both sides} \\
y(x) &= y_0 + \int_{x_0}^{x} f(t, y(t))\,dt
\end{aligned}$$

Inside the integral we write $t$, because $x$ is already busy: it is the end of the road.

In words: **where you are = where you started + all the changes on the way.**

But there is a joke in it: the $y$ that we want is also inside the integral. We would need the answer to find the answer. So Picard says: put a **guess** inside, and a better one comes out.

$$y_{n+1}(x) = y_0 + \int_{x_0}^{x} f(t, y_n(t))\,dt$$

![The area under the rate curve from the start to x is added to the starting value to give y at x.](../../images/ode-integral.svg)

## Picard on one page
<!-- bite: 137ec6cc-5cc1-41eb-ac82-0b64835166b8 -->

1. **First guess:** the flat line $y_0$, the starting value.
2. **Put the last guess in** place of $y$ in $f(x, y)$, and write $t$ for $x$.
3. **Integrate** from $x_0$ to $x$.
4. **Add the starting value** $y_0$. That is your next guess.
5. Go back to 2, and stop when two guesses in a row agree closely enough.

**Traps:**

- You add the **starting value** each time, not the last guess.
- No $+\,C$ here. The limits of the integral have already used the starting value.
- Every guess must still pass through the start. If it doesn't, look for the mistake there.

![A loop: put the guess in, integrate from the start to x, add the starting value, and a better guess goes round again.](../../images/ode-picloop.svg)

## Worked example 1: meeting an old friend
<!-- bite: a0c082a3-3189-489d-94e1-b9f944de711f -->

Find three Picard steps for $\dfrac{dy}{dx} = y$, with $y = 1$ at $x = 0$.

**What we know:** $f(x, y) = y$, $x_0 = 0$, $y_0 = 1$. **What we want:** $y_1 = ?$, $y_2 = ?$, $y_3 = ?$

$$\begin{aligned}
y_1 &= 1 + \int_0^x y_0\,dt &&\text{put } y_0 = 1 \text{ in} \\
y_1 &= 1 + \int_0^x 1\,dt &&\text{integrate} \\
y_1 &= \mathbf{1 + x}
\end{aligned}$$

$$\begin{aligned}
y_2 &= 1 + \int_0^x y_1\,dt &&\text{put } y_1 = 1 + t \text{ in} \\
y_2 &= 1 + \int_0^x (1 + t)\,dt &&\text{integrate} \\
y_2 &= \mathbf{1 + x + \dfrac{x^2}{2}}
\end{aligned}$$

$$\begin{aligned}
y_3 &= 1 + \int_0^x y_2\,dt &&\text{put } y_2 = 1 + t + \dfrac{t^2}{2} \text{ in} \\
y_3 &= 1 + \int_0^x \left(1 + t + \dfrac{t^2}{2}\right)dt &&\text{integrate} \\
y_3 &= \mathbf{1 + x + \dfrac{x^2}{2} + \dfrac{x^3}{6}}
\end{aligned}$$

We know the true answer: it is $e^x$. At $x = 1$ the guesses give 2, 2.5 and 2.667, and $e = 2.718$. Every fitting sits better.

![The three guesses and the thick curve e to the x. At x = 1 they are 2, 2.5 and 2.667, and the curve is at 2.718.](../../images/ode-ex41.svg)

## Worked example 2: the sum that wouldn't separate
<!-- bite: d9e1cb7d-21ce-4af3-b0b5-27e4f8453f7b -->

Find two Picard steps for $\dfrac{dy}{dx} = x + y$, with $y = 1$ at $x = 0$.

**What we know:** $f(x, y) = x + y$, $x_0 = 0$, $y_0 = 1$. **What we want:** $y_1 = ?$, $y_2 = ?$

$$\begin{aligned}
y_1 &= 1 + \int_0^x (t + y_0)\,dt &&\text{put } y_0 = 1 \text{ in} \\
y_1 &= 1 + \int_0^x (t + 1)\,dt &&\text{integrate} \\
y_1 &= \mathbf{1 + x + \dfrac{x^2}{2}}
\end{aligned}$$

$$\begin{aligned}
y_2 &= 1 + \int_0^x (t + y_1)\,dt &&\text{put } y_1 = 1 + t + \dfrac{t^2}{2} \text{ in} \\
y_2 &= 1 + \int_0^x \left(t + 1 + t + \dfrac{t^2}{2}\right)dt &&\text{collect the two } t \\
y_2 &= 1 + \int_0^x \left(1 + 2t + \dfrac{t^2}{2}\right)dt &&\text{integrate} \\
y_2 &= \mathbf{1 + x + x^2 + \dfrac{x^3}{6}}
\end{aligned}$$

At $x = 0.5$ this gives 1.771. The integrating factor from the last lesson gives the true solution, $2e^x - x - 1$, and there it is 1.797. Two steps, and we are only 0.026 away.

![Two guesses and the true curve. At x = 0.5 the second guess is 1.771 and the truth is 1.797.](../../images/ode-ex42.svg)

## Worked example 3: the unkind one
<!-- bite: 3dfd3c15-29a2-46fc-8baa-698cbf175c69 -->

Now the equation that beat every method. Find two Picard steps for $\dfrac{dy}{dx} = x + y^2$, with $y = 0$ at $x = 0$.

**What we know:** $f(x, y) = x + y^2$, $x_0 = 0$, $y_0 = 0$. **What we want:** $y_1 = ?$, $y_2 = ?$

$$\begin{aligned}
y_1 &= 0 + \int_0^x (t + y_0^2)\,dt &&\text{put } y_0 = 0 \text{ in} \\
y_1 &= 0 + \int_0^x t\,dt &&\text{integrate} \\
y_1 &= \mathbf{\dfrac{x^2}{2}}
\end{aligned}$$

$$\begin{aligned}
y_2 &= 0 + \int_0^x (t + y_1^2)\,dt &&\text{put } y_1 = \dfrac{t^2}{2} \text{ in} \\
y_2 &= 0 + \int_0^x \left(t + \left(\dfrac{t^2}{2}\right)^2\right)dt &&\text{square} \\
y_2 &= 0 + \int_0^x \left(t + \dfrac{t^4}{4}\right)dt &&\text{integrate} \\
y_2 &= \mathbf{\dfrac{x^2}{2} + \dfrac{x^5}{20}}
\end{aligned}$$

At $x = 1$ the two guesses are 0.5 and 0.55. A computer that walks in ten thousand tiny steps finds 0.557. So with two easy integrals we know a number that no ordinary formula gives.

![Two guesses and the computed curve. At x = 1 they are 0.5, 0.55 and 0.557.](../../images/ode-ex43.svg)

## Does a solution always exist?
<!-- bite: 6fc44a5f-6e74-4a86-a4af-7042ee595f1a -->

Picard wanted to know when his fittings must come closer. The answer became a famous theorem.

> **If $f(x, y)$ and $\dfrac{\partial f}{\partial y}$ are continuous near the starting point, then the equation $\dfrac{dy}{dx} = f(x, y)$ has exactly one solution through that point, at least for a short distance on each side.**

In simple words: if the slope has no jumps, and doesn't go wild when $y$ changes a little, then there is **one** road out of the starting place. Not none, and not two.

What goes wrong without it? Take $\dfrac{dy}{dx} = 2\sqrt{y}$, with $y = 0$ at $x = 0$. The flat line $y = 0$ fits, and so does $y = x^2$. (Check: $2x = 2\sqrt{x^2}$.) Two roads from one place! The slope's own change is $\dfrac{\partial f}{\partial y} = \dfrac{1}{\sqrt{y}}$, and at $y = 0$ that is infinite.

An engineer needs this theorem. If one start could lead to two futures, no controller could predict anything.

![Left: one curve leaves the starting point. Right: from zero both the flat line and the parabola x squared leave.](../../images/ode-unique.svg)

## Building the equation of a real thing
<!-- bite: 48f6d22f-3af0-4a79-87fb-dfe85b0e1dc9 -->

Now to the real world. Nearly every first-order model is one sentence:

$$\text{rate of change} = \text{what comes in} - \text{what goes out}$$

1. **Name the thing** that changes, and give it a letter and a unit.
2. **Write what comes in** each second, and what goes out.
3. **Ask what each one depends on.** Often "out" depends on how much is there.
4. **Write the starting value.**
5. **Solve**, by separating or with the integrating factor.
6. **Check the end.** After a long time nothing changes, so put $\dfrac{dy}{dt} = 0$. Does that value make sense?

Step 6 catches most mistakes, and it takes ten seconds.

![A box with an arrow in and an arrow out. Below it: rate of change = in minus out.](../../images/ode-inout.svg)

## Worked example 4: tea that cools
<!-- bite: 3e526e8e-b4a0-4f25-b3b0-8c723eef6344 -->

You pour tea at 90°C in a room at 30°C. After 10 minutes it is at 60°C. How hot is it after 30 minutes?

Newton noticed that the rate of cooling depends on the **gap** between the thing and the room: $\dfrac{dT}{dt} = -k(T - T_r)$.

**What we know:** $T_r = 30$, $T(0) = 90$, $T(10) = 60$. **What we want:** $k = ?$, and $T(30) = ?$

Call the gap $G = T - 30$. The room doesn't change, so $\dfrac{dG}{dt} = \dfrac{dT}{dt}$:

$$\begin{aligned}
\dfrac{dG}{dt} &= -kG &&\text{divide both sides by } G \\
\dfrac{1}{G}\,\dfrac{dG}{dt} &= -k &&\text{multiply both sides by } dt \\
\dfrac{1}{G}\,dG &= -k\,dt &&\text{integrate both sides} \\
\ln G &= -kt + C &&\text{raise } e \text{ to both sides} \\
G &= e^{-kt + C} &&\text{split the power, and write } A \text{ for } e^C \\
G &= Ae^{-kt}
\end{aligned}$$

At the start the gap is 60, so $A = 60$. After 10 minutes the gap is 30:

$$\begin{aligned}
G &= 60e^{-kt} &&\text{put } t = 10 \text{ and } G = 30 \text{ in} \\
30 &= 60e^{-10k} &&\text{divide both sides by 60} \\
0.5 &= e^{-10k} &&\text{take ln of both sides} \\
-0.6931 &= -10k &&\text{divide both sides by } -10 \\
\mathbf{0.0693 \text{ per minute}} &= k
\end{aligned}$$

$$\begin{aligned}
T &= 30 + 60e^{-kt} &&\text{put } k \text{ and } t = 30 \text{ in} \\
T &= 30 + 60e^{-0.06931 \times 30} &&\text{multiply in the power} \\
T &= 30 + 60e^{-2.079} &&\text{work out the power} \\
T &= 30 + 60 \times 0.125 &&\text{multiply} \\
T &= 30 + 7.5 &&\text{add} \\
T &= \mathbf{37.5°\text{C}}
\end{aligned}$$

There is a quick way too: the gap halves every 10 minutes. 60, 30, 15, 7.5.

![The tea cools from 90 through 60 at 10 minutes and 45 at 20 to 37.5 at 30, towards the dashed room line at 30.](../../images/ode-ex44.svg)

## Worked example 5: salt in a tank
<!-- bite: 4ded56bf-b5f5-4099-af8c-487f56161119 -->

A tank holds 100 litres of clean water. Salt water with 3 grams in each litre runs in at 10 litres a minute. The tank is stirred, and 10 litres a minute run out. How much salt is in it after 10 minutes?

Let $S$ be the salt in grams. **In:** $10 \times 3 = 30$ grams a minute. **Out:** each litre in the tank holds $\dfrac{S}{100}$ grams, and 10 litres leave, so $\dfrac{10S}{100} = 0.1S$.

$$\dfrac{dS}{dt} = 30 - 0.1S$$

**What we know:** $\dfrac{dS}{dt} + 0.1S = 30$, so $P = 0.1$ and $\mu = e^{0.1t}$; $S(0) = 0$. **What we want:** $C = ?$, and $S(10) = ?$

$$\begin{aligned}
\dfrac{dS}{dt} + 0.1S &= 30 &&\text{multiply everything by } e^{0.1t} \\
\dfrac{d}{dt}\left(e^{0.1t}S\right) &= 30e^{0.1t} &&\text{integrate both sides} \\
e^{0.1t}S &= \dfrac{30e^{0.1t}}{0.1} + C &&\text{divide 30 by 0.1} \\
e^{0.1t}S &= 300e^{0.1t} + C &&\text{divide both sides by } e^{0.1t} \\
S &= 300 + Ce^{-0.1t} &&\text{put } t = 0 \text{ and } S = 0 \text{ in} \\
0 &= 300 + C &&\text{take 300 from both sides} \\
\mathbf{-300} &= C
\end{aligned}$$

$$\begin{aligned}
S &= 300 - 300e^{-0.1t} &&\text{put } t = 10 \text{ in} \\
S &= 300 - 300e^{-1} &&\text{work out the power} \\
S &= 300 - 300 \times 0.3679 &&\text{multiply} \\
S &= 300 - 110.4 &&\text{subtract} \\
S &= \mathbf{189.6 \text{ g}}
\end{aligned}$$

Check the end: after a long time $S = 300$ g. That is 3 g in each of 100 litres, the same as what runs in. Good.

![A stirred tank with pipes in and out, beside the salt curve that rises through 189.6 grams at 10 minutes towards 300.](../../images/ode-ex45.svg)

## Worked example 6: a capacitor that charges
<!-- bite: 0722ff4f-8054-4839-a75c-24a0f7989f50 -->

A **capacitor** stores electric charge, a bit like a tank stores water. A 12 V battery charges one through a resistor. $R = 2000$ ohms and $C_p = 0.001$ farads. What is the voltage $v$ on it after 4 seconds?

The circuit law gives $RC_p\dfrac{dv}{dt} + v = 12$. (We write $C_p$ for the capacitor, because $C$ is already our constant.)

**What we know:** $R = 2000$, $C_p = 0.001$, $v(0) = 0$. **What we want:** $\tau = ?$, and $v(4) = ?$

$$\begin{aligned}
\tau &= RC_p &&\text{put the values in} \\
\tau &= 2000 \times 0.001 &&\text{multiply} \\
\tau &= \mathbf{2 \text{ s}}
\end{aligned}$$

So the equation is $2\dfrac{dv}{dt} + v = 12$. Divide by 2, and $P = 0.5$, $\mu = e^{0.5t}$. It goes exactly as in example 5:

$$\begin{aligned}
\dfrac{dv}{dt} + 0.5v &= 6 &&\text{multiply everything by } e^{0.5t} \\
\dfrac{d}{dt}\left(e^{0.5t}v\right) &= 6e^{0.5t} &&\text{integrate both sides} \\
e^{0.5t}v &= 12e^{0.5t} + C &&\text{divide both sides by } e^{0.5t} \\
v &= 12 + Ce^{-0.5t} &&\text{put } t = 0 \text{ and } v = 0 \text{ in} \\
0 &= 12 + C &&\text{take 12 from both sides} \\
\mathbf{-12} &= C
\end{aligned}$$

$$\begin{aligned}
v &= 12 - 12e^{-0.5t} &&\text{put } t = 4 \text{ in} \\
v &= 12 - 12e^{-2} &&\text{work out the power} \\
v &= 12 - 12 \times 0.1353 &&\text{multiply} \\
v &= 12 - 1.62 &&\text{subtract} \\
v &= \mathbf{10.38 \text{ V}}
\end{aligned}$$

![A battery, a resistor and a capacitor in a loop, beside the voltage curve that passes 7.59 volts at 2 seconds and 10.38 at 4.](../../images/ode-ex46.svg)

## Worked example 7: a town that grows
<!-- bite: 0f35f197-e8a8-483d-92ab-d4dec269995e -->

A town has 5000 people and grows by 3% of itself each year. When will it have 10 000?

Here nothing goes out. The rate is $\dfrac{dP}{dt} = 0.03P$: more people, more babies.

**What we know:** $\dfrac{dP}{dt} = 0.03P$, $P(0) = 5000$, $P = 10\,000$ at the end. **What we want:** $t = ?$

It separates, exactly as the tea did, but the sign is plus: $P = Ae^{0.03t}$, and $A = 5000$.

$$\begin{aligned}
P &= 5000e^{0.03t} &&\text{put } P = 10\,000 \text{ in} \\
10\,000 &= 5000e^{0.03t} &&\text{divide both sides by 5000} \\
2 &= e^{0.03t} &&\text{take ln of both sides} \\
0.6931 &= 0.03t &&\text{divide both sides by 0.03} \\
\mathbf{23.1 \text{ years}} &= t
\end{aligned}$$

The 5000 cancelled. A town of 80 000 with the same 3% would also double in 23.1 years.

But nothing grows like this for ever. Land, food and water run out, and then the 3% itself gets smaller. The model is good for a while, not for eternity.

![The town grows from 5000 through 10 000 at 23.1 years, and would reach 20 000 at 46.2 years.](../../images/ode-ex47.svg)

## One curve behind them all
<!-- bite: 01c57f77-22fe-48e3-b3f5-7327eca2d464 -->

The tea, the salt and the capacitor were the same equation in three different clothes. Each one goes to a final value $y_\infty$, and the **gap** to it shrinks at a rate of its own size:

$$y = y_\infty + (y_0 - y_\infty)e^{-t/\tau}$$

- $y_0$ is the start, and $y_\infty$ is where it settles.
- $\tau$ ("tow", like *tau* in the Greek alphabet) is the **time constant**. The salt had $\tau = 10$ minutes and the capacitor $\tau = 2$ s.

| After | Part of the gap that is closed |
| :---: | :---: |
| $\tau$ | 63.2% |
| $2\tau$ | 86.5% |
| $3\tau$ | 95.0% |
| $5\tau$ | 99.3% |

So you can often write the answer without solving anything: find the start, the end and $\tau$. Look again at the capacitor: 4 seconds is $2\tau$, and 86.5% of 12 V is 10.38 V.

![The part of the gap that is closed against time in time constants: 63.2, 86.5, 95.0 and 99.3 per cent.](../../images/ode-tau.svg)

## Common pitfalls
<!-- bite: bd8400eb-6844-46c7-b5d8-e651bb3dbdae -->

1. **Adding the last guess instead of $y_0$** in Picard's method.
2. **Leaving $x$ inside the integral.** Write $t$ there, and put $x$ in at the end.
3. **Using the temperature instead of the gap.** Tea at 40°C in a room at 40°C doesn't cool.
4. **Mixing minutes and seconds** in one $k$ or $\tau$.
5. **Forgetting the division in the tank.** What leaves is the salt in **each litre**, times the litres that leave.
6. **Believing the growth curve for ever.**

## Check your understanding
<!-- bite: 6331db08-b45f-4fe3-b896-4751cafdf25f -->

1. <!-- q: mcq id="7c3b9670" -->
   What is usually the first guess in Picard's method for $y(0) = 4$?

   - [ ] $y = 0$
   - [x] the flat line $y = 4$
   - [ ] $y = 4x$

   <details><summary>Answer</summary>

   The flat line at the starting value. It passes through the start, and that is all we know at first.

   </details>

2. <!-- q: gap id="c5009fe9" answers="in;out" -->
   Most first-order models say: rate of change = what comes ___ minus what goes ___.

   <details><summary>Answer</summary>

   In, out.

   </details>

3. <!-- q: mcq id="9c695ed8" -->
   A cup of tea has a time constant of 15 minutes. How much of the gap to the room is closed after 15 minutes?

   - [ ] 50%
   - [x] about 63%
   - [ ] 100%

   <details><summary>Answer</summary>

   About 63%. After one time constant $e^{-1} = 0.368$ of the gap is left.

   </details>

4. <!-- q: open id="11abc720" -->
   What does Picard's theorem promise, and what does it ask for?

   <details><summary>Answer</summary>

   It promises exactly one solution through the starting point, at least for a short distance. It asks that $f(x, y)$ and $\dfrac{\partial f}{\partial y}$ are continuous near that point. In words, the slope must not jump, and it must not change infinitely fast with $y$.

   </details>

## Check your understanding: worked problems
<!-- bite: 74c7e1ae-8294-4de3-8c0d-55810635a946 -->

1. <!-- q: exact id="b0b3c0e6" answer="5" -->
   $\dfrac{dy}{dx} = 2y$, with $y = 1$ at $x = 0$. Find Picard's $y_2$, and give its value at $x = 1$.

   <details><summary>Answer</summary>

   **What we know:** $f = 2y$, $y_0 = 1$. **What we want:** $y_1 = ?$, $y_2 = ?$, and $y_2(1) = ?$

   $$\begin{aligned}
   y_1 &= 1 + \int_0^x 2y_0\,dt &&\text{put } y_0 = 1 \text{ in} \\
   y_1 &= 1 + \int_0^x 2\,dt &&\text{integrate} \\
   y_1 &= 1 + 2x
   \end{aligned}$$

   $$\begin{aligned}
   y_2 &= 1 + \int_0^x 2y_1\,dt &&\text{put } y_1 = 1 + 2t \text{ in} \\
   y_2 &= 1 + \int_0^x 2(1 + 2t)\,dt &&\text{open the bracket} \\
   y_2 &= 1 + \int_0^x (2 + 4t)\,dt &&\text{integrate} \\
   y_2 &= 1 + 2x + 2x^2 &&\text{put } x = 1 \text{ in} \\
   y_2 &= 1 + 2 + 2 &&\text{add} \\
   y_2 &= \mathbf{5}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="87f34c84" answer="40" -->
   Soup at 100°C stands in a room at 20°C. After 8 minutes it is at 60°C. How hot is it after 16 minutes, in °C?

   <details><summary>Answer</summary>

   **What we know:** $T_r = 20$; the gap is 80 at the start and 40 after 8 minutes. **What we want:** $T(16) = ?$

   The gap halves every 8 minutes. So after another 8 minutes it is 20.

   $$\begin{aligned}
   T &= T_r + G &&\text{put the values in} \\
   T &= 20 + 20 &&\text{add} \\
   T &= \mathbf{40°\text{C}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="eaeb4008" answer="250" -->
   A stirred tank holds 50 litres. Salt water with 5 grams a litre runs in at 2 litres a minute, and 2 litres a minute run out. How many grams of salt are in it after a very long time?

   <details><summary>Answer</summary>

   **What we know:** in: $2 \times 5 = 10$ grams a minute; out: $\dfrac{2S}{50} = 0.04S$. **What we want:** $S = ?$ when nothing changes any more

   $$\begin{aligned}
   \dfrac{dS}{dt} &= 10 - 0.04S &&\text{put } \dfrac{dS}{dt} = 0 \text{ in} \\
   0 &= 10 - 0.04S &&\text{add } 0.04S \text{ to both sides} \\
   0.04S &= 10 &&\text{divide both sides by 0.04} \\
   S &= \mathbf{250 \text{ g}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="951c88ea" answer="5.689085" sigfigs="3" -->
   A capacitor charges from 0 V towards 9 V with a time constant of 3 s. What is its voltage after 3 s? Use $e^{-1} = 0.3679$, and give 3 significant figures or more.

   <details><summary>Answer</summary>

   **What we know:** $v_0 = 0$, $v_\infty = 9$, $\tau = 3$ s, $t = 3$ s. **What we want:** $v = ?$

   $$\begin{aligned}
   v &= v_\infty + (v_0 - v_\infty)e^{-t/\tau} &&\text{put the values in} \\
   v &= 9 + (0 - 9)e^{-3/3} &&\text{subtract in the bracket} \\
   v &= 9 - 9e^{-3/3} &&\text{divide in the power} \\
   v &= 9 - 9e^{-1} &&\text{work out the power} \\
   v &= 9 - 9 \times 0.3679 &&\text{multiply} \\
   v &= 9 - 3.311 &&\text{subtract} \\
   v &= \mathbf{5.69 \text{ V}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="1775f2e3" answer="13.862944" sigfigs="3" -->
   Bacteria in a dish grow at the rate $\dfrac{dN}{dt} = 0.05N$, with $t$ in minutes. How many minutes do they need to double? Use $\ln 2 = 0.6931$, and give 3 significant figures or more.

   <details><summary>Answer</summary>

   **What we know:** $N = N_0e^{0.05t}$, and $N = 2N_0$ at the end. **What we want:** $t = ?$

   $$\begin{aligned}
   N &= N_0e^{0.05t} &&\text{put } N = 2N_0 \text{ in} \\
   2N_0 &= N_0e^{0.05t} &&\text{divide both sides by } N_0 \\
   2 &= e^{0.05t} &&\text{take ln of both sides} \\
   0.6931 &= 0.05t &&\text{divide both sides by 0.05} \\
   \mathbf{13.9 \text{ minutes}} &= t
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 8b8d185e-b597-4713-9411-42f74fa6c1a2 -->

1. <!-- card: id="63ae0477" --> State Picard's formula for the next guess.

   <details><summary>Answer</summary>

   $y_{n+1}(x) = y_0 + \displaystyle\int_{x_0}^{x} f(t, y_n(t))\,dt$

   </details>

2. <!-- card: id="3eae5935" --> When does $y' = f(x, y)$ have exactly one solution through a point?

   <details><summary>Answer</summary>

   When $f$ and $\dfrac{\partial f}{\partial y}$ are continuous near that point.

   </details>

3. <!-- card: id="be6bb8f3" --> State Newton's law of cooling.

   <details><summary>Answer</summary>

   $\dfrac{dT}{dt} = -k(T - T_r)$: the rate of cooling depends on the gap to the room.

   </details>

4. <!-- card: id="f3836942" --> What is a time constant?

   <details><summary>Answer</summary>

   The time $\tau$ in which 63.2% of the gap to the final value is closed.

   </details>

5. <!-- card: id="cd2bb707" --> How do you find the final value of a model without solving it?

   <details><summary>Answer</summary>

   Put the rate of change equal to zero.

   </details>

## Practice — independent task
<!-- bite: 0bf15e1c-34b0-42db-9c7a-d9818f2aad66 -->

You need hot water, a cup and a thermometer. A kitchen thermometer is fine.

1. Write down the temperature of the room.
2. Pour hot water into the cup. Be careful, and keep children away from it.
3. Read the temperature every 5 minutes, for 30 minutes.
4. From the start and the 10-minute reading, find $k$.
5. Predict the 30-minute reading with your formula, and compare.

**Done when:** you have a prediction, a reading, and one sentence that says why they differ.

## Before moving on
<!-- bite: c8c20756-99be-453e-bbb8-e63415a2812a -->

You are done when you can, with the lesson closed:

- [ ] Write the integral form of an equation with a starting value.
- [ ] Do two Picard steps without help.
- [ ] Say what the theorem promises.
- [ ] Build "in minus out" for a new tank, and find its final value.
- [ ] Read the start, the end and $\tau$ from a curve.

Everything here goes to its final value without swinging. A car on a spring doesn't: it bounces. For that we need the second derivative. **Next:** [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations|Higher-Order Linear Equations]], where one equation has two separate solutions, and we learn to add them.

## Related
<!-- bite: c28be936-b3de-44ea-ba01-4911147e1057 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Solving ODEs with Numbers]]: how the computer found 0.557 in example 3
- [[control-theory/19-time-response-1|Time Response 1]]: the time constant in control engineering

## About this lesson
<!-- bite: 7ad76a7d-d3bb-4f57-a31e-3899d0e69960 -->

**Level:** Beginner in ODEs. **Covers:** the integral form, Picard's iteration, existence and uniqueness, and first-order models of cooling, mixing, charging and growing. Part 3 of 3 on first-order ODEs, from the GEG 219 (Ordinary Differential Equations) outline. The tea, the tank, the circuit and the town are made up. Every worked number is checked, and every picture drawn, by `scripts/diagrams/ode_lessons.py`.
