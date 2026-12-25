---
id: 4a88702d-9e74-47eb-b98c-1dca4dc4cbfc
---

# Beams and Structures

**A beam is a long, slender part that carries loads by bending, like a shelf, a floor joist or a bridge girder.**

## Before you start
<!-- bite: c94cc0f3-517e-543f-9281-f97fc4011bbd -->

You should have worked through [[continuum-mechanics/14-linear-elasticity|14 — Linear Elasticity]].

After this lesson you will be able to:

1. find the largest stress and the deflection of a simple beam;
2. explain why depth matters more than width or steel grade;
3. check whether a strut will buckle before it squashes;
4. compare a closed tube with a slit one in twisting;
5. find the two stresses in the wall of a pressure vessel.

## What a beam is
<!-- bite: 7901f0e3-d1fe-4ee6-aa9d-dfd7d0cf46dd -->

Linear elasticity gave us three equations in three dimensions. Do we need all that for a shelf? No. One direction is much longer than the others, so the problem shrinks to one short equation. This is the engineering people do day to day.

> **A beam is a structural member, long compared with its width and depth, that carries loads across its length mainly by bending.**

## Think of it like this
<!-- bite: 9ed6573d-a30a-5e0d-a5c8-09417c681eed -->

Bend a thick eraser and look at its side. The outside of the curve is stretched and the inside is squashed. Somewhere in the middle is a line that is neither, and it does almost no work.

![A bent beam. The top fibres are stretched and the bottom fibres are squashed. The middle line, the neutral axis, keeps its length. The stress grows in a straight line from 0 at the middle to its largest at the two outside faces](images/ca-bent-beam.svg)

Where it stops matching: an eraser bends so much you can see it. A floor beam does the same thing by a fraction of a millimetre.

## The idea
<!-- bite: a4641409-0354-4828-aade-e51ad703ccbd -->

A beam is a 3D elastic body. Solving Navier's equations for it is possible and unnecessary — if one dimension dominates, a kinematic assumption collapses the problem.

| Shape | Example | What is left to solve |
|---|---|---|
| no long or thin direction | an engine block | 3 equations in three dimensions |
| one long direction | beam, rod | one equation along the length |
| two long directions | plate, shell | one or a few equations over the surface |

**The assumption is always about movement** — you assert something about how cross-sections deform, and the mechanics follows. That's why these theories are named after their assumptions.

## Euler–Bernoulli beam theory
<!-- bite: abc313d9-3883-45f1-8b48-8c57ba5d8ddc -->

**The assumption:** plane sections remain plane **and perpendicular to the neutral axis** after bending. No shear deformation.

Everything follows from that one sentence.

If sections stay plane and perpendicular, axial strain varies linearly through the depth:

$$\varepsilon_{xx} = -\frac{y}{R} = -y\,\frac{d^2w}{dx^2}$$

Apply Hooke, integrate the moment over the section:

$$\boxed{\sigma_{xx} = \frac{My}{I} \qquad\qquad EI\,\frac{d^4w}{dx^4} = q(x)}$$

The **flexure formula** and the **beam equation**. Two results that carry an enormous amount of engineering.

$M$ is the bending moment, $y$ the distance from the neutral axis, $q$ the load per metre, and $I$ the **second moment of area**, which says how well the shape resists bending.

## Euler–Bernoulli beam theory: reading it
<!-- bite: 9cb63717-7f4f-5afb-bd85-5ca2bca7e7f8 -->

What do these two equations tell a designer?

- **Stress is linear in $y$**: maximum at the outer fibres, **zero at the neutral axis**. The material at the centre of a beam carries almost no bending stress
- **That's why I-beams exist.** Put the material where $y$ is large. An I-beam and a solid rectangle of equal mass differ in $I$ by a large factor
- **$I$ scales as depth cubed** for a rectangle ($I = bh^3/12$). Doubling the depth gives eight times the bending stiffness for twice the material. **Depth is the single most powerful variable in beam design**
- **Stiffness is $EI$**, so — from [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]] — if a beam is too flexible, changing steel grade won't help. Change $I$

## Euler–Bernoulli beam theory: results to remember
<!-- bite: 3de597e0-f7d7-56cb-8e43-315a260d9a87 -->

Four cases cover a lot of real beams. A **uniform load** $q$ is spread evenly along the length.

| Case | Max deflection | Max moment |
|---|---|---|
| Cantilever, end load $P$ | $PL^3/3EI$ | $PL$ |
| Cantilever, uniform load $q$ | $qL^4/8EI$ | $qL^2/2$ |
| Simply supported, centre load | $PL^3/48EI$ | $PL/4$ |
| Simply supported, uniform load | $5qL^4/384EI$ | $qL^2/8$ |

**Deflection scales as $L^3$ or $L^4$.** Doubling the span makes the deflection 8 or 16 times bigger. Span dominates everything.

## Worked example 1: a steel cantilever
<!-- bite: 3810af21-1ec6-5d9d-bf99-94dd1c9bf207 -->

A steel bar sticks out 1 m from a wall. It is $b = 50$ mm wide and $h = 100$ mm deep, with $E = 200\,000$ MPa, and carries $P = 1000$ N at its end. Find the largest stress and the deflection.

1. **Second moment of area:**

$$\begin{aligned}
I &= \dfrac{bh^3}{12} &&\text{put the values in} \\
I &= \dfrac{50 \times 100^3}{12} &&\text{work out the top} \\
I &= \dfrac{50\,000\,000}{12} &&\text{divide} \\
I &= 4\,166\,667 \text{ mm}^4
\end{aligned}$$

2. **Moment at the wall:** $M = PL = 1000 \times 1000 = 1\,000\,000$ N·mm.
3. **Largest stress**, at the outside face, $y = 50$ mm:

$$\begin{aligned}
\sigma &= \dfrac{My}{I} &&\text{put the values in} \\
\sigma &= \dfrac{1\,000\,000 \times 50}{4\,166\,667} &&\text{multiply} \\
\sigma &= \dfrac{50\,000\,000}{4\,166\,667} &&\text{divide} \\
\sigma &= \mathbf{12} \text{ MPa}
\end{aligned}$$

4. **Deflection at the end:**

$$\begin{aligned}
\delta &= \dfrac{PL^3}{3EI} &&\text{put the values in} \\
\delta &= \dfrac{1000 \times 1000^3}{3 \times 200\,000 \times 4\,166\,667} &&\text{multiply} \\
\delta &= \dfrac{1\,000\,000\,000\,000}{2\,500\,000\,000\,000} &&\text{divide} \\
\delta &= \mathbf{0.4} \text{ mm}
\end{aligned}$$

![A steel cantilever 1 m long, 50 mm wide and 100 mm deep, with 1 kN at the free end. The bending moment is largest at the wall, 1000 N·m, and 0 at the tip. The stress at the wall is 12 MPa and the tip goes down by 0.4 mm, drawn far too big](images/ca-cantilever.svg)

## Worked example 2: the same plank, flat and on edge
<!-- bite: c035d80c-3a7d-5200-b798-a1f886e48d08 -->

A 200 mm by 50 mm plank ($E = 10\,000$ MPa) crosses a 2 m gap with 1000 N in the middle. How far does it sag lying flat, and standing on edge?

**Flat**, $b = 200$, $h = 50$, so $I = \dfrac{200 \times 50^3}{12} = 2\,083\,333$ mm⁴:

$$\begin{aligned}
\delta &= \dfrac{PL^3}{48EI} &&\text{put the values in} \\
\delta &= \dfrac{1000 \times 2000^3}{48 \times 10\,000 \times 2\,083\,333} &&\text{multiply} \\
\delta &= \dfrac{8\,000\,000\,000\,000}{1\,000\,000\,000\,000} &&\text{divide} \\
\delta &= \mathbf{8} \text{ mm}
\end{aligned}$$

**On edge**, $b = 50$, $h = 200$, so $I = \dfrac{50 \times 200^3}{12} = 33\,333\,333$ mm⁴:

$$\begin{aligned}
\delta &= \dfrac{PL^3}{48EI} &&\text{put the values in} \\
\delta &= \dfrac{1000 \times 2000^3}{48 \times 10\,000 \times 33\,333\,333} &&\text{multiply} \\
\delta &= \dfrac{8\,000\,000\,000\,000}{16\,000\,000\,000\,000} &&\text{divide} \\
\delta &= \mathbf{0.5} \text{ mm}
\end{aligned}$$

Same wood, 16 times stiffer. That is why floor joists stand on edge.

![The same 200 mm by 50 mm plank laid flat and stood on edge, over a 2 m gap with 1 kN in the middle. Flat, it sags 8 mm. On edge, it sags 0.5 mm, which is 16 times less, with the same wood](images/ca-plank.svg)

## Timoshenko beam theory
<!-- bite: b556664c-ea7c-4869-bf68-7db6eae87d25 -->

**Relaxes one assumption:** sections stay plane but **need not remain perpendicular**. Shear deformation is included.

This adds a term and matters when:

- **The beam is short and deep** — span-to-depth below about 10
- **The material has low $G/E$** — composites, sandwich panels, where shear compliance is significant
- **You care about higher vibration modes** — Euler–Bernoulli overestimates natural frequencies badly at high modes

For a slender steel beam the difference is a few percent. For a stubby composite beam it can be a factor of two. **Most FE beam elements are Timoshenko** because it degrades gracefully to Euler–Bernoulli as slenderness increases, while the reverse isn't true.

The catch is **shear locking** — naive Timoshenko elements go artificially stiff as they get thin, for the same reason volumetric locking happens in nearly-incompressible elasticity. Reduced integration fixes it. → [[continuum-mechanics/19-computational-methods-and-fem|FEM]]

## Torsion
<!-- bite: edffdfd4-fd9a-4d0a-b64a-f382d37ebf2f -->

**Circular shafts** behave beautifully — cross-sections rotate rigidly and stay plane:

$$\tau = \frac{Tr}{J} \qquad\qquad \theta = \frac{TL}{GJ}$$

with $J = \pi d^4/32$ for a solid circle. Shear stress is maximum at the surface, zero at the centre — which is why hollow shafts are efficient.

**Non-circular sections warp.** Sections do *not* remain plane, and the simple formula fails completely. Saint-Venant torsion theory handles it via a warping function and a Prandtl stress function, and the results are much less pleasant.

**The practical consequence is large:** an **open** thin-walled section (I-beam, channel, angle) is catastrophically weaker in torsion than a **closed** one (tube, box) of the same material. Orders of magnitude, not percentages.

That's why a car chassis is a box, why a bicycle frame is tubes, and why you should never carry torsion through an open section if you can avoid it. A slit cut lengthwise along a tube destroys most of its torsional stiffness — a dramatic demonstration.

## Worked example 3: slit the tube
<!-- bite: 565b504f-0168-5515-9f8b-345c4d0dd089 -->

A steel tube has mean radius $r = 25$ mm and wall $t = 2$ mm, with $G = 77\,000$ MPa. A 1 m length is twisted with $T = 10\,000$ N·mm. How far does it turn, whole and then slit along its length? For a thin tube $J = 2\pi r^3 t$; for the slit one $J = \dfrac{2\pi r t^3}{3}$.

**Whole**, $J = 2\pi \times 25^3 \times 2 = 196\,350$ mm⁴:

$$\begin{aligned}
\theta &= \dfrac{TL}{GJ} &&\text{put the values in} \\
\theta &= \dfrac{10\,000 \times 1000}{77\,000 \times 196\,350} &&\text{work it out} \\
\theta &= 0.00066 \text{ rad} &&\text{change to degrees} \\
\theta &= \mathbf{0.038}^\circ
\end{aligned}$$

**Slit**, $J = \dfrac{2\pi \times 25 \times 2^3}{3} = 418.9$ mm⁴:

$$\begin{aligned}
\theta &= \dfrac{TL}{GJ} &&\text{put the values in} \\
\theta &= \dfrac{10\,000 \times 1000}{77\,000 \times 418.9} &&\text{work it out} \\
\theta &= 0.310 \text{ rad} &&\text{change to degrees} \\
\theta &= \mathbf{17.8}^\circ
\end{aligned}$$

One cut makes it about 469 times easier to twist.

![A steel tube, 25 mm in radius with a wall of 2 mm, and the same tube slit along its length. Under a twist of 10 N·m each metre of the whole tube turns by 0.038°, and each metre of the slit tube by 17.8°, about 469 times more](images/ca-slit-tube.svg)

## Buckling
<!-- bite: 7246c181-a5dc-4863-974e-8be4245fb6c5 -->

Stand a plastic ruler on its end and press down. It doesn't crush. It suddenly bows out sideways. That is **buckling**, and it isn't about strength.

**Euler's critical load:**

$$P_{cr} = \frac{\pi^2 EI}{(KL)^2}$$

$K$ is the effective-length factor: 1.0 pinned–pinned, 0.5 fixed–fixed, 2.0 fixed–free (a flagpole).

**Buckling is an instability, not a stress failure.** A slender column can buckle at a stress far below yield, and the material is entirely undamaged at the moment of collapse. The structure simply finds a lower-energy configuration.

## Buckling: what it changes
<!-- bite: 35c9c890-d57a-5fe3-a19f-89959cd7d7a4 -->

Two things follow for a designer.

**Strength doesn't help.** $P_{cr}$ contains $E$ and $I$ — not yield stress. High-strength steel buckles at exactly the same load as mild steel of the same shape. **Geometry and stiffness are the only levers.**

**It's the first nonlinear phenomenon here.** Below $P_{cr}$ the straight configuration is stable; above it, it isn't. That's a **bifurcation**, and it's where linear elasticity stops being sufficient. → [[continuum-mechanics/16-finite-deformation|Finite Deformation]]

Real columns have imperfections, so they don't reach the Euler load — they deflect progressively from the start. Design codes use empirical curves (Perry–Robertson, AISC) that blend Euler buckling with yielding, and the transition between the two failure modes is governed by **slenderness ratio** $KL/r$.

Buckling appears in many forms beyond columns: plate buckling (a thin panel in compression), lateral–torsional buckling (a deep beam tipping sideways), and shell buckling (a can crushing) — the last being notoriously imperfection-sensitive, with real strengths sometimes a fraction of the theoretical value.

## Worked example 4: squash or buckle?
<!-- bite: c4b452a0-bea5-5433-bd86-8b22688b2184 -->

A solid steel rod, 20 mm in diameter and 1 m long, is pinned at both ends ($K = 1$). It has $E = 200\,000$ MPa and yields at 250 MPa. What load can it take in compression?

1. **Second moment of area:** $I = \dfrac{\pi d^4}{64} = \dfrac{\pi \times 20^4}{64} = 7854$ mm⁴.
2. **Buckling load:**

$$\begin{aligned}
P_{cr} &= \dfrac{\pi^2 EI}{(KL)^2} &&\text{put the values in} \\
P_{cr} &= \dfrac{\pi^2 \times 200\,000 \times 7854}{(1 \times 1000)^2} &&\text{work out the bottom} \\
P_{cr} &= \dfrac{\pi^2 \times 200\,000 \times 7854}{1\,000\,000} &&\text{work it out} \\
P_{cr} &= 15\,500 \text{ N}
\end{aligned}$$

3. **Squashing load:** area $\dfrac{\pi \times 20^2}{4} = 314.2$ mm², so $250 \times 314.2 = 78\,500$ N.
4. **The smaller one wins:** it buckles at **15.5 kN**, a fifth of the squashing load, while its stress is only 49 MPa.

![The load a 20 mm steel rod can carry in compression against its length. Short rods, under 0.44 m, squash at 78.5 kN. Longer ones buckle first: at 1 m the limit is 15.5 kN](images/ca-strut.svg)

## Plates and shells
<!-- bite: 4a223b29-2921-4409-baa3-cade6b300e65 -->

Two-dimensional reductions of the same idea.

**Kirchhoff–Love plate theory** — the plate analogue of Euler–Bernoulli. Normals to the mid-surface stay straight and perpendicular. Thin plates:

$$D\,\nabla^4 w = q \qquad\qquad D = \frac{Eh^3}{12(1-\nu^2)}$$

$D$ is the **flexural rigidity**, and note $h^3$ again — thickness dominates. The $(1-\nu^2)$ is there because a wide plate can't shrink sideways as it bends, as in [[continuum-mechanics/14-linear-elasticity|plane strain]].

**Mindlin–Reissner plate theory** includes transverse shear — the plate analogue of Timoshenko. Needed for thick plates and sandwich panels.

**Shells** are curved, and curvature changes the mechanics qualitatively:

> A flat plate carries transverse load by **bending**. A curved shell carries it primarily by **membrane action** — in-plane tension and compression.

Membrane action is vastly more efficient, because the whole thickness is stressed uniformly rather than linearly with a useless neutral axis. That's why an eggshell is strong, why domes and arches work, and why a pressure vessel is a cylinder with hemispherical ends.

## Plates and shells: the pressure vessel
<!-- bite: cafb69f2-6165-54fc-8d90-a022d1a0a5b5 -->

A gas cylinder is a shell. For a thin one, with pressure $p$, radius $r$ and wall $t$:

$$\sigma_{hoop} = \frac{pr}{t} \qquad \sigma_{axial} = \frac{pr}{2t}$$

**Hoop stress is twice axial**, which is why a cylindrical pressure vessel splits along its length rather than around its circumference — and why sausages split lengthwise when you cook them.

![A gas cylinder 500 mm in radius with a 10 mm wall, holding 2 MPa. A small square of the wall is pulled round the cylinder with 100 MPa and along it with only 50 MPa, so it splits along its length](images/ca-vessel.svg)

## Structural analysis
<!-- bite: b0ace25a-e26e-44f8-9f15-e78a5b7e9992 -->

Beams assemble into structures, and two ideas dominate:

**Statically determinate** — reactions and internal forces follow from equilibrium alone. A simply supported beam, a three-hinged arch, most trusses.

**Statically indeterminate** — more unknowns than equilibrium equations. You need compatibility (deflections must match) to close the system. A fixed–fixed beam, a continuous beam over several supports, most real frames.

**Indeterminate structures are stiffer, redundant, and safer** — losing one member doesn't necessarily cause collapse. They also develop stress from thermal expansion and support settlement, which determinate structures don't, because there's nothing to resist the free movement.

That trade — redundancy versus self-stress — is a genuine design decision, and it's why bridge expansion joints exist.

**Methods:** the force (flexibility) method and the displacement (stiffness) method. **The stiffness method generalises directly into the finite element method**, which is why it won: assemble element stiffness matrices into a global system, apply boundary conditions, solve $\mathbf{K}\mathbf{u} = \mathbf{f}$. → [[continuum-mechanics/19-computational-methods-and-fem|FEM]]

## When these theories fail
<!-- bite: b4e42f00-c60e-4049-b614-36b5c3b9775b -->

Worth knowing the boundaries, because the formulas will happily give you a number regardless:

- **Short, deep beams** — shear matters; use Timoshenko or 3D
- **Near supports and point loads** — Saint-Venant's principle doesn't apply; the local stress field is different
- **Holes, notches, sudden section changes** — stress concentration is invisible to beam theory → [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]]
- **Large deflection** — beam theory linearises the curvature. A fishing rod bent through 90° needs the elastica solution
- **Open thin-walled sections in torsion** — warping is significant and simple torsion is wrong
- **Composite and sandwich construction** — layered stiffness needs classical laminate theory

> **Engineers used these theories before computers, and still use them to check a computer.** A finite element result that disagrees with $PL^3/3EI$ by a factor of ten means one of you is wrong, and it's usually the model — a missed constraint, wrong units, or a load applied in the wrong direction. **Keep the hand calculation.**

## Common pitfalls
<!-- bite: 8fc2db4a-bd40-5635-a9be-657712f8be49 -->

1. **Swapping $b$ and $h$ in $bh^3/12$.** $h$ is always the side in the direction of the load.
2. **Mixing metres and millimetres.** Stay in N, mm and MPa all the way through.
3. **Checking strength and forgetting buckling.** Anything slender in compression needs both checks.
4. **Using $J = \pi d^4/32$ for a shape that isn't round.** Open thin sections twist hundreds of times more easily.

## Check your understanding
<!-- bite: 16a4df63-22f2-56b4-8e1c-905e16213330 -->

1. <!-- q: exact id="e5da3ecf-7fc0-5a69-bfe9-cec44a6aaea3" answer="7.5" -->
   A beam section is 100 mm wide and 200 mm deep. The bending moment is 5 000 000 N·mm. What is the largest bending stress in MPa?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I &= \dfrac{bh^3}{12} &&\text{put the values in} \\
   I &= \dfrac{100 \times 200^3}{12} &&\text{work it out} \\
   I &= 66\,666\,667 \text{ mm}^4
   \end{aligned}$$

   $$\begin{aligned}
   \sigma &= \dfrac{My}{I} &&\text{put the values in, with $y = 100$} \\
   \sigma &= \dfrac{5\,000\,000 \times 100}{66\,666\,667} &&\text{divide} \\
   \sigma &= 7.5 \text{ MPa}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="b6f783de-d3dc-5af5-85f2-386b4abb8f88" answer="54" -->
   A cantilever with a load at its end deflects 2 mm. The same beam is made three times as long, with the same load. What is the new deflection in mm?

   <details><summary>Answer</summary>

   $\delta = \dfrac{PL^3}{3EI}$, so three times the length gives $3^3 = 27$ times the deflection: $2 \times 27 = 54$ mm.

   </details>

3. <!-- q: mcq id="db00ed5e-a495-5ed5-a4aa-8218c7602c65" -->
   A slender steel column buckles. Which change raises its buckling load?

   - [ ] a higher-strength steel
   - [ ] a coat of paint
   - [x] a tube with the same area but a larger radius
   - [ ] a longer column

   <details><summary>Answer</summary>

   $P_{cr}$ depends on $E$, $I$ and length. Steel grade doesn't change $E$. A wider tube puts the same metal further out, so $I$ is larger.

   </details>

4. <!-- q: exact id="3895c61f-b6b3-50e5-9c4b-7a6c0db805ff" answer="10" -->
   A column pinned at both ends ($K = 1$) buckles at 40 kN. The same column is built in at the bottom and free at the top ($K = 2$). At what load in kN does it buckle now?

   <details><summary>Answer</summary>

   $P_{cr} = \dfrac{\pi^2 EI}{(KL)^2}$. Doubling $K$ makes the bottom four times bigger, so $40 \div 4 = 10$ kN.

   </details>

5. <!-- q: exact id="4099d679-2cb6-58a5-8b65-41026ea94b19" answer="120" -->
   A pipe of radius 200 mm with a 5 mm wall holds 3 MPa. What is the hoop stress in MPa?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sigma_{hoop} &= \dfrac{pr}{t} &&\text{put the values in} \\
   \sigma_{hoop} &= \dfrac{3 \times 200}{5} &&\text{multiply} \\
   \sigma_{hoop} &= \dfrac{600}{5} &&\text{divide} \\
   \sigma_{hoop} &= 120 \text{ MPa}
   \end{aligned}$$

   </details>

6. <!-- q: open id="92fb88bc-489c-540b-bfc4-b8250b7067c3" -->
   Why does an I-beam have most of its metal in the two flanges, far from the middle?

   <details><summary>Answer</summary>

   Bending stress is $My/I$: zero at the neutral axis and largest at the outside. Metal near the middle carries almost nothing. Metal far from the middle also raises $I$, because its share grows with the square of its distance. The thin web only has to hold the flanges apart and carry the shear.

   </details>

## Before moving on
<!-- bite: 7411ac19-dac6-5b02-b074-3b14920b8c3b -->

You can size a beam, check a strut and spot a weak section in twisting. All of it assumed the part hardly moves. **Next:** [[continuum-mechanics/16-finite-deformation|16 — Finite Deformation]]: what to do when it moves a lot.

## Related
<!-- bite: a6e8f18a-c93d-418f-8e8b-acfeae55b5f3 -->
- [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]] — what these reduce from
- [[continuum-mechanics/19-computational-methods-and-fem|FEM]] — the general method these preceded
- [[continuum-mechanics/18-failure-and-yield|Failure and Yield]] — whether the stress is acceptable
- [[hardware/index|Hardware & Embedded]] — where these get built
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: ac645210-230c-41a6-a84d-02efb71f1ea1 -->

**Level:** Intermediate. **Covers:** Reducing 3D elasticity to 1D and 2D by exploiting geometry. Where continuum mechanics becomes the engineering you'd actually do.
