---
id: ad692c78-2621-4bde-84ca-2208cedacc91
---

# Coupled Oscillators and Normal Modes

**When two swinging bodies are joined, each one passes its energy to the other and gets it back.**

## Before you start
<!-- bite: 3c89b95e-6ab0-4d4d-a738-dffc380bfe7d -->

- You know that $\omega^2 = \dfrac km$ for a mass on a spring: [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].
- You know the period of a pendulum: [[rigid-body-dynamics/17-the-elastic-string-and-the-simple-pendulum|The Elastic String and the Simple Pendulum]].
- You can solve a quadratic equation: [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]].

**What you will be able to do after this lesson:**

1. Write the two equations of two joined masses.
2. Find the normal modes and their frequencies.
3. Build any motion from the modes.
4. Say how long the energy takes to cross over.

## What coupled oscillators are
<!-- bite: f7c337fb-b711-4eb4-b25d-9588085091d8 -->

Tie a string between two chairs, and hang two bottles from it. Swing only one. After some seconds it slows down and stops, and the other bottle is swinging! Wait a little more, and the first one takes it all back. Nobody touched them.

> **Coupled oscillators are vibrating bodies that are joined, so that the motion of one pushes or pulls the other.**

An **oscillator** is anything that vibrates. **Coupled** means joined. Here the string joins them: each bottle pulls on it, and the other one feels it.

![Two bottles on one string between two chairs: first the left one swings, and later the right one.](images/cou-bottles.svg)

## Two blocks and three springs
<!-- bite: daed2eee-91c2-4dc9-915f-a3a7c02185fb -->

Our model has two equal blocks of mass $m$. A spring $k$ holds each block to its wall, and a spring $k_c$ joins them. The $c$ is for "coupling".

$x_1$ and $x_2$ say how far each block is from its own resting place, to the right.

![Two blocks between two walls: springs k at the walls, and k_c in the middle.](images/cou-model.svg)

## The two equations
<!-- bite: 646bcd11-3c43-43ee-8073-f6d3fd6bcc46 -->

The middle spring is stretched by $x_2 - x_1$. It pulls block 1 to the right and block 2 to the left.

$$\begin{aligned}
ma_1 &= -kx_1 + k_c(x_2 - x_1) \\
ma_2 &= -kx_2 - k_c(x_2 - x_1)
\end{aligned}$$

Look: the first equation has $x_2$ inside it, and the second has $x_1$. That is what coupled means in symbols. You can't solve one without the other.

![The forces on each block when both have moved.](images/cou-forces.svg)

## What a normal mode is
<!-- bite: 5d06e6d2-0600-473d-b97e-e1fce77c791c -->

There are two special ways to start, and they stay simple for ever:

- **Together:** pull both blocks 1 cm to the right and let go. The middle spring never changes its length, so it does nothing.
- **Against:** pull them 1 cm apart from each other. Each one is the mirror of the other.

> **A normal mode is a motion in which all the parts of a system vibrate at the same frequency and pass through the middle at the same time.**

> **The frequency of a normal mode is called a normal frequency of the system.**

Two blocks have two modes. Three blocks have three. A guitar string has more than you can count.

![Mode 1: both arrows to the right. Mode 2: the arrows point away from each other.](images/cou-modes.svg)

## The frequencies of the two modes
<!-- bite: 18501d4c-119a-4b01-8643-6d5db6c59473 -->

**Together:** $x_1 = x_2$, so the middle spring adds nothing.

$$\begin{aligned}
ma_1 &= -kx_1 &&\text{divide both sides by m} \\
a_1 &= -\frac kmx_1 &&\text{compare with a = −ω²x} \\
\omega_1^2 &= \mathbf{\frac km}
\end{aligned}$$

**Against:** $x_2 = -x_1$, so the middle spring is stretched by $-2x_1$.

$$\begin{aligned}
ma_1 &= -kx_1 + k_c(-2x_1) &&\text{take out −x₁} \\
ma_1 &= -(k + 2k_c)x_1 &&\text{divide both sides by m} \\
a_1 &= -\frac{k + 2k_c}{m}x_1 &&\text{compare with a = −ω²x} \\
\omega_2^2 &= \mathbf{\frac{k + 2k_c}{m}}
\end{aligned}$$

The second mode is always faster, because the middle spring helps to pull back.

## Worked example 1: find the two frequencies
<!-- bite: b5154fba-d39e-407f-8999-ba879232e65f -->

**Two 0.50 kg blocks have $k = 50$ N/m and $k_c = 11$ N/m. Find the normal frequencies.**

$k = 50$ N/m, $m = 0.50$ kg, $\omega_1 = ?$.

$$\begin{aligned}
\omega_1^2 &= \frac km &&\text{put the values in} \\
&= \frac{50}{0.50} &&\text{divide} \\
&= 100 &&\text{take the root} \\
\omega_1 &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

$k = 50$ N/m, $k_c = 11$ N/m, $m = 0.50$ kg, $\omega_2 = ?$.

$$\begin{aligned}
\omega_2^2 &= \frac{k + 2k_c}{m} &&\text{put the values in} \\
&= \frac{50 + 2 \times 11}{0.50} &&\text{multiply 2 by 11} \\
&= \frac{50 + 22}{0.50} &&\text{add on top} \\
&= \frac{72}{0.50} &&\text{divide} \\
&= 144 &&\text{take the square root of both sides} \\
\omega_2 &= \mathbf{12 \text{ rad/s}}
\end{aligned}$$

![The two modes against time: 10 rad/s together, and 12 rad/s against each other.](images/cou-ex1.svg)

## Worked example 2: how stiff is the middle spring?
<!-- bite: e5659f77-e606-4e7d-91be-f9165918ce0a -->

**Two 1.0 kg blocks have normal frequencies of 5.0 rad/s and 7.0 rad/s. Find $k$ and $k_c$.**

The slower mode is the "together" one.

$\omega_1 = 5.0$ rad/s, $m = 1.0$ kg, $k = ?$.

$$\begin{aligned}
\omega_1^2 &= \frac km &&\text{multiply both sides by m} \\
k &= m\omega_1^2 &&\text{put the values in} \\
&= 1.0 \times 5.0^{2} &&\text{square 5.0} \\
&= 1.0 \times 25 &&\text{multiply} \\
&= \mathbf{25 \text{ N/m}}
\end{aligned}$$

$\omega_2 = 7.0$ rad/s, $k = 25$ N/m, $m = 1.0$ kg, $k_c = ?$.

$$\begin{aligned}
\omega_2^2 &= \frac{k + 2k_c}{m} &&\text{multiply both sides by m} \\
m\omega_2^2 &= k + 2k_c &&\text{take k from both sides} \\
m\omega_2^2 - k &= 2k_c &&\text{divide both sides by 2} \\
k_c &= \frac{m\omega_2^2 - k}{2} &&\text{put the values in} \\
&= \frac{1.0 \times 7.0^2 - 25}{2} &&\text{square 7.0} \\
&= \frac{1.0 \times 49 - 25}{2} &&\text{multiply on top} \\
&= \frac{49 - 25}{2} &&\text{subtract on top} \\
&= \frac{24}{2} &&\text{divide} \\
&= \mathbf{12 \text{ N/m}}
\end{aligned}$$

![Blocks of 1.0 kg with 25 N/m at the walls and 12 N/m in the middle.](images/cou-ex2.svg)

## Any motion is a mix of the modes
<!-- bite: 022bd371-4c3c-4649-ae11-545dae1323a8 -->

Pull only block 1 by 4 cm. That is neither mode. But it is half of each: 2 cm of "together" plus 2 cm of "against". Block 1 gets $2 + 2 = 4$, and block 2 gets $2 - 2 = 0$. Correct!

> **Every motion of coupled oscillators is a sum of their normal modes.**

With a size of $p$ for "together" and $q$ for "against":

$$\begin{aligned}
p &= \frac{x_1 + x_2}{2} \qquad q = \frac{x_1 - x_2}{2}
\end{aligned}$$

$$\begin{aligned}
x_1 &= p\cos\omega_1t + q\cos\omega_2t \\
x_2 &= p\cos\omega_1t - q\cos\omega_2t
\end{aligned}$$

This works when the blocks are let go from rest, with $x_1$ and $x_2$ measured at the start.

![4 and 0 is made from 2 and 2 plus 2 and −2.](images/cou-mix.svg)

## Worked example 3: where are they after half a second?
<!-- bite: 750695f7-ece8-4332-a16b-bc37c399c1af -->

**The blocks have $\omega_1 = 10$ and $\omega_2 = 12$ rad/s. Block 1 is pulled 4.0 cm to the right, block 2 is held at 0, and both are let go. Where are they after 0.50 s?**

$x_1 = 4.0$ cm, $x_2 = 0$ cm, $p = ?$.

$$\begin{aligned}
p &= \frac{x_1 + x_2}{2} &&\text{put the start in} \\
&= \frac{4.0 + 0}{2} &&\text{add on top} \\
&= \frac{4}{2} &&\text{divide} \\
&= 2.0 \text{ cm}
\end{aligned}$$

In the same way:

$x_1 = 4.0$ cm, $x_2 = 0$ cm, $q = ?$.

$$\begin{aligned}
q &= \frac{x_1 - x_2}{2} &&\text{put the values in} \\
&= \frac{4.0 - 0}{2} &&\text{subtract on top} \\
&= \frac{4}{2} &&\text{divide} \\
&= 2.0 \text{ cm}
\end{aligned}$$

$p = 2.0$ cm, $q = 2.0$ cm, $\omega_1 = 10$ rad/s, $\omega_2 = 12$ rad/s, $t = 0.50$ s, $x_1 = ?$.

$$\begin{aligned}
x_1 &= p\cos\omega_1t + q\cos\omega_2t &&\text{put the values in} \\
&= 2.0 \cos(10 \times 0.50) + 2.0 \cos(12 \times 0.50) &&\text{multiply 10 by 0.50} \\
&= 2.0 \cos(5) + 2.0 \cos(12 \times 0.50) &&\text{find cos 5} \\
&= 2.0 \times 0.2837 + 2.0 \cos(12 \times 0.50) &&\text{multiply 2.0 by 0.2837} \\
&= 0.5674 + 2.0 \cos(12 \times 0.50) &&\text{multiply 12 by 0.50} \\
&= 0.5674 + 2.0 \cos(6) &&\text{find cos 6} \\
&= 0.5674 + 2.0 \times 0.9602 &&\text{multiply} \\
&= 0.5674 + 1.9204 &&\text{add} \\
&= \mathbf{2.49 \text{ cm}}
\end{aligned}$$

$p = 2.0$ cm, $q = 2.0$ cm, $\omega_1 = 10$ rad/s, $\omega_2 = 12$ rad/s, $t = 0.50$ s, $x_2 = ?$.

$$\begin{aligned}
x_2 &= p\cos\omega_1t - q\cos\omega_2t &&\text{put the values in} \\
&= 2.0 \cos(10 \times 0.50) - 2.0 \cos(12 \times 0.50) &&\text{multiply 10 by 0.50} \\
&= 2.0 \cos(5) - 2.0 \cos(12 \times 0.50) &&\text{find cos 5} \\
&= 2.0 \times 0.2837 - 2.0 \cos(12 \times 0.50) &&\text{multiply 2.0 by 0.2837} \\
&= 0.5674 - 2.0 \cos(12 \times 0.50) &&\text{multiply 12 by 0.50} \\
&= 0.5674 - 2.0 \cos(6) &&\text{find cos 6} \\
&= 0.5674 - 2.0 \times 0.9602 &&\text{multiply} \\
&= 0.5674 - 1.9204 &&\text{subtract} \\
&= \mathbf{-1.35 \text{ cm}}
\end{aligned}$$

Block 1 is 2.49 cm to the right, and block 2 is 1.35 cm to the left.

![Where the two blocks are after 0.50 s.](images/cou-ex3.svg)

## The energy goes over and comes back
<!-- bite: 62f97ecb-b585-4dcc-9bad-0a139b2faa0c -->

At the start the two modes agree at block 1 and cancel at block 2. But mode 2 is faster, so it slowly gets ahead. When it is **half a turn** ($\pi$) ahead, they cancel at block 1 and agree at block 2. All the energy has crossed over.

$$\begin{aligned}
(\omega_2 - \omega_1)t &= \pi &&\text{divide both sides by the difference} \\
t &= \mathbf{\frac{\pi}{\omega_2 - \omega_1}}
\end{aligned}$$

A weak coupling makes the two frequencies almost equal, so the energy needs a long time.

![x₁ and x₂ against time: when one is big, the other is small.](images/cou-beats.svg)

## Worked example 4: when does block 1 stop?
<!-- bite: 3d515b53-1ba7-40ba-8ce1-9b91986ddef4 -->

**For $\omega_1 = 10$ and $\omega_2 = 12$ rad/s, when has all the energy gone to block 2, and when is it back?**

$\omega_1 = 10$ rad/s, $\omega_2 = 12$ rad/s, $t = ?$.

$$\begin{aligned}
t &= \frac{\pi}{\omega_2 - \omega_1} &&\text{put the values in} \\
&= \frac{\pi}{12 - 10} &&\text{subtract below} \\
&= \frac{\pi}{2} &&\text{divide} \\
&= \mathbf{1.57 \text{ s}}
\end{aligned}$$

It is back after twice that time: **3.14 s**.

![The energy of the two blocks: it crosses over at 1.57 s and is back at 3.14 s.](images/cou-ex4.svg)

## Worked example 5: two pendulums
<!-- bite: 47f87233-e580-4149-806e-6b9b950744e2 -->

**Two pendulums have bobs of 0.40 kg on threads 0.392 m long. A weak spring of $k_c = 2.2$ N/m joins the bobs. Find the normal frequencies. ($g = 9.8$ m/s²)**

For small swings, a pendulum acts like a spring with $\dfrac km = \dfrac gL$. The rest is the same.

$g = 9.8$ m/s², $L = 0.392$ m, $\omega_1 = ?$.

$$\begin{aligned}
\omega_1^2 &= \frac gL &&\text{put the values in} \\
&= \frac{9.8}{0.392} &&\text{divide} \\
&= 25 &&\text{take the root} \\
\omega_1 &= \mathbf{5.0 \text{ rad/s}}
\end{aligned}$$

$g = 9.8$ m/s², $L = 0.392$ m, $k_c = 2.2$ N/m, $m = 0.40$ kg, $\omega_2 = ?$.

$$\begin{aligned}
\omega_2^2 &= \frac gL + \frac{2k_c}{m} &&\text{put the values in} \\
&= \frac{9.8}{0.392} + \frac{2 \times 2.2}{0.40} &&\text{divide 9.8 by 0.392} \\
&= 25 + \frac{2 \times 2.2}{0.40} &&\text{multiply 2 by 2.2} \\
&= 25 + \frac{4.4}{0.40} &&\text{divide} \\
&= 25 + 11 &&\text{add} \\
&= 36 &&\text{take the square root of both sides} \\
\omega_2 &= \mathbf{6.0 \text{ rad/s}}
\end{aligned}$$

![Two pendulums with a spring between the bobs.](images/cou-ex5.svg)

## When the two sides are different
<!-- bite: 17320314-698f-41d9-aaa7-2af943557c1e -->

Now hang one block under another: wall, spring, block, spring, block. There is no mirror, so we can't guess the modes. We **ask** for them.

$$\begin{aligned}
ma_1 &= -kx_1 + k(x_2 - x_1) \\
ma_2 &= -k(x_2 - x_1)
\end{aligned}$$

In a mode, both blocks have the same $\omega$, so $a_1 = -\omega^2x_1$ and $a_2 = -\omega^2x_2$. Put that in, and write $s$ for $\dfrac{m\omega^2}{k}$. After dividing by $k$:

$$\begin{aligned}
(2 - s)x_1 &= x_2 &&\text{this is the first equation} \\
x_1 &= (1 - s)x_2 &&\text{this is the second; put the first in} \\
x_1 &= (1 - s)(2 - s)x_1 &&\text{divide both sides by x₁} \\
1 &= (1 - s)(2 - s) &&\text{open the brackets} \\
1 &= 2 - 3s + s^2 &&\text{take 1 from both sides} \\
s^2 - 3s + 1 &= 0
\end{aligned}$$

It is a quadratic, so there are two answers: two modes.

![Two blocks hanging one under the other: in the slow mode they move together, in the fast one against each other.](images/cou-chain.svg)

## Worked example 6: one block under another
<!-- bite: 6cb4d293-f3b4-45f5-b387-fff7959eddf7 -->

**Both blocks are 1.0 kg, and both springs have $k = 100$ N/m. Find the normal frequencies.**

$s = ?$.

$$\begin{aligned}
s &= \frac{3 \pm \sqrt{3^2 - 4}}{2} &&\text{square 3} \\
&= \frac{3 \pm \sqrt{9 - 4}}{2} &&\text{subtract under the root} \\
&= \frac{3 \pm \sqrt5}{2} &&\text{take the square root} \\
&= \frac{3 \pm 2.236}{2} &&\text{take the minus sign first} \\
s_1 &= \frac{3 - 2.236}{2} &&\text{subtract on top} \\
&= \frac{0.764}{2} &&\text{divide} \\
&= 0.382 &&\text{now take the plus sign} \\
s_2 &= \frac{3 + 2.236}{2} &&\text{add on top} \\
&= \frac{5.236}{2} &&\text{divide} \\
&= 2.618
\end{aligned}$$

$s = 0.382$, $\frac km = 100$ s⁻², $\omega_1 = ?$.

$$\begin{aligned}
\omega_1^2 &= s \times \frac km &&\text{put the values in} \\
&= 0.382 \times 100 &&\text{multiply} \\
&= 38.2 &&\text{take the square root of both sides} \\
\omega_1 &= \mathbf{6.18 \text{ rad/s}}
\end{aligned}$$

$s = 2.618$, $\frac km = 100$ s⁻², $\omega_2 = ?$.

$$\begin{aligned}
\omega_2^2 &= s \times \frac km &&\text{put the values in} \\
&= 2.618 \times 100 &&\text{multiply} \\
&= 261.8 &&\text{take the square root of both sides} \\
\omega_2 &= \mathbf{16.2 \text{ rad/s}}
\end{aligned}$$

In the slow mode $x_2 = (2 - 0.382)x_1 = 1.62x_1$: both go the same way, and the lower one goes farther.

![The two modes: 1 and 1.62 the same way, and 1 and −0.62 opposite ways.](images/cou-ex6.svg)

## Common pitfalls
<!-- bite: b5fb151d-04e4-45e0-9318-0e3ef00b3fb3 -->

- **Thinking that each block has its own frequency.** The frequencies belong to the **whole system**.
- **Forgetting the 2 in $k + 2k_c$.** When both blocks move by $x$ against each other, the middle spring changes by $2x$.
- **Adding the $\omega$'s of the modes.** You add the **motions**.
- **Using degrees.** $\cos 5.0$ here means 5.0 radians.

## Check your understanding
<!-- bite: 48ab2243-5d54-4eb3-8a45-f10911b3616a -->

1. <!-- q: mcq id="341a95f1" -->
   In the "together" mode of two equal blocks, the middle spring

   - [ ] is stretched the most
   - [x] doesn't change its length
   - [ ] is broken
   - [ ] pulls both to the left

   <details><summary>Answer</summary>

   Both blocks move by the same amount, so the distance between them stays the same.

   </details>

2. <!-- q: mcq id="aa956934" -->
   How many normal modes have five blocks in a line, joined by springs?

   - [ ] 1
   - [ ] 2
   - [x] 5
   - [ ] 10

   <details><summary>Answer</summary>

   A line of $n$ blocks has $n$ modes, one for each block.

   </details>

3. <!-- q: gap id="07e8ad77" answers="frequency;middle|centre|center" -->
   In a normal mode, all parts vibrate at the same ___ and pass through the ___ at the same time.

   <details><summary>Answer</summary>

   That is the definition of a normal mode.

   </details>

4. <!-- q: open id="e193e91a" -->
   You make the spring between two pendulums weaker. What happens to the time in which the energy crosses over? Why?

   <details><summary>Answer</summary>

   It gets **longer**. A weaker spring brings $\omega_2$ nearer to $\omega_1$, so $\omega_2 - \omega_1$ is smaller, and $t = \dfrac{\pi}{\omega_2 - \omega_1}$ is bigger.

   </details>

## Check your understanding: worked problems
<!-- bite: e6d54564-3605-4702-8c21-8477070d04c9 -->

1. <!-- q: open id="d1353ddf" -->
   Two 0.20 kg blocks are joined to walls by springs of 20 N/m and to each other by a spring of 6.25 N/m. Find both normal frequencies.

   <details><summary>Answer</summary>

   $k = 20$ N/m, $m = 0.20$ kg, $\omega_1 = ?$.

   $$\begin{aligned}
   \omega_1^2 &= \frac km &&\text{put the values in} \\
   &= \frac{20}{0.20} &&\text{divide} \\
   &= 100 &&\text{take the root} \\
   \omega_1 &= \mathbf{10 \text{ rad/s}}
   \end{aligned}$$

   $k = 20$ N/m, $k_c = 6.25$ N/m, $m = 0.20$ kg, $\omega_2 = ?$.

   $$\begin{aligned}
   \omega_2^2 &= \frac{k + 2k_c}{m} &&\text{put the values in} \\
   &= \frac{20 + 2 \times 6.25}{0.20} &&\text{multiply 2 by 6.25} \\
   &= \frac{20 + 12.5}{0.20} &&\text{add on top} \\
   &= \frac{32.5}{0.20} &&\text{divide} \\
   &= 162.5 &&\text{take the square root of both sides} \\
   \omega_2 &= \mathbf{12.7 \text{ rad/s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="06d405a8" answer="6.28" sigfigs="3" -->
   Two coupled pendulums have normal frequencies of 3.0 and 3.5 rad/s. After how many seconds has the energy crossed over?

   <details><summary>Answer</summary>

   $\omega_1 = 3.0$ rad/s, $\omega_2 = 3.5$ rad/s, $t = ?$.

   $$\begin{aligned}
   t &= \frac{\pi}{\omega_2 - \omega_1} &&\text{put the values in} \\
   &= \frac{\pi}{3.5 - 3.0} &&\text{subtract below} \\
   &= \frac{\pi}{0.5} &&\text{divide} \\
   &= \mathbf{6.28 \text{ s}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="9ad7b561" -->
   Two equal coupled blocks start from rest at $x_1 = 5.0$ cm and $x_2 = 1.0$ cm. How much of each mode is there?

   <details><summary>Answer</summary>

   $x_1 = 5.0$ cm, $x_2 = 1.0$ cm, $p = ?$.

   $$\begin{aligned}
p &= \frac{x_1 + x_2}{2} &&\text{put the values in} \\
&= \frac{5.0 + 1.0}{2} &&\text{add on top} \\
&= \frac{6}{2} &&\text{divide} \\
&= \mathbf{3.0 \text{ cm}}
\end{aligned}$$

   $x_1 = 5.0$ cm, $x_2 = 1.0$ cm, $q = ?$.

   $$\begin{aligned}
q &= \frac{x_1 - x_2}{2} &&\text{put the values in} \\
&= \frac{5.0 - 1.0}{2} &&\text{subtract on top} \\
&= \frac{4}{2} &&\text{divide} \\
&= \mathbf{2.0 \text{ cm}}
\end{aligned}$$

   Check: $3 + 2 = 5$ and $3 - 2 = 1$.

   </details>

4. <!-- q: exact id="6906c3ce" answer="22" -->
   Two 2.0 kg blocks have $k = 18$ N/m, and the faster mode has $\omega_2^2 = 31$. Find $k_c$ in N/m.

   <details><summary>Answer</summary>

   $\omega_2^2 = 31$, $m = 2.0$ kg, $k = 18$ N/m, $k_c = ?$.

   $$\begin{aligned}
   \omega_2^2 &= \frac{k + 2k_c}{m} &&\text{multiply both sides by m} \\
   m\omega_2^2 &= k + 2k_c &&\text{take k from both sides} \\
   m\omega_2^2 - k &= 2k_c &&\text{divide both sides by 2} \\
   k_c &= \frac{m\omega_2^2 - k}{2} &&\text{put the values in} \\
   &= \frac{2.0 \times 31 - 18}{2} &&\text{multiply on top} \\
   &= \frac{62 - 18}{2} &&\text{subtract on top} \\
   &= \frac{44}{2} &&\text{divide} \\
   &= \mathbf{22 \text{ N/m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 246ec56a-7a60-462a-b2a9-daa95efd4dfe -->

1. <!-- card: id="d28a492d" --> What are coupled oscillators?

   <details><summary>Answer</summary>

   Vibrating bodies that are joined, so that the motion of one affects the other.

   </details>

2. <!-- card: id="dca10178" --> What is a normal mode?

   <details><summary>Answer</summary>

   A motion in which all parts vibrate at the same frequency and pass through the middle together.

   </details>

3. <!-- card: id="8489616c" --> What is $\omega^2$ for the "together" mode of two equal blocks?

   <details><summary>Answer</summary>

   $\frac km$. The coupling spring does nothing.

   </details>

4. <!-- card: id="9b704beb" --> What is $\omega^2$ for the "against" mode?

   <details><summary>Answer</summary>

   $\frac{k + 2k_c}{m}$.

   </details>

5. <!-- card: id="c547f270" --> How is any motion of the system built?

   <details><summary>Answer</summary>

   As a sum of the normal modes.

   </details>

6. <!-- card: id="004031d9" --> How long does the energy take to cross over?

   <details><summary>Answer</summary>

   $t = \frac{\pi}{\omega_2 - \omega_1}$.

   </details>

## Before moving on
<!-- bite: 0f6d9397-00de-4b00-9570-03103f520649 -->

You are done when you can, with the lesson closed:

- [ ] Draw the two modes of two equal blocks.
- [ ] Explain the 2 in $k + 2k_c$.
- [ ] Split a start of 6 cm and 0 cm into the two modes.

Two joined blocks pass a push to each other. Now join a thousand of them in a line, and shake the first one. The push runs down the whole line, while each block only shakes in its place. That is a wave. **Next:** [[physics/16-waves|Waves]].

## Related
<!-- bite: 8136c000-cf7f-445a-b6ad-59465a7f8bed -->

- [[mathematics/06-calculus/05-ode/09-systems-of-linear-odes|Systems of Linear ODEs]]: the same work with matrices
- [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]]: each normal frequency has its own resonance

## About this lesson
<!-- bite: d4c293fb-2a9d-4140-8f66-80b698879043 -->

**Level:** Foundation. **Covers:** coupled oscillators, normal modes and normal frequencies, the superposition of modes, the exchange of energy, coupled pendulums, and two unequal ends. We take $g = 9.8$ m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/waves_104.py`.
