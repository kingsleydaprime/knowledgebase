---
id: 0e79e074-ee8e-4959-9bad-656d490eb89e
---

# Simplifying by Symmetry

**If a shape, its material, its supports and its loads all look the same after a flip or a turn, the answer does too, so you only need to solve a part of it.**

## Before you start
<!-- bite: 796160c9-f0f8-52eb-9248-2ca9c392b9e0 -->

You should have worked through [[continuum-mechanics/14-linear-elasticity|14 — Linear Elasticity]] and [[continuum-mechanics/15-beams-and-structures|15 — Beams and Structures]].

After this lesson you will be able to:

1. check whether a problem really is symmetric;
2. put the right conditions on a mirror line;
3. solve half of a beam and trust the answer;
4. split a lopsided load into an even part and an odd part;
5. say when a half model would mislead you.

## What symmetry is
<!-- bite: 7df497b1-192f-54c8-ad1e-0616f1b23eea -->

We now have the laws and the tools. Must we always solve the whole body? Look at it first. Often half of it, or a quarter, tells you everything.

> **A problem is symmetric under an operation, such as a reflection or a rotation, if the geometry, the material, the supports and the loads are all unchanged by it.**

"Unchanged" means that if you did the flip while someone's eyes were closed, they couldn't tell.

## Think of it like this
<!-- bite: 5659d70d-7402-52ca-b681-0fe8da6a52ba -->

Fold a sheet of paper, cut out half a butterfly at the fold and open it. You did half the cutting and got the whole thing, because both sides match.

![A folded sheet of paper with half a butterfly cut out of it, and the whole butterfly after unfolding. Half the cutting gives the whole shape](images/ce-butterfly.svg)

Where it stops matching: paper stays where you leave it. A real body can choose to bend to one side, even if everything about it is even. We come back to that at the end.

## Four kinds of symmetry
<!-- bite: 0cd37bfc-0d41-5448-823d-70c33b89525e -->

| Kind | What leaves it unchanged | Example | What you solve |
|---|---|---|---|
| **Mirror** (reflective) | flipping over a plane | a plate with a hole in the middle | a half, a quarter or an eighth |
| **Axial** (axisymmetric) | turning by any angle | a pipe, a pressure vessel | one flat slice, in $r$ and $z$ |
| **Cyclic** | turning by one step | a fan with 12 blades | one blade's share |
| **Translational** | sliding along | a long dam | one cross-section: plane strain |

The more symmetry there is, the smaller the problem. Plane strain and axisymmetry, from lesson 14, are both symmetry at work.

## Check four things, not one
<!-- bite: 4dbc6f1a-a928-593b-9c1f-a7fd89c0f00c -->

People look at the shape and stop. All four must match:

1. **Shape.** Is the other side the same?
2. **Material.** Is it the same stuff, the same way round? A wooden plate with its grain at 30° to the edge has an even shape, but it is **not** even. (Symmetry of the material is called **symmetry of constitution**.)
3. **Supports.** Is it held the same way on both sides?
4. **Loads.** Same size, same direction after the flip?

If the first three match and only the load doesn't, there is still a way. It comes later in this lesson.

## What happens on a mirror line
<!-- bite: c0538b9c-6070-5a1a-b540-b8eb424f739d -->

Cut the body at the mirror plane. What should you put on the cut? Think of a particle on it. If it moved to the right, its mirror image would move to the left. But it **is** its own mirror image, so it can do neither. For an **even** (symmetric) load:

1. **No movement across the plane**: $u_n = 0$.
2. **No shear stress on the plane**: $\sigma_{ns} = 0$. It may slide along freely.

That is a **roller**. For a beam it also means the **slope is zero**.

For an **odd** (antisymmetric) load, where the other side has the same load the other way, it turns round:

1. **No movement along the plane**: $u_s = 0$.
2. **No normal stress on it**: $\sigma_{nn} = 0$.

## Worked example 1: half a beam
<!-- bite: a8e2bd4f-55cf-5d7e-b759-996ce0dfca59 -->

**What we know:** a steel beam of length $L = 4000$ mm rests on two supports with $P = 6000$ N in the middle. $E = 200\,000$ MPa and $I = 4\,166\,667$ mm⁴. Find how far the middle goes down, using half the beam.

**What we want:** $\delta = ?$

The mirror line is at the middle, where the slope is zero. So a half is a **cantilever** built in at the middle, with length $\dfrac{L}{2} = 2000$ mm. The support pushes its end up with half the load, $\dfrac{P}{2} = 3000$ N.

$$\begin{aligned}
\delta &= \dfrac{(P/2)(L/2)^3}{3EI} &&\text{put the values in} \\
\delta &= \dfrac{3000 \times 2000^3}{3 \times 200\,000 \times 4\,166\,667} &&\text{cube} \\
\delta &= \dfrac{3000 \times 8\,000\,000\,000}{3 \times 200\,000 \times 4\,166\,667} &&\text{multiply the top} \\
\delta &= \dfrac{24\,000\,000\,000\,000}{3 \times 200\,000 \times 4\,166\,667} &&\text{multiply $3 \times 200\,000$} \\
\delta &= \dfrac{24\,000\,000\,000\,000}{600\,000 \times 4\,166\,667} &&\text{multiply the bottom} \\
\delta &= \dfrac{24\,000\,000\,000\,000}{2\,500\,000\,000\,000} &&\text{divide} \\
\delta &= \mathbf{9.6} \text{ mm}
\end{aligned}$$

**Check** with letters: $\dfrac{(P/2)(L/2)^3}{3EI} = \dfrac{PL^3}{48EI}$, the formula for the whole beam in lesson 15.

![A 4 m beam on two supports with 6 kN in the middle. The mirror line is at the middle. The right half is the same as a 2 m cantilever held at the middle and pushed up by 3 kN at its end. Both give 9.6 mm](images/ce-half-beam.svg)

## Worked example 2: a quarter of a plate
<!-- bite: b4b9f7cf-bfb3-56ac-90b1-60320de69f24 -->

**What we know:** a square plate with a round hole in the middle is pulled evenly at two ends. The full computer model has 40 000 nodes. Each node can move in 2 directions. How many unknowns are left if you use every mirror line?

**What we want:** $N = ?$

There are two mirror lines: one along the pull and one across it. Each cuts the problem in half, so a quarter is left:

$$\begin{aligned}
N &= \dfrac{\text{nodes}}{4} \times 2 &&\text{put the value in} \\
N &= \dfrac{40\,000}{4} \times 2 &&\text{divide} \\
N &= 10\,000 \times 2 &&\text{multiply} \\
N &= \mathbf{20\,000}
\end{aligned}$$

The whole plate has 80 000. (A few nodes on the cuts are shared, so the count is close, not exact.) Put rollers on both cut edges. You can also use the saving to make the mesh four times finer round the hole, where the stress is.

![A plate with a hole in the middle, pulled at both ends. It has two mirror lines, so a quarter is enough. On each cut edge, small rollers stop the material crossing the line but let it slide along it](images/ce-quarter-plate.svg)

## Fewer unknowns in the equations
<!-- bite: 9c811c51-e159-5613-82c4-b859ec6dcaf7 -->

Symmetry shrinks the equations as well as the picture. Take a long pipe under pressure. Nothing depends on the angle or on the length, and nothing twists. So from three displacements only one is left, $u_r(r)$, and every shear stress is zero.

Three equilibrium equations become one, with one variable:

$$\frac{d\sigma_{rr}}{dr} + \frac{\sigma_{rr} - \sigma_{\theta\theta}}{r} = 0$$

Partial derivatives have become an ordinary one. That is why pipes, discs and spheres have exact answers and car bodies don't.

## Worked example 3: half a pipe
<!-- bite: 4f1060b8-a278-5da3-be87-b42860a87cd5 -->

**What we know:** a pipe with $r = 300$ mm and wall $t = 6$ mm holds $p = 1.5$ MPa. Find the hoop stress by cutting it in half.

**What we want:** $\sigma = ?$

Take 1 mm of its length. By symmetry both cut walls carry the same stress. The pressure pushes on a width $2r$, and two walls of thickness $t$ hold it:

$$\begin{aligned}
\sigma \times 2t &= p \times 2r &&\text{divide both sides by $2t$} \\
\sigma &= \dfrac{p \times 2r}{2t} &&\text{cancel the 2} \\
\sigma &= \dfrac{pr}{t} &&\text{put the values in} \\
\sigma &= \dfrac{1.5 \times 300}{6} &&\text{multiply} \\
\sigma &= \dfrac{450}{6} &&\text{divide} \\
\sigma &= \mathbf{75} \text{ MPa}
\end{aligned}$$

Without symmetry you would have two unknown wall forces and nothing to say they are equal.

![Half of a pipe, cut along its middle. The pressure pushes up on a width of 2r, and the two cut walls pull down, each t thick. Balance gives a stress of 75 MPa](images/ce-half-ring.svg)

## When the load is lopsided
<!-- bite: d9dec53a-ac7d-52f9-ade6-9de22a45217c -->

The beam is even but the load isn't. Don't give up. **Any load on an even body is an even part plus an odd part**:

1. **Even part:** half the load, plus its mirror image.
2. **Odd part:** half the load, minus its mirror image.

Solve each on half the body, with its own conditions on the mirror line, and add. This needs **superposition**, so it works only for linear problems.

## Worked example 4: a load off the middle
<!-- bite: 4d28089d-57f2-574f-b1a5-a432b188596f -->

**What we know:** a beam on two supports carries $P = 12$ kN at a quarter of its length from the left. Find the two support forces by splitting the load.

**What we want:** $R_A,\ R_B = ?$

1. **Even part:** 6 kN down at a quarter and 6 kN down at three quarters. By symmetry each support carries half of 12, so 6 and 6 kN.
2. **Odd part:** 6 kN down at a quarter and 6 kN **up** at three quarters. The two forces turn the beam with a moment of $6 \times \dfrac{L}{2} = 3L$. The supports must turn it back over the whole length $L$, so they give $3$ and $-3$ kN.
3. **Add them:**

$$\begin{aligned}
R_A &= \text{even} + \text{odd} &&\text{put the values in} \\
R_A &= 6 + 3 &&\text{add} \\
R_A &= \mathbf{9} \text{ kN}
\end{aligned}$$

$$\begin{aligned}
R_B &= \text{even} + \text{odd} &&\text{put the values in} \\
R_B &= 6 + (-3) &&\text{add} \\
R_B &= \mathbf{3} \text{ kN}
\end{aligned}$$

**Check:** $9 + 3 = 12$ kN, the full load.

![A lopsided load of 12 kN at a quarter of the span, split into two easy cases. Two loads of 6 kN pushing down give supports 6 and 6. One load down and one up give 3 and −3. Added together they give 9 and 3](images/ce-split-load.svg)

## When symmetry lies
<!-- bite: 09ae7649-9c58-5873-b342-9a337bf52d6c -->

An even problem always has an even answer. But is it the **only** one, and the one that happens? Not always:

1. **Buckling.** A shallow arch pressed at the top often fails by leaning to one side, at a lower load than the even way. A half model can't lean, so it says the arch is stronger than it is.
2. **Vibration.** A half model finds only the even shapes. The odd ones need a second run with the odd conditions.
3. **Flow.** Air past a round chimney is even in shape, yet at most speeds the eddies peel off from one side and then the other.
4. **Cracks and flaws.** One small crack on one side and the evenness is gone.

For a straightforward linear stress problem, none of these arise: the answer is unique, so it must be even.

![An arch pressed down in the middle can fail in two ways. In the even way both sides sink together. In the lopsided way one side sinks and the other rises, and that happens at a lower load. A half model can only show the even way](images/ce-buckle-modes.svg)

## Symmetry on one page
<!-- bite: cdae6690-dc81-5ef3-a2a4-37b8261fd045 -->

1. **Check shape, material, supports, loads.** All four.
2. **Find every mirror plane** and every axis.
3. **Cut there.** Even load: rollers, $u_n = 0$. Odd load: $u_s = 0$ and $\sigma_{nn} = 0$.
4. **Halve any load that sits on the cut.** A 6 kN force on the mirror line gives 3 kN to each half.
5. **Lopsided load, linear problem?** Split it into even and odd.
6. **Buckling, vibration or eddies?** Use the whole body, or run the odd case too.

## Common pitfalls
<!-- bite: 04eb71fe-9e82-533a-8457-9bb895d1537e -->

1. **Checking the shape only.** The material, supports and loads must match too.
2. **Fixing the mirror line completely.** It must be free to slide. Fixing it makes the part too stiff.
3. **Putting the full load on half a body** when the load sits on the cut.
4. **Using a half model for buckling.** It can only find even shapes.

## Check your understanding
<!-- bite: 41e8752d-3e91-5fea-a25b-1776c76fa1d8 -->

1. <!-- q: mcq id="88800420-1cd4-5370-8c7a-1a813623457f" -->
   A plate, its supports and its load are all even about its middle line. It is made of wood with the grain at 30° to that line. Can you model half of it with rollers?

   - [ ] yes, the shape is even
   - [ ] yes, the load is even
   - [x] no, the material is not even
   - [ ] no, plates have no symmetry

   <details><summary>Answer</summary>

   Flip it and the grain points the other way, at −30°. The material has changed, so the problem is not symmetric.

   </details>

2. <!-- q: exact id="671f4684-fc82-51b0-82f6-35b68a82c5ac" answer="20000" -->
   A 3D block model has three mirror planes and 160 000 nodes. About how many nodes are left if you use all three?

   <details><summary>Answer</summary>

   **What we want:** $N = ?$

   $$\begin{aligned}
   N &= \dfrac{\text{nodes}}{2 \times 2 \times 2} &&\text{put the value in} \\
   N &= \dfrac{160\,000}{2 \times 2 \times 2} &&\text{multiply the first two 2s} \\
   N &= \dfrac{160\,000}{4 \times 2} &&\text{multiply the bottom} \\
   N &= \dfrac{160\,000}{8} &&\text{divide} \\
   N &= 20\,000
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="1f1ff7a5-b307-50ea-b691-7430f2ec67bd" -->
   What do you put on a mirror plane when the load is even?

   - [ ] it is fixed in every direction
   - [x] no movement across it, free to slide along it
   - [ ] free in every direction
   - [ ] no movement along it, free to cross it

   <details><summary>Answer</summary>

   A particle on the plane is its own mirror image, so it cannot cross. Nothing stops it sliding along, so the shear stress there is zero.

   </details>

4. <!-- q: exact id="61933a58-a59d-5e3a-a148-fa12773f9710" answer="25" -->
   A bridge model is cut in half at its middle, where a 50 kN truck load stands exactly on the cut. What load in kN goes on the half model?

   <details><summary>Answer</summary>

   Each half carries half of a load that sits on the mirror line: $50 \div 2 = 25$ kN.

   </details>

5. <!-- q: exact id="a56bf486-1a00-5e47-874c-760eff2a196a" answer="15" -->
   A beam on two supports carries 20 kN at a quarter of its length from the left. Split it into even and odd parts. What is the force at the left support, in kN?

   <details><summary>Answer</summary>

   **What we want:** $R_A = ?$

   The even part is two loads of 10 kN, which give 10 kN to each support. The odd part is 10 kN down and 10 kN up, half a length apart, which gives $+5$ and $-5$.

   $$\begin{aligned}
   R_A &= \text{even} + \text{odd} &&\text{put the values in} \\
   R_A &= 10 + 5 &&\text{add} \\
   R_A &= 15 \text{ kN}
   \end{aligned}$$

   </details>

6. <!-- q: open id="19ca99df-8234-54a9-8dc3-20d5380efa7c" -->
   A half model of a shallow arch says it can carry 40 kN. The real arch fails at 28 kN by leaning to the left. What went wrong?

   <details><summary>Answer</summary>

   The half model has a roller on the mirror line, so the arch in it can only move evenly. The real arch buckled in a lopsided shape, which happens at a lower load. The mirror condition had ruled it out. Buckling has to be checked on the whole arch, or with the odd conditions as well.

   </details>

## Before moving on
<!-- bite: df931873-158d-5c3d-8143-f5b5926f23f4 -->

You can shrink a problem before solving it, and you know when not to. **Next:** [[continuum-mechanics/23-thermal-stress-and-strain|23 — Thermal Stress and Strain]]: stress that appears with no load at all.

## Related
<!-- bite: 62d9f5b4-a622-5cc6-a659-02a157bbaa4e -->

- [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]] — where a quarter model saves hours
- [[continuum-mechanics/25-simple-anisotropic-materials|Simple Anisotropic Materials]] — symmetry of the material itself
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 7756bfa6-d695-4d2a-ba16-6d1feca4b01c -->

**Level:** Intermediate. **Covers:** mirror, axial, cyclic and translational symmetry, conditions on a mirror plane, and splitting loads.
