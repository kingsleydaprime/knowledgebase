---
id: c02c8019-9fdb-45fb-95db-0f8b996c8205
---

# Game Physics

**Game physics is the code that moves objects the way things move in the world: falling, bouncing, sliding, stacking.**

## Before you start
<!-- bite: 32a02b1f-b2ca-4bd3-b50b-4c869ecf1acf -->

You've done [[game-development/06-movement-and-gravity|Movement and Gravity]], [[game-development/04-the-fixed-timestep|The Fixed Timestep]] and [[game-development/09-collision-response|Collision Response]] for 2D, and [[game-development/20-space-and-transforms|Space and Transforms]].

After this lesson you will be able to:

- step motion forward with explicit and semi-implicit Euler, and say why games use the second;
- work out how far an object moves in one step, and when it will pass through a wall;
- say what a quaternion is for, and write the one for a 90° turn;
- decide when a physics engine is the wrong tool.

## What game physics is
<!-- bite: 7e491362-01b3-45a7-b78f-c07e1ea70951 -->

Swap two lines in your update code, and a bouncing spring either settles down or explodes off the screen. Why does something so small matter so much? Game physics isn't a true simulation. It's a set of approximations chosen to look right, run fast and, above all, stay **stable**: a game can be a little wrong, but it can never explode.

Physics has two halves: working out **motion** (this lesson) and working out **contacts**, what touches what and how they push apart ([[game-development/26-physics-engines|Physics Engines]]).

## Think of it like this
<!-- bite: fa464b65-8215-4e78-b8df-af168a04ebfe -->

Think of walking home from the market in the dark, checking your position only at each lamp post. Between posts you assume you kept going the way you were going. With posts close together, you end up close to the real path. With posts far apart, you can walk right past your gate. That's **integration**: stepping forward a little at a time, assuming nothing changes between steps.

Where the picture stops working: you'd notice walking past your gate. A game won't, unless you check.

## Terms used in this lesson
<!-- bite: 82ee57cb-29f9-4f0f-965a-4ab5fae0a7c7 -->

1. **Integration**: Integration is working out new positions and velocities from the forces, one small time step at a time.
2. **Explicit Euler**: Explicit Euler moves the position using the velocity from *before* this step's change.
3. **Semi-implicit Euler**: Semi-implicit (or symplectic) Euler changes the velocity first, then moves the position with the *new* velocity.
4. **Tunnelling**: Tunnelling is a fast object passing through a thin wall because no step ever catches it overlapping.
5. **Quaternion**: A quaternion is four numbers (x, y, z, w) that store a rotation without the problems of storing three angles.

## 1. Two orderings
<!-- bite: 42d6b165-018e-4e64-ba21-ede70913dc0d -->

Each step of $\Delta t$:

```text
explicit:         x ← x + v·Δt        then   v ← v + a·Δt
semi-implicit:    v ← v + a·Δt        then   x ← x + v·Δt      (the new v)
```

## The spring test
<!-- bite: a14ad94c-9d10-400a-95c1-79445a019ed6 -->

They look the same. They aren't. Take a spring pulling a weight back to 0 with acceleration $a = -kx$, $k = 10$, starting at $x = 1$, $v = 0$, with $\Delta t = 0.1$. Its energy, $\tfrac12 v^2 + \tfrac12 k x^2$, starts at 5 and, with no friction, should stay at 5 forever.

![A spring stepped 100 times with dt = 0.1: explicit Euler lets its energy grow from 5 to about 68,900; semi-implicit Euler keeps it near 5](images/gd3-euler-energy.svg)

After 100 steps, explicit Euler's energy is **68,903**: the weight is flying further each swing. Semi-implicit's is **4.52**, wobbling near 5 for ever. Explicit Euler adds a little energy every step, and it adds up. That's why almost every game engine steps with semi-implicit Euler, which is the order Rooftop Runner already used.

## 2. Worked example: one step of falling
<!-- bite: df7ea742-12b1-499f-b30e-64ef1e0cbcf3 -->

Gravity 9.81 m/s², $\Delta t = 1/60$ s, starting at rest. Semi-implicit:

1. $v = 0 + 9.81 \times \tfrac{1}{60} = 0.1635$ m/s.
2. $y$ drops by $0.1635 \times \tfrac{1}{60} = 0.002725$ m.

Explicit Euler would move by the old velocity, 0, so the object wouldn't move at all in the first step. The two methods drift apart from the first step, and the step size changes the answer too, which is why [[game-development/04-the-fixed-timestep|the fixed timestep]] matters: the same jump on every machine needs the same $\Delta t$ on every machine.

## 3. Tunnelling
<!-- bite: cd519c08-d332-4507-8759-85f35901f78e -->

Each step moves an object $v\,\Delta t$. If that's more than the thickness of a wall, one step can be before the wall and the next past it, and no step ever sees them overlap.

![Tunnelling: a ball at 30 m/s moves 0.5 m per 1/60 s step, so a 0.2 m wall can fall between two steps and never be touched](images/gd3-tunnelling.svg)

## Tunnelling in numbers
<!-- bite: 6126a74d-d56d-4489-b089-f0911bfea2eb -->

**Example 1.** A goat at 2.5 m/s moves 2.5 / 60 = 0.0417 m a step. No risk.

**Example 2.** A ball at 30 m/s moves 0.5 m a step. A 0.2 m wall can be missed.

**Example 3.** The fastest speed that can't skip a 0.2 m wall at 60 Hz: $0.2 \times 60 = 12$ m/s.

**Example 4.** A bullet at 500 m/s moves 8.33 m a step: it skips almost anything.

## Fixing tunnelling
<!-- bite: b5cbd9ec-6715-47da-84be-8387852fcd17 -->

The fixes, cheapest first: make walls thicker; take smaller steps for fast objects; **cast a ray** along the step's path instead of testing where it ends (the standard answer for bullets); or turn on the engine's **continuous collision detection** for that object only, which sweeps its shape along the path. It's expensive, so not for everything.

## 4. Rotation: why quaternions
<!-- bite: 5a34d1bc-f0e8-4a8f-8fc9-a1691009bbaa -->

Storing a rotation as three angles (turn, then tilt, then roll) breaks at certain orientations: tilt straight up and the first and third turns spin about the same axis, so one way of turning is lost. That's **gimbal lock**. Three angles also blend badly: halfway between two orientations isn't halfway between their angles.

A **quaternion** stores a turn of angle $\theta$ about a length-1 axis $(a_x, a_y, a_z)$ as

$$q = (a_x \sin\tfrac{\theta}{2},\; a_y\sin\tfrac{\theta}{2},\; a_z \sin\tfrac{\theta}{2},\; \cos\tfrac{\theta}{2})$$

In words: the axis, scaled by the sine of half the angle, then the cosine of half the angle. You rarely build one by hand. You make them from an axis and angle, multiply two to do one turn then another, and **slerp** between two to blend smoothly. The picture is the same turn about y as [[game-development/20-space-and-transforms|lesson 20's turning picture]].

**Example.** 90° about y, axis (0, 1, 0): $\sin 45° = \cos 45° = 0.7071$, so $q = (0, 0.7071, 0, 0.7071)$. Three.js keeps every object's rotation as a quaternion underneath, even when you set angles. The maths is in [[robotics/05-rigid-body-transforms|Rigid Body Transforms]].

## 5. When not to use physics
<!-- bite: aae54921-9dba-4974-9c64-f84890b96ee0 -->

A player character driven by a physics engine feels floaty and slippery, because real bodies have momentum and real feet don't grip the way game feet should. The jumps in good platformers are hand-tuned curves with different gravity going up and coming down, not real throws. [[game-development/10-game-feel|Game Feel]] did exactly that.

**Use the physics engine for** crates, debris, ragdolls, vehicles, things that stack and tumble.
**Write by hand** the player's movement and anything the player must be able to predict.

Market Maze follows that rule: Ada and the goats move by our own code ([[game-development/22-3d-cameras-and-character-controllers|lesson 22]]'s push-out), and only the crates of oranges are left to the engine.

## Common pitfalls
<!-- bite: b6f6c768-84da-4c48-bea4-39465acbf9f1 -->

1. **Explicit Euler for anything that lasts.** Orbits spiral out and springs explode. Change the velocity first.
2. **A variable step.** Physics fed the frame time behaves differently on every machine. Step it with a fixed $\Delta t$.
3. **Thin walls, fast things.** Check speed × step against wall thickness, and cast rays for bullets.
4. **Adding angles.** Turning by adding to three stored angles leads to gimbal lock. Multiply quaternions.

## Check your understanding
<!-- bite: c989dc95-0bc3-4659-b802-58f4da9209c6 -->

1. <!-- q: mcq id="c1349ba8" -->
   Which update keeps a spring's energy steady over time?

   - [ ] `x += v * dt; v += a * dt;`
   - [x] `v += a * dt; x += v * dt;`
   - [ ] `x += a * dt; v += x * dt;`
   - [ ] both of the first two are the same

   <details><summary>Answer</summary>

   Changing the velocity first, then moving with the new velocity (semi-implicit Euler), keeps the energy near its starting value. The other order adds energy each step.

   </details>

2. <!-- q: exact id="47dc4e95" answer="6" -->
   A wall is 0.1 m thick and the game steps at 60 Hz. What's the fastest speed, in m/s, that can't skip it?

   <details><summary>Answer</summary>

   0.1 × 60 = 6 m/s.

   </details>

3. <!-- q: open id="81147fa4" -->
   Why do most platformers move the player by hand instead of with the physics engine?

   <details><summary>Answer</summary>

   Real physics gives momentum and floaty, slippery movement. Players need movement that's instant, predictable and tuned to feel good, like a jump with stronger gravity on the way down, which is easier to write by hand.

   </details>

## Check your understanding: worked problems
<!-- bite: a5cf5d74-f246-47b5-b37c-cffffdfdc0a4 -->

1. <!-- q: exact id="c0daea1e" answer="0.327" tolerance="0.001" -->
   Gravity 9.81 m/s², step 1/30 s, starting at rest. What is the velocity after one semi-implicit step?

   <details><summary>Answer</summary>

   9.81 / 30 = 0.327 m/s.

   </details>

2. <!-- q: exact id="6b8fc28d" answer="7.5" -->
   A ball at 900 m/s is stepped at 120 Hz. How far does it move each step, in metres?

   <details><summary>Answer</summary>

   900 / 120 = 7.5 m.

   </details>

3. <!-- q: exact id="8625cb59" answer="(0, 1, 0, 0)" accept="0,1,0,0|(0,1,0,0)|0, 1, 0, 0" -->
   Write the quaternion (x, y, z, w) for a 180° turn about the y axis.

   <details><summary>Answer</summary>

   Half the angle is 90°: $\sin 90° = 1$, $\cos 90° = 0$. So (0, 1, 0, 0).

   </details>

## Before moving on
<!-- bite: f17658fa-8afc-4f24-95e3-a3658382e484 -->

You can step motion with semi-implicit Euler and say why, spot a tunnelling risk from speed × step, write a quaternion for a turn about an axis, and decide what the physics engine should and shouldn't move.

**Next:** [[game-development/26-physics-engines|Physics Engines]]. Stepping motion is the easy half. A thousand objects touching each other is the hard half, and that's what an engine is for.

## Do it in your tool
<!-- bite: 8668a90f-039c-4fa4-bfee-8720ec3dfebd -->

- [[game-development/libraries/canvas-threejs/27-crates-and-a-physics-engine|Canvas and Three.js: Crates and a Physics Engine]]

## About this lesson
<!-- bite: 49a69f07-05ef-4c6b-86c4-d55bbbdb35bb -->

- **Level:** intermediate. A core lesson of [[game-development/index|Game Development]]. Integration is taught properly in [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Ordinary Differential Equations]].
- **Rewritten:** 2026-12-09, from the August 2026 note "Game Physics" (note 04, then 24). Broad and narrow phase and constraint solving moved to [[game-development/26-physics-engines|lesson 26]].
- **Checked:** the spring's 68,903 and 4.52, the falling step, the tunnelling speeds and the quaternions are asserted by `scripts/diagrams/gamedev3d.py`.
- **Source:** checked against the [roadmap.sh game developer roadmap](https://roadmap.sh/game-developer).
