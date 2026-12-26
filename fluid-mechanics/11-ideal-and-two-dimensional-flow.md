---
id: 238013a4-2f07-4149-b4ba-1eefc8f97912
---

# Ideal and Two-Dimensional Flow

**Far from any wall, water and slow air move almost as if they had no friction at all.**

## Before you start
<!-- bite: ed4fd8c8-29d7-4144-ade5-ca26013412bb -->

- You know the ideal fluid, continuity and Bernoulli: [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].
- You know what viscosity does, and the thin layer at a wall: [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].
- You can find a partial derivative: [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]].

**After this lesson you will be able to:**

1. Test whether a flow keeps its volume, and whether it spins.
2. Read speed and flow from a stream function.
3. Build a flow by adding simple ones, and find how much ground a borehole drinks from.
4. Find the pressure of the wind on a round tank, and the lift of a wing.

## What ideal two-dimensional flow is
<!-- bite: cd049f23-2fee-4ad3-add5-7c361329cafb -->

The Navier–Stokes equations are so hard that nobody can solve them for most flows. So what did engineers do before computers? They asked which parts they could leave out. Leave out the friction, keep the density fixed, and suddenly you can solve the flow with a pencil.

> **An ideal fluid is an imagined fluid that has no viscosity and whose density never changes. A flow is two-dimensional when it looks the same in every one of a set of parallel planes, so that two coordinates are enough to describe it.**

Relax, it is two small ideas:

1. **Ideal**: the layers slide past each other without rubbing, and you can't squeeze the fluid.
2. **Two-dimensional**, or **2D**: think of the wind round a tall round tank. Cut the tank at knee height or at head height, and from above you see the same picture. So one picture is enough.

In that picture, each point has a speed $u$ along $x$ and a speed $v$ along $y$. The full speed comes from Pythagoras, $V = \sqrt{u^2 + v^2}$.

![Wind flows round a tall round tank. Two flat cuts through the tank, one low and one high, show the same streamlines.](images/idf-planes.svg)

## Think of it like this
<!-- bite: 45b5988b-3d70-4b97-b26b-0c832423e4c7 -->

Mama Tola presses a ball of dough flat with her hand. It gets lower, and at once it gets wider. She can press it into any shape, but there is always the same amount of dough. What it loses in one direction, it gains in another.

A fluid that you can't squeeze behaves like that in every small corner of the flow. This is the whole idea behind the first test below.

Where it stops matching: dough sticks to the hand and to the table. An ideal fluid sticks to nothing, so it slides along a wall at full speed.

## Isochoric flow: no piece changes its volume
<!-- bite: 1b802738-54df-4558-8d1b-46b696f35a57 -->

> **A flow is isochoric when every small piece of the fluid keeps its volume as it moves.**

The word is Greek for "same space". Take a tiny square of fluid. If $u$ grows as you go along $x$, then the front of the square runs away from its back, and the square gets longer. The rate is $\dfrac{\partial u}{\partial x}$. In the same way it gets taller at the rate $\dfrac{\partial v}{\partial y}$. To keep the volume, the two must cancel:

$$\dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} = 0$$

The left side is called the **divergence**. This is the equation of continuity, written for one point and not for a whole pipe.

An **incompressible** fluid always flows this way. But the word "isochoric" describes the **flow**, not the fluid: air can be squeezed, and yet slow wind is almost isochoric, because nothing squeezes it.

![A small square of fluid becomes a rectangle, longer along x and shorter along y, with the same area.](images/idf-square.svg)

## Worked example 1: which flow keeps its volume?
<!-- bite: 462409bd-9d31-4526-830c-f1e0deef1e6f -->

Flow A has $u = 3x$ and $v = -3y$. Flow B has $u = 2x$ and $v = y$.

**What we know:** $u$ and $v$ of each flow. **What we want:** the divergence $D = ?$ of each

**Flow A:**

$$\begin{aligned}
D &= \dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} &&\text{differentiate $3x$} \\
D &= 3 + \dfrac{\partial v}{\partial y} &&\text{differentiate $-3y$} \\
D &= 3 + (-3) &&\text{add} \\
D &= \mathbf{0}
\end{aligned}$$

**Flow B:**

$$\begin{aligned}
D &= \dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} &&\text{differentiate $2x$} \\
D &= 2 + \dfrac{\partial v}{\partial y} &&\text{differentiate $y$} \\
D &= 2 + 1 &&\text{add} \\
D &= \mathbf{3}
\end{aligned}$$

Flow A is isochoric. In flow B every piece swells, so water can't move like that.

![Flow A comes down and turns outwards along the floor. Flow B runs outwards from the middle in every direction.](images/idf-ex1.svg)

**Your turn.** A flow has $u = 4x + y$ and $v = -cy$. Which number $c$ makes it isochoric?

<details><summary>Check</summary>

**What we know:** $u = 4x + y$, $v = -cy$, $D = 0$. **What we want:** $c = ?$

$$\begin{aligned}
D &= \dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} &&\text{differentiate $4x + y$} \\
D &= 4 + \dfrac{\partial v}{\partial y} &&\text{differentiate $-cy$} \\
D &= 4 - c &&\text{put $D = 0$ in} \\
0 &= 4 - c &&\text{add $c$ to both sides} \\
c &= \mathbf{4}
\end{aligned}$$

</details>

## Does a small piece spin?
<!-- bite: f7d516d3-dd01-4db8-b4a4-4caaa3b9f06b -->

Drop a matchstick into moving water. It travels along, of course. But does it also turn on itself? The number that tells you is the **vorticity**:

$$\zeta = \dfrac{\partial v}{\partial x} - \dfrac{\partial u}{\partial y}$$

- $\zeta$ is the Greek letter "zeta". It is **twice** the rate at which the small piece turns. Positive means anticlockwise.
- If $\zeta = 0$ everywhere, the flow is **irrotational**. The matchstick moves along but keeps pointing the same way.

Why do we care? To start a small piece spinning, something must rub on its side, and in an ideal fluid nothing rubs. So a flow that comes from far away without spin stays without spin. Its Bernoulli total is then the same **everywhere**, and not only along one streamline.

![Three matchsticks go round in a circle. In a turning bucket each match turns with the water. Round a drain each match keeps pointing the same way.](images/idf-spin.svg)

## Worked example 2: a bucket and a wall
<!-- bite: 7a0824b3-fc66-4b24-bad5-8ae2d7877574 -->

(a) A bucket of water turns like one solid piece at 2 rad/s, so $u = -2y$ and $v = 2x$. (b) Near a wall the water slides in layers, with $u = 5y$ and $v = 0$.

**What we know:** $u$ and $v$ of each flow. **What we want:** $\zeta = ?$ of each

**(a) The bucket:**

$$\begin{aligned}
\zeta &= \dfrac{\partial v}{\partial x} - \dfrac{\partial u}{\partial y} &&\text{differentiate $2x$} \\
\zeta &= 2 - \dfrac{\partial u}{\partial y} &&\text{differentiate $-2y$} \\
\zeta &= 2 - (-2) &&\text{subtract} \\
\zeta &= \mathbf{4 \text{ rad/s}}
\end{aligned}$$

That is twice the 2 rad/s, as promised.

**(b) The wall:**

$$\begin{aligned}
\zeta &= \dfrac{\partial v}{\partial x} - \dfrac{\partial u}{\partial y} &&\text{differentiate $0$} \\
\zeta &= 0 - \dfrac{\partial u}{\partial y} &&\text{differentiate $5y$} \\
\zeta &= 0 - 5 &&\text{subtract} \\
\zeta &= \mathbf{-5 \text{ rad/s}}
\end{aligned}$$

Surprise: this flow goes in straight lines, and it still spins! The top of the matchstick is pushed faster than its bottom, so the match tips over. Curved paths don't make spin, and straight paths don't rule it out.

![Layers of water near a wall, faster further up. A match standing in the flow is tipped over clockwise.](images/idf-ex2.svg)

## The stream function: one map for the whole flow
<!-- bite: 150f8204-a4e6-49f6-88a0-eb6bfe7628f5 -->

It is tiring to carry two functions, $u$ and $v$. Can one do the job? Yes, if the flow is isochoric. It is the **stream function**, $\psi$ (the Greek letter "psi"), and the two speeds come out of it:

$$u = \dfrac{\partial \psi}{\partial y}, \qquad v = -\dfrac{\partial \psi}{\partial x}$$

Look at what it gives us for free:

1. **The volume is kept by itself.** Put these two into the divergence, and they always cancel.
2. **A line on which $\psi$ stays the same is a streamline.** Draw the lines $\psi = 1, 2, 3$, and you have drawn the flow.
3. **The flow between two streamlines is the difference of their $\psi$.** In 2D we count the flow for each metre of depth, so $\psi$ is in m²/s.

$$q = \psi_2 - \psi_1$$

The same flow must squeeze between two lines all the way along. So where the lines come close together, the fluid runs fast.

![Streamlines for psi equal to 3, 6, 9 and 12 in a corner. The gap between the lines for 6 and 12 carries 6 square metres per second at every place.](images/idf-psi.svg)

## Worked example 3: water turning a corner
<!-- bite: eca44b89-49a0-4af8-a5c8-1cc31dd56d54 -->

Water comes down and turns outwards along the floor. Its stream function is $\psi = 3xy$. Find the speed at the point $(1, 2)$, and the flow between the lines $\psi = 6$ and $\psi = 12$.

**What we know:** $\psi = 3xy$, $x = 1$ m, $y = 2$ m. **What we want:** $u = ?$, $v = ?$, $V = ?$, $q = ?$

$$\begin{aligned}
u &= \dfrac{\partial \psi}{\partial y} &&\text{differentiate $3xy$ with $x$ held still} \\
u &= 3x &&\text{put $x = 1$ in} \\
u &= 3 \times 1 &&\text{multiply} \\
u &= \mathbf{3 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
v &= -\dfrac{\partial \psi}{\partial x} &&\text{differentiate $3xy$ with $y$ held still} \\
v &= -3y &&\text{put $y = 2$ in} \\
v &= -3 \times 2 &&\text{multiply} \\
v &= \mathbf{-6 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
V &= \sqrt{u^2 + v^2} &&\text{put the values in} \\
V &= \sqrt{3^2 + (-6)^2} &&\text{square the first} \\
V &= \sqrt{9 + (-6)^2} &&\text{square the second} \\
V &= \sqrt{9 + 36} &&\text{add} \\
V &= \sqrt{45} &&\text{take the square root} \\
V &= \mathbf{6.71 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
q &= \psi_2 - \psi_1 &&\text{put the values in} \\
q &= 12 - 6 &&\text{subtract} \\
q &= \mathbf{6 \text{ m}^2\text{/s}}
\end{aligned}$$

So between those two lines, 6 m³ passes each second for every metre of depth. At the corner itself, $(0, 0)$, both speeds are zero. A point where the fluid stands still is a **stagnation point**.

![The corner flow with the point (1, 2) marked. Its arrow goes 3 to the right and 6 down, with a length of 6.71.](images/idf-ex3.svg)

## The velocity potential, and the flow net
<!-- bite: dbeacdd6-9ec1-4c02-9f73-c4c86e0ec358 -->

If the flow doesn't spin, there is a second map. It is the **velocity potential**, $\phi$ (the Greek letter "phi"):

$$u = \dfrac{\partial \phi}{\partial x}, \qquad v = \dfrac{\partial \phi}{\partial y}$$

The fluid always runs straight up this hill, from low $\phi$ to high $\phi$. So the lines of equal $\phi$ cross the streamlines at **right angles**. Draw both, and you get a **flow net**: small squares that are bent, and that get smaller where the flow is fast. Engineers draw one by hand to see how water creeps under a dam.

Put $u$ and $v$ into the volume test, and you get

$$\dfrac{\partial^2 \phi}{\partial x^2} + \dfrac{\partial^2 \phi}{\partial y^2} = 0$$

This is **Laplace's equation**. The best thing about it is that it is **linear**: add two answers, and the sum is an answer too. That gives us the next trick.

![The corner flow drawn as a net. Blue streamlines and orange potential lines cross at right angles everywhere.](images/idf-net.svg)

## Building a flow from blocks
<!-- bite: 753b75f1-4983-4b69-858e-d9a6129c7f79 -->

Because you may add them, you need only four simple flows. The rest is Lego.

| Block | What it is | Speed at a distance $r$ |
| :-- | :-- | :-- |
| **Uniform stream** | everything moves at $U$ | $U$ |
| **Source** (or **sink**) | flows straight out of a point (or into it) | $\dfrac{m}{2\pi r}$ |
| **Vortex** | goes round a point | $\dfrac{\Gamma}{2\pi r}$ |
| **Doublet** | a source and a sink pushed together | falls as $\dfrac{1}{r^2}$ |

- $m$ is the **strength**: how much comes out each second, for each metre of depth. It leaves through a circle of length $2\pi r$, and that is where the formula comes from.
- $\Gamma$ (the capital Greek letter "gamma") is the **circulation**: the speed round a circle, times the length of the circle.

At each point, add the arrows of all the blocks. You add the **speeds**, with their directions. You never add the pressures.

![Four small pictures: straight arrows, arrows out of a point, arrows round a point, and the loops of a doublet.](images/idf-blocks.svg)

## Worked example 4: how much ground does a borehole drink from?
<!-- bite: 0430de63-96b4-4e69-a478-df78308a5e5f -->

Under Ada's street, the groundwater creeps along at $U = 0.05$ m a day. A borehole takes 31.4 m³ a day out of a layer that is 10 m thick. A soakaway lies far upstream, 20 m to the side of the line through the borehole. Will its dirty water end in the borehole?

The borehole is a **sink** in a uniform stream. Upstream, the two pull the same way. Downstream they pull against each other, and at one place they cancel.

**What we know:** 31.4 m³ a day, 10 m thick, $U = 0.05$ m a day. **What we want:** $m = ?$, the distance to the still point $r = ?$, the width $w = ?$

$$\begin{aligned}
m &= \dfrac{\text{pumped}}{\text{thickness}} &&\text{put the values in} \\
m &= \dfrac{31.4}{10} &&\text{divide} \\
m &= \mathbf{3.14 \text{ m}^2 \text{ a day}}
\end{aligned}$$

At the still point the speed of the sink equals the speed of the stream:

$$\begin{aligned}
\dfrac{m}{2\pi r} &= U &&\text{multiply both sides by $r$} \\
\dfrac{m}{2\pi} &= U r &&\text{divide both sides by $U$} \\
r &= \dfrac{m}{2\pi U} &&\text{put the values in} \\
r &= \dfrac{3.14}{2 \times 3.14 \times 0.05} &&\text{multiply the first two below} \\
r &= \dfrac{3.14}{6.28 \times 0.05} &&\text{multiply below} \\
r &= \dfrac{3.14}{0.314} &&\text{divide} \\
r &= \mathbf{10 \text{ m}}
\end{aligned}$$

Far upstream, the water that will end in the borehole comes in a strip of width $w$. All of $m$ must come through that strip at the speed $U$:

$$\begin{aligned}
m &= U w &&\text{divide both sides by $U$} \\
w &= \dfrac{m}{U} &&\text{put the values in} \\
w &= \dfrac{3.14}{0.05} &&\text{divide} \\
w &= \mathbf{62.8 \text{ m}}
\end{aligned}$$

Half of the strip lies on each side, which is 31.4 m. The soakaway is only 20 m to the side, so yes, its water ends in the borehole. Move one of them.

![Groundwater flows from left to right past a borehole. The lines inside a strip 62.8 metres wide bend into the borehole. Ten metres past it the water stands still. The soakaway lies inside the strip.](images/idf-ex4.svg)

## Wind round a round tank
<!-- bite: 8ec83d28-3ae4-4e12-a0f1-8f80106c8fcf -->

Add a uniform stream and a doublet, and one streamline becomes a perfect circle. Put a tank there, and nothing changes. So we have the flow round a tank! On its surface the speed is

$$v = 2U\sin\theta$$

where $\theta$ is the angle from the front. At the front $\theta = 0°$, and the air stands still. At the side $\theta = 90°$, and the air goes **twice** as fast as the wind.

The flow doesn't spin, so Bernoulli holds between the far wind ($p_\infty$, $U$) and the tank ($p$, $v$):

$$p - p_\infty = \tfrac12\rho\,(U^2 - v^2)$$

People often divide this by $\tfrac12\rho U^2$. Then the size of the wind drops out, and what is left is the **pressure coefficient**, $C_p = 1 - 4\sin^2\theta$. It is $1$ at the front and $-3$ at the sides.

![Streamlines round a circle, closest together at the top and the bottom. Beside it, a graph of the pressure coefficient, from 1 at the front down to minus 3 at the side and back to 1.](images/idf-cylinder.svg)

## Worked example 5: a sheet on the side of the tank
<!-- bite: 99878724-e6d6-442a-aacd-161ae57b5111 -->

A storm blows at 10 m/s past a tall round tank. The density of air is 1.2 kg/m³. How hard is a 2 m² sheet on its side pulled outwards? The air behind the sheet is at $p_\infty$.

**What we know:** $U = 10$ m/s, $\rho = 1.2$ kg/m³, $\theta = 90°$, $A = 2$ m². **What we want:** $v = ?$, $p - p_\infty = ?$, $F = ?$

$$\begin{aligned}
v &= 2U\sin\theta &&\text{put the values in} \\
v &= 2 \times 10 \times \sin 90° &&\text{find the sine} \\
v &= 2 \times 10 \times 1 &&\text{multiply the first two} \\
v &= 20 \times 1 &&\text{multiply} \\
v &= \mathbf{20 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
p - p_\infty &= \tfrac12\rho\,(U^2 - v^2) &&\text{put the values in} \\
p - p_\infty &= 0.5 \times 1.2 \times (10^2 - 20^2) &&\text{square the first} \\
p - p_\infty &= 0.5 \times 1.2 \times (100 - 20^2) &&\text{square the second} \\
p - p_\infty &= 0.5 \times 1.2 \times (100 - 400) &&\text{subtract in the bracket} \\
p - p_\infty &= 0.5 \times 1.2 \times (-300) &&\text{multiply the first two} \\
p - p_\infty &= 0.6 \times (-300) &&\text{multiply} \\
p - p_\infty &= \mathbf{-180 \text{ Pa}}
\end{aligned}$$

$$\begin{aligned}
F &= (p_\infty - p)\,A &&\text{put the values in} \\
F &= 180 \times 2 &&\text{multiply} \\
F &= \mathbf{360 \text{ N}}
\end{aligned}$$

The minus sign means **suction**. The wind doesn't push the side in. It pulls it out, and that is how sheets fly off in a storm.

![A tank from above in the wind. At the front the pressure pushes in with 60 pascals. At both sides the suction pulls out with 180 pascals.](images/idf-ex5.svg)

## The surprise: no drag at all
<!-- bite: 84aa4fc4-7fc8-46c1-b8f2-00d33d31ee19 -->

Look at the graph of $C_p$ again. The back of the tank has the same pressure as the front! So the push from behind cancels the push from the front, and an ideal wind doesn't push the tank at all. Try to tell that to somebody on a motorcycle.

This is **d'Alembert's paradox**. The mistake is the friction that we left out. It is tiny, but at the surface it slows a thin layer of air. That tired layer can't climb back up to the high pressure behind the tank, so it lets go. Behind the tank you get a wide, whirling **wake** with low pressure, and that wake is the drag.

So when may you trust ideal flow?

| Trust it | Don't trust it |
| :-- | :-- |
| the front of a body | the back of a round or square body |
| the lift of a wing that isn't stalled | drag, always |
| groundwater, waves, the flow into a drain | long pipes, and anything thick like honey |

In the ground it works for another reason. There, friction is everywhere, but it makes the water run straight down the slope of the water level, and that slope plays the part of $\phi$.

![On the left the ideal flow closes behind the tank. On the right the real flow lets go at the side and leaves a wide wake with whirls.](images/idf-wake.svg)

## Lift: add some circulation
<!-- bite: 3097b792-445e-4e98-9d8c-ec6e7b43aecf -->

Now add the last block, a vortex, round the body. Above, it helps the stream. Below, it works against the stream. So the air above is faster, its pressure is lower, and the body is pulled up. For each metre of length:

$$L' = \rho U \Gamma$$

This is the **Kutta–Joukowski** rule. A wing makes its circulation with its shape and its sharp back edge. A football makes it by spinning, and that is why a free kick can bend round the wall. The bending of a spinning ball is the **Magnus effect**.

![A wing with fast air above and slow air below. The stream and the circulation point the same way above the wing and against each other below it. The lift points up.](images/idf-lift.svg)

## Worked example 6: can this wing carry the plane?
<!-- bite: 3bb88dcb-f2b6-44c1-98d6-4767e84878a3 -->

A small plane flies at 50 m/s through air of 1.2 kg/m³. The circulation round its wing is 20 m²/s, and the wings are 10 m long together. The plane has a mass of 1,100 kg. Take $g = 9.81$ m/s².

**What we know:** $\rho = 1.2$ kg/m³, $U = 50$ m/s, $\Gamma = 20$ m²/s, $b = 10$ m, $M = 1100$ kg. **What we want:** $L' = ?$, $L = ?$, the weight $W = ?$

$$\begin{aligned}
L' &= \rho U \Gamma &&\text{put the values in} \\
L' &= 1.2 \times 50 \times 20 &&\text{multiply the first two} \\
L' &= 60 \times 20 &&\text{multiply} \\
L' &= \mathbf{1200 \text{ N/m}}
\end{aligned}$$

$$\begin{aligned}
L &= L' b &&\text{put the values in} \\
L &= 1200 \times 10 &&\text{multiply} \\
L &= \mathbf{12{,}000 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
W &= M g &&\text{put the values in} \\
W &= 1100 \times 9.81 &&\text{multiply} \\
W &= \mathbf{10{,}791 \text{ N}}
\end{aligned}$$

The lift is more than the weight, so the plane can climb. (Real wings lose some lift at the tips, where the flow is no longer 2D.)

![Bars for the lift, 12,000 newtons, and the weight, 10,791 newtons.](images/idf-ex6.svg)

## Ideal flow on one page
<!-- bite: b3d83f20-245a-4983-a2bc-8ddd2b90b6fe -->

1. **Keeps volume?** $\dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} = 0$. Then $\psi$ exists.
2. **Doesn't spin?** $\zeta = \dfrac{\partial v}{\partial x} - \dfrac{\partial u}{\partial y} = 0$. Then $\phi$ exists.
3. **From $\psi$:** $u = \dfrac{\partial\psi}{\partial y}$, $v = -\dfrac{\partial\psi}{\partial x}$ (mind the minus). Flow between two lines: $q = \psi_2 - \psi_1$.
4. **From $\phi$:** $u = \dfrac{\partial\phi}{\partial x}$, $v = \dfrac{\partial\phi}{\partial y}$. No minus.
5. **Blocks:** source $\dfrac{m}{2\pi r}$, vortex $\dfrac{\Gamma}{2\pi r}$. Add the speeds, then use Bernoulli once.
6. **Well in a stream:** still point at $r = \dfrac{m}{2\pi U}$, width $w = \dfrac mU$.
7. **Round body:** $v = 2U\sin\theta$, $C_p = 1 - 4\sin^2\theta$.
8. **Lift for each metre:** $L' = \rho U\Gamma$. **Drag:** ideal flow says zero, and it is wrong.

## Common pitfalls
<!-- bite: 40271923-be64-4ff4-9c92-57fd86df8b93 -->

1. **Saying "isochoric" when you mean "irrotational".** The first is about volume, the second about spin. A turning bucket is isochoric, and it spins.
2. **Losing the minus** in $v = -\dfrac{\partial\psi}{\partial x}$.
3. **Adding pressures.** Pressure has a square in it. Add the speeds first.
4. **Calling every curved flow a spinning one.** Round a drain the paths curve, and the matches don't turn.
5. **Reading drag from ideal flow.**

## Check your understanding
<!-- bite: 9d862bbc-07c4-443d-a898-c8407979df8d -->

1. <!-- q: mcq id="c2a69639" -->
   A flow has $\dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} = 0$ everywhere. What do you know about it?

   - [x] Every small piece keeps its volume
   - [ ] No small piece turns on itself
   - [ ] It has no viscosity
   - [ ] It has the same speed everywhere

   <details><summary>Answer</summary>

   It is isochoric: no small piece changes its volume. Whether the pieces turn is a different test, the vorticity.

   </details>

2. <!-- q: gap id="a83e432a" answers="streamline;fast|faster|quick" -->
   A line on which the stream function stays the same is a ___. Where such lines come close together, the fluid is ___.

   <details><summary>Answer</summary>

   Streamline, fast. The same flow must pass through a smaller gap.

   </details>

3. <!-- q: mcq id="57c3eeb1" -->
   Which of these would you NOT calculate with ideal flow?

   - [ ] The lift of a wing at a small angle
   - [ ] The pressure on the front of a round tank
   - [x] The drag on a cyclist
   - [ ] The flow of groundwater to a borehole

   <details><summary>Answer</summary>

   The drag. Ideal flow always gives zero, because it has no friction, no thin layer at the surface and no wake.

   </details>

4. <!-- q: open id="0ecb2d75" -->
   Air can be squeezed. Why may we still treat a wind of 20 m/s as isochoric?

   <details><summary>Answer</summary>

   The word describes the flow and not the fluid. At 20 m/s the pressure changes are tiny beside the pressure of the air itself, so the density hardly changes. The rough limit is a Mach number of 0.3, about 100 m/s.

   </details>

5. <!-- q: open id="c8765a7b" -->
   What is d'Alembert's paradox, and what solves it?

   <details><summary>Answer</summary>

   Ideal flow says that a body in a steady stream feels no drag, because the pressure behind it is as high as in front. In a real fluid, friction slows a thin layer at the surface. That layer lets go before the back, and the low pressure in the wake behind the body gives the drag.

   </details>

## Check your understanding: worked problems
<!-- bite: 7b7d3689-aea3-4312-966e-4cb248052b82 -->

1. <!-- q: exact id="e5dad0ea" answer="-7" -->
   A flow has $u = 7x$ and $v = ky$. Which number $k$ makes it isochoric?

   <details><summary>Answer</summary>

   **What we want:** $k = ?$

   $$\begin{aligned}
   \dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} &= 0 &&\text{differentiate $7x$} \\
   7 + \dfrac{\partial v}{\partial y} &= 0 &&\text{differentiate $ky$} \\
   7 + k &= 0 &&\text{take 7 from both sides} \\
   k &= \mathbf{-7}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="c94b099e" answer="10" -->
   A flow has $u = -4y$ and $v = 6x$ (in m/s, with $x$ and $y$ in metres). Find its vorticity in rad/s.

   <details><summary>Answer</summary>

   **What we want:** $\zeta = ?$

   $$\begin{aligned}
   \zeta &= \dfrac{\partial v}{\partial x} - \dfrac{\partial u}{\partial y} &&\text{differentiate $6x$} \\
   \zeta &= 6 - \dfrac{\partial u}{\partial y} &&\text{differentiate $-4y$} \\
   \zeta &= 6 - (-4) &&\text{subtract} \\
   \zeta &= \mathbf{10 \text{ rad/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="60e87e73" answer="5" -->
   The stream function of a flow is $\psi = 3y - 4x$ (in m²/s). How fast is the fluid, in m/s?

   <details><summary>Answer</summary>

   **What we want:** $V = ?$

   $$\begin{aligned}
   u &= \dfrac{\partial\psi}{\partial y} &&\text{differentiate $3y - 4x$ with $x$ held still} \\
   u &= 3 \text{ m/s}
   \end{aligned}$$

   $$\begin{aligned}
   v &= -\dfrac{\partial\psi}{\partial x} &&\text{differentiate $3y - 4x$ with $y$ held still} \\
   v &= -(-4) &&\text{open the bracket} \\
   v &= 4 \text{ m/s}
   \end{aligned}$$

   $$\begin{aligned}
   V &= \sqrt{u^2 + v^2} &&\text{put the values in} \\
   V &= \sqrt{3^2 + 4^2} &&\text{square the first} \\
   V &= \sqrt{9 + 4^2} &&\text{square the second} \\
   V &= \sqrt{9 + 16} &&\text{add} \\
   V &= \sqrt{25} &&\text{take the square root} \\
   V &= \mathbf{5 \text{ m/s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="30e88fc9" answer="40" -->
   Groundwater creeps at 0.1 m a day. A well takes 60 m³ a day from a layer 15 m thick. How wide, in metres, is the strip far upstream that ends in the well?

   <details><summary>Answer</summary>

   **What we want:** $w = ?$

   $$\begin{aligned}
   m &= \dfrac{\text{pumped}}{\text{thickness}} &&\text{put the values in} \\
   m &= \dfrac{60}{15} &&\text{divide} \\
   m &= 4 \text{ m}^2 \text{ a day}
   \end{aligned}$$

   $$\begin{aligned}
   w &= \dfrac{m}{U} &&\text{put the values in} \\
   w &= \dfrac{4}{0.1} &&\text{divide} \\
   w &= \mathbf{40 \text{ m}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="0623c0a9" answer="0" -->
   Wind blows past a tall round pole. What is the pressure coefficient $C_p$ at 30° from the front?

   <details><summary>Answer</summary>

   **What we want:** $C_p = ?$

   $$\begin{aligned}
   C_p &= 1 - 4\sin^2\theta &&\text{put the angle in} \\
   C_p &= 1 - 4 \times \sin^2 30° &&\text{find the sine} \\
   C_p &= 1 - 4 \times 0.5^2 &&\text{square} \\
   C_p &= 1 - 4 \times 0.25 &&\text{multiply} \\
   C_p &= 1 - 1 &&\text{subtract} \\
   C_p &= \mathbf{0}
   \end{aligned}$$

   Here the air moves exactly as fast as the wind. A small hole at 30° feels the true pressure of the air.

   </details>

## Flashcards
<!-- bite: 71bf65a8-2ede-43ec-968c-fa9ca0e23731 -->

1. <!-- card: id="ae8784a3" --> What is an ideal fluid?

   <details><summary>Answer</summary>

   An imagined fluid with no viscosity and a density that never changes.

   </details>

2. <!-- card: id="ead9299d" --> What does isochoric mean, and what is the test in 2D?

   <details><summary>Answer</summary>

   Every small piece keeps its volume: $\dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} = 0$.

   </details>

3. <!-- card: id="1bb56d48" --> How do you get $u$ and $v$ from the stream function $\psi$?

   <details><summary>Answer</summary>

   $u = \dfrac{\partial\psi}{\partial y}$ and $v = -\dfrac{\partial\psi}{\partial x}$.

   </details>

4. <!-- card: id="3b79d3d9" --> What is the speed at a distance $r$ from a source of strength $m$?

   <details><summary>Answer</summary>

   $\dfrac{m}{2\pi r}$, because all of $m$ leaves through a circle of length $2\pi r$.

   </details>

5. <!-- card: id="df18800d" --> State the Kutta–Joukowski rule.

   <details><summary>Answer</summary>

   The lift for each metre of a wing is $L' = \rho U\Gamma$.

   </details>

## Practice — independent task
<!-- bite: 24640f53-e0f3-4776-92e6-5bce799a8f8b -->

Draw a flow net by hand, as engineers did before computers.

1. On squared paper, draw an L-shaped channel seen from above: 4 squares wide, 12 long, then a right turn, and 12 more.
2. Divide the inlet into 4 equal parts, and the outlet too. Join them with three smooth streamlines through the bend.
3. Draw lines across the channel that meet every streamline at a right angle. Move them until every cell is nearly a square.
4. Mark the place where the cells are smallest. Write down what this says about the speed and the pressure there.

**Done when:** every crossing looks like a right angle, and you can say on which side of the bend the water is fastest. (Check: it is the inside of the bend, so the pressure is lowest there.)

## Before moving on
<!-- bite: ad796e77-45ef-4c6d-a04c-fe41447f2c10 -->

You are done when you can, with the lesson closed:

- [ ] Test a flow for volume and for spin.
- [ ] Get $u$, $v$ and the flow between two lines from $\psi$.
- [ ] Find the still point and the width for a well in a stream.
- [ ] Find the pressure on the side of a round tank, and say why the back is wrong.

Turning is what makes lift, and machines love to turn. What if we put many small wings on a wheel and let the water push them? **Next:** [[fluid-mechanics/12-dimensional-analysis|Dimensional Analysis]] comes next in the subject. If you are here for the machines, go straight to [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

## Related
<!-- bite: e23d111d-6fb9-4c38-8138-1a14525a653c -->

- [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]]: the same balances for a whole box
- [[fluid-mechanics/16-seeing-flow|Seeing Flow]]: how to make streamlines visible

## About this lesson
<!-- bite: 50b92320-d8f7-46f4-9176-db8e14fa09d0 -->

**Level:** Intermediate. **Covers:** ideal fluids, isochoric and irrotational flow, vorticity, the stream function, the velocity potential and flow nets, sources, sinks, vortices and doublets, a well in a stream, the pressure round a cylinder, d'Alembert's paradox, and lift from circulation. Part of the LAG-SSG 569 (Computational Thermo-fluid Mechanics) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The borehole, the tank and the plane are made up. Every worked number is checked, and every picture drawn, by `scripts/diagrams/ideal_flow.py`.
