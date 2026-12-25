---
id: f548f1ec-a6d8-4ae8-a484-dc98e6a37875
---

# Energy and Momentum Methods 1: Work and Energy

**The energy method compares the start of a motion with its end, and skips everything in between.**

## Before you start
<!-- bite: 178b8454-2874-46ed-a4b0-a0a3ceb8b510 -->

- You can draw the forces on a body and use $F = ma$: [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].
- For a force that changes, you can find the area under a graph.

**What you will be able to do after this lesson:**

1. Find the work done by a force, with its sign.
2. Find speeds and distances with the work-energy principle, without finding the acceleration.
3. Use conservation of energy, and know when you may not.
4. Work with power and efficiency.

## What work is
<!-- bite: 5db9a25b-ba5c-4216-b763-6babd3e20104 -->

Last time, to get the speed at the bottom of a slope, we found the acceleration first and then used $v^2 = u^2 + 2as$. The acceleration was only a middleman. Can we go straight from the forces to the speed? Yes, if we first agree on what "work" means.

> **The work done by a constant force is the force times the distance moved in the direction of the force: $W = Fs\cos\theta$.**

$\theta$ is the angle between the force and the movement. Work is measured in **joules** (J): 1 J is a push of 1 N through 1 m. Lift an orange one metre, and that is about 1 or 2 J.

In everyday talk, holding a full bucket for an hour is hard work. In physics it is **zero** work, because the bucket didn't move.

## Work can be negative
<!-- bite: ba6f2960-a44c-400f-87ea-24acd0c814e7 -->

The $\cos\theta$ takes care of the direction:

- The force helps the movement ($\theta = 0°$): $W = Fs$, positive.
- The force is at right angles to it ($\theta = 90°$): $W = 0$. So $N$ never does work on a sliding box.
- The force is against the movement ($\theta = 180°$): $W = -Fs$, negative. Friction does this.

![Three boxes moving right: a force to the right does positive work, a force straight up does none, and a force to the left does negative work.](../images/enr-sign.svg)

Positive work puts energy into the body, and negative work takes energy out.

## Worked example 1: pulling a sledge
<!-- bite: 86a4a4fa-4f64-48e2-b804-37953ba09cad -->

**A sledge is pulled 10 m along flat ground by a rope with a tension of 50 N at 60° to the ground. The friction is 15 N. Find the total work done on it.**

![A sledge pulled by 50 N at 60 degrees, with friction of 15 N, over 10 m.](../images/enr-ex1.svg)

$$\begin{aligned}
W_{\text{rope}} &= Fs\cos\theta &&\text{put the values in} \\
&= 50 \times 10 \times \cos 60° &&\cos 60° = 0.5 \\
&= 250 \text{ J}
\end{aligned}$$

$$\begin{aligned}
W_{\text{friction}} &= -Fs &&\text{put the values in} \\
&= -15 \times 10 &&\text{multiply} \\
&= -150 \text{ J}
\end{aligned}$$

The weight and $N$ are at right angles to the movement, so they do nothing. The total is $250 - 150 = \mathbf{100 \text{ J}}$.

## When the force changes
<!-- bite: d6051cfb-fd04-4be4-9955-7fbba067a042 -->

If the force changes along the way, cut the distance into tiny pieces and add: $W = \displaystyle\int F\,ds$. On a graph of force against distance, **the work is the area**.

The best-known case is a spring. The more you stretch it, the harder it pulls: $F = kx$, where $x$ is the stretch and $k$ is the **stiffness** in N/m. The graph is a straight line from 0, so the area is a triangle:

$$\begin{aligned}
W &= \tfrac12 \times \text{base} \times \text{height} &&\text{the base is } x \text{, and the height is } kx \\
&= \tfrac12kx^2
\end{aligned}$$

## Seeing the work in a spring
<!-- bite: 7a442859-3ae1-481b-8abf-650bb2f1fa4c -->

![Force against stretch. The area under the line is a triangle with base x and height kx.](../images/enr-spring.svg)

That much energy is stored in the spring. Let go, and you get it back.

## From work to speed
<!-- bite: abdecd9d-9474-4d62-aad6-f8682762d46f -->

Take $v^2 = u^2 + 2as$, and multiply every part by $\frac12m$. Since $ma = F$, we get $\frac12mv^2 = \frac12mu^2 + Fs$. The left side has only speeds, and $Fs$ is the work.

> **The kinetic energy of a body is $\frac12mv^2$. The work-energy principle: the total work done on a body equals the change in its kinetic energy, $W = \frac12mv^2 - \frac12mu^2$.**

**Kinetic** energy is the energy of moving. The speed is squared, so a car at 100 km/h has four times the energy of the same car at 50 km/h.

It is true for a force that changes, too, and on a curved path.

## Worked example 2: how far to stop?
<!-- bite: 325f390d-5f7a-469e-a988-750bfe6f3a23 -->

**A 1000 kg car is moving at 20 m/s. The brakes give a force of 5000 N. How far does it go before it stops?**

$m = 1000$, $u = 20$, $v = 0$, $F = 5000$, $s = \;?$

![A car at 20 m/s with a 5000 N braking force, and the same car stopped a distance s later.](../images/enr-ex2.svg)

$$\begin{aligned}
W &= \tfrac12mv^2 - \tfrac12mu^2 &&\text{the brakes do } -Fs \text{. Put the values in} \\
-5000s &= 0 - \tfrac12(1000)(400) &&\text{multiply} \\
-5000s &= -200\,000 &&\text{divide both sides by } -5000 \\
s &= \mathbf{40 \text{ m}}
\end{aligned}$$

We never needed the acceleration or the time.

## Worked example 3: fired by a spring
<!-- bite: 54aa9822-de31-4f00-87e9-e48d766585f4 -->

**A spring of stiffness 800 N/m is squeezed by 0.1 m, with a 0.5 kg block against it on a smooth floor. It is let go. How fast does the block leave?**

The spring does $\frac12kx^2$ of work on the block.

$$\begin{aligned}
\tfrac12kx^2 &= \tfrac12mv^2 - \tfrac12mu^2 &&\text{put the values in} \\
\tfrac12(800)(0.01) &= \tfrac12(0.5)v^2 - 0 &&\text{multiply} \\
4 &= 0.25v^2 &&\text{divide both sides by 0.25} \\
16 &= v^2 &&\text{take the positive square root} \\
v &= \mathbf{4 \text{ m/s}}
\end{aligned}$$

![The squeezed spring holds 4 J. The block leaves with 4 J of kinetic energy.](../images/enr-ex3.svg)

With $F = ma$ this would be hard, because the force changes all the way.

## Energy stored by height
<!-- bite: ad27074e-3f63-4bb6-bc09-232fd7f93b7a -->

Lift a stone and gravity takes energy out of your push. Drop it and gravity gives everything back. So it was stored.

> **The gravitational potential energy of a body at height $h$ is $mgh$. A spring stretched or squeezed by $x$ stores $\frac12kx^2$.**

"Potential" means "waiting to be used". You choose where $h = 0$ is, and then keep to it.

## Conservation of energy
<!-- bite: 7678d886-8c6d-4d36-8dee-72de7f0fc63a -->

> **Conservation of energy: if only gravity and springs do work, kinetic energy + potential energy stays the same.**

$$\begin{aligned}
\tfrac12mv_1^2 + mgh_1 &= \tfrac12mv_2^2 + mgh_2
\end{aligned}$$

![A ball rolling down a bowl. At the top it is all potential energy, at the bottom all kinetic, and the total bar never changes.](../images/enr-swap.svg)

With friction, some energy turns into heat: (energy at the start) − (energy at the end) = work done against friction.

## Worked example 4: the shape doesn't matter
<!-- bite: e89c525d-a281-4574-a9b6-3679a9c1141b -->

**A child slides from rest down a smooth, twisting slide, and drops 5 m in height. How fast is the child going at the bottom?**

$$\begin{aligned}
mgh_1 &= \tfrac12mv_2^2 &&\text{divide both sides by } m \\
gh_1 &= \tfrac12v_2^2 &&\text{multiply both sides by 2} \\
v_2^2 &= 2gh_1 &&\text{put the values in} \\
&= 2 \times 10 \times 5 &&\text{multiply, and take the root} \\
v_2 &= \mathbf{10 \text{ m/s}}
\end{aligned}$$

![A twisting slide with a drop of 5 m. Only the height counts.](../images/enr-ex4.svg)

The twists, the length and the mass don't matter. A straight fall of 5 m gives the same speed.

## Worked example 5: on a swing
<!-- bite: a75d4d60-60d0-435c-b3c9-64036b658782 -->

**A swing has ropes 2.5 m long. A child is let go from rest when the ropes make an angle $\theta$ with the vertical, with $\cos\theta = 0.6$. How fast is the child at the lowest point?**

First the height. The seat hangs $2.5\cos\theta = 1.5$ m below the bar at the start, and 2.5 m below it at the lowest point. So $h = 2.5 - 1.5 = 1$ m.

![The seat starts 1.5 m below the bar and ends 2.5 m below it. The drop is 1 m.](../images/enr-ex5.svg)

$$\begin{aligned}
mgh &= \tfrac12mv^2 &&\text{divide by } m \text{, and multiply by 2} \\
v^2 &= 2gh &&\text{put the values in} \\
&= 2 \times 10 \times 1 &&\text{multiply, and take the root} \\
v &= \mathbf{4.47 \text{ m/s}}
\end{aligned}$$

The tension is always at right angles to the path, so it does no work.

## Worked example 6: where did the energy go?
<!-- bite: 83cf952c-42c5-4a97-9684-b90ff123aa0d -->

**A 30 kg child slides from rest down a rough slide, dropping 5 m, and reaches the bottom at 8 m/s. The slide is 12 m long. Find the energy lost, and the average friction.**

$$\begin{aligned}
\text{Lost} &= mgh - \tfrac12mv^2 &&\text{put the values in} \\
&= 30(10)(5) - \tfrac12(30)(64) &&\text{multiply} \\
&= 1500 - 960 &&\text{subtract} \\
&= \mathbf{540 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
\text{Lost} &= F_r \times s &&\text{put the values in} \\
540 &= 12F_r &&\text{divide both sides by 12} \\
F_r &= \mathbf{45 \text{ N}}
\end{aligned}$$

![Bars: 1500 J at the top becomes 960 J of kinetic energy and 540 J of heat.](../images/enr-ex6.svg)

The 540 J is not destroyed. It warms the slide and the child's clothes.

## What power is
<!-- bite: cb706c65-0506-4de8-bb38-efe887aea15f -->

Two people carry the same bags up the same stairs. One takes 1 minute and the other takes 5. They do the same work, but not at the same rate.

> **Power is the rate of doing work: $P = \dfrac{W}{t}$. For a force moving at speed $v$, $P = Fv$.**

It is measured in **watts** (W): 1 W is 1 J every second. The second form comes from $\dfrac{Fs}{t}$, because $\dfrac st$ is the speed.

> **Efficiency is the useful power out divided by the power in.**

A machine that is 80% efficient gives you 80 J of useful work for every 100 J you feed it.

## Worked example 7: a borehole pump
<!-- bite: 8f5c4e7f-b086-4158-83f3-ff737acf8ba6 -->

**A pump lifts 600 kg of water through 10 m every minute. Its efficiency is 80%. What power must it be given?**

$$\begin{aligned}
P_{\text{out}} &= \frac Wt &&\text{the work is } mgh \text{. Put the values in} \\
&= \frac{600 \times 10 \times 10}{60} &&\text{work it out} \\
&= 1000 \text{ W}
\end{aligned}$$

$$\begin{aligned}
\text{efficiency} &= \frac{P_{\text{out}}}{P_{\text{in}}} &&\text{put the values in} \\
0.8 &= \frac{1000}{P_{\text{in}}} &&\text{multiply both sides by } P_{\text{in}} \text{, then divide by 0.8} \\
P_{\text{in}} &= \mathbf{1250 \text{ W}}
\end{aligned}$$

![1250 W goes into the pump. 1000 W lifts the water, and 250 W is lost.](../images/enr-ex7.svg)

## Worked example 8: flat out
<!-- bite: 56c618cf-b05a-4221-8192-cdd072bdaf14 -->

**A 1000 kg car has an engine power of 40 kW, and the resistance is 1000 N all the time. Find (i) its greatest speed on a flat road, (ii) its acceleration when it is moving at 20 m/s.**

**(i)** At the greatest speed there is no acceleration, so the driving force equals the resistance, 1000 N.

$$\begin{aligned}
P &= Fv &&\text{put the values in} \\
40\,000 &= 1000v &&\text{divide both sides by 1000} \\
v &= \mathbf{40 \text{ m/s}}
\end{aligned}$$

**(ii)** At 20 m/s the driving force is $F = \dfrac Pv = \dfrac{40\,000}{20} = 2000$ N.

$$\begin{aligned}
F - \text{resistance} &= ma &&\text{put the values in} \\
2000 - 1000 &= 1000a &&\text{subtract, and divide by 1000} \\
a &= \mathbf{1 \text{ m/s}^2}
\end{aligned}$$

![The driving force falls as the speed grows. It meets the 1000 N resistance at 40 m/s.](../images/enr-ex8.svg)

At the same power, going faster leaves you with less force. That's why a car climbs a hill in a low gear.

## Work and energy on one page
<!-- bite: 36148ea6-e5d8-4db8-889f-f5984b74b254 -->

1. **Work:** $W = Fs\cos\theta$. Against the movement, it is negative. At right angles, it is 0.
2. **Changing force:** the area under the force-distance graph. Spring: $\frac12kx^2$.
3. **Always true:** total work $= \frac12mv^2 - \frac12mu^2$.
4. **Only gravity and springs work:** $\frac12mv^2 + mgh + \frac12kx^2$ stays the same.
5. **With friction:** energy at the start = energy at the end + $F_rs$.
6. **Power:** $P = \dfrac Wt = Fv$. Greatest speed: driving force = resistance.

**Use it** when a question has speeds, heights and distances, and says nothing about time. **Traps:** $h$ is a height, not the length of the slope. Squaring $v$ comes before multiplying by $\frac12m$.

## Check your understanding
<!-- bite: 68c10657-0e58-486a-bb60-850b96180d36 -->

1. <!-- q: mcq id="4cd0eb8c" -->
   A waiter carries a tray at a steady height across a room. How much work does the upward push of the hand do on the tray?

   - [ ] $mg$ times the length of the room
   - [x] None
   - [ ] $mgh$, with $h$ the height of the tray
   - [ ] A negative amount

   <details><summary>Answer</summary>

   None. The push is upwards and the movement is sideways. They are at right angles, and $\cos 90° = 0$.

   </details>

2. <!-- q: gap id="4d83983b" answers="kinetic;four|4" -->
   If the speed of a car doubles, its ___ energy becomes ___ times bigger.

   <details><summary>Answer</summary>

   Its **kinetic** energy becomes **four** times bigger, because the speed is squared.

   </details>

3. <!-- q: mcq id="e8ff8e50" -->
   When may you say that kinetic energy + potential energy stays the same?

   - [ ] Always
   - [ ] Only on flat ground
   - [x] When only gravity and springs do work
   - [ ] Whenever the speed is constant

   <details><summary>Answer</summary>

   Friction, brakes and engines take energy out or put it in. A normal reaction or the tension of a swing is allowed, because it does no work.

   </details>

4. <!-- q: open id="56264999" -->
   A steep slide and a gentle slide start at the same height and are both smooth. A child says that the steep one makes you faster at the bottom. Is that right?

   <details><summary>Answer</summary>

   No. The speed at the bottom depends only on the drop in height, $v = \sqrt{2gh}$, so it is the same. The steep one gets you there **sooner**, which is why it feels faster.

   </details>

## Check your understanding: worked problems
<!-- bite: dc51ed57-160c-4025-aef0-476e2ab7e78f -->

1. <!-- q: exact id="204939b7" answer="10" accept="10 m/s" -->
   A 4 kg box is at rest on a smooth floor. A force of 25 N pushes it for 8 m. How fast is it then, in m/s?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   Fs &= \tfrac12mv^2 - \tfrac12mu^2 &&\text{put the values in} \\
   25 \times 8 &= \tfrac12(4)v^2 - 0 &&\text{multiply} \\
   200 &= 2v^2 &&\text{divide both sides by 2, and take the root} \\
   v &= \mathbf{10 \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="1e9ac70d" answer="0.45" accept="0.45 m|45 cm" -->
   A ball rolls at 3 m/s towards a smooth hill. Take $g = 10$ m/s². How high up, in metres, does it go?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \tfrac12mv^2 &= mgh &&\text{divide both sides by } m \\
   \tfrac12v^2 &= gh &&\text{put the values in} \\
   4.5 &= 10h &&\text{divide both sides by 10} \\
   h &= \mathbf{0.45 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="909e1d7d" answer="300" accept="300 W" -->
   A 60 kg student runs up stairs that are 4 m high in 8 s. Take $g = 10$ m/s². Find the useful power in watts.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   P &= \frac{mgh}{t} &&\text{put the values in} \\
   &= \frac{60 \times 10 \times 4}{8} &&\text{work it out} \\
   &= \mathbf{300 \text{ W}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="0228c1be" -->
   A 2 kg block slides from rest down a rough slope 5 m long that drops 3 m. The friction is 7.2 N. Take $g = 10$ m/s². Find the speed at the bottom.

   <details><summary>Answer</summary>

   The start has $mgh = 2 \times 10 \times 3 = 60$ J. Friction takes $7.2 \times 5 = 36$ J.

   $$\begin{aligned}
   mgh - F_rs &= \tfrac12mv^2 &&\text{put the values in} \\
   60 - 36 &= \tfrac12(2)v^2 &&\text{subtract} \\
   24 &= v^2 &&\text{take the positive square root} \\
   v &= \mathbf{4.90 \text{ m/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 1cf98411-eb77-4755-8d31-4999f3002c4e -->

1. <!-- card: id="377ed9f3" --> State the formula for the work done by a constant force.

   <details><summary>Answer</summary>

   $W = Fs\cos\theta$, with $\theta$ the angle between the force and the movement.

   </details>

2. <!-- card: id="0b20a45f" --> State the work-energy principle.

   <details><summary>Answer</summary>

   The total work done on a body equals the change in its kinetic energy, $\frac12mv^2 - \frac12mu^2$.

   </details>

3. <!-- card: id="0c545fda" --> How much energy does a spring store?

   <details><summary>Answer</summary>

   $\frac12kx^2$, where $x$ is the stretch or the squeeze.

   </details>

4. <!-- card: id="12be9297" --> When is mechanical energy conserved?

   <details><summary>Answer</summary>

   When only gravity and springs do work.

   </details>

5. <!-- card: id="05b5f52a" --> Give two formulas for power.

   <details><summary>Answer</summary>

   $P = \dfrac Wt$ and $P = Fv$.

   </details>

6. <!-- card: id="8ead1698" --> How do you find a car's greatest speed from its power?

   <details><summary>Answer</summary>

   Set the driving force equal to the resistance: $v = \dfrac{P}{\text{resistance}}$.

   </details>

## Before moving on
<!-- bite: ef08df75-cff4-437d-8e7d-67ca0878b8a2 -->

You are done when you can, with the lesson closed:

- [ ] Get the work-energy principle from $v^2 = u^2 + 2as$.
- [ ] Find the drop of a swing from its length and its angle.
- [ ] Say why the normal reaction never does work on a sliding box.

Energy is the shortcut when a question gives a **distance**. What if it gives a **time**, or two bodies push each other and we don't know the force at all? **Next:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]].

## Related
<!-- bite: a20b4f7d-fb56-4619-acf5-84751b5d88c4 -->

- [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]]: the long way round, through the acceleration
- [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]]: energy when there are many particles

## About this lesson
<!-- bite: 0cf81417-acac-4402-8676-b267486ee9fb -->

**Level:** Foundation. Part 1 of 2 on energy and momentum methods. **Covers:** work, springs, the work-energy principle, potential energy, conservation of energy, losses to friction, power and efficiency. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/mechanics_124.py`.
