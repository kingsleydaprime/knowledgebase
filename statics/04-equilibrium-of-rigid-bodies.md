---
id: 323b5d6d-842b-42f4-9856-1db6ec04d53b
---

# Equilibrium of Rigid Bodies

**A body with real size can be pushed at one end and held at the other, so to keep it still you must stop it turning as well as moving.**

## Before you start
<!-- bite: 60b1ca19-bf5b-4acd-949b-f0b8e475d678 -->

- You can balance forces and moments on a plank: [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].
- You know that every push has an equal push back: [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]].

**What you will be able to do after this lesson:**

1. Say when a body can be treated as a point.
2. Name the forces that a roller, a hinge and a built-in end can give.
3. Draw a free-body diagram of a beam, a ladder or a crane arm.
4. Find every unknown support force.
5. Say when three equations are not enough.

## Particle or rigid body?
<!-- bite: ecca8cd8-ef31-4d26-9329-f90170c8f19e -->

> **A particle is a body whose size doesn't matter, so all the forces on it act at one point. A rigid body has size, and it doesn't bend or stretch when forces act on it.**

A lamp on two wires can be drawn as a dot: a particle. A door can't, because it matters whether you push near the hinge or at the handle.

- **Particle:** two conditions, $\sum F_x = 0$ and $\sum F_y = 0$.
- **Rigid body:** the same two, and also $\sum M = 0$.

![A lamp drawn as a dot with three forces through it, and a door with its forces at different places.](images/rig-two.svg)

## What a support can do
<!-- bite: a308bc30-3ab7-4c83-9d9b-565d948d5514 -->

Ask one question at each support: **which movements does it stop?** For each movement it stops, it can give one unknown force.

| Support | It stops | It gives |
| :--- | :--- | :--- |
| **Roller**, or a smooth surface | moving into the surface | 1 force, at right angles to the surface |
| **Cable** | moving away along the cable | 1 pull along the cable |
| **Pin**, also called a **hinge** | moving in any direction | 2 forces, $H$ across and $V$ up |
| **Fixed end**, also called **built-in** | moving and turning | 2 forces and 1 moment $M$ |

![A roller with one arrow, a hinge with two, and a fixed end with two arrows and a turning arrow.](images/rig-supports.svg)

## The free-body diagram
<!-- bite: 3bd24e82-a564-4889-8957-f005df2e371e -->

> **A free-body diagram is a drawing of one body on its own, with every outside force that acts on it.**

"Free" means cut loose: take away the ground, the wall and the ropes, and put an arrow where each one was.

1. The **weight**, at the balance point (the middle of an even beam).
2. Every **load**.
3. The forces from every **support** you removed.

Leave out the forces that the body puts on other things. If you don't know a direction, pick one: a negative answer means the other way.

![A ladder against a wall, and then the ladder alone with its forces.](images/rig-fbd.svg)

## Can three equations do it?
<!-- bite: ca097883-ab7e-46a2-b76c-7b08a28e8c38 -->

In one plane there are three equations, so they can find three unknowns.

> **A body is statically determinate when the equations of equilibrium are enough to find every support force.**

- **Hinge and roller:** 2 + 1 = 3 unknowns. Determinate.
- **One fixed end:** 3 unknowns. Determinate.
- **Two hinges:** 4 unknowns. Statically **in**determinate: you would also need to know how the beam bends.
- **Two rollers:** only 2 unknowns, and nothing stops the beam rolling away.

![Four beams on different supports, with 3, 3, 4 and 2 unknown support forces.](images/rig-count.svg)

## The method on one page
<!-- bite: de226e2a-b170-465a-a3e6-dd7bd4f8cd30 -->

1. **Draw** the free-body diagram.
2. **Count** the unknowns. Three or fewer: go on.
3. **Split** every slanted force into an across part and an up part.
4. **Moments about the hinge.** Both hinge forces drop out, and one unknown is left.
5. **Across**: left = right. **Up**: up = down.
6. **Check** with moments about another point.

**Shortcut for a slanted force:** the moments of its two parts are easier than its perpendicular distance.
**Trap:** a hinge force is hardly ever along the bar.

## Worked example 1: a particle on a crane
<!-- bite: 3ea0cc2e-20ac-4d14-a0e1-f303d46d04ba -->

A crane holds a 300 N load at a joint. A cable pulls the joint up and to the left along a slope of 3 up for 4 across. A level arm pushes it to the right. Find the tension $T$ and the push $C$.

All the forces meet at the joint, so it is a particle. The slope 3, 4, 5 gives $\sin\theta = 0.6$ and $\cos\theta = 0.8$. The unknowns $T = ?$ and $C = ?$

$$\begin{aligned}
T\sin\theta &= W &&\text{put the values in} \\
0.6\,T &= 300 &&\text{divide both sides by 0.6} \\
T &= \mathbf{500 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
C &= T\cos\theta &&\text{put the values in} \\
&= 500 \times 0.8 &&\text{multiply} \\
&= \mathbf{400 \text{ N}}
\end{aligned}$$

![The joint of the crane, with 300 N down, 500 N along the cable and 400 N from the arm.](images/rig-ex1.svg)

## Worked example 2: a beam with a slanted load
<!-- bite: 227b0a48-dded-4bd0-a87e-ecd81dd09bdb -->

A light beam 8 m long has a hinge at $A$ and a roller at $B$. A 500 N force acts 3 m from $A$. It points down and to the right, with $\sin\theta = 0.8$ and $\cos\theta = 0.6$. Find the support forces.

**Split the load:** down $500 \times 0.8 = 400$ N, and across $500 \times 0.6 = 300$ N. The unknowns $R_B = ?$, $V = ?$ and $H = ?$

**Moments about $A$** (the across part passes through $A$, so it has none):

$$\begin{aligned}
8R_B &= 400 \times 3 &&\text{multiply} \\
8R_B &= 1200 &&\text{divide both sides by 8} \\
R_B &= \mathbf{150 \text{ N}}
\end{aligned}$$

**Up:** $V = 400 - 150 = \mathbf{250 \text{ N}}$. **Across:** $H = \mathbf{300 \text{ N}}$, to the left.

**The whole hinge force:**

$$\begin{aligned}
R_A &= \sqrt{H^2 + V^2} &&\text{put the values in} \\
&= \sqrt{300^2 + 250^2} &&\text{square, and add} \\
&= \sqrt{152\,500} &&\text{take the root} \\
&= \mathbf{391 \text{ N}}
\end{aligned}$$

![The beam with 400 N down and 300 N across at 3 m, and 250 N, 300 N and 150 N at the supports.](images/rig-ex2.svg)

## Worked example 3: a balcony
<!-- bite: 05a956bb-58b4-4cf8-b1ab-2e587dd0cf0a -->

A balcony beam sticks out 2 m from a wall and is built into it. The beam weighs 600 N. A person of 800 N stands at the free end. What must the wall supply?

A beam fixed at one end and free at the other is a **cantilever**. The unknowns are the upward force $V = ?$ and the moment $M = ?$ (Nothing pushes across, so $H = 0$.)

$$\begin{aligned}
V &= \text{beam} + \text{person} &&\text{put the values in} \\
&= 600 + 800 &&\text{add} \\
&= \mathbf{1400 \text{ N}}
\end{aligned}$$

**Moments about the wall.** The weight acts at the middle, 1 m out:

$$\begin{aligned}
M &= 600 \times 1 + 800 \times 2 &&\text{multiply} \\
&= 600 + 1600 &&\text{add} \\
&= \mathbf{2200 \text{ N m}}
\end{aligned}$$

This is why balcony steel must run deep into the wall. Without that moment, the balcony swings down like a trapdoor.

![The balcony with 600 N at 1 m and 800 N at 2 m, and the wall's upward force and turning moment.](images/rig-ex3.svg)

## Worked example 4: a man on a ladder
<!-- bite: d4cc0985-06e3-4b42-9fd3-3d70bdd70e7a -->

A ladder 5 m long weighs 200 N. Its foot is on rough ground, 3 m from a smooth wall, so its top is 4 m up. A 600 N man stands 4 m along it from the foot. Find the push $S$ of the wall, the push $N$ of the ground, and the friction $F$.

**Distances across from the foot:** the ladder's middle is 1.5 m, and the man is at $\frac{4}{5}$ of 3 m, which is 2.4 m. The unknowns $S = ?$, $N = ?$ and $F = ?$

**Moments about the foot** (both ground forces drop out):

$$\begin{aligned}
4S &= 200 \times 1.5 + 600 \times 2.4 &&\text{multiply} \\
4S &= 300 + 1440 &&\text{add} \\
4S &= 1740 &&\text{divide both sides by 4} \\
S &= \mathbf{435 \text{ N}}
\end{aligned}$$

**Up:** $N = 200 + 600 = \mathbf{800 \text{ N}}$. **Across:** $F = S = \mathbf{435 \text{ N}}$, toward the wall.

The higher he climbs, the bigger $S$ gets, and the more friction the foot needs. That is why ladders slip when you are near the top.

![The ladder with 435 N at the wall, 800 N and 435 N at the foot, 200 N at its middle and 600 N at the man.](images/rig-ex4.svg)

## Worked example 5: a shop sign
<!-- bite: ddd695e4-2c6d-4c40-befc-53e5ec04f187 -->

A bar 2 m long and weighing 100 N is hinged to a wall. A 250 N sign hangs from its free end. A cable runs from that end to the wall, 1.5 m above the hinge. Find the tension, and the force at the hinge.

The cable is $\sqrt{2^2 + 1.5^2} = 2.5$ m long, so $\sin\theta = \frac{1.5}{2.5} = 0.6$ and $\cos\theta = 0.8$. The unknowns $T = ?$, $H = ?$ and $V = ?$

**Moments about the hinge:**

$$\begin{aligned}
T\sin\theta \times 2 &= 100 \times 1 + 250 \times 2 &&\text{put 0.6 in, and multiply} \\
1.2\,T &= 600 &&\text{divide both sides by 1.2} \\
T &= \mathbf{500 \text{ N}}
\end{aligned}$$

**Across:** $H = T\cos\theta = 500 \times 0.8 = \mathbf{400 \text{ N}}$, away from the wall.

**Up:**

$$\begin{aligned}
V + T\sin\theta &= 100 + 250 &&\text{put 500 × 0.6 in, and add} \\
V + 300 &= 350 &&\text{take 300 from both sides} \\
V &= \mathbf{50 \text{ N}}
\end{aligned}$$

![The sign bar with the cable pulling 500 N, 400 N and 50 N at the hinge, and the loads 100 N and 250 N.](images/rig-ex5.svg)

## Worked example 6: a support that must pull down
<!-- bite: f60c5fa6-4ee1-44e6-8ac7-fa986395aad3 -->

A 6 m beam weighs 240 N. It rests on a support at $A$ (the left end) and another at $C$, 4 m from $A$. A load of 400 N hangs at the far end. Find both support forces. The unknowns $R_C = ?$ and $R_A = ?$

**Moments about $A$:**

$$\begin{aligned}
4R_C &= 240 \times 3 + 400 \times 6 &&\text{multiply, and add} \\
4R_C &= 3120 &&\text{divide both sides by 4} \\
R_C &= \mathbf{780 \text{ N}}
\end{aligned}$$

**Up:**

$$\begin{aligned}
R_A + R_C &= 240 + 400 &&\text{put 780 in, and add} \\
R_A + 780 &= 640 &&\text{take 780 from both sides} \\
R_A &= \mathbf{-140 \text{ N}}
\end{aligned}$$

The minus sign means that $A$ must pull **down** with 140 N. So resting is not enough: the beam must be bolted down at $A$, or it tips over $C$.

![The beam with 780 N up at C and 140 N down at A.](images/rig-ex6.svg)

## Common pitfalls
<!-- bite: 9002c664-2db9-4bbc-b400-274cf4448e92 -->

1. **Giving a roller a sideways force.** It would just roll.
2. **Forgetting $H$ at a hinge.** If anything pushes across, something must push back.
3. **Forgetting the moment at a fixed end.** Two forces alone can't stop it turning.
4. **Changing a minus sign to a plus.** The minus is telling you something: the arrow points the other way.
5. **Measuring along the ladder.** For a weight, the distance is measured **across**.

## Check your understanding
<!-- bite: 24ee3a53-b320-444a-9316-bcc267d6c3f2 -->

1. <!-- q: mcq id="6f5d5abc" -->
   How many unknown forces and moments can a fixed (built-in) end give, in one plane?

   - [ ] 1
   - [ ] 2
   - [x] 3
   - [ ] 4

   <details><summary>Answer</summary>

   A force across, a force up, and a moment. It stops moving in both directions, and turning.

   </details>

2. <!-- q: mcq id="513a0b3f" -->
   A beam rests on two hinges, one at each end. Why can't the three equations of equilibrium find all its support forces?

   - [ ] The beam isn't in equilibrium
   - [x] There are four unknowns
   - [ ] Hinges give no forces
   - [ ] Moments can't be taken about a hinge

   <details><summary>Answer</summary>

   Each hinge gives 2 unknowns, which makes 4. The beam is statically indeterminate.

   </details>

3. <!-- q: gap id="96a6e913" answers="particle;moments|moment" -->
   A body whose size doesn't matter is called a ___. For a rigid body, the ___ must balance too.

   <details><summary>Answer</summary>

   A particle has all its forces at one point, so nothing can turn it.

   </details>

4. <!-- q: open id="a86d4ceb" -->
   Why do we usually take moments about a hinge?

   <details><summary>Answer</summary>

   A hinge has two unknown forces. Both pass through the hinge, so neither has a moment about it. That leaves one equation with one unknown.

   </details>

5. <!-- q: open id="879103ec" -->
   You find a support force of −90 N after drawing it pointing up. What does this mean?

   <details><summary>Answer</summary>

   The support pulls down with 90 N. If it can only push (the beam just rests on it), the beam lifts off and tips.

   </details>

## Check your understanding: worked problems
<!-- bite: 8b9b33c3-fee6-4bdd-bfa3-991455ab5f1d -->

1. <!-- q: open id="fecdd86d" -->
   A beam 10 m long weighs 400 N. It has a hinge at $A$ and a roller at $B$, at its ends. A load of 600 N hangs 2 m from $A$. Find both support forces.

   <details><summary>Answer</summary>

   Moments about $A$, with the weight at 5 m:

   $$\begin{aligned}
   10R_B &= 600 \times 2 + 400 \times 5 &&\text{multiply, and add} \\
   10R_B &= 3200 &&\text{divide both sides by 10} \\
   R_B &= \mathbf{320 \text{ N}}
   \end{aligned}$$

   Up: $R_A = 600 + 400 - 320 = \mathbf{680 \text{ N}}$. Nothing pushes across, so $H = 0$.

   </details>

2. <!-- q: open id="8910a1be" -->
   A flagpole arm sticks out 3 m from a wall and is built into it. It weighs 80 N, and a flag of 50 N hangs from its end. Find the force and the moment at the wall.

   <details><summary>Answer</summary>

   $V = 80 + 50 = \mathbf{130 \text{ N}}$ up.

   $$\begin{aligned}
   M &= 80 \times 1.5 + 50 \times 3 &&\text{multiply} \\
   &= 120 + 150 &&\text{add} \\
   &= \mathbf{270 \text{ N m}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="89350c86" -->
   A ladder 6.5 m long weighs 240 N. It leans on a smooth wall with its foot 2.5 m from the wall, on rough ground. Find the push of the wall and the friction at the foot.

   <details><summary>Answer</summary>

   The top is $\sqrt{6.5^2 - 2.5^2} = 6$ m up. Moments about the foot:

   $$\begin{aligned}
   6S &= 240 \times 1.25 &&\text{multiply} \\
   6S &= 300 &&\text{divide both sides by 6} \\
   S &= \mathbf{50 \text{ N}}
   \end{aligned}$$

   Across: the friction is also $\mathbf{50 \text{ N}}$, toward the wall.

   </details>

4. <!-- q: exact id="e35f0130" answer="650" accept="650 N|650N" -->
   A level bar 4 m long, of weight 120 N, is hinged to a wall. A 200 N load hangs from its free end. A cable from that end pulls up at an angle $\theta$ to the bar, with $\sin\theta = 0.4$. Find the tension in newtons.

   <details><summary>Answer</summary>

   Moments about the hinge:

   $$\begin{aligned}
   T\sin\theta \times 4 &= 120 \times 2 + 200 \times 4 &&\text{put 0.4 in, and multiply} \\
   1.6\,T &= 1040 &&\text{divide both sides by 1.6} \\
   T &= \mathbf{650 \text{ N}}
   \end{aligned}$$

   </details>

5. <!-- q: open id="a6638860" -->
   A gate 3 m wide weighs 180 N, which acts at its middle. It hangs from two hinges, 1.2 m apart, one above the other. The bottom hinge only pushes sideways. Find that push.

   <details><summary>Answer</summary>

   Moments about the top hinge. The bottom hinge is 1.2 m below it, and the weight acts 1.5 m across from it.

   $$\begin{aligned}
   1.2\,P &= 180 \times 1.5 &&\text{multiply} \\
   1.2\,P &= 270 &&\text{divide both sides by 1.2} \\
   P &= \mathbf{225 \text{ N}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 79ffe24c-7bd1-4b9d-a8b3-0af3bfc781b1 -->

1. <!-- card: id="23bb50f3" --> What is a rigid body?

   <details><summary>Answer</summary>

   A body that has size, and that doesn't bend or stretch when forces act on it.

   </details>

2. <!-- card: id="7ed0f017" --> What forces can a hinge give?

   <details><summary>Answer</summary>

   Two: one across and one up. It gives no moment.

   </details>

3. <!-- card: id="e820879c" --> What can a fixed end give?

   <details><summary>Answer</summary>

   A force across, a force up, and a moment.

   </details>

4. <!-- card: id="eee37eb0" --> What is a free-body diagram?

   <details><summary>Answer</summary>

   A drawing of one body on its own, with every outside force that acts on it.

   </details>

5. <!-- card: id="a155fa4f" --> What does statically determinate mean?

   <details><summary>Answer</summary>

   The equations of equilibrium are enough to find every support force.

   </details>

6. <!-- card: id="64c06a17" --> What is a cantilever?

   <details><summary>Answer</summary>

   A beam that is fixed at one end and free at the other.

   </details>

## Before moving on
<!-- bite: 8c10051a-4160-4394-9b99-6e302ba7a8b5 -->

You are done when you can, with the lesson closed:

- [ ] Draw what a roller, a hinge and a fixed end can give.
- [ ] Find the wall's push on a ladder with a man on it.
- [ ] Explain a negative support force.

So far, every load pressed at one point. But sand on a beam, or water on a wall, presses everywhere at once. **Next:** [[statics/05-distributed-forces|Distributed Forces]].

## Related
<!-- bite: 94162f01-f55e-4e39-a82a-0f7d9f52a04c -->

- [[statics/08-trusses-and-structures|Trusses and Structures]]: many bars that hold each other up
- [[statics/10-friction|Friction]]: whether the ladder's foot can really hold

## About this lesson
<!-- bite: 4b58bbdf-b92d-4a6d-99cb-914b0389418e -->

**Level:** Foundation. **Covers:** particles and rigid bodies, supports and their reactions, free-body diagrams, statical determinacy, and beams, cantilevers, ladders, hinged bars and overhangs. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_113.py`.
