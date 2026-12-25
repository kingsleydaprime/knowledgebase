---
id: 69158819-d51c-492b-8afb-89f482ba2ae4
---

# Jumping That Feels Good

**A jump is three decisions: gravity, an upward push, and a little forgiveness.**

## Before you start
<!-- bite: dcc18bba-92b1-4bd7-98b1-183cf4331c35 -->

You have [[game-development/engines/godot/04-input-and-running|lesson 04]]'s project: Ada runs and stops with `velocity` and `move_and_slide()`, floating at one height because nothing pulls her down yet. [[game-development/10-game-feel|Core lesson 10]] explained coyote time, jump buffering and the jump cut; this lesson writes them in GDScript.

After this lesson you will be able to:

- add gravity and a jump to a `CharacterBody2D` using `is_on_floor()`;
- explain, in ticks, how coyote time and jump buffering forgive early and late presses;
- make a tap jump lower than a held jump with the jump cut.

## What a jump is made of
<!-- bite: 175c9381-5724-4daf-5e68-a2dc19c5e9c3 -->

Godot does not have a "jump" feature. It has a body, a velocity, and the question "is anything under you?" `is_on_floor()` answers that from the last `move_and_slide()`: true when the body is standing on a floor. So a jump is just: **if standing on the floor (or nearly) and the player asked recently, set the vertical velocity upward; then let gravity eat that velocity every tick.**

Everything after that is timing forgiveness, because real players press jump a few hundredths of a second early or late and blame the game. The next sections build the plain jump first, then bolt on the three kindnesses from [[game-development/10-game-feel|core lesson 10]].

Those kindnesses are about ten lines of your own code, and they are the difference between a jump that feels fair and one that feels broken.

## Terms used in this lesson
<!-- bite: 90c45ce6-411a-4a61-9c17-7ff7b3e27e23 -->

1. **Gravity**: Gravity is the downward acceleration added to `velocity.y` every tick. These lessons use 1800 px/s² — the same value as every other build — not Godot's default 980, because a jump tuned for one number must use that number everywhere.
2. **is_on_floor()**: `is_on_floor()` is a `CharacterBody2D` function that returns true when the last `move_and_slide()` left the body standing on a floor. It is checked at the start of a tick, so it describes last tick's movement.
3. **Coyote time**: Coyote time is a short grace period after leaving the floor during which a jump press still works — here 0.1 s, about 6 ticks. It forgives pressing slightly *late*.
4. **Jump buffering**: Jump buffering remembers a jump press made slightly *before* landing, and fires it the moment the body lands — here also 0.1 s. It forgives pressing slightly *early*.

## Step 1: the jump action
<!-- bite: bd02c64a-7fb5-414f-ae68-a2dc19c5e9c3 -->

In **Project Settings → Input Map**, add a `jump` action with the **Space** key (and **W** as a second event, the way [[game-development/engines/godot/04-input-and-running|lesson 04]] added arrows beside A/D).

**Done when** `jump` exists in the Input Map with Space assigned.

## Step 2: a floor to jump from
<!-- bite: 3d931342-83a4-4d80-b810-53ac1fd709b9 -->

A jump needs a floor, and the level is next lesson. So add a temporary one:

1. In `main.tscn`, add a **StaticBody2D** child of `Main`, rename it `TestFloor`.
2. Add a `CollisionShape2D` child with a `RectangleShape2D` of Size $(640, 16)$, and set the shape node's **Position** to $(320, 264)$.

The shape's top edge is at $264 - 8 = 256$ — exactly where Ada's feet already are — and it spans the whole width with no drawing, so she stands on an invisible floor. A `StaticBody2D` is an immovable body: it never moves, and other bodies collide with it. The tile level in [[game-development/engines/godot/06-the-level-as-a-tilemap|lesson 06]] will replace it and be deleted.

**Done when** Ada no longer floats when the game starts — she lands on the invisible floor and stays there (you will see her stop at the bottom of the sky).

## Step 3: gravity, jumping, and the three kindnesses
<!-- bite: 156c856a-e3ca-4f5d-9273-e4ad784c893d -->

Replace `player.gd` with:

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

var coyote_timer := 0.0
var buffer_timer := 0.0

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
```

Read it in order. The two timers are the kindnesses: standing on the floor refills `coyote_timer` every tick, and walking off an edge starts it counting down from 0.1 — press jump in that window and she still jumps. Pressing jump sets `buffer_timer` to 0.1 even mid-air; if she lands inside that window, `coyote_timer` refills and the buffered press fires on the landing tick. When a jump fires, **both timers are zeroed**, or the same press would jump again on landing. Releasing jump while still rising (`velocity.y < 0`) halves the upward speed — the jump cut — so a tap hops and a hold soars, using the same [[game-development/06-movement-and-gravity|jump numbers as core lesson 06]].

Save, run the main scene with **F5**, and test all four: held jump, tapped jump, jump pressed just after running off the right edge of the test floor, and jump pressed just before landing.

**Done when** a held jump reaches about 100 px, a tap is clearly lower, and both edge cases still jump.

## Seeing the coyote time
<!-- bite: 317c3107-7ac0-424e-baf9-cfedfe5d69e7 -->

![Coyote time: after Ada runs off the ledge the jump still works for 6 ticks, 0.1 s at 60 ticks a second](../../images/gd-coyote.svg)

## Worked example: how high is the jump
<!-- bite: ff62e9cc-ae89-4743-8210-4c89171132a6 -->

Height from a jump speed comes from trading speed for height against gravity: $\text{height} = \dfrac{v^2}{2g}$.

**Formula:** $h = \dfrac{v^2}{2g}$

**What we know:** jump speed $v = 620$ px/s, gravity $g = 1800$ px/s².

**What we want:** $h = ?$

**Put in the values:**

$$h = \frac{620^2}{2 \times 1800} = \frac{384400}{3600} = 106.8 \text{ px}$$

That is the continuous formula's answer. The game steps in ticks of $\frac{1}{60}$ s, applying gravity before each move, so the stepped jump peaks a little lower, at **101.7 px after 20 ticks** — the number every build of this game reaches, and the one to tune against. A tap that ends after 5 ticks halves the upward speed and peaks at just 57.6 px.

![The jump arc step by step: the formula says 106.8 px, the stepped game reaches 101.7 px after 20 steps, at gravity 1800 px/s squared](../../images/gd-jump-arc.svg)

## Your project so far
<!-- bite: 1f587b06-99f0-42c2-9793-abe185c4ff4e -->

```text
rooftop-runner/
├── project.godot       Input Map: move_left, move_right, jump
├── main.tscn           Main → Sky, TestFloor (temporary), Player (instance)
├── player.tscn         Player → Body, CollisionShape2D
└── player.gd           run, gravity, buffered coyote jump, jump cut
```

## Common pitfalls
<!-- bite: 295674c8-72dc-45f0-9a38-f138210dd93a -->

1. **The jump feels floaty and low.** Godot's own default gravity is 980 px/s². If the `GRAVITY` constant is missing and `get_gravity()` is used instead, the same 620 jump speed rises higher and slower — every number in this course assumes 1800.
2. **Coyote time never expires.** The `else` is missing, so `coyote_timer` is reset to 0.1 every tick even in mid-air, and Ada can jump at any point in a fall. The timer must only refill while `is_on_floor()` is true.
3. **She jumps again the instant she lands.** A buffered press was not cleared when the jump fired, so landing with `buffer_timer` still positive re-triggers the jump. Zeroing both timers in the jump block is what prevents it.

## Check your understanding
<!-- bite: 14ea83e7-2453-4104-b711-caeb64ecc8ae -->

Try each one before you open the answer.

1. <!-- q: mcq id="b7419edd" -->
   Jump speed is 620 px/s and gravity is 1800 px/s². What does the formula $h = \frac{v^2}{2g}$ give?

   - [x] 106.8 px
   - [ ] 101.7 px
   - [ ] 62 px
   - [ ] 344 px

   <details><summary>Answer</summary>

   $h = \frac{620^2}{2 \times 1800} = \frac{384400}{3600} = 106.8$ px. (101.7 px is what the tick-stepped game actually reaches — close, but not the formula's answer.)

   </details>

2. <!-- q: mcq id="c5263028" -->
   Coyote time is 0.1 s and the physics tick runs 60 times a second. For how many ticks after leaving the floor can the player still jump?

   - [x] 6 ticks
   - [ ] 1 tick
   - [ ] 60 ticks
   - [ ] 0.1 ticks

   <details><summary>Answer</summary>

   $0.1 \text{ s} \times 60 \text{ ticks/s} = 6$ ticks. The timer loses $\frac{1}{60}$ s per tick, so it reaches 0 after six ticks.

   </details>

3. <!-- q: open id="07be9b7c" -->
   Coyote time and jump buffering are both 0.1 s timers. What different player mistakes does each one forgive?

   <details><summary>Answer</summary>

   Model answer: coyote time forgives pressing jump slightly *late* — just after running off a ledge, when the player meant to jump from the edge. Jump buffering forgives pressing slightly *early* — just before landing, when the player wants to jump again the moment they touch down. One covers a late press leaving the ground, the other an early press arriving at it.

   </details>

## Before moving on
<!-- bite: 6041e14e-013a-47cb-b907-0f70dfda4b3d -->

You're done when a held jump peaks near 100 px, a tap is visibly lower, and you have felt both the coyote jump off the test floor's edge and the buffered jump on landing.

**Next:** [[game-development/engines/godot/06-the-level-as-a-tilemap|The Level as a TileMap]]. The test floor was invisible and flat; next Ada gets the real level — 40 tiles across, with pits to fall into — built by a `TileMapLayer` from the same `level1.txt` every other build uses.

## About this lesson
<!-- bite: 67a2d629-09e8-4357-8fdd-6004a02c053f -->

- **Not run yet:** written from memory of Godot 4 and not run, so menu names may differ a little between versions. The jump heights are asserted by `scripts/diagrams/gamedev.py`, which runs the same constants.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
