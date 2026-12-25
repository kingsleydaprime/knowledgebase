---
id: a9ea4b99-8847-407d-9f9c-4dbc5c23132b
---

# The Shopping List and the Clock

**A clock turns a walk round the market into a game.**

## Before you start
<!-- bite: e103eb8e-e4ea-44f6-a836-2148b79e2f3b -->

You have [[game-development/engines/godot/17-goats-that-find-their-way|lesson 17]]'s market: Ada, crates, goat with selector, and `_on_goat_bumped()` printing. This lesson replaces that print with the penalty, and adds the HUD, the items and the exit.

After this lesson you will be able to:

- build pickup `Area3D` scenes and place them from parsed markers;
- run a round state (shopping / won / lost) with a countdown and a hit penalty;
- show list, clock and messages on a CanvasLayer HUD updated from game state.

## What a round's states are
<!-- bite: 6f7e6187-4353-4462-a86d-5602b7cbe095 -->

What ends a round of Market Maze?

![The goat's behaviour and the round rules share one picture's worth of constants: 120 seconds, minus 10 per bump, items then exit](../../images/gd3-behaviour-tree.svg)

Three states. **Shopping**: clock runs, items collect, goat bumps cost 10 s. **Won**: reached the exit with the full list. **Lost**: clock hit zero. Everything that can happen — item collected, exit entered, goat bumped, clock ticked — is a signal or a timer line arriving in `market.gd`, which owns the state, the remaining list, and the HUD text. The goat already runs home after a bump ([[game-development/engines/godot/17-goats-that-find-their-way|lesson 17]]); the penalty is just Main listening properly.

There are five items on the list, the exit is a green pad, and the clock starts at 120 seconds. These are the same rules as [[game-development/28-game-ai-2-behaviour-trees-and-utility|core lesson 28]].

## Terms used in this lesson
<!-- bite: f6bbbc37-c8eb-4154-b80d-bd2dfe89d86f -->

1. **Round state**: Round state is the small enum — `SHOPPING`, `WON`, `LOST` — that gates every rule: the clock only ticks in `SHOPPING`, bumps only count in `SHOPPING`, the exit only wins with a complete list.
2. **Area3D pickup**: An Area3D pickup is a trigger volume: `body_entered` fires when Ada walks in, the item announces `collected`, and frees itself. No collision response — she walks through and it vanishes.
3. **HUD label**: A HUD label is a `Label` under a `CanvasLayer` ([[game-development/engines/godot/11-menus-the-hud-and-saving|lesson 11]]). Time, list and message are three labels rewritten from state every change.
4. **reload_current_scene**: Restarting by reloading the current scene rebuilds items, goat and clock from `market.txt` — the clean reset ([[game-development/engines/godot/11-menus-the-hud-and-saving|lesson 11]]'s `auto_start` static is not needed here; there is no title screen to skip).

## Step 1: make item3d.tscn
<!-- bite: a393ab58-f8f8-4b7e-9883-147a70444728 -->

New scene, **Area3D** root named `Item3D`, saved as `item3d.tscn`:

- `Mesh` (**MeshInstance3D**): **SphereMesh** (Radius 0.28, Height 0.56) at $(0, 0.9, 0)$, no material yet (assigned per instance in code);
- `Collision` (**CollisionShape3D**): **SphereShape3D** Radius 0.45 at $(0, 0.9, 0)$.

Attach `item3d.gd`:

```gdscript
class_name Item3D
extends Area3D

signal collected(item: Item3D)

var code := ""

func _ready() -> void:
	body_entered.connect(_on_body_entered)

func set_color(color: Color) -> void:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	var mesh_instance := $Mesh as MeshInstance3D
	mesh_instance.material_override = material

func _on_body_entered(body: Node3D) -> void:
	if body.is_in_group("player"):
		collected.emit(self)
		queue_free()
```

`$Mesh` is fetched inside `set_color` rather than cached `@onready`, because Market colours the item right after instantiating it, before it enters the tree — `@onready` variables are still null then. The item frees itself after announcing; Market cannot collect it twice because it no longer exists.

**Done when** `item3d.tscn` saves and the script compiles.

## Step 2: the HUD in market.tscn
<!-- bite: e58b8027-3ad0-4a93-8c0d-f7f55496e503 -->

Add a **CanvasLayer** named `UI` to `market.tscn` with three **Label** children: `TimeLabel` (offsets Left 8, Top 8, text "Time: 120"), `ListLabel` (offsets Left 8, Top 28), and `MessageLabel` (Anchors Preset Center, 480 × 24 around centre, Horizontal Alignment Center). Dark text colour as in [[game-development/engines/godot/11-menus-the-hud-and-saving|lesson 11]].

**Done when** the three labels exist under `UI`.

## Step 3: items, exit, state and clock in market.gd
<!-- bite: a2e57ec2-5ab9-4327-9bc3-312db6f7e360 -->

Add the restart action first: Input Map, `restart` = **R**.

Then the constants and state at the top of `market.gd`:

```gdscript
const ITEM_SCENE: PackedScene = preload("res://item3d.tscn")
const ROUND_SECONDS := 120.0
const HIT_PENALTY := 10.0
const ITEM_NAMES := {"T": "Tomato", "Y": "Yam", "O": "Onion", "R": "Rice", "F": "Fish"}
const ITEM_COLOURS := {
	"T": Color(0.86, 0.15, 0.15), "Y": Color(0.63, 0.38, 0.03),
	"O": Color(0.66, 0.33, 0.97), "R": Color(0.96, 0.96, 0.95), "F": Color(0.22, 0.74, 0.97),
}

enum RoundState { SHOPPING, WON, LOST }
var state: RoundState = RoundState.SHOPPING
var time_left := ROUND_SECONDS
var remaining: Array[String] = []
```

At the end of `_ready()` (after the goat placement), place items and exit and connect the goat properly, replacing [[game-development/engines/godot/17-goats-that-find-their-way|lesson 17]]'s print-only handler:

```gdscript
	_place_items()
	_place_exit()
```

(The goat's `bumped` connection from [[game-development/engines/godot/17-goats-that-find-their-way|lesson 17]] stays as it is — one connection. Connecting it again here would error; Step 3 only replaces what the handler *does*.)

Add the placement and state functions:

```gdscript
func _place_items() -> void:
	for item in items:
		var code: String = item["code"]
		var node := ITEM_SCENE.instantiate() as Item3D
		node.code = code
		node.set_color(ITEM_COLOURS[code])
		node.position = item["world"]
		add_child(node)
		node.collected.connect(_on_item_collected)
		remaining.append(code)

func _place_exit() -> void:
	var exit_area := Area3D.new()
	exit_area.position = exit_position
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(1.6, 1.0, 1.6)
	shape.shape = box
	shape.position = Vector3(0, 0.5, 0)
	exit_area.add_child(shape)
	var pad := MeshInstance3D.new()
	var pad_mesh := BoxMesh.new()
	pad_mesh.size = Vector3(1.6, 0.1, 1.6)
	pad_mesh.material = _mat(Color(0.25, 0.75, 0.35))
	pad.mesh = pad_mesh
	pad.position = Vector3(0, 0.05, 0)
	exit_area.add_child(pad)
	add_child(exit_area)
	exit_area.body_entered.connect(_on_exit_entered)

func _physics_process(delta: float) -> void:
	if state == RoundState.SHOPPING:
		time_left = maxf(0.0, time_left - delta)
		if time_left <= 0.0:
			_finish(false, "The market has closed!")
		_update_hud()

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("restart"):
		get_tree().reload_current_scene()

func _on_item_collected(item: Item3D) -> void:
	if state != RoundState.SHOPPING:
		return
	remaining.erase(item.code)
	if remaining.is_empty():
		$UI/MessageLabel.text = "All items! Get to the green exit!"
	else:
		$UI/MessageLabel.text = "Got the %s! %d to go." % [ITEM_NAMES[item.code], remaining.size()]
	_update_hud()

func _on_exit_entered(body: Node3D) -> void:
	if state != RoundState.SHOPPING or not body.is_in_group("player"):
		return
	if remaining.is_empty():
		_finish(true, "Shopping done!")
	else:
		$UI/MessageLabel.text = "You still need: %s" % ", ".join(remaining)

func _on_goat_bumped(_goat: Goat3D) -> void:
	if state != RoundState.SHOPPING:
		return
	time_left = maxf(0.0, time_left - HIT_PENALTY)
	$UI/MessageLabel.text = "Goat bump! -10 seconds"
	if time_left <= 0.0:
		_finish(false, "The market has closed!")
	_update_hud()

func _finish(won: bool, message: String) -> void:
	state = RoundState.WON if won else RoundState.LOST
	$UI/MessageLabel.text = message
	_update_hud()

func _update_hud() -> void:
	$UI/TimeLabel.text = "Time: %d" % int(ceil(time_left))
	var lines := "Shopping list:"
	for code in ITEM_NAMES.keys():
		var mark := "[ ]" if code in remaining else "[x]"
		lines += "\n%s %s" % [mark, ITEM_NAMES[code]]
	$UI/ListLabel.text = lines
```

Notes on the traps inside. `remaining` is filled during `_place_items`, *before* `add_child` triggers the item's `_ready` — order in the loop is instantiate, configure, position, add, connect, and any order where `add_child` comes after `set_color` works because `$Mesh` is fetched by path, not `@onready`. The goat-bump handler is [[game-development/engines/godot/17-goats-that-find-their-way|lesson 17]]'s, with its `print` replaced by the penalty — and it guards on `SHOPPING`, so bumps after the round ends are free. The clock ticks in `_physics_process` on the Market root (a plain `Node3D` gets physics callbacks too) but only in `SHOPPING`.

Save and press **F6**. Collect four items (message counts down), step on the exit early (it lists what is missing), take a goat bump (−10 s on the clock), finish the list, exit to win. Press **R** to restart. To test losing without waiting two minutes, temporarily set `ROUND_SECONDS` to 15, run the clock out, then put 120 back.

**Done when** a full round can be won and lost, bumps cost exactly 10 seconds once each, and **R** restarts cleanly.

## Worked example: the clock after a bump
<!-- bite: c73819d5-28ee-4514-89a7-a0ed3be7ad37 -->

**Formula:** time left $= \text{round seconds} - \text{elapsed} - \text{penalties}$

**What we know:** round 120 s, elapsed 37.5 s, one goat bump at −10 s.

**What we want:** time left $= ?$

**Put in the values:**

$$120 - 37.5 - 10 = 72.5 \text{ s}$$

The HUD shows `Time: 73` (it rounds up with `ceil`, so the last second displays until it truly expires). Every further bump subtracts another 10; the state flips to `LOST` the tick the result reaches 0.

## Your project so far
<!-- bite: cf492aa2-e665-4c71-9ac2-4201fb21b20f -->

```text
rooftop-runner/
├── item3d.tscn/item3d.gd    sphere pickup, signal collected, set_color()
├── market.tscn              + UI (Time/List/Message labels)
└── market.gd                round state, items+exit placement,
                             clock, -10s penalty, restart on R
```

## Common pitfalls
<!-- bite: ee9ba8ea-5dcc-4566-af62-eef5e819ca0d -->

1. **Items never collect.** The item was coloured and positioned but `body_entered` is connected in its `_ready()` — if Market connects `collected` *after* `add_child`, the connection still lands before any walk-in, so check instead that Ada is actually in the `"player"` group ([[game-development/engines/godot/15-a-third-person-character-and-camera|lesson 15]]'s `_ready`) and the item's `Collision` shape exists. An `Area3D` with a shape but no monitoring issues is the usual silent failure: both defaults are on, so look at the shape.
2. **The penalty fires twenty times.** `_on_goat_bumped` is connected twice ([[game-development/engines/godot/17-goats-that-find-their-way|lesson 17]]'s connection plus Step 3's), or the `SHOPPING` guard was dropped and the round-over goat keeps taxing a finished clock. One connection, guarded handler.
3. **Restart does nothing / errors.** `restart` action missing from the Input Map, or `_input` placed on a pausable node while the tree is paused — this game never pauses the tree, so the action name is the usual culprit. Output names unknown actions.

## Check your understanding
<!-- bite: 1ff4bd6e-4c75-4612-9155-f92d8c1d8838 -->

Try each one before you open the answer.

1. <!-- q: mcq id="49abd9f1" -->
   Elapsed time is 37.5 s with one goat bump. What does the clock show?

   - [x] 73 seconds (72.5 rounded up)
   - [ ] 82 seconds
   - [ ] 72 seconds
   - [ ] 110 seconds

   <details><summary>Answer</summary>

   $120 - 37.5 - 10 = 72.5$, displayed with `ceil` as 73. The bump is a flat −10, not scaled by anything.

   </details>

2. <!-- q: mcq id="5820e4f9" -->
   Ada steps on the green exit with two items still on the list. What happens?

   - [x] A message lists what is missing; the round continues
   - [ ] She wins anyway — reaching the exit is the goal
   - [ ] She loses 10 seconds, like a goat bump
   - [ ] The exit refuses her by pushing her out

   <details><summary>Answer</summary>

   `_on_exit_entered` checks `remaining.is_empty()` first: not empty, so it names the missing items and the state stays `SHOPPING`. The exit only wins a complete list.

   </details>

3. <!-- q: open id="7dab8aab" -->
   Why does the item free itself (`queue_free()`) inside its own `body_entered` handler, rather than Market freeing it in the `collected` handler?

   <details><summary>Answer</summary>

   Model answer: either place works for a single collection, but self-freeing makes double-collection impossible by construction — the item is gone the instant it announces. It also keeps the rule "a pickup exists once" inside the pickup, so Market never has to track which items are still alive. (In GDScript the free is deferred to the end of the physics step, so emitting the signal first is safe.)

   </details>

## Before moving on
<!-- bite: 521126d1-20f8-4218-a3db-1d6c11a507cf -->

You're done when a full round wins and loses correctly, a bump costs exactly ten seconds once, and **R** deals a fresh market.

**Next:** [[game-development/engines/godot/19-performance-and-shipping-market-maze|Performance and Shipping Market Maze]]. The game is complete; next it gets fast (one draw call for 63 stalls) and shipped to itch.io.

## About this lesson
<!-- bite: 671470b6-1e60-4cb4-aed2-85937689cb4b -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions. The round numbers (120 s, −10 s, five items, exit rule) are the shared ones asserted by `scripts/diagrams/gamedev3d.py`, from the Canvas build's round lab.
- **Level:** beginner. Lesson 19 of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
