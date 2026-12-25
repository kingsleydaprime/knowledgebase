---
id: bc153f97-0bbf-4bc6-85d4-13cd7dd492be
---

# The Market from a Map

**To change the market, you change a few letters in a text file.**

## Before you start
<!-- bite: 29556f64-b3c9-42a2-a053-91a6fb21181d -->

You have [[game-development/engines/godot/13-into-3d|lesson 13]]'s `market.tscn`: sky, sun, ground plane, camera, spinning box. The Canvas build's [[game-development/libraries/canvas-threejs/22-the-market-as-a-grid/index|lesson 22]] builds this same map in Three.js; here Godot builds it from nodes.

After this lesson you will be able to:

- convert map cells to world metres with a half-cell offset and a centred origin;
- build a `StaticBody3D` stall (mesh + collision shape) from code, with shared materials;
- parse one text file into geometry plus named positions for later lessons.

## What the market map file builds
<!-- bite: 6e072a4d-f82d-436f-9fd2-f881ec12b727 -->

How does one text file become a 3D market?

![The market map as a 12 by 10 grid: 63 stalls, 5 shopping items, Ada's start, the goat and the exit](../../images/gd3-market-map.svg)

`market.txt` is 12 columns × 10 rows. `#` is a stall (63 of them), `.` open floor, `P` Ada's start, `G` the goat, `E` the exit, and `T`, `Y`, `O`, `R`, `F` the five shopping items. The file has to produce two things: **geometry** (stalls you can see and bump into) and **data** (positions later lessons reuse — the player's spawn, the goat's wander cells, the items). Parsing it once, at startup, into both is the whole lesson.

Each cell is 2 m square ([[game-development/27-game-ai-1-pathfinding|the same CELL the Canvas build uses]]), so the market is 24 m × 20 m, centred on the origin: cell $(x, y)$ maps to world $(2x + 1 - 12,\ 0,\ 2y + 1 - 10)$ metres — the $+1$ is the half-cell to the cell's centre, and the $-12$, $-10$ are half the map's size in metres.

`market.gd` does the reading, and gives every stall an awning. It's the same text-map pattern as Rooftop Runner's level, with one more dimension.

## Terms used in this lesson
<!-- bite: 050de848-eabe-4029-a5b9-9abe9fb1b3f3 -->

1. **StaticBody3D**: A StaticBody3D is an immovable physics body. Stalls and the ground are static bodies: characters collide with them, they never move.
2. **BoxShape3D / BoxMesh**: BoxShape3D is the collision box (size in metres); BoxMesh is the drawn box. A stall needs both, the same size, or it looks solid and feels ghostly — or the reverse.
3. **StandardMaterial3D**: A StandardMaterial3D sets a mesh's surface look: albedo colour, roughness. One material shared by 63 stalls is one resource; making 63 copies wastes memory for nothing.
4. **Cell to world**: Cell-to-world conversion turns grid coordinates into metres: centre $= (x + 0.5) \times \text{CELL} - \text{half map size}$, per axis.

## Step 1: get the map, clear the test props
<!-- bite: 89de57ef-cdeb-41a7-ad87-e9bc4aefef36 -->

Download the shared map into the project root:

```bash
curl -o market.txt https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/market.txt
```

In `market.tscn`, delete the `SpinBox` and the lesson-13 `Ground` plane (the code-built ground replaces both). Keep `WorldEnvironment`, `DirectionalLight3D` and `Camera3D`.

**Done when** `market.txt` is in the FileSystem panel and the scene holds only sky, sun and camera.

## Step 2: build the market in code
<!-- bite: 7471e467-2437-4f4b-9b9b-c2922502e03c -->

Replace `market.gd` with the whole file:

```gdscript
extends Node3D

const CELL := 2.0
const ITEM_CODES := ["T", "Y", "O", "R", "F"]

var cols := 0
var rows := 0
var stall_count := 0
var spawn_position := Vector3.ZERO
var exit_position := Vector3.ZERO
var goat_position := Vector3.ZERO
var floor_points: Array[Vector3] = []
var items: Array = []

func _ready() -> void:
	_place_market()
	$Camera3D.position = Vector3(0, 20, 16)
	$Camera3D.look_at(Vector3.ZERO, Vector3.UP)
	print("Stalls: ", stall_count)

func _cell_to_world(cell: Vector2i) -> Vector3:
	return Vector3(
		(cell.x + 0.5) * CELL - cols * CELL * 0.5,
		0.0,
		(cell.y + 0.5) * CELL - rows * CELL * 0.5)

func _mat(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.9
	return material

func _place_market() -> void:
	var text := FileAccess.get_file_as_string("res://market.txt")
	var lines := text.strip_edges().split("\n")
	rows = lines.size()
	cols = lines[0].length()

	_make_ground()

	var stall_materials := [
		_mat(Color(0.72, 0.38, 0.24)),
		_mat(Color(0.24, 0.52, 0.55)),
		_mat(Color(0.78, 0.62, 0.28)),
	]
	var awning_materials := [
		_mat(Color(0.85, 0.30, 0.25)),
		_mat(Color(0.92, 0.75, 0.30)),
		_mat(Color(0.35, 0.65, 0.40)),
	]

	for y in rows:
		var row: String = lines[y]
		for x in cols:
			var cell := Vector2i(x, y)
			var world := _cell_to_world(cell)
			match row[x]:
				"#":
					_make_stall(world, stall_materials[(x + y) % 3], awning_materials[(x * 2 + y) % 3])
					stall_count += 1
				"P":
					spawn_position = world
					floor_points.append(world)
				"G":
					goat_position = world
					floor_points.append(world)
				"E":
					exit_position = world
					floor_points.append(world)
				"T", "Y", "O", "R", "F":
					items.append({"code": row[x], "world": world})
					floor_points.append(world)
				".":
					floor_points.append(world)

func _make_ground() -> void:
	var body := StaticBody3D.new()
	add_child(body)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(cols * CELL, 1.0, rows * CELL)
	shape.shape = box
	shape.position = Vector3(0, -0.5, 0)
	body.add_child(shape)
	var mesh_instance := MeshInstance3D.new()
	var ground_mesh := BoxMesh.new()
	ground_mesh.size = box.size
	ground_mesh.material = _mat(Color(0.52, 0.60, 0.48))
	mesh_instance.mesh = ground_mesh
	mesh_instance.position = Vector3(0, -0.5, 0)
	add_child(mesh_instance)

func _make_stall(world: Vector3, body_material: Material, awning_material: Material) -> void:
	var body := StaticBody3D.new()
	body.position = world
	add_child(body)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(1.7, 2.6, 1.7)
	shape.shape = box
	shape.position = Vector3(0, 1.3, 0)
	body.add_child(shape)
	var mesh_instance := MeshInstance3D.new()
	var stall_mesh := BoxMesh.new()
	stall_mesh.size = box.size
	stall_mesh.material = body_material
	mesh_instance.mesh = stall_mesh
	mesh_instance.position = Vector3(0, 1.3, 0)
	body.add_child(mesh_instance)
	var awning := MeshInstance3D.new()
	var awning_mesh := BoxMesh.new()
	awning_mesh.size = Vector3(1.9, 0.15, 1.9)
	awning_mesh.material = awning_material
	awning.mesh = awning_mesh
	awning.position = Vector3(0, 2.75, 0)
	body.add_child(awning)
```

Read the flow. `_place_market()` reads the file once, sizes the ground body and mesh from the real dimensions, then walks every cell exactly once: `#` becomes a stall body (three shared materials cycled by cell, so the market is striped but only six materials exist), and every non-`#` cell is recorded — spawn, exit, goat home, item positions as dictionaries, and every walkable cell centre in `floor_points` for the goat's wandering in [[game-development/engines/godot/17-goats-that-find-their-way|lesson 17]]. `_ready()` then lifts the lesson-13 camera to $(0, 20, 16)$ looking down at the whole market for inspection; [[game-development/engines/godot/15-a-third-person-character-and-camera|lesson 15]] replaces it with a follow rig.

Press **F6**. The Output prints `Stalls: 63`.

**Done when** the overhead view shows the full market from `market.txt` — border stalls, inner maze — and the Output count is 63.

## Worked example: two cells to world
<!-- bite: af3f71c2-a060-4188-ad2a-aebc8090224f -->

**Formula:** world $x = (x_{\text{cell}} + 0.5) \times 2 - 12$, world $z = (y_{\text{cell}} + 0.5) \times 2 - 10$

**Case 1 — Ada's start `P` at cell $(1, 1)$:**

$$x = 1.5 \times 2 - 12 = -9, \qquad z = 1.5 \times 2 - 10 = -7$$

Spawn: $(-9, 0, -7)$, nine metres west and seven north of centre — top-left area of the map, as drawn.

**Case 2 — tomatoes `T` at cell $(10, 1)$:**

$$x = 10.5 \times 2 - 12 = 9, \qquad z = 1.5 \times 2 - 10 = -7$$

Tomatoes: $(9, 0, -7)$, east end of the same row. The $+0.5$ is the part everyone forgets: without it, positions land on cell corners, half a cell (1 m) off from where the stall was drawn.

## Your project so far
<!-- bite: c7453cfa-12fc-4476-804d-5dde0ed56c10 -->

```text
rooftop-runner/
├── market.txt            12 × 10: 63 stalls, 5 items, P, G, E
└── market.tscn           Market (market.gd)
    ├── WorldEnvironment, DirectionalLight3D, Camera3D (overview)
    ├── Ground body+mesh  (code)
    └── 63 stall bodies   (code, mesh + collision + awning each)
    spawn_position, exit_position, goat_position, floor_points, items
        all parsed and stored for lessons 15–18
```

## Common pitfalls
<!-- bite: 45c9b04e-5879-4e5c-90ce-feec562621db -->

1. **Stalls you can walk through (next lesson's bug, this lesson's cause).** The mesh was added but the `CollisionShape3D` was forgotten, or `box.size` on the shape differs from the mesh. Shape and mesh sizes are set from the same `box` here on purpose.
2. **Everything is shifted half a cell.** The $+0.5$ in `_cell_to_world` was dropped: positions sit on corners, Ada spawns half a metre off, later the goat's target points sit on stall edges.
3. **63 stalls, 63 materials, memory creep.** A material created inside `_make_stall` per stall. The lesson creates six materials once and cycles them — share resources by type, not by instance.

## Check your understanding
<!-- bite: d466097d-abe5-471d-8961-eb77b2c20cf8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3c276215" -->
   Using the lesson's conversion, which world position is cell $(0, 0)$?

   - [x] $(-11, 0, -9)$
   - [ ] $(0, 0, 0)$
   - [ ] $(-12, 0, -10)$
   - [ ] $(1, 0, 1)$

   <details><summary>Answer</summary>

   $x = 0.5 \times 2 - 12 = -11$, $z = 0.5 \times 2 - 10 = -9$: the centre of the top-left cell, one metre in from each corner.

   </details>

2. <!-- q: mcq id="fc6b24b3" -->
   Why does `_make_stall()` add both a `BoxShape3D` and a `BoxMesh` of the same size?

   - [x] The shape is what bodies collide with; the mesh is only what is drawn — one without the other is a ghost stall or an invisible wall
   - [ ] Godot requires paired shape and mesh nodes
   - [ ] The mesh is copied into the shape automatically for physics
   - [ ] Shadows need the shape

   <details><summary>Answer</summary>

   Rendering and physics are separate systems. `BoxMesh` draws, `BoxShape3D` (inside a body) collides. They must match, or the market looks solid where you can walk, or blocks where nothing shows.

   </details>

3. <!-- q: open id="74ca4c11" -->
   `floor_points` collects every non-`#` cell centre. What is it for, and why cell centres rather than corners?

   <details><summary>Answer</summary>

   Model answer: [[game-development/engines/godot/17-goats-that-find-their-way|lesson 17]]'s goat wanders by picking a random point from `floor_points` and pathing there. Centres are guaranteed inside open cells, a metre from any stall face, so a wander target never sits inside geometry; corners could be inside a stall's footprint.

   </details>

## Before moving on
<!-- bite: f5646535-f2d5-4afa-8b14-a5efb35caccf -->

You're done when F6 shows the whole market from overhead, the Output reads `Stalls: 63`, and you can convert any cell to its world position on paper.

**Next:** [[game-development/engines/godot/15-a-third-person-character-and-camera|A Third-Person Character and Camera]]. The market stands empty; next Ada gets a body and the camera that follows her through it.

## About this lesson
<!-- bite: 6b90655a-e4f7-404b-9cd7-2f21da09cae0 -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions. The map statistics (63 stalls, 12 × 10, item cells) are counted from `market.txt` itself, the shared file every build uses.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
