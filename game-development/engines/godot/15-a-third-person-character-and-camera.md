---
id: 95f550a5-564c-47a2-be8f-4eaa32e7f809
---

# A Third-Person Character and Camera

**A third-person camera has to move out of the way of walls.**

## Before you start
<!-- bite: 3928169a-70e5-4b5d-94bf-accf3cb6031b -->

You have [[game-development/engines/godot/14-the-market-from-a-map|lesson 14]]'s market standing empty, with `spawn_position` parsed from `market.txt`. The Rooftop Runner actions `move_left` and `move_right` already exist; this lesson adds the other pair.

After this lesson you will be able to:

- build a `CharacterBody3D` player: capsule body, collision shape, pivots for facing and camera;
- move camera-relative: input rotated by the camera yaw, body turning to the heading;
- rig a `SpringArm3D` so the camera follows behind and shortens when a wall intervenes.

## What camera-relative movement is
<!-- bite: c06433b9-70b5-4589-bcc6-805649d1d12e -->

When you press W, which way should Ada go?

![A third-person follow camera: the camera sits behind and above the player, eased toward its target position](../../images/gd3-follow-camera.svg)

In 3D, "run forward" cannot mean a fixed world direction, because the camera itself turns. [[game-development/22-3d-cameras-and-character-controllers|[[game-development/22-3d-cameras-and-character-controllers|Core lesson 22]]]]'s answer: read input in the **camera's frame**. The rig here is a `Yaw` node that smoothly turns to face Ada's heading; movement input is rotated by that yaw, so **W always runs away from the camera**, whatever direction that currently is. Ada's visible body turns faster than the camera rig, so she snaps to her heading while the camera swings behind her more lazily — the same lag Canvas [[game-development/libraries/canvas-threejs/24-a-third-person-camera/index|lesson 24]] tuned with damping.

The camera hangs on a `SpringArm3D`, which pulls it in when a stall blocks its view of Ada.

## Terms used in this lesson
<!-- bite: 56330aba-a5dc-4f8b-b825-d75b19c7e089 -->

1. **CharacterBody3D**: A CharacterBody3D is [[game-development/engines/godot/04-input-and-running|lesson 04]]'s CharacterBody2D in 3D: a body your code moves, colliding with the world, with `move_and_slide()` and `is_on_floor()`.
2. **SpringArm3D**: A SpringArm3D is a rig that casts along its length and moves its children to the hit point. A camera child of a spring arm is pulled closer automatically when a wall is behind the player.
3. **Yaw**: Yaw is rotation around the vertical ($y$) axis — turning left/right without pitching. The rig's yaw is the heading the camera-relative maths uses.
4. **Camera-relative**: Camera-relative movement rotates the input direction by the camera's yaw, so controls stay screen-based (W = away from camera) even as the camera turns.

## Step 1: forward and back actions
<!-- bite: f1c42037-4ae1-45e5-93ae-c27095092f30 -->

In the Input Map add `move_forward` (**W**, **Up**) and `move_back` (**S**, **Down**), beside the existing `move_left`/`move_right`.

**Done when** all four actions exist.

## Step 2: build player3d.tscn
<!-- bite: 609326f0-f7a2-423d-b0a7-42b1582c5c79 -->

New scene, **CharacterBody3D** root named `MarketPlayer`, saved as `player3d.tscn`. Children:

- `BodyPivot` (**Node3D**), holding:
  - `Body` (**MeshInstance3D**): Mesh → **CapsuleMesh** (Radius 0.35, Height 1.4), position $(0, 0.95, 0)$, material override blue (reuse [[game-development/engines/godot/13-into-3d|lesson 13]]'s material steps);
  - `Face` (**MeshInstance3D**): **BoxMesh** $(0.3, 0.25, 0.18)$, position $(0, 1.35, 0.42)$, material skin-tone — a nose block on the $+Z$ side, so her facing is visible (a capsule alone shows no heading).
- `CollisionShape3D`: Shape → **CapsuleShape3D** (Radius 0.4, Height 1.7), position $(0, 0.85, 0)$.
- `Yaw` (**Node3D**), holding:
  - `SpringArm` (**SpringArm3D**): position $(0, 1.9, 0)$, **Rotation** $(-20°, 0, 0)$, **Spring Length** 6.5, **Margin** 0.4;
  - `Camera3D` as a child of `SpringArm`, position $(0, 0, 0)$ (the arm places it), **Current** ticked.

The spring arm casts from $(0, 1.9, 0)$ backwards and down at 20°; its camera child ends up 6.5 m behind Ada unless a stall intervenes, when the arm shortens. That shortening is the entire collision behaviour — no camera code.

![Moving relative to the camera: the input direction rotated by the camera's yaw becomes the world movement direction](../../images/gd3-camera-relative.svg)

**Done when** `player3d.tscn` saves with `BodyPivot`, `CollisionShape3D` and `Yaw/SpringArm/Camera3D`, and F6 on the player scene alone shows the capsule with the camera behind it.

## Step 3: the controller script
<!-- bite: 84d53b85-7281-4ad6-bddb-2a1a726ad8cf -->

Attach `market_player.gd` to the `MarketPlayer` root:

```gdscript
extends CharacterBody3D

const SPEED := 4.0
const GRAVITY := 28.0
const MAX_FALL := 20.0
const TURN_SPEED := 10.0

@onready var body_pivot: Node3D = $BodyPivot
@onready var yaw_node: Node3D = $Yaw

func _ready() -> void:
	add_to_group("player")

func _physics_process(delta: float) -> void:
	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var local_move := Vector3(input_dir.x, 0.0, input_dir.y)
	var move_dir := yaw_node.global_transform.basis * local_move
	move_dir.y = 0.0
	if move_dir.length() > 0.01:
		move_dir = move_dir.normalized()
		var target_yaw := atan2(move_dir.x, move_dir.z)
		yaw_node.rotation.y = lerp_angle(yaw_node.rotation.y, target_yaw, minf(1.0, TURN_SPEED * delta))
		body_pivot.rotation.y = lerp_angle(body_pivot.rotation.y, target_yaw, minf(1.0, TURN_SPEED * 2.0 * delta))
	velocity.x = move_dir.x * SPEED
	velocity.z = move_dir.z * SPEED
	if is_on_floor():
		velocity.y = -0.5
	else:
		velocity.y = maxf(velocity.y - GRAVITY * delta, -MAX_FALL)
	move_and_slide()
```

Read it against [[game-development/22-3d-cameras-and-character-controllers|core lesson 22]]. `Input.get_vector` returns $(x, y)$ with $y$ **negative** when `move_forward` is pressed (the third argument is the "negative y" action) — so `Vector3(input_dir.x, 0, input_dir.y)` is already a local forward of $-Z$. Multiplying by the yaw node's basis rotates that into world space: camera-relative movement in one line. The body pivot turns at double rate toward `atan2(move_dir.x, move_dir.z)` — the yaw that points $+Z$ (her nose) along `move_dir` — while the camera rig follows at half rate, giving the trailing feel. Gravity 28 m/s² is a tuned snappier-than-Earth pull at this scale, capped at 20 m/s fall; grounded velocity $-0.5$ keeps her glued to the floor over small steps.

**Done when** `market_player.gd` attaches and compiles with no errors.

## Step 4: put Ada in the market
<!-- bite: 07c78d57-94be-4c0b-a253-5ae666cb2fa3 -->

In `market.gd`: add `const PLAYER_SCENE: PackedScene = preload("res://player3d.tscn")`, and at the end of `_ready()` (after `_place_market()`, before the overview camera lines) instance the player at the parsed spawn; then delete the overview `Camera3D` node from `market.tscn` in the editor (the rig camera replaces it — two current cameras would fight):

```gdscript
	var player := PLAYER_SCENE.instantiate() as CharacterBody3D
	player.position = spawn_position
	add_child(player)
```

Remove the two overview `_camera` lines (`$Camera3D.position...` / `look_at`) since that node is gone. Save and press **F6** on `market.tscn`.

**Done when** Ada stands at the market's top-left, WASD/arrows run her aisle to aisle with the camera swinging behind, stalls block her, and backing her against a stall pulls the camera in instead of clipping.

## Worked example: input through the yaw
<!-- bite: 5d073a38-93f3-4e45-8437-7eb89c31e2aa -->

World movement is the yaw basis applied to local input. Two cases:

**Formula:** $\text{world} = R_y(\text{yaw}) \cdot \text{local}$

**Case 1 — yaw 0, press W.** Local input is $(0, 0, -1)$ (forward). Rotation by 0 changes nothing: world $= (0, 0, -1)$ — straight north, away from the camera sitting south of her.

**Case 2 — yaw turned $90°$ ($\frac{\pi}{2}$) after running east, still holding W.** $R_y(\frac{\pi}{2})$ maps $(0, 0, -1)$ to $(-1, 0, 0)$... in Godot's right-handed $y$-up space, a $+90°$ yaw turns the rig's forward axis from $-Z$ to $-X$ — so W now runs west in world terms, which *on screen* is still "away from the camera". That is the definition of camera-relative: the keys never change meaning on screen, however the rig has turned.

## Your project so far
<!-- bite: 7ffb4375-a121-4e38-ae3e-f512e1e1e4dd -->

```text
rooftop-runner/
├── market.tscn            Market (market.gd) → sun, sky, ground, 63 stalls,
│                          NavigationRegion3D (next lessons), Player instance
├── market.gd              + PLAYER_SCENE, player instanced at spawn
└── player3d.tscn          MarketPlayer (market_player.gd)
                           ├── BodyPivot → Body capsule, Face nose
                           ├── CollisionShape3D (capsule)
                           └── Yaw → SpringArm → Camera3D (current)
```

## Common pitfalls
<!-- bite: cf4e2c69-8e7e-4595-824a-3f28521f8c3b -->

1. **W runs toward the camera.** `get_vector` arguments are in the wrong order: it is (negative x, positive x, negative y, positive y) = (`move_left`, `move_right`, `move_forward`, `move_back`), and forward is the *negative* y action, giving local $-Z$. Swap the last two and W/S invert.
2. **The camera clips inside stalls.** The SpringArm's `spring_length` is set but its cast is not hitting stalls — stalls are `StaticBody3D` on physics layer 1 and the arm's `collision_mask` defaults to layer 1, so check the mask was not changed; `Margin` 0.4 keeps the camera that much off the wall.
3. **Ada rotates but the camera never swings.** Only `BodyPivot` is being turned. The rig turning is `yaw_node.rotation.y` in the same block — both lines, at their different rates.

## Check your understanding
<!-- bite: d700e925-5c3b-42e8-bda4-9adaf165b08b -->

Try each one before you open the answer.

1. <!-- q: mcq id="80bd31dd" -->
   The rig yaw is 0 and the player presses **Left** only. Which way does Ada move in world space?

   - [x] $-X$ — west, to her screen-left
   - [ ] $+X$ — east
   - [ ] $-Z$ — north, away from the camera
   - [ ] She cannot move until the camera turns

   <details><summary>Answer</summary>

   Local input is $(-1, 0, 0)$; yaw 0 leaves it unchanged: $(-1, 0, 0)$, screen-left, which is world west at this heading.

   </details>

2. <!-- q: mcq id="7db414dc" -->
   Ada backs against a stall wall. What does the SpringArm do to the camera?

   - [x] Shortens, pulling the camera closer to Ada so it does not clip into the stall
   - [ ] Nothing — the camera passes through geometry
   - [ ] Rotates the camera to face Ada
   - [ ] Pushes Ada away from the wall

   <details><summary>Answer</summary>

   The arm casts along its length; a hit at 2 m puts the camera 2 m out (less margin), not 6.5 m. That shortening is the built-in wall handling.

   </details>

3. <!-- q: open id="aec6c317" -->
   Why does the body pivot turn at `TURN_SPEED * 2` while the camera yaw turns at `TURN_SPEED`?

   <details><summary>Answer</summary>

   Model answer: Ada should face her movement direction promptly, or she appears to slide sideways; the camera should swing behind her more lazily, or every direction change whips the view around. Splitting the rates gives responsive feet and a calm camera — the same lag the Canvas build tuned as damping.

   </details>

## Before moving on
<!-- bite: f3ab6b2e-e414-4318-b612-fe1b03b4da28 -->

You're done when you can run the whole market camera-relative, turn corners without the controls inverting, and back into a stall without the camera clipping.

**Next:** [[game-development/engines/godot/16-crates-and-physics|Crates and Physics]]. Ada walks; next things fall — rigid-body crates that tumble, bounce and can be shoved.

## About this lesson
<!-- bite: a6237114-7a10-47fa-a7ba-b42c044e6d3d -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions. Speed 4 m/s is the shared walking speed from the Canvas controller lab.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
