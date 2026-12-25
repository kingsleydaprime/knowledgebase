---
id: ecd23ec5-e25f-42a1-9b3b-633d427a877f
---

# Energy and Momentum Methods 2: Impulse and Momentum

**Momentum is the "how hard is it to stop?" of a moving thing, and only an outside push can change the total.**

## Before you start
<!-- bite: ae55e3ea-4880-4fc1-a9a0-d132ed96405e -->

- You can use $F = ma$ and draw a free-body diagram: [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].
- You can find a kinetic energy: [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

**What you will be able to do after this lesson:**

1. Find the force of a kick or a crash from the change in momentum.
2. Use the area under a force-time graph.
3. Use conservation of momentum when two bodies push each other.
4. Choose between $F = ma$, energy and momentum.

## What momentum is
<!-- bite: 624bc1e4-389e-4122-b29b-e7a8242607a3 -->

Would you rather stop a football or a lorry, both rolling at 2 m/s? And a bullet or a tossed pebble of the same mass? Both the mass and the speed count.

> **The linear momentum of a body is its mass times its velocity, $\mathbf p = m\mathbf v$.**

It is a **vector**, so it has a direction. In a straight line, the direction is just the sign: $+$ one way, $-$ the other way. It is measured in kg m/s, which is the same as N s ("newton seconds").

## A car and a ball at the same speed
<!-- bite: 8f933c8a-edcc-47d5-81de-414617e04009 -->

![A 1000 kg car at 2 m/s has a momentum of 2000. A 0.4 kg ball at 2 m/s has 0.8.](../images/enr-mom.svg)

## What an impulse is
<!-- bite: 95a4e1f9-ab04-4390-84fc-04d6cfb0fa7f -->

Start with $F = ma$. If the velocity goes from $u$ to $v$ in a time $t$, then $a = \dfrac{v - u}{t}$. Put it in and multiply both sides by $t$: $Ft = mv - mu$.

> **The impulse of a force is the force times the time it acts, $J = Ft$. The impulse-momentum principle: the impulse equals the change in momentum, $Ft = mv - mu$.**

So a small force for a long time can do the same job as a big force for a short time. This is why you bend your knees when you land. The change in momentum is the same, but you stretch the time, and the force on your bones drops.

![Two force-time graphs with the same area. Stiff legs: a tall, thin one. Bent knees: a low, wide one.](../images/enr-landing.svg)

## The area under the graph
<!-- bite: b438baac-5981-434c-bdcb-8631609e4973 -->

If the force changes, $J = \displaystyle\int F\,dt$, which is the **area under the force-time graph**.

## Worked example 1: a free kick
<!-- bite: e8d8347f-0820-42dd-8bf3-55095c5ad183 -->

**A 0.4 kg ball at rest is kicked and leaves at 20 m/s. The boot touches it for 0.01 s. Find the impulse and the average force.**

$$\begin{aligned}
J &= mv - mu &&\text{put the values in} \\
&= 0.4(20) - 0 &&\text{multiply} \\
&= \mathbf{8 \text{ N s}}
\end{aligned}$$

$$\begin{aligned}
J &= Ft &&\text{put the values in} \\
8 &= 0.01F &&\text{divide both sides by 0.01} \\
F &= \mathbf{800 \text{ N}}
\end{aligned}$$

![Before: the ball at rest. After: 20 m/s. The impulse is 8 N s.](../images/enr-ex9.svg)

That is like the weight of an 80 kg person, but only for a hundredth of a second.

## Worked example 2: hit back
<!-- bite: d9665a44-1aaf-4fb4-89ce-4a2fa85c119b -->

**A 0.15 kg ball comes at 30 m/s, and a bat sends it straight back at 20 m/s. Find the size of the impulse.**

Take the way it came as positive. Then $u = 30$, and going back means $v = -20$.

$$\begin{aligned}
J &= mv - mu &&\text{put the values in} \\
&= 0.15(-20) - 0.15(30) &&\text{multiply} \\
&= -3 - 4.5 &&\text{add} \\
&= -7.5 \text{ N s}
\end{aligned}$$

The size is $\mathbf{7.5 \text{ N s}}$, and the minus sign says that the bat pushed it backwards.

![Before: 30 m/s to the right. After: 20 m/s to the left. The change is 50 m/s.](../images/enr-ex10.svg)

The velocity changed by **50**, not by 10. Forgetting this sign is the most common mistake in the topic.

## Worked example 3: read the graph
<!-- bite: 1c0f0210-5ba4-46e6-841b-dd8c4c67a264 -->

**The force on a 0.5 kg puck, at rest on ice, climbs steadily from 0 to 600 N in 0.01 s, and falls back to 0 in another 0.01 s. How fast is the puck then?**

$$\begin{aligned}
J &= \text{area of the triangle} &&\tfrac12 \times \text{ base } \times \text{ height. Put the values in} \\
&= \tfrac12 \times 0.02 \times 600 &&\text{multiply} \\
&= 6 \text{ N s}
\end{aligned}$$

$$\begin{aligned}
J &= mv - mu &&\text{put the values in} \\
6 &= 0.5v - 0 &&\text{divide both sides by 0.5} \\
v &= \mathbf{12 \text{ m/s}}
\end{aligned}$$

![The force against time is a triangle, 0.02 s wide and 600 N high. Its area is 6 N s.](../images/enr-ex11.svg)

## Worked example 4: round the corner
<!-- bite: ee98cd28-19f1-4bc0-a833-ca9e581530f5 -->

**A 0.5 kg ball rolls east at 12 m/s. A kick changes its velocity to 16 m/s north. Find the size and the direction of the impulse.**

Two directions, so work with vectors: $\mathbf i$ is east and $\mathbf j$ is north.

$$\begin{aligned}
\mathbf J &= m\mathbf v - m\mathbf u &&\text{put the values in} \\
&= 0.5(16\mathbf j) - 0.5(12\mathbf i) &&\text{multiply} \\
&= -6\mathbf i + 8\mathbf j
\end{aligned}$$

$$\begin{aligned}
J &= \sqrt{6^2 + 8^2} &&\text{add, and take the root} \\
&= \mathbf{10 \text{ N s}}
\end{aligned}$$

It points west and north, at $\tan^{-1}\dfrac86 = \mathbf{53.1°}$ north of west.

![Momentum before, 6 east. Momentum after, 8 north. The impulse closes the triangle.](../images/enr-ex12.svg)

## When nobody outside pushes
<!-- bite: b8baabd5-d3fd-4dff-9017-6c1bd4281a36 -->

Two people on roller skates push each other. By Newton's third law, the pushes are equal and opposite, and they last the same time. So the two impulses are equal and opposite. What one gains, the other loses.

> **Conservation of momentum: if no outside force acts on a group of bodies, their total momentum stays the same.**

## Two bodies in a line
<!-- bite: b618673a-1eeb-4461-b317-797556ef4a3f -->

For two bodies in a line:

$$\begin{aligned}
m_1u_1 + m_2u_2 &= m_1v_1 + m_2v_2
\end{aligned}$$

$u$ is before and $v$ is after. We don't need the force between them at all, and that's the beauty of it.

![Two skaters push apart. The arrows of force are equal and opposite.](../images/enr-skaters.svg)

## Worked example 5: joining up
<!-- bite: 3997ee8e-a8d4-4848-94e9-fc908f9c2386 -->

**A 3 tonne truck at 4 m/s runs into a 1 tonne truck at rest, and they lock together. Find their speed, and the energy lost.**

They move together afterwards, so there is one $v$.

$$\begin{aligned}
m_1u_1 + m_2u_2 &= (m_1 + m_2)v &&\text{put the values in, in kg} \\
3000(4) + 0 &= 4000v &&\text{multiply} \\
12\,000 &= 4000v &&\text{divide both sides by 4000} \\
v &= \mathbf{3 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
\text{Lost} &= \tfrac12m_1u_1^2 - \tfrac12(m_1 + m_2)v^2 &&\text{put the values in} \\
&= \tfrac12(3000)(16) - \tfrac12(4000)(9) &&\text{multiply} \\
&= 24\,000 - 18\,000 &&\text{subtract} \\
&= \mathbf{6000 \text{ J}}
\end{aligned}$$

![Before: 3 t at 4 m/s and 1 t at rest. After: 4 t at 3 m/s.](../images/enr-ex13.svg)

Momentum was kept, but energy was not. It went into bent metal and noise. In a crash, never use conservation of energy.

## Worked example 6: stepping off a canoe
<!-- bite: 1f375bcc-dc4f-411b-8231-3276563c2579 -->

**A 60 kg woman stands in a 120 kg canoe, at rest. She jumps off forwards at 2 m/s. What does the canoe do?**

Before, nothing moves, so the total is 0. Forwards is positive.

$$\begin{aligned}
0 &= m_1v_1 + m_2v_2 &&\text{put the values in} \\
0 &= 60(2) + 120v_2 &&\text{multiply} \\
0 &= 120 + 120v_2 &&\text{take 120 from both sides} \\
-120 &= 120v_2 &&\text{divide both sides by 120} \\
v_2 &= \mathbf{-1 \text{ m/s}}
\end{aligned}$$

It moves **backwards** at 1 m/s. That's why people fall into the water. A gun kicks back for the same reason, and that is called **recoil**.

![The woman goes forwards at 2 m/s and the canoe goes backwards at 1 m/s.](../images/enr-ex14.svg)

## Worked example 7: a crash at a junction
<!-- bite: 6a9f679a-b849-4a23-bdf0-d2601403322a -->

**A 1000 kg car going east at 12 m/s hits a 1500 kg van going north at 8 m/s, and they stick together. Find their velocity just after.**

Momentum is kept in each direction on its own. The total mass is 2500 kg.

- East: $1000 \times 12 = 2500v_x$, so $v_x = 4.8$ m/s.
- North: $1500 \times 8 = 2500v_y$, so $v_y = 4.8$ m/s.

$$\begin{aligned}
v &= \sqrt{v_x^2 + v_y^2} &&\text{put the values in} \\
&= \sqrt{23.04 + 23.04} &&\text{add, and take the root} \\
&= \mathbf{6.79 \text{ m/s}}
\end{aligned}$$

The two parts are equal, so the direction is $\mathbf{45°}$, north-east.

![The momentum of the car, 12000 east, and of the van, 12000 north, add up to one arrow pointing north-east.](../images/enr-ex15.svg)

## Worked example 8: a steady jet
<!-- bite: abfafbc8-87d5-4aa5-b867-38b3a16d4355 -->

**A hose sends 5 kg of water every second against a wall at 12 m/s. The water stops and runs down. What force does it put on the wall?**

There is no single hit here, so look at **one second**. In that time, 5 kg goes from 12 m/s to 0.

$$\begin{aligned}
Ft &= mv - mu &&\text{put the values in, with } t = 1 \\
F(1) &= 0 - 5(12) &&\text{multiply} \\
F &= -60 \text{ N}
\end{aligned}$$

That is the wall's force on the water. By Newton's third law, the water pushes the wall with $\mathbf{60 \text{ N}}$ forwards.

![Water hits a wall at 12 m/s, 5 kg every second, and the wall feels 60 N.](../images/enr-ex16.svg)

## Which method?
<!-- bite: 89a32622-a8d9-49d9-ab62-54d6b4ec0f03 -->

| The question gives or asks for | Use |
| :--- | :--- |
| an acceleration, a tension, a reaction | $F = ma$ |
| speeds with a **distance** or a height | work and energy |
| speeds with a **time** | impulse and momentum |
| a crash, a jump, an explosion | conservation of momentum |

Long problems often need two of them, one after the other: a crash (momentum), and then a slide to rest (energy).

**Traps:** choose a positive direction first, and give every velocity its sign. Momentum can be added across bodies only with these signs. Energy has no direction, so it is never negative.

## Check your understanding
<!-- bite: 49ecefe1-547f-4b7a-99da-41378c672e0c -->

1. <!-- q: mcq id="803f76d1" -->
   Why does a car have a front that crumples in a crash?

   - [ ] It makes the change in momentum smaller
   - [x] It makes the crash last longer, so the force is smaller
   - [ ] It keeps the kinetic energy
   - [ ] It makes the car heavier

   <details><summary>Answer</summary>

   The momentum to be lost is the same. A longer time means a smaller force, because $Ft = mv - mu$.

   </details>

2. <!-- q: gap id="ba964cbd" answers="impulse|the impulse;time|the time" -->
   The area under a force-time graph is the ___. It equals the average force times the ___.

   <details><summary>Answer</summary>

   The area is the impulse, and $J = Ft$.

   </details>

3. <!-- q: mcq id="e3cde865" -->
   Two trolleys collide and stick together on a smooth track. What is kept?

   - [ ] Kinetic energy only
   - [ ] Both momentum and kinetic energy
   - [x] Momentum only
   - [ ] Neither

   <details><summary>Answer</summary>

   There is no outside force along the track, so momentum is kept. Some kinetic energy turns into heat and sound.

   </details>

4. <!-- q: open id="2523f74d" -->
   You are standing still in the middle of a frozen lake with no friction at all, holding a heavy bag. How can you get to the side?

   <details><summary>Answer</summary>

   Throw the bag away from the side that you want to reach. The total momentum was 0, and it stays 0. So when the bag goes one way, you go the other way.

   </details>

## Check your understanding: worked problems
<!-- bite: f46705bf-d1b8-49bc-b72e-f494d9e67666 -->

1. <!-- q: exact id="28b3c974" answer="1500" accept="1500 N|1,500" -->
   A 60 kg footballer running at 5 m/s is stopped in 0.2 s. Find the size of the average force in newtons.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   Ft &= mv - mu &&\text{put the values in} \\
   0.2F &= 0 - 60(5) &&\text{multiply, then divide both sides by 0.2} \\
   F &= -1500 \text{ N}
   \end{aligned}$$

   The size is $\mathbf{1500 \text{ N}}$, against the motion.

   </details>

2. <!-- q: exact id="536cd770" answer="4.5" accept="4.5 N s|4.5 Ns" -->
   A 0.25 kg ball hits a wall at 10 m/s and comes straight back at 8 m/s. Find the size of the impulse in N s.

   <details><summary>Answer</summary>

   Towards the wall is positive, so $u = 10$ and $v = -8$.

   $$\begin{aligned}
   J &= mv - mu &&\text{put the values in} \\
   &= 0.25(-8) - 0.25(10) &&\text{multiply, and add} \\
   &= -4.5 \text{ N s}
   \end{aligned}$$

   The size is $\mathbf{4.5 \text{ N s}}$.

   </details>

3. <!-- q: exact id="1a848a09" answer="2" accept="2 m/s" -->
   A 4 kg trolley at 5 m/s meets a 2 kg trolley coming the other way at 4 m/s. They stick together. Find their speed in m/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   m_1u_1 + m_2u_2 &= (m_1 + m_2)v &&\text{put the values in} \\
   4(5) + 2(-4) &= 6v &&\text{multiply, and add} \\
   12 &= 6v &&\text{divide both sides by 6} \\
   v &= \mathbf{2 \text{ m/s}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="5d7230c1" -->
   A 2 kg block is at rest on a rough floor with $\mu = 0.4$. A 0.5 kg lump of clay hits it at 10 m/s and sticks. Take $g = 10$ m/s². How far do they slide?

   <details><summary>Answer</summary>

   The hit, by momentum: $0.5 \times 10 = 2.5v$, so $v = 2$ m/s.

   The slide, by energy, with a mass of 2.5 kg. The friction is $0.4 \times 25 = 10$ N.

   $$\begin{aligned}
   F_rs &= \tfrac12mv^2 &&\text{put the values in} \\
   10s &= \tfrac12(2.5)(4) &&\text{multiply, then divide both sides by 10} \\
   s &= \mathbf{0.5 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: d061d070-9670-4e14-a6d4-549abccbd1b4 -->

1. <!-- card: id="ad1f4755" --> What is momentum?

   <details><summary>Answer</summary>

   Mass times velocity, $mv$. It is a vector, measured in N s or kg m/s.

   </details>

2. <!-- card: id="01956e55" --> State the impulse-momentum principle.

   <details><summary>Answer</summary>

   The impulse on a body equals its change in momentum, $Ft = mv - mu$.

   </details>

3. <!-- card: id="61c65bad" --> How do you find an impulse from a force-time graph?

   <details><summary>Answer</summary>

   It is the area under the graph.

   </details>

4. <!-- card: id="11e6577a" --> When is momentum conserved?

   <details><summary>Answer</summary>

   When no outside force acts on the group of bodies.

   </details>

5. <!-- card: id="1ef68ae4" --> A ball bounces back. What is the usual mistake?

   <details><summary>Answer</summary>

   Forgetting that the velocity after is negative, so the change is the sum of the two speeds.

   </details>

6. <!-- card: id="dca05154" --> Why can't you use energy in a crash?

   <details><summary>Answer</summary>

   Some kinetic energy turns into heat, sound and bent metal, and you don't know how much.

   </details>

## Before moving on
<!-- bite: f684eb7b-180b-4ef0-8451-cb2ee6da6905 -->

You are done when you can, with the lesson closed:

- [ ] Get $Ft = mv - mu$ from $F = ma$.
- [ ] Find the force on a ball that is hit straight back.
- [ ] Say which method you would use for a height, for a time and for a crash.

When two trucks lock together, one equation is enough. But when two balls hit and **bounce apart**, there are two unknown speeds, and momentum gives only one equation. We need one more fact, about how bouncy they are. **Next:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]].

## Related
<!-- bite: 64b4ce9e-e4f1-4453-8c0e-25c114c16433 -->

- [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]]: the method for distances
- [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]]: momentum when there are many particles

## About this lesson
<!-- bite: 7fce8ece-8f07-4424-ad64-4dbcc6a8e240 -->

**Level:** Foundation. Part 2 of 2 on energy and momentum methods. **Covers:** momentum, impulse, force-time graphs, impulse in two directions, conservation of momentum, recoil, sticking collisions, jets, and choosing a method. Every answer is checked, and every picture drawn, by `scripts/diagrams/mechanics_124.py`.
