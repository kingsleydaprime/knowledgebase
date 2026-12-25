---
id: 31fd1258-e328-46ed-9532-3b5a4c9a6439
---

# Compliant Motion and Obstacle Avoidance

**Obstacle avoidance is planning a robot's path so it reaches its target without hitting anything, often with an artificial potential field that pulls it towards the goal and pushes it away from obstacles; constrained and compliant motion is moving while respecting joint limits, workspace limits and contact with surfaces.**

A robot vacuum steering round a chair leg, a warehouse robot keeping clear of people, and an arm wiping a table without crushing it are all doing this: getting to the goal while respecting what is in the way.

## Before you start
<!-- bite: ad2fca46-b7ed-4deb-99e0-5e44fa15d1db -->

You should know forward and inverse kinematics and reachability ([[mechatronics/30-forward-and-inverse-kinematics|Forward and Inverse Kinematics]]), and singularities ([[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]]). Distance between two points, √((x₂ − x₁)² + (y₂ − y₁)²), and the idea of a gradient (the direction in which a function rises fastest).

After this lesson you will be able to:

1. compute straight-line distances and the repulsive potential around an obstacle;
2. explain potential-field path planning, including its local-minimum trap;
3. handle joint limits and workspace constraints, and explain compliance as a spring–damper behaviour.

## What this last lesson adds
<!-- bite: fb20b8de-1ead-40b4-a38f-d5445f2011ca -->

Everything so far assumed empty space: the target was a point, and the arm went straight there. The T_6 tutorials put things in the way — an obstacle, joint limits, a wall the hand must not pass — and ask the robot to cope. That is **constrained motion**. And when the robot must touch something, like a table or a workpiece, it should give a little rather than fight — that is **compliant motion**.

The running example is **T_6 Q1**: a mobile robot going from (1.0, 2.0) to (5.0, 6.0), with a circular obstacle of radius 1.0 m at (3.0, 4.0), and a top speed of 1.0 m/s.

## Think of it like this
<!-- bite: b8cf652d-ab8b-4170-810a-59731149d90d -->

Imagine the target is a magnet pulling a marble across a table, and the obstacle is a magnet of the same pole, pushing the marble away. Let go, and the marble rolls towards the target and curves round the obstacle on its own. Nobody plans the curve; it just follows the pushes and pulls. That is a potential field.

**Where the analogy stops working.** If the obstacle sits exactly on the straight line between marble and target, the push and the pull can balance perfectly, and the marble stops dead in front of the obstacle — stuck. Real planners have to watch for that.

## Step 1: the straight-line distance
<!-- bite: 781eeaf4-4761-4fd2-8682-c15e349fd374 -->

Always start with the direct distance — it is the best you could possibly do, and it tells you the minimum time.

$$d = \sqrt{(x_d - x_0)^2 + (y_d - y_0)^2} = \sqrt{(5 - 1)^2 + (6 - 2)^2} = \sqrt{32} = 5.66\ \text{m}$$

At the top speed of 1.0 m/s, no path can take less than 5.66 s. But check the line itself: it runs along y = x + 1, and the obstacle's centre (3, 4) is **on it**. The straight path drives straight through the obstacle, so a detour is unavoidable.

## Worked example 1: straight-line distance and minimum time (fresh)
<!-- bite: 3fbac906-05a3-4190-8110-e15f748fb8ff -->

**Formula.** $d = \sqrt{(x_d - x_0)^2 + (y_d - y_0)^2}$; minimum time $= d / v_{max}$.

**Knowns:** start $(2, 1)$, target $(5, 5)$, top speed $2\ \text{m/s}$. **Want:** $d$ and minimum time $= ?$

**Put in the values:** $d = \sqrt{3^2 + 4^2} = \mathbf{5.0\ \text{m}}$ (the 3-4-5 triangle); time $\ge 5.0/2 = \mathbf{2.5\ \text{s}}$. The straight line has slope $4/3$; check it against any obstacle's centre/radius before celebrating — distance-first is a lower bound and a collision warning in one subtraction.

![Worked example 1: straight line from (2,1) to (5,5) is 5.0 m, minimum time 2.5 s at 2 m/s](images/robot-avoid-we1.svg)

## Seeing the path and the field
<!-- bite: b39c19e5-32b2-4d13-8372-26da3674ce55 -->

The straight line from (1, 2) to (5, 6) is the 5.66 m distance; the potential field below bends the path round the obstacle.

![Potential-field path planning from (1, 2) to (5, 6) around a circular obstacle of radius 1 m at (3, 4). The straight line passes through the obstacle centre; gradient descent started exactly on that line stalls in front of the obstacle, while a start just off the line slides round it and reaches the target](images/robot-potential-field.svg)

## Step 2: potential fields
<!-- bite: 741fce6c-d890-47c8-a93f-fcc8c569a3f0 -->

A **potential field** gives every point a "height": low at the goal, high near obstacles. The robot simply rolls downhill, moving along the negative gradient — the direction the height falls fastest.

1. The **attractive potential** pulls towards the goal, $U_{\text{att}} = \tfrac{1}{2} k_a \lVert x - x_d \rVert^2$, a bowl centred on the target.
2. The **repulsive potential**, as the tutorial gives it, pushes away from an obstacle — but only within a threshold distance r₀:

$$U_{rep}(r) = \frac{k_r}{2}\left(\frac{1}{r} - \frac{1}{r_0}\right)^2 \quad\text{for } r \le r_0, \qquad U_{rep} = 0 \text{ for } r > r_0$$

where r is the distance between the robot and the obstacle. As r shrinks, 1/r grows, so the potential climbs steeply — an invisible wall.

## Step 3: the potential at a point
<!-- bite: 18724c50-0e58-4bfe-ac92-ed3ad3e28f13 -->

**T_6 Q1(c):** $k_r = 10$ and $r_0 = 1.5$ m. Find the potential at (4.0, 5.0).

The distance to the obstacle's centre is r = √((4 − 3)² + (5 − 4)²) = √2 = 1.414 m. That is less than r₀ = 1.5, so the field is active:

$$U_{rep} = \frac{10}{2}\left(\frac{1}{1.414} - \frac{1}{1.5}\right)^2 = 5\,(0.7071 - 0.6667)^2 = 0.0082$$

The tutorial gives no attractive constant, so the "total" here is just the repulsive part; with an attractive field you would add ½k_a × (distance to goal)².

Notice the assumption: r was measured to the obstacle's **centre**. If you measure to its **surface** instead (r = 1.414 − 1.0 = 0.414 m), the same formula gives 15.27 — a very different number. The tutorial measures between robot and obstacle positions, so use the centre, and state it.

## Worked example 2: repulsive potential, fresh numbers (and the cut-off)
<!-- bite: 6841dd0a-1534-419c-a86c-ff4ce1d7ad53 -->

**Formula.** $U_{rep} = \frac{k_r}{2}\left(\frac1r - \frac1{r_0}\right)^2$ for $r \le r_0$, else $0$.

**Knowns:** $k_r = 20$, $r_0 = 2.0\ \text{m}$; robot at $r = 1.0\ \text{m}$ (centre convention, stated), then at $r = 2.5\ \text{m}$. **Want:** both $U_{rep} = ?$

**Put in the values:** at $1.0\ \text{m}$: $10 \times (1 - 0.5)^2 = \mathbf{2.5}$. At $2.5\ \text{m} > r_0$: $\mathbf{0}$ exactly — the field switches off, it does not fade. Reporting a small nonzero value beyond $r_0$ (by evaluating the formula anyway) is the cut-off slip of pitfall 2.

![Worked example 2: repulsive potential 2.5 at r = 1 m with kr = 20, r0 = 2 m, and zero beyond r0](images/robot-avoid-we2.svg)

## Worked example 3: total potential at a point
<!-- bite: f22cd6ea-dbf3-4564-aff3-626568bb4398 -->

**Formula.** $U = U_{att} + U_{rep}$ with $U_{att} = \tfrac12 k_a \|x - x_d\|^2$.

**Knowns:** robot at $(2, 3)$, goal $(5, 6)$, $k_a = 2$; obstacle repulsion as in worked example 2 but at $r = 1.5\ \text{m}$. **Want:** both parts and total $= ?$

**Put in the values:** distance to goal $= \sqrt{9 + 9} = 4.24\ \text{m}$, so $U_{att} = \tfrac12 \times 2 \times 18 = \mathbf{18.0}$; $U_{rep} = 10 \times (1/1.5 - 1/2)^2 = 10 \times (0.167)^2 = \mathbf{0.28}$; total $\approx \mathbf{18.3}$. Far from the obstacle the attractive bowl dominates — which is precisely why its pull can balance the repulsion into the local minimum of step 3's picture when geometry aligns.

![Worked example 3: at this point attractive potential 18.0 dominates repulsive 0.278, total 18.28](images/robot-avoid-we3.svg)

## Seeing the field at work
<!-- bite: 4df2351f-2dd0-4783-8bed-ead58be1529e -->

Here are two robots rolling down the field from Q1 (the paths use distance from the obstacle's surface, so the barrier is infinite at the surface):

![Potential-field path planning from (1, 2) to (5, 6) around a circular obstacle of radius 1 m at (3, 4). The straight line passes through the obstacle centre; gradient descent started exactly on that line stalls in front of the obstacle, while a start just off the line slides round it and reaches the target](images/robot-potential-field.svg)

The blue robot starts 0.15 m off the line: the push from the obstacle has a sideways part, which slides it round, and it reaches the goal. The red robot starts **exactly** on the line: the push and the pull point exactly opposite, balance at about (2.02, 3.02), and it stops — a **local minimum**.

## The local-minimum trap
<!-- bite: 0af83ee8-5852-45cc-a396-901e46d9ab6e -->

That stall is the famous weakness of potential fields. Wherever the attractive and repulsive forces cancel, the gradient is zero and the robot thinks it has arrived. Fixes include:

1. **Add a small random or sideways nudge** when the robot stops short of the goal.
2. **Add a rotational (vortex) field** around obstacles, so the push always has a sideways part.
3. **Plan globally first** (a road map or grid search) and use the field only for the local motion.

## T_6 Q3: a robot inside the obstacle zone
<!-- bite: eb6cf1c7-e3df-4f25-b41b-8984fc3af1a9 -->

Q3 moves a 3-joint arm's hand from (0, 0) to (5.0, 5.0) past a circular obstacle of radius 1.5 m at (2.5, 3.0), with $k_r = 100$ and $r_0 = 2.0$ m.

1. **Straight-line distance:** √(25 + 25) = 7.07 m.
2. **Potential at the robot's position (2.0, 2.5):** r = √(0.25 + 0.25) = 0.707 m, so U = 50(1/0.707 − 1/2.0)² = 50(1.414 − 0.5)² = **41.8**.
3. **Potential at the obstacle's centre (2.5, 3.0):** r = 0, and 1/r → ∞, so **U → ∞**.

How does this affect the motion? The robot's position is only 0.707 m from the centre of a 1.5 m obstacle — it is **inside** the obstacle's outline, so the plan has already failed to keep clear. The huge potential pushes it hard away from the centre, down and to the left, which is directly **away** from the target at (5, 5). It must back off and go round before it can make progress, and the infinite potential at the centre guarantees the field never drives it through.

## Constrained motion: check the reach first
<!-- bite: bb246880-653d-4be3-a6dd-a1950dfad122 -->

**T_6 Q2:** a 3-link arm with l = (1.0, 1.5, 1.0) m and joint limits θ₁ ∈ [0°, 90°], θ₂ ∈ [0°, 180°], θ₃ ∈ [0°, 120°] must put its hand at (3.0, 2.0).

Before any IK, check reachability ([[mechatronics/30-forward-and-inverse-kinematics|lesson 30]]):

$$R_{max} = 1.0 + 1.5 + 1.0 = 3.5\ \text{m} \qquad d = \sqrt{3^2 + 2^2} = 3.61\ \text{m}$$

$d > R_{\max}$: **the target is out of reach**, whatever the joint limits. So no joint angles solve part (a). The best the arm can do is stretch straight towards it: θ₁ = atan2(2, 3) = 33.7°, θ₂ = θ₃ = 0 — which is within all three limits, but is also an arm singularity, so it can do nothing in that direction once there.

## Seeing the reach check
<!-- bite: 4ea3af41-0567-43e8-b125-f90d6ad0527f -->

The target lies just outside the circle the arm can reach, so no joint angles solve it; the best pose is stretched straight towards it.

![Reach check for tutorial T_6 Q2: a three-link arm with links 1.0, 1.5 and 1.0 m can reach at most 3.5 m from its base, shown as a circle. The target (3.0, 2.0) is 3.61 m away, just outside the circle, so it cannot be reached; the best the arm can do is stretch straight towards it at 33.7 degrees](images/sweep-t6-reach.svg)

## Constrained optimisation for joint and workspace limits
<!-- bite: 9e0d781a-e2e0-485a-bc18-33a08026a06b -->

When the target *is* reachable but a solution breaks a limit, turn IK into a **constrained optimisation**:

$$\min_{q}\;\lVert x(q) - x_d\rVert^2 \quad\text{subject to}\quad q_{i,min} \le q_i \le q_{i,max}, \quad x(q) \le x_{max}$$

Practical ways to solve it:

1. **Clamp** each joint into its range after every iteration (projected gradient).
2. **Use the redundancy**: with spare joints, the null-space term from [[mechatronics/32-redundancy-and-singularities|lesson 32]] can push joints away from their limits while the hand still tracks the target.
3. **Add a barrier** to the cost, like the repulsive potential, that grows steeply as a joint nears its limit or the hand nears $x_{\max} = 4.0$ m (Q2(c)) — so the path bends away before it violates the constraint.

## Worked example 4: limits choose between IK solutions (traced)
<!-- bite: 0941dd17-cfb9-4489-80a2-a48ee13f5afc -->

A traced constrained choice, using [[mechatronics/30-forward-and-inverse-kinematics|lesson 30]]'s two solutions. Target $(1, 1)$ with unit links has $(\theta_1, \theta_2) = (0^\circ, 90^\circ)$ and $(90^\circ, -90^\circ)$.

**Formula (the constraint test).** Accept a solution only if every joint satisfies its limits; among accepted, optimise as before.

**Knowns:** joint 1 limited to $\theta_1 \le 45^\circ$. **Want:** which solution is admissible $= ?$

**Put in the values:** $(0^\circ, 90^\circ)$ — $\theta_1 = 0 \le 45^\circ$ ✓ keep. $(90^\circ, -90^\circ)$ — $\theta_1 = 90^\circ > 45^\circ$ ✗ reject. The constrained optimum is the first pose, reached by filtering the unconstrained solution set — the discrete version of the clamped/barrier optimisation above. Limits do not perturb IK here; they *select* it.

![Worked example 4: two IK poses for target (1,1); a theta1 limit of 45 degrees keeps (0, 90) and rejects (90, -90)](images/robot-avoid-we5.svg)

## Compliance: a robot that gives
<!-- bite: c4b23cdf-1e5a-4243-b3ec-50766f9c5de5 -->

When a robot touches something, a pure position controller is dangerous: if the table is 1 mm higher than the model says, the controller pushes harder and harder to reach a position it cannot. **Compliant** control makes the hand behave like a **spring and damper** instead:

$$F = K\,(x_d - x) + B\,(\dot{x}_d - \dot{x})$$

Remember the mass–spring–damper of [[mechatronics/14-translational-systems|lesson 14]]? This is the same element laws, now programmed into the controller. Small K makes the hand soft (good for contact); large K makes it stiff (good for accuracy in free space). **Hybrid position/force control** goes further: control force in the direction you touch (pressing on the table) and position in the directions you move (sliding across it).

## Worked example 5: compliant force, soft vs stiff
<!-- bite: e4a13637-acec-4f24-8933-8aeeadc8f64b -->

**Formula.** $F = K(x_d - x) + B(\dot{x}_d - \dot{x})$.

**Knowns:** position error $x_d - x = 0.01\ \text{m}$ (table 1 cm high), velocity error $0.05\ \text{m/s}$, $B = 20\ \text{N·s/m}$; compare $K = 200$ vs $2000\ \text{N/m}$. **Want:** contact force $= ?$

**Put in the values:** soft: $200 \times 0.01 + 20 \times 0.05 = 2 + 1 = \mathbf{3.0\ \text{N}}$; stiff: $2000 \times 0.01 + 1 = \mathbf{21\ \text{N}}$ — same table, same error, seven times the force. Compliance gain $K$ is a safety dial measured in newtons per metre of modelling mistake.

![Worked example 5: compliant force 3.0 N with soft K = 200 versus 21 N with stiff K = 2000 for the same 1 cm error](images/robot-avoid-we4.svg)

## Seeing compliance
<!-- bite: 861672a8-00cf-4289-872c-78724ec01f4b -->

The controller joins the hand to its desired position by a virtual spring K and damper B. Touching a higher table compresses the spring, so the force stays limited.

![Compliant control: the robot hand is joined to its desired position x_d by a virtual spring K and damper B, programmed into the controller. When the hand meets a table that is higher than expected, the spring is compressed and pushes with a limited force F = K (x_d minus x) plus B times the velocity difference, instead of driving harder and harder. Small K is soft, large K is stiff](images/sweep-compliance.svg)

## Terms used in constrained motion
<!-- bite: ab5108fe-3e6e-49d9-a94c-5b6a89808f87 -->

1. **Potential field**: this is a function giving each point a "height", low at the goal and high near obstacles, which the robot descends.
2. **Attractive potential**: this is the part of the field that pulls towards the goal, usually $U_{\text{att}} = \tfrac{1}{2} k_a \lVert x - x_d \rVert^2$.
3. **Repulsive potential**: this is the part that pushes away from obstacles within a distance $r_0$, here $U_{\text{rep}} = \frac{k_r}{2}\left(\frac{1}{r} - \frac{1}{r_0}\right)^2$.
4. **Local minimum**: this is a point where the forces cancel short of the goal, so a gradient-following robot stops there.
5. **Constrained optimisation**: this is minimising a cost (such as distance to the target) while obeying limits (joint ranges, workspace bounds).
6. **Compliance**: this is a robot's ability to give under contact force, instead of rigidly holding position.
7. **Impedance control**: this is making the robot behave like a chosen spring–damper, $F = K(x_d - x) + B(\dot{x}_d - \dot{x})$.

## Common pitfalls and traps
<!-- bite: 709e7797-4625-4522-af02-bfe55580405b -->

- **Skipping the straight-line check.** It gives the minimum time and shows whether the direct path hits the obstacle.
- **Forgetting the r₀ cut-off.** Beyond r₀ the repulsive potential is zero, not small.
- **Measuring r inconsistently.** State whether r is to the obstacle's centre or its surface; the numbers differ enormously.
- **Trusting a potential field blindly.** It can stall in a local minimum, especially when the obstacle sits on the straight line.
- **Solving IK before checking reach.** In T_6 Q2 no joint limits matter, because the target is out of reach.
- **Using stiff position control for contact tasks.** Use compliance so small model errors do not become large forces.

## Limits: fields locally, compliance carefully
<!-- bite: 3bd2ae44-681e-43b9-8fbf-4d69754dfdae -->

- **Potential fields are local.** Gradient descent sees no global structure; local minima (worked example 3's balance point) and oscillation corridors are inherent. Global planning first (roadmaps, grids), field second, is the robust stack — whether those planners exist is a later course topic, named in Related.
- **Radius convention is load-bearing.** Centre-measured $r$ vs surface-measured $r$ changed Q1(c)'s answer from $0.0082$ to $15.27$. State the convention in every potential calculation, as T_6 Q3's inside-the-obstacle case shows why.
- **Compliance trades accuracy for safety.** Soft $K$ caps contact force (worked example 5) but lets position drift under load. Hybrid position/force splits the directions; the split itself needs care at contact transitions, beyond this lesson's arithmetic.

## Check your understanding
<!-- bite: 1874816d-230a-4f4d-b102-0b1bb46eff12 -->

Try each one before you open the answer.

1. <!-- q: exact id="32d5dbe3" answer="10" tolerance="0.001" -->
   A robot moves from (0, 0) to (6, 8) in metres. What is the straight-line distance?

   <details><summary>Answer</summary>

   √(6² + 8²) = √100 = 10 m.

   </details>

2. <!-- q: exact id="2bc35787" answer="1.25" tolerance="0.001" -->
   The repulsive potential is $U_{\text{rep}} = \frac{k_r}{2}\left(\frac{1}{r} - \frac{1}{r_0}\right)^2$ for $r \le r_0$. With $k_r = 10$ and $r_0 = 2.0$ m, what is $U_{\text{rep}}$ when the robot is $r = 1.0$ m from the obstacle?

   <details><summary>Answer</summary>

   U = 5 × (1/1 − 1/2)² = 5 × 0.25 = 1.25.

   </details>

3. <!-- q: mcq id="46dbf4fa" -->
   With $k_r = 10$ and $r_0 = 2.0$ m, what is the repulsive potential when the robot is 2.5 m from the obstacle?

   - [x] 0, because 2.5 m is beyond r₀.
   - [ ] 0.05
   - [ ] 1.25
   - [ ] It is infinite.

   <details><summary>Answer</summary>

   Zero. The repulsive field only acts within r₀; beyond it the obstacle has no effect.

   </details>

4. <!-- q: exact id="43a95ed4" answer="3.60555" sigfigs="3" -->
   A 3-link arm with links 1.0, 1.5 and 1.0 m must reach (3.0, 2.0). How far is the target from the base, in metres? (Compare it with the arm's total length.)

   <details><summary>Answer</summary>

   √(9 + 4) = 3.61 m — more than the 3.5 m total length, so the target is unreachable.

   </details>

5. <!-- q: mcq id="f3767082" -->
   A robot following a potential field stops 1 m short of its goal, directly in front of an obstacle that lies on the straight line to the goal. What has happened?

   - [x] It is in a local minimum, where the attractive and repulsive forces cancel.
   - [ ] It has reached the goal.
   - [ ] The repulsive potential has become zero.
   - [ ] Its top speed is too low.

   <details><summary>Answer</summary>

   A local minimum: the pull towards the goal and the push from the obstacle point exactly opposite and balance, so the gradient is zero. A sideways nudge or a vortex field gets it moving again.

   </details>

6. <!-- q: open id="98b05381" -->
   Explain what compliant (impedance) control is, how it relates to the mass–spring–damper model, and why it is used when a robot touches a surface.

   <details><summary>Answer</summary>

   Impedance control makes the robot's hand behave like a programmed spring and damper: $F = K(x_d - x) + B(\dot{x}_d - \dot{x})$, so the force it applies grows with how far and how fast it is from where it wants to be — the same element laws as the spring K and damper f in the mass–spring–damper. When touching a surface, a rigid position controller would push harder and harder if the surface is even slightly out of place, damaging the part or the robot; with compliance, a small position error produces only a small, controlled force, so the robot presses gently and safely. K sets how soft or stiff it feels, B how much it resists fast motion.

   </details>

## Check your understanding: worked problems
<!-- bite: 768482bc-88d9-4211-805e-3d8f4fb69dac -->

Fresh numbers.

1. <!-- q: exact id="73635acd" answer="0.64" tolerance="0.001" -->
   With $k_r = 8$ and $r_0 = 2.5\ \text{m}$, what is $U_{rep}$ at $r = 1.25\ \text{m}$ (centre convention)?

   <details><summary>Answer</summary>

   $U = 4 \times (1/1.25 - 1/2.5)^2 = 4 \times (0.8 - 0.4)^2 = 4 \times 0.16 = \mathbf{0.64}$.

   </details>

2. <!-- q: exact id="9bd1ae8f" answer="10" tolerance="0.01" -->
   Compliant control has $K = 350\ \text{N/m}$, $B = 30\ \text{N·s/m}$, position error $0.02\ \text{m}$, velocity error $0.1\ \text{m/s}$. What contact force, in newtons, results?

   <details><summary>Answer</summary>

   $F = 350 \times 0.02 + 30 \times 0.1 = 7 + 3 = \mathbf{10\ \text{N}}$.

   </details>

3. <!-- q: exact id="da9e79e2" answer="5" tolerance="0.001" -->
   A robot travels from $(2, 1)$ to $(5, 5)$. What is the straight-line distance in metres?

   <details><summary>Answer</summary>

   $\sqrt{3^2 + 4^2} = \mathbf{5\ \text{m}}$ (the same 3-4-5 of worked example 1, recognised in a new start).

   </details>

## Before moving on
<!-- bite: 010439cf-1b53-444e-b961-f9bff7b183a0 -->

You are done when you can compute distances and repulsive potentials (stating where r is measured), explain how a potential field steers a robot and how it gets stuck, check reach before solving constrained IK, and describe compliance as a programmed spring–damper.

Recap: $d = \sqrt{\Delta x^2 + \Delta y^2}$ gives the minimum path and time; $U_{\text{rep}} = \frac{k_r}{2}\left(\frac{1}{r} - \frac{1}{r_0}\right)^2$ inside $r_0$, zero outside; follow $-\nabla U$, watch for local minima; handle limits by clamping, null-space motion or barriers; compliance $F = K(x_d - x) + B(\dot{x}_d - \dot{x})$.

**Next:** this is the last lesson of the subject. Test yourself next: the [[mechatronics/question-bank|Question Bank]] for untimed practice by section, the three 1-hour checkpoints (after [[mechatronics/09-measuring-temperature|lesson 09]], [[mechatronics/18-electrical-systems-and-analogies|lesson 18]] and [[mechatronics/28-supervisory-and-sequential-control|lesson 28]]), and the three 2-hour mock exams listed under “Test yourself” in the [[mechatronics/index|Mechatronics]] index — or revisit the exam topics through the end-of-lesson quizzes.

## Related
<!-- bite: 94b592d0-c396-4e60-b871-4e8cc863231e -->

- Previous: [[mechatronics/36-multi-fingered-grasping|36 — Multi-Fingered Grasping]] — the hand this lesson now moves compliantly.
- [[robotics/13-motion-planning|Robotics: Motion Planning]]: road maps and sampling-based planners beyond potential fields.
- [[mechatronics/14-translational-systems|Translational Systems]]: the spring–damper behind compliance.

## About this lesson
<!-- bite: 2033b1d5-596f-47e8-b93e-7fb61e7ac8ef -->

**Level:** coordinate geometry and gradients. It covers straight-line distance, attractive and repulsive potentials, the potential at a point, local minima, a robot inside an obstacle zone, reachability under joint limits, constrained optimisation, and compliant (impedance) control, worked through the T_6 tutorial questions. The tutorial's r is taken as distance to the obstacle's centre; the path picture measures it from the surface so the barrier is solid, and says so. It is the last of section G. Every number and both simulated paths are checked in `scripts/diagrams/mechatronics_robotics.py`.

**Source:** T_6, "Robot-Compliant and Constrained Motion & Obstacle Avoidance" tutorial questions by Dr John Ogbemhe (University of Lagos SSG 515/519), Questions 1–3.
