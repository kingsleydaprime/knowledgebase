---
id: 9f17ffe2-8c83-4508-8530-29dce1daa139
---

# Goats That Find Their Way

**A goat that knows the market can chase Ada round any corner.**

## Before you start
<!-- bite: d5a95a9e-7d59-4dd6-96f2-fa835340983e -->

You have [[game-development/engines/godot/16-crates-and-physics|lesson 16]]'s market with crates. Everything needed is already built: stall collision bodies for the bake, `floor_points` parsed in [[game-development/engines/godot/14-the-market-from-a-map|lesson 14]], and Ada in the `"player"` group since [[game-development/engines/godot/15-a-third-person-character-and-camera|lesson 15]].

After this lesson you will be able to:

- bake a `NavigationMesh` from collision geometry with `bake_navigation_mesh(false)`;
- steer a body along a path with `NavigationAgent3D.get_next_path_position()`;
- implement the goat's three-choice behaviour (home / chase / wander) from the Canvas build's round rules.

## What a navigation mesh is
<!-- bite: c2d43a83-4dd5-4590-9bca-f327e52f6e19 -->

How does the goat know where it can walk?

![A path through the market aisles from the goat to Ada, routed around the stalls](../../images/gd3-market-path.svg)

A navigation mesh is the floor plan of everywhere an agent can walk, simplified to triangles. Godot bakes it from collision geometry: feed it the stall bodies and ground, and it produces the walkable surface with the stalls carved out. `NavigationAgent3D` then plans routes on that surface (`target_position` in, `get_next_path_position()` out, once per physics tick — the docs are firm about that cadence). Your code stays dumb: walk toward the next path point at goat speed.

The behaviour on top is the Canvas round's, unchanged: bumped Ada within the last 3 seconds → run home; Ada within 10 m → chase; else wander to a random floor cell. A selector over three branches, tried in order.

![The goat's behaviour selector: run home if it just bumped Ada, else chase inside 10 m, else wander](../../images/gd3-behaviour-tree.svg)

[[game-development/27-game-ai-1-pathfinding|Core lesson 27]] found paths with A* on a grid. Here Godot's navigation server finds the path for you while the game runs.

## Terms used in this lesson
<!-- bite: 465379f1-cc6b-4020-b7cd-dd844142968b -->

1. **NavigationMesh**: A NavigationMesh is the baked walkable surface (polygons), with agent settings like radius — the clearance kept from obstacles. The `NavigationRegion3D` node holds one for its map.
2. **NavigationAgent3D**: A NavigationAgent3D is the navigator attached to a moving body. Set `target_position`, then each tick walk toward `get_next_path_position()` until `is_navigation_finished()`.
3. **Bake**: Baking builds the NavigationMesh from geometry. `bake_navigation_mesh(false)` bakes synchronously on the calling thread — slower for big worlds, exact for this one.
4. **Wander target**: A wander target is a random walkable point chosen periodically so an idle agent patrols without a fixed route. Ours picks from [[game-development/engines/godot/14-the-market-from-a-map|lesson 14]]'s `floor_points`.

## Step 1: the navigation region
<!-- bite: 101a5e49-e39c-4e0b-8631-de503e74e6f3 -->

In `market.tscn`, add a **NavigationRegion3D** child of `Market`. In its Inspector:

1. **Navigation Mesh → New NavigationMesh**.
2. On the mesh resource (click it to edit): **Agent Radius** 0.4 (Ada's capsule radius — the goat keeps stall clearance like she needs), and **Source Geometry Mode: Collision Meshes**, so the bake reads our stall and ground collision shapes (the code-built bodies of [[game-development/engines/godot/14-the-market-from-a-map|lesson 14]]), not drawn meshes.

Then in `market.gd`, at the end of `_ready()` (after `_place_market()` — the bake must see the stalls), add:

```gdscript
	$NavigationRegion3D.bake_navigation_mesh(false)
```

`false` means bake now, on this thread, before the goat's first path query. The threaded default would finish whenever it finishes.

**Done when** `market.tscn` holds the region with a mesh assigned, and running the scene shows no navigation errors in Output.

## Step 2: make goat3d.tscn and goat3d.gd
<!-- bite: dd894c69-a262-4850-9a55-12d74548eedf -->

New scene, **CharacterBody3D** root named `Goat3D`, saved as `goat3d.tscn`:

- `BodyPivot` (**Node3D**) holding `Body` (**MeshInstance3D**, **CapsuleMesh** Radius 0.5 Height 1.2 at $(0, 0.8, 0)$, grey material) and a `Face` nose box like Ada's at $(0, 1.0, 0.55)$;
- `CollisionShape3D` with **CapsuleShape3D** (Radius 0.5, Height 1.4) at $(0, 0.7, 0)$;
- `NavigationAgent3D` child of the root (defaults are fine; path desired distance stays 1.0).

Attach `goat3d.gd`:

```gdscript
class_name Goat3D
extends CharacterBody3D

signal bumped(goat: Goat3D)

const SPEED := 2.5
const NOTICE := 10.0
const HOME_TIME := 3.0
const GRAVITY := 28.0
const MAX_FALL := 20.0

var target: Node3D
var home_position := Vector3.ZERO
var wander_point := Vector3.ZERO
var floor_points: Array[Vector3] = []
var repath_timer := 0.0
var home_timer := 0.0
var wander_timer := 0.0
var bump_cooldown := 0.0

@onready var agent: NavigationAgent3D = $NavigationAgent3D
@onready var body_pivot: Node3D = $BodyPivot

func _ready() -> void:
	home_position = global_position
	target = get_tree().get_first_node_in_group("player") as Node3D

func _physics_process(delta: float) -> void:
	if target == null:
		target = get_tree().get_first_node_in_group("player") as Node3D
	home_timer = maxf(0.0, home_timer - delta)
	bump_cooldown = maxf(0.0, bump_cooldown - delta)

	var goal := wander_point
	if home_timer > 0.0:
		goal = home_position
	elif target and global_position.distance_to(target.global_position) <= NOTICE:
		goal = target.global_position
	else:
		wander_timer -= delta
		if wander_timer <= 0.0 and not floor_points.is_empty():
			wander_point = floor_points[randi() % floor_points.size()]
			goal = wander_point
			wander_timer = 3.0

	repath_timer -= delta
	if repath_timer <= 0.0:
		agent.target_position = goal
		repath_timer = 0.5

	var dir := Vector3.ZERO
	if not agent.is_navigation_finished():
		var next_point := agent.get_next_path_position()
		dir = next_point - global_position
		dir.y = 0.0
		if dir.length() > 0.05:
			dir = dir.normalized()
	velocity.x = dir.x * SPEED
	velocity.z = dir.z * SPEED
	if is_on_floor():
		velocity.y = -0.5
	else:
		velocity.y = maxf(velocity.y - GRAVITY * delta, -MAX_FALL)
	move_and_slide()

	if dir.length() > 0.05:
		var target_yaw := atan2(dir.x, dir.z)
		body_pivot.rotation.y = lerp_angle(body_pivot.rotation.y, target_yaw, minf(1.0, 8.0 * delta))

	if target and bump_cooldown <= 0.0 and global_position.distance_to(target.global_position) < 1.0:
		bumped.emit(self)
		home_timer = HOME_TIME
		bump_cooldown = 1.0
		repath_timer = 0.0
```

The selector is the first branch block exactly as the Canvas round defines it: home for 3 s after a bump, chase within 10 m, otherwise wander to a fresh random floor cell every 3 s. Repathing twice a second is the Canvas build's cadence too — the target may move, the path need not be replanned every tick. Speed 2.5 m/s is the Canvas market goat's speed.

**Done when** `goat3d.tscn` saves and the script compiles.

## Step 3: place the goat and connect the bump
<!-- bite: b1fba257-a780-4b14-b8a1-fb8e7d80b2c6 -->

In `market.gd`: add the preload, and after the player instancing in `_ready()` place the goat at the parsed `goat_position`, hand it the floor points, and connect its bump:

```gdscript
const GOAT3D_SCENE: PackedScene = preload("res://goat3d.tscn")
```

```gdscript
	var goat := GOAT3D_SCENE.instantiate() as Goat3D
	goat.position = goat_position
	goat.floor_points = floor_points
	add_child(goat)
	goat.bumped.connect(_on_goat_bumped)
```

```gdscript
func _on_goat_bumped(_goat: Goat3D) -> void:
	print("Goat bumped Ada!")
```

Order matters for one reason: the player is instanced (and joins `"player"`) before the goat's `_ready()` looks the group up — [[game-development/engines/godot/15-a-third-person-character-and-camera|lesson 15]]'s placement already precedes this block.

Save and press **F6**. The goat wanders the aisles without entering stalls, turns toward you inside 10 m and paths around corners after you, bumps you (Output prints), then runs home and ignores you for 3 seconds.

## Worked example: the selector, traced
<!-- bite: 7bc04b23-7ece-4abf-b39e-ccc1de1bbcb1 -->

The three-branch choice with the Canvas round's constants (notice 10 m, home 3 s):

| Seconds since bump | Distance to Ada | Branch | Goal |
|---|---|---|---|
| 0.5 | 3 m | **home** (bump $< 3$ s wins) | goat's home cell |
| 5.0 | 8 m | **chase** ($8 \le 10$) | Ada's position |
| 5.0 | 15 m | **wander** | a random floor cell |

Order is the lesson: the bump timer is checked *first*, so a goat that just caught you disengages even with Ada beside it — the bump cooldown plus the home run is what makes the $-10$ s penalty in [[game-development/engines/godot/18-the-shopping-list-and-the-clock|lesson 18]] a single event, not a machine-gun of penalties while the goat stands on you.

## Your project so far
<!-- bite: e348b360-7316-4b3f-afd8-df1435d432e1 -->

```text
rooftop-runner/
├── market.tscn            + NavigationRegion3D (mesh: radius 0.4, collision source)
├── market.gd              + bake call, goat instanced, bump handler (print)
└── goat3d.tscn/goat3d.gd  selector: home / chase / wander, signal bumped
```

## Common pitfalls
<!-- bite: 2d2325e4-b9a9-40fd-9a12-b8412a7f7c55 -->

1. **The goat stands still forever.** The bake ran before the stalls existed (it is at the end of `_ready()`, after `_place_market()` — keep it there), or threaded baking had not finished when the first path was requested. Synchronous `bake_navigation_mesh(false)` removes the race.
2. **The goat's first target is itself.** `target_position` defaults to the agent's own position and `wander_point` starts at `Vector3.ZERO` — the market centre — until the first wander roll. Harmless here (it walks to centre first), but know why the opening seconds look odd; initialising `wander_timer` to 0 as written makes it roll on tick one.
3. **Paths clip stall corners.** `agent_radius` on the NavigationMesh is larger than the gaps the goat must pass, or the bake used drawn meshes instead of collision shapes and baked the awnings' overhang into the walkable area. Radius 0.4 (Ada's capsule) with Collision Meshes source is the working set.

## Check your understanding
<!-- bite: acb161c8-8107-4dea-9355-0ff2f5e442a1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d7d16186" -->
   The goat bumped Ada 1 second ago and she is 4 m away. Which branch runs?

   - [x] **home** — the bump timer is checked first, and 1 s < 3 s
   - [ ] **chase** — she is inside the 10 m notice radius
   - [ ] **wander** — bumps do not affect the goat
   - [ ] It depends on the repath timer

   <details><summary>Answer</summary>

   Selector order: home (bump < 3 s) beats chase (≤ 10 m) beats wander. The goat disengages after a bump even with Ada right there.

   </details>

2. <!-- q: mcq id="1eb85017" -->
   Why is `agent.target_position` refreshed only twice a second instead of every tick?

   - [x] The path to a moving target does not need replanning every tick; twice a second tracks her well at a fraction of the cost
   - [ ] `target_position` can only be set twice a second by the engine
   - [ ] Setting it every tick makes the goat slower
   - [ ] The navigation server rejects frequent updates

   <details><summary>Answer</summary>

   Repathing is the expensive part (a graph search over the mesh). At 2.5 m/s the goat moves 1.25 m between repaths — plenty fresh — and [[game-development/libraries/canvas-threejs/28-goats-that-find-their-way/index|lesson 28]]'s Canvas build replans at the same cadence.

   </details>

3. <!-- q: open id="9c7d47d3" -->
   Godot also offers `AStarGrid2D`, a built-in grid A* — which would fit this market's cells directly. Why bake a navmesh here instead?

   <details><summary>Answer</summary>

   Model answer: the navmesh path is the general engine skill — baked from collision geometry, it works for any level shape, slopes and remodels, not just uniform grids. `AStarGrid2D` is the better tool when the world *is* a clean grid you fully control (and [[game-development/27-game-ai-1-pathfinding|core lesson 27]]'s skill transfers directly); the navmesh is what production Godot games use for free-form 3D levels. Tradeoff, not right/wrong — the selector and steering code above stay identical either way, only the path source changes.

   </details>

## Before moving on
<!-- bite: 39384207-97a7-42ca-a7b8-62f40c6b2678 -->

You're done when the goat wanders without entering stalls, chases around corners inside 10 m, prints on a bump, and runs home ignoring you for 3 seconds.

**Next:** [[game-development/engines/godot/18-the-shopping-list-and-the-clock|The Shopping List and the Clock]]. The goat has a job now in the round's rules: collect all five items, reach the exit, beat the 120-second clock.

## About this lesson
<!-- bite: c91d57c4-f729-4e7f-bebe-e7d42166f74d -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions. `NavigationAgent3D` and `bake_navigation_mesh` calls were checked against the Godot stable docs on 2026-12-12; the round constants (120 s, −10 s, 3 s home, 10 m notice, goat 2.5 m/s) are the shared ones from the Canvas build's round lab.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
