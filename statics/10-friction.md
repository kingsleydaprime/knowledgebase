---
id: 36538594-fa33-48c9-a3d1-5fc312197a80
---

# Friction

**Friction is the grip between two surfaces that touch, and it pushes back only as hard as it needs to, up to a limit.**

## Before you start
<!-- bite: 59398c59-2555-45ad-97cc-a1954b201054 -->

- You can balance the forces on a crate, a ramp and a ladder: [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].
- For the belts at the end: you can use $\ln$ and the number $e = 2.718$ on your calculator: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].

**What you will be able to do after this lesson:**

1. Say whether a body will slide.
2. Find the least force that moves it, or holds it.
3. Use the angle of friction on slopes and wedges.
4. Find how much a rope round a post can hold.

## What friction is
<!-- bite: 00fbe23f-b5f8-4e25-9ee7-1ff935387aad -->

Try to walk on a wet, soapy floor. Now you know what friction does for you all day.

> **Friction is the force between two surfaces in contact that acts along them, against the way they slide or are trying to slide.**

Look closely at any surface and it is bumpy. The bumps of one catch on the bumps of the other. **Dry friction** means that there is no oil or water between them.

![Two surfaces magnified, with their bumps catching, and friction pointing against the pull.](images/frc-bumps.svg)

## It pushes back only as hard as it needs
<!-- bite: 3711dabe-1853-4bb1-a59f-380780ad6762 -->

Push a heavy cupboard gently. It stays, so friction equals your push. Push harder: friction grows to match. Push harder still, and suddenly it moves.

> **Limiting friction is the greatest friction there can be between two surfaces, just before they slide: $F_{\max} = \mu_s N$.**

- $N$ is the normal reaction, the push that presses the surfaces together.
- $\mu_s$ (say "mew s") is the **coefficient of static friction**: a number for how rough the pair of surfaces is.
- Once the body slides, friction drops a little, to $F = \mu_k N$. $\mu_k$ is the **coefficient of kinetic friction**. That is why a cupboard is harder to start than to keep going.

![Friction against the push: it rises with the push, reaches a limit, and drops a little when the body slides.](images/frc-graph.svg)

## The laws of dry friction
<!-- bite: 16375c22-a267-4bf4-8924-7de6c523fd61 -->

1. Friction acts **along** the surfaces, against the sliding.
2. Limiting friction is **proportional to the normal reaction**.
3. It does **not** depend on the area of contact. A brick has the same limit on its big face as on its small one.
4. It depends on the **two materials** and how rough they are.
5. Sliding friction hardly depends on the speed.

These laws came from experiments. They are good for hard, dry surfaces, but not for soft or oily ones.

## The angle of friction
<!-- bite: 5e39d150-8953-4980-bff1-c489e773e011 -->

At a rough surface, the ground gives two forces: $N$ and $F$. Add them into one force $R$, the **total reaction**. When friction is at its limit, $R$ leans over as far as it can go.

> **The angle of friction $\lambda$ is the angle between the total reaction and the normal when friction is limiting: $\tan\lambda = \mu$.**

$\lambda$ is the Greek letter lambda. It comes straight from the right triangle: $\tan\lambda = \frac{F_{\max}}{N} = \frac{\mu N}{N} = \mu$.

**Tilt a plank** with a box on it until the box is just about to slide. The angle of the plank is then exactly $\lambda$. It is called the **angle of repose**, and it is also the steepest heap that dry sand can make.

![The forces N, μN and R on a block, with the angle λ, and a plank tilted to the angle λ.](images/frc-angle.svg)

## The method on one page
<!-- bite: d4bac157-8687-45cb-8c3d-aa9ab02b0b9e -->

1. **Draw the body**, with friction **against** the way it would slide.
2. **Find $N$** from the forces at right angles to the surface. Don't assume that $N = W$.
3. **Will it slide?** Find the friction **needed** for balance. If it is less than $\mu_s N$, the body stays, and the friction is the amount **needed**.
4. **"Just about to slide"**, "least force" or "limiting": put $F = \mu_s N$.
5. **Already sliding:** $F = \mu_k N$.

**Shortcut:** a box on a slope at angle $\theta$ slides by itself when $\tan\theta > \mu$.

## Worked example 1: will the crate move?
<!-- bite: bc570ea7-a835-4345-803e-4e0eca99db5c -->

A 200 N crate rests on a level floor, with $\mu_s = 0.4$ and $\mu_k = 0.3$. Find the friction when it is pushed with (i) 50 N, (ii) 100 N. In (ii), find its acceleration too ($g = 10$ m/s²).

Up = down gives $N = 200$ N. The limit:

$$\begin{aligned}
F_{\max} &= \mu_s N &&\text{put the values in} \\
&= 0.4 \times 200 &&\text{multiply} \\
&= 80 \text{ N}
\end{aligned}$$

**(i)** 50 N is under the limit. It stays, and the friction is $\mathbf{50 \text{ N}}$, **not** 80 N.

**(ii)** 100 N is over the limit, so it slides, and the friction is $\mu_k N = 0.3 \times 200 = \mathbf{60 \text{ N}}$. Its mass is 20 kg:

$$\begin{aligned}
\text{push} - F &= ma &&\text{put the values in} \\
100 - 60 &= 20a &&\text{subtract, then divide both sides by 20} \\
a &= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

![The crate pushed with 50 N, which stays, and with 100 N, which slides.](images/frc-ex1.svg)

## Worked example 2: pull it at an angle
<!-- bite: b44063d2-52c0-454e-9ff3-13fc67a462b1 -->

A 200 N sack lies on a floor with $\mu_s = 0.5$. A rope pulls it up and forward, with $\sin\theta = 0.6$ and $\cos\theta = 0.8$. Find the least tension that moves it.

The rope also **lifts**, so the floor presses less. The unknown $T = ?$

**Up:** $N + 0.6T = 200$, so $N = 200 - 0.6T$.

**Across, just about to slide:**

$$\begin{aligned}
T\cos\theta &= \mu_s N &&\text{put the values in} \\
0.8T &= 0.5(200 - 0.6T) &&\text{open the bracket} \\
0.8T &= 100 - 0.3T &&\text{add 0.3T to both sides} \\
1.1T &= 100 &&\text{divide both sides by 1.1} \\
T &= \mathbf{90.9 \text{ N}}
\end{aligned}$$

A level rope would need $0.5 \times 200 = 100$ N. The slanted one is easier, because it takes some weight off the floor.

![The sack with the rope pulling up and forward, and the friction backward.](images/frc-ex2.svg)

## Worked example 3: a box on a slope
<!-- bite: f9262f64-692e-4522-bf80-6970ccdca0ee -->

A 100 N box is on a slope with $\sin\theta = 0.6$ and $\cos\theta = 0.8$. Here $\mu_s = 0.5$. Forces act along the slope. Find (i) whether it slides by itself, (ii) the least force $P$ that holds it, (iii) the least force that starts it moving up.

Across the slope: $N = 100 \times 0.8 = 80$ N, so $F_{\max} = 0.5 \times 80 = 40$ N. Down the slope, the weight pulls with $100 \times 0.6 = 60$ N.

**(i)** 60 is more than 40, so **it slides**. (Also, $\tan\theta = 0.75$ is more than $\mu$.)

**(ii)** It is about to slide down, so friction acts **up**:

$$\begin{aligned}
P + F_{\max} &= W\sin\theta &&\text{put the values in} \\
P + 40 &= 60 &&\text{take 40 from both sides} \\
P &= \mathbf{20 \text{ N}}
\end{aligned}$$

**(iii)** It is about to slide up, so friction acts **down**:

$$\begin{aligned}
P &= W\sin\theta + F_{\max} &&\text{put the values in} \\
&= 60 + 40 &&\text{add} \\
&= \mathbf{100 \text{ N}}
\end{aligned}$$

Any force between 20 N and 100 N keeps it still.

![The box about to slide down with friction up the slope, and about to slide up with friction down the slope.](images/frc-ex3.svg)

## Worked example 4: how high can he climb?
<!-- bite: ecbe4880-53c9-455c-90f3-4df31d3d459f -->

A 5 m ladder weighing 200 N leans on a smooth wall. Its foot is 3 m from the wall and its top is 4 m up. The ground has $\mu_s = 0.4$. How far along it can a 600 N man climb before it slips?

When he is as high as he can go, friction is at its limit. **Up:** $N = 200 + 600 = 800$ N, so $F = 0.4 \times 800 = 320$ N. **Across:** the wall's push is $S = 320$ N.

Let the man be $x$ metres across from the foot. **Moments about the foot.** The unknown $x = ?$

$$\begin{aligned}
4S &= 200 \times 1.5 + 600x &&\text{put 320 in, and multiply} \\
1280 &= 300 + 600x &&\text{take 300 from both sides} \\
980 &= 600x &&\text{divide both sides by 600} \\
x &= 1.633 \text{ m}
\end{aligned}$$

Along the ladder, 3 m across is 5 m of ladder, so he is $1.633 \times \frac53 = \mathbf{2.72 \text{ m}}$ up it. He can't even pass 3 m. Somebody should hold the foot.

![The ladder about to slip, with 320 N of friction at its foot and the man 2.72 m along it.](images/frc-ex4.svg)

## What a wedge does
<!-- bite: 82f7551e-2847-4aba-a547-5de01b2cac04 -->

> **A wedge is a block with a small angle, pushed between two things to force them apart, so that a small push gives a large one at right angles.**

A door stop, an axe and a nail are all wedges. Every rough face of a wedge gives a total reaction $R$ that leans over by $\lambda$, against the sliding. So draw **one** force for each face, not two.

**Self-locking:** when the push is taken away, a wedge with two rough faces stays in place if its angle is less than $2\lambda$. That is why a door stop stays put.

![A wedge under a block, with the total reaction at each face leaning over by the angle λ.](images/frc-wedge.svg)

## Worked example 5: lifting with a wedge
<!-- bite: d42b1dfe-2538-4166-ba31-a743fb241ee5 -->

A 2000 N machine is lifted by a light wedge with an angle of 10°. A smooth guide stops the machine moving sideways. Both faces of the wedge have $\mu_s = 0.25$. Find the push $P$ that drives the wedge in.

The angle of friction is $\lambda = \tan^{-1}0.25 = 14.04°$.

**The machine.** The upper face slopes at 10°, so $R_1$ leans $10° + 14.04° = 24.04°$ from the vertical.

$$\begin{aligned}
R_1\cos24.04° &= W &&\text{put the values in} \\
0.9133\,R_1 &= 2000 &&\text{divide both sides by 0.9133} \\
R_1 &= 2190 \text{ N}
\end{aligned}$$

**The wedge.** Its weight is left out, so the floor pushes up with the same 2000 N, and the floor's friction is $0.25 \times 2000 = 500$ N. **Across:**

$$\begin{aligned}
P &= R_1\sin24.04° + 500 &&\text{put the values in} \\
&= 2190 \times 0.4074 + 500 &&\text{multiply} \\
&= 892 + 500 &&\text{add} \\
&= \mathbf{1392 \text{ N}}
\end{aligned}$$

About 1400 N lifts 2000 N, even with all that friction. And 10° is less than $2\lambda = 28°$, so it locks itself.

![The machine and the wedge drawn apart, with R1 at 24 degrees to the vertical and the push P.](images/frc-ex5.svg)

## A rope round a post
<!-- bite: a649691f-e7a0-42ec-83ff-4c20d7b16236 -->

Wind a rope round a tree, and a child can hold a cow. Each bit of rope that touches the tree adds some grip, and the grips multiply.

> **When a rope or belt is about to slip round a drum, $\dfrac{T_1}{T_2} = e^{\mu\theta}$, where $T_1$ is the bigger tension, $T_2$ is the smaller one, and $\theta$ is the angle of contact in radians.**

Wait o, don't close the page. It has only three things to know:

- $\theta$ is how much of the drum the rope touches. One full turn is $2\pi = 6.283$ radians, and half a turn is $\pi = 3.142$.
- $e = 2.718$ is a fixed number, with its own button on the calculator.
- The size of the drum is **not** in the formula. Only the angle counts.

![A rope round a post, with a small pull T2 on one side, a big pull T1 on the other, and the angle of contact θ.](images/frc-post.svg)

## Worked example 6: the cow and the tree
<!-- bite: b9061e19-141d-41ff-a321-df374fcd3683 -->

A rope goes once round a tree, with $\mu = 0.3$. A child holds one end with 50 N. How big a pull can the other end hold?

**Knowns:** $T_2 = 50$ N, $\mu = 0.3$, $\theta = 2\pi$. **Unknown:** $T_1 = ?$

$$\begin{aligned}
\frac{T_1}{T_2} &= e^{\mu\theta} &&\text{multiply both sides by the smaller tension} \\
T_1 &= T_2\,e^{\mu\theta} &&\text{put the values in} \\
&= 50 \times e^{0.3 \times 6.283} &&\text{multiply in the power} \\
&= 50 \times e^{1.885} &&\text{use the calculator} \\
&= 50 \times 6.586 &&\text{multiply} \\
&= \mathbf{329 \text{ N}}
\end{aligned}$$

With **two** turns, it is $50 \times 6.586^2 = \mathbf{2170 \text{ N}}$. The second turn multiplied it again!

![One turn round the tree holds 329 N, and two turns hold 2170 N.](images/frc-ex6.svg)

## Worked example 7: a belt that drives a machine
<!-- bite: 801fa519-95d8-423b-ab33-e7430f10ea74 -->

A flat belt touches half of a pulley of radius 0.2 m. $\mu = 0.25$, and the belt may carry at most 500 N. Find the greatest turning moment it can give before it slips.

**Knowns:** $T_1 = 500$ N, $\mu = 0.25$, $\theta = \pi$. **Unknown:** $T_2 = ?$, then the moment $M = ?$

$$\begin{aligned}
T_2 &= \frac{T_1}{e^{\mu\theta}} &&\text{put the values in} \\
&= \frac{500}{e^{0.7854}} &&\text{use the calculator} \\
&= \frac{500}{2.193} &&\text{divide} \\
&= 228 \text{ N}
\end{aligned}$$

One side of the belt helps the pulley to turn, and the other holds it back:

$$\begin{aligned}
M &= (T_1 - T_2)\,r &&\text{put the values in} \\
&= (500 - 228) \times 0.2 &&\text{subtract} \\
&= 272 \times 0.2 &&\text{multiply} \\
&= \mathbf{54.4 \text{ N m}}
\end{aligned}$$

![A pulley of radius 0.2 m with 500 N on the tight side of the belt and 228 N on the slack side.](images/frc-ex7.svg)

## Common pitfalls
<!-- bite: 62033198-7a7f-4d87-86b7-72e95dc04dce -->

1. **Writing $F = \mu N$ every time.** That is only the limit. If the body is safe, find the friction from the balance.
2. **Writing $N = W$ every time.** Slopes and slanted ropes change it.
3. **Pointing friction the wrong way.** Ask which way the body would slide with no friction at all, and draw it the other way.
4. **Putting degrees into $e^{\mu\theta}$.** The angle must be in radians.

## Check your understanding
<!-- bite: d2f37b91-d7c9-4f05-be21-46aa054e8189 -->

1. <!-- q: mcq id="b7af4f97" -->
   A 300 N box rests on a floor with $\mu_s = 0.5$. Nobody touches it. What is the friction on it?

   - [x] 0 N
   - [ ] 75 N
   - [ ] 150 N
   - [ ] 300 N

   <details><summary>Answer</summary>

   Nothing is trying to slide it, so no friction is needed. 150 N is only the limit.

   </details>

2. <!-- q: mcq id="958f9365" -->
   You turn a brick from its big face onto its small face. What happens to the limiting friction?

   - [ ] It gets smaller
   - [ ] It gets bigger
   - [x] It stays the same

   <details><summary>Answer</summary>

   It depends on $\mu$ and $N$, and neither has changed.

   </details>

3. <!-- q: gap id="436b2a27" answers="repose;tangent|tan" -->
   A plank is tilted until a box is about to slide. This angle is called the angle of ___. Its ___ equals the coefficient of friction.

   <details><summary>Answer</summary>

   $\tan\lambda = \mu$.

   </details>

4. <!-- q: open id="90c88e78" -->
   Why is it easier to keep a cupboard sliding than to start it?

   <details><summary>Answer</summary>

   The coefficient of kinetic friction is smaller than the static one, so sliding friction is smaller than the limiting friction that you had to beat.

   </details>

5. <!-- q: open id="78e359ef" -->
   Why does a sailor wind a ship's rope several times round a post?

   <details><summary>Answer</summary>

   The pull that the rope can hold grows as $e^{\mu\theta}$, so every extra turn multiplies it. After a few turns, one person can hold a ship.

   </details>

## Check your understanding: worked problems
<!-- bite: a6b090fd-1261-42e3-953a-0df42d41cb9c -->

1. <!-- q: open id="1797bd53" -->
   A 40 kg crate stands on a floor with $\mu_s = 0.35$. What is the least level push that moves it ($g = 10$ m/s²)?

   <details><summary>Answer</summary>

   $N = W = 400$ N.

   $$\begin{aligned}
   P &= \mu_s N &&\text{put the values in} \\
   &= 0.35 \times 400 &&\text{multiply} \\
   &= \mathbf{140 \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="4b319bde" -->
   A box begins to slide when its plank is tilted to 22°. Find $\mu_s$. Would it slide on a plank at 15°?

   <details><summary>Answer</summary>

   $\mu_s = \tan22° = \mathbf{0.404}$. At 15°, $\tan15° = 0.268$, which is less, so it **stays**.

   </details>

3. <!-- q: open id="803a0f17" -->
   A 260 N box is on a slope with $\sin\theta = \frac{5}{13}$ and $\cos\theta = \frac{12}{13}$, and $\mu_s = 0.25$. Find the least force along the slope that holds it, and the least that moves it up.

   <details><summary>Answer</summary>

   $N = 260 \times \frac{12}{13} = 240$ N, so $F_{\max} = 0.25 \times 240 = 60$ N. The weight pulls down the slope with $260 \times \frac{5}{13} = 100$ N.

   To hold it: $100 - 60 = \mathbf{40 \text{ N}}$. To move it up: $100 + 60 = \mathbf{160 \text{ N}}$.

   </details>

4. <!-- q: open id="7fe5ecaf" -->
   An even ladder 5 m long leans on a smooth wall, with its foot 3 m from the wall and its top 4 m up. It is on rough ground, and nobody is on it. Find the least $\mu_s$ that stops it slipping.

   <details><summary>Answer</summary>

   Let its weight be $W$. Up: $N = W$. Moments about the foot:

   $$\begin{aligned}
   4S &= 1.5W &&\text{divide both sides by 4} \\
   S &= 0.375W
   \end{aligned}$$

   Across: $F = S = 0.375W$. So $\mu_s = \frac{F}{N} = \mathbf{0.375}$. The weight cancels.

   </details>

5. <!-- q: open id="76d901fd" -->
   A rope passes 1.5 times round a post with $\mu = 0.2$. The pull on one end is 1200 N. What is the least force that holds the other end?

   <details><summary>Answer</summary>

   The angle is $1.5 \times 2\pi = 9.425$ radians.

   $$\begin{aligned}
   T_2 &= \frac{T_1}{e^{\mu\theta}} &&\text{put the values in} \\
   &= \frac{1200}{e^{1.885}} &&\text{use the calculator} \\
   &= \frac{1200}{6.586} &&\text{divide} \\
   &= \mathbf{182 \text{ N}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: a7be5183-44e9-498e-8c8c-1e906da3802d -->

1. <!-- card: id="b6606f8d" --> What is limiting friction?

   <details><summary>Answer</summary>

   The greatest friction there can be, just before sliding: $\mu_s N$.

   </details>

2. <!-- card: id="a139ed1d" --> What is the angle of friction?

   <details><summary>Answer</summary>

   The angle between the total reaction and the normal when friction is limiting. $\tan\lambda = \mu$.

   </details>

3. <!-- card: id="9bac2c83" --> Does friction depend on the area of contact?

   <details><summary>Answer</summary>

   No, for hard, dry surfaces.

   </details>

4. <!-- card: id="ad831723" --> Which is bigger, $\mu_s$ or $\mu_k$?

   <details><summary>Answer</summary>

   $\mu_s$, the static one.

   </details>

5. <!-- card: id="2ce4f527" --> State the belt friction formula.

   <details><summary>Answer</summary>

   $\frac{T_1}{T_2} = e^{\mu\theta}$, with $\theta$ in radians.

   </details>

6. <!-- card: id="c75b88c0" --> When does a wedge lock itself?

   <details><summary>Answer</summary>

   When its angle is less than $2\lambda$, if both faces are rough.

   </details>

## Before moving on
<!-- bite: 12cde59a-d41b-4ee5-beac-6503bd733a23 -->

You are done when you can, with the lesson closed:

- [ ] Say what the friction is on a crate that isn't moving.
- [ ] Find the range of forces that keeps a box still on a slope.
- [ ] Find how much a rope round a post can hold.

Up to now the bodies were rigid. Real bars stretch and shrink a little, and when two metals share one load, or one gets hot, that little matters. **Next:** [[statics/11-composite-members-and-thermal-stresses|Composite Members and Thermal Stresses]] (coming soon). If you came here to learn about things that move, go on to [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

## Related
<!-- bite: 687d3b6d-7d04-42b6-a50b-4a03f499e0dd -->

- [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]]: the balance behind every example

## About this lesson
<!-- bite: 3f16988c-fa78-4431-9b9a-3a6aa747e5d9 -->

**Level:** Foundation. **Covers:** static and kinetic friction, the laws of dry friction, the angle of friction and of repose, slopes, ladders, wedges and belts. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_113.py`.
