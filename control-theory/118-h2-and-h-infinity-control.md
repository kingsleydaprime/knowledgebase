---
id: 6036083d-3020-4eff-a3a9-79eae85ade67
---

# H2 and H-Infinity Control

**A loop that is calm on an ordinary day can still be thrown about by one bad gust.**

## Before you start
<!-- bite: 6cd86a0c-4465-4305-b390-4928ff7c6364 -->

- You know $S$, $T$ and the loop gain $L$: [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].
- You know the sensitivity peak $M_s$, and how we describe a model that may be wrong: [[control-theory/49-nyquist-1|Nyquist 1]] and [[control-theory/52-nyquist-4|Nyquist 4]].
- You can solve a Riccati equation with one state: [[control-theory/78-lqr-1|LQR 1]].

**After this lesson you will be able to:**

1. Find the H2 norm and the H-infinity norm of a small system by hand.
2. Say which of the two a job needs.
3. Design a one-state controller that makes each norm as small as possible.
4. Test a loop for performance when its model may be wrong.

## What H2 and H-infinity control are
<!-- bite: 68eb5fa2-6263-48f3-9e15-204324dd07c1 -->

In the last lesson we aimed a solar panel at the sun, and it met its specification. Then harmattan comes, and the wind pushes the panel all day. The owner now asks two questions. "On a normal day, how much does it shake?" And, "What is the worst that the wind can do to it?"

They sound like one question, but they have different answers, and each answer leads to its own controller.

> **H2 and H-infinity control are design methods that choose a controller by making the closed-loop transfer function, from the disturbances to the errors, as small as possible. H2 control makes its average size over all frequencies small, and H-infinity control makes its largest size small.**

Breathe, it is only two ways to measure one curve. The words:

1. **Disturbance**: a push that you didn't ask for. Here it is the wind.
2. **Error**: what you don't want to see. Here it is the angle that the panel is blown away by.
3. **Closed-loop**: with the controller already working.

We write them $\mathcal{H}_2$ and $\mathcal{H}_\infty$. The H is for Hardy, a mathematician who studied this kind of function.

## Think of it like this
<!-- bite: 462f2fa3-5f86-49f8-a07e-990d408448a6 -->

Two danfo drivers must choose between two roads. Road A has small bumps from start to finish. Road B is as smooth as a table, with one deep pothole in the middle.

The first driver carries passengers, and wants the ride to be comfortable in total. He adds up all the bumps, and picks Road B. The second driver carries eggs. One big hit is enough to finish him, so he looks only at the worst spot, and picks Road A.

The first driver thinks like H2, and the second one thinks like H-infinity.

Where it stops matching: a driver can steer round a pothole. The wind can choose to push at exactly the frequency where your loop is weakest.

## Terms used in H2 and H-infinity control
<!-- bite: b25f2b02-fef2-4bcc-a765-fd589da5d878 -->

1. **Norm**: This is one number that says how big something is. A curve has many heights, and a norm turns them into one number.
2. **H2 norm**: This is also written $\|G\|_2$. It measures the size of a transfer function by the area under its squared gain.
3. **H-infinity norm**: This is also called the **peak gain**, and written $\|G\|_\infty$. It is the highest point of the gain curve.
4. **Performance output**: This is also written $z$. It is the list of everything that you want to keep small, such as the error and the effort.
5. **Weight**: This is a number for each frequency that says how much you care there.
6. **Gamma**: This is also written $\gamma$. It is the limit that you want the H-infinity norm to stay under.

## The panel in the wind
<!-- bite: a3eae82b-9857-4d0b-993d-088eadf16cae -->

The panel and its motor were $\dfrac{1}{s(s + 1)}$. The controller feels the angle and the speed, and pushes back with $K_p$ and $K_d$. So the angle $\theta$ that the wind $w$ causes is:

$$G(s) = \dfrac{\theta(s)}{w(s)} = \dfrac{1}{s^2 + a_1 s + a_0}, \qquad a_1 = 1 + K_d, \qquad a_0 = K_p$$

- $a_0$ is how strongly the loop pulls the panel back.
- $a_1$ is how much it brakes the movement.

We want $G$ to be **small**. It is not a job that we want done well. It is the damage that gets through.

![The wind pushes the panel and motor. The angle goes back through the controller, and is taken away. The error we care about, z, is the angle.](images/hi-loop.svg)

## Two sizes of one curve
<!-- bite: 8db5e1cb-b128-44a3-9a8e-ae35264402fc -->

Draw the gain $|G(j\omega)|$ against frequency. The **H-infinity norm** is the height of its highest point:

$$\|G\|_\infty = \max_\omega |G(j\omega)|$$

The **H2 norm** squares the curve, takes the area under it over all frequencies, and then takes a square root:

$$\|G\|_2 = \sqrt{\dfrac{1}{2\pi}\int_{-\infty}^{\infty}|G(j\omega)|^2\,d\omega}$$

![The gain curve of a loop. The top of the curve is marked as the H-infinity norm, and the area under the curve is shaded for the H2 norm.](images/hi-two-sizes.svg)

You have met a peak like this before. The sensitivity peak $M_s$ is the H-infinity norm of $S$.

## The two norms on one page
<!-- bite: b7ed10fa-e798-4d57-a0cd-40eefb6122d7 -->

Nobody wants to do that integral in an exam. For small stable systems, it is already done:

| System | H-infinity norm | H2 norm |
| :-- | :-- | :-- |
| $\dfrac{b}{s + a}$ | $\dfrac{b}{a}$ | $\dfrac{b}{\sqrt{2a}}$ |
| $\dfrac{b}{s^2 + a_1s + a_0}$ | $\dfrac{b}{a_1\sqrt{a_0 - a_1^2/4}}$ | $\dfrac{b}{\sqrt{2\,a_1\,a_0}}$ |

**Traps:**

- The H-infinity formula in the second row is only for a curve that has a hill, which means $a_1^2 < 2a_0$. If there is no hill, the highest point is at $\omega = 0$, and the norm is $\dfrac{b}{a_0}$.
- Both norms need a stable system.
- The H2 norm also needs the gain to die away at high frequencies. If $G$ still passes something at the very top, the area never ends.

## Worked example 1: a system with one state
<!-- bite: dc7b05e7-a9c7-4d31-b05f-b4052d9f11bb -->

A fan-cooled box warms up by $\dfrac{1}{s + 8}$ for each unit of heat.

**What we know:** $b = 1$, $a = 8$. **What we want:** $\|G\|_\infty = ?$, $\|G\|_2 = ?$

$$\begin{aligned}
\|G\|_\infty &= \dfrac{b}{a} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{1}{8} &&\text{divide} \\
\|G\|_\infty &= \mathbf{0.125}
\end{aligned}$$

$$\begin{aligned}
\|G\|_2 &= \dfrac{b}{\sqrt{2a}} &&\text{put the values in} \\
\|G\|_2 &= \dfrac{1}{\sqrt{2 \times 8}} &&\text{multiply below} \\
\|G\|_2 &= \dfrac{1}{\sqrt{16}} &&\text{take the square root} \\
\|G\|_2 &= \dfrac{1}{4} &&\text{divide} \\
\|G\|_2 &= \mathbf{0.25}
\end{aligned}$$

![The gain of 1 over s plus 8. It starts at 0.125, its highest point, and falls as the frequency grows.](images/hi-first.svg)

**Your turn.** Find both norms of $\dfrac{6}{s + 2}$.

<details><summary>Check</summary>

$$\begin{aligned}
\|G\|_\infty &= \dfrac{b}{a} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{6}{2} &&\text{divide} \\
\|G\|_\infty &= \mathbf{3}
\end{aligned}$$

$$\begin{aligned}
\|G\|_2 &= \dfrac{b}{\sqrt{2a}} &&\text{put the values in} \\
\|G\|_2 &= \dfrac{6}{\sqrt{2 \times 2}} &&\text{multiply below} \\
\|G\|_2 &= \dfrac{6}{\sqrt{4}} &&\text{take the square root} \\
\|G\|_2 &= \dfrac{6}{2} &&\text{divide} \\
\|G\|_2 &= \mathbf{3}
\end{aligned}$$

They came out equal here. That is luck, not a rule.

</details>

## Worked example 2: the panel, without and with a brake
<!-- bite: f18e0834-8eea-4503-b79a-c86ab3dee066 -->

**Without a brake.** $K_p = 10$ and $K_d = 0$.

**What we know:** $b = 1$, $a_1 = 1$, $a_0 = 10$. **What we want:** $\|G\|_\infty = ?$, $\|G\|_2 = ?$

There is a hill, because $a_1^2 = 1$ is less than $2a_0 = 20$.

$$\begin{aligned}
\|G\|_\infty &= \dfrac{b}{a_1\sqrt{a_0 - a_1^2/4}} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{1}{1 \times \sqrt{10 - 1^2/4}} &&\text{square} \\
\|G\|_\infty &= \dfrac{1}{1 \times \sqrt{10 - 1/4}} &&\text{divide by 4} \\
\|G\|_\infty &= \dfrac{1}{1 \times \sqrt{10 - 0.25}} &&\text{subtract} \\
\|G\|_\infty &= \dfrac{1}{1 \times \sqrt{9.75}} &&\text{take the square root} \\
\|G\|_\infty &= \dfrac{1}{1 \times 3.12} &&\text{multiply below} \\
\|G\|_\infty &= \dfrac{1}{3.12} &&\text{divide} \\
\|G\|_\infty &= \mathbf{0.32}
\end{aligned}$$

$$\begin{aligned}
\|G\|_2 &= \dfrac{b}{\sqrt{2\,a_1\,a_0}} &&\text{put the values in} \\
\|G\|_2 &= \dfrac{1}{\sqrt{2 \times 1 \times 10}} &&\text{multiply 2 by 1} \\
\|G\|_2 &= \dfrac{1}{\sqrt{2 \times 10}} &&\text{multiply below} \\
\|G\|_2 &= \dfrac{1}{\sqrt{20}} &&\text{take the square root} \\
\|G\|_2 &= \dfrac{1}{4.47} &&\text{divide} \\
\|G\|_2 &= \mathbf{0.22}
\end{aligned}$$

**With a brake.** $K_p = 10$ and $K_d = 3$, so $a_1 = 4$. There is still a small hill, because 16 is less than 20.

$$\begin{aligned}
\|G\|_\infty &= \dfrac{b}{a_1\sqrt{a_0 - a_1^2/4}} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{1}{4\sqrt{10 - 4^2/4}} &&\text{square} \\
\|G\|_\infty &= \dfrac{1}{4\sqrt{10 - 16/4}} &&\text{divide by 4} \\
\|G\|_\infty &= \dfrac{1}{4\sqrt{10 - 4}} &&\text{subtract} \\
\|G\|_\infty &= \dfrac{1}{4\sqrt{6}} &&\text{take the square root} \\
\|G\|_\infty &= \dfrac{1}{4 \times 2.45} &&\text{multiply below} \\
\|G\|_\infty &= \dfrac{1}{9.8} &&\text{divide} \\
\|G\|_\infty &= \mathbf{0.10}
\end{aligned}$$

$$\begin{aligned}
\|G\|_2 &= \dfrac{b}{\sqrt{2\,a_1\,a_0}} &&\text{put the values in} \\
\|G\|_2 &= \dfrac{1}{\sqrt{2 \times 4 \times 10}} &&\text{multiply 2 by 4} \\
\|G\|_2 &= \dfrac{1}{\sqrt{8 \times 10}} &&\text{multiply below} \\
\|G\|_2 &= \dfrac{1}{\sqrt{80}} &&\text{take the square root} \\
\|G\|_2 &= \dfrac{1}{8.94} &&\text{divide} \\
\|G\|_2 &= \mathbf{0.11}
\end{aligned}$$

So what did the brake really buy?

![The gain from the wind to the angle, without and with a brake. Both start at 0.1. Without a brake the curve has a tall hill of 0.32 at 3.1 radians a second. With the brake there is hardly any hill.](images/hi-panel.svg)

Both curves start at the same height, 0.1. So a steady wind pushes the panel equally far in both designs, and a test with a steady wind will never show you the difference.

Now let the wind come in gusts, one about every two seconds. That is 3.1 rad/s, right at the hill. Without the brake the panel swings three times as far as it does in a steady wind. The brake cut the H-infinity norm to a third, and the H2 norm to a half.

## What each norm promises
<!-- bite: 1463de6a-1ae5-44ed-942f-dbc49763de25 -->

**H-infinity is a promise about the worst case.** Whatever shape the disturbance has, the energy of the error is never more than $\|G\|_\infty$ times what came in:

$$\text{size of } z \le \|G\|_\infty \times \text{size of } w$$

Here the "size" of a signal means the square root of the area under its square.

**H2 is a promise about the usual case.** When the disturbance is **white noise**, which means a random push with every frequency in it equally, $\|G\|_2$ is the typical size of the error (its standard deviation).

| Ask yourself | Use |
| :-- | :-- |
| Is the push random, and do I want little shaking and low cost over a long time? | H2 |
| Can one bad push break something, or hurt somebody? | H-infinity |
| May my model be wrong, and must the loop still be stable? | H-infinity |

You have already used H2 without its name. LQG, which is LQR with a Kalman filter, gives the smallest H2 norm. We also saw that LQG promises no margins. That is why people went looking for H-infinity.

## The cold room: what we pay for
<!-- bite: 7254789f-09a1-4858-8f9d-44c2e9878660 -->

Now we design. Take a plant with one state, so that we can do by hand what the software does for big ones.

A cold room keeps fish at the market. $x$ is how far its temperature is from the right one, $u$ is the cooling, and $w$ is the heat that enters when somebody opens the door:

$$\dot x = ax + u + w, \qquad u = -Kx, \qquad a = -1$$

We don't want a big $x$, and we don't want a big electricity bill either. So we put both in the performance output, with $q$ for the fish and $r$ for the bill:

$$z = \begin{bmatrix} \sqrt{q}\,x \\ \sqrt{r}\,u \end{bmatrix}, \qquad q = 8, \qquad r = 1$$

These are the same $Q$ and $R$ as in LQR. The two norms of the loop, from $w$ to $z$, are:

$$\|G\|_2^2 = \dfrac{q + rK^2}{2(K - a)}, \qquad \|G\|_\infty = \dfrac{\sqrt{q + rK^2}}{K - a}$$

On top is what we pay, for the fish and for the effort. Below is how fast the loop recovers. A bigger $K$ makes both of them bigger, so somewhere there is a best $K$.

![The cold room as a loop. The door lets in heat w. The controller minus K turns the temperature x into cooling u. The output z collects x and u.](images/hi-room.svg)

## Worked example 3: the best K for H2
<!-- bite: 1e2337b9-1db9-43aa-8519-6aec7d2e13ab -->

For the H2 norm, the best $K$ is the one that LQR gives.

**What we know:** $a = -1$, $q = 8$, $r = 1$. **What we want:** $K = ?$, $\|G\|_2 = ?$

$$\begin{aligned}
K &= a + \sqrt{a^2 + \dfrac{q}{r}} &&\text{put the values in} \\
K &= -1 + \sqrt{(-1)^2 + \dfrac{8}{1}} &&\text{square} \\
K &= -1 + \sqrt{1 + \dfrac{8}{1}} &&\text{divide} \\
K &= -1 + \sqrt{1 + 8} &&\text{add under the root} \\
K &= -1 + \sqrt{9} &&\text{take the square root} \\
K &= -1 + 3 &&\text{add} \\
K &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
\|G\|_2^2 &= \dfrac{q + rK^2}{2(K - a)} &&\text{put the values in} \\
\|G\|_2^2 &= \dfrac{8 + 1 \times 2^2}{2(2 + 1)} &&\text{square} \\
\|G\|_2^2 &= \dfrac{8 + 1 \times 4}{2(2 + 1)} &&\text{multiply} \\
\|G\|_2^2 &= \dfrac{8 + 4}{2(2 + 1)} &&\text{add on top} \\
\|G\|_2^2 &= \dfrac{12}{2(2 + 1)} &&\text{add in the bracket} \\
\|G\|_2^2 &= \dfrac{12}{2 \times 3} &&\text{multiply below} \\
\|G\|_2^2 &= \dfrac{12}{6} &&\text{divide} \\
\|G\|_2^2 &= 2 &&\text{take the square root of both sides} \\
\|G\|_2 &= \mathbf{1.41}
\end{aligned}$$

No other $K$ gives a smaller H2 norm. But what is the worst case of this design?

$$\begin{aligned}
\|G\|_\infty &= \dfrac{\sqrt{q + rK^2}}{K - a} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{\sqrt{8 + 1 \times 2^2}}{2 + 1} &&\text{square} \\
\|G\|_\infty &= \dfrac{\sqrt{8 + 1 \times 4}}{2 + 1} &&\text{multiply} \\
\|G\|_\infty &= \dfrac{\sqrt{8 + 4}}{2 + 1} &&\text{add under the root} \\
\|G\|_\infty &= \dfrac{\sqrt{12}}{2 + 1} &&\text{take the square root} \\
\|G\|_\infty &= \dfrac{3.46}{2 + 1} &&\text{add below} \\
\|G\|_\infty &= \dfrac{3.46}{3} &&\text{divide} \\
\|G\|_\infty &= \mathbf{1.15}
\end{aligned}$$

## Worked example 4: the best K for H-infinity
<!-- bite: 917b5a1d-aff0-4212-9a25-f09ecce53c5b -->

For a stable plant with one state ($a < 0$), the $K$ that makes the peak smallest is $K = \dfrac{q}{r\,|a|}$. You find it by setting the slope of $\|G\|_\infty^2$ to zero.

**What we know:** $|a| = 1$, $q = 8$, $r = 1$. **What we want:** $K = ?$, $\|G\|_\infty = ?$

$$\begin{aligned}
K &= \dfrac{q}{r\,|a|} &&\text{put the values in} \\
K &= \dfrac{8}{1 \times 1} &&\text{multiply below} \\
K &= \dfrac{8}{1} &&\text{divide} \\
K &= \mathbf{8}
\end{aligned}$$

$$\begin{aligned}
\|G\|_\infty &= \dfrac{\sqrt{q + rK^2}}{K - a} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{\sqrt{8 + 1 \times 8^2}}{8 + 1} &&\text{square} \\
\|G\|_\infty &= \dfrac{\sqrt{8 + 1 \times 64}}{8 + 1} &&\text{multiply} \\
\|G\|_\infty &= \dfrac{\sqrt{8 + 64}}{8 + 1} &&\text{add under the root} \\
\|G\|_\infty &= \dfrac{\sqrt{72}}{8 + 1} &&\text{take the square root} \\
\|G\|_\infty &= \dfrac{8.49}{8 + 1} &&\text{add below} \\
\|G\|_\infty &= \dfrac{8.49}{9} &&\text{divide} \\
\|G\|_\infty &= \mathbf{0.94}
\end{aligned}$$

The worst case fell from 1.15 to 0.94. But look at the price: $K$ is now 8 and not 2, so the cooler works four times as hard for the same small error. Put it in the H2 formula and $\|G\|_2^2$ comes out as 4, twice as big as before.

## Two designers, one cold room
<!-- bite: 27a2805b-8e2a-40c9-8feb-8a14170e98a1 -->

![Two curves against the gain K. The squared H2 norm is lowest, at 2, when K is 2. The H-infinity norm is lowest, at 0.94, when K is 8.](images/hi-design.svg)

Each designer stands at the bottom of their own valley, and each one is wrong by the other's measure. Neither made a mistake. They answered different questions.

The red valley is also very flat. At $K = 4$ the worst case is 0.98, almost the best, while the H2 cost has only gone from 2 to 2.4. A wise engineer looks at both curves before choosing.

In practice many engineers do both: "of all the controllers whose worst case stays under this limit, give me the one with the smallest H2 norm." This is called **mixed H2/H-infinity control**.

## How the computer finds the best peak
<!-- bite: f1088b19-14d6-43a7-8ede-b68d8668666d -->

A real drone has twelve states, and no neat formula for $K$. So the software asks an easier question: "can the peak stay under $\gamma$?" This is a yes-or-no question, and it is answered by solving two Riccati equations. Then it halves the gap, again and again. It is called **gamma iteration**.

For the cold room, start with "0 is surely too good" and "2 is surely possible":

| Try $\gamma$ | Possible? | So the best is between |
| :-: | :-: | :-: |
| 1 | yes | 0 and 1 |
| 0.5 | no | 0.5 and 1 |
| 0.75 | no | 0.75 and 1 |
| 0.875 | no | 0.875 and 1 |
| 0.9375 | no | 0.9375 and 1 |

Five questions, and we already know that the best is close to 0.94. It is the "higher or lower" game that children play.

In MATLAB, `norm` measures a loop, `h2syn` designs for H2, and `hinfsyn` and `mixsyn` design for H-infinity:

```matlab
s = tf('s');
G = 1/(s^2 + s + 10);          % the panel without a brake
norm(G, 2)                     % should give 0.2236
norm(G, inf)                   % should give 0.3203

room = @(K) ss(-1 - K, 1, [sqrt(8); -K], 0);
fminbnd(@(K) norm(room(K), 2),   0, 20)     % should give 2
fminbnd(@(K) norm(room(K), inf), 0, 20)     % should give 8
```

## Performance tests on one page
<!-- bite: 82e772c3-ea92-4c06-a580-597c4cfd5bdc -->

Often you already have a controller, and you only want to know whether it is good enough. Then you need two weights:

- $W_1$ says how good you want to be. It is 1 divided by the biggest $|S|$ that you allow, so a limit of 0.2 gives $W_1 = 5$.
- $W_2$ says how wrong the model may be. If it may be off by 30% at some frequency, then $W_2 = 0.3$ there.

Now do three tests **at every frequency**:

| Test | Passes when | It says |
| :-- | :-- | :-- |
| Nominal performance | $\lvert W_1S\rvert < 1$ | good enough, if the model is right |
| Robust stability | $\lvert W_2T\rvert < 1$ | stable, even if the model is wrong |
| Robust performance | $\lvert W_1S\rvert + \lvert W_2T\rvert < 1$ | good enough, even if the model is wrong |

"At every frequency" means that the biggest value decides. So each test is an H-infinity norm: the first is $\|W_1S\|_\infty < 1$.

**Trap:** passing the first two does not mean passing the third. Add them up and look.

![The loop with its two weights. W1 watches the error, and W2 watches the output, where the model may be wrong.](images/hi-weights.svg)

## Worked example 5: is this loop good enough?
<!-- bite: 2be1acb5-269c-4050-b503-f8462448e0d6 -->

A loop has $L(s) = \dfrac{12}{s}$. At 9 rad/s we ask for $|S|$ under 1.25, which is a weight of $W_1 = 0.8$. The model may be 20% wrong there, so $W_2 = 0.2$.

**What we know:** $\omega = 9$ rad/s, $W_1 = 0.8$, $W_2 = 0.2$. **What we want:** $|S| = ?$, $|T| = ?$, $|W_1S| + |W_2T| = ?$

With $L = \dfrac{12}{s}$, we get $S = \dfrac{s}{s + 12}$ and $T = \dfrac{12}{s + 12}$. Both have the same bottom:

$$\begin{aligned}
|j\omega + 12| &= \sqrt{\omega^2 + 12^2} &&\text{put the value in} \\
|j\omega + 12| &= \sqrt{9^2 + 12^2} &&\text{square 9} \\
|j\omega + 12| &= \sqrt{81 + 12^2} &&\text{square 12} \\
|j\omega + 12| &= \sqrt{81 + 144} &&\text{add} \\
|j\omega + 12| &= \sqrt{225} &&\text{take the square root} \\
|j\omega + 12| &= 15
\end{aligned}$$

$$\begin{aligned}
|S| &= \dfrac{\omega}{|j\omega + 12|} &&\text{put the values in} \\
|S| &= \dfrac{9}{15} &&\text{divide} \\
|S| &= \mathbf{0.6}
\end{aligned}$$

$$\begin{aligned}
|T| &= \dfrac{12}{|j\omega + 12|} &&\text{put the value in} \\
|T| &= \dfrac{12}{15} &&\text{divide} \\
|T| &= \mathbf{0.8}
\end{aligned}$$

$$\begin{aligned}
|W_1S| + |W_2T| &= W_1|S| + W_2|T| &&\text{put the values in} \\
|W_1S| + |W_2T| &= 0.8 \times 0.6 + 0.2 \times 0.8 &&\text{multiply the first pair} \\
|W_1S| + |W_2T| &= 0.48 + 0.2 \times 0.8 &&\text{multiply the second pair} \\
|W_1S| + |W_2T| &= 0.48 + 0.16 &&\text{add} \\
|W_1S| + |W_2T| &= \mathbf{0.64}
\end{aligned}$$

It passes at 9 rad/s.

## The same loop at other frequencies
<!-- bite: 38b9406f-9f3b-4f72-9b13-913b957e59b3 -->

One frequency proves nothing about the others, so do the same sums again at 5, 16 and 35 rad/s:

| $\omega$ (rad/s) | $W_1$ | $W_2$ | $\lvert W_1S\rvert$ | $\lvert W_2T\rvert$ | Sum |
| --: | --: | --: | --: | --: | --: |
| 5 | 1.2 | 0.1 | 0.46 | 0.09 | 0.55 |
| 9 | 0.8 | 0.2 | 0.48 | 0.16 | 0.64 |
| 16 | 0.5 | 0.5 | 0.40 | 0.30 | **0.70** |
| 35 | 0.3 | 1.2 | 0.28 | 0.39 | 0.67 |

The biggest is 0.70, which is under 1. This loop passes all three tests at the frequencies we checked.

![Stacked bars at 5, 9, 16 and 35 radians a second. The blue part is W1 S and the orange part is W2 T. All four bars stay under the line at 1.](images/hi-tests.svg)

**Your turn.** At 16 rad/s, $|S| = 0.8$ and $|T| = 0.6$. The model turns out to be worse than we thought there: $W_2 = 1.5$, with $W_1 = 0.5$ as before. Which tests pass?

<details><summary>Check</summary>

$$\begin{aligned}
|W_1S| + |W_2T| &= W_1|S| + W_2|T| &&\text{put the values in} \\
|W_1S| + |W_2T| &= 0.5 \times 0.8 + 1.5 \times 0.6 &&\text{multiply the first pair} \\
|W_1S| + |W_2T| &= 0.4 + 1.5 \times 0.6 &&\text{multiply the second pair} \\
|W_1S| + |W_2T| &= 0.4 + 0.9 &&\text{add} \\
|W_1S| + |W_2T| &= \mathbf{1.3}
\end{aligned}$$

- Nominal performance passes, because 0.4 is under 1.
- Robust stability passes, because 0.9 is under 1.
- Robust performance **fails**, because 1.3 is over 1. The loop will stay stable, but it may not be good enough.

</details>

## Common pitfalls
<!-- bite: 240f99d6-3b5c-453e-9b98-e3143bfb765c -->

1. **Thinking that a small norm is a weak system.** Here $G$ carries the damage. Small is what we want.
2. **Using the hill formula where there is no hill.** Check $a_1^2 < 2a_0$ first.
3. **Reading the peak only at $\omega = 0$.** A steady test misses the hill completely, as we saw with the panel.
4. **Choosing weights that ask for everything.** $|S|$ and $|T|$ can't both be small at one frequency, because $S + T = 1$. Ask for a small $S$ at low frequencies, and a small $T$ at high ones.
5. **Building the controller just as the computer gives it.** It has as many states as the plant and the weights together. Try to reduce it, then test the reduced one again.

## Check your understanding
<!-- bite: 153e0615-a587-4e02-aa43-561a8d89cb03 -->

1. <!-- q: mcq id="c0c59edb" -->
   A machine cuts eyeglasses. One hard shake, even once, breaks the glass. Which norm of the loop from the shaking floor to the cutter should you make small?

   - [ ] The H2 norm
   - [x] The H-infinity norm
   - [ ] Neither, because only the steady gain matters

   <details><summary>Answer</summary>

   The H-infinity norm. One bad moment is enough to break the glass, so the worst case decides.

   </details>

2. <!-- q: gap id="cfd7328c" answers="area;peak|highest point|maximum" -->
   The H2 norm comes from the ___ under the squared gain curve, and the H-infinity norm is the ___ of the gain curve.

   <details><summary>Answer</summary>

   Area, and peak.

   </details>

3. <!-- q: mcq id="3f22f215" -->
   Two loops let a steady wind through equally. How can one of them still be much worse in the wind?

   - [ ] It can't, because the steady gain tells everything
   - [x] Its gain curve can have a tall hill at some other frequency
   - [ ] Its H-infinity norm can be smaller

   <details><summary>Answer</summary>

   Gusts come at their own rhythm. If the rhythm meets the hill, the error is much bigger than in a steady wind.

   </details>

4. <!-- q: mcq id="e5cae356" -->
   A loop passes $|W_1S| < 1$ and $|W_2T| < 1$ at every frequency. What do you know?

   - [x] It is good enough when the model is right, and stable when the model is wrong
   - [ ] It is good enough even when the model is wrong
   - [ ] It is unstable when the model is wrong

   <details><summary>Answer</summary>

   Those are the first two tests. To be good enough with a wrong model, the two must also add up to less than 1.

   </details>

5. <!-- q: open id="70f58962" -->
   What does gamma iteration do, and why doesn't the software go straight to the best controller?

   <details><summary>Answer</summary>

   It asks whether the peak can stay under a chosen $\gamma$, and halves the gap after each yes or no. The yes-or-no question can be answered by solving Riccati equations. For a big system there is no formula that gives the best $\gamma$ directly.

   </details>

## Check your understanding: worked problems
<!-- bite: 38240e0e-2dbe-41d8-bff8-2dd8309fdf14 -->

1. <!-- q: exact id="da551510" answer="0.5" -->
   Find the H-infinity norm of $\dfrac{3}{s + 6}$.

   <details><summary>Answer</summary>

   **What we know:** $b = 3$, $a = 6$. **What we want:** $\|G\|_\infty = ?$

   $$\begin{aligned}
   \|G\|_\infty &= \dfrac{b}{a} &&\text{put the values in} \\
   \|G\|_\infty &= \dfrac{3}{6} &&\text{divide} \\
   \|G\|_\infty &= \mathbf{0.5}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="0ea9048b" answer="0.5" -->
   Find the H2 norm of $\dfrac{3}{s + 18}$.

   <details><summary>Answer</summary>

   **What we know:** $b = 3$, $a = 18$. **What we want:** $\|G\|_2 = ?$

   $$\begin{aligned}
   \|G\|_2 &= \dfrac{b}{\sqrt{2a}} &&\text{put the values in} \\
   \|G\|_2 &= \dfrac{3}{\sqrt{2 \times 18}} &&\text{multiply below} \\
   \|G\|_2 &= \dfrac{3}{\sqrt{36}} &&\text{take the square root} \\
   \|G\|_2 &= \dfrac{3}{6} &&\text{divide} \\
   \|G\|_2 &= \mathbf{0.5}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c6e57e04" answer="0.1" -->
   A footbridge has $G(s) = \dfrac{1}{s^2 + 2s + 26}$ from a push to its movement. The curve has a hill, because $2^2$ is less than $2 \times 26$. Find the peak.

   <details><summary>Answer</summary>

   **What we know:** $b = 1$, $a_1 = 2$, $a_0 = 26$. **What we want:** $\|G\|_\infty = ?$

   $$\begin{aligned}
   \|G\|_\infty &= \dfrac{b}{a_1\sqrt{a_0 - a_1^2/4}} &&\text{put the values in} \\
   \|G\|_\infty &= \dfrac{1}{2\sqrt{26 - 2^2/4}} &&\text{square} \\
   \|G\|_\infty &= \dfrac{1}{2\sqrt{26 - 4/4}} &&\text{divide by 4} \\
   \|G\|_\infty &= \dfrac{1}{2\sqrt{26 - 1}} &&\text{subtract} \\
   \|G\|_\infty &= \dfrac{1}{2\sqrt{25}} &&\text{take the square root} \\
   \|G\|_\infty &= \dfrac{1}{2 \times 5} &&\text{multiply below} \\
   \|G\|_\infty &= \dfrac{1}{10} &&\text{divide} \\
   \|G\|_\infty &= \mathbf{0.1}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="6535b081" answer="3" -->
   A plant is $\dot x = -2x + u + w$, with $u = -Kx$, $q = 21$ and $r = 1$. Which $K$ gives the smallest H2 norm?

   <details><summary>Answer</summary>

   **What we know:** $a = -2$, $q = 21$, $r = 1$. **What we want:** $K = ?$

   $$\begin{aligned}
   K &= a + \sqrt{a^2 + \dfrac{q}{r}} &&\text{put the values in} \\
   K &= -2 + \sqrt{(-2)^2 + \dfrac{21}{1}} &&\text{square} \\
   K &= -2 + \sqrt{4 + \dfrac{21}{1}} &&\text{divide} \\
   K &= -2 + \sqrt{4 + 21} &&\text{add under the root} \\
   K &= -2 + \sqrt{25} &&\text{take the square root} \\
   K &= -2 + 5 &&\text{add} \\
   K &= \mathbf{3}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="336d9185" answer="0.9" -->
   At one frequency, $|S| = 0.5$, $|T| = 0.8$, $W_1 = 1$ and $W_2 = 0.5$. Find $|W_1S| + |W_2T|$.

   <details><summary>Answer</summary>

   **What we know:** $|S| = 0.5$, $|T| = 0.8$, $W_1 = 1$, $W_2 = 0.5$. **What we want:** $|W_1S| + |W_2T| = ?$

   $$\begin{aligned}
   |W_1S| + |W_2T| &= W_1|S| + W_2|T| &&\text{put the values in} \\
   |W_1S| + |W_2T| &= 1 \times 0.5 + 0.5 \times 0.8 &&\text{multiply the first pair} \\
   |W_1S| + |W_2T| &= 0.5 + 0.5 \times 0.8 &&\text{multiply the second pair} \\
   |W_1S| + |W_2T| &= 0.5 + 0.4 &&\text{add} \\
   |W_1S| + |W_2T| &= \mathbf{0.9}
   \end{aligned}$$

   It is under 1, so robust performance passes at this frequency, but only just.

   </details>

## Flashcards
<!-- bite: 70dab57f-d0d7-4078-b67a-a2a3c3c14b59 -->

1. <!-- card: id="92de3aaf" --> What is the H-infinity norm of a transfer function?

   <details><summary>Answer</summary>

   The highest point of its gain curve: $\|G\|_\infty = \max_\omega |G(j\omega)|$.

   </details>

2. <!-- card: id="b95b9125" --> What are the H2 and H-infinity norms of $\dfrac{b}{s + a}$?

   <details><summary>Answer</summary>

   $\|G\|_2 = \dfrac{b}{\sqrt{2a}}$ and $\|G\|_\infty = \dfrac{b}{a}$.

   </details>

3. <!-- card: id="fbf6713d" --> Which well-known controller gives the smallest H2 norm?

   <details><summary>Answer</summary>

   LQG: LQR together with a Kalman filter.

   </details>

4. <!-- card: id="6b4f2d27" --> State the test for robust stability, and the one for robust performance.

   <details><summary>Answer</summary>

   $|W_2T| < 1$, and $|W_1S| + |W_2T| < 1$, both at every frequency.

   </details>

5. <!-- card: id="93bd0563" --> What do the weights $W_1$ and $W_2$ stand for?

   <details><summary>Answer</summary>

   $W_1$ is how good you want to be, and $W_2$ is how wrong the model may be.

   </details>

## Practice — independent task
<!-- bite: 882bbb37-13c8-4387-92f8-c4096c800908 -->

A plant is $\dot x = -3x + u + w$, with $q = 16$ and $r = 1$.

1. Find the best $K$ for H2, and the best $K$ for H-infinity.
2. Find both norms for each of the two designs, and put them in a table.
3. Try $K = 4$. Is it a fair compromise?

**Done when:** your table shows each design winning by its own norm and losing by the other's, and you can say what $K = 4$ gives up on each side.

## Before moving on
<!-- bite: 4102e138-6ad9-47de-a3eb-7469a495bf4b -->

You are done when you can, with the lesson closed:

- [ ] Say what each norm measures, with the two drivers.
- [ ] Find both norms for one state and for two states.
- [ ] Find the best $K$ for a one-state plant, once for each norm.
- [ ] Do the three performance tests at a frequency.

Every design up to now began with an equation for the plant. But the woman who fries akara keeps her oil at the right heat with no equation at all. Can a controller do that? **Next:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]], which puts her kind of knowledge into a loop.

## Related
<!-- bite: a43d4e2b-69fb-4655-95ca-4ab3a3343a4b -->

- [[control-theory/80-lqg-and-mpc-1|LQG and MPC 1]]: the H2 controller under its older name, and the story of its lost margins
- [[control-theory/42-robust-design-with-the-root-locus|Robust Design with the Root Locus]]: keeping a loop good when one parameter moves

## About this lesson
<!-- bite: 4c4f4bad-cc16-45da-9a7c-b8ce02eeed45 -->

- **Not run yet:** the MATLAB lines haven't been run, so the numbers beside them are what they should print. Listed in labs/README.md, "Labs not run yet".

**Level:** Advanced. **Covers:** the H2 and H-infinity norms, one-state designs for each, gamma iteration, and the tests for nominal performance, robust stability and robust performance. Part of the LAG-SSG 557 (Computer Aided Control Systems Design) outline in the [[unilag-ccmas-systems-engineering/index|CCMAS Systems Engineering]] course guide. The cold room's model is made up, with easy numbers. Every worked number is checked, and every picture drawn, by `scripts/diagrams/robust_norms.py`.
