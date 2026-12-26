---
id: 68b9ddf1-af38-47b5-b4f5-803b97f34507
---

# Damping, Resonance and Transients

**Every real swing dies away, unless something keeps pushing it at the right moments.**

## Before you start
<!-- bite: c204dc4d-ee42-495a-8259-06dd259fee85 -->

- You know SHM, $\omega$, and the mass on a spring: [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].
- You can use powers and $\ln$: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].

**What you will be able to do after this lesson:**

1. Say how fast a swing dies away.
2. Tell the three kinds of damping apart.
3. Find how wild a pushed swing gets.
4. Say what a transient is.

## What damping is
<!-- bite: eb0651ec-ce03-4420-a36b-6e99d82ad0fc -->

Push a child on a swing, then stop. Each swing is a little smaller than the last one. After a minute the child shouts "Push me again!" The air and the rope joints have taken the energy away as heat.

> **Damping is the loss of energy from a vibrating body, caused by friction or by the drag of a fluid. It makes the amplitude smaller and smaller.**

The **amplitude** is how far the body goes from the middle. So damping makes each swing shorter.

![A curve that swings up and down between two lines which close in on zero.](images/dam-decay.svg)

## The force that holds it back
<!-- bite: 9a7e725e-4c4b-4652-8736-5d9c904cfb9a -->

Drag grows with speed. So we write it as $bv$: a number times the speed.

$$\begin{aligned}
ma &= -kx - bv
\end{aligned}$$

- $-kx$ is the spring. It pulls back to the middle.
- $-bv$ is the drag. It always points against the motion.
- $b$ is the **damping constant**, in kg/s. Honey has a big $b$, and air a small one.

![A block on a spring, with a paddle in oil. The spring force and the drag are drawn as arrows.](images/dam-forces.svg)

## How the swing shrinks
<!-- bite: 138738ff-0dd8-4165-af8c-29d7c6eab2b1 -->

The amplitude falls by the **same share** in each second. If it loses half in the first minute, it loses half of what is left in the next one. Numbers that shrink like this follow $e^{-\gamma t}$:

$$x = A_0e^{-\gamma t}\cos\omega' t \qquad \gamma = \frac{b}{2m}$$

Easy, it's only two old friends multiplied. The $\cos\omega't$ is the swinging you know. The $A_0e^{-\gamma t}$ is the amplitude, and it gets smaller all the time.

- $A_0$ is the amplitude at the start.
- $\gamma$ ("gamma") is the **damping rate**, in 1/s. Twice the $\gamma$, twice as quick to die.
- $e$ is the number 2.718. Your calculator has a key for $e^x$.

![Two dying swings: a small γ takes long, and a big γ dies at once.](images/dam-gamma.svg)

## Worked example 1: a swing dies away
<!-- bite: f2792307-83a4-4e0d-8724-f7b6af59ff75 -->

**A swing starts with an amplitude of 8.0 cm, and $\gamma = 0.50$ per second. (a) What is its amplitude after 2.0 s? (b) When is it half as big as at the start?**

(a) $A_0 = 8.0$ cm, $\gamma = 0.50$ per second, $t = 2.0$ s, $A = ?$.

$$\begin{aligned}
A &= A_0e^{-\gamma t} &&\text{put the values in} \\
&= 8.0 \times e^{-0.50 \times 2.0} &&\text{multiply in the power} \\
&= 8.0 \times e^{-1} &&\text{work out the power} \\
&= 8.0 \times 0.3679 &&\text{multiply} \\
&= \mathbf{2.94 \text{ cm}}
\end{aligned}$$

(b) $A_0 = 8.0$ cm, $A = 4.0$ cm, $\gamma = 0.50$ per second, $t = ?$.

$$\begin{aligned}
A &= A_0e^{-\gamma t} &&\text{put A = 4.0 in} \\
4.0 &= 8.0\,e^{-0.50t} &&\text{divide both sides by 8.0} \\
0.5 &= e^{-0.50t} &&\text{take ln of both sides} \\
-0.693 &= -0.50t &&\text{divide both sides by −0.50} \\
t &= \mathbf{1.39 \text{ s}}
\end{aligned}$$

![The amplitude falls from 8.0 cm through 4.0 cm at 1.39 s to 2.94 cm at 2.0 s.](images/dam-ex1.svg)

## Worked example 2: the energy goes faster
<!-- bite: 9ad4f81f-0d67-42bb-b727-a150b3425d08 -->

**A child's swing loses 10% of its amplitude in each full swing. What share of the amplitude, and what share of the energy, is left after 5 swings?**

After each swing, 0.90 of the amplitude is left.

$n = 5$ swings, $\frac{A}{A_0} = ?$.

$$\begin{aligned}
\frac{A}{A_0} &= 0.90^n &&\text{put n = 5 in} \\
&= 0.90^5 &&\text{work out the power} \\
&= \mathbf{0.59}
\end{aligned}$$

The energy goes with the **square** of the amplitude.

$\frac{A}{A_0} = 0.59$, $\frac{E}{E_0} = ?$.

$$\begin{aligned}
\frac{E}{E_0} &= \left(\frac{A}{A_0}\right)^2 &&\text{put the share in} \\
&= 0.59^2 &&\text{square it} \\
&= \mathbf{0.35}
\end{aligned}$$

So 59% of the amplitude is left, but only 35% of the energy.

![Two rows of bars: the amplitude falls to 59%, and the energy to 35%.](images/dam-ex2.svg)

## Three kinds of damping
<!-- bite: 28ca485d-285d-45ca-b14e-74d990d0b431 -->

Without drag, the mass would swing at $\omega_0 = \sqrt{\dfrac km}$, its **natural frequency** (in rad/s). Compare $\gamma$ with it:

| Damping | When | What happens |
| :--- | :--- | :--- |
| **light** (underdamped) | $\gamma < \omega_0$ | it swings, and dies away |
| **critical** | $\gamma = \omega_0$ | it comes back as fast as it can, and doesn't swing |
| **heavy** (overdamped) | $\gamma > \omega_0$ | it creeps back slowly, like a spoon in honey |

> **Critical damping is the smallest damping that stops a body from swinging. It brings the body back to rest in the shortest time.**

With light damping it also swings a little slower: $\omega' = \sqrt{\omega_0^2 - \gamma^2}$.

![Three curves from the same start: one swings, one drops quickly to zero, and one creeps down.](images/dam-kinds.svg)

## Worked example 3: which kind is it?
<!-- bite: 7eb04da2-b832-4b25-94f1-91089020f3e9 -->

**A 2.0 kg mass is on a spring with $k = 50$ N/m, in oil with $b = 12$ kg/s. Does it swing? If so, find its period.**

$k = 50$ N/m, $m = 2.0$ kg, $\omega_0 = ?$.

$$\begin{aligned}
\omega_0 &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{50}{2.0}} &&\text{divide} \\
&= \sqrt{25} &&\text{take the square root} \\
&= 5.0 \text{ rad/s}
\end{aligned}$$

$b = 12$ kg/s, $m = 2.0$ kg, $\gamma = ?$.

$$\begin{aligned}
\gamma &= \frac{b}{2m} &&\text{put the values in} \\
&= \frac{12}{2 \times 2.0} &&\text{multiply below} \\
&= \frac{12}{4} &&\text{divide} \\
&= 3.0 \text{ 1/s}
\end{aligned}$$

$\gamma$ is smaller than $\omega_0$, so the damping is **light**, and it swings.

$\omega_0 = 5.0$ rad/s, $\gamma = 3.0$ per second, $\omega' = ?$.

$$\begin{aligned}
\omega' &= \sqrt{\omega_0^2 - \gamma^2} &&\text{put the values in} \\
&= \sqrt{5.0^{2} - 3.0^{2}} &&\text{square 5.0} \\
&= \sqrt{25 - 3.0^{2}} &&\text{square 3.0} \\
&= \sqrt{25 - 9} &&\text{subtract under the root} \\
&= \sqrt{16} &&\text{take the square root} \\
&= 4.0 \text{ rad/s}
\end{aligned}$$

$\omega' = 4.0$ rad/s, $T = ?$.

$$\begin{aligned}
T &= \frac{2\pi}{\omega'} &&\text{put ω′ in} \\
&= \frac{2\pi}{4.0} &&\text{multiply on top} \\
&= \frac{6.283}{4.0} &&\text{divide} \\
&= \mathbf{1.57 \text{ s}}
\end{aligned}$$

![The swing of the mass: a period of 1.57 s, and it is almost dead after one swing.](images/dam-ex3.svg)

## Worked example 4: a car on a bad road
<!-- bite: 0d45fd59-4bea-4910-b62b-5ea4f41ae9d5 -->

**One corner of a car carries 250 kg on a spring with $k = 16\,000$ N/m. What damping constant makes it critical?**

When a car hits a pothole, you want it back in place at once, with no bouncing. That is critical damping, and the **shock absorber** gives it.

$k = 16\,000$ N/m, $m = 250$ kg, $\omega_0 = ?$.

$$\begin{aligned}
\omega_0 &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{16\,000}{250}} &&\text{divide} \\
&= \sqrt{64} &&\text{take the square root} \\
&= 8.0 \text{ rad/s}
\end{aligned}$$

Critical means $\gamma = \omega_0$.

$m = 250$ kg, $\omega_0 = 8.0$ rad/s, $b = ?$.

$$\begin{aligned}
\frac{b}{2m} &= \omega_0 &&\text{multiply both sides by 2m} \\
b &= 2m\omega_0 &&\text{put the values in} \\
&= 2 \times 250 \times 8.0 &&\text{multiply 2 by 250} \\
&= 500 \times 8.0 &&\text{multiply} \\
&= \mathbf{4000 \text{ kg/s}}
\end{aligned}$$

Press down on the bonnet of an old danfo and let go. If it bounces three times, its shock absorbers are finished.

![A wheel, a spring and a shock absorber, and the height of the car after a pothole with a good and a bad one.](images/dam-ex4.svg)

## What resonance is
<!-- bite: 214e3bb9-7363-4003-82e1-6757d5976126 -->

Now push the swing. Push at random, and you sometimes help and sometimes fight it. But push once in every swing, at the right moment, and it goes higher and higher.

> **Forced vibration is the vibration of a body that is driven again and again by an outside force. It moves at the frequency of the force.**

> **Resonance is the very large vibration that happens when the driving frequency equals the natural frequency of the body.**

Every push adds a little energy. The swing grows until each push only replaces what the drag takes away.

![The amplitude against the driving frequency: a tall peak at the natural frequency, and lower for more damping.](images/dam-curve.svg)

## How big does it get?
<!-- bite: 423e81e4-1735-4407-90ed-812f0a3af4bd -->

For a driving force $F_0\cos\omega t$, the amplitude is

$$A = \frac{F_0/m}{\sqrt{(\omega_0^2 - \omega^2)^2 + \left(\frac{b\omega}{m}\right)^2}}$$

Calm down, you won't use all of that every day. Look at the first bracket: at resonance $\omega = \omega_0$, so it is zero. Then only the drag is left:

$$\begin{aligned}
A &= \frac{F_0/m}{b\omega_0/m} &&\text{m cancels} \\
A &= \mathbf{\frac{F_0}{b\omega_0}}
\end{aligned}$$

Less drag ($b$ small) means a bigger swing. With no drag at all it would grow until something breaks.

## Worked example 5: pushing at the right time
<!-- bite: 5a240ba7-dc71-439e-ab05-a3f3ec5cdc5c -->

**A 0.50 kg mass on a spring with $k = 200$ N/m has $b = 0.50$ kg/s. A force of 2.0 N drives it. Find its amplitude (a) at resonance, and (b) when the force drives it at 10 rad/s.**

First the natural frequency.

$k = 200$ N/m, $m = 0.50$ kg, $\omega_0 = ?$.

$$\begin{aligned}
\omega_0 &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{200}{0.50}} &&\text{divide} \\
&= \sqrt{400} &&\text{take the square root} \\
&= 20 \text{ rad/s}
\end{aligned}$$

(a) $F_0 = 2.0$ N, $b = 0.50$ kg/s, $\omega_0 = 20$ rad/s, $A = ?$.

$$\begin{aligned}
A &= \frac{F_0}{b\omega_0} &&\text{put the values in} \\
&= \frac{2.0}{0.50 \times 20} &&\text{multiply below} \\
&= \frac{2.0}{10} &&\text{divide} \\
&= \mathbf{0.20 \text{ m}}
\end{aligned}$$

(b) $F_0 = 2.0$ N, $m = 0.50$ kg, $\omega_0 = 20$ rad/s, $\omega = 10$ rad/s, $b = 0.50$ kg/s, $A = ?$.

$$\begin{aligned}
A &= \frac{F_0/m}{\sqrt{(\omega_0^2 - \omega^2)^2 + (b\omega/m)^2}} &&\text{put the values in} \\
&= \frac{\frac{2.0}{0.50}}{\sqrt{(20^{2} - 10^{2})^{2} + \left(\frac{0.50 \times 10}{0.50}\right)^{2}}} &&\text{divide 2.0 by 0.50} \\
&= \frac{4}{\sqrt{(20^{2} - 10^{2})^{2} + \left(\frac{0.50 \times 10}{0.50}\right)^{2}}} &&\text{square 20} \\
&= \frac{4}{\sqrt{(400 - 10^{2})^{2} + \left(\frac{0.50 \times 10}{0.50}\right)^{2}}} &&\text{square 10} \\
&= \frac{4}{\sqrt{(400 - 100)^{2} + \left(\frac{0.50 \times 10}{0.50}\right)^{2}}} &&\text{subtract under the root} \\
&= \frac{4}{\sqrt{300^{2} + \left(\frac{0.50 \times 10}{0.50}\right)^{2}}} &&\text{square 300} \\
&= \frac{4}{\sqrt{90\,000 + \left(\frac{0.50 \times 10}{0.50}\right)^{2}}} &&\text{multiply 0.50 by 10} \\
&= \frac{4}{\sqrt{90\,000 + \left(\frac{5}{0.50}\right)^{2}}} &&\text{divide 5 by 0.50} \\
&= \frac{4}{\sqrt{90\,000 + 10^{2}}} &&\text{square 10} \\
&= \frac{4}{\sqrt{90\,000 + 100}} &&\text{add under the root} \\
&= \frac{4}{\sqrt{90\,100}} &&\text{take the square root} \\
&= \frac{4}{300.2} &&\text{divide} \\
&= \mathbf{0.013 \text{ m}}
\end{aligned}$$

The same force, but 15 times the swing at resonance!

![The curve for this mass: 0.013 m at 10 rad/s, and 0.20 m at 20 rad/s.](images/dam-ex5.svg)

## Resonance: friend and enemy
<!-- bite: 7bb930dd-4279-4916-86d1-6c4506bf3957 -->

- **Friend:** a radio picks one station by resonance. A talking drum and a guitar use it to be loud. A microwave oven and an MRI scanner need it.
- **Enemy:** soldiers break step on a bridge, so that their boots don't push it at its natural frequency. In 1940 the wind did that to a bridge at Tacoma, in America, and it tore itself apart.
- Engineers stay away from it: they change the mass or the stiffness, or they add damping.

![Soldiers in step on a bridge that swings, and a radio dial on one station.](images/dam-uses.svg)

## What a transient is
<!-- bite: d2d3516b-3c13-4785-8f5e-27c38e7f54b9 -->

Switch on a fan. For a second or two it shakes and hums strangely, and then it runs smoothly. That first part is the transient.

> **A transient is the short-lived motion just after a change. It dies away, and leaves the steady state.**

When you start to drive a mass, two motions add up:

- its **own** swing at $\omega'$, which dies as $e^{-\gamma t}$: the **transient**
- the swing at the driver's $\omega$, which stays: the **steady state**

> **The time constant, $\tau = \frac1\gamma$, is the time in which a transient falls to 37% of its size.**

The 37% is $e^{-1}$. After about $5\tau$ less than 1% is left, so we call it finished.

![A driven mass: wild for the first few swings, and then a steady wave.](images/dam-transient.svg)

## Worked example 6: how long must we wait?
<!-- bite: 18b66f8a-55bb-4041-888a-3c78e4dbf2af -->

**The mass of 0.50 kg with $b = 0.50$ kg/s is switched on. How long does the transient last?**

$b = 0.50$ kg/s, $m = 0.50$ kg, $\gamma = ?$.

$$\begin{aligned}
\gamma &= \frac{b}{2m} &&\text{put the values in} \\
&= \frac{0.50}{2 \times 0.50} &&\text{multiply below} \\
&= \frac{0.50}{1} &&\text{divide} \\
&= 0.50 \text{ 1/s}
\end{aligned}$$

$\gamma = 0.50$ per second, $\tau = ?$.

$$\begin{aligned}
\tau &= \frac1\gamma &&\text{put γ in} \\
&= \frac{1}{0.50} &&\text{divide} \\
&= \mathbf{2.0 \text{ s}}
\end{aligned}$$

So we wait $5\tau = \mathbf{10}$ **s**. Then only the steady swing is left.

![The transient alone: 100% at the start, 37% after 2.0 s, and under 1% after 10 s.](images/dam-ex6.svg)

## Common pitfalls
<!-- bite: 466697b1-79a4-4439-9e52-ba96e1b3919b -->

- **"Damping changes the period a lot."** Light damping hardly changes it. It changes the **amplitude**.
- **"Heavy damping is the quickest way back."** No, critical damping is. Heavy damping creeps.
- **Taking the same number of centimetres off each swing.** Take the same **share** off.
- **"At resonance the force is bigger."** The force is the same. Its pushes only come at the right time.
- **Using Hz for $\omega_0$.** $\omega_0$ is in rad/s. Divide by $2\pi$ to get Hz.

## Check your understanding
<!-- bite: 527e5f96-05a7-46ec-9cec-15480082a05b -->

1. <!-- q: mcq id="40a0fc92" -->
   A door closer brings a door back quickly, and the door doesn't swing past. Its damping is

   - [ ] light
   - [x] critical
   - [ ] heavy
   - [ ] zero

   <details><summary>Answer</summary>

   Critical damping is the quickest way back without swinging.

   </details>

2. <!-- q: mcq id="fa6a2672" -->
   A singer breaks a glass by singing one note. This is an example of

   - [ ] damping
   - [ ] a transient
   - [x] resonance
   - [ ] critical damping

   <details><summary>Answer</summary>

   The note has the same frequency as the natural frequency of the glass, so the vibration grows until the glass breaks.

   </details>

3. <!-- q: mcq id="4dd900b5" -->
   What does more damping do to a resonance curve?

   - [ ] It makes the peak taller and thinner
   - [x] It makes the peak lower and wider
   - [ ] It moves the peak to zero
   - [ ] It changes nothing

   <details><summary>Answer</summary>

   More drag takes more energy away in each swing, so the greatest amplitude is smaller.

   </details>

4. <!-- q: open id="10adcc82" -->
   Why do soldiers not march in step over a bridge?

   <details><summary>Answer</summary>

   Their steps would push the bridge again and again at one frequency. If that equals the natural frequency of the bridge, there is resonance: the swing grows and the bridge can break.

   </details>

5. <!-- q: open id="90d3806b" -->
   What is the difference between the transient and the steady state?

   <details><summary>Answer</summary>

   The transient is the body's own swing just after the start, and it dies away. The steady state is what stays: a swing of constant amplitude at the frequency of the driving force.

   </details>

## Check your understanding: worked problems
<!-- bite: 02a6b6b1-617c-433f-86dd-428d664960f0 -->

1. <!-- q: exact id="24fa73da" answer="2.21" sigfigs="3" -->
   A swing has an amplitude of 6.0 cm and $\gamma = 0.25$ per second. Find its amplitude after 4.0 s, in cm.

   <details><summary>Answer</summary>

   $A_0 = 6.0$ cm, $\gamma = 0.25$ per second, $t = 4.0$ s, $A = ?$.

   $$\begin{aligned}
   A &= A_0e^{-\gamma t} &&\text{put the values in} \\
   &= 6.0 e^{-0.25 \times 4.0} &&\text{multiply 0.25 by 4.0} \\
   &= 6.0 e^{-1} &&\text{work out the power} \\
   &= 6.0 \times 0.3679 &&\text{multiply} \\
   &= \mathbf{2.21 \text{ cm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="26a7ae01" answer="0.81" -->
   The amplitude of a swing is now 0.90 of what it was. What share of its energy is left?

   <details><summary>Answer</summary>

   $\frac{A}{A_0} = 0.90$, $\frac{E}{E_0} = ?$.

   $$\begin{aligned}
   \frac{E}{E_0} &= \left(\frac{A}{A_0}\right)^2 &&\text{put the share in} \\
   &= 0.90^2 &&\text{square it} \\
   &= \mathbf{0.81}
   \end{aligned}$$

   </details>

3. <!-- q: open id="f9d37545" -->
   A 1.0 kg mass is on a spring with $k = 100$ N/m, and $b = 12$ kg/s. Which kind of damping is it? Find $\omega'$.

   <details><summary>Answer</summary>

   $k = 100$ N/m, $m = 1.0$ kg, $b = 12$ kg/s, $\omega_0 = ?$, $\gamma = ?$.

   $$\begin{aligned}
   \omega_0 &= \sqrt{\frac km} &&\text{put the values in} \\
   &= \sqrt{\frac{100}{1.0}} &&\text{divide} \\
   &= \sqrt{100} &&\text{take the square root} \\
   &= 10 \text{ rad/s}
   \end{aligned}$$

   $$\begin{aligned}
   \gamma &= \frac{b}{2m} &&\text{put the values in} \\
   &= \frac{12}{2 \times 1.0} &&\text{multiply below} \\
   &= \frac{12}{2} &&\text{divide} \\
   &= 6.0 \text{ per second}
   \end{aligned}$$

   $\gamma < \omega_0$, so it is **light** damping.

   $\omega_0 = 10$ rad/s, $\gamma = 6.0$ per second, $\omega' = ?$.

   $$\begin{aligned}
   \omega' &= \sqrt{\omega_0^2 - \gamma^2} &&\text{put the values in} \\
   &= \sqrt{10^{2} - 6.0^{2}} &&\text{square 10} \\
   &= \sqrt{100 - 6.0^{2}} &&\text{square 6.0} \\
   &= \sqrt{100 - 36} &&\text{subtract under the root} \\
   &= \sqrt{64} &&\text{take the square root} \\
   &= \mathbf{8.0 \text{ rad/s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="15270e6b" answer="120" -->
   A 3.0 kg mass has $\omega_0 = 20$ rad/s. Which damping constant, in kg/s, makes it critical?

   <details><summary>Answer</summary>

   $m = 3.0$ kg, $\omega_0 = 20$ rad/s, $b = ?$.

   $$\begin{aligned}
b &= 2m\omega_0 &&\text{put the values in} \\
&= 2 \times 3.0 \times 20 &&\text{multiply 2 by 3.0} \\
&= 6 \times 20 &&\text{multiply} \\
&= \mathbf{120 \text{ kg/s}}
\end{aligned}$$

   </details>

5. <!-- q: exact id="cc3ee3a2" answer="0.05" -->
   A force of 0.60 N drives a mass at resonance. $b = 0.40$ kg/s and $\omega_0 = 30$ rad/s. Find the amplitude in metres.

   <details><summary>Answer</summary>

   $F_0 = 0.60$ N, $b = 0.40$ kg/s, $\omega_0 = 30$ rad/s, $A = ?$.

   $$\begin{aligned}
A &= \frac{F_0}{b\omega_0} &&\text{put the values in} \\
&= \frac{0.60}{0.40 \times 30} &&\text{multiply below} \\
&= \frac{0.60}{12} &&\text{divide} \\
&= \mathbf{0.050 \text{ m}}
\end{aligned}$$

   </details>

## Flashcards
<!-- bite: 401dd3be-f339-4d91-b15d-f624d7516bfe -->

1. <!-- card: id="289b6dde" --> What is damping?

   <details><summary>Answer</summary>

   The loss of energy from a vibrating body by friction or drag. It makes the amplitude smaller.

   </details>

2. <!-- card: id="c88de198" --> How does the amplitude fall with light damping?

   <details><summary>Answer</summary>

   $A = A_0e^{-\gamma t}$, with $\gamma = \frac{b}{2m}$.

   </details>

3. <!-- card: id="9bf96286" --> What is critical damping?

   <details><summary>Answer</summary>

   The smallest damping that stops a body from swinging. It gives the quickest return to rest.

   </details>

4. <!-- card: id="978a6667" --> What is resonance?

   <details><summary>Answer</summary>

   The very large vibration when the driving frequency equals the natural frequency.

   </details>

5. <!-- card: id="7fdab27e" --> What is the amplitude at resonance?

   <details><summary>Answer</summary>

   $A = \frac{F_0}{b\omega_0}$.

   </details>

6. <!-- card: id="adffcab3" --> What is a transient?

   <details><summary>Answer</summary>

   The short-lived motion just after a change. It dies away and leaves the steady state.

   </details>

7. <!-- card: id="f3c69ec4" --> What is the time constant?

   <details><summary>Answer</summary>

   $\tau = \frac1\gamma$, the time to fall to 37%.

   </details>

## Before moving on
<!-- bite: d13ff705-bc41-45b9-a0b0-bd713709af32 -->

You are done when you can, with the lesson closed:

- [ ] Sketch the three kinds of damping from the same start.
- [ ] Compare $\gamma$ with $\omega_0$ and say if a body swings.
- [ ] Explain why a small push can break a bridge.

So far one body swings alone. Now tie two swings together with a spring, and pull only one of them. Something strange happens: it stops, and the other one swings. **Next:** [[physics/15-coupled-oscillators-and-normal-modes|Coupled Oscillators and Normal Modes]].

## Related
<!-- bite: 3beb0dc1-faee-481b-9463-fe5940ed6a7e -->

- [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2: Mechanics and Resonance]]: measure a resonance curve
- [[mathematics/06-calculus/05-ode/06-constant-coefficients-1|Constant Coefficients 1]]: where $e^{-\gamma t}\cos\omega't$ comes from

## About this lesson
<!-- bite: a0577b49-8a72-45f7-8849-a86ee08c2012 -->

**Level:** Foundation. **Covers:** damping, the damping constant and rate, light, critical and heavy damping, forced vibration, resonance, transients, the steady state and the time constant. Every answer is checked, and every picture drawn, by `scripts/diagrams/waves_104.py`.
