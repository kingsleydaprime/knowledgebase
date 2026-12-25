---
id: 4cd53b7f-36cb-434d-904d-eebffa941860
---

# Material and Spatial Time Derivatives

**A quantity such as temperature can change at one rate for a person standing still and at another for a person moving along with the flow.**

## Before you start
<!-- bite: babb89da-6224-5022-b88c-3e2f5c83e536 -->

You should have worked through [[continuum-mechanics/08-kinematics-of-deformation|08 — Kinematics of Deformation]] and [[continuum-mechanics/20-conservation-laws-for-a-control-volume|20 — Conservation Laws for a Control Volume]]. You need partial derivatives and the chain rule.

After this lesson you will be able to:

1. tell the two time derivatives apart and find each one;
2. find the acceleration in a steady flow;
3. change a velocity from the material description to the spatial one;
4. change a gradient from one description to the other;
5. find how fast $\mathbf{F}$ and $J$ change.

## What the two time derivatives are
<!-- bite: 17533882-8572-554f-ab2c-0bca706be582 -->

In lesson 20 we stood still and watched material go by. In lesson 12 we moved with it. If you both hold a thermometer, will you see the same change? Not at all.

> **The spatial (local) time derivative is the rate of change at a fixed point in space. The material time derivative is the rate of change for a fixed material particle.**

The first is written $\dfrac{\partial\theta}{\partial t}$ and the second $\dfrac{D\theta}{Dt}$, or $\dot\theta$. It is the same field and the same clock. What differs is what you hold still.

## Think of it like this
<!-- bite: 061e16ab-3f7e-5653-a66d-381d80fa663f -->

It is morning, and at home the air warms by 2 °C each hour. You drive towards a cooler town, where it gets 0.1 °C colder with each kilometre, at 60 km/h. Your friend at home sees the temperature climb. In the car you see it fall.

![Air temperature on a morning drive. At home it rises by 2 °C each hour. The road leads to a cooler place, 0.1 °C colder for each kilometre. Driving at 60 km/h the thermometer in the car falls by 4 °C each hour](images/ce-road.svg)

Where it stops matching: you chose where to drive. A bit of fluid goes where the flow takes it.

## The two descriptions
<!-- bite: fee4f491-e9bd-56a0-80ce-92650027e2ec -->

Every field can be written in two ways:

1. **Material (Lagrangian)**: as a function of $\mathbf{X}$, the particle's starting place, and $t$. "The temperature of particle $\mathbf{X}$."
2. **Spatial (Eulerian)**: as a function of $\mathbf{x}$, a place, and $t$. "The temperature at place $\mathbf{x}$."

The motion $\mathbf{x} = \boldsymbol\chi(\mathbf{X}, t)$ takes you from one to the other: put it in for $\mathbf{x}$, and a spatial field becomes a material one.

In the **material** description, $D/Dt$ is an ordinary partial derivative, because $\mathbf{X}$ is held still. In the **spatial** one it needs the formula in the next section.

## The material derivative of a spatial field
<!-- bite: 69860a2a-0062-5d12-84a1-c5a82388627d -->

You know $\theta(\mathbf{x}, t)$ and want the rate for a moving particle. Its place changes too, so by the chain rule the rate is the change at the spot, plus the change from moving to a new spot:

$$\frac{D\theta}{Dt} = \frac{\partial\theta}{\partial t} + v_i\,\frac{\partial\theta}{\partial x_i}$$

1. $\dfrac{\partial\theta}{\partial t}$ is the **local** part.
2. $v_i\,\dfrac{\partial\theta}{\partial x_i} = \mathbf{v}\cdot\nabla\theta$ is the **convective** part. It is zero if nothing moves, or if the field is the same everywhere.

For a vector such as velocity, do it for each component: $\dfrac{Dv_i}{Dt} = \dfrac{\partial v_i}{\partial t} + v_j\,\dfrac{\partial v_i}{\partial x_j}$. That is the **acceleration**.

## Worked example 1: the thermometer in the car
<!-- bite: dfae9b40-5abf-59dd-ac54-2fadc3a3096d -->

**What we know:** $\dfrac{\partial\theta}{\partial t} = 2$ °C/h, $\dfrac{\partial\theta}{\partial x} = -0.1$ °C/km and $v = 60$ km/h.

**What we want:** $\dfrac{D\theta}{Dt} = ?$

$$\begin{aligned}
\dfrac{D\theta}{Dt} &= \dfrac{\partial\theta}{\partial t} + v\,\dfrac{\partial\theta}{\partial x} &&\text{put the values in} \\
\dfrac{D\theta}{Dt} &= 2 + 60 \times (-0.1) &&\text{multiply} \\
\dfrac{D\theta}{Dt} &= 2 - 6 &&\text{subtract} \\
\dfrac{D\theta}{Dt} &= \mathbf{-4} \text{ °C/h}
\end{aligned}$$

At what speed would the car's thermometer stand still? When the two parts cancel: $2 = 0.1v$, so $v = 20$ km/h.

## Worked example 2: speeding up in a steady flow
<!-- bite: 191bd950-d480-5fe1-9025-92473b4b0a3c -->

**What we know:** along the middle of a narrowing pipe, $v = 2 + 3x$ (m/s), and it doesn't change with time. Find the acceleration of the water at $x = 1$ m.

**What we want:** $a = ?$

1. **The speed there:**

$$\begin{aligned}
v &= 2 + 3x &&\text{put $x = 1$ in} \\
v &= 2 + 3 \times 1 &&\text{multiply} \\
v &= 2 + 3 &&\text{add} \\
v &= 5 \text{ m/s}
\end{aligned}$$

2. **The two parts.** Nothing changes at a fixed place, so $\dfrac{\partial v}{\partial t} = 0$. The slope is $\dfrac{\partial v}{\partial x} = 3$ per second.
3. **The acceleration:**

$$\begin{aligned}
a &= \dfrac{\partial v}{\partial t} + v\,\dfrac{\partial v}{\partial x} &&\text{put the values in} \\
a &= 0 + 5 \times 3 &&\text{multiply} \\
a &= 0 + 15 &&\text{add} \\
a &= \mathbf{15} \text{ m/s}^2
\end{aligned}$$

A steady flow, and the water still gains 15 m/s in each second.

![Steady flow in a narrowing pipe, with speed 2 + 3x. At any fixed place the speed never changes, yet each bit of water speeds up as it moves along. At x = 1 it goes at 5 m/s and gains 15 m/s every second](images/ce-nozzle.svg)

## Worked example 3: from particle to place and back
<!-- bite: 312e7f1a-05c6-508e-8ec3-da7339898051 -->

**What we know:** a band stretches so that $x = X(1 + t)$. Find the velocity in both descriptions, then the acceleration in both.

**What we want:** $v(X,t),\ v(x,t),\ a = ?$

1. **Material velocity.** Hold $X$ still and differentiate: $v = X$. Each particle keeps its own steady speed.
2. **Spatial velocity.** Find $X$ from the motion, then put it in:

$$\begin{aligned}
x &= X(1 + t) &&\text{divide both sides by $1 + t$} \\
\dfrac{x}{1 + t} &= X &&\text{$v = X$, so put $v$ in} \\
\dfrac{x}{1 + t} &= v
\end{aligned}$$

3. **Material acceleration.** $v = X$ has no $t$ in it, so $a = 0$.
4. **Spatial acceleration**, which must agree. Here $\dfrac{\partial v}{\partial t} = -\dfrac{x}{(1+t)^2}$ and $\dfrac{\partial v}{\partial x} = \dfrac{1}{1+t}$:

$$\begin{aligned}
a &= \dfrac{\partial v}{\partial t} + v\,\dfrac{\partial v}{\partial x} &&\text{put them in} \\
a &= -\dfrac{x}{(1+t)^2} + \dfrac{x}{1+t} \times \dfrac{1}{1+t} &&\text{multiply} \\
a &= -\dfrac{x}{(1+t)^2} + \dfrac{x}{(1+t)^2} &&\text{cancel} \\
a &= \mathbf{0}
\end{aligned}$$

Both say 0, although $\dfrac{\partial v}{\partial t}$ alone is not 0. The place $x = 3$ sees slower and slower particles go by, but no particle slows down.

![Three particles of a stretching band, starting at 1, 2 and 3. Each moves at its own steady speed: 1, 2 and 3. The paths are straight lines, so no particle speeds up, although the speed seen at a fixed place falls with time](images/ce-stretching.svg)

## Two gradients
<!-- bite: 0675e42d-ab76-5202-a580-dcf7ec7e0d60 -->

Slopes in space have the same problem. A slope is a change for each metre, but metres measured **when**? Before the material was stretched, or after?

1. The **material gradient**, $\operatorname{Grad}\theta = \dfrac{\partial\theta}{\partial X_i}$, uses the old positions.
2. The **spatial gradient**, $\operatorname{grad}\theta = \dfrac{\partial\theta}{\partial x_i}$, uses the present ones.

The chain rule joins them through the deformation gradient $F_{ij} = \dfrac{\partial x_i}{\partial X_j}$:

$$\operatorname{Grad}\theta = \mathbf{F}^{\mathsf T}\operatorname{grad}\theta \qquad\qquad \operatorname{grad}\theta = \mathbf{F}^{-\mathsf T}\operatorname{Grad}\theta$$

For a vector field, $\operatorname{Grad}\mathbf{v} = (\operatorname{grad}\mathbf{v})\,\mathbf{F}$.

![A sheet before and after it is stretched to twice its length, with a pattern of stripes on it. Before, the stripes are close together: the pattern climbs by 6 per unit. After, they are twice as far apart: 3 per unit](images/ce-two-gradients.svg)

## Worked example 4: one slope, two rulers
<!-- bite: c3a61523-38f2-5c91-80c3-ea06dbbe0f4e -->

**What we know:** a sheet is stretched so that $x_1 = 2X_1$ and $x_2 = X_2$. The temperature on it now is $\theta = 3x_1 + x_2$. Find both gradients.

**What we want:** $\operatorname{grad}\theta,\ \operatorname{Grad}\theta = ?$

1. **Spatial gradient:** the slopes along $x_1$ and $x_2$ are $\operatorname{grad}\theta = (3,\ 1)$.
2. **Material gradient**, with $\mathbf{F} = \begin{bmatrix} 2 & 0 \\ 0 & 1 \end{bmatrix}$:

$$\begin{aligned}
\operatorname{Grad}\theta &= \mathbf{F}^{\mathsf T}\operatorname{grad}\theta &&\text{put them in} \\
\operatorname{Grad}\theta &= \begin{bmatrix} 2 & 0 \\ 0 & 1 \end{bmatrix}\begin{bmatrix} 3 \\ 1 \end{bmatrix} &&\text{multiply row by column} \\
\operatorname{Grad}\theta &= \begin{bmatrix} 6 \\ 1 \end{bmatrix}
\end{aligned}$$

3. **Check:** put the motion in first. $\theta = 3(2X_1) + X_2 = 6X_1 + X_2$, whose slopes are $(6,\ 1)$. The same.

## How fast F and J change
<!-- bite: cf536376-0636-5190-80a3-4530a1cdf602 -->

Two rates come up all the time, and both follow from the two gradients.

**The deformation gradient.** $\dot{\mathbf{F}}$ is the material gradient of the velocity. With $\mathbf{L} = \operatorname{grad}\mathbf{v}$, the velocity gradient of lesson 08:

$$\dot{\mathbf{F}} = \mathbf{L}\,\mathbf{F}$$

**The volume ratio.** $J = \det\mathbf{F}$ grows at a rate set by the divergence of the velocity:

$$\dot J = J\,\operatorname{div}\mathbf{v}$$

**Test them** on the band, $x = X(1+t)$. There $F = 1 + t$, so $\dot F = 1$. And $L = \dfrac{\partial v}{\partial x} = \dfrac{1}{1+t}$, so $LF = \dfrac{1}{1+t}(1+t) = 1$. They agree.

The second rule gives the condition for a flow that keeps its volume: if $\dot J = 0$, then $\operatorname{div}\mathbf{v} = 0$.

## The derivatives on one page
<!-- bite: 899c2cce-eaaf-58be-a9bc-0fd7a90a4dca -->

1. **Ask what is held still:** the place $\mathbf{x}$ gives $\partial/\partial t$, the particle $\mathbf{X}$ gives $D/Dt$.
2. **Field written in $\mathbf{X}$?** $D/Dt$ is just $\partial/\partial t$.
3. **Field written in $\mathbf{x}$?** $\dfrac{D}{Dt} = \dfrac{\partial}{\partial t} + \mathbf{v}\cdot\nabla$.
4. **Acceleration:** $\dfrac{D\mathbf{v}}{Dt}$, never $\dfrac{\partial\mathbf{v}}{\partial t}$ alone.
5. **Gradients:** $\operatorname{Grad}\theta = \mathbf{F}^{\mathsf T}\operatorname{grad}\theta$.
6. **Rates:** $\dot{\mathbf{F}} = \mathbf{L}\mathbf{F}$ and $\dot J = J\operatorname{div}\mathbf{v}$.

## Common pitfalls
<!-- bite: 764aa3cd-a0f1-5b39-bbdc-9070a99ebb3a -->

1. **Setting the acceleration to zero because the flow is steady.** Only the local part is zero.
2. **Differentiating a spatial velocity with respect to $t$ and calling it acceleration.** You held the place still, not the particle.
3. **Turning the motion round halfway.** A spatial field must have no $X$ left in it.
4. **Forgetting the transpose** in $\operatorname{Grad}\theta = \mathbf{F}^{\mathsf T}\operatorname{grad}\theta$.

## Check your understanding
<!-- bite: 98ec9331-9276-5c4d-abb7-34b33522189f -->

1. <!-- q: exact id="92a26f11-0cdb-5d6b-bef8-12800d56193c" answer="0.5" -->
   At a fixed gauge in a river the water cools by 1 °C each hour. Downstream it is 0.5 °C warmer for each kilometre, and the water moves at 3 km/h. How fast does the temperature of a bit of water change, in °C each hour?

   <details><summary>Answer</summary>

   **What we want:** $\dfrac{D\theta}{Dt} = ?$

   $$\begin{aligned}
   \dfrac{D\theta}{Dt} &= \dfrac{\partial\theta}{\partial t} + v\,\dfrac{\partial\theta}{\partial x} &&\text{put the values in} \\
   \dfrac{D\theta}{Dt} &= -1 + 3 \times 0.5 &&\text{multiply} \\
   \dfrac{D\theta}{Dt} &= -1 + 1.5 &&\text{add} \\
   \dfrac{D\theta}{Dt} &= 0.5 \text{ °C/h}
   \end{aligned}$$

   The gauge reads colder while the water gets warmer.

   </details>

2. <!-- q: exact id="aa2d7529-98b6-583f-8eff-5cc8ba1fc298" answer="10" -->
   A steady flow has $v = 1 + 2x$ in m/s. What is the acceleration of the fluid at $x = 2$ m, in m/s²?

   <details><summary>Answer</summary>

   **What we want:** $a = ?$

   At $x = 2$ the speed is 5 m/s, and the slope is 2 per second.

   $$\begin{aligned}
   a &= \dfrac{\partial v}{\partial t} + v\,\dfrac{\partial v}{\partial x} &&\text{put the values in} \\
   a &= 0 + 5 \times 2 &&\text{multiply} \\
   a &= 0 + 10 &&\text{add} \\
   a &= 10 \text{ m/s}^2
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="0a866754-21fd-5116-b9e9-024a482bce1b" -->
   A motion is $x = X e^{t}$. What is the velocity in the spatial description?

   - [ ] $v = X$
   - [ ] $v = Xe^{t}$
   - [x] $v = x$
   - [ ] $v = xe^{t}$

   <details><summary>Answer</summary>

   Holding $X$ still, $v = Xe^t$. That is the material description. Since $x = Xe^t$, in the spatial description $v = x$.

   </details>

4. <!-- q: exact id="edee6350-7615-50db-be3f-38899e4e5751" answer="20" -->
   A bar is stretched so that $x = 4X$. The temperature on it is $\theta = 5x$. What is the material gradient $\partial\theta/\partial X$?

   <details><summary>Answer</summary>

   **What we want:** $\dfrac{\partial\theta}{\partial X} = ?$

   $$\begin{aligned}
   \dfrac{\partial\theta}{\partial X} &= F\,\dfrac{\partial\theta}{\partial x} &&\text{put the values in} \\
   \dfrac{\partial\theta}{\partial X} &= 4 \times 5 &&\text{multiply} \\
   \dfrac{\partial\theta}{\partial X} &= 20
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="2a291d79-9946-523a-9d68-898f420fb157" -->
   In which case are the local and material derivatives of a temperature field always equal?

   - [ ] when the flow is steady
   - [x] when nothing moves
   - [ ] when the fluid is water
   - [ ] when the fluid keeps its volume

   <details><summary>Answer</summary>

   They differ by $\mathbf{v}\cdot\nabla\theta$, which is zero when $\mathbf{v} = \mathbf{0}$. In a steady flow the local one is zero, but the convective part need not be.

   </details>

6. <!-- q: open id="94274fbe-110c-5e7b-b82d-d053b9a7d77a" -->
   A pipe flow is steady, yet a particle in it speeds up. Explain how both can be true.

   <details><summary>Answer</summary>

   Steady means that at each fixed place the speed never changes. But the speed can differ from place to place. A particle moves from a slow place to a fast one, so its own speed goes up. That is the convective part of the acceleration.

   </details>

## Before moving on
<!-- bite: 4d9919f8-7658-5f66-b928-c7c619ea32ee -->

You can say which rate and which slope you mean, and change one into the other. **Next:** [[continuum-mechanics/22-simplifying-by-symmetry|22 — Simplifying by Symmetry]]: how to make a problem smaller before you start on it.

## Related
<!-- bite: f3815b36-6161-5a3c-b1d5-cb9426038aeb -->

- [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]] — where the motion and $\mathbf{F}$ come from
- [[continuum-mechanics/10-kinematics-and-strain-by-hand|Kinematics and Strain by Hand]] — more motions to turn round
- [[continuum-mechanics/16-finite-deformation|Finite Deformation]] — why rates of stress need extra care
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 070e66f0-33ec-464d-9c6f-3dcf97dc20ca -->

**Level:** Intermediate. **Covers:** the local and material derivatives, the two gradients, and the rates of the deformation gradient and its determinant.
