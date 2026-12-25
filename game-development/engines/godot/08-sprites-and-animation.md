---
id: addb035e-6e3c-4e42-ab24-8f1470317e08
---

# Sprites and Animation

**A handful of small pictures is enough to make Ada run, jump and fall.**

## Before you start
<!-- bite: 9567978b-5d0e-491c-93da-b92f6c5f1a69 -->

You have [[game-development/engines/godot/07-the-camera|lesson 07]]'s project: Ada runs, jumps and the camera follows, drawn as a `ColorRect` named `Body` in `player.tscn`. [[game-development/12-sprites-and-animation|Core lesson 12]] explained sprite sheets; the Canvas build's [[game-development/libraries/canvas-threejs/12-sprites-and-animation/index|lesson 12]] uses the same sheet, the same frame layout, and the same animation speeds.

After this lesson you will be able to:

- cut 32 × 32 frames out of a sprite sheet with `AtlasTexture` regions;
- build a `SpriteFrames` resource in code with named animations and speeds;
- pick idle/run/jump/fall from velocity and floor state, and flip the sprite to face movement.

## What a sprite sheet is
<!-- bite: c1e182b1-e1f4-4575-a622-b0cbfc398ec7 -->

![Ada's sprite sheet: 6 columns by 4 rows of 32 by 32 frames; rows are idle, run, jump and fall](../../images/gd-sprite-sheet.svg)

`ada-sheet.svg` is one image holding every pose: 6 columns × 4 rows of 32 × 32 frames, 192 × 128 px in all. Row 0 is idle (2 frames), row 1 is run (6 frames), row 2 is jump (1 frame), row 3 is fall (1 frame). An animation is just "this row, these frames, at this speed" — the same data the Canvas build keeps in its `ANIMS` table.

Godot can build that in the editor's SpriteFrames panel, clicking through ten frames. Here we build it in code instead: `AtlasTexture` regions name the squares, a helper loops over a row, and the sheet layout ends up readable in one place. In a shipped game you would normally save the resource from the editor; the code version is easier to check and to change.

Ada stops being a blue box here. An `AnimatedSprite2D` plays the frames, and what her body is doing on each tick chooses between idle, run, jump and fall.

## Terms used in this lesson
<!-- bite: 22140144-c414-4d62-b6c9-f431764ccc2b -->

1. **Sprite**: A sprite is a picture drawn in the world. `AnimatedSprite2D` is Godot's sprite node that plays a sequence of pictures as animation.
2. **Atlas texture**: An AtlasTexture is a sub-rectangle of a larger texture. Region $(96, 32)$ with size $32 \times 32$ means "the square starting 96 px across and 32 px down" — one frame of the sheet.
3. **SpriteFrames**: SpriteFrames is the resource holding the animations: names (`"run"`), their frame lists, speeds in frames per second, and whether they loop. Assign it to the sprite's `sprite_frames` property.
4. **flip_h**: `flip_h` mirrors the sprite horizontally. Ada's sheet faces right, so a negative facing sets `flip_h = true` instead of needing left-facing copies of every frame.

## Step 1: get the sheet
<!-- bite: 1b6b6ac9-1036-4763-8488-1d5534446cdc -->

Download the shared sheet into the project root, beside `player.tscn`:

```bash
curl -o ada-sheet.svg https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/ada-sheet.svg
```

Godot imports SVG textures itself, so no conversion step. The regions below assume the import scale is 1.0 (the sheet's own 192 × 128 size); if your Import dock shows a different scale, reset it and reimport.

**Done when** `ada-sheet.svg` shows in the FileSystem panel.

## Step 2: replace Body with an AnimatedSprite2D
<!-- bite: 81553c5a-0725-480e-bef8-0c886198f017 -->

In `player.tscn`:

1. Delete the `Body` ColorRect.
2. Add an **AnimatedSprite2D** child of `Player`, rename it `Sprite`, and set its **Position** to $(0, -2)$.

The $-2$ aligns her feet: the 32 × 32 frame is centred on the sprite's origin, so its bottom sits 16 px below centre, while her 28 px-tall collision box bottom sits 14 px below centre. The editor warns the sprite has no frames yet — expected; the script assigns them at runtime.

**Done when** `player.tscn` holds `Sprite`, `CollisionShape2D` and the camera, and saves without the frames assigned in the Inspector.

## Step 3: build the frames and choose the animation
<!-- bite: 04087240-ba95-4f97-b9a2-0b5d80ab858e -->

Replace `player.gd` with the whole file ([[game-development/engines/godot/04-input-and-running|lesson 04]]–[[game-development/engines/godot/05-jumping-that-feels-good|lesson 05]]'s movement, plus the sprite):

```gdscript
extends CharacterBody2D

const RUN_SPEED := 220.0
const RUN_ACCEL := 2000.0
const STOP_DECEL := 2400.0
const GRAVITY := 1800.0
const JUMP_SPEED := 620.0
const MAX_FALL := 900.0
const COYOTE_TIME := 0.1
const BUFFER_TIME := 0.1
const JUMP_CUT := 0.5
const FRAME := 32

var coyote_timer := 0.0
var buffer_timer := 0.0
var facing := 1.0

@onready var sprite: AnimatedSprite2D = $Sprite

func _ready() -> void:
	sprite.sprite_frames = _make_frames()
	sprite.play("idle")

func _make_frames() -> SpriteFrames:
	var sheet := load("res://ada-sheet.svg") as Texture2D
	var frames := SpriteFrames.new()
	_add_anim(frames, "idle", 0, 2, 2.0, sheet)
	_add_anim(frames, "run", 1, 6, 12.0, sheet)
	_add_anim(frames, "jump", 2, 1, 12.0, sheet)
	_add_anim(frames, "fall", 3, 1, 12.0, sheet)
	return frames

func _add_anim(frames: SpriteFrames, anim: String, row: int, count: int, fps: float, sheet: Texture2D) -> void:
	frames.add_animation(anim)
	frames.set_animation_loop(anim, count > 1)
	frames.set_animation_speed(anim, fps)
	for i in count:
		var tex := AtlasTexture.new()
		tex.atlas = sheet
		tex.region = Rect2(i * FRAME, row * FRAME, FRAME, FRAME)
		frames.add_frame(anim, tex)

func _physics_process(delta: float) -> void:
	var direction := Input.get_axis("move_left", "move_right")
	if direction != 0.0:
		velocity.x = move_toward(velocity.x, direction * RUN_SPEED, RUN_ACCEL * delta)
	else:
		velocity.x = move_toward(velocity.x, 0.0, STOP_DECEL * delta)

	if is_on_floor():
		coyote_timer = COYOTE_TIME
	else:
		coyote_timer -= delta

	if Input.is_action_just_pressed("jump"):
		buffer_timer = BUFFER_TIME
	else:
		buffer_timer -= delta

	if buffer_timer > 0.0 and coyote_timer > 0.0:
		velocity.y = -JUMP_SPEED
		coyote_timer = 0.0
		buffer_timer = 0.0

	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= JUMP_CUT

	velocity.y = minf(velocity.y + GRAVITY * delta, MAX_FALL)
	move_and_slide()

	if direction != 0.0:
		facing = direction
	sprite.flip_h = facing < 0.0
	if not is_on_floor():
		_play("jump" if velocity.y < 0.0 else "fall")
	elif absf(velocity.x) > 10.0:
		_play("run")
	else:
		_play("idle")

func _play(anim: String) -> void:
	if sprite.animation != anim:
		sprite.play(anim)
```

Three things to notice. `_make_frames()` turns the sheet layout into data: row, frame count, fps — idle 2 frames at 2 fps, run 6 at 12 fps, jump and fall one frame each, exactly the Canvas build's table. The choice at the bottom reads the body's state: airborne and rising is jump, airborne and falling is fall, grounded and moving is run, grounded and still is idle. And `_play()` guards the switch: calling `play()` every tick would restart the animation 60 times a second, so it only plays when the animation actually changes. `facing` remembers the last direction pressed, so she keeps facing the way she last ran.

Save and press **F5**. Run, jump, stop, run back left.

**Done when** Ada idles breathing, runs with legs moving, rises with the jump pose and falls with the fall pose, and flips when she runs left.

## Worked example: which frame at time t
<!-- bite: a16e84bf-e434-4d39-9c8d-ace43eeedc61 -->

The frame index is the elapsed time in the animation times its speed, wrapped by the frame count.

**Formula:** frame $= \lfloor t \times \text{fps} \rfloor \bmod \text{count}$

**What we know:** run animation, 6 frames at 12 fps; $t = 0.30$ s into the run.

**What we want:** frame $= ?$

**Put in the values:**

$$\lfloor 0.30 \times 12 \rfloor \bmod 6 = 3$$

Frame 3 of the run row: source square at $(3 \times 32, 1 \times 32) = (96, 32)$ on the sheet. One full run cycle takes $\frac{6}{12} = 0.5$ s, and at 220 px/s Ada covers $220 \times 0.5 = 110$ px per cycle — a bit over three tiles per stride loop, which is why the run cycle and the run speed have to be tuned together.

## Your project so far
<!-- bite: 77550a9d-8983-4bbb-9326-583025e32b44 -->

```text
rooftop-runner/
├── ada-sheet.svg       192 × 128, 6 × 4 frames of 32 × 32
├── level1.txt
├── main.tscn           Main (main.gd) → Sky, TileMapLayer, Player
├── main.gd             builds the level
└── player.tscn         Player (player.gd)
                        ├── Sprite (AnimatedSprite2D, frames built in code)
                        ├── CollisionShape2D (20 × 28)
                        └── Camera2D (limits, smoothing)
```

## Common pitfalls
<!-- bite: ba0e4e52-7ca4-4694-88f1-c711cb813f1a -->

1. **The animation restarts every tick and looks frozen on frame 0.** `sprite.play(anim)` is called unconditionally in `_physics_process`. The `_play()` guard — only play when the animation changes — is the fix.
2. **Ada is invisible or a giant smear.** The sheet did not import at scale 1.0, so the $(96, 32)$ regions point at the wrong place or outside the texture. Reimport `ada-sheet.svg` at scale 1.0 if the Import panel was changed.
3. **She runs backwards but still faces right.** `flip_h` is never set, or `facing` is overwritten by the no-input case. Update `facing` only while a direction is pressed, then apply it every tick.

## Check your understanding
<!-- bite: 1984bb51-c4d9-4aa1-a885-4540ea191ebf -->

Try each one before you open the answer.

1. <!-- q: mcq id="3f36f67e" -->
   The run animation has 6 frames at 12 fps. At $t = 0.45$ s into the run, which frame is showing?

   - [x] Frame 5
   - [ ] Frame 3
   - [ ] Frame 0
   - [ ] Frame 11

   <details><summary>Answer</summary>

   $\lfloor 0.45 \times 12 \rfloor \bmod 6 = \lfloor 5.4 \rfloor = 5$. A full cycle is 0.5 s, so 0.45 s is near the end of the first loop.

   </details>

2. <!-- q: mcq id="d50b6857" -->
   Ada is on the floor and `velocity.x` is 0. Which animation does the selection code play?

   - [x] `"idle"`
   - [ ] `"run"`
   - [ ] `"fall"`
   - [ ] `"jump"`

   <details><summary>Answer</summary>

   Grounded with $|velocity.x| \le 10$ falls through to `"idle"`. `"run"` needs speed, and jump/fall need to be airborne.

   </details>

3. <!-- q: open id="080a6f11" -->
   Why does `_play()` compare `sprite.animation != anim` before calling `play()`?

   <details><summary>Answer</summary>

   Model answer: `play()` restarts the animation from frame 0. `_physics_process` runs 60 times a second, so calling it unconditionally would pin Ada on the first frame of every animation forever. The guard only restarts when the chosen animation actually changes.

   </details>

## Before moving on
<!-- bite: dc05dcc3-a811-465b-ab17-1599232118e7 -->

You're done when all four animations play in the right states, she flips on direction change, and you can compute the frame at any $t$ from the formula above.

**Next:** [[game-development/engines/godot/09-goats|Goats]]. Ada looks alive; next something in the world starts moving too — a goat with patrol and chase states, puff-puff to collect, and stomp-or-hurt collisions.

## About this lesson
<!-- bite: 15915ee7-b332-4b4f-8c9c-724a0668e6f0 -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions. The `SpriteFrames` and `AtlasTexture` calls were checked against the Godot stable docs on 2026-12-12; the sheet layout and speeds are the shared ones asserted by `scripts/diagrams/gamedev.py`.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
