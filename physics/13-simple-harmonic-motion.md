---
id: ebaac192-3535-41ce-bea2-34917abd7803
---

# Simple Harmonic Motion

**In simple harmonic motion, a body swings to and fro because something always pulls it back to the middle, harder the farther it goes.**

## Before you start
<!-- bite: 8bb0efa1-c42c-4409-ad77-ea6f15fec4fa -->

- You can use $F = ma$: [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].
- You know kinetic energy, and the energy in a stretched spring: [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].
- You can differentiate $\sin$ and $\cos$: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- You can measure an angle in radians (a full turn is $2\pi$ radians).

**What you will be able to do after this lesson:**

1. Say when a motion is simple harmonic, and prove it.
2. Find its period and its frequency.
3. Find the place, speed and acceleration at any time.
4. Follow the energy as it changes from one kind to the other.

## What simple harmonic motion is
<!-- bite: 7fe9eb91-8225-494a-9a5f-9ec093c216bc -->

Press down on the bonnet of a car and let go. It comes up, goes past the middle, and comes back. The springs always push it **towards** the middle.

> **Simple harmonic motion (SHM) is motion in a line in which the acceleration is proportional to the distance from a fixed point and always points towards that point: $a = -\omega^2x$.**

## Reading the definition
<!-- bite: c3361e50-6110-45ea-9da7-19ac208f24b2 -->

- The **fixed point** is the centre, where the body would rest.
- **Proportional** means: twice as far out, twice the acceleration.
- The **minus sign** says "back to the centre".
- $\omega$ (omega) is a constant, in radians per second. A stiff spring has a big $\omega$.

![A block between a wall spring and the end of its swing. At three places the acceleration arrow points to the centre, and is longer farther out.](images/shm-def.svg)

## The words you need
<!-- bite: 8eb840c8-2b19-4cd2-88ce-0b9e27fc6af0 -->

> **The amplitude $A$ is the greatest distance from the centre. The period $T$ is the time for one complete to-and-fro. The frequency $f$ is the number of complete swings in one second.**

One complete swing means out, back, out the other side, and back: it is the whole trip, not half.

$$f = \frac1T \qquad T = \frac{2\pi}{\omega}$$

Frequency is measured in **hertz** (Hz): 5 Hz is 5 swings each second.

## Where does the wave come from?
<!-- bite: cc9f11b3-372b-4dfc-a1da-5496a3e6cd49 -->

Which function gives back itself, with a minus sign, when you differentiate it twice? The cosine does. Try $x = A\cos\omega t$:

$$\begin{aligned}
x &= A\cos\omega t &&\text{differentiate, to get the velocity} \\
v &= -A\omega\sin\omega t &&\text{differentiate again, to get the acceleration} \\
a &= -A\omega^2\cos\omega t &&A\cos\omega t \text{ is } x \\
a &= -\omega^2x
\end{aligned}$$

## The clock and the period
<!-- bite: f8827b4d-3bbd-4f9c-bf89-26aae87e486f -->

So a body let go from $x = A$ at $t = 0$ moves as $x = A\cos\omega t$. If you start the clock when it passes the centre, use $x = A\sin\omega t$.

One full wave of the cosine is $2\pi$, so one period has $\omega T = 2\pi$. That is where $T = \dfrac{2\pi}{\omega}$ comes from.

![Three graphs, one above the other: x, v and a against time. When x is greatest, v is 0 and a is most negative.](images/shm-graphs.svg)

## The speed at any place
<!-- bite: f21eb52e-1906-45be-a925-1762d7614b47 -->

Often you know the place and not the time. Use $\sin^2 + \cos^2 = 1$:

$$\begin{aligned}
v^2 &= A^2\omega^2\sin^2\omega t &&\text{write } \sin^2 \text{ as } 1 - \cos^2 \\
&= \omega^2(A^2 - A^2\cos^2\omega t) &&A\cos\omega t \text{ is } x \\
v^2 &= \omega^2(A^2 - x^2)
\end{aligned}$$

- At the centre, $x = 0$: the speed is greatest, $v = \omega A$, and the acceleration is 0.
- At the ends, $x = \pm A$: the speed is 0, and the acceleration is greatest, $\omega^2A$.

## SHM is the shadow of a circle
<!-- bite: 4b1cb523-7ce2-431b-aa03-2cc8a03c13c7 -->

Fix a ball to the rim of a turning wheel, and shine a light from the side. The shadow on the wall goes up and down in SHM.

The ball goes round at a steady $\omega$ on a circle of radius $A$. After a time $t$ it has turned through the angle $\omega t$, and its shadow is at $A\cos\omega t$. So $\omega$ is a real angular velocity, of a circle that you imagine.

![A circle of radius A with a point at angle ωt, and its shadow on the axis at A cos ωt.](images/shm-circle.svg)

## A mass on a spring
<!-- bite: 100c9221-9104-40f1-a459-4e053ec3f1b6 -->

A spring with stiffness $k$ pulls back with $F = -kx$. Put it in $F = ma$:

$$\begin{aligned}
ma &= -kx &&\text{divide both sides by } m \\
a &= -\frac kmx
\end{aligned}$$

This has the form $a = -\omega^2x$, so it **is** SHM, with $\omega^2 = \dfrac km$ and

$$T = 2\pi\sqrt{\frac mk}$$

A heavier mass swings more slowly, and a stiffer spring swings faster. The amplitude isn't in the formula: a big swing and a small swing take the same time.

## The energy in the swing
<!-- bite: 765d4abe-6440-4a69-9de9-c31736d147e3 -->

> **In SHM the total energy is constant: $E = \frac12mv^2 + \frac12kx^2 = \frac12kA^2$.**

At the ends all of it is in the spring (**potential**). At the centre all of it is in the motion (**kinetic**). In between it is shared. Since $k = m\omega^2$, you can also write $E = \frac12m\omega^2A^2$.

Twice the amplitude means **four** times the energy.

![Two curves against x. The potential energy is a valley, the kinetic energy a hill, and they always add up to the same line.](images/shm-energy.svg)

## SHM on one page
<!-- bite: ef40d194-861a-4593-82a6-4215567e5bc4 -->

| You want | Use |
| :--- | :--- |
| to prove SHM | find $F$ at a distance $x$, put it in $F = ma$, and reach $a = -\omega^2x$ |
| the period | $T = \dfrac{2\pi}{\omega} = \dfrac1f$ |
| the place at a time | $x = A\cos\omega t$ from an end, $x = A\sin\omega t$ from the centre |
| the speed at a place | $v^2 = \omega^2(A^2 - x^2)$ |
| the greatest speed | $\omega A$, at the centre |
| the greatest acceleration | $\omega^2A$, at the ends |
| a mass on a spring | $\omega^2 = \dfrac km$ |
| the energy | $\frac12kA^2 = \frac12m\omega^2A^2$ |

Your calculator must be in **radians** for $\cos\omega t$.

## Worked example 1: a mass on a spring
<!-- bite: ca3e569a-b6f4-44d8-b8e0-8237ecac69d2 -->

A 0.5 kg mass is on a spring with $k = 200$ N/m, on a smooth table. Find $\omega$, the period and the frequency.

We know $m = 0.5$ and $k = 200$. The unknown $\omega = ?$

$$\begin{aligned}
\omega^2 &= \frac km &&\text{put the values in} \\
&= \frac{200}{0.5} &&\text{divide} \\
&= 400 &&\text{take the positive root} \\
\omega &= \mathbf{20 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
T &= \frac{2\pi}{\omega} &&\text{put } \omega = 20 \text{ in} \\
&= \mathbf{0.314 \text{ s}}
\end{aligned}$$

And $f = \dfrac1T = \mathbf{3.18 \text{ Hz}}$: a bit more than three swings each second.

![A 0.5 kg block on a spring, and its x-against-time graph with a period of 0.314 s.](images/shm-ex1.svg)

## Worked example 2: how fast, and where?
<!-- bite: d1d80399-345d-40f3-93a6-b7d2c1f3c0ce -->

A body moves in SHM with $\omega = 5$ rad/s and an amplitude of 0.1 m. Find its greatest speed, its greatest acceleration, and its speed 0.06 m from the centre. The unknown $v = ?$

Greatest speed: $\omega A = 5 \times 0.1 = \mathbf{0.5 \text{ m/s}}$. Greatest acceleration: $\omega^2A = 25 \times 0.1 = \mathbf{2.5 \text{ m/s}^2}$.

$$\begin{aligned}
v^2 &= \omega^2(A^2 - x^2) &&\text{put the values in} \\
&= 25(0.01 - 0.0036) &&\text{work it out} \\
&= 0.16 &&\text{take the positive root} \\
v &= \mathbf{0.4 \text{ m/s}}
\end{aligned}$$

Look: more than halfway out, it still has 80% of its top speed. It slows down mostly near the ends.

![Speed against place is half an ellipse: 0.5 at the centre, 0.4 at x = 0.06, and 0 at the ends.](images/shm-ex2.svg)

## Worked example 3: the tide
<!-- bite: e51ed20e-5412-49b6-a9eb-efa3dceee097 -->

In a harbour the water is 7 m deep on average. It rises and falls in SHM by 3 m each way, with 12 hours from one high tide to the next. A ship needs 8.5 m. How long after high tide must it leave?

Measure $x$ from the average depth. High tide is an end, so $x = A\cos\omega t$, with $A = 3$ and $\omega = \dfrac{2\pi}{12} = \dfrac\pi6$ per hour. The ship needs $x = 8.5 - 7 = 1.5$. The unknown $t = ?$

$$\begin{aligned}
x &= A\cos\omega t &&\text{put the values in} \\
1.5 &= 3\cos\frac{\pi t}{6} &&\text{divide both sides by 3} \\
0.5 &= \cos\frac{\pi t}{6} &&\text{take } \cos^{-1} \text{, in radians} \\
\frac\pi3 &= \frac{\pi t}{6} &&\text{multiply both sides by } \frac6\pi \\
t &= \mathbf{2 \text{ hours}}
\end{aligned}$$

![The depth against time: 10 m at high tide, 8.5 m two hours later, and 4 m at low tide.](images/shm-ex3.svg)

## Worked example 4: find the swing from two speeds
<!-- bite: 06a9193c-4ac2-45ba-a08e-8556c7a7d72f -->

A body in SHM moves at 8 m/s when it is 3 m from the centre, and at 6 m/s when it is 4 m from the centre. Find $\omega$ and $A$.

Use $v^2 = \omega^2(A^2 - x^2)$ twice:

- $64 = \omega^2(A^2 - 9)$
- $36 = \omega^2(A^2 - 16)$

$$\begin{aligned}
64 - 36 &= \omega^2(A^2 - 9) - \omega^2(A^2 - 16) &&\omega^2A^2 \text{ goes away} \\
28 &= 7\omega^2 &&\text{divide both sides by 7, and take the positive root} \\
\omega &= \mathbf{2 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
64 &= \omega^2(A^2 - 9) &&\text{put } \omega^2 = 4 \text{ in, and divide both sides by 4} \\
16 &= A^2 - 9 &&\text{add 9 to both sides, and take the positive root} \\
A &= \mathbf{5 \text{ m}}
\end{aligned}$$

![Half an ellipse of speed against place, passing through (3, 8) and (4, 6) and ending at x = 5.](images/shm-ex4.svg)

## Worked example 5: follow the energy
<!-- bite: 314ec19e-b2c9-4859-885b-9becc4d55b62 -->

The 0.5 kg mass of Worked example 1, with $k = 200$ N/m, is pulled out 0.1 m and let go. Find the total energy, and the kinetic energy and the speed when it is 0.05 m out. The unknown $v = ?$

$$\begin{aligned}
E &= \tfrac12kA^2 &&\text{put the values in} \\
&= \tfrac12(200)(0.01) &&\text{multiply} \\
&= \mathbf{1 \text{ J}}
\end{aligned}$$

At $x = 0.05$ the spring holds $\frac12(200)(0.0025) = 0.25$ J. So the kinetic energy is $1 - 0.25 = \mathbf{0.75 \text{ J}}$.

$$\begin{aligned}
\tfrac12mv^2 &= 0.75 &&\text{put } m = 0.5 \text{ in, and divide both sides by 0.25} \\
v^2 &= 3 &&\text{take the positive root} \\
v &= \mathbf{1.73 \text{ m/s}}
\end{aligned}$$

![Two bars of energy. At the end: 1 J in the spring. Halfway: 0.25 J in the spring and 0.75 J in the motion.](images/shm-ex5.svg)

## Worked example 6: dancing beans
<!-- bite: 2e9ad409-a061-41ce-9355-2ae091e8bcc1 -->

Beans lie on a flat plate that moves up and down in SHM with an amplitude of 0.04 m. At what frequency do they start to leave the plate?

Only gravity can pull a bean down, at 10 m/s² at most. At the top, the plate accelerates downwards at $\omega^2A$. When that reaches $g$, the plate leaves the beans behind. The unknown $\omega = ?$

$$\begin{aligned}
\omega^2A &= g &&\text{put the values in} \\
0.04\,\omega^2 &= 10 &&\text{divide both sides by 0.04} \\
\omega^2 &= 250 &&\text{take the positive root} \\
\omega &= 15.8 \text{ rad/s}
\end{aligned}$$

So $f = \dfrac{\omega}{2\pi} = \mathbf{2.52 \text{ Hz}}$. Shake any faster and the beans jump.

![Beans on a plate at the top of its swing. The plate accelerates down at ω²A, and the beans can follow only up to g.](images/shm-ex6.svg)

## Common pitfalls
<!-- bite: 4e4c1bf5-2a95-4924-a736-9a564231bb8d -->

1. **Degrees.** $\cos\omega t$ needs radians.
2. **Using $v = u + at$.** The acceleration changes all the time, so those equations don't work here.
3. **Measuring $x$ from the wall.** Measure from the centre, where the body would rest.
4. **Half a swing.** From one end to the other is half a period.

## Check your understanding
<!-- bite: 3ecdc6a0-176d-45d9-a352-2e0def48abd4 -->

1. <!-- q: mcq id="f744448e" -->
   In SHM, where is the acceleration greatest?

   - [ ] At the centre
   - [x] At the ends
   - [ ] Halfway out
   - [ ] It is the same everywhere

   <details><summary>Answer</summary>

   $a = -\omega^2x$, so it is greatest where $x$ is greatest: at the ends, where the speed is 0.

   </details>

2. <!-- q: mcq id="bc9d3b8f" -->
   You double the amplitude of a mass on a spring. What happens to the period?

   - [ ] It doubles
   - [ ] It halves
   - [ ] It becomes four times as big
   - [x] It doesn't change

   <details><summary>Answer</summary>

   $T = 2\pi\sqrt{\frac mk}$ has no $A$ in it. The body goes farther, but faster.

   </details>

3. <!-- q: gap id="bb735b96" answers="2;0|zero" -->
   A body in SHM has $a = -4x$. Its $\omega$ is ___ rad/s. Its acceleration at the centre is ___.

   <details><summary>Answer</summary>

   $\omega^2 = 4$, so $\omega = 2$. At the centre $x = 0$, so $a = 0$.

   </details>

4. <!-- q: open id="62d38246" -->
   A ball bounces up and down on a hard floor, again and again. Is that SHM? Explain.

   <details><summary>Answer</summary>

   No. In the air its acceleration is always $g$ downwards. It isn't proportional to the distance from any centre, so $a = -\omega^2x$ is not true.

   </details>

## Check your understanding: worked problems
<!-- bite: 70df3566-a658-4cd6-b5e8-7d9416793db8 -->

1. <!-- q: exact id="8f0e5e66" answer="3.14" accept="pi|π|3.142" -->
   A 2 kg mass is on a spring with $k = 8$ N/m. Find the period in seconds, to 3 significant figures.

   <details><summary>Answer</summary>

   $\omega^2 = \dfrac km = \dfrac82 = 4$, so $\omega = 2$.

   $$\begin{aligned}
   T &= \frac{2\pi}{\omega} &&\text{put } \omega = 2 \text{ in} \\
   &= \mathbf{3.14 \text{ s}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="67c6e30d" -->
   A body in SHM has a period of $\pi$ s and an amplitude of 0.5 m. Find its greatest speed, and its speed 0.3 m from the centre.

   <details><summary>Answer</summary>

   $\omega = \dfrac{2\pi}{T} = 2$ rad/s. The greatest speed is $\omega A = \mathbf{1 \text{ m/s}}$.

   $$\begin{aligned}
   v^2 &= \omega^2(A^2 - x^2) &&\text{put the values in} \\
   &= 4(0.25 - 0.09) &&\text{work it out, and take the positive root} \\
   v &= \mathbf{0.8 \text{ m/s}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="b7cb1d88" -->
   A body starts from the centre and moves in SHM with $A = 0.2$ m and a period of 6 s. Where is it after 1 s?

   <details><summary>Answer</summary>

   $\omega = \dfrac{2\pi}{6} = \dfrac\pi3$. It starts at the centre, so use the sine.

   $$\begin{aligned}
   x &= A\sin\omega t &&\text{put the values in} \\
   &= 0.2\sin\frac\pi3 &&\text{work it out, in radians} \\
   &= \mathbf{0.173 \text{ m}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="c6458769" -->
   A 0.2 kg body moves in SHM with $\omega = 10$ rad/s and $A = 0.3$ m. Find its total energy, and how far from the centre the kinetic and potential energies are equal.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   E &= \tfrac12m\omega^2A^2 &&\text{put the values in} \\
   &= \tfrac12(0.2)(100)(0.09) &&\text{multiply} \\
   &= \mathbf{0.9 \text{ J}}
   \end{aligned}$$

   They are equal when the potential energy is half of the total: $x^2 = \frac12A^2$, so $x = \dfrac{0.3}{\sqrt2} = \mathbf{0.212 \text{ m}}$.

   </details>

## Flashcards
<!-- bite: ad4bef31-9433-48ed-bdaa-54acf7d3923e -->

1. <!-- card: id="7c0fef38" --> What is simple harmonic motion?

   <details><summary>Answer</summary>

   Motion in which the acceleration is proportional to the distance from a fixed point and points towards it: $a = -\omega^2x$.

   </details>

2. <!-- card: id="16b718d5" --> How do you get the period from $\omega$?

   <details><summary>Answer</summary>

   $T = \dfrac{2\pi}{\omega}$.

   </details>

3. <!-- card: id="10a96f82" --> What is the speed at a distance $x$ from the centre?

   <details><summary>Answer</summary>

   $v^2 = \omega^2(A^2 - x^2)$.

   </details>

4. <!-- card: id="575ce401" --> What is the period of a mass on a spring?

   <details><summary>Answer</summary>

   $T = 2\pi\sqrt{\dfrac mk}$.

   </details>

5. <!-- card: id="406c780b" --> How does the energy depend on the amplitude?

   <details><summary>Answer</summary>

   It goes with $A^2$: twice the amplitude, four times the energy.

   </details>

6. <!-- card: id="1ceac5cb" --> How do you prove that a motion is SHM?

   <details><summary>Answer</summary>

   Find the force at a distance $x$ from the centre, use $F = ma$, and reach $a = -\omega^2x$.

   </details>

## Before moving on
<!-- bite: 1f4a4f79-8b66-4fe6-8ff7-45acf50a16fd -->

You are done when you can, with the lesson closed:

- [ ] Say what the minus sign in $a = -\omega^2x$ means.
- [ ] Sketch $x$, $v$ and $a$ against time, one under the other.
- [ ] Find a period, and a speed at a given place.

Our spring swings for ever. A real one slows down and stops, and if you push it at the right moments it swings wilder and wilder. **Next:** [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

## Related
<!-- bite: 2fcdf505-d286-4a46-8df1-95390f7e326e -->

- [[rigid-body-dynamics/17-the-elastic-string-and-the-simple-pendulum|The Elastic String and the Simple Pendulum]]: hanging from a stretchy string, and the pendulum
- [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]]: measuring $g$ with a pendulum

## About this lesson
<!-- bite: 91545b0b-36ef-43b6-90e1-c10d56980dab -->

**Level:** Foundation. **Covers:** the definition of SHM, amplitude, period and frequency, displacement, velocity and acceleration, the link with circular motion, a mass on a spring, and the energy of a vibrating system. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/applied_103.py`.
