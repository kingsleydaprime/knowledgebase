---
id: 533e48d3-617d-4f0e-bd52-2b15cbcdfdeb
---

# Surface Tension and Capillarity

**The surface of a liquid behaves like a stretched skin that always tries to get smaller.**

## Before you start
<!-- bite: 7f52872c-9714-42a6-942d-f66dbee2e428 -->

- You know $p = \rho gh$: [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].
- You know that molecules pull on one another in a liquid.
- We take $g = 9.8$ m/s² in the whole lesson.

**What you will be able to do after this lesson:**

1. Explain surface tension with molecules.
2. Tell cohesion and adhesion apart.
3. Find how high a liquid climbs in a thin tube.
4. Find the extra pressure in a drop and in a bubble.

## What surface tension is
<!-- bite: e5ae2f9b-1b5c-4fa0-8c9b-5747ee66168c -->

Lay a dry needle very gently on water. It stays on top, although steel is almost 8 times as dense as water. It isn't floating, because it hardly displaces any water. It **lies on a skin**. Some insects walk on that skin all day.

> **Surface tension, $\gamma$, is the force along the surface of a liquid on each metre of a line drawn in it, at right angles to the line.**

$$\gamma = \frac FL$$

The symbol is "gamma", and the unit is N/m. Water at room temperature has about 0.072 N/m, and mercury about 0.465 N/m.

![A needle lies in a small dent on the water, held by the skin on both sides.](images/ten-needle.svg)

## Why there is a skin
<!-- bite: 70778879-60ce-4e7c-bfb1-397d99a9dc0f -->

A molecule deep inside is pulled by its neighbours from all sides, so the pulls cancel. A molecule at the surface has no neighbours above it. The pulls from below win, and drag it inward.

So a surface always tries to be as **small** as possible. The shape with the smallest surface for its volume is a ball. That is why drops are round.

![A molecule inside is pulled equally from all sides, and one at the surface is pulled inward.](images/ten-why.svg)

Heat makes the skin weaker, and so does soap. This is why hot soapy water gets into dirty cloth so well.

## Worked example 1: a soap film on a frame
<!-- bite: 35d8f6ec-ccf6-4124-a61d-d5eb04aeb310 -->

**A wire 5.0 cm long slides on a U-shaped frame with a soap film in it. A force of 0.0030 N just holds it still. Find the surface tension.**

A film has **two** surfaces, a front and a back. Both pull, so the length is $2L$.

$$\begin{aligned}
\gamma &= \frac{F}{2L} &&\text{put the values in} \\
&= \frac{0.0030}{2 \times 0.050} &&\text{work it out} \\
&= \mathbf{0.030 \text{ N/m}}
\end{aligned}$$

![A film on a frame pulls the sliding wire with both of its faces.](images/ten-ex1.svg)

## Worked example 2: how heavy a needle?
<!-- bite: a7a01227-5305-4436-b0b6-8dc545d1b366 -->

**A needle is 4.0 cm long. What is the largest mass that the skin of water can carry? ($\gamma = 0.072$ N/m.)**

The skin pulls along both sides of the needle. At most, both pulls point straight up.

$$\begin{aligned}
F &= \gamma \times 2L &&\text{put the values in} \\
&= 0.072 \times 2 \times 0.040 &&\text{multiply} \\
&= \mathbf{5.76 \times 10^{-3} \text{ N}}
\end{aligned}$$

$$\begin{aligned}
m &= \frac Fg &&\text{put the values in} \\
&= \frac{5.76 \times 10^{-3}}{9.8} &&\text{divide} \\
&= \mathbf{5.9 \times 10^{-4} \text{ kg}}
\end{aligned}$$

That is 0.59 g. A sewing needle can do it, and a nail can't.

![Both sides of the needle are held up by the skin.](images/ten-ex2.svg)

## Cohesion and adhesion
<!-- bite: e613f1fb-52ba-454f-b796-9cf52620b666 -->

> **Cohesion is the attraction between molecules of the same substance.**

> **Adhesion is the attraction between molecules of different substances.**

It is a tug of war:

- **Water on clean glass**: adhesion wins. The water spreads and wets the glass, and it curves **up** at the edge.
- **Mercury on glass**: cohesion wins. The mercury gathers into beads, and it curves **down** at the edge.

The curved surface in a tube is called the **meniscus**.

> **The contact angle, $\theta$, is the angle between the wall and the surface of the liquid, measured inside the liquid.**

It is about 0° for water on clean glass, and about 140° for mercury on glass. Below 90° the liquid wets the wall.

![Water curves up at a glass wall with a small angle, and mercury curves down with a big one.](images/ten-angle.svg)

## Capillarity
<!-- bite: 97a23266-550e-4d7a-b7e9-d14e884129e5 -->

Dip the corner of a tissue in tea. The tea climbs up by itself, against its own weight.

> **Capillarity, also known as capillary action, is the rise or fall of a liquid in a narrow tube because of surface tension.**

*Capillary* means "as thin as a hair". It is how kerosene climbs a wick, how a towel dries you, and how water creeps up a wall from wet ground. Builders put a waterproof sheet in the wall to stop it.

![Three tubes in water: the thinner the tube, the higher the water. In mercury the level falls.](images/ten-tubes.svg)

## How high does it climb?
<!-- bite: 7cb5977b-aacf-4fb1-8324-da0d78f8f3a0 -->

The surface pulls up all round the edge of the tube, along $2\pi r$. Only the upright part counts: $\gamma\cos\theta$. The liquid stops when this pull carries the weight of the column.

$$\begin{aligned}
\text{pull up} &= \text{weight of the column} &&\text{put both in} \\
\gamma \times 2\pi r \times \cos\theta &= \rho \times \pi r^2h \times g &&\text{divide both sides by πr} \\
2\gamma\cos\theta &= \rho rhg &&\text{divide both sides by ρrg} \\
h &= \mathbf{\frac{2\gamma\cos\theta}{\rho gr}}
\end{aligned}$$

$r$ is on the bottom, so a tube of half the width lifts the liquid twice as high.

![The pull round the edge of the tube holds up a column of height h.](images/ten-rise.svg)

## Worked example 3: water in a glass tube
<!-- bite: 5d6b63db-1336-4345-9f35-907405e7651d -->

**A clean glass tube has a radius of 0.50 mm. How high does water rise in it? ($\gamma = 0.072$ N/m, $\theta = 0°$.)**

$$\begin{aligned}
h &= \frac{2\gamma\cos\theta}{\rho gr} &&\text{put the values in} \\
&= \frac{2 \times 0.072 \times 1}{1000 \times 9.8 \times 0.50 \times 10^{-3}} &&\text{work out top and bottom} \\
&= \frac{0.144}{4.9} &&\text{divide} \\
&= \mathbf{0.029 \text{ m}}
\end{aligned}$$

That is 2.9 cm.

![The water stands 2.9 cm high in the tube.](images/ten-ex3.svg)

## Worked example 4: mercury in the same tube
<!-- bite: 031fb370-71cc-4a5f-b819-496d804a558c -->

**Mercury has $\gamma = 0.465$ N/m, $\theta = 140°$ and $\rho = 13\,600$ kg/m³. What does it do in that tube?**

$$\begin{aligned}
h &= \frac{2\gamma\cos\theta}{\rho gr} &&\text{put the values in} \\
&= \frac{2 \times 0.465 \times (-0.766)}{13\,600 \times 9.8 \times 0.50 \times 10^{-3}} &&\text{work out top and bottom} \\
&= \frac{-0.712}{66.6} &&\text{divide} \\
&= \mathbf{-0.011 \text{ m}}
\end{aligned}$$

The minus sign means **down**: the mercury stands 1.1 cm **below** the level outside. The cosine of an angle above 90° is negative, so the formula does this for you.

![The mercury in the tube stands 1.1 cm below the level outside.](images/ten-ex4.svg)

## The pressure inside a drop
<!-- bite: 53b74cfe-5b22-40b4-bf62-935e02f8efd0 -->

The skin squeezes what is inside. So the pressure in a drop is higher than outside. Cut a drop in half in your mind. The skin pulls along the rim, $2\pi r$, and the extra pressure pushes on the circle, $\pi r^2$:

$$\begin{aligned}
\Delta p \times \pi r^2 &= \gamma \times 2\pi r &&\text{divide both sides by πr²} \\
\Delta p &= \mathbf{\frac{2\gamma}{r}}
\end{aligned}$$

A **soap bubble** has two surfaces, one inside and one outside, so it squeezes twice as hard:

$$\Delta p = \frac{4\gamma}{r}$$

A smaller bubble has a **higher** pressure inside. That is why the first puff into a balloon is the hardest.

![Half a drop: the skin pulls along the rim, and the pressure pushes on the circle.](images/ten-drop.svg)

## Worked example 5: a raindrop and a soap bubble
<!-- bite: 72055699-3192-4b71-9862-6651e4d8cfef -->

**Find the extra pressure (a) in a water drop of radius 1.0 mm ($\gamma = 0.072$ N/m), and (b) in a soap bubble of radius 2.0 cm ($\gamma = 0.030$ N/m).**

(a)

$$\begin{aligned}
\Delta p &= \frac{2\gamma}{r} &&\text{put the values in} \\
&= \frac{2 \times 0.072}{1.0 \times 10^{-3}} &&\text{divide} \\
&= \mathbf{144 \text{ Pa}}
\end{aligned}$$

(b)

$$\begin{aligned}
\Delta p &= \frac{4\gamma}{r} &&\text{put the values in} \\
&= \frac{4 \times 0.030}{0.020} &&\text{divide} \\
&= \mathbf{6.0 \text{ Pa}}
\end{aligned}$$

![A tiny drop with 144 Pa and a big bubble with 6 Pa.](images/ten-ex5.svg)

## Energy in a surface
<!-- bite: b2a093dc-a3a2-4535-a950-c1664ab36272 -->

To make more surface, you must drag molecules up from inside, and that takes work.

$$W = \gamma \times \text{new area}$$

So you may also read $\gamma$ as the energy of each square metre of surface, in J/m². That is the same unit as N/m.

## Worked example 6: blowing a bubble
<!-- bite: 474eb6ed-e1e5-400d-9115-0af4dd213163 -->

**How much work does it take to blow a soap bubble of radius 5.0 cm? ($\gamma = 0.030$ N/m.)**

A ball has a surface of $4\pi r^2$, and a bubble has two of them.

$$\begin{aligned}
W &= \gamma \times 2 \times 4\pi r^2 &&\text{put the values in} \\
&= 0.030 \times 8\pi \times 0.050^2 &&\text{multiply} \\
&= \mathbf{1.9 \times 10^{-3} \text{ J}}
\end{aligned}$$

![The bubble with its two surfaces, and 1.9 mJ of work.](images/ten-ex6.svg)

## Common pitfalls
<!-- bite: 56b74496-d5ae-42a5-b666-8f75db237f4f -->

- **Forgetting the second surface** of a film or a bubble.
- **Using the diameter for $r$.**
- **Saying that the needle floats.** Floating is upthrust. The needle is held by the skin.
- **Dropping the minus sign** for mercury.
- **Mixing up cohesion and adhesion.** *Co-* means "together", as in co-workers of one company.

## Check your understanding
<!-- bite: 6dd1c4ec-3158-49d8-b22e-d7ecdb2457e2 -->

1. <!-- q: mcq id="01878a19" -->
   Small drops of water are round because

   - [ ] the air presses them into shape
   - [x] a ball has the smallest surface for its volume
   - [ ] water is incompressible
   - [ ] gravity pulls them evenly

   <details><summary>Answer</summary>

   The surface shrinks as far as it can.

   </details>

2. <!-- q: mcq id="a601f38c" -->
   Water wets clean glass because

   - [x] adhesion is stronger than cohesion
   - [ ] cohesion is stronger than adhesion
   - [ ] its contact angle is above 90°
   - [ ] glass is lighter than water

   <details><summary>Answer</summary>

   The glass pulls the water molecules more than they pull one another.

   </details>

3. <!-- q: mcq id="8c5303ba" -->
   A second tube has half the radius of the first. Water in it rises

   - [ ] half as high
   - [ ] to the same height
   - [x] twice as high
   - [ ] four times as high

   <details><summary>Answer</summary>

   $h$ goes with $\frac1r$.

   </details>

4. <!-- q: gap id="1cab3dbd" answers="weaker;soap" -->
   Heat makes surface tension ___. Adding ___ to water does the same, and helps it get into cloth.

   <details><summary>Answer</summary>

   This is why we wash with warm water and detergent.

   </details>

5. <!-- q: open id="66940ac2" -->
   Why does a tent that keeps out the rain start to leak where you touch its inside?

   <details><summary>Answer</summary>

   Surface tension stops the water from going through the tiny holes. Your finger gives the water something to stick to, so adhesion pulls it through, and it goes on leaking there.

   </details>

## Check your understanding: worked problems
<!-- bite: e3533139-45e2-4aad-9603-a6ed23ecf7a4 -->

1. <!-- q: exact id="043971c3" answer="0.004" -->
   A soap film with $\gamma = 0.025$ N/m pulls on a wire 8.0 cm long. Find the force in newtons.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   F &= \gamma \times 2L &&\text{put the values in} \\
   &= 0.025 \times 2 \times 0.080 &&\text{multiply} \\
   &= \mathbf{4.0 \times 10^{-3} \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="5f6c4248" answer="0.31" sigfigs="2" -->
   Water ($\gamma = 0.072$ N/m, $\theta = 0°$) rises 4.8 cm in a tube. Find the radius of the tube in mm.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   h &= \frac{2\gamma\cos\theta}{\rho gr} &&\text{swap h and r} \\
   r &= \frac{2\gamma\cos\theta}{\rho gh} &&\text{put the values in} \\
   &= \frac{2 \times 0.072}{1000 \times 9.8 \times 0.048} &&\text{work it out} \\
   &= 3.1 \times 10^{-4} \text{ m} &&\text{times 1000} \\
   &= \mathbf{0.31 \text{ mm}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="f077282e" answer="288" -->
   Find the extra pressure in a water drop of radius 0.50 mm, in Pa. ($\gamma = 0.072$ N/m.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \Delta p &= \frac{2\gamma}{r} &&\text{put the values in} \\
   &= \frac{2 \times 0.072}{0.50 \times 10^{-3}} &&\text{divide} \\
   &= \mathbf{288 \text{ Pa}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="8e5e7cca" answer="0.00012" -->
   A soap film ($\gamma = 0.030$ N/m) is pulled out, and each of its faces grows by 20 cm². Find the work in joules.

   <details><summary>Answer</summary>

   20 cm² is 0.0020 m².

   $$\begin{aligned}
   W &= \gamma \times 2 \times \text{area} &&\text{put the values in} \\
   &= 0.030 \times 2 \times 0.0020 &&\text{multiply} \\
   &= \mathbf{1.2 \times 10^{-4} \text{ J}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 134a4a83-4162-4381-adf1-b0a3a2e96e09 -->

1. <!-- card: id="24a369e8" --> What is surface tension?

   <details><summary>Answer</summary>

   The force along the surface of a liquid on each metre of a line in it: $\gamma = \frac FL$.

   </details>

2. <!-- card: id="af776a06" --> Why is there surface tension?

   <details><summary>Answer</summary>

   Molecules at the surface have no neighbours above, so they are pulled inward.

   </details>

3. <!-- card: id="e894b21f" --> Cohesion or adhesion?

   <details><summary>Answer</summary>

   Cohesion: same molecules attract. Adhesion: different molecules attract.

   </details>

4. <!-- card: id="af2fe906" --> What is capillarity?

   <details><summary>Answer</summary>

   The rise or fall of a liquid in a narrow tube because of surface tension.

   </details>

5. <!-- card: id="cd3b510c" --> Give the capillary rise.

   <details><summary>Answer</summary>

   $h = \frac{2\gamma\cos\theta}{\rho gr}$

   </details>

6. <!-- card: id="67384d4c" --> Give the extra pressure in a drop, and in a soap bubble.

   <details><summary>Answer</summary>

   $\frac{2\gamma}{r}$, and $\frac{4\gamma}{r}$ because a bubble has two surfaces.

   </details>

7. <!-- card: id="5b761bc4" --> What is the contact angle?

   <details><summary>Answer</summary>

   The angle between the wall and the liquid's surface, measured inside the liquid.

   </details>

8. <!-- card: id="90057e08" --> Why does mercury go down in a glass tube?

   <details><summary>Answer</summary>

   Cohesion wins: its contact angle is above 90°, so $\cos\theta$ is negative.

   </details>

## Before moving on
<!-- bite: bbc3cd02-7e51-4e35-bdee-77ef6204e8e9 -->

You are done when you can, with the lesson closed:

- [ ] Derive the capillary rise from the pull and the weight.
- [ ] Explain a drop, a wick and a bead of mercury with cohesion and adhesion.
- [ ] Put a needle on water, and then add one drop of soap. Say why it sinks.

Molecules of a liquid hold on to one another at the surface. They also hold on when the layers slide past one another. Honey does it far more than water. **Next:** [[physics/30-viscosity|Viscosity]].

## Related
<!-- bite: cb5b4e0c-32bc-4258-b8dc-695cc7c018b1 -->

- [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]]: the pressure under the column
- [[fluid-mechanics/index|Fluid Mechanics]]: where surface tension matters in engineering

## About this lesson
<!-- bite: ff921768-8e61-4b84-a84b-2fedea94094a -->

**Level:** Foundation. **Covers:** surface tension, cohesion, adhesion, contact angle, capillary rise and fall, excess pressure in drops and bubbles, and surface energy. The needle on water hasn't been tried by us yet. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
