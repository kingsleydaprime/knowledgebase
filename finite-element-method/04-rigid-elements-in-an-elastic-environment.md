---
id: 769313ea-3db8-43cc-adbe-c66e19927bec
---

# Rigid Elements in an Elastic Environment

**A rigid element bends so little that you can pretend it does not bend at all.**

## Before you start
<!-- bite: 041a2b3c -->

- You can take moments about a pin: [[statics/04-equilibrium-of-rigid-bodies|Static Equilibrium of Rigid Bodies]].
- You can assemble springs and solve for the node movements: [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].
- You know Hooke's law for a spring: force = stiffness × stretch.

**After this lesson you will be able to:**

1. Say what a rigid element is, and when to use one.
2. Find the forces in a rigid body held by elastic supports, from moments and equilibrium.
3. Say what a rigid element's force means: whatever equilibrium needs, not stiffness times stretch.

## What a rigid element is
<!-- bite: 042d3e4f -->

Most elements in this subject stretch under load. Some parts are so stiff that their stretch is smaller than anything we care about — a thick steel plate, a machine base, a crank. We then model them as rigid: they move as one piece, they do not bend inside, and their stiffness is "big enough to be infinite".

> **A rigid element is an element whose deformation is neglected: it moves as one stiff body, joined to the rest of the structure at nodes, and its force is found from equilibrium rather than from its own stretch.**

The force in a rigid element is not $k \times$ stretch — its stretch is zero. Its force is whatever equilibrium demands.

## Think of it like this
<!-- bite: 043f4a5b -->

Carry a long plank on two shoulders. The plank does not bend; your two shoulders share the load between them. Shift the load nearer one shoulder, and that shoulder takes more. The plank is rigid; your shoulders are the elastic supports.

Where it stops matching: your shoulders can ache and give a little. A truly rigid element gives nothing at all.

## Terms used with rigid elements
<!-- bite: 044a5b6c -->

1. **Rigid element**: an element that does not stretch or bend, however large the force.
2. **Elastic support**: a spring or any flexible support that holds a rigid part, such as a mounting rubber or a tower guy wire.
3. **Equilibrium**: the forces on a body at rest balance — total force zero, total moment zero.

## The rule for a rigid element
<!-- bite: 045b6c7d -->

A rigid body held by elastic supports is solved in two steps:

1. **Moments:** take moments about one support to find the force in the other.
2. **Equilibrium:** the forces add up — total upward force equals total downward force.

The stretch of each support then follows from Hooke's law, $\text{force} = k \times \text{stretch}$, and the rigid body's tilt follows from the difference of the two stretches.

![A rigid bar pinned at A, held up by a spring, and loaded at its free end.](images/fem-rigid-bar.svg)

## Worked example 1: a signboard held by a spring
<!-- bite: 046c7d8e -->

A rigid signboard is pinned to a wall at A, 4000 mm long. A spring of $k = 400$ N/mm holds it up at a point 3000 mm from A. A load of 12,000 N pulls down at the free end. Find the spring force, the pin reaction, and how far the free end moves.

**What we know:** $L = 4000$ mm, spring at 3000 mm from A, $k = 400$ N/mm, load 12,000 N down at 4000 mm. **What we want:** $F_s = ?$, $R_A = ?$, $\delta = ?$

Take moments about A (clockwise positive):

$$\begin{aligned}
F_s \times 3000 &= 12{,}000 \times 4000 &&\text{put the values in} \\
F_s \times 3000 &= 48{,}000{,}000 &&\text{multiply on the right} \\
F_s &= \mathbf{16{,}000 \text{ N}} &&\text{divide both sides by $3000$}
\end{aligned}$$

Vertical equilibrium: the pin reaction and the spring force carry the load:

$$\begin{aligned}
R_A + F_s &= 12{,}000 &&\text{put the values in} \\
R_A + 16{,}000 &= 12{,}000 &&\text{subtract 16,000 from both sides} \\
R_A &= \mathbf{-4{,}000 \text{ N}}
\end{aligned}$$

The minus means the pin pulls down on the signboard with 4,000 N. The spring stretches by

$$\begin{aligned}
\delta &= \dfrac{F_s}{k} &&\text{put the values in} \\
\delta &= \dfrac{16{,}000}{400} &&\text{divide} \\
\delta &= \mathbf{40 \text{ mm}}
\end{aligned}$$

and the board turns through

$$\begin{aligned}
\theta &= \dfrac{\delta}{3000} &&\text{put the values in} \\
\theta &= \dfrac{40}{3000} &&\text{divide} \\
\theta &= \mathbf{0.013 \text{ rad}}
\end{aligned}$$

so the free end moves down by $40 \times 4000/3000 = 53.3$ mm.

## Your turn: a stiffer spring nearer the wall
<!-- bite: 047d8e9f -->

The same signboard, but the spring is now 2000 mm from A and has $k = 500$ N/mm, and the load is 8000 N at the free end. Find the spring force, the pin reaction, and the spring's stretch.

<details><summary>Check</summary>

**What we know:** spring at 2000 mm from A, $k = 500$ N/mm, load 8000 N down at 4000 mm. **What we want:** $F_s = ?$, $R_A = ?$, $\delta = ?$

$$\begin{aligned}
F_s \times 2000 &= 8000 \times 4000 &&\text{put the values in} \\
F_s \times 2000 &= 32{,}000{,}000 &&\text{multiply on the right} \\
F_s &= \mathbf{16{,}000 \text{ N}} &&\text{divide both sides by $2000$}
\end{aligned}$$

$$\begin{aligned}
R_A + F_s &= 8000 &&\text{put the values in} \\
R_A + 16{,}000 &= 8000 &&\text{subtract 16,000 from both sides} \\
R_A &= \mathbf{-8{,}000 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
\delta &= \dfrac{F_s}{k} &&\text{put the values in} \\
\delta &= \dfrac{16{,}000}{500} &&\text{divide} \\
\delta &= \mathbf{32 \text{ mm}}
\end{aligned}$$

</details>

## Worked example 2: a rigid base on two springs
<!-- bite: 048e9f0a -->

A rigid base, 4000 mm long, rests on two springs: spring A at the left end and spring B at the right end, each with $k = 400$ N/mm. A load of 16,000 N sits on the base, 1000 mm from A. Find the force in each spring, and how much the base tilts.

![A rigid base on two springs, with the load closer to spring A.](images/fem-rigid-base.svg)

**What we know:** base 4000 mm long, springs at both ends, $k_A = k_B = 400$ N/mm, load 16,000 N at 1000 mm from A. **What we want:** $F_A = ?$, $F_B = ?$, tilt $= ?$

Take moments about A:

$$\begin{aligned}
F_B \times 4000 &= 16{,}000 \times 1000 &&\text{put the values in} \\
F_B \times 4000 &= 16{,}000{,}000 &&\text{multiply on the right} \\
F_B &= \mathbf{4{,}000 \text{ N}} &&\text{divide both sides by $4000$}
\end{aligned}$$

Vertical equilibrium:

$$\begin{aligned}
F_A + F_B &= 16{,}000 &&\text{put the values in} \\
F_A + 4000 &= 16{,}000 &&\text{subtract 4000 from both sides} \\
F_A &= \mathbf{12{,}000 \text{ N}}
\end{aligned}$$

The stretches:

$$\begin{aligned}
\delta_A &= \dfrac{F_A}{k} = \dfrac{12{,}000}{400} &&\text{put the values in} \\
\delta_A &= \mathbf{30 \text{ mm}} &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
\delta_B &= \dfrac{F_B}{k} = \dfrac{4000}{400} &&\text{put the values in} \\
\delta_B &= \mathbf{10 \text{ mm}} &&\text{divide}
\end{aligned}$$

The left end moves down 30 mm and the right end 10 mm, so the middle moves down 20 mm and the base tilts by $(30 - 10)/4000 = 0.005$ rad.

**Check:** $F_A + F_B = 12{,}000 + 4{,}000 = 16{,}000$ N, which is the load ✓.

## Common pitfalls and traps
<!-- bite: 049f0a1b -->

1. **Using $k \times$ stretch for a rigid element.** A rigid element's stretch is zero, so its force cannot be found that way — equilibrium gives it.
2. **Taking moments about the wrong point.** Take moments about the support whose force you do not yet know, so its force drops out.
3. **Forgetting that the body tilts.** Two unequal stretches mean the rigid body tilts; the middle moves by the average of the two stretches.
4. **Signs of reactions.** A negative reaction means the support pulls the other way — perfectly possible for a bolted base.

## Check your understanding
<!-- bite: 04a0b1c2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="04b1c2d3" -->
   How is the force in a rigid element found?

   - [x] From equilibrium of the whole body
   - [ ] From stiffness times stretch
   - [ ] It is always zero
   - [ ] From the material's Young's modulus

   <details><summary>Answer</summary>

   A rigid element does not stretch, so stiffness times stretch gives nothing. Its force is whatever moment and force equilibrium need.

   </details>

2. <!-- q: gap id="04c2d3e4" answers="zero;equilibrium" -->
   A rigid element's stretch is ___, and its force is found from ___.

   <details><summary>Answer</summary>

   zero, equilibrium.

   </details>

3. <!-- q: open id="04d3e4f5" -->
   Two springs hold a rigid base, one at each end. A load sits closer to spring A. Which spring carries more of the load, and why?

   <details><summary>Answer</summary>

   Spring A. Moments about B show that the nearer spring takes the larger share: the load's lever arm to B is larger, so A's force must be larger to balance it.

   </details>

4. <!-- q: mcq id="04e4f5a6" -->
   A rigid base rests on two identical springs, and a load sits exactly in the middle. What is true?

   - [ ] Spring A carries all the load
   - [x] Both springs carry half the load
   - [ ] The base tilts
   - [ ] The springs stretch by different amounts

   <details><summary>Answer</summary>

   Symmetry: each spring carries half, and the base moves down without tilting.

   </details>

## Check your understanding: worked problems
<!-- bite: 04f5a6b7 -->

1. <!-- q: exact id="04a6b7c8" answer="20000" -->
   A rigid bar 5000 mm long is pinned at A. A spring of $k = 500$ N/mm holds it 4000 mm from A, and a 25,000 N load pulls down at the free end. What is the spring force, in N?

   <details><summary>Answer</summary>

   **What we know:** $L = 5000$ mm, spring at 4000 mm from A, $k = 500$ N/mm, load 25,000 N at 5000 mm. **What we want:** $F_s = ?$

   $$\begin{aligned}
   F_s \times 4000 &= 25{,}000 \times 5000 &&\text{put the values in} \\
   F_s \times 4000 &= 125{,}000{,}000 &&\text{multiply on the right} \\
   F_s &= \mathbf{31{,}250 \text{ N}} &&\text{divide both sides by $4000$}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="04b7c8d9" answer="-6250" accept="-6,250" -->
   The same bar: what is the pin reaction at A, in N?

   <details><summary>Answer</summary>

   **What we know:** $F_s = 31{,}250$ N, load 25,000 N. **What we want:** $R_A = ?$

   $$\begin{aligned}
   R_A + F_s &= 25{,}000 &&\text{put the values in} \\
   R_A + 31{,}250 &= 25{,}000 &&\text{subtract 31,250 from both sides} \\
   R_A &= \mathbf{-6{,}250 \text{ N}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="04c8d9e0" answer="10000" -->
   A rigid base 6000 mm long rests on two identical springs of $k = 1000$ N/mm, one at each end. A 30,000 N load sits 2000 mm from the left spring. What is the force in the left spring, in N?

   <details><summary>Answer</summary>

   **What we know:** base 6000 mm, $k = 1000$ N/mm at each end, load 30,000 N at 2000 mm from the left spring. **What we want:** $F_\text{left} = ?$

   $$\begin{aligned}
   F_\text{right} \times 6000 &= 30{,}000 \times 2000 &&\text{put the values in} \\
   F_\text{right} \times 6000 &= 60{,}000{,}000 &&\text{multiply on the right} \\
   F_\text{right} &= 10{,}000 \text{ N} &&\text{divide both sides by $6000$} \\
   F_\text{left} &= 30{,}000 - 10{,}000 &&\text{subtract from the load} \\
   F_\text{left} &= \mathbf{20{,}000 \text{ N}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="04d9e0f1" answer="15" -->
   A spring of $k = 800$ N/mm carries 12,000 N. How many millimetres does it stretch?

   <details><summary>Answer</summary>

   **What we know:** $k = 800$ N/mm, force 12,000 N. **What we want:** $\delta = ?$

   $$\begin{aligned}
   \delta &= \dfrac{F}{k} &&\text{put the values in} \\
   \delta &= \dfrac{12{,}000}{800} &&\text{divide} \\
   \delta &= \mathbf{15 \text{ mm}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 04e0f1a2 -->

1. <!-- card: id="04f1a2b3" --> What is a rigid element?

   <details><summary>Answer</summary>

   An element whose deformation is neglected: it moves as one stiff body, and its force comes from equilibrium, not from stretch.

   </details>

2. <!-- card: id="04a2b3c4" --> How do you find the force in the second spring of a rigid bar on two springs?

   <details><summary>Answer</summary>

   Take moments about the first support to find the second spring's force, then use vertical equilibrium for the first.

   </details>

3. <!-- card: id="04b3c4d5" --> What does a negative reaction mean?

   <details><summary>Answer</summary>

   The support pulls the other way from the way you drew it.

   </details>

4. <!-- card: id="04c4d5e6" --> What happens when a load sits midway between two identical springs?

   <details><summary>Answer</summary>

   Each spring carries half the load, and the rigid base moves down without tilting.

   </details>

## Practice — independent task
<!-- bite: 04d5e6f7 -->

A rigid machine base, 3000 mm long, rests on two springs of $k = 250$ N/mm, one at each end. A 15,000 N load sits 1000 mm from the left spring. Find each spring force, each stretch, and the tilt of the base.

**Done when:** the left spring carries 10,000 N and stretches 40 mm, the right carries 5,000 N and stretches 20 mm, and the tilt is $(40 - 20)/3000 = 0.0067$ rad — with the spring forces adding to the load.

## Before moving on
<!-- bite: 04e6f7a8 -->

You are done when you can, with the lesson closed:

- [ ] Find forces in a rigid body held by elastic supports, using moments and equilibrium.
- [ ] Explain why a rigid element's force is not stiffness times stretch.
- [ ] Work out stretches and tilt from the forces.

A rigid part joined to flexible supports is one step toward a real structure. The next step is to assemble many elements at once and solve them together. **Next:** [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

## Related
<!-- bite: 04f7a8b9 -->

- [[continuum-mechanics/11-stress|Stress]]: force per area, the next quantity after force
- [[statics/04-equilibrium-of-rigid-bodies|Static Equilibrium of Rigid Bodies]]: moments and equilibrium of a rigid body

## About this lesson
<!-- bite: 04a8b9c0 -->

**Level:** Foundation. **Covers:** rigid elements, elastic supports, moments and equilibrium, and stretches and tilt. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
