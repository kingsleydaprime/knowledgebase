---
id: ee555b02-8c1c-45e7-91b9-9ec49c5b36c2
---

# Animation and Simulation

Every picture so far has been still. How do things move? Animation is making things move over time; simulation uses physics to work out how.

## Before you start
<!-- bite: f9c0dd35-48e9-4841-9ef9-710c9b7ff42a -->

Lesson 12's line formula interpolates positions ([[computer-graphics/12-vectors-in-graphics-2|lesson 12]]) — keyframe animation is that formula between stored poses. Rotations need the 3D matrix and quaternion groundwork of [[computer-graphics/17-2d-and-3d-transformations-2|lesson 17]], the mesh being deformed is [[computer-graphics/26-geometry-and-meshes|lesson 26]]'s, and bone hierarchies compose transforms exactly as [[computer-graphics/28-the-transform-pipeline|lesson 28]]'s scene graph does.

**After this lesson you will be able to:**
1. Ease a keyframed move with smoothstep and state the eased fraction at any $t$.
2. Interpolate two rotations with SLERP, weights and result angle included, sign checked first.
3. Run a fixed-timestep accumulator frame by frame and state steps taken and leftover.
4. Step semi-implicit Euler by hand for a falling body and contrast it with explicit Euler.

## What animation and simulation are
<!-- bite: 0ed71b81-b300-4763-869f-f242d03e5eca -->

Animation is making things move over time, and simulation is using the rules of physics to work out how they should move. A game character walking, a car crashing or cloth flapping in the wind all come from these methods.

Next: keyframe animation.

## Think of it like this
<!-- bite: fc5bdaae-b48f-4452-808e-9412c80f7b5d -->

A flipbook: you draw the pose at a few key pages — arm down, arm halfway, arm up — and the pages between are filled in by a rule, not by drawing each one. Animation is that rule for stored poses; simulation is the stricter cousin that refuses stored poses altogether and computes every intermediate page from physics, starting from where things are and stepping forward by the rules of motion.

**Where the analogy stops working.** A flipbook's in-between pages never fight each other. A simulation's steps can gain energy, tunnel through walls or jitter in a stack if the stepping rule is careless — the integrator choice below is the difference between pages that merely look plausible and pages that stay physical.

## Terms used in animation and simulation
<!-- bite: 3b986501-e69f-4956-aa2f-f34517edeaa1 -->

1. **Keyframe**: This is a stored pose at a specific time — positions and rotations the animator chose. Everything between keyframes is computed by interpolation.
2. **Easing**: This is shaping interpolation timing, usually with smoothstep $s(t) = t^2(3 - 2t)$: slow at both ends of a move, fast in the middle, instead of the mechanical constant speed of a straight lerp.
3. **Quaternion SLERP**: This is spherical interpolation between two rotations, constant angular velocity along the shortest arc. With $q$ and $-q$ the same rotation, negate one first if their dot product is negative.
4. **Skinning**: This is deforming a mesh by bone transforms: each vertex blends the bone matrices influencing it, weights summing to $1$, in linear blend skinning.

## Terms used in animation and simulation: stepping physics
<!-- bite: a4a8d788-05e6-406d-9fc3-72e2dcdac483 -->

5. **Fixed timestep**: This is advancing physics by a constant step $h$ every step, fed by an accumulator that banks real frame time and spends it in whole steps. Variable steps break symplectic integrators and determinism.
6. **Semi-implicit Euler**: This is the integrator that updates velocity first, then moves the position with the *new* velocity — one line different from explicit Euler, stable with bounded energy where explicit Euler gains energy and explodes.
7. **Continuous collision detection (CCD)**: This is swept collision testing between frames, for fast small objects that would otherwise tunnel through thin walls entirely within one step.
8. **Constraint solving**: This is enforcing contacts and joints as constraints — impulse iteration applying corrective impulses repeatedly until stable enough, or position-based dynamics projecting positions directly.

## Keyframe animation
<!-- bite: 675129fb-7994-4273-a921-2450f7e3345d -->

**Store poses at key times; interpolate between them.**

**Interpolating positions is straightforward** — linear, or a spline for smoothness. → [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|Interpolation]]

**Interpolating rotations is not.**

> **Never interpolate Euler angles.** You get gimbal-lock artefacts and a path that wobbles rather than rotating smoothly.
>
> **Never interpolate rotation matrices element-wise.** The result isn't a rotation matrix at all.
>
> **Use quaternion SLERP** — constant angular velocity along the shortest arc:
> $$\text{slerp}(q_0,q_1,t) = \frac{\sin((1-t)\theta)}{\sin\theta}q_0 + \frac{\sin(t\theta)}{\sin\theta}q_1$$
>
> **And check the sign first.** $q$ and $-q$ are the same rotation, so **if $q_0\cdot q_1 < 0$, negate one** — otherwise you interpolate the long way round, and the object spins 350° instead of 10°. **A classic and very visible bug.** → [[robotics/05-rigid-body-transforms|Quaternions]]

**Easing** — `smoothstep` and its relatives shape the timing. **Linear interpolation looks mechanical**; the ease-in/ease-out that animators use is a perceptual necessity, not decoration.

## Worked example 1: easing a move with smoothstep
<!-- bite: 09ccf96c-d7e6-4217-bb9f-80913288225e -->

**Formula.** Eased fraction $s(t) = t^2(3 - 2t)$; position $= A + s(t)(B - A)$ (the line formula with $t$ replaced by $s(t)$).

**Knowns:** a move from $A = 0$ to $B = 100$ (one coordinate of a keyframed position). Sampled at $t = 0.25, 0.5, 0.75$.

**Unknowns:** eased position at each sample $= ?$; linear positions for contrast $= ?$

![Easing a move from 0 to 100. Linear interpolation gives 25, 50 and 75 at quarters. Smoothstep eases the fraction first: 0.15625, 0.5 and 0.84375, giving 15.625, 50 and 84.375: slow at both ends, fast in the middle, and 50 at halfway either way](images/part2-anim-smoothstep.svg)

## Worked example 1 continued: slow, fast, slow
<!-- bite: bcdae4db-8345-45de-9985-9c5124bf4f72 -->

**Put in the values.** $s(0.25) = 0.0625 \times 2.5 = 0.15625$, position $= 0 + 0.15625 \times 100 = \mathbf{15.625}$ (linear: $25$).

$s(0.5) = 0.25 \times 2 = 0.5$, position $\mathbf{50}$ — easing changes nothing at the midpoint, as it should.

$s(0.75) = 0.5625 \times 1.5 = 0.84375$, position $\mathbf{84.375}$ (linear: $75$), by symmetry with the first sample.

The curve in the picture is the derivative story: $s'(t) = 6t(1-t)$ is $0$ at both ends and $1.5$ mid-move, so the object accelerates away from the keyframe, crosses halfway at $1.5\times$ the linear speed, and settles into the next. That is the animator's ease, priced in three multiplications.

## Seeing SLERP against lerp
<!-- bite: 882e5819-0ff2-42d2-8bd9-e81527f930c5 -->

![Interpolating between two unit directions 90 degrees apart, a flat analogue of rotations. Straight-line interpolation (orange) cuts across the inside: its halfway point has length 0.71, not 1, and after renormalising its angles are 0, 18.4, 45, 71.6 and 90 degrees: uneven, so the turn speeds up and slows down. SLERP (blue) moves along the arc in even steps of 22.5 degrees](images/sweep-slerp.svg)

Two unit directions 90° apart, a flat stand-in for two rotations. Straight-line interpolation cuts inside the arc (length 0.71 halfway), and its angles bunch up: 18.4° after a quarter, 71.6° after three quarters. SLERP takes even 22.5° steps along the arc.

## Worked example 2: SLERP weights and the result angle
<!-- bite: ae3990ad-9cd8-4f2c-bf9b-8072c78561c7 -->

**Formula.** $\text{slerp}(q_0, q_1, t) = \dfrac{\sin((1-t)\theta)}{\sin\theta} q_0 + \dfrac{\sin(t\theta)}{\sin\theta} q_1$, where $\theta$ is the angle between the quaternions, $\cos\theta = q_0 \cdot q_1$ (after the sign check). A rotation of angle $\phi$ about $z$ has quaternion $(\cos(\phi/2), 0, 0, \sin(\phi/2))$.

**Knowns:** $q_0$ = identity ($0^\circ$), $q_1$ = $90^\circ$ about $z$, so $q_1 = (\cos 45^\circ, 0, 0, \sin 45^\circ) = (0.707, 0, 0, 0.707)$ and $\theta = 45^\circ$. Dot product $0.707 > 0$: no negation needed.

**Unknowns:** sine weights and resulting rotation angle at $t = 0.25, 0.5, 0.75 = ?$

![SLERP between rotations 0 and 90 degrees. The quaternion angle is 45 degrees. At t = 0.25 the sine weights are 0.786 and 0.276 and the result is 22.5 degrees exactly on the arc. At t = 0.5 both weights are 0.541 and the result is 45 degrees, unit length. Normalised lerp at t = 0.25 gives 21.6 degrees instead: bunched near the ends](images/part2-anim-slerp.svg)

## Worked example 2 continued: even angles, unit length
<!-- bite: 36f95d94-1a90-45aa-8e54-9931817878d1 -->

**Put in the values.** At $t = 0.25$: weights $\frac{\sin(0.75 \times 45^\circ)}{\sin 45^\circ} = \frac{0.556}{0.707} = \mathbf{0.786}$ on $q_0$ and $\frac{\sin(11.25^\circ)}{\sin 45^\circ} = \frac{0.195}{0.707} = \mathbf{0.276}$ on $q_1$. The blended quaternion is a $22.5^\circ$ rotation about $z$ — exactly a quarter of the way in angle, and unit length, since both inputs are unit and the blend lies on their great circle.

At $t = 0.5$: both weights $\frac{\sin 22.5^\circ}{\sin 45^\circ} = \mathbf{0.541}$, result $45^\circ$. At $t = 0.75$ the weights swap ($0.276$, $0.786$), result $67.5^\circ$. Even angular steps: $0, 22.5, 45, 67.5, 90$ — constant angular velocity, by construction.

Normalised lerp (blend, then renormalise) at $t = 0.25$ instead lands at $21.6^\circ$ and at $t = 0.75$ at $68.4^\circ$: bunched near the ends, hurried in the middle — the flat picture above, in quaternion dress. Close, but a visible ease nobody asked for; and at wider angles the bunching is far worse.

## Skeletal animation
<!-- bite: 2a7776dc-0a06-4fd7-a9bb-7eea91fccf02 -->

**A hierarchy of bones deforms a mesh.**

**Linear blend skinning:** each vertex is influenced by up to four bones with weights summing to 1:

$$\mathbf{v}' = \sum_i w_i\,M_i\,B_i^{-1}\,\mathbf{v}$$

**$B_i^{-1}$ is the inverse bind pose** — it moves the vertex into bone-local space, then $M_i$ places it by the current pose.

**The classic artefact — the candy wrapper:** twist a joint 180° and the mesh collapses at the twist, because **you're averaging *matrices*, and the average of two opposite rotations is a degenerate transform.**

## Seeing skinning at an elbow
<!-- bite: c31626b3-4a40-419d-9d58-f9a1e8b93955 -->

![Linear blend skinning at an elbow. Bone 1 runs from (0, 0) to the elbow at (4, 0); bone 2 from the elbow to (8, 0), then bends up 90 degrees. Vertices near bone 1 follow it fully, vertices on bone 2 follow bone 2, and the vertices right at the elbow have weights 0.5 and 0.5: (4, 1) goes to the average of (4, 1) and (3, 0), which is (3.5, 0.5), pulled inside the bend. That averaging is why joints thin out when they bend](images/sweep-skinning.svg)

At the elbow a vertex has weights 0.5 and 0.5. Bend bone 2 by 90° and $(4, 1)$ goes to the average of where each bone puts it, $(4, 1)$ and $(3, 0)$: that is $(3.5, 0.5)$, pulled into the bend. The same averaging, at a 180° twist, collapses the joint: the candy wrapper.

## Worked example 3: blending a vertex with uneven weights
<!-- bite: a9aa3b1d-ee6f-4f21-8f4e-400961d30e67 -->

**Formula.** $\mathbf{v}' = \sum_i w_i (M_i B_i^{-1} \mathbf{v})$ with $\sum w_i = 1$: transform the vertex by each influencing bone, then blend the results by weight.

**Knowns:** vertex $(4, 1)$ as in the picture above. Bone 1 unbent places it at $(4, 1)$ (unchanged). Bone 2 bent $90^\circ$ places it at $(3, 0)$. Weights this time: bone 1 $0.75$, bone 2 $0.25$.

**Unknowns:** the skinned vertex $= ?$; compare the $0.5/0.5$ result $(3.5, 0.5)$ $= ?$

![Linear blend skinning at an elbow with uneven weights. Vertex (4, 1): bone 1 (unbent) puts it at (4, 1), bone 2 bent 90 degrees puts it at (3, 0). Weights 0.75 and 0.25 blend to (3.75, 0.75). At a 180 degree twist the two rotation matrices average to the zero matrix and the joint collapses](images/part2-anim-skinning.svg)

## Worked example 3 continued: 0.75 of the way to unbent
<!-- bite: a1ad7b5d-802f-46fb-9d56-2b0a1ca86a41 -->

**Put in the values.** $\mathbf{v}' = 0.75 \times (4, 1) + 0.25 \times (3, 0) = (3 + 0.75,\ 0.75 + 0) = \mathbf{(3.75,\ 0.75)}$.

Against the even blend $(3.5, 0.5)$ from the picture, the $0.75$-weighted vertex sits $0.25$ units closer to the unbent position on each axis — nearer the straight forearm, less pulled inside the bend. Weight choice is exactly this trade, per vertex: more weight on the bone whose transform you trust near a joint.

The edge case is the $180^\circ$ twist from the bite above, in numbers: identity $I$ and a $180^\circ$ rotation $R_{180} = \text{diag}(-1, -1)$ (in the plane) average to $\frac{I + R_{180}}{2} = \mathbf{0}$ — the zero matrix. Every vertex under an even blend of those two bones maps to a point: the candy wrapper, as arithmetic.

## Dual quaternion skinning
<!-- bite: f26556b7-eaef-4bdc-82aa-c57bd1e6cb89 -->

**Dual quaternion skinning** fixes it by interpolating in a space where the average of two rotations is a rotation. **Slight volume bulging instead**, which is far less objectionable.

**Runs in the vertex shader**, with bone matrices in a uniform buffer — one of the standard uses of the vertex stage.

**Inverse kinematics** — *"put the hand here, work out the joint angles."* **Exactly the [[robotics/08-inverse-kinematics|robotics problem]]**, and graphics uses the same methods: analytic two-bone solutions for limbs, CCD or FABRIK for chains. **Used for foot placement on uneven terrain and for hands reaching objects.**

## Blend trees, state machines and IK
<!-- bite: 2745daf8-1a71-46ad-beab-a7b50cfe371d -->

**Blend trees and state machines** combine animations — walk blended with run by speed, layered upper/lower body. **Motion matching** searches a database for the clip best matching current velocity and desired direction, and has largely replaced hand-built blend trees in AAA games.

## Rigid body physics
<!-- bite: c01565bb-a125-4910-ab53-6f39838ecdfe -->

**Integrate the equations of motion.** → [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|ODEs]]

$$\dot{\mathbf{x}} = \mathbf{v}, \qquad \dot{\mathbf{v}} = \mathbf{F}/m$$
$$\dot{\mathbf{q}} = \tfrac{1}{2}\boldsymbol\omega\,q, \qquad I\dot{\boldsymbol\omega} + \boldsymbol\omega\times I\boldsymbol\omega = \boldsymbol\tau$$

**Rotation is the awkward half** — the inertia tensor is configuration-dependent and the gyroscopic term is nonlinear. **Same equations as [[robotics/09-dynamics|robot dynamics]]**, different application.

**The integrator matters:**

## Seeing the motion equations stepped
<!-- bite: 4cbdd768-deb0-4d0b-a2cf-ac517839d0c9 -->

![A thrown ball integrated in steps of 0.2 seconds, using x' = v and v' = F/m with gravity 9.81 m/s². It starts at (0, 0) with velocity (4, 6). Each step first changes the velocity by gravity times the step, -1.962 in y, then moves the position by the new velocity times the step. After one step the velocity is (4, 4.04) and the position (0.8, 0.81); after three steps the ball is near the top at (2.4, 1.25), moving almost flat at (4, 0.11)](images/sweep-rigid-body-steps.svg)

$\dot{\mathbf{x}} = \mathbf{v}$ and $\dot{\mathbf{v}} = \mathbf{F}/m$ in steps of 0.2 s, for a ball thrown at $(4, 6)$ m/s. Each step takes $9.81 \times 0.2 = 1.962$ off the upward velocity, then moves the ball by the new velocity (semi-implicit Euler, compared with the others in the next section). After three steps it is near the top, at $(2.4, 1.25)$.

## Integrators: which to use
<!-- bite: 2dc5f2d4-e0d3-4ec0-89b0-552fada1c2c0 -->

**Explicit Euler** — **gains energy and explodes.** Never use it for physics.

**Semi-implicit (symplectic) Euler** — update velocity *first*, then position using the *new* velocity. **One line different, and it's stable** with bounded energy.

**Velocity Verlet** — second-order, symplectic, time-reversible. **The standard for anything needing long-term energy conservation.**

> **This is the same argument as [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|note 20]]:** for physics you want **long-term qualitative correctness** — the simulation shouldn't gain energy and fly apart — **rather than per-step accuracy.** RK4 is more accurate per step and drifts in energy; symplectic integrators don't.
>
> **A fixed timestep is essential.** Variable timesteps break the symplectic property and make simulations non-deterministic. **Use a fixed physics step with an accumulator**, interpolating for rendering — the standard "fix your timestep" pattern.

## Worked example 4: the accumulator, frame by frame
<!-- bite: 5d84717b-c181-47d8-882d-100000c8c560 -->

**Formula.** Each frame: accumulator $+= \text{frame time}$; while accumulator $\ge h$: step physics by $h$, accumulator $-= h$. Render interpolation alpha $=$ accumulator $/ h$.

**Knowns:** fixed step $h = 0.01$ s. Frame times arrive as $0.025$, $0.005$, $0.03$, $0.012$ s. Accumulator starts at $0$.

**Unknowns:** physics steps per frame and leftover after each $= ?$; total steps and final alpha $= ?$

![Fixed timestep accumulator with step h = 0.01 seconds. Frame times 0.025, 0.005, 0.03, 0.012 seconds run 2, 1, 3, 1 physics steps, leaving 0.002 seconds in the accumulator: render interpolation alpha 0.2 between the last two physics states. 7 steps in all, none skipped or doubled](images/part2-anim-accumulator.svg)

## Worked example 4 continued: banked time, whole steps only
<!-- bite: af006ad7-d8f0-44d5-9da4-1b8b576de6de -->

**Put in the values:**

| Frame time | Accumulator after adding | Whole steps of $0.01$ | Leftover |
|---|---|---|---|
| $0.025$ | $0.025$ | $\mathbf{2}$ | $0.005$ |
| $0.005$ | $0.010$ | $\mathbf{1}$ | $0$ |
| $0.03$ | $0.03$ | $\mathbf{3}$ | $0$ |
| $0.012$ | $0.012$ | $\mathbf{1}$ | $0.002$ |

Totals: $\mathbf{7}$ steps. Final alpha $= 0.002 / 0.01 = \mathbf{0.2}$: render one fifth of the way from the last physics state toward the next, using the banked $2$ ms.

Notice the second frame: a $5$ ms frame ran a whole $10$ ms physics step, spending time banked by the first. That is the accumulator doing its one job — physics advances at exactly $h$ per step, however irregular the frames, so the same simulation runs on a $30$ fps laptop and a $144$ fps monitor.

## Seeing why the integrator matters
<!-- bite: 35117989-36f3-45ad-aad2-7fdf11510044 -->

The same planet, the same time step, the same number of steps. Explicit Euler gains a little energy every step and spirals away. Semi-implicit Euler, one line different, stays on the orbit.

![Two simulations of a circular orbit: explicit Euler spirals outwards, while semi-implicit Euler stays on the dashed circle.](images/integrator-orbits.svg)

## Worked example 5: two integrators drop a ball
<!-- bite: 778c8a40-4e4f-47f4-a9cc-d6b885d32112 -->

**Formula.** $\dot{\mathbf{x}} = \mathbf{v}$, $\dot{\mathbf{v}} = \mathbf{F}/m$ with gravity $-9.81$: each step $\Delta v = -9.81h$. Semi-implicit: velocity first, then $y += v_{\text{new}} h$. Explicit: $y += v_{\text{old}} h$ first, then velocity (the old velocity carries the step).

**Knowns:** dropped from rest at $y = 10$, $h = 0.5$ s (deliberately coarse, to see the difference), $2$ steps.

**Unknowns:** height after each step, both integrators $= ?$

![Semi-implicit against explicit Euler dropping from rest at height 10 with dt = 0.5 seconds, gravity 9.81. Semi-implicit updates velocity first: after 1 second height 2.64. Explicit moves with the old velocity: height 7.55 after 1 second, one whole step behind](images/part2-anim-euler-steps.svg)

## Worked example 5 continued: one step of lag, visible
<!-- bite: a5443f45-edae-4e3f-b9d0-228baba3a9d4 -->

**Put in the values.** Per step $\Delta v = -9.81 \times 0.5 = -4.905$.

Semi-implicit: step 1, $v = -4.905$, then $y = 10 + (-4.905)(0.5) = \mathbf{7.5475}$. Step 2: $v = -9.81$, $y = 7.5475 - 4.905 = \mathbf{2.6425}$.

Explicit: step 1 moves with $v = 0$: $y = \mathbf{10}$ (then $v$ becomes $-4.905$). Step 2: $y = 10 - 2.4525 = \mathbf{7.5475}$.

After $1$ second the explicit ball sits where the semi-implicit ball was at $0.5$ s — a full step behind, $2.6425$ against $7.5475$. At this coarse $h$ both are inaccurate against the true fall ($y = 10 - \frac{1}{2}9.81(1)^2 = 5.095$ at $1$ s, between them); the point is qualitative: semi-implicit's error stays bounded and oscillatory, explicit's error compounds into gained energy over long runs — the spiralling orbit above. Order of two lines, long-term behaviour completely different.

## Collision detection
<!-- bite: c816b18f-3b47-495b-a731-62d1d4ee9cfb -->

**Two phases, because $O(n^2)$ pair tests don't scale.**

**Broad phase** — cheap rejection. **Sweep and prune** (sort by axis, check overlapping intervals), **spatial hashing**, or a **dynamic BVH.** Reduces the candidate set enormously.

**Narrow phase** — exact tests on survivors. **GJK** for convex shapes (works in configuration space on the Minkowski difference — elegant, and it handles any convex shape via a support function), **EPA** for penetration depth, **SAT** for boxes and polyhedra.

**Continuous collision detection** — the tunnelling problem: **a fast bullet moves entirely through a thin wall between two frames.** Discrete tests see no overlap at either instant. **Fixed by conservative advancement or swept-volume tests**, and it's why "bullets go through walls" is a classic game bug.

**Convex decomposition** — concave meshes are decomposed into convex pieces (V-HACD), because narrow-phase algorithms need convexity. **Or you use a triangle-mesh collider for static geometry only.**

## Constraint solving
<!-- bite: db6708c7-89c5-40fd-8723-8d69a2062e33 -->

**Contacts and joints are constraints**, and solving them is the heart of a physics engine.

**Impulse-based sequential solving (PGS)** — iterate over constraints, applying corrective impulses, repeatedly.

> **It doesn't fully converge**, which is why stacked boxes jitter and why a heavy object resting on a light one sinks slightly. **More iterations means more stability and more cost** — the `solverIterations` knob every engine exposes.

**Position-based dynamics (PBD)** — work directly on positions, project constraints, derive velocity afterwards. **Unconditionally stable, fast, not physically exact.** **XPBD** adds proper compliance so stiffness is a real material parameter rather than an iteration artefact. **The basis of most modern cloth and soft-body solvers.**

**Featherstone's articulated body algorithm** — $O(n)$ for a kinematic chain, and **used in robotics simulators** because it handles high joint stiffness ratios that impulse solvers struggle with. → [[robotics/09-dynamics|Dynamics]]

## Deformable simulation
<!-- bite: b8a4302c-d791-46ae-b5b9-09b70ebdead9 -->

**Cloth** — a mass-spring system (structural, shear and bend springs) or a proper continuum FEM model. **Position-based dynamics dominates in games**, FEM in film.

**Soft bodies** — FEM with a hyperelastic material model, or shape matching. **This is [[continuum-mechanics/16-finite-deformation|finite deformation]] applied at interactive rates.**

**Fluids** — **SPH** (particles, Lagrangian) or **grid-based** (Eulerian, solving Navier–Stokes). **FLIP/PIC hybrids** are the film standard. → [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Navier–Stokes]]

**Hair and fur** — strands as constrained particle chains, with the difficulty being self-collision at enormous count.

> **The distinction worth naming: film simulation optimises for accuracy and can take hours per frame; game simulation optimises for stability at 60 Hz and will happily be wrong.** **A game physics engine that is slightly wrong but never explodes is strictly better than an accurate one that occasionally does** — which is why PBD, an unphysical method, dominates real-time.

## Particles
<!-- bite: ef28ed7e-19d6-4dc0-8419-e6aac222ee70 -->

**Many simple entities, updated independently.**

**Perfect for GPU compute** — the canonical data-parallel workload. Update positions in a compute shader, render with instancing, **never touching the CPU.** → [[gpu-and-parallel-computing/04-parallel-patterns|Parallel Patterns]]

**Sorting for correct alpha blending** is the usual bottleneck — a GPU radix sort per frame, or accept the artefacts.

**Uses:** smoke, fire, sparks, rain, debris, magic effects, crowds.

## Simulation for robotics and ML
<!-- bite: 24172a1b-7105-454a-9a9f-bee9759b43a2 -->

**The connection that makes this note relevant beyond games.**

**Physics simulators for robotics** — MuJoCo, Isaac Sim, Gazebo, PyBullet, Drake. **They use the same collision detection and constraint solving**, tuned for accuracy and for contact-rich manipulation rather than for spectacle.

**Differentiable simulation** — make the whole simulation differentiable so you can optimise through it. **Gradient-based control and system identification** rather than sampling.

**The sim-to-real gap** is the practical difficulty: **contact, friction and actuator dynamics are the parts simulators model worst**, and they're exactly what matters for manipulation. **Domain randomisation** — randomise masses, friction, delays and textures during training so the policy learns to be robust — is the standard mitigation. → [[robotics/index|Robotics]]

**Rendering for training data** — synthetic datasets with perfect ground-truth labels (depth, segmentation, pose), which is far cheaper than annotating real images.

## Practical notes
<!-- bite: 2df2d1ad-88f7-4535-abdc-8854983ae8c5 -->

**Fix your timestep.** Accumulate real time, step physics at a fixed rate, interpolate the rendered pose. **Variable-step physics is non-deterministic and unstable**, and this is the single most important practical rule here.

**Use semi-implicit Euler or Verlet.** Never explicit Euler.

**Use a physics engine.** Bullet, PhysX, Jolt, Box2D, Rapier. **Constraint solving and robust collision detection are years of work**, and the failure modes are subtle.

**Tune solver iterations** against stability, and reduce the mass ratios in your scene — **a 1000:1 mass ratio will jitter in any impulse-based solver.**

## More practical notes on animation
<!-- bite: 9c2f563c-7c29-4898-80c2-253accc4986a -->

**Enable CCD only for fast small objects.** It's expensive and unnecessary for most bodies.

**Normalise quaternions every step.** Numerical drift accumulates. → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Error accumulation]]

**Check the sign before SLERP.**

**Sleep resting bodies.** Objects that haven't moved get deactivated — **a large performance win in any scene with settled debris.**

## Common pitfalls
<!-- bite: d58a5a09-2661-4b9e-8de5-d0e8f05c56d3 -->

1. **Interpolating Euler angles or matrix elements.** Euler interpolation wobbles and gimbal-locks; element-wise matrix averaging is not a rotation ((I + R₁₈₀)/2 = 0, worked example 3). SLERP, with the sign checked.
2. **Skipping the SLERP sign check.** $q$ and $-q$ are the same rotation; an unchecked pair can take the long way round — $350^\circ$ instead of $10^\circ$ (worked example 2's dot product is the check).
3. **Stepping physics by the frame time.** Variable $h$ breaks symplectic integrators and determinism: the same scene diverges between machines. Fixed step plus accumulator (worked example 4).

## Common pitfalls: integrators and collisions
<!-- bite: 41294703-08ba-4416-9ae0-711f92d3705e -->

4. **Using explicit Euler because the code is shorter.** It gains energy every step and explodes over time (worked example 5); semi-implicit Euler is the same length with the lines swapped.
5. **Expecting linear blend skinning to twist.** Averaging matrices at a $180^\circ$ twist averages them to nothing — the candy wrapper. Dual quaternion skinning, or accept and avoid the extreme twist.
6. **Discrete collision tests on fast objects.** A bullet can pass entirely through a wall between frames (tunnelling). Continuous collision detection for fast small bodies — selectively, because it is expensive.

## Limits: stable does not mean true
<!-- bite: 5e9977fd-ee76-41a0-a154-5b6320aabb5f -->

- **Semi-implicit Euler is first-order.** Bounded energy is not accuracy: worked example 5's ball is still off the true fall at coarse $h$. Verlet buys a second order at the same cost; neither buys correctness at frame-rate steps for stiff problems.
- **Linear blend skinning collapses volume.** The blend is a matrix average however weighted (worked example 3); dual quaternions trade collapse for bulging. Neither is the deformation a muscle actually makes.
- **Solvers converge by iteration budget.** Impulse and position-based solvers stop when the budget runs out: stacks jitter, heavy-on-light sinks slightly, and the `solverIterations` knob is a stability–cost dial with no free end.

## Practice — independent tasks
<!-- bite: 86e5aa5e-ac49-4ec3-8cd5-405f1901bfef -->

1. **Accumulate fresh frames** — $h = 0.01$ s; frame times $0.017$, $0.003$, $0.021$ s starting from an empty accumulator. **Done when** the steps per frame are $1$, $1$, $2$ (leftovers $0.007$, $0$, $0.001$), $4$ steps in all, final alpha $0.1$.
2. **One Euler step, both ways** — drop from rest at $y = 10$ with $h = 0.25$ s, one step. **Done when** semi-implicit gives $v = -2.4525$ and $y = 9.387$ (moved a full step already), while explicit still sits at $y = 10$ after moving with the old $v = 0$.

## Check your understanding
<!-- bite: 53474536-4a5b-4d5a-aa54-5e4867df3800 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e4876173" -->
   What should you use to interpolate between two rotations?

   - [ ] Euler angles, linearly
   - [ ] Rotation matrices, element by element
   - [x] Quaternion SLERP

   <details><summary>Answer</summary>

   Quaternion SLERP: constant angular velocity along the shortest arc. Euler angles wobble and gimbal-lock, and averaging matrices doesn't give a rotation matrix.

   </details>

2. <!-- q: mcq id="2d13610c" -->
   An object spins 350° instead of 10° between two keyframes. What went wrong?

   - [x] The quaternion sign wasn't checked: if q₀·q₁ < 0, negate one first
   - [ ] The timestep was too large
   - [ ] The quaternions weren't normalised

   <details><summary>Answer</summary>

   q and −q are the same rotation, so without the sign check SLERP can take the long way round.

   </details>

3. <!-- q: mcq id="b7cd139b" -->
   Which integrator should you never use for game physics?

   - [x] Explicit Euler
   - [ ] Semi-implicit (symplectic) Euler
   - [ ] Velocity Verlet

   <details><summary>Answer</summary>

   Explicit Euler gains energy and explodes. Semi-implicit Euler is one line different and stable, and Verlet is the standard for long-term energy conservation.

   </details>

4. <!-- q: gap id="2b516402" answers="tunnelling|tunneling;continuous" -->
   Fill in the gaps. A fast bullet passes right through a thin wall between two frames. This is the ___ problem, and it is fixed with ___ collision detection.

   <details><summary>Answer</summary>

   Tunnelling, then continuous collision detection. Enable CCD only for fast, small objects, because it is expensive.

   </details>

5. <!-- q: open id="864ff80b" -->
   Why use a fixed physics timestep with an accumulator, instead of stepping by each frame's time?

   <details><summary>Answer</summary>

   Variable timesteps break the symplectic property and make the simulation unstable and non-deterministic. Accumulate real time, step physics at a fixed rate, and interpolate the pose for rendering.

   </details>

## Check your understanding: worked problems
<!-- bite: dd68ca5e-84ae-4b7f-905a-edf2d98430d9 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="215e46ff" answer="0.15625" sigfigs="3" -->
   Smoothstep easing: what is $s(0.25)$?

   <details><summary>Answer</summary>

   $s(0.25) = 0.25^2 \times (3 - 2 \times 0.25) = 0.0625 \times 2.5 = 0.15625$ — a quarter of the way in time, about a sixth of the way in space.

   </details>

2. <!-- q: exact id="00606a5a" answer="45" -->
   SLERP between a $0^\circ$ and a $90^\circ$ rotation (sign checked, dot product positive). What rotation angle results at $t = 0.5$?

   <details><summary>Answer</summary>

   Halfway in angle along the shortest arc: **45°**. Both sine weights are $\sin 22.5^\circ / \sin 45^\circ \approx 0.541$.

   </details>

3. <!-- q: exact id="263736e8" answer="2" -->
   Fixed step $h = 0.01$ s. The accumulator holds $0.004$ s and a frame adds $0.017$ s. How many physics steps run this frame?

   <details><summary>Answer</summary>

   Accumulator $= 0.021$ s: two whole $0.01$ steps run, leaving $0.001$ s banked.

   </details>

4. <!-- q: exact id="097616fe" answer="-2.4525" sigfigs="2" -->
   Semi-implicit Euler, dropped from rest, $h = 0.25$ s, gravity $9.81$. What is the velocity after the first step?

   <details><summary>Answer</summary>

   Velocity updates first: $v = 0 - 9.81 \times 0.25 = -2.4525$ m/s (downward). Position then moves with this new velocity in the same step.

   </details>

5. <!-- q: exact id="b45288a8" answer="(2,3)" -->
   A vertex is placed at $(2, 0)$ by bone A and at $(2, 4)$ by bone B, with weights $0.25$ on A and $0.75$ on B. What is the skinned vertex? Type it as $(x,y)$.

   <details><summary>Answer</summary>

   $0.25 \times (2, 0) + 0.75 \times (2, 4) = (0.5 + 1.5,\ 0 + 3) = (2, 3)$.

   </details>

---

## Before moving on
<!-- bite: c9d6a982-4a67-4f88-aee6-c82b7b639493 -->

That ends Part 2. **Next:** the [[computer-graphics/35-practice-exercises|practice exercises]] to test it, then [[build-your-own-shit/22-your-own-ray-tracer|build your own ray tracer]] to put Part 2 together in one program.

## Related
<!-- bite: 2a072d74-df88-4f06-852d-bef1f552c8cc -->
- [[robotics/09-dynamics|Robot Dynamics]] — the same equations, more rigour
- [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|ODEs]] — integrators and why symplectic matters
- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] — what gets deformed
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 0f29dd82-a1ca-401d-8bda-05e243b4f223 -->

**Level:** Intermediate → Advanced. **Covers:** Making things move. Skinning, physics engines, and why game physics and robotics simulation are the same subject, in five worked examples (smoothstep easing a $0 \to 100$ move: $15.625$, $50$, $84.375$; SLERP between $0^\circ$ and $90^\circ$ with sine weights $0.786/0.276$ at $t = 0.25$ and even angles throughout; linear blend skinning at $0.75/0.25$ weights giving $(3.75, 0.75)$, plus the $180^\circ$ zero-matrix collapse; a fixed-step accumulator run frame by frame, $7$ steps from four irregular frames; semi-implicit against explicit Euler dropping a ball at coarse $h$, one full step of lag made visible), each pictured in `scripts/diagrams/cg_part2.py` (`anim_smoothstep`, `anim_slerp`, `anim_skinning`, `anim_accumulator`, `anim_euler_steps`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 5 to 10 questions with a worked-problems set.
