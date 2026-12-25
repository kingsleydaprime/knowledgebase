---
id: 51f2b30e-d191-4498-ba23-261d7d3a237b
---

# Moments and Products of Inertia

**How hard a thing is to spin depends less on how heavy it is than on how far its mass sits from the line it spins about.**

## Before you start
<!-- bite: 3bbe915b-2bac-4e90-a953-f0d3ce27c640 -->

- You have seen the moment of inertia of a rod and of a flat shape: [[statics/07-moments-of-inertia|Moments of Inertia]].
- You can work out a simple integral with limits: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].

**What you will be able to do after this lesson:**

1. Find the moment of inertia of a few masses, and of a rod and a disc.
2. Move the axis with the parallel axis theorem.
3. Use the perpendicular axis theorem for flat bodies.
4. Add up the parts of a wheel.
5. Say what a product of inertia is, and why a wheel wobbles.

## What a moment of inertia is
<!-- bite: 21616e67-0d18-4278-8066-abf5b5addb9f -->

Hold a broom by its middle and twist it. Easy. Now hold it by the end and swing it. It fights you. It is the same broom, with the same mass.

> **The moment of inertia of a body about an axis is the sum of each piece of mass times the square of its distance from the axis: $I = \sum mr^2$.**

- **Inertia** means "not wanting to change". Mass resists being pushed faster. $I$ resists being **spun** faster.
- An **axis** is the line that a body turns about.
- $r$ is the **shortest** distance from the axis.
- The unit is **kg m²**.

![A broom twisted about its middle and about its end. The mass is further from the axis in the second.](images/moi-broom.svg)

## Why the distance is squared
<!-- bite: 7a216957-ade1-4d25-8415-46eb33d4436e -->

Put the same 1 kg at 1 m, 2 m and 3 m from the axis. $I$ is 1, 4 and 9 kg m².

![Bars of 1, 4 and 9 for a kilogram at 1, 2 and 3 metres.](images/moi-square.svg)

One factor of $r$ is there because a far piece must **move faster**. The other is there because the far piece is pushed with a **longer arm**. So double the distance, and it is four times as stubborn.

## Worked example 1: four balls on a frame
<!-- bite: 657fe3e1-0968-4850-8756-467c04481bf5 -->

**Four 2 kg balls sit at the corners of a light frame 0.6 m by 0.8 m. Find $I$ about an axis through the middle, at right angles to the frame.**

The distance of each ball from the middle is half the diagonal: $r = \frac12\sqrt{0.6^2 + 0.8^2} = 0.5$ m.

$$\begin{aligned}
I &= \sum mr^2 &&\text{four equal balls} \\
&= 4 \times mr^2 &&\text{put the values in} \\
&= 4 \times 2 \times 0.5^2 &&\text{multiply} \\
&= \mathbf{2 \text{ kg m}^2}
\end{aligned}$$

![A frame with a ball at each corner, each 0.5 m from the axis in the middle.](images/moi-ex1.svg)

## From a sum to an integral
<!-- bite: 4cd9f50f-d90c-453c-8706-45319a1a9cd5 -->

A solid body has too many pieces to count. So cut it into thin pieces, each of mass $dm$, and let the integral do the adding:

$$I = \int r^2\,dm$$

Read it: "add up $r^2$ times each small mass".

**The plan is always the same:** choose pieces whose mass is all at **one** distance $r$, write $dm$ with $r$, and integrate.

## Worked example 2: a rod about its middle
<!-- bite: 18d57b1d-6ef1-4a2d-81bb-1611dc1a0103 -->

**Find $I$ for an even rod of mass $m$ and length $l$, about its middle.**

A piece $dx$ long has the share $dm = \dfrac ml\,dx$ of the mass.

$$\begin{aligned}
I &= \int x^2\,dm &&\text{put dm in} \\
&= \frac{m}{l}\int_{-l/2}^{l/2} x^2\,dx &&\text{integrate} \\
&= \frac{m}{l}\left[\frac{x^3}{3}\right]_{-l/2}^{l/2} &&\text{put the limits in} \\
&= \frac{m}{l}\left(\frac{l^3}{24} + \frac{l^3}{24}\right) &&\text{add, and cancel l} \\
&= \boldsymbol{\frac{1}{12}ml^2}
\end{aligned}$$

![A rod with a thin piece dx at a distance x from the middle.](images/moi-ex2.svg)

## Worked example 3: a disc
<!-- bite: c0f98f3c-2a53-4518-a6fe-6a406802807c -->

**Find $I$ for an even disc of mass $m$ and radius $R$, about the axle through its centre.**

Cut it into thin rings, like an onion slice. A ring of radius $r$ and width $dr$ has area $2\pi r\,dr$, so its mass is

$$dm = m \times \frac{2\pi r\,dr}{\pi R^2} = \frac{2m}{R^2}\,r\,dr$$

$$\begin{aligned}
I &= \int r^2\,dm &&\text{put dm in} \\
&= \frac{2m}{R^2}\int_0^R r^3\,dr &&\text{integrate, and put the limits in} \\
&= \frac{2m}{R^2} \times \frac{R^4}{4} &&\text{cancel R²} \\
&= \boldsymbol{\frac12mR^2}
\end{aligned}$$

![A disc cut into thin rings, one of radius r and width dr.](images/moi-ex3.svg)

## The ones to know
<!-- bite: d52cfe7b-a144-4c7d-9d72-0d3fcd2ca7e6 -->

All of these axes pass through the centre.

| Body | Axis | $I$ |
| :--- | :--- | :-: |
| Thin ring | the axle | $mR^2$ |
| Disc or solid cylinder | the axle | $\frac12mR^2$ |
| Solid ball | a diameter | $\frac25mR^2$ |
| Hollow ball (thin) | a diameter | $\frac23mR^2$ |
| Rod | across it | $\frac{1}{12}ml^2$ |
| Flat plate $a \times b$ | at right angles to it | $\frac{1}{12}m(a^2 + b^2)$ |

![Bars of the number in front of m R squared: ring 1, hollow ball 0.67, disc 0.5, solid ball 0.4.](images/moi-table.svg)

A ring has all its mass at the edge, so it has the biggest number. Nothing with radius $R$ can beat 1.

## Moving the axis
<!-- bite: e707d85b-227a-4608-802b-ea2bd4b744a3 -->

> **The parallel axis theorem: $I = I_G + md^2$. $I_G$ is the moment of inertia about an axis through the centre of mass, and $d$ is the distance to a parallel axis.**

**Parallel** lines keep the same distance between them. The axis through $G$ always gives the **smallest** $I$; every step away adds $md^2$.

![A body with an axis through its centre of mass G, and a second axis at a distance d.](images/moi-par.svg)

## Worked example 4: swing it by the end, hang it by the rim
<!-- bite: 928485a5-c4b0-4c9e-9073-e65cb74f5204 -->

**Find $I$ for (a) a rod about its end, (b) a disc about an axis through its rim, parallel to the axle.**

(a) $d = \frac l2$:

$$\begin{aligned}
I &= I_G + md^2 &&\text{put the rod's values in} \\
&= \frac{1}{12}ml^2 + m\left(\frac l2\right)^2 &&\text{square} \\
&= \frac{1}{12}ml^2 + \frac{3}{12}ml^2 &&\text{add} \\
&= \boldsymbol{\frac13ml^2}
\end{aligned}$$

(b) $d = R$:

$$\begin{aligned}
I &= I_G + md^2 &&\text{put the disc's values in} \\
&= \frac12mR^2 + mR^2 &&\text{add} \\
&= \boldsymbol{\frac32mR^2}
\end{aligned}$$

![A rod about its end, and a disc hung from a nail at its rim.](images/moi-ex4.svg)

The end of the rod is **four** times as stubborn as its middle. The broom told you so.

## Flat bodies: the perpendicular axis theorem
<!-- bite: d7647cf6-2a49-4b30-b183-d40c20835fd2 -->

> **The perpendicular axis theorem: for a flat body in the $xy$ plane, $I_z = I_x + I_y$.**

**Perpendicular** means at right angles. $I_z$ is about the line that sticks out of the page.

Why? For each piece, $r^2 = x^2 + y^2$. That is only Pythagoras.

**Use it for thin, flat bodies only.** A ball isn't flat.

![A flat plate with the x and y axes in it, and the z axis standing up from it.](images/moi-perp.svg)

## Worked example 5: spin a coin
<!-- bite: 046fd477-a3e9-4126-ab87-ecd34c18fa59 -->

**Find $I$ of a disc about a diameter, as when you spin a coin on a table.**

A disc looks the same from every side, so $I_x = I_y$.

$$\begin{aligned}
I_z &= I_x + I_y &&\text{the two are equal} \\
&= 2I_x &&\text{make I_x the subject} \\
I_x &= \frac{I_z}{2} &&\text{put the disc's I_z in} \\
&= \frac12 \times \frac12mR^2 &&\text{multiply} \\
&= \boldsymbol{\frac14mR^2}
\end{aligned}$$

![A coin spinning on its edge about a diameter.](images/moi-ex5.svg)

## Worked example 6: a bicycle wheel
<!-- bite: dc62de62-9aeb-488a-9c7f-374c415c2ce1 -->

**A wheel has a rim of 3 kg and radius 0.3 m, and six spokes, each 0.1 kg and 0.3 m long. Find $I$ about the axle.**

Moments of inertia about the **same axis** simply add.

$$\begin{aligned}
I &= I_{\text{rim}} + I_{\text{spokes}} &&\text{a ring, and six rods about their ends} \\
&= MR^2 + 6 \times \frac13ml^2 &&\text{put the values in} \\
&= 3 \times 0.3^2 + 6 \times \frac13 \times 0.1 \times 0.3^2 &&\text{multiply} \\
&= 0.27 + 0.018 &&\text{add} \\
&= \mathbf{0.288 \text{ kg m}^2}
\end{aligned}$$

![A wheel with a rim and six spokes. The rim gives almost all of I.](images/moi-ex6.svg)

The spokes are a sixth of the mass, but they give only 6% of $I$, because they are mostly near the axle.

## The radius of gyration
<!-- bite: 18a49f0e-574c-411b-a0d1-5d21a601859e -->

> **The radius of gyration $k$ of a body is the distance at which all its mass could be put without changing $I$: $I = mk^2$.**

For the wheel, $m = 3.6$ kg:

$$\begin{aligned}
I &= mk^2 &&\text{make k the subject} \\
k &= \sqrt{\frac Im} &&\text{put the values in} \\
&= \sqrt{\frac{0.288}{3.6}} &&\text{divide, and take the root} \\
&= \mathbf{0.283 \text{ m}}
\end{aligned}$$

![The wheel beside a thin ring of radius 0.283 m with the same I.](images/moi-gyr.svg)

It is just inside the rim, which is where the mass is.

## Products of inertia
<!-- bite: 30988d5c-92aa-4418-b0a7-bc47fb20fe52 -->

> **The product of inertia $I_{xy}$ of a body is the sum of each piece of mass times its $x$ times its $y$: $I_{xy} = \sum mxy$.**

$I$ asks: how **far** is the mass? $I_{xy}$ asks: how **lopsided** is it?

- $xy$ is **plus** in the first and third quarters, and **minus** in the other two.
- If one side is the mirror image of the other, each plus meets a minus, and $I_{xy} = 0$.

![Four quarters of the plane marked plus and minus, with a mirror line.](images/moi-quart.svg)

Some books put a minus sign in the definition. Check which one your book uses.

## Worked example 7: balanced or lopsided?
<!-- bite: 58360e7d-afe2-429d-addb-d1fb03e3eeb1 -->

**Two 2 kg balls are at (a) $(3, 1)$ and $(-3, 1)$, (b) $(3, 1)$ and $(-3, -1)$, in metres. Find $I_{xy}$.**

(a)

$$\begin{aligned}
I_{xy} &= \sum mxy &&\text{put the values in} \\
&= 2(3)(1) + 2(-3)(1) &&\text{multiply, and add} \\
&= \mathbf{0}
\end{aligned}$$

(b)

$$\begin{aligned}
I_{xy} &= \sum mxy &&\text{put the values in} \\
&= 2(3)(1) + 2(-3)(-1) &&\text{multiply, and add} \\
&= \mathbf{12 \text{ kg m}^2}
\end{aligned}$$

![Left, two balls that mirror each other about the y axis. Right, two balls on a slanted line.](images/moi-ex7.svg)

Spin (b) about the $y$ axis and it **shakes**, although its centre of mass is on the axis. This is why a mechanic clips small weights to a car wheel: to make the products of inertia zero.

## Common pitfalls
<!-- bite: cf55b5b4-a1ac-47aa-a93e-c722c5792f71 -->

- **Starting the parallel axis theorem from the wrong axis.** One of the two axes **must** pass through $G$. To go from the end of a rod to another point, go through $G$ first.
- **Using the perpendicular axis theorem on a ball.** Flat bodies only.
- **Adding $I$ about different axes.** Move them to one axis first.
- **$I$ can't be negative; $I_{xy}$ can.**

## Check your understanding
<!-- bite: 6c1fc2d1-dbfa-40d8-8711-f26c2b9100bd -->

1. <!-- q: mcq id="204ec1d3" -->
   A ring and a disc have the same mass and radius. Which is harder to spin about its axle?

   - [x] the ring
   - [ ] the disc
   - [ ] they are the same
   - [ ] it depends on the speed

   <details><summary>Answer</summary>

   All the ring's mass is at the edge: $mR^2$ against $\frac12mR^2$.

   </details>

2. <!-- q: mcq id="0fc00314" -->
   A mass is moved to three times its distance from the axis. Its moment of inertia becomes

   - [ ] 3 times
   - [ ] 6 times
   - [x] 9 times
   - [ ] the same

   <details><summary>Answer</summary>

   $I$ grows as $r^2$, and $3^2 = 9$.

   </details>

3. <!-- q: mcq id="3a278eb3" -->
   For which body does $I_z = I_x + I_y$ hold?

   - [ ] a football
   - [ ] a brick
   - [x] a thin sheet of tin
   - [ ] a long cylinder

   <details><summary>Answer</summary>

   The theorem is for flat bodies only.

   </details>

4. <!-- q: gap id="8f566731" answers="centre of mass|center of mass;zero|0" -->
   $I$ is smallest about an axis through the ___. A body that is its own mirror image about the $y$ axis has $I_{xy}$ equal to ___.

   <details><summary>Answer</summary>

   Every step away adds $md^2$; and each plus meets a minus.

   </details>

5. <!-- q: open id="f7cd3046" -->
   Why does a wheel whose centre of mass is on the axle sometimes still shake?

   <details><summary>Answer</summary>

   Its products of inertia aren't zero: heavy spots sit on opposite sides at opposite ends, so the wheel is lopsided although it balances when still.

   </details>

## Check your understanding: worked problems
<!-- bite: 866eccc8-22c1-47fa-bac8-a57e4fb0842b -->

1. <!-- q: open id="cbf3bb85" -->
   Masses of 1 kg, 2 kg and 3 kg are at 2 m, 1 m and 0.5 m from an axis. Find $I$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I &= \sum mr^2 &&\text{put the values in} \\
   &= 1(2^2) + 2(1^2) + 3(0.5^2) &&\text{multiply} \\
   &= 4 + 2 + 0.75 &&\text{add} \\
   &= \mathbf{6.75 \text{ kg m}^2}
   \end{aligned}$$

   </details>

2. <!-- q: open id="077a327a" -->
   A solid ball of 5 kg and radius 0.1 m turns about a line that just touches it. Find $I$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I &= I_G + md^2 &&\text{put the ball's values in} \\
   &= \frac25 \times 5 \times 0.1^2 + 5 \times 0.1^2 &&\text{multiply} \\
   &= 0.02 + 0.05 &&\text{add} \\
   &= \mathbf{0.07 \text{ kg m}^2}
   \end{aligned}$$

   </details>

3. <!-- q: open id="57cd1f9d" -->
   A door is 0.9 m wide and has a mass of 20 kg. It is like a rod that turns about its end. Find $I$ about the hinges, and the radius of gyration.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I &= \frac13ml^2 &&\text{put the values in} \\
   &= \frac13 \times 20 \times 0.9^2 &&\text{multiply} \\
   &= \mathbf{5.4 \text{ kg m}^2}
   \end{aligned}$$

   $$\begin{aligned}
   k &= \sqrt{\frac Im} &&\text{put the values in} \\
   &= \sqrt{\frac{5.4}{20}} &&\text{divide, and take the root} \\
   &= \mathbf{0.52 \text{ m}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="d11eb33d" -->
   A thin plate is 0.4 m by 0.3 m and has a mass of 6 kg. Find $I$ about an axis through its centre, at right angles to it.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I &= \frac{1}{12}m(a^2 + b^2) &&\text{put the values in} \\
   &= \frac{1}{12} \times 6 \times (0.16 + 0.09) &&\text{multiply} \\
   &= \mathbf{0.125 \text{ kg m}^2}
   \end{aligned}$$

   </details>

5. <!-- q: open id="ef173f17" -->
   Masses of 1 kg at $(2, 3)$, 2 kg at $(-1, 2)$ and 4 kg at $(1, -1)$ lie in a plane, in metres. Find $I_{xy}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I_{xy} &= \sum mxy &&\text{put the values in} \\
   &= 1(2)(3) + 2(-1)(2) + 4(1)(-1) &&\text{multiply} \\
   &= 6 - 4 - 4 &&\text{add} \\
   &= \mathbf{-2 \text{ kg m}^2}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: cb4c3ef2-5d62-4fa7-9182-82b7a14889ed -->

1. <!-- card: id="6c003775" --> Define the moment of inertia.

   <details><summary>Answer</summary>

   The sum of each piece of mass times the square of its distance from the axis: $I = \sum mr^2$.

   </details>

2. <!-- card: id="8a198959" --> State the parallel axis theorem.

   <details><summary>Answer</summary>

   $I = I_G + md^2$, with $I_G$ about an axis through the centre of mass.

   </details>

3. <!-- card: id="3deb2b65" --> State the perpendicular axis theorem.

   <details><summary>Answer</summary>

   For a flat body, $I_z = I_x + I_y$.

   </details>

4. <!-- card: id="b6dcaafd" --> $I$ of a disc about its axle?

   <details><summary>Answer</summary>

   $\frac12mR^2$.

   </details>

5. <!-- card: id="ffe30012" --> $I$ of a solid ball about a diameter?

   <details><summary>Answer</summary>

   $\frac25mR^2$.

   </details>

6. <!-- card: id="325c8f22" --> $I$ of a rod about its middle, and about its end?

   <details><summary>Answer</summary>

   $\frac{1}{12}ml^2$ and $\frac13ml^2$.

   </details>

7. <!-- card: id="721dd3b0" --> Define the radius of gyration.

   <details><summary>Answer</summary>

   The distance $k$ at which all the mass could be put without changing $I$: $I = mk^2$.

   </details>

8. <!-- card: id="16aff26d" --> What does a product of inertia measure?

   <details><summary>Answer</summary>

   How lopsided the mass is about two axes: $I_{xy} = \sum mxy$.

   </details>

## Before moving on
<!-- bite: 8de8e5c5-1601-44b8-9da7-51f5882effcd -->

You are done when you can, with the lesson closed:

- [ ] Show that a rod about its middle has $\frac{1}{12}ml^2$.
- [ ] Get from there to the end of the rod in two lines.
- [ ] Say why the wheel of a car needs small weights.

You know how stubborn a body is about each axis. Now spin it, and see what it carries. **Next:** [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]]. (To put all the moments and products into one box first, see [[rigid-body-dynamics/09-the-inertia-tensor|The Inertia Tensor]], coming soon. It isn't needed for what follows.)

## Related
<!-- bite: 97883a4a-1cf4-4200-8053-5cbcf1333d8e -->

- [[statics/07-moments-of-inertia|Moments of Inertia]]: the same idea for the area of a beam

## About this lesson
<!-- bite: 9bc068a4-9bd5-4ef8-9eac-d1dd283f2ac4 -->

**Level:** Foundation. **Covers:** moments of inertia by sums and integrals, the two axis theorems, bodies made of parts, the radius of gyration and products of inertia. Every answer is checked by adding up thousands of small pieces, and every picture drawn, by `scripts/diagrams/physics_101.py`.
