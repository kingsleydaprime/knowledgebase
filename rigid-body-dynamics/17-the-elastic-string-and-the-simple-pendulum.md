---
id: ba2558d3-67a7-469a-8363-9dbad1f6b2ff
---

# The Elastic String and the Simple Pendulum

**A weight on a stretchy string and a weight on a swinging string both go to and fro in simple harmonic motion.**

## Before you start
<!-- bite: e4a44c43-d804-43aa-8cb7-ebc12ac5fd96 -->

- You know simple harmonic motion, $a = -\omega^2x$: [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].
- You can draw the forces on a body and use $F = ma$: [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].
- You can use conservation of energy: [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

**What you will be able to do after this lesson:**

1. Find the tension and the energy in an elastic string.
2. Show that a hanging mass moves in SHM, and find its period.
3. Find how far a bungee jumper falls.
4. Handle a string that goes slack.
5. Show that a pendulum with small swings moves in SHM, and find its period.

## What an elastic string is
<!-- bite: 959289f6-e125-4ef5-bcad-acf1c7675b3c -->

A rubber band pulls back when you stretch it, and the more you stretch it, the harder it pulls. But push its ends together and it does nothing. It only goes slack.

> **An elastic string is a string that stretches, with a tension proportional to its extension: $T = \dfrac{\lambda x}{l}$. This is Hooke's law.**

## Natural length, extension, modulus
<!-- bite: 37cd303b-d3eb-4be4-9fe4-2956b3f80d54 -->

- $l$ is the **natural length**: how long it is with no pull.
- $x$ is the **extension**: how much longer it is now.
- $\lambda$ (lambda) is the **modulus of elasticity**, in newtons. It is the pull that would double the length, because $x = l$ gives $T = \lambda$.

A string is not a spring: when $x$ would be negative, the string is **slack** and $T = 0$.

![The tension against the extension: a straight line from 0, flat at 0 while the string is slack, reaching λ when the extension is l.](images/els-hooke.svg)

## The energy in the string
<!-- bite: db21b072-9b90-4b91-bdca-c86bbf9eafcc -->

The work done to stretch it is the area under the graph of tension: a triangle with base $x$ and height $\dfrac{\lambda x}{l}$.

> **The energy stored in an elastic string is $E = \dfrac{\lambda x^2}{2l}$.**

It is the spring's $\frac12kx^2$, with $k = \dfrac\lambda l$. So everything that you know about a spring works here, as long as the string stays tight.

## Hanging still, then bouncing
<!-- bite: 39da4f33-4d45-4f52-8f16-dfa50e885a51 -->

Hang a mass $m$ on the string. It rests when the tension equals the weight. Call that extension $d$: $\dfrac{\lambda d}{l} = mg$.

Now pull it down a further $x$, and let go. Take down as positive:

$$\begin{aligned}
ma &= mg - \frac{\lambda(d + x)}{l} &&\text{open the bracket} \\
&= mg - \frac{\lambda d}{l} - \frac{\lambda x}{l} &&\frac{\lambda d}{l} = mg \text{, so the first two cancel} \\
ma &= -\frac{\lambda x}{l} &&\text{divide both sides by } m \\
a &= -\frac{\lambda}{ml}x
\end{aligned}$$

## When is it SHM?
<!-- bite: fc360b59-8c38-4067-9e9a-a0771ad509c0 -->

That is SHM about the place where it hung at rest, with $\omega^2 = \dfrac{\lambda}{ml}$. The weight only moves the centre. **It is SHM only while the string is tight**, which needs an amplitude of $d$ or less.

![Three strings: with no load, hanging at rest with extension d, and pulled down a further x.](images/els-hang.svg)

## Worked example 1: hang it up
<!-- bite: 41b93b35-0254-4462-b335-d7aa8e82f73a -->

A 1 kg mass hangs from a string with natural length 2 m and modulus 80 N. How far does the string stretch?

We know $m = 1$, $l = 2$, $\lambda = 80$. The unknown $d = ?$

$$\begin{aligned}
\frac{\lambda d}{l} &= mg &&\text{put the values in} \\
\frac{80d}{2} &= 10 &&\text{divide} \\
40d &= 10 &&\text{divide both sides by 40} \\
d &= \mathbf{0.25 \text{ m}}
\end{aligned}$$

![The 1 kg mass at rest, 2.25 m below the ceiling, with 10 N up and 10 N down.](images/els-ex1.svg)

## Worked example 2: make it bounce
<!-- bite: 541fe93d-71b0-4acb-84bc-8d6ff6c679b1 -->

The mass of Worked example 1 is pulled down a further 0.1 m and let go. Find the period and the greatest speed.

The amplitude is 0.1 m, less than 0.25 m, so the string stays tight and it is SHM all the way. The unknown $\omega = ?$

$$\begin{aligned}
\omega^2 &= \frac{\lambda}{ml} &&\text{put the values in} \\
&= \frac{80}{1 \times 2} &&\text{divide} \\
&= 40 &&\text{take the positive root} \\
\omega &= 6.32 \text{ rad/s}
\end{aligned}$$

$T = \dfrac{2\pi}{\omega} = \mathbf{0.993 \text{ s}}$, and the greatest speed is $\omega A = 6.32 \times 0.1 = \mathbf{0.632 \text{ m/s}}$, as it passes the rest place.

![The extension against time, swinging between 0.15 and 0.35 about 0.25. It never reaches 0, so the string stays tight.](images/els-ex2.svg)

## Worked example 3: the bungee jump
<!-- bite: 54466020-0391-4903-b926-aaea74f1ec37 -->

A 60 kg jumper steps off a bridge, tied to it by an elastic rope with natural length 10 m and modulus 2400 N. How far below the bridge do they stop, and what is the tension there?

Let the greatest extension be $x$. They start at rest and stop for a moment at the bottom, so all the energy lost in height is in the rope. The unknown $x = ?$

$$\begin{aligned}
mg(l + x) &= \frac{\lambda x^2}{2l} &&\text{put the values in} \\
600(10 + x) &= 120x^2 &&\text{divide both sides by 120} \\
5(10 + x) &= x^2 &&\text{open the bracket, and take the left side from both sides} \\
0 &= x^2 - 5x - 50 &&\text{factorise} \\
0 &= (x - 10)(x + 5)
\end{aligned}$$

$x$ can't be negative, so $x = 10$ and they stop $10 + 10 = \mathbf{20 \text{ m}}$ below the bridge. The tension is $\dfrac{2400 \times 10}{10} = \mathbf{2400 \text{ N}}$, four times the jumper's weight. So up they go again.

![The jump in three stages: the bridge, 10 m down where the rope goes tight, and 20 m down where the jumper stops.](images/els-ex3.svg)

## Worked example 4: when is the jumper fastest?
<!-- bite: 14c6d8bd-165f-4a18-bddf-8bad69763279 -->

Find the greatest speed of the jumper in Worked example 3.

They speed up while the weight beats the tension. So the speed is greatest when the two are **equal**: $\dfrac{2400x}{10} = 600$, so $x = 2.5$ m. The unknown $v = ?$

$$\begin{aligned}
\tfrac12mv^2 &= mg(l + x) - \frac{\lambda x^2}{2l} &&\text{put the values in} \\
30v^2 &= 600(12.5) - 120(6.25) &&\text{multiply, and subtract} \\
30v^2 &= 6750 &&\text{divide both sides by 30} \\
v^2 &= 225 &&\text{take the positive root} \\
v &= \mathbf{15 \text{ m/s}}
\end{aligned}$$

That is after 12.5 m. It isn't at 10 m, where the rope first goes tight.

![The jumper's speed against the distance fallen: it rises, peaks at 15 m/s after 12.5 m, and falls to 0 at 20 m.](images/els-ex4.svg)

## Worked example 5: the string goes slack
<!-- bite: b73f10ab-3dda-4f21-bf0f-93257ec5f09b -->

A 2 kg puck on a smooth table is tied to a pin by an elastic string with $l = 1$ m and $\lambda = 8$ N. It is held 1.5 m from the pin and let go. How long does it take to reach the pin?

**While it is tight:** the extension is 0.5 m, and the centre is where the string goes slack.

$$\begin{aligned}
\omega^2 &= \frac{\lambda}{ml} &&\text{put the values in} \\
&= \frac{8}{2 \times 1} &&\text{divide, and take the positive root} \\
\omega &= 2 \text{ rad/s}
\end{aligned}$$

From an end to the centre is a quarter of a period: $\dfrac14 \times \dfrac{2\pi}{2} = 0.785$ s. There it has its greatest speed, $\omega A = 2 \times 0.5 = \mathbf{1 \text{ m/s}}$.

**While it is slack:** no force acts, so it goes on at a steady 1 m/s. The last 1 m takes 1 s.

The total is $0.785 + 1 = \mathbf{1.79 \text{ s}}$.

![The speed against time: a quarter of a sine wave up to 1 m/s, then a flat line.](images/els-ex5.svg)

## What a simple pendulum is
<!-- bite: 5c8f224c-1c29-4d06-9ed3-83a131bc1564 -->

> **A simple pendulum is a small heavy body, the bob, on a light string that doesn't stretch, swinging from a fixed point.**

"Light" means that we ignore the weight of the string. A child on a swing is nearly one.

Two forces act on the bob: the tension along the string and the weight. The tension is always at right angles to the path, so only the weight can speed it up. Its part along the path is $mg\sin\theta$, back towards the middle.

![A pendulum at an angle θ. The weight has a part mg sin θ along the path, back to the middle.](images/pen-forces.svg)

## Why its swings are SHM
<!-- bite: 1c2c881d-d9ba-47bd-9ce3-72f619da3a7a -->

Let $s = l\theta$ be the distance along the arc from the middle ($\theta$ in radians).

$$\begin{aligned}
ma &= -mg\sin\theta &&\text{divide both sides by } m \\
a &= -g\sin\theta &&\text{for a small angle in radians, } \sin\theta \approx \theta \\
a &\approx -g\theta &&\theta = \frac sl \\
a &\approx -\frac gls
\end{aligned}$$

So for small swings it is SHM, with $\omega^2 = \dfrac gl$ and

$$T = 2\pi\sqrt{\frac lg}$$

## What is missing from the formula
<!-- bite: 66d77541-0659-41dc-8977-6f8224b0bcd3 -->

**The mass isn't there**, and neither is the size of the swing. A heavy bob and a light bob keep time together.

The step $\sin\theta \approx \theta$ is good up to about 10°. At 10° the angle is 0.1745 and the sine is 0.1736: half a percent apart.

![The graphs of θ and sin θ. They lie together for small angles, then sin θ falls below.](images/pen-small.svg)

## Worked example 6: a clock that ticks seconds
<!-- bite: f171c8a5-b823-4ffd-b4a8-468c08f6fe68 -->

A pendulum clock ticks at each end of the swing, one tick each second. So the period is 2 s. How long is the pendulum? The unknown $l = ?$

$$\begin{aligned}
T &= 2\pi\sqrt{\frac lg} &&\text{divide both sides by } 2\pi \text{, and square} \\
\frac{T^2}{4\pi^2} &= \frac lg &&\text{multiply both sides by } g \\
l &= \frac{gT^2}{4\pi^2} &&\text{put the values in} \\
&= \frac{10 \times 4}{39.48} &&\text{work it out} \\
&= \mathbf{1.01 \text{ m}}
\end{aligned}$$

That is why old clocks that stand on the floor are so tall.

![The period against the length: a square root curve, with T = 2 at l = 1.01.](images/pen-ex6.svg)

## Worked example 7: how fast is the bob?
<!-- bite: 00cb829d-084d-4dae-81c9-563e4946d879 -->

A pendulum 0.4 m long is pulled 5° to one side and let go. Find its period and its greatest speed.

The unknown $\omega = ?$

$$\begin{aligned}
\omega^2 &= \frac gl &&\text{put the values in} \\
&= \frac{10}{0.4} &&\text{divide, and take the positive root} \\
\omega &= 5 \text{ rad/s}
\end{aligned}$$

$T = \dfrac{2\pi}{5} = \mathbf{1.26 \text{ s}}$. The angle is $5 \times \dfrac{\pi}{180} = 0.0873$ rad, so the amplitude along the arc is $0.4 \times 0.0873 = 0.0349$ m. The greatest speed is $\omega A = 5 \times 0.0349 = \mathbf{0.175 \text{ m/s}}$.

**Check with energy:** the bob drops $0.4(1 - \cos5°) = 0.00152$ m, and $\sqrt{2 \times 10 \times 0.00152} = 0.174$ m/s. ✓ The tiny difference is the $\sin\theta \approx \theta$ step.

![The pendulum at 5 degrees to one side, and passing the middle at 0.175 m/s.](images/pen-ex7.svg)

## Both on one page
<!-- bite: 768f360d-a2c9-4c90-8e3d-cd5f231db4a7 -->

| | Elastic string | Pendulum |
| :--- | :--- | :--- |
| what pulls it back | the tension | the weight |
| $\omega^2$ | $\dfrac{\lambda}{ml}$ | $\dfrac gl$ |
| period | $2\pi\sqrt{\dfrac{ml}{\lambda}}$ | $2\pi\sqrt{\dfrac lg}$ |
| the mass matters? | yes | no |
| $g$ matters? | only for where the centre is | yes |
| it is SHM only if | the string stays tight | the swing is small |

**For a fall or a jump**, use energy: height lost $=\dfrac{\lambda x^2}{2l}$ + kinetic energy.

## Check your understanding
<!-- bite: c490a2d9-bf21-49f7-ac5b-c43b0f531155 -->

1. <!-- q: mcq id="be6298e5" -->
   A string has natural length 3 m. It is held so that its ends are 2 m apart. What is its tension?

   - [x] 0
   - [ ] $\frac{\lambda}{3}$
   - [ ] $-\frac{\lambda}{3}$
   - [ ] $\lambda$

   <details><summary>Answer</summary>

   It is shorter than its natural length, so it is slack. A string can't push.

   </details>

2. <!-- q: mcq id="dae68166" -->
   A child gets off a swing and a heavy adult sits on it. What happens to the period? (Treat both as a simple pendulum of the same length.)

   - [ ] It gets longer
   - [ ] It gets shorter
   - [x] It stays the same
   - [ ] It depends on the push

   <details><summary>Answer</summary>

   $T = 2\pi\sqrt{\frac lg}$ has no mass in it.

   </details>

3. <!-- q: gap id="c1fd8e60" answers="2|two|twice" -->
   To double the period of a pendulum, make it 4 times as long. If you make an elastic string's mass 4 times as big, the period of the bounce becomes ___ times as long.

   <details><summary>Answer</summary>

   $T = 2\pi\sqrt{\frac{ml}{\lambda}}$, and $\sqrt4 = 2$.

   </details>

4. <!-- q: open id="700c82a5" -->
   You take a pendulum and a mass on an elastic string to the Moon, where $g$ is smaller. What happens to each period?

   <details><summary>Answer</summary>

   The pendulum swings more slowly, because $T = 2\pi\sqrt{\frac lg}$ grows when $g$ falls. The bouncing mass keeps the same period, because $2\pi\sqrt{\frac{ml}{\lambda}}$ has no $g$. It only hangs with a smaller stretch.

   </details>

## Check your understanding: worked problems
<!-- bite: 81f04af1-21df-4c1f-90d5-34e5a6d9b6dc -->

1. <!-- q: exact id="7f977368" answer="0.4" accept="0.4 m|2/5" -->
   A 3 kg mass hangs from a string with $l = 1.6$ m and $\lambda = 120$ N. Find the extension in metres.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{\lambda d}{l} &= mg &&\text{put the values in} \\
   75d &= 30 &&\text{divide both sides by 75} \\
   d &= \mathbf{0.4 \text{ m}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="9f622615" -->
   The mass in the last question is pulled down 0.2 m more and let go. Find the period and the greatest speed.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \omega^2 &= \frac{\lambda}{ml} &&\text{put the values in} \\
   &= \frac{120}{3 \times 1.6} &&\text{divide, and take the positive root} \\
   \omega &= 5 \text{ rad/s}
   \end{aligned}$$

   $T = \frac{2\pi}{5} = \mathbf{1.26 \text{ s}}$, and the greatest speed is $5 \times 0.2 = \mathbf{1 \text{ m/s}}$. (0.2 is less than 0.4, so it stays tight.)

   </details>

3. <!-- q: open id="bd52b9b5" -->
   A 0.5 kg ball is tied to a ceiling by a string with $l = 1$ m and $\lambda = 20$ N. It is dropped from the ceiling. How far down does it go?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   mg(l + x) &= \frac{\lambda x^2}{2l} &&\text{put the values in} \\
   5(1 + x) &= 10x^2 &&\text{divide both sides by 5, and take the left side across} \\
   0 &= 2x^2 - x - 1 &&\text{factorise} \\
   0 &= (x - 1)(2x + 1)
   \end{aligned}$$

   $x = 1$, so it goes $1 + 1 = \mathbf{2 \text{ m}}$ down.

   </details>

4. <!-- q: exact id="f9d6b50a" answer="2.5" accept="2.5 m|2.5m" -->
   A pendulum has a period of $\pi$ s. Find its length in metres.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   l &= \frac{gT^2}{4\pi^2} &&\text{put } T = \pi \text{ in} \\
   &= \frac{10\pi^2}{4\pi^2} &&\pi^2 \text{ cancels} \\
   &= \mathbf{2.5 \text{ m}}
   \end{aligned}$$

   </details>

5. <!-- q: open id="20e82c00" -->
   A pendulum makes 50 complete swings in 80 s. Find its length.

   <details><summary>Answer</summary>

   $T = \dfrac{80}{50} = 1.6$ s.

   $$\begin{aligned}
   l &= \frac{gT^2}{4\pi^2} &&\text{put the values in} \\
   &= \frac{10 \times 2.56}{39.48} &&\text{work it out} \\
   &= \mathbf{0.648 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: ef361c18-d22f-43c1-bd7b-e7216019a867 -->

1. <!-- card: id="ce7904da" --> State Hooke's law for an elastic string.

   <details><summary>Answer</summary>

   $T = \dfrac{\lambda x}{l}$, while the string is tight.

   </details>

2. <!-- card: id="eccfff3e" --> What is the energy stored in an elastic string?

   <details><summary>Answer</summary>

   $\dfrac{\lambda x^2}{2l}$.

   </details>

3. <!-- card: id="93838c9e" --> What is $\omega^2$ for a mass on an elastic string?

   <details><summary>Answer</summary>

   $\dfrac{\lambda}{ml}$.

   </details>

4. <!-- card: id="7940759e" --> When does a mass hanging on an elastic string stop being in SHM?

   <details><summary>Answer</summary>

   When the amplitude is more than the extension at rest, so the string goes slack.

   </details>

5. <!-- card: id="e03fd394" --> What is the period of a simple pendulum?

   <details><summary>Answer</summary>

   $2\pi\sqrt{\dfrac lg}$, for small swings.

   </details>

6. <!-- card: id="c06fb33c" --> Why must a pendulum's swing be small for SHM?

   <details><summary>Answer</summary>

   Because the proof uses $\sin\theta \approx \theta$.

   </details>

## Before moving on
<!-- bite: 40183bc3-69d4-4427-bdd3-faecc0b81be2 -->

You are done when you can, with the lesson closed:

- [ ] Show that a mass on an elastic string moves in SHM about its rest place.
- [ ] Find how far a jumper falls.
- [ ] Get $T = 2\pi\sqrt{\frac lg}$ from the forces on the bob.

One bob on one string is easy. A robot arm, or a door on a hinge on a moving car, is many bodies joined together. How do you write down what each joint allows? **Next:** [[rigid-body-dynamics/18-multibody-dynamics-1-kinematic-constraints|Multibody Dynamics 1]].

## Related
<!-- bite: d326a122-37b5-46f3-87f1-2bcc1a7273c9 -->

- [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]]: $\omega$, amplitude, and the energy of the swing
- [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]]: a real body that swings, not only a point
- [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]]: timing a pendulum to measure $g$

## About this lesson
<!-- bite: 02959f93-7bea-47e7-a2f0-bcde79309aa4 -->

**Level:** Foundation. **Covers:** Hooke's law and the energy of an elastic string, vertical oscillations, strings that go slack, bungee problems, and the simple pendulum for small swings. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/applied_103.py`.
