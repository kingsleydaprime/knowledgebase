---
id: 8c9e723d-3bdb-45d9-8673-ea9b0910b096
---

# Kinetics of a Particle 1: Forces and Straight-Line Motion

**Kinetics finds the forces on a thing, and uses them to say how its motion will change.**

## Before you start
<!-- bite: 568a449c-998f-41dc-8dd6-52d4191e1843 -->

- You can use the three equations for constant acceleration: [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].
- You know $\sin$ and $\cos$ in a right-angled triangle.
- For the last worked example only, you can integrate a power such as $t^2$.

**What you will be able to do after this lesson:**

1. State Newton's three laws, and say what each one means.
2. Draw every force on a body, and leave out the ones that aren't there.
3. Write the equation of motion of a body, and solve it.
4. Handle lifts, friction, slopes and pulleys.

## What kinetics is
<!-- bite: b0092b1e-03e8-4cb2-8210-1aba471699c9 -->

In kinematics we watched a car brake at 5 m/s² and never asked who was slowing it down. Now we ask.

> **Kinetics is the study of the relation between the forces acting on a body, its mass, and the motion they produce.**

Three words to unpack:

- A **force** is a push or a pull. It has a size and a direction, so we draw it as an arrow. We measure it in **newtons** (N). An orange in your hand presses down with about 1 or 2 N.
- **Mass** is how much stuff is in the body, in kilograms (kg).
- The **motion they produce** is an acceleration, which you already know.

## Think of it like this
<!-- bite: c6caa788-0813-46ac-9164-66969dcf6cfb -->

Push an empty wheelbarrow and it jumps forward. Fill it with sand and give it the same push. It hardly moves. Now ask your friend to push with you, and it goes better.

So more force gives more acceleration, and more mass gives less. That is nearly the whole of this lesson.

**Where the picture stops matching.** When you stop pushing, the wheelbarrow stops, so it looks as if motion needs a push. It doesn't. Friction stopped it. With no friction, it would roll on for ever.

## Newton's three laws
<!-- bite: 81c1b270-041b-491a-8bed-e671eba7fb68 -->

> **1. A body stays at rest, or keeps moving in a straight line at a steady speed, unless a resultant force acts on it.**
>
> **2. The resultant force on a body equals its mass times its acceleration, $F = ma$, and the acceleration is in the direction of the force.**
>
> **3. When body $A$ pushes body $B$, body $B$ pushes $A$ back with an equal force in the opposite direction.**

Easy, easy. Take them one at a time:

- The **resultant** force is what is left when you add all the forces, with their directions. Law 1 says: nothing left, no change.
- Law 2 is the one we calculate with. One newton is the force that gives 1 kg an acceleration of 1 m/s².
- Law 3 is about **two** bodies. You push the wall, and the wall pushes **you**. The two forces never cancel, because they act on different things.

## Mass is not weight
<!-- bite: 6da016ca-96c9-486c-b239-badb560f2a90 -->

Your mass is the same on the Moon. Your weight isn't, because the Moon pulls less.

> **Weight is the force with which gravity pulls a body: $W = mg$.**

Near the ground, $g$ is about 9.8 m/s². We will use 10. So a 60 kg person has a weight of $60 \times 10 = 600$ N.

![A 60 kg person. One arrow, 600 newtons, points straight down.](../images/knt-weight.svg)

## The forces you will meet
<!-- bite: 47dcc824-0f28-4c27-9ca9-470206e375c0 -->

1. **Weight**, $mg$: always straight down.
2. **Normal reaction**, $N$: a surface pushing back on the body that rests on it. "Normal" means at right angles, so it is always at right angles to the surface.
3. **Tension**, $T$: a rope pulling. A rope can pull but never push.
4. **Friction**, $F_r$: a rough surface dragging along itself, against the sliding.
5. **An applied force**, $P$: your push or your pull.

![A box pulled to the right on rough ground. Weight down, normal reaction up, tension to the right and friction to the left.](../images/knt-forces.svg)

## What a free-body diagram is
<!-- bite: a8c45805-a27e-44bb-96e6-c19be0815a33 -->

> **A free-body diagram is a drawing of one body alone, with every force that acts on it.**

"Free" means that we cut it free from everything: no ground, no rope, only the arrows they leave behind.

## The equation of motion on one page
<!-- bite: 3f4e0af6-785f-4e8c-9a58-7d5c6cf3876d -->

> **The equation of motion of a particle is $\sum F = ma$, written along each direction.**

$\sum$ means "add up all of them". Here is the whole method:

1. **Draw** the free-body diagram of one body.
2. **Choose** the direction of the motion as positive. Take the second direction at right angles to it.
3. **Split** any slanted force: $F\cos\theta$ along a direction, $F\sin\theta$ across it, where $\theta$ is the angle between them.
4. **Across** the motion nothing changes, so those forces balance. This gives $N$.
5. **Along** the motion, write: forces helping − forces against $= ma$.
6. **Solve**, then use the kinematics equations for speed, distance or time.

**Traps:** $N$ is not always $mg$. $ma$ is not a force, so never draw it. Work in kg, not grams.

## Worked example 1: a loaded wheelbarrow
<!-- bite: 3dbd2375-87c2-4e0f-84ed-714cfd183563 -->

**A wheelbarrow of mass 40 kg is pushed forward with 100 N, against a resistance of 20 N. Find its acceleration, and its speed 3 s after starting from rest.**

$m = 40$, push $= 100$, resistance $= 20$, $a = \;?$

![A 40 kg wheelbarrow with 100 N forward and 20 N back.](../images/knt-ex1.svg)

$$\begin{aligned}
\text{push} - \text{resistance} &= ma &&\text{put the values in} \\
100 - 20 &= 40a &&\text{subtract} \\
80 &= 40a &&\text{divide both sides by 40} \\
2 &= a
\end{aligned}$$

So $\mathbf{a = 2 \text{ m/s}^2}$. It is constant, so:

$$\begin{aligned}
v &= u + at &&\text{put the values in} \\
&= 0 + 2(3) &&\text{multiply} \\
&= \mathbf{6 \text{ m/s}}
\end{aligned}$$

## Worked example 2: heavier in a lift
<!-- bite: 51ffe32e-bdb6-45cb-9f20-ede04a25288b -->

**A 60 kg person stands on a bathroom scale in a lift. What force does the scale show when the lift (i) speeds up upwards at 1.5 m/s², (ii) speeds up downwards at 1.5 m/s²?**

The scale shows how hard it pushes back, and that is $N$. The other force is the weight, $60 \times 10 = 600$ N.

**(i)** Up is the direction of the acceleration, so up is positive.

$$\begin{aligned}
N - mg &= ma &&\text{put the values in} \\
N - 600 &= 60(1.5) &&\text{multiply} \\
N - 600 &= 90 &&\text{add 600 to both sides} \\
N &= \mathbf{690 \text{ N}}
\end{aligned}$$

**(ii)** Now down is positive.

$$\begin{aligned}
mg - N &= ma &&\text{put the values in} \\
600 - N &= 60(1.5) &&\text{multiply} \\
600 - N &= 90 &&\text{add } N \text{ to both sides, and take away 90} \\
N &= \mathbf{510 \text{ N}}
\end{aligned}$$

![Going up, N is 690 and the weight is 600. Going down, N is 510 and the weight is 600.](../images/knt-ex2.svg)

The person's mass never changed. At a steady speed, up or down, the scale shows 600 N again.

## What friction does
<!-- bite: 936479dc-e3bf-4afd-a7fc-8338cdec9db7 -->

Rub your palms together. Now press them together harder and rub again. More pressing, more friction.

> **When a body slides on a rough surface, the friction is $F_r = \mu N$, and it acts against the sliding.**

$\mu$ (say "mew") is the **coefficient of friction**: a number for how rough the two surfaces are together. Wet tiles have about 0.1. Tyre on dry road has about 0.8.

If the body isn't sliding, friction is only as big as it needs to be, up to that limit of $\mu N$. A cupboard that nobody pushes has no friction on it at all.

## Worked example 3: pulling at an angle
<!-- bite: 0175d964-51ad-4311-b367-f56e783039cd -->

**A 20 kg crate is pulled along rough ground by a rope with a tension of 100 N. The rope slopes up at an angle $\theta$ with $\sin\theta = 0.6$ and $\cos\theta = 0.8$, and $\mu = 0.25$. Find the acceleration.**

Split the tension: along the ground $100 \times 0.8 = 80$ N, and up $100 \times 0.6 = 60$ N.

![A crate with its weight 200 N down, N up, friction to the left, and the rope pulling 80 N across and 60 N up.](../images/knt-ex3.svg)

Up and down, it balances:

$$\begin{aligned}
N + 60 &= mg &&\text{put } m = 20 \text{ and } g = 10 \text{ in} \\
N + 60 &= 200 &&\text{take 60 from both sides} \\
N &= 140 \text{ N}
\end{aligned}$$

$$\begin{aligned}
F_r &= \mu N &&\text{put the values in} \\
&= 0.25 \times 140 &&\text{multiply} \\
&= 35 \text{ N}
\end{aligned}$$

Along the ground:

$$\begin{aligned}
80 - F_r &= ma &&\text{put the values in} \\
80 - 35 &= 20a &&\text{subtract} \\
45 &= 20a &&\text{divide both sides by 20} \\
a &= \mathbf{2.25 \text{ m/s}^2}
\end{aligned}$$

The rope lifts the crate a little, so $N$ is less than the weight. Put $N = 200$ and you get it wrong.

## Worked example 4: sliding down a slope
<!-- bite: 34dffa2a-689a-4d93-af01-e9dc47e6ead8 -->

**A 10 kg box slides from rest down a rough slope 4 m long. $\sin\theta = 0.6$, $\cos\theta = 0.8$ and $\mu = 0.5$. Find its acceleration, and its speed at the bottom.**

Turn your head and use the slope itself as the direction. The weight, $100$ N, splits into $mg\sin\theta = 60$ N down the slope and $mg\cos\theta = 80$ N into the slope.

![A box on a slope. The weight of 100 N splits into 60 N down the slope and 80 N into it. Friction of 40 N points up the slope.](../images/knt-ex4.svg)

Across the slope it balances, so $N = 80$ N and $F_r = 0.5 \times 80 = 40$ N.

$$\begin{aligned}
mg\sin\theta - F_r &= ma &&\text{put the values in} \\
60 - 40 &= 10a &&\text{subtract} \\
20 &= 10a &&\text{divide both sides by 10} \\
a &= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

$$\begin{aligned}
v^2 &= u^2 + 2as &&\text{put the values in} \\
&= 0 + 2(2)(4) &&\text{multiply} \\
&= 16 &&\text{take the positive square root} \\
v &= \mathbf{4 \text{ m/s}}
\end{aligned}$$

## Worked example 5: two masses over a pulley
<!-- bite: 2d714ac0-bad6-4525-af3a-34e2e37a1df5 -->

**Masses of 3 kg and 2 kg hang from the two ends of a light rope over a smooth pulley. Find the acceleration and the tension.**

"Light" means that the rope has no mass, and "smooth" means that the pulley has no friction. So the tension $T$ is the same on both sides. The rope doesn't stretch, so both move with the same $a$.

![A pulley. The 3 kg mass goes down and the 2 kg mass goes up. T pulls up on both.](../images/knt-ex5.svg)

There are two bodies, so write two equations. Take each one's own direction of motion as positive.

- 3 kg, going down: $30 - T = 3a$
- 2 kg, going up: $T - 20 = 2a$

$$\begin{aligned}
(30 - T) + (T - 20) &= 3a + 2a &&\text{add the two equations, and } T \text{ goes away} \\
10 &= 5a &&\text{divide both sides by 5} \\
a &= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

$$\begin{aligned}
T - 20 &= 2a &&\text{put } a = 2 \text{ in} \\
T - 20 &= 4 &&\text{add 20 to both sides} \\
T &= \mathbf{24 \text{ N}}
\end{aligned}$$

24 is between 20 and 30. It has to be: more than 20 to lift the small one, less than 30 to let the big one fall.

## Worked example 6: a force that grows
<!-- bite: 7bde5214-1d57-4a56-8a4f-fa16490a45a0 -->

**A 4 kg trolley starts from rest, and the force on it is $F = 12t$ newtons after $t$ seconds. Find its speed and how far it has gone after 4 s.**

The force changes, so the acceleration changes, and $v = u + at$ is not allowed. Find $a$, then integrate.

$$\begin{aligned}
F &= ma &&\text{put the values in} \\
12t &= 4a &&\text{divide both sides by 4} \\
a &= 3t
\end{aligned}$$

$$\begin{aligned}
v &= \int a\,dt &&\text{put } a \text{ in, and integrate} \\
&= 1.5t^2 + C &&v = 0 \text{ at } t = 0 \text{, so } C = 0 \\
&= 1.5t^2 &&\text{put } t = 4 \text{ in} \\
&= \mathbf{24 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
s &= \int v\,dt &&\text{put } v = 1.5t^2 \text{ in, and integrate} \\
&= 0.5t^3 + D &&s = 0 \text{ at } t = 0 \text{, so } D = 0 \\
&= 0.5t^3 &&\text{put } t = 4 \text{ in} \\
&= \mathbf{32 \text{ m}}
\end{aligned}$$

![The acceleration is a straight line, 3t. The speed is a curve that reaches 24 m/s at 4 seconds.](../images/knt-ex6.svg)

## Check your understanding
<!-- bite: 13ae6132-0de9-49d6-a771-bc9567a65d00 -->

1. <!-- q: mcq id="e94c658e" -->
   A bus moves along a straight road at a steady 20 m/s. What is the resultant force on it?

   - [ ] Forward, because it is moving forward
   - [x] Zero
   - [ ] Backward, because of friction
   - [ ] Equal to its weight

   <details><summary>Answer</summary>

   Zero. The speed and the direction don't change, so there is no acceleration. The engine's push and the resistance are equal and opposite.

   </details>

2. <!-- q: gap id="0f6490ad" answers="mass;weight" -->
   The ___ of a body is measured in kilograms and is the same everywhere. Its ___ is a force, measured in newtons.

   <details><summary>Answer</summary>

   Mass is how much stuff there is. Weight is the pull of gravity on it, $mg$.

   </details>

3. <!-- q: mcq id="c853a5c9" -->
   A bag rests on a slope. In which direction is the normal reaction on it?

   - [ ] Straight up
   - [ ] Up along the slope
   - [x] At right angles to the slope, away from it
   - [ ] Straight down

   <details><summary>Answer</summary>

   "Normal" means at right angles to the surface. It is straight up only when the surface is level.

   </details>

4. <!-- q: open id="9920f68e" -->
   "The cart pulls the horse back as hard as the horse pulls the cart, so nothing can ever move." What is wrong with that?

   <details><summary>Answer</summary>

   The two forces act on **different** bodies, so they don't cancel. For the cart, compare the horse's pull with the friction on the cart. For the horse, compare the ground's push on its hooves with the cart's pull. If the ground pushes harder, they move.

   </details>

## Check your understanding: worked problems
<!-- bite: 6ddd1121-dda7-4a36-9b78-90737e7af973 -->

1. <!-- q: exact id="3e795b5a" answer="3" accept="3 m/s²|3 m/s^2" -->
   A 50 kg cupboard is pushed with 180 N against a friction of 30 N. Find its acceleration in m/s².

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{push} - \text{friction} &= ma &&\text{put the values in} \\
   180 - 30 &= 50a &&\text{subtract} \\
   150 &= 50a &&\text{divide both sides by 50} \\
   a &= \mathbf{3 \text{ m/s}^2}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="8e93b742" answer="560" accept="560 N" -->
   A 70 kg man stands in a lift that is speeding up downwards at 2 m/s². Take $g = 10$ m/s². With what force, in newtons, does the floor push on him?

   <details><summary>Answer</summary>

   Down is positive, because the acceleration is downwards.

   $$\begin{aligned}
   mg - N &= ma &&\text{put the values in} \\
   700 - N &= 70(2) &&\text{multiply} \\
   700 - N &= 140 &&\text{add } N \text{ to both sides, and take away 140} \\
   N &= \mathbf{560 \text{ N}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="491ca53d" answer="2.5" accept="2.5 m/s²|2.5 m/s^2" -->
   Masses of 5 kg and 3 kg hang over a smooth pulley on a light rope. Take $g = 10$ m/s². Find the acceleration in m/s².

   <details><summary>Answer</summary>

   5 kg going down: $50 - T = 5a$. 3 kg going up: $T - 30 = 3a$.

   $$\begin{aligned}
   (50 - T) + (T - 30) &= 5a + 3a &&\text{add} \\
   20 &= 8a &&\text{divide both sides by 8} \\
   a &= \mathbf{2.5 \text{ m/s}^2}
   \end{aligned}$$

   </details>

4. <!-- q: open id="d5bcb723" -->
   A 5 kg parcel slides from rest down a rough slope 2 m long, with $\sin\theta = 0.6$, $\cos\theta = 0.8$ and $\mu = 0.25$. Take $g = 10$ m/s². Draw the forces, and find the speed at the bottom.

   <details><summary>Answer</summary>

   The forces are the weight 50 N down, $N$ away from the slope, and friction up the slope. Across the slope, $N = 50 \times 0.8 = 40$ N, so the friction is $0.25 \times 40 = 10$ N.

   $$\begin{aligned}
   mg\sin\theta - F_r &= ma &&\text{put the values in} \\
   30 - 10 &= 5a &&\text{subtract, then divide both sides by 5} \\
   a &= 4 \text{ m/s}^2
   \end{aligned}$$

   $$\begin{aligned}
   v^2 &= u^2 + 2as &&\text{put the values in} \\
   &= 0 + 2(4)(2) &&\text{multiply, and take the root} \\
   v &= \mathbf{4 \text{ m/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: e2bab7a6-f611-461b-9b29-e14ec65bcc9d -->

1. <!-- card: id="80bbbaf8" --> State Newton's second law.

   <details><summary>Answer</summary>

   The resultant force on a body equals its mass times its acceleration, $F = ma$, in the direction of the force.

   </details>

2. <!-- card: id="a3e9c3df" --> What is a free-body diagram?

   <details><summary>Answer</summary>

   A drawing of one body alone, with every force that acts on it.

   </details>

3. <!-- card: id="f25e7d70" --> What is the friction on a sliding body?

   <details><summary>Answer</summary>

   $F_r = \mu N$, against the sliding.

   </details>

4. <!-- card: id="967b246b" --> How does the weight split on a slope of angle $\theta$?

   <details><summary>Answer</summary>

   $mg\sin\theta$ down the slope, and $mg\cos\theta$ into the slope.

   </details>

5. <!-- card: id="e987ac17" --> Why is the tension the same on both sides of a smooth pulley?

   <details><summary>Answer</summary>

   The rope has no mass, and the pulley has no friction to use up any of the pull.

   </details>

## Before moving on
<!-- bite: 0f31d95d-9115-4ec9-911f-6c55dcedea6c -->

You are done when you can, with the lesson closed:

- [ ] Say Newton's three laws in your own words.
- [ ] Find the acceleration of the crate on the angled rope, starting from its free-body diagram.
- [ ] Say when $N$ is not equal to $mg$. (On a slope, in a lift that speeds up or slows down, or when a rope lifts or presses the body.)

Every motion here was in a straight line. But a car on a bend also needs a force, even at a steady speed, and a falling stone meets air. **Next:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]], for curves, throws and air resistance.

## Related
<!-- bite: 99873647-5638-43e8-99d6-3e5b8a67ac65 -->

- [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]]: the motion without the forces
- [[rigid-body-dynamics/05-particle-dynamics-and-moving-axes|Particle Dynamics and Moving Axes]]: throws in three dimensions

## About this lesson
<!-- bite: 02024b1c-8293-4d5b-8e27-c583732433db -->

**Level:** Foundation. Part 1 of 2 on the kinetics of a particle. **Covers:** Newton's laws, weight, free-body diagrams, equations of motion in a straight line, lifts, friction, slopes, pulleys, and a force that depends on time. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/mechanics_124.py`.
