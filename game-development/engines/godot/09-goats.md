---
id: 3668ad1b-3580-4af4-ad57-79ea265abc4e
---

# Goats

**A goat that can't see the edge of the roof walks off it.**

## Before you start
<!-- bite: afbf0f38-b796-4721-9b9b-797869356adb -->

You have [[game-development/engines/godot/08-sprites-and-animation|lesson 08]]'s project: animated Ada on the tile level, camera following. The level file already marks where everything goes: `G` at tile $(15, 7)$ is the goat's roof, and the six `*` cells are puff-puff.

After this lesson you will be able to:

- build an enemy scene with raycast sensors for walls and drops;
- run a two-state patrol/chase machine with hysteresis (notice at 160 px, give up at 240 px);
- tell a stomp from a hurt by velocity and heights, and collect pickups with an `Area2D`.

## What the goat senses
<!-- bite: 36be3949-fae3-4e2b-b2a0-fbf5b06c1d9e -->

How does a goat know where Ada is, and where the edge of the roof is?

![The goat patrols between the gap at column 9 and the wall at column 15, turning round at each](../../images/gd-goat-patrol.svg)

A patrolling goat has to answer two questions every tick: *is there a wall ahead of my feet?* and *is there floor under the space ahead of me?* In the Canvas build those are pixel lookups in the tile grid. In Godot they are two **RayCast2D** nodes: short rays the physics server tests for you. `WallRay` points forward at feet height; `FloorRay` points down-forward. Wall hit, or floor missing, and the goat turns — or, while chasing, stops at the edge instead of running into the pit.

![The goat state machine: patrol becomes chase when Ada is within 160 px on its level; chase goes back to patrol past 240 px, and the gap between 160 and 240 is what stops flickering](../../images/gd-goat-states.svg)

Both rays sit under a `Facing` node whose $x$ scale is $1$ or $-1$, so turning the goat flips both rays without moving any of them. Collisions between Ada and the goat are the `Area2D` child's job, not the body's: overlap events arrive as signals, and the stomp rule decides what they mean.

The speeds, the notice distances and the stomp rule are the ones from [[game-development/13-enemy-state-machines|core lesson 13]] and [[game-development/14-character-collisions|core lesson 14]]. The puff-puff pickups use signals in the same way.

## Terms used in this lesson
<!-- bite: 1018d5c8-ff8a-47d3-9917-3f1aa8abdca6 -->

1. **RayCast2D**: A RayCast2D is a physics ray from the node in a direction (`target_position`) to a length. `is_colliding()` reports whether anything on its collision mask is in the way this tick.
2. **State machine**: A state machine is code with a `state` variable and rules for changing it. Ours has two states, `PATROL` and `CHASE`, and the rules are the 160/240 px distances above.
3. **Hysteresis**: Hysteresis is using different thresholds to enter and leave a state — chase starts at 160 px but only ends past 240 px. The gap stops the goat flickering between states when Ada hovers at one distance.
4. **Area2D**: An Area2D is a shape that overlaps things without colliding with them. It emits `body_entered` when a body overlaps it — exactly what pickups and hurt boxes need.
5. **Signal**: A signal is an announcement a node makes (`stomped`, `collected`) that other nodes can connect functions to. The goat announces; Main decides what happens.

## Step 1: make goat.tscn and goat.gd
<!-- bite: 7c9baac1-e7c7-4ee8-a0b5-04abb545d338 -->

Create a new scene with a **CharacterBody2D** root named `Goat`, save it as `goat.tscn`, and add:

- `Body` (**ColorRect**, Position $(-12, -10)$, Size $(24, 20)$, grey) — the Canvas goat is 24 × 20 too;
- `CollisionShape2D` with a `RectangleShape2D` of Size $(24, 20)$ at $(0, 0)$;
- `Facing` (**Node2D**), holding `WallRay` (**RayCast2D**, Position $(12, -4)$, Target Position $(10, 0)$) and `FloorRay` (**RayCast2D**, Position $(13, 9)$, Target Position $(0, 14)$);
- `HurtBox` (**Area2D**) with a `CollisionShape2D` child, `RectangleShape2D` $(24, 20)$ at $(0, 0)$.

Then set physics layers so the goat's rays only see tiles: select the `Player` root in `player.tscn` and set its **Collision Layer** to layer 2 only (in the Inspector's layer grid, untick 1, tick 2). Tiles are on physics layer 1, so Ada still collides with the world, the goat's rays (mask layer 1) ignore Ada's body, and `HurtBox` needs **Collision Mask** layer 2 to feel her.

Attach `goat.gd` to the `Goat` root:

```gdscript
class_name Goat
extends CharacterBody2D

signal stomped(body: Node2D)
signal touched_player(body: Node2D)

const PATROL_SPEED := 60.0
const CHASE_SPEED := 110.0
const NOTICE := 160.0
const GIVE_UP := 240.0
const SAME_LEVEL := 48.0
const GRAVITY := 1800.0
const MAX_FALL := 900.0

enum State { PATROL, CHASE }
var state: State = State.PATROL
var direction := 1.0

@onready var target: Node2D = get_tree().get_first_node_in_group("player") as Node2D
@onready var facing_node: Node2D = $Facing
@onready var wall_ray: RayCast2D = $Facing/WallRay
@onready var floor_ray: RayCast2D = $Facing/FloorRay

func _ready() -> void:
	$HurtBox.body_entered.connect(_on_hurt_box_body_entered)

func _physics_process(delta: float) -> void:
	var speed := PATROL_SPEED
	if target:
		var dx := target.global_position.x - global_position.x
		var dy := target.global_position.y - global_position.y
		var sees := absf(dy) <= SAME_LEVEL
		if state == State.PATROL and sees and absf(dx) <= NOTICE:
			state = State.CHASE
		elif state == State.CHASE and (not sees or absf(dx) > GIVE_UP):
			state = State.PATROL
		if state == State.CHASE:
			speed = CHASE_SPEED
			if absf(dx) > 4.0:
				direction = signf(dx)
	facing_node.scale.x = direction
	var blocked := wall_ray.is_colliding() or not floor_ray.is_colliding()
	if state == State.PATROL and blocked:
		direction = -direction
		facing_node.scale.x = direction
	var vx := direction * speed
	if state == State.CHASE and not floor_ray.is_colliding():
		vx = 0.0
	velocity.x = vx
	if is_on_floor():
		velocity.y = 0.0
	else:
		velocity.y = minf(velocity.y + GRAVITY * delta, MAX_FALL)
	move_and_slide()

func _on_hurt_box_body_entered(body: Node2D) -> void:
	if not body.is_in_group("player"):
		return
	var player_body := body as CharacterBody2D
	var feet := player_body.global_position.y + 14.0
	var my_top := global_position.y - 10.0
	if player_body.velocity.y > 0.0 and feet <= my_top + 4.0:
		stomped.emit(body)
		queue_free()
	else:
		touched_player.emit(body)
```

The speeds and distances are the shared ones: patrol 60 px/s, chase 110 px/s, notice 160, give up 240, same level within 48 px. Note the chase edge rule: at a drop the goat stops (`vx = 0`) rather than turning, so it waits at the gap — the patrol rule (`blocked` → turn) does not run in chase.

**Done when** `goat.tscn` saves with all five children and `goat.gd` has no red errors in the Script editor.

## Step 2: make puff.tscn
<!-- bite: 66aded7d-84ea-4077-9090-d2322f252fc9 -->

Create a scene with an **Area2D** root named `Puff`, save as `puff.tscn`, add a `Body` **ColorRect** (Position $(-6, -6)$, Size $(12, 12)$, gold hex `EAB308`) and a `CollisionShape2D` with a `RectangleShape2D` of $(12, 12)$. Attach `puff.gd`:

```gdscript
class_name Puff
extends Area2D

signal collected(puff: Puff)

func _ready() -> void:
	body_entered.connect(_on_body_entered)

func _on_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		collected.emit(self)
		queue_free()
```

The puff announces itself once and frees itself. `HurtBox` and the puff both detect Ada by the `"player"` group, which the next step adds.

**Done when** `puff.tscn` saves and its script compiles.

## Step 3: teach Ada about hurt, stomp bounce, and pits
<!-- bite: a497f87c-c35b-4253-b53e-1906d1a07501 -->

Three small edits to `player.gd`. First, with the constants, add `signal hurt` and a `spawn_position` variable; in `_ready()` (which currently assigns the sprite frames) also record the spawn and join the group:

```gdscript
var spawn_position: Vector2

func _ready() -> void:
	spawn_position = global_position
	add_to_group("player")
	sprite.sprite_frames = _make_frames()
	sprite.play("idle")
```

Second, in `_physics_process`, directly after `move_and_slide()`, add the pit check — below the level means a fall, and a fall is a hurt:

```gdscript
	move_and_slide()
	if global_position.y > 420.0:
		hurt()
```

Third, add the two functions at the end of the file:

```gdscript
func hurt() -> void:
	global_position = spawn_position
	velocity = Vector2.ZERO
	coyote_timer = 0.0
	buffer_timer = 0.0
	hurt.emit()

func stomp_bounce() -> void:
	velocity.y = -400.0
```

**Done when** `player.gd` compiles with the signal, the spawn record, and both functions.

## Step 4: place goats and puffs from the level, and wire the signals
<!-- bite: 05ea525d-1823-4081-bc7b-f9f722e92f40 -->

Edit `main.gd`: add the preloads and a score at the top, two new branches in `_place_level()` beside the `#` branch, a hurt connection in `_ready()`, and three handler functions:

```gdscript
const GOAT_SCENE: PackedScene = preload("res://goat.tscn")
const PUFF_SCENE: PackedScene = preload("res://puff.tscn")

var score := 0
```

```gdscript
			elif row[x] == "G":
				var goat := GOAT_SCENE.instantiate() as Goat
				goat.position = Vector2(x * TILE_SIZE + 16, y * TILE_SIZE + 16)
				add_child(goat)
				goat.stomped.connect(_on_goat_stomped)
				goat.touched_player.connect(_on_goat_touched)
			elif row[x] == "*":
				var puff := PUFF_SCENE.instantiate() as Puff
				puff.position = Vector2(x * TILE_SIZE + 16, y * TILE_SIZE + 20)
				add_child(puff)
				puff.collected.connect(_on_puff_collected)
```

```gdscript
func _on_goat_stomped(body: Node2D) -> void:
	(body as CharacterBody2D).stomp_bounce()
	print("Stomped the goat!")

func _on_goat_touched(body: Node2D) -> void:
	if body.has_method("hurt"):
		body.call("hurt")

func _on_puff_collected(_puff: Puff) -> void:
	score += 1
	print("Puff-puff: ", score, " / 6")

func _on_player_hurt() -> void:
	print("Ada is hurt!")
```

And in `_ready()`, after `_place_level(tiles)`, add `$Player.hurt.connect(_on_player_hurt)`. Notice the direction of calls, because it is the Godot idiom: goats and puffs **signal up** to Main, Main **calls down** to Ada (`stomp_bounce()`, `hurt()`). Nothing reaches sideways.

Save everything and press **F5**. Walk right: the goat patrols its roof between the gap and the block, chases when you come within 160 px on its level, and stops at the gap rather than diving in. Jump on its head to stomp (bounce 400 px/s up); walk into it at ground level to get hurt and respawn at the start. Running into a pit also respawns you. Grab a puff-puff and the Output counts it.

**Done when** all five behaviours — patrol, chase, edge stop, stomp bounce, hurt/respawn, puff count — happen in one run.

## Worked example: stomp or hurt
<!-- bite: 26f26a94-a975-4e75-a138-5d8f0ce8a16a -->

The rule from [[game-development/14-character-collisions|core lesson 14]], traced on three contacts. Ada is 20 × 28, the goat 24 × 20 with its top at $y = 236$.

| Ada's box | Previous bottom | $v_y$ | Rule | Result |
|---|---|---|---|---|
| $(390, 210)$ | 234 | $+300$ (falling) | falling and $234 \le 236 + 4$ | **stomp** |
| $(370, 228)$ | 256 | $0$ | not falling | **hurt** |
| $(390, 214)$ | 248 | $+300$ (falling) | falling but $248 > 240$ — too deep | **hurt** |

![Stomping a goat from above while falling, versus touching it from the side or standing level, which hurts Ada](../../images/gd-stomp-vs-hurt.svg)

The middle row is why velocity matters: overlapping the goat at ground level with $v_y = 0$ is a hurt even though her feet are below its top. The last row is why depth matters: falling, but already sunk past the goat's top edge — she hit its side on the way down.

## Your project so far
<!-- bite: 48dba7d4-27be-4455-ac76-06ea0c512fdc -->

```text
rooftop-runner/
├── goat.tscn / goat.gd     patrol/chase goat, signals stomped, touched_player
├── puff.tscn / puff.gd     pickup, signal collected
├── player.gd               + hurt signal, respawn, stomp_bounce, group "player"
└── main.gd                 + score, G/* placement, signal handlers
```

## Common pitfalls
<!-- bite: f53d57e3-1414-491d-981c-f28a2b392310 -->

1. **The goat turns at Ada instead of chasing her.** Her body is on physics layer 1, so `WallRay` (mask layer 1) collides with her and patrol reads "wall". Player on layer 2, rays on mask 1, `HurtBox` mask 2 — the three settings from Step 1.
2. **The goat walks off the edge while chasing.** The patrol `blocked` turn does not run in chase, and the chase edge stop checks `floor_ray` — if `FloorRay` was added but never enabled, or points the wrong way after the `Facing` flip, there is no stop. Chase the code path, not the node.
3. **Stomp never triggers; every touch hurts.** `body.velocity.y` is read after landing, or the feet test uses the current bottom instead of where she was. Falling onto the goat is the only stomp: $v_y > 0$ *and* feet at or above its top plus 4 px.

## Check your understanding
<!-- bite: caa2a371-bc3c-4882-83cd-21f7ffab952a -->

Try each one before you open the answer.

1. <!-- q: mcq id="32d2b8a0" -->
   The goat is patrolling and Ada appears 200 px away on the same level. What happens?

   - [x] Nothing — 200 is past the 160 notice distance, so it keeps patrolling
   - [ ] It chases, because 200 is less than the 240 give-up distance
   - [ ] It chases, because same level is all that matters
   - [ ] It turns round and walks away

   <details><summary>Answer</summary>

   Patrol → chase needs ≤ 160 px. The 240 rule is the *exit* threshold from chase; being between 160 and 240, the goat keeps whatever state it already had (hysteresis).

   </details>

2. <!-- q: mcq id="054f3349" -->
   Ada falls onto the goat with $v_y = +300$ px/s, and her previous bottom is at the goat's top $+2$ px. The goat's top is at $y = 236$. What happens?

   - [x] Stomp — falling, and $238 \le 236 + 4$
   - [ ] Hurt — any touch while falling is a hurt
   - [ ] Stomp — any touch from above is a stomp, velocity irrelevant
   - [ ] Nothing — areas cannot detect falling bodies

   <details><summary>Answer</summary>

   The rule is $v_y > 0$ and previous bottom $\le \text{top} + 4$: $300 > 0$ and $238 \le 240$, so stomp — Ada bounces at $-400$ px/s and the goat is freed.

   </details>

3. <!-- q: open id="16f45f4a" -->
   Why do the goat's wall and floor sensors live on separate `RayCast2D` nodes instead of reusing the goat's collision shape?

   <details><summary>Answer</summary>

   Model answer: the body shape answers "what am I touching right now" for movement; the sensors answer "what is about to happen one step ahead" — a wall at feet height and a drop below the next step. A single body shape cannot see empty space ahead of the goat, and the drop check in particular is about where there is *nothing*.

   </details>

## Before moving on
<!-- bite: f6722633-7fb2-41d5-b68a-a52cc01cbe92 -->

You're done when the goat patrols, chases, stops at its gap, dies to a stomp with a bounce, hurts you at ground level, pits respawn you, and the Output has counted six puff-puff across a full run.

**Next:** [[game-development/engines/godot/10-sound-and-volume|Sound and Volume]]. The game has moves and consequences; next it gets a jump blip, a puff ding, and buses to mix them on.

## About this lesson
<!-- bite: cee6fc1a-ddfd-44ee-b4a7-9610993219b0 -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions. The goat speeds, notice distances and stomp rule are the shared ones asserted by `scripts/diagrams/gamedev.py`.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
