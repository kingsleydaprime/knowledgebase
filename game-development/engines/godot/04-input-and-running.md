---
id: 7775d516-1073-4c76-856b-0bb69ccb25a9
---

# Input and Running

**A character with no shape walks straight through walls.**

## Before you start
<!-- bite: 27f91a19-1b54-4e35-9df7-497fecb48991 -->

You have [[game-development/engines/godot/03-nodes-scenes-and-the-game-loop|lesson 03]]'s project: `Player` walks right at 220 px/s by nudging `position`, with an editor warning about its missing shape.

After this lesson you will be able to:

- give a `CharacterBody2D` a `CollisionShape2D` the size of its drawing;
- define `move_left` and `move_right` actions in the Input Map and read them with `Input.get_axis()`;
- run with acceleration and stopping, using `velocity` and `move_and_slide()`.

## What the engine does for us now
<!-- bite: b80c2a36-ef64-49ca-b35e-eeaf068f7c98 -->

[[game-development/engines/godot/03-nodes-scenes-and-the-game-loop|Lesson 03]] moved Ada with `position += ...`. That teleports her shape a few pixels every tick, and nothing checks what she lands on. It was fine with no walls and no level.

Now she gains the two things every Godot character has: a **shape** (the rectangle the physics server collides with — the same 20 × 28 box idea as [[game-development/08-collision-detection|core lesson 08]]) and **`move_and_slide()`**, which moves the body by its `velocity × delta`, stops it at whatever it hits, and remembers what it hit (`is_on_floor()` next lesson). The sliding along walls part is the engine doing [[game-development/09-collision-response|core lesson 09]] for us.

Keys stop being raw keycodes too. The **Input Map** turns physical keys into named **actions** — `move_left` can mean the A key today and a gamepad stick tomorrow, and the code never changes. That is [[game-development/05-input-and-actions|core lesson 05]]: keys into actions.

What's left for your code is the decisions. Hold right and Ada speeds up to her running speed; let go and she slows to a stop.

## Terms used in this lesson
<!-- bite: 2c04867d-bef4-4d5f-862a-95ace68ab6b6 -->

1. **Collision shape**: A collision shape is the geometry the physics server tests for this body. `CollisionShape2D` holds a shape resource — here a rectangle 20 × 28, exactly Ada's drawn size.
2. **Action**: An action is a named input in the Input Map, like `move_left`. Keys and buttons are assigned to actions in Project Settings, and code asks about actions, never about raw keycodes.
3. **Velocity**: Velocity is `CharacterBody2D`'s built-in `Vector2` property, in pixels per second. You set the velocity you want; `move_and_slide()` works out the movement and the collisions.
4. **move_toward**: `move_toward(from, to, step)` is a built-in helper that moves a number toward a target by at most `step`. It is how acceleration and stopping are written in three lines.

## Step 1: give Ada a collision shape
<!-- bite: 9f8b8613-dfb5-4e34-b3d1-8b0f9b443d50 -->

1. Open `player.tscn` and add a child node, **CollisionShape2D**, to the `Player` root, below `Body`.
2. In the Inspector, set its **Position** to $(0, 0)$ — centred, like `Body`.
3. Click **Shape** → **Create New → RectangleShape2D**, and set the rectangle **Size** to $(20, 28)$.

The shape resource is saved inside `player.tscn`, so there is no extra file to manage. The purple outline in the editor is Ada's collision box, exactly over her blue body, and the missing-shape warning is gone.

**Done when** the editor shows the outlined rectangle over Ada and no shape warning.

## Step 2: define the actions
<!-- bite: c6ff5211-326d-4ce6-a26e-70afacf2cc38 -->

1. **Project → Project Settings → Input Map** tab.
2. Type `move_left` in the box at the top, click **Add New Action**, then the **+** beside it, press **A**, and click **OK**. Add **Left arrow** as a second event the same way.
3. Repeat for `move_right` with **D** and **Right arrow**.

`Input.get_axis("move_left", "move_right")` then returns $-1$ for left, $+1$ for right, and $0$ for neither — or both.

**Done when** both actions are listed with two key events each.

## Step 3: run with velocity and move_and_slide()
<!-- bite: 35d8a8e7-7502-471d-9165-129e24ed5294 -->

Replace `player.gd` with:

```gdscript
extends CharacterBody2D

const RUN_SPEED := 220.0
const RUN_ACCEL := 2000.0
const STOP_DECEL := 2400.0

func _physics_process(delta: float) -> void:
	var direction := Input.get_axis("move_left", "move_right")
	if direction != 0.0:
		velocity.x = move_toward(velocity.x, direction * RUN_SPEED, RUN_ACCEL * delta)
	else:
		velocity.x = move_toward(velocity.x, 0.0, STOP_DECEL * delta)
	move_and_slide()
```

The constants are the same ones the [[game-development/index|core lessons]] and every other build use: top speed 220 px/s, acceleration 2000 px/s², stopping deceleration 2400 px/s². `velocity.x` climbs toward $\pm 220$ while a key is held and falls back to 0 when released — `move_toward` does both with a cap, so she never overshoots. `velocity.y` stays 0 for now, so Ada floats at her height; gravity is next lesson.

Save, press **F5** in the main scene, and run.

**Done when** A/D and the arrow keys run Ada left and right with a short ramp up and a quicker stop, and the Output panel is error-free.

## Worked example: reaching full speed
<!-- bite: ebd2beac-f1a4-483c-8a6f-0307e249c266 -->

Acceleration is speed gained per second, so the time to reach full speed is the speed change divided by the acceleration.

**Formula:** time to full speed $= \dfrac{\text{top speed}}{\text{acceleration}}$

**What we know:** top speed $= 220$ px/s, acceleration $= 2000$ px/s².

**What we want:** time to full speed $= ?$

**Put in the values:**

$$\frac{220}{2000} = 0.11 \text{ s}$$

Each tick adds $2000 \times \frac{1}{60} = 33.3$ px/s of velocity, so Ada is at full speed after about 7 ticks — fast, but not instant, which is what stops her feeling like she teleports. Stopping from 220 at 2400 px/s² takes $\frac{220}{2400} \approx 0.09$ s.

![Velocity climbing from 0 to the 220 px/s cap by 33.3 px/s each tick, flattening at full speed](../../images/gd-run-speed.svg)

## Your project so far
<!-- bite: 80540d6c-6369-490f-b52f-a98d53505e79 -->

```text
rooftop-runner/
├── project.godot       Input Map now holds move_left and move_right
├── main.tscn           Main → Sky, Player (instance at 48, 242)
├── player.tscn         Player (CharacterBody2D)
│                       ├── Body (ColorRect)
│                       └── CollisionShape2D (RectangleShape2D 20 × 28)
└── player.gd           runs and stops with the keys; no gravity yet
```

## Common pitfalls
<!-- bite: fe65a444-b5bb-4c42-941b-742e29c73e79 -->

1. **Ada never moves and the Output shows errors.** Usually an action name is mistyped: `get_axis` needs the exact `move_left`/`move_right` from the Input Map. Error text names the missing action — read it before guessing.
2. **Nothing happens on one key only.** The action was created but its key event never added — clicking **+** starts listening, and the key press is what gets recorded. An action with no events is a name with no keys.
3. **The shape warning is back.** The `CollisionShape2D` was added but its **Shape** left empty. The node draws nothing and collides with nothing until a `RectangleShape2D` is created and sized.

## Check your understanding
<!-- bite: 94b0c981-fc0f-4ab3-a0d8-8e59110ee421 -->

Try each one before you open the answer.

1. <!-- q: mcq id="eba38d5d" -->
   `Input.get_axis("move_left", "move_right")` is called while **both** keys are held. What does it return?

   - [x] $0.0$
   - [ ] $-1.0$
   - [ ] $1.0$
   - [ ] An error, because two actions conflict

   <details><summary>Answer</summary>

   `get_axis` subtracts the two actions' strengths: $1 - 1 = 0$, so Ada stops when both are held — the same as neither.

   </details>

2. <!-- q: mcq id="251b34a9" -->
   `velocity.x` is $0$ and the player holds right. `RUN_ACCEL` is 2000.0 and `delta` is $\frac{1}{60}$ s. What is `velocity.x` after one tick?

   - [x] 33.3
   - [ ] 220
   - [ ] 2000
   - [ ] 3.67

   <details><summary>Answer</summary>

   `move_toward(0, 220, 2000 × 1/60) = move_toward(0, 220, 33.3) = 33.3`. The 3.67 is the *distance* moved that tick at full speed, not the velocity gained.

   </details>

3. <!-- q: open id="bf9607a7" -->
   Why switch from `position += Vector2(SPEED, 0.0) * delta` to setting `velocity` and calling `move_and_slide()`, now that a collision shape exists?

   <details><summary>Answer</summary>

   Model answer: `position +=` teleports the shape each tick and ignores everything in the way — with a shape present it would tunnel through walls and floors. `move_and_slide()` sweeps the shape through the world for that tick, stops it at collisions, slides it along surfaces, and reports what it hit, which is what jumping (next lesson) needs.

   </details>

## Before moving on
<!-- bite: 3dba74ce-5be5-4923-b7ca-c621a7f6c576 -->

You're done when Ada accelerates, stops quickly on release, and you can time full speed at about 0.11 s from the numbers above.

**Next:** [[game-development/engines/godot/05-jumping-that-feels-good|Jumping That Feels Good]]. Running works; now gravity, the jump itself, and the three small kindnesses — coyote time, jump buffering and the jump cut — that [[game-development/10-game-feel|core lesson 10]] explained.

## About this lesson
<!-- bite: a67a82c2-b8a4-459a-9fec-8580f94ced2f -->

- **Not run yet:** written from memory of Godot 4 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
