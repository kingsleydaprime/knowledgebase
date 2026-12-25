---
id: 40d13b1e-69d6-4b1e-bd5f-af8181fea36b
---

# Trusses and Structures

**A bridge made of thin bars can carry a lorry, because the bars are joined into triangles, and a triangle can't be pushed out of shape.**

## Before you start
<!-- bite: 3656b4c0-2c97-4910-bfe8-c2afecfad65e -->

- You can find the support forces of a beam, and balance the forces at a point: [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].

**What you will be able to do after this lesson:**

1. Say which bars of a truss are pulled and which are pushed.
2. Find every bar force with the method of joints.
3. Find one bar force quickly with the method of sections.
4. Spot the bars that carry nothing.
5. Handle a frame, whose bars also bend.

## Why triangles
<!-- bite: d6814cb6-a9c4-453c-8f81-aae757576028 -->

Nail four sticks into a square and push one corner. It folds flat. Nail three sticks into a triangle and push: nothing moves, unless a stick breaks. So builders fill roofs, bridges, cranes and radio masts with triangles.

![A square that folds when it is pushed, and a triangle that keeps its shape.](images/trs-why.svg)

## What a truss is
<!-- bite: 7854e021-a195-4482-90d2-371818c55d3c -->

> **A truss is a structure of straight bars joined at their ends, with the loads acting only at the joints, so that each bar is only pulled or pushed along its length.**

- **Member**: one bar.
- **Joint**: a point where bars meet. We treat it as a smooth pin.
- **Tension** (T): the bar is being stretched. It **pulls** the joints at its ends.
- **Compression** (C): the bar is being squashed. It **pushes** the joints at its ends.

The bars' own weights are small next to the loads, so we leave them out.

![A bar in tension pulls its two joints inward; a bar in compression pushes them outward.](images/trs-bar.svg)

## Can this truss be solved?
<!-- bite: 091f60bb-04b6-486e-9d58-4fe7b7ce9795 -->

Count the members $m$, the support forces $r$ and the joints $j$. Every joint gives two equations (across and up), so there are $2j$ equations for $m + r$ unknowns.

> **A plane truss is statically determinate when $m + r = 2j$.**

- $m + r < 2j$: too few bars. It is a **mechanism**, and it can fold.
- $m + r > 2j$: more bars than it needs. It is stronger, but the equations of statics can't solve it alone.

A triangle on a hinge and a roller has $m = 3$, $r = 3$ and $j = 3$. $3 + 3 = 2 \times 3$. ✓

![A triangle, a square and a square with two diagonals, with m + r and 2j counted for each.](images/trs-count.svg)

## The method of joints on one page
<!-- bite: d868929e-520a-4837-86c3-3d1f664ad034 -->

If the whole truss is still, every joint in it is still too.

1. **Find the support forces**, using the whole truss as one body.
2. **Go to a joint with at most two unknown bars.** Draw it as a dot.
3. **Draw every unknown bar pulling away** from the joint (in tension).
4. **Up = down**, then **left = right**. Solve.
5. **Positive means tension; negative means compression.**
6. Move to the next joint, taking the forces you know with you.

If you can see that a bar must push, you may draw it pushing. Then a positive answer means compression.

## Worked example 1: a roof frame
<!-- bite: 62ad4e7c-c88f-49bb-8445-85525994915c -->

A triangular roof frame $ABC$ is 6 m wide and 4 m high, with $C$ at the top, over the middle. It stands on a hinge at $A$ and a roller at $B$. A 1200 N load hangs at $C$. Find the force in each bar.

**Supports:** the load is in the middle, so each gives 600 N. Half the width is 3 m and the height is 4 m, so $AC$ is 5 m long, with $\sin\theta = 0.8$ and $\cos\theta = 0.6$.

**Joint $A$.** The unknowns $F_{AC} = ?$ (it must push down on $A$) and $F_{AB} = ?$ (it must pull).

$$\begin{aligned}
F_{AC}\sin\theta &= R_A &&\text{put the values in} \\
0.8\,F_{AC} &= 600 &&\text{divide both sides by 0.8} \\
F_{AC} &= \mathbf{750 \text{ N, compression}}
\end{aligned}$$

$$\begin{aligned}
F_{AB} &= F_{AC}\cos\theta &&\text{put the values in} \\
&= 750 \times 0.6 &&\text{multiply} \\
&= \mathbf{450 \text{ N, tension}}
\end{aligned}$$

By symmetry, $F_{BC}$ is also 750 N, compression.

**Check at $C$:** the two sloping bars push up with $2 \times 750 \times 0.8 = 1200$ N. ✓

![The roof frame with 600 N at each support, two bars of 750 N in compression and one of 450 N in tension.](images/trs-ex1.svg)

## Worked example 2: a wall bracket
<!-- bite: 9b94c6b5-cdaf-4392-a0f8-acafb9e781e9 -->

Two bars hold a 600 N load at $C$, 4 m from a wall. The bar $AC$ is level. The bar $BC$ rises to the wall, 3 m above $A$. Find both forces.

$BC$ is 5 m long, so $\sin\theta = 0.6$ and $\cos\theta = 0.8$. Start at $C$, so we don't even need the supports. The unknowns $F_{BC} = ?$ and $F_{AC} = ?$

$$\begin{aligned}
F_{BC}\sin\theta &= W &&\text{put the values in} \\
0.6\,F_{BC} &= 600 &&\text{divide both sides by 0.6} \\
F_{BC} &= \mathbf{1000 \text{ N, tension}}
\end{aligned}$$

$$\begin{aligned}
F_{AC} &= F_{BC}\cos\theta &&\text{put the values in} \\
&= 1000 \times 0.8 &&\text{multiply} \\
&= \mathbf{800 \text{ N, compression}}
\end{aligned}$$

So the top bar could be a cable, but the bottom one could not: a cable can't push.

![The bracket with 1000 N of tension in the sloping bar and 800 N of compression in the level one.](images/trs-ex2.svg)

## Worked example 3: a small bridge
<!-- bite: 5fdd3a00-5915-4da6-a26a-62acb9b2948b -->

The bridge has bottom joints $A$, $B$, $C$ at 0, 6 and 12 m, and top joints $D$, $E$ at 3 and 9 m, 4 m up. A 2000 N load hangs at $B$. Find all seven bar forces.

**Supports:** by symmetry, 1000 N each. Every slanted bar has $\sin\theta = 0.8$ and $\cos\theta = 0.6$.

**Joint $A$:**

$$\begin{aligned}
F_{AD}\sin\theta &= R_A &&\text{put the values in} \\
0.8\,F_{AD} &= 1000 &&\text{divide both sides by 0.8} \\
F_{AD} &= \mathbf{1250 \text{ N, compression}}
\end{aligned}$$

$F_{AB} = 1250 \times 0.6 = \mathbf{750 \text{ N, tension}}$.

**Joint $D$, up = down.** $AD$ pushes $D$ up with $1250 \times 0.8 = 1000$ N, so $DB$ must pull down with 1000 N:

$$\begin{aligned}
F_{DB}\sin\theta &= 1000 &&\text{put 0.8 in, and divide both sides by it} \\
F_{DB} &= \mathbf{1250 \text{ N, tension}}
\end{aligned}$$

**Joint $D$, left = right.** $AD$ pushes right and $DB$ pulls right, so $DE$ must push left:

$$\begin{aligned}
F_{DE} &= F_{AD}\cos\theta + F_{DB}\cos\theta &&\text{put the values in} \\
&= 750 + 750 &&\text{add} \\
&= \mathbf{1500 \text{ N, compression}}
\end{aligned}$$

The right half is the mirror image: $EC = 1250$ N (C), $BE = 1250$ N (T), $BC = 750$ N (T).

![The bridge with every bar force written on it: compression in the top and ends, tension in the bottom and the two inner bars.](images/trs-ex3.svg)

## Bars that carry nothing
<!-- bite: deb5223b-08f7-46c5-8ac7-b8cd4707886e -->

Look at a joint before you calculate. Two pictures save a lot of work:

1. **Two bars, not in one line, and no load** at the joint: both carry **zero**.
2. **Three bars, two of them in one line, and no load**: the third carries **zero**, because nothing can balance it.

Such a bar is called a **zero-force member**. It isn't useless: it stops long bars from buckling, and it carries force when the load moves.

![A joint with two bars and no load, and a joint with three bars where the odd one carries nothing.](images/trs-zero.svg)

## The method of sections on one page
<!-- bite: 4c5fa95f-cf1a-4571-ae0d-1374413072f8 -->

You want one bar in the middle of a long bridge. Going joint by joint would take all day, so cut the bridge in two instead.

> **In the method of sections, you cut the truss through the bar you want, and balance the forces on one of the two pieces.**

1. **Find the support forces.**
2. **Cut through at most three bars**, including the one you want. Throw one side away.
3. **Draw each cut bar pulling away** from the piece you kept.
4. **Take moments about the point where two of the cut bars meet.** Only the third is left.
5. If two of the cut bars are level, use **up = down** for the slanted one.
6. Positive means tension; negative means compression.

## Worked example 4: one cut through a long bridge
<!-- bite: 178ddd25-44ba-4d27-a34b-c9e678c60506 -->

A bridge 12 m long has bottom joints every 3 m and top joints 4 m above the three inner ones. Loads of 600 N and 1200 N hang from the bottom, at 3 m and at 6 m. Cut the second panel, between 3 m and 6 m. It has a top bar, a bottom bar, and a slanted bar from the top at 3 m to the bottom at 6 m. Find all three forces.

**Support $A$** (moments about the far end):

$$\begin{aligned}
12R_A &= 600 \times 9 + 1200 \times 6 &&\text{multiply, and add} \\
12R_A &= 12\,600 &&\text{divide both sides by 12} \\
R_A &= \mathbf{1050 \text{ N}}
\end{aligned}$$

Keep the left piece. The unknowns are $F_{top} = ?$, $F_{bottom} = ?$ and $F_{slant} = ?$

**Moments about the bottom joint at 6 m** (the slanted and bottom bars pass through it; the top bar must push):

$$\begin{aligned}
4F_{top} &= 1050 \times 6 - 600 \times 3 &&\text{multiply, and subtract} \\
4F_{top} &= 4500 &&\text{divide both sides by 4} \\
F_{top} &= \mathbf{1125 \text{ N, compression}}
\end{aligned}$$

**Moments about the top joint at 3 m:**

$$\begin{aligned}
4F_{bottom} &= 1050 \times 3 &&\text{multiply, then divide both sides by 4} \\
F_{bottom} &= \mathbf{787.5 \text{ N, tension}}
\end{aligned}$$

**Up = down:**

$$\begin{aligned}
F_{slant}\sin\theta + 600 &= 1050 &&\text{put 0.8 in, and take 600 from both sides} \\
0.8\,F_{slant} &= 450 &&\text{divide both sides by 0.8} \\
F_{slant} &= \mathbf{562.5 \text{ N, tension}}
\end{aligned}$$

**Check, left = right:** $787.5 + 562.5 \times 0.6 = 1125$. ✓

![The long bridge with the cut through its second panel, and the left piece with its three cut bars.](images/trs-ex4.svg)

## Frames: when bars also bend
<!-- bite: 89396f11-2802-4b1f-9f63-824af8eb17e8 -->

> **A frame is a structure with at least one bar that has forces at three or more places, so that the bar bends as well as being pulled or pushed.**

In a truss, each bar is held only at its two ends, so its force runs along it. In a stepladder, the tie joins each leg **partway up**. Then the force in a leg is not along the leg, and the method of joints would give a wrong answer.

For a frame: find the outside supports first, then **take it apart** and draw a free-body diagram of each bar. At each pin, the forces on the two bars are equal and opposite.

## Worked example 5: a stepladder
<!-- bite: b277e2c8-3cdc-474e-88af-eda829e84905 -->

A stepladder has two light legs joined by a pin at the top, 2 m up. Its feet are 3 m apart on a smooth floor. A tie joins the legs halfway up, 1 m above the floor. An 800 N man sits on top. Find the tension $T$ in the tie.

**Whole ladder:** by symmetry, the floor pushes each foot up with 400 N.

**One leg alone.** Take moments about the top pin, so that the pin's forces drop out. The foot is 1.5 m across from the pin, and the tie is 1 m below it. The unknown $T = ?$

$$\begin{aligned}
T \times 1 &= 400 \times 1.5 &&\text{multiply} \\
T &= \mathbf{600 \text{ N}}
\end{aligned}$$

Cut the tie and the legs slide apart. That is why you must never use a stepladder with a broken rope.

![The stepladder, and one leg alone with 400 N at the foot and 600 N at the tie.](images/trs-ex5.svg)

## Common pitfalls
<!-- bite: a9eb9bf3-98e7-4555-8995-ad6467a094ad -->

1. **Starting at a joint with three unknown bars.** Two equations can't find three unknowns. Start at an end.
2. **Mixing up the arrows.** A bar in tension pulls **away** from the joint. A bar in compression pushes **into** it.
3. **Cutting four bars.** Three equations find three forces.
4. **Using the method of joints on a frame.** Its bars bend.

## Check your understanding
<!-- bite: f6b23d11-b7a4-45d6-88d8-c03739f2be39 -->

1. <!-- q: mcq id="7022a016" -->
   Which shape of bars, pinned at the corners, keeps its shape when you push it?

   - [ ] A square
   - [ ] A rectangle
   - [x] A triangle
   - [ ] A pentagon

   <details><summary>Answer</summary>

   With three fixed lengths, only one triangle is possible. The others can lean over without any bar changing length.

   </details>

2. <!-- q: mcq id="82dbad29" -->
   A bar pushes on the joints at both its ends. What is it in?

   - [ ] Tension
   - [x] Compression
   - [ ] Neither

   <details><summary>Answer</summary>

   It is being squashed, so it pushes back out at both ends.

   </details>

3. <!-- q: exact id="c5897bd7" answer="7" -->
   A plane truss has 5 joints and 3 support forces. How many members must it have to be statically determinate?

   <details><summary>Answer</summary>

   $m + r = 2j$, so $m + 3 = 10$ and $m = 7$.

   </details>

4. <!-- q: open id="651f8f14" -->
   Three bars meet at a joint with no load. Two of them are in one straight line. Why does the third carry nothing?

   <details><summary>Answer</summary>

   Look at right angles to the straight line. The two bars in line have no part in that direction. Only the third bar does, and nothing balances it, so its force must be zero.

   </details>

5. <!-- q: open id="652ed51c" -->
   When would you use the method of sections instead of the method of joints?

   <details><summary>Answer</summary>

   When you want the force in only one or two bars, especially in the middle of a long truss. One cut and one equation can give the answer.

   </details>

## Check your understanding: worked problems
<!-- bite: a71baadb-9a14-4663-a565-801c42aef189 -->

1. <!-- q: open id="677940a9" -->
   A triangular frame $ABC$ is 8 m wide and 3 m high, with $C$ over the middle. It rests on supports at $A$ and $B$, and carries 900 N at $C$. Find the force in every bar.

   <details><summary>Answer</summary>

   Each support gives 450 N. Half the width is 4 m, so $AC$ is 5 m, with $\sin\theta = 0.6$ and $\cos\theta = 0.8$. At $A$:

   $$\begin{aligned}
   F_{AC}\sin\theta &= R_A &&\text{put the values in} \\
   0.6\,F_{AC} &= 450 &&\text{divide both sides by 0.6} \\
   F_{AC} &= \mathbf{750 \text{ N, compression}}
   \end{aligned}$$

   $F_{AB} = 750 \times 0.8 = \mathbf{600 \text{ N, tension}}$, and $F_{BC} = \mathbf{750 \text{ N, compression}}$ by symmetry.

   </details>

2. <!-- q: open id="62fc0fd8" -->
   A bracket holds 240 N at a joint $C$, 1.2 m from a wall. The bar $AC$ is level, and is fixed to the wall at $A$. The bar $BC$ goes from $C$ down to the wall, 0.5 m **below** $A$. Find both forces.

   <details><summary>Answer</summary>

   $BC$ is $\sqrt{1.2^2 + 0.5^2} = 1.3$ m long, so $\sin\theta = \frac{5}{13}$ and $\cos\theta = \frac{12}{13}$. It holds $C$ up from below, so it pushes.

   $$\begin{aligned}
   F_{BC}\sin\theta &= W &&\text{put the values in} \\
   \tfrac{5}{13}F_{BC} &= 240 &&\text{multiply both sides by 13/5} \\
   F_{BC} &= \mathbf{624 \text{ N, compression}}
   \end{aligned}$$

   $F_{AC} = 624 \times \frac{12}{13} = \mathbf{576 \text{ N, tension}}$.

   </details>

3. <!-- q: open id="0c0d2c9b" -->
   A bridge has bottom joints $A$, $B$, $C$ at 0, 6 and 12 m, and top joints $D$, $E$ at 3 and 9 m, 4 m up. It carries 1600 N at $B$, on supports at $A$ and $C$. Use one cut to find the force in the top bar $DE$.

   <details><summary>Answer</summary>

   $R_A = 800$ N. Cut $DE$, $DB$ and $AB$, keep the left piece, and take moments about $B$:

   $$\begin{aligned}
   4F_{DE} &= 800 \times 6 &&\text{multiply, then divide both sides by 4} \\
   F_{DE} &= \mathbf{1200 \text{ N, compression}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="6248c9a0" -->
   A bridge has bottom joints every 4 m and top joints 3 m above them. Its left support gives 900 N, and a 500 N load hangs at the first bottom joint, 4 m along. Cut the second panel. Its slanted bar runs from the top at 4 m down to the bottom at 8 m. Find the force in the slanted bar.

   <details><summary>Answer</summary>

   The slanted bar is 5 m long, so $\sin\theta = 0.6$. Up = down on the left piece:

   $$\begin{aligned}
   F\sin\theta + 500 &= 900 &&\text{put 0.6 in, and take 500 from both sides} \\
   0.6\,F &= 400 &&\text{divide both sides by 0.6} \\
   F &= \mathbf{667 \text{ N, tension}}
   \end{aligned}$$

   </details>

5. <!-- q: open id="c9458e7a" -->
   A stepladder is 2.4 m high, and its feet are 1.8 m apart on a smooth floor. A tie joins the legs 0.6 m above the floor. It carries 720 N at the top. Find the tension in the tie.

   <details><summary>Answer</summary>

   Each foot gets 360 N, and is 0.9 m across from the top pin. The tie is $2.4 - 0.6 = 1.8$ m below the pin.

   $$\begin{aligned}
   T \times 1.8 &= 360 \times 0.9 &&\text{multiply, then divide both sides by 1.8} \\
   T &= \mathbf{180 \text{ N}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 5c62cdf2-f0ca-435b-8fa0-78197957870c -->

1. <!-- card: id="09430529" --> What is a truss?

   <details><summary>Answer</summary>

   A structure of straight bars joined at their ends and loaded only at the joints, so each bar is only pulled or pushed.

   </details>

2. <!-- card: id="40d14054" --> When is a plane truss statically determinate?

   <details><summary>Answer</summary>

   When $m + r = 2j$: members + support forces = twice the joints.

   </details>

3. <!-- card: id="a75d9527" --> What does a bar in tension do to its joints?

   <details><summary>Answer</summary>

   It pulls them inward, toward the middle of the bar.

   </details>

4. <!-- card: id="92d2fd3f" --> What is a zero-force member?

   <details><summary>Answer</summary>

   A bar that carries no force under the load you are looking at.

   </details>

5. <!-- card: id="23961fd1" --> In the method of sections, how many unknown bars may you cut?

   <details><summary>Answer</summary>

   At most three.

   </details>

6. <!-- card: id="2e4c8f23" --> How does a frame differ from a truss?

   <details><summary>Answer</summary>

   At least one of its bars has forces at three or more places, so it bends.

   </details>

## Before moving on
<!-- bite: 980e0673-ed5e-438e-9a46-6e7690a5121e -->

You are done when you can, with the lesson closed:

- [ ] Find every bar force in a triangular roof frame.
- [ ] Find one bar force with a single cut.
- [ ] Say why a stepladder is not a truss.

The bars of a truss are only pulled or pushed. A plank across a gutter is different: it bends. How hard, and where will it break? **Next:** [[statics/09-beams-and-cables/01-shear-force-and-bending-moment|Shear Force and Bending Moment]].

## Related
<!-- bite: b1899ec1-c691-4435-b05b-0805b2da6979 -->

- [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]]: the balance at each joint

## About this lesson
<!-- bite: 4b72bd80-7825-4972-b2b1-e2b65722952f -->

**Level:** Foundation. **Covers:** trusses, tension and compression, determinacy, the method of joints, zero-force members, the method of sections, and simple frames. Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_113.py`.
