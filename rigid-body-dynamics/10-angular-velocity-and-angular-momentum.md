---
id: fdbc077f-7b9d-4b5b-9b14-44fbdf47c00b
---

# Angular Velocity and Angular Momentum

**A spinning thing carries a kind of motion that it can't lose by itself, and that is why a skater speeds up just by folding their arms.**

## Before you start
<!-- bite: d08e84c3-233b-4888-addf-fe8f5c646219 -->

- You can find a moment of inertia: [[rigid-body-dynamics/08-moments-and-products-of-inertia|Moments and Products of Inertia]].
- You can work out a cross product: [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].
- You know what momentum is, and when it is conserved: [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]].

**What you will be able to do after this lesson:**

1. Write a spin as a vector, and find the velocity of any point.
2. Find the torque of a force.
3. Find the angular momentum of a particle and of a body.
4. Use the conservation of angular momentum.

## What angular velocity is
<!-- bite: 71b91383-b69c-4a19-9e82-fb5c093da68c -->

A door swings, a fan turns, the Earth spins. How do we say how fast, and about which line, and which way round? One arrow says it all.

> **The angular velocity $\boldsymbol\omega$ of a body is a vector along the axis it turns about. Its length is the angle turned per second, in rad/s.**

- One full turn is $2\pi$ radians, so $n$ turns a minute (rpm) is $\omega = \dfrac{2\pi n}{60}$.
- $\omega$ is the Greek letter *omega*.

## Which way the arrow points
<!-- bite: 9f0d6644-7d48-4767-916a-02ed38111614 -->

**The right-hand rule** gives the direction of $\boldsymbol\omega$. Curl the fingers of your **right** hand the way the body turns. Your thumb points along $\boldsymbol\omega$.

![A right hand curled round an axis: the fingers follow the spin and the thumb gives omega.](images/ang-hand.svg)

Try it on the lid of a bottle. To open it you turn anticlockwise, and your thumb points up, the way the lid goes.

## The velocity of a point
<!-- bite: 85562d5a-c71d-429a-bc00-14404910e107 -->

> **A point at $\mathbf r$ from the axis has the velocity $\mathbf v = \boldsymbol\omega \times \mathbf r$.**

$\mathbf r$ is measured from any point on the axis. The cross product is at right angles to both arrows, so $\mathbf v$ points **round** the circle. Its size is $\omega$ times the distance from the axis.

![A turning disc with r from the centre and v at right angles to it, longer further out.](images/ang-v.svg)

## Worked example 1: a point on a turntable
<!-- bite: a98449f2-b0c6-4b55-8236-c122c91419c3 -->

**A turntable has $\boldsymbol\omega = (0, 0, 3)$ rad/s. Find the velocity and speed of the point $\mathbf r = (2, 1, 0)$ m.**

$$\begin{aligned}
\mathbf v &= \boldsymbol\omega \times \mathbf r &&\text{put the vectors in} \\
&= (0, 0, 3) \times (2, 1, 0) &&\text{cover and cross} \\
&= (0 \times 0 - 3 \times 1,\ 3 \times 2 - 0 \times 0,\ 0 \times 1 - 0 \times 2) &&\text{work out each part} \\
&= \mathbf{(-3, 6, 0) \text{ m/s}}
\end{aligned}$$

The speed is $\sqrt{9 + 36} = \mathbf{6.71}$ m/s.

**Check:** $\mathbf v \cdot \mathbf r = -6 + 6 = 0$, so $\mathbf v$ is at right angles to $\mathbf r$.

![The point (2, 1) with its velocity arrow, at right angles to r.](images/ang-ex1.svg)

## Torque: the push that turns
<!-- bite: e5071a08-971c-42ef-840b-5a015e3fd783 -->

> **The torque, or moment, of a force about a point is $\boldsymbol\tau = \mathbf r \times \mathbf F$. Its size is $\tau = rF\sin\theta$.**

- $\mathbf r$ goes from the point to where the force acts.
- $\theta$ is the angle between $\mathbf r$ and $\mathbf F$.
- The unit is N m. $\tau$ is the Greek letter *tau*.

Push a door at its handle, at right angles, and it opens. Push at the hinge, or push along the door, and you only look foolish. The first has $r = 0$, and the second has $\sin\theta = 0$.

![A door from above with three pushes: at the handle, at the hinge and along the door.](images/ang-door.svg)

## Worked example 2: a stubborn nut
<!-- bite: aa6d2905-05d6-4332-8310-295c11cadbcf -->

**A mechanic pulls with 80 N at the end of a 0.25 m spanner, at 60° to it. Find the torque.**

$$\begin{aligned}
\tau &= rF\sin\theta &&\text{put the values in} \\
&= 0.25 \times 80 \times \sin 60° &&\text{multiply} \\
&= 20 \times 0.866 &&\text{multiply} \\
&= \mathbf{17.3 \text{ N m}}
\end{aligned}$$

At 90° it would be the full 20 N m.

![A spanner on a nut with an 80 N pull at 60 degrees.](images/ang-ex2.svg)

## What angular momentum is
<!-- bite: 0b919b14-a0b0-43c0-b303-6d9bb5d8c150 -->

> **The angular momentum of a particle about a point is $\mathbf L = \mathbf r \times m\mathbf v$.**

Momentum $m\mathbf v$ says how hard it is to stop something that **moves**. $\mathbf L$ says how hard it is to stop something that goes **round**. The unit is kg m²/s.

Even a body on a straight line has angular momentum about a point at the side. A bird that flies past you makes you turn your head.

![A bird flying past a person on a straight line, with r from the person to the bird.](images/ang-bird.svg)

## Worked example 3: the bird
<!-- bite: 43775e39-58d6-4b62-977a-f5021e82bdc5 -->

**A 2 kg bird is at $(3, 4)$ m from you and flies at $(5, 0)$ m/s. Find its angular momentum about you.**

In a plane, only the third part of the cross product is left: $L = m(xv_y - yv_x)$.

$$\begin{aligned}
L &= m(xv_y - yv_x) &&\text{put the values in} \\
&= 2(3 \times 0 - 4 \times 5) &&\text{work out the bracket} \\
&= 2 \times (-20) &&\text{multiply} \\
&= \mathbf{-40 \text{ kg m}^2\text{/s}}
\end{aligned}$$

The minus sign means **clockwise**.

![The bird at (3, 4) moving to the right: it goes clockwise about the origin.](images/ang-ex3.svg)

## A whole body: L = Iω
<!-- bite: a93257f6-41a7-4cf5-9861-5258251b64f9 -->

Take a body that turns about a line of symmetry. A piece at distance $r$ has the speed $r\omega$, so it carries $r \times m(r\omega) = mr^2\omega$. Add up all the pieces:

$$\begin{aligned}
L &= \sum mr^2\omega &&\text{ω is the same for every piece} \\
&= \left(\sum mr^2\right)\omega &&\text{the bracket is I} \\
&= \boldsymbol{I\omega}
\end{aligned}$$

![A disc of many pieces, each one carrying m r squared omega.](images/ang-body.svg)

It is $mv$ in other clothes: $I$ takes the place of $m$, and $\omega$ the place of $v$.

## Worked example 4: a flywheel
<!-- bite: db29914b-379f-4014-89a9-d5388545a0e2 -->

**A flywheel is a 20 kg disc of radius 0.3 m. It spins at 600 rpm. Find its angular momentum.**

$$\begin{aligned}
I &= \frac12mR^2 &&\text{put the values in} \\
&= \frac12 \times 20 \times 0.3^2 &&\text{multiply} \\
&= 0.9 \text{ kg m}^2
\end{aligned}$$

$$\begin{aligned}
\omega &= \frac{2\pi n}{60} &&\text{put n = 600 in} \\
&= \frac{2\pi \times 600}{60} &&\text{divide, and multiply} \\
&= 62.8 \text{ rad/s}
\end{aligned}$$

$$\begin{aligned}
L &= I\omega &&\text{put both in} \\
&= 0.9 \times 62.8 &&\text{multiply} \\
&= \mathbf{56.5 \text{ kg m}^2\text{/s}}
\end{aligned}$$

![A flywheel spinning at 600 rpm, with its angular momentum along the axle.](images/ang-ex4.svg)

## What changes it
<!-- bite: 740ac23a-8e6a-4a96-a783-c21dfcba1c98 -->

> **The torque on a body equals the rate of change of its angular momentum: $\boldsymbol\tau = \dfrac{d\mathbf L}{dt}$.**

This is Newton's second law for turning. If $I$ stays the same, it says $\tau = I\alpha$, where $\alpha$ is the angular acceleration.

**Which steady torque stops the flywheel of example 4 in 10 s?**

$$\begin{aligned}
\tau &= \frac{\text{change in } L}{t} &&\text{put the values in} \\
&= \frac{0 - 56.5}{10} &&\text{divide} \\
&= \mathbf{-5.65 \text{ N m}}
\end{aligned}$$

The minus sign says that it acts against the spin.

![The angular momentum falls in a straight line from 56.5 to zero in 10 s.](images/ang-stop.svg)

## When nobody twists
<!-- bite: 6e612b26-55f7-4f3f-9319-24df45065b21 -->

> **The conservation of angular momentum: if no outside torque acts on a system, its angular momentum doesn't change.**

So when a body changes its shape, $I_1\omega_1 = I_2\omega_2$. Make $I$ smaller, and $\omega$ **must** grow.

![A skater with arms out, turning slowly, and with arms in, turning fast.](images/ang-skater.svg)

A cat uses the same law to land on its feet. Please don't test it.

## Worked example 5: the skater
<!-- bite: cfff80c4-de88-4a32-ba86-836d5d5e1f34 -->

**A skater turns at 2 rad/s with $I = 4.5$ kg m². They pull their arms in, and $I$ becomes 1.5 kg m². Find the new angular velocity, and the energy before and after.**

$$\begin{aligned}
I_1\omega_1 &= I_2\omega_2 &&\text{make ω₂ the subject} \\
\omega_2 &= \frac{I_1\omega_1}{I_2} &&\text{put the values in} \\
&= \frac{4.5 \times 2}{1.5} &&\text{work it out} \\
&= \mathbf{6 \text{ rad/s}}
\end{aligned}$$

The energy of turning is $\frac12I\omega^2$:

- before: $\frac12 \times 4.5 \times 2^2 = \mathbf{9}$ J
- after: $\frac12 \times 1.5 \times 6^2 = \mathbf{27}$ J

![Bars: the angular momentum stays at 9 and the energy goes from 9 to 27.](images/ang-ex5.svg)

Where did 18 J come from? From the skater's **muscles**. Arms want to fly outwards, and pulling them in is work.

## Worked example 6: a clutch
<!-- bite: 5b5e63cd-c086-4c39-9ad3-665b79c9e813 -->

**A disc with $I = 0.6$ kg m² spins at 10 rad/s. A second disc, with $I = 0.4$ kg m² and at rest, is pressed onto it. They end up turning together. Find how fast, and the energy lost.**

$$\begin{aligned}
I_1\omega_1 &= (I_1 + I_2)\omega &&\text{make ω the subject} \\
\omega &= \frac{I_1\omega_1}{I_1 + I_2} &&\text{put the values in} \\
&= \frac{0.6 \times 10}{1.0} &&\text{divide} \\
&= \mathbf{6 \text{ rad/s}}
\end{aligned}$$

Before: $\frac12 \times 0.6 \times 100 = 30$ J. After: $\frac12 \times 1.0 \times 36 = 18$ J. So $\mathbf{12}$ J became **heat**.

![One spinning disc and one still disc, and then both together at 6 rad/s.](images/ang-ex6.svg)

## When L and ω don't line up
<!-- bite: f2a7164e-8cb9-4cb3-b99a-d71a84034f70 -->

For a wheel on its axle, $\mathbf L$ lies along $\boldsymbol\omega$. For a **lopsided** body it doesn't.

**A dumb-bell: 1 kg balls at $(0.3, 0.4, 0)$ and $(-0.3, -0.4, 0)$ m turn at 5 rad/s about the $y$ axis. Find $\mathbf L$.**

About the $y$ axis, $\mathbf L$ has two parts here, one from $I_{yy}$ and one from the product of inertia $I_{xy}$:

$$\begin{aligned}
L_y &= I_{yy}\omega &&\text{add up m times x squared} \\
&= 2 \times 1 \times 0.3^2 \times 5 &&\text{multiply} \\
&= \mathbf{0.9}
\end{aligned}$$

$$\begin{aligned}
L_x &= -I_{xy}\omega &&\text{add up m times x times y} \\
&= -2 \times 1 \times 0.3 \times 0.4 \times 5 &&\text{multiply} \\
&= \mathbf{-1.2}
\end{aligned}$$

![A slanted dumb-bell on a vertical axle, with L leaning away from omega.](images/ang-tilt.svg)

## Why a lopsided wheel shakes
<!-- bite: 33e344e0-5cf8-4cea-9436-79688583ccee -->

As a lopsided body goes round, its leaning $\mathbf L$ goes round with it. So $\mathbf L$ keeps changing, and that needs a torque from the bearings. That is the shaking you feel in a car with a badly balanced wheel.

## Common pitfalls
<!-- bite: 5f6867f0-746a-4cc9-8d30-069dd00bbd60 -->

- **Using rpm in a formula.** Change it to rad/s first.
- **The left hand.** The rule is for the right hand. Put your pen down before you try it.
- **"Energy is conserved too."** In both worked examples it changed. Only $\mathbf L$ stayed.
- **Forgetting the point.** Torque and $\mathbf L$ are **about** some point. Use the same one for both.

## Check your understanding
<!-- bite: 5eda0fbe-cff7-4355-b631-9a4f616e5394 -->

1. <!-- q: mcq id="9e898731" -->
   A fan on the ceiling turns clockwise when you look up at it from below. Which way does $\boldsymbol\omega$ point?

   - [x] up
   - [ ] down
   - [ ] north
   - [ ] round the circle

   <details><summary>Answer</summary>

   Clockwise from below is a turn whose right-hand thumb points away from you, and so up.

   </details>

2. <!-- q: mcq id="924ad612" -->
   A skater pulls in their arms. What stays the same?

   - [ ] their angular velocity
   - [ ] their energy
   - [x] their angular momentum
   - [ ] their moment of inertia

   <details><summary>Answer</summary>

   No outside torque acts, so $L$ is conserved.

   </details>

3. <!-- q: mcq id="de0ccf42" -->
   Where should you push a door to open it most easily?

   - [ ] near the hinge, at right angles
   - [x] at the handle, at right angles
   - [ ] at the handle, along the door
   - [ ] it doesn't matter

   <details><summary>Answer</summary>

   $\tau = rF\sin\theta$ is biggest with a big $r$ and $\theta = 90°$.

   </details>

4. <!-- q: gap id="29e41bc0" answers="torque;angular momentum" -->
   The ___ on a body equals the rate of change of its ___.

   <details><summary>Answer</summary>

   $\boldsymbol\tau$ is the torque, and $\mathbf L$ the angular momentum.

   </details>

5. <!-- q: open id="8a95b85f" -->
   A diver curls up in the air and spins faster. Explain.

   <details><summary>Answer</summary>

   The weight acts through the centre of mass, so it has no torque about it, and $L = I\omega$ stays the same. Curling up brings the mass nearer to the axis and makes $I$ smaller, so $\omega$ grows.

   </details>

## Check your understanding: worked problems
<!-- bite: 30070dc7-8722-46c5-a4b0-54e5c17cd6d5 -->

1. <!-- q: open id="fd45eac9" -->
   A body has $\boldsymbol\omega = (0, 0, 2)$ rad/s. Find the velocity of the point $(1, -3, 0)$ m.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \mathbf v &= \boldsymbol\omega \times \mathbf r &&\text{put the vectors in} \\
   &= (0, 0, 2) \times (1, -3, 0) &&\text{cover and cross} \\
   &= (0 \times 0 - 2 \times (-3),\ 2 \times 1 - 0 \times 0,\ 0) &&\text{work out each part} \\
   &= \mathbf{(6, 2, 0) \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="3c636fe5" -->
   A force $(0, 50, 0)$ N acts at $(0.4, 0.1, 0)$ m. Find its torque about the origin.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \tau_z &= xF_y - yF_x &&\text{put the values in} \\
   &= 0.4 \times 50 - 0.1 \times 0 &&\text{multiply} \\
   &= \mathbf{20 \text{ N m}}
   \end{aligned}$$

   It is along $+z$, so it turns things anticlockwise.

   </details>

3. <!-- q: open id="4d31790d" -->
   A solid ball of 3 kg and radius 0.1 m spins at 300 rpm about a diameter. Find its angular momentum.

   <details><summary>Answer</summary>

   $I = \frac25mR^2 = \frac25 \times 3 \times 0.01 = 0.012$ kg m², and $\omega = \dfrac{2\pi \times 300}{60} = 31.4$ rad/s.

   $$\begin{aligned}
   L &= I\omega &&\text{put the values in} \\
   &= 0.012 \times 31.4 &&\text{multiply} \\
   &= \mathbf{0.377 \text{ kg m}^2\text{/s}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="22d5ea90" -->
   A roundabout with $I = 200$ kg m² turns at 1.5 rad/s. A 40 kg child steps on and stands 2 m from the axle. Find the new angular velocity.

   <details><summary>Answer</summary>

   The child adds $mr^2 = 40 \times 2^2 = 160$ kg m².

   $$\begin{aligned}
   I_1\omega_1 &= (I_1 + mr^2)\omega &&\text{make ω the subject} \\
   \omega &= \frac{I_1\omega_1}{I_1 + mr^2} &&\text{put the values in} \\
   &= \frac{200 \times 1.5}{360} &&\text{divide} \\
   &= \mathbf{0.833 \text{ rad/s}}
   \end{aligned}$$

   </details>

5. <!-- q: open id="7641de7c" -->
   A steady torque of 4 N m acts for 6 s on a wheel with $I = 0.8$ kg m², which starts from rest. Find its angular velocity.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   L &= \tau t &&\text{put the values in} \\
   &= 4 \times 6 &&\text{multiply} \\
   &= 24 \text{ kg m}^2\text{/s}
   \end{aligned}$$

   $$\begin{aligned}
   \omega &= \frac LI &&\text{put the values in} \\
   &= \frac{24}{0.8} &&\text{divide} \\
   &= \mathbf{30 \text{ rad/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 50b38003-4589-4aa4-b717-09748395d4b3 -->

1. <!-- card: id="6ea03f4a" --> Define angular velocity.

   <details><summary>Answer</summary>

   A vector along the axis of turning; its length is the angle turned per second, in rad/s.

   </details>

2. <!-- card: id="cf6510a8" --> State the right-hand rule.

   <details><summary>Answer</summary>

   Curl the fingers of the right hand the way the body turns, and the thumb gives the direction of $\boldsymbol\omega$.

   </details>

3. <!-- card: id="a4e892fc" --> Velocity of a point of a turning body?

   <details><summary>Answer</summary>

   $\mathbf v = \boldsymbol\omega \times \mathbf r$.

   </details>

4. <!-- card: id="33497416" --> Define torque.

   <details><summary>Answer</summary>

   $\boldsymbol\tau = \mathbf r \times \mathbf F$, of size $rF\sin\theta$.

   </details>

5. <!-- card: id="9a77b5b1" --> Define the angular momentum of a particle.

   <details><summary>Answer</summary>

   $\mathbf L = \mathbf r \times m\mathbf v$.

   </details>

6. <!-- card: id="ed12f8b4" --> Angular momentum of a body about its line of symmetry?

   <details><summary>Answer</summary>

   $L = I\omega$.

   </details>

7. <!-- card: id="955313f0" --> What does a torque do to $\mathbf L$?

   <details><summary>Answer</summary>

   It changes it: $\boldsymbol\tau = \frac{d\mathbf L}{dt}$.

   </details>

8. <!-- card: id="12332c35" --> When is angular momentum conserved?

   <details><summary>Answer</summary>

   When no outside torque acts on the system.

   </details>

## Before moving on
<!-- bite: 2b88d1d5-45f3-4cc3-bc4b-651d29b296ca -->

You are done when you can, with the lesson closed:

- [ ] Find the direction of $\boldsymbol\omega$ for a tap that you are closing.
- [ ] Find the torque on a nut.
- [ ] Explain the skater, and say where the energy comes from.

A torque along the axis changes how **fast** a thing spins. What does a torque from the **side** do? Something that looks like magic. **Next:** [[rigid-body-dynamics/15-spinning-tops-and-gyrostats|Spinning Tops and Gyrostats]].

## Related
<!-- bite: a0eda1f8-00a4-406d-9f77-97037cf8805d -->

- [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]]: why inside forces can't change $\mathbf L$
- [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]]: fans, drums and swinging rods

## About this lesson
<!-- bite: a002782c-3306-4fbe-a44d-87e97bc896a3 -->

**Level:** Foundation. **Covers:** angular velocity as a vector, torque, the angular momentum of particles and bodies, its conservation, and bodies whose $\mathbf L$ isn't along $\boldsymbol\omega$. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_101.py`.
