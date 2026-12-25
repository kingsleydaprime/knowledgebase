---
id: 09202e79-08ae-43b4-9e90-a50a6565790c
---

# Crates and Physics

**A stack of crates is a good test of a physics engine.**

## Before you start
<!-- bite: 8d382a7d-4e04-4125-af3a-3fd81e77893d -->

You have [[game-development/engines/godot/15-a-third-person-character-and-camera|lesson 15]]'s market: Ada runs camera-relative among static stall bodies. [[game-development/26-physics-engines|Core lesson 26]] compared body types; the Canvas build's [[game-development/libraries/canvas-threejs/27-crates-and-a-physics-engine|lesson 27]] uses Rapier's three bodies for exactly this scene.

After this lesson you will be able to:

- build a `RigidBody3D` crate: mesh, collision shape, physics material with bounce and friction;
- place rigid bodies and let the physics server settle them;
- push a rigid body from a character body with an impulse after `move_and_slide()`.

## What the three body types are
<!-- bite: 93f7fb46-31a9-4235-9ef4-44e083cd9632 -->

Why does a crate fall when a stall doesn't?

![Three kinds of body: static stalls that never move, a kinematic character your code moves, and dynamic crates gravity moves](../../images/gd3-body-types.svg)

The market now demonstrates all three Godot body types at once. **StaticBody3D** stalls never move. **CharacterBody3D** Ada moves only where her code (`move_and_slide()`) puts her. A **RigidBody3D** crate is moved by the physics server itself — gravity, collisions, impulses — and your code only influences it. That third kind is what makes a crate tumble when dropped and bounce when it lands, for free.

There are six crates, stacked near the place where Ada starts, and she can shove them by walking into them.

## Terms used in this lesson
<!-- bite: afebacc7-7b42-4e62-8b26-caedee4861c5 -->

1. **RigidBody3D**: A RigidBody3D is a dynamic physics body: mass, velocity and angular velocity integrated by the server. It falls under gravity, collides, bounces and can be pushed, without your code moving it.
2. **Physics material**: A PhysicsMaterial sets surface behaviour shared by bodies using it: friction (how much sliding grips) and bounce (restitution, how much speed a bounce keeps).
3. **Impulse**: An impulse is an instant change of momentum: apply_central_impulse(J) changes velocity by $\frac{J}{m}$ at once. Walking into a crate applies one; gravity is an acceleration, an impulse is a shove.
4. **Sleeping**: Rigid bodies sleep when they settle, costing no CPU, and wake on contact or impulse. A settled crate stack is sleeping, not frozen — touch it and it wakes.

## Step 1: make crate.tscn
<!-- bite: 28e9a103-83de-4ebf-928a-da8e68746076 -->

New scene, **RigidBody3D** root named `Crate`, saved as `crate.tscn`:

- `Mesh` (**MeshInstance3D**): **BoxMesh** $(0.8, 0.8, 0.8)$ at $(0, 0, 0)$ — the root sits at the crate's centre — with a wood-brown material override;
- `Collision` (**CollisionShape3D**): **BoxShape3D** $(0.8, 0.8, 0.8)$ at $(0, 0, 0)$;
- On the root, **Physics Material Override → New PhysicsMaterial**: **Bounce** 0.25, **Friction** 0.9. Leave **Freeze** unticked and mass at the default 1.

**Done when** `crate.tscn` saves with mesh, shape and material, and testing it alone with F6 drops the crate onto… nothing — there is no floor in its own scene, so it falls forever. That is correct; add a floor in the test by eye, or just proceed to Step 2 where the market ground is waiting.

## Step 2: stack six crates by the spawn
<!-- bite: 4909ba64-cbde-41dd-ba60-95d76c520a2b -->

In `market.gd`, add a preload and a placement block at the end of `_ready()`, after the player is instanced:

```gdscript
const CRATE_SCENE: PackedScene = preload("res://crate.tscn")
```

```gdscript
	var crate_offsets := [
		Vector3(2.0, 0.4, 0.0), Vector3(2.9, 0.4, 0.4), Vector3(1.2, 0.4, 0.7),
		Vector3(2.0, 1.21, 0.4), Vector3(2.6, 1.21, -0.3), Vector3(2.3, 2.02, 0.1),
	]
	for offset in crate_offsets:
		var crate := CRATE_SCENE.instantiate() as RigidBody3D
		crate.position = spawn_position + offset
		add_child(crate)
```

The $y$ values are crate centres: 0.4 is half of 0.8 (resting on the ground), 1.21 is one crate-height plus a hair above it, 2.02 the third layer. Horizontal gaps of a few centimetres between stacked crates mean they settle with a small drop instead of spawning overlapped — overlapped rigid bodies explode apart as the solver pushes them out, which looks like a bug and is just geometry.

Save and press **F6** on `market.tscn`. Watch the stack topple and settle beside Ada's spawn.

**Done when** six crates tumble, bounce once or twice and come to rest on the ground and on each other.

## Step 3: let Ada shove crates
<!-- bite: 4977871d-7ed7-4642-b9a7-e6cbcb4539df -->

A `CharacterBody3D` does not push rigid bodies by itself — `move_and_slide()` stops Ada at the crate, and there it ends. The shove is yours to add: after `move_and_slide()` in `market_player.gd`, inspect this tick's collisions and impulse any rigid body found:

```gdscript
	move_and_slide()
	for i in get_slide_collision_count():
		var collider := get_slide_collision(i).get_collider() as RigidBody3D
		if collider:
			var push_dir := -get_slide_collision(i).get_normal()
			push_dir.y = 0.0
			if push_dir.length() > 0.01:
				collider.apply_central_impulse(push_dir.normalized() * 2.5)
```

`get_normal()` points from the crate's surface toward Ada; negated, it is the direction away from her — the way the crate should go. The impulse is flat (y zeroed) so shoves never launch crates skyward, and 2.5 units on a mass-1 crate is an instant 2.5 m/s sideways.

**Done when** walking into a settled crate shoves it rolling, and dropped crates still land with the Step 2 bounce.

## Worked example: impulse to velocity
<!-- bite: 448ded3b-d591-4b88-9afe-e5d9f386979e -->

An impulse changes momentum, and momentum is mass times velocity, so the velocity change is the impulse divided by the mass.

**Formula:** $\Delta v = \dfrac{J}{m}$

**What we know:** impulse $J = 2.5$ (kg·m/s, Godot's units), crate mass $m = 1$.

**What we want:** $\Delta v = ?$

**Put in the values:**

$$\Delta v = \frac{2.5}{1} = 2.5 \text{ m/s}$$

The same shove on a mass-2 crate gives $\frac{2.5}{2} = 1.25$ m/s — half the speed, which is why heavy crates in a game want a bigger impulse or a mass tweak, not more walking-into.

## Your project so far
<!-- bite: ebd3feb7-d2f3-4496-9b1d-ac59cbcb925b -->

```text
rooftop-runner/
├── crate.tscn            RigidBody3D: box mesh+shape, bounce 0.25, friction 0.9
├── market.gd             + six crates instanced at spawn offsets
└── market_player.gd      + rigid-body shove after move_and_slide()
```

## Common pitfalls
<!-- bite: d3f0daf3-ef19-43f9-bb7c-a66b05ebb586 -->

1. **Crates explode apart on spawn.** Two crates were placed overlapping (centre distance under 0.8). The solver resolves interpenetration violently. Keep the little gaps from Step 2, or accept one frame of physics chaos.
2. **Ada walks through crates.** The push block is missing — expected behaviour without it, not a bug in `move_and_slide()`. Character bodies stop at rigid bodies; pushing is manual by design.
3. **Crates never move when shoved.** The crate root has **Freeze** ticked (or it is asleep and the impulse was applied through a sleeping body without waking — `apply_central_impulse` wakes it; a frozen body ignores everything). Unticked Freeze is the usual fix.

## Check your understanding
<!-- bite: 39bea457-c736-4a71-8ad3-38cfd8e0162a -->

Try each one before you open the answer.

1. <!-- q: mcq id="1a8ddb82" -->
   A crate has mass 2.0 and Ada's shove applies impulse 2.5. How much does its velocity change?

   - [x] 1.25 m/s
   - [ ] 2.5 m/s
   - [ ] 5.0 m/s
   - [ ] 0.4 m/s

   <details><summary>Answer</summary>

   $\Delta v = \frac{J}{m} = \frac{2.5}{2} = 1.25$ m/s. The mass-1 crates move at the full 2.5 m/s.

   </details>

2. <!-- q: mcq id="470849e6" -->
   Which nodes make the market's three body types?
   
   - [x] StaticBody3D stalls, CharacterBody3D Ada, RigidBody3D crates
   - [ ] CharacterBody3D stalls, StaticBody3D Ada, RigidBody3D crates
   - [ ] RigidBody3D stalls, CharacterBody3D Ada, Area3D crates
   - [ ] All three are RigidBody3D with different masses

   <details><summary>Answer</summary>

   Stalls never move (static), Ada moves only by her code (character), crates are moved by the server (rigid) — [[game-development/26-physics-engines|core lesson 26]]'s table, live in one scene.

   </details>

3. <!-- q: open id="d0fd69f9" -->
   Why does Godot not push rigid bodies automatically when a character walks into them?

   <details><summary>Answer</summary>

   Model answer: because how hard to push is a game decision — a huge character, a light touch, a locked crate — and the engine cannot guess it. `move_and_slide()` reports the collision (collider, normal, velocity); the game applies whatever impulse its design wants. Automatic pushing would also fight the character's own movement code.

   </details>

## Before moving on
<!-- bite: b3dcc5a9-d2fa-4cee-adcb-46edfb1a771c -->

You're done when the stack settles beside the spawn, a walk into a crate shoves it at about 2.5 m/s, and you can say which body type each thing in the market is and why.

**Next:** [[game-development/engines/godot/17-goats-that-find-their-way|Goats That Find Their Way]]. Crates fall where they land; next the goat learns to navigate the maze to Ada by baked navmesh.

## About this lesson
<!-- bite: 344dcac0-1ad9-4612-85b0-7d4b08f591df -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions. The Canvas build's Rapier crates ([[game-development/libraries/canvas-threejs/27-crates-and-a-physics-engine|lesson 27]] there) are the design reference; body-type rules are [[game-development/26-physics-engines|core lesson 26]].
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
