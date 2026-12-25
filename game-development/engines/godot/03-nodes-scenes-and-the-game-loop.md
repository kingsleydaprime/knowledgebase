---
id: f1269540-b607-4802-99d5-ec8a8c50d5a4
---

# Nodes, Scenes and the Game Loop

**Ada is worth building once and using many times.**

## Before you start
<!-- bite: 1672e1fb-9189-48be-a8c6-099daf0f0544 -->

You have [[game-development/engines/godot/02-your-first-scene|lesson 02]]'s project: `main.tscn` with `Sky` and `Ada`, saved and running with F5.

After this lesson you will be able to:

- create a new scene, save it, and instance it into another scene;
- say what `_process` and `_physics_process` are each for;
- move a body by `speed × delta` and predict how far it goes.

## What changes when Ada is her own scene
<!-- bite: b5751375-d8fb-4552-a9bd-d79aa65e1cb2 -->

In [[game-development/engines/godot/02-your-first-scene|lesson 02]] Ada was one node inside `main.tscn`. That works for exactly one Ada. The moment a game needs three goats, an Ada node buried in the level scene means copying that node three times and fixing bugs three times.

A scene of her own fixes that. `player.tscn` holds the `Player` root and its `Body` child. The main scene does not hold a copy; it holds an **instance** — a live copy placed in the tree, pointing back at `player.tscn`. Change `player.tscn` once and every instance changes. Place the `Player` again and you get a second Ada for free.

![The game loop: read input, update the world, draw, then go round again, about 60 times a second](../../images/gd-game-loop.svg)

Godot runs that loop for you, in two flavours. `_process(delta)` runs once per rendered frame — as fast as the monitor draws, 60, 144 or whatever the screen does. `_physics_process(delta)` runs a fixed 60 times a second (Project Settings → Physics → Common → `physics_ticks_per_second`). Bodies that collide with the world belong in the physics tick, so their movement steps are always the same size. That is the fixed timestep from [[game-development/04-the-fixed-timestep|core lesson 04]], built into the engine.

Ada's root is a `CharacterBody2D`, so she moves in `_physics_process`. The goat, the puff-puff and the flag will each be their own scene too, so take this one slowly.

## Terms used in this lesson
<!-- bite: 47038dba-93bb-49c1-8775-86c44ef836f5 -->

1. **Instance**: An instance is a scene placed inside another scene. It is a copy in the tree that still points at its saved file, so edits to the file appear in every instance.
2. **CharacterBody2D**: A CharacterBody2D is a physics body for characters the code moves itself, like Ada. It collides with the world but nothing pushes it around by itself.
3. **Delta**: Delta is the time in seconds since the last call. Multiplying speed by delta turns "pixels per second" into "pixels this tick", so movement is the same speed on every screen.
4. **Root**: The root is the top node of a scene, the one everything else hangs under. The root's type decides what the whole scene is: a `CharacterBody2D` root makes the scene a character.

## Step 1: make player.tscn
<!-- bite: e1c6dc59-6271-47a9-858d-67ce708cd1c6 -->

1. **Scene → New Scene**, choose **Other Node**, search **CharacterBody2D**, and click **Create**.
2. Rename the root `Player`.
3. Add a child `ColorRect`, rename it `Body`, and set **Position** $(-10, -14)$, **Size** $(20, 28)$, **Color** hex `2B6CB0`.

The `Body` rectangle is offset half its size in each direction, so it is centred on the `Player` origin: the root's position is Ada's centre, not her top-left corner. Remember that — every position from here on is her centre.

4. Save with Ctrl+S as `player.tscn` in the project root.

**Done when** `player.tscn` holds a `CharacterBody2D` root with one blue rectangle child, centred on the origin (the editor's crosshair).

## Step 2: move Ada in the physics tick
<!-- bite: 08831d73-55d6-4d9b-9980-258bdf9c1234 -->

Attach a script to the `Player` root (**Attach Script**, path `player.gd`) and replace the file with:

```gdscript
extends CharacterBody2D

const SPEED := 220.0

func _physics_process(delta: float) -> void:
	position += Vector2(SPEED, 0.0) * delta
```

`position += Vector2(SPEED, 0.0) * delta` moves the centre rightwards by `SPEED × delta` pixels this tick: 220 pixels per second, whatever the tick rate. The editor warns that the body has no collision shape yet. That is expected until [[game-development/engines/godot/04-input-and-running|lesson 04]]; `position +=` does not collide, it just moves.

## Worked example: how far per tick
<!-- bite: 38cbbfb3-5f79-41b6-8e42-60a653b83396 -->

The distance moved in one tick is the speed times the tick's length.

**Formula:** distance per tick $= \text{speed} \times \Delta t$

**What we know:** speed $= 220$ px/s. The physics tick runs 60 times a second, so $\Delta t = \frac{1}{60}$ s.

**What we want:** distance per tick $= ?$

**Put in the values:**

$$220 \times \frac{1}{60} = 3.67 \text{ px per tick}$$

In one second, 60 ticks × 3.67 px = **220 px** — the speed we asked for, on any monitor. Crossing the 640 px viewport takes $640 \div 220 = 2.91$ s.

## Step 3: instance Player in Main
<!-- bite: d06c0a0a-c7ce-46e1-9197-1e30ead10a03 -->

1. Open `main.tscn`, select the `Ada` ColorRect and delete it (right-click → **Delete Node**). In the FileSystem panel, delete `ada.gd` the same way — its job is done.
2. Drag `player.tscn` from the FileSystem panel onto the `Main` root in the Scene panel. An instance appears.
3. Select the instance in the Scene panel (click once — clicking its `Body` child tries to edit `player.tscn` itself) and set **Position** to $(48, 242)$ in the Inspector.

$(48, 242)$ is Ada's centre: her old top-left was $(38, 228)$, and half of $20 \times 28$ is $(10, 14)$. Save `main.tscn`, then press **F5**.

**Done when** Ada walks steadily right and leaves the right edge of the screen after about 3 seconds; F6 (run the open scene) walks her across `player.tscn` on its own.

## Your project so far
<!-- bite: dc4a33b9-8469-4e26-bc49-3baa021aada3 -->

```text
rooftop-runner/
├── project.godot
├── main.tscn       Main (Node2D)
│                   ├── Sky (ColorRect)
│                   └── Player (instance of player.tscn, at 48, 242)
├── player.tscn     Player (CharacterBody2D) + player.gd
│                   └── Body (ColorRect, centred on the origin)
└── player.gd       walks right at 220 px/s in _physics_process
```

## Common pitfalls
<!-- bite: 475f8b37-aa71-41d3-ae35-b543e7357f82 -->

1. **Moving the body in `_process`.** The script works and the speed is right, but a physics body must move in the physics tick: `_process` runs at the monitor's rate, so the body would be shoved between physics steps and collide badly once shapes exist.
2. **Ada half off-screen at the top left.** The instance kept `Player`'s own position $(0, 0)$, which is her centre — half of her sticks out of the corner. Instances get their position from the scene that holds them; set it there.
3. **Two Adas.** The old `Ada` ColorRect was not deleted, so the box stands still while the new Ada walks away from it.

## Check your understanding
<!-- bite: f77a4cf3-1fa5-4951-b27c-df23313a6667 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6b7082e3" -->
   `SPEED` is 220.0 and `_physics_process` runs 60 times a second. How far does Ada move in one tick?

   - [x] 3.67 px
   - [ ] 220 px
   - [ ] 0.27 px
   - [ ] 60 px

   <details><summary>Answer</summary>

   Distance per tick $= \text{speed} \times \Delta t = 220 \times \frac{1}{60} = 3.67$ px. After 60 ticks she has moved 220 px, one second's worth.

   </details>

2. <!-- q: mcq id="0a2cc296" -->
   Code that moves a `CharacterBody2D` belongs in which function?

   - [x] `_physics_process(delta)`
   - [ ] `_ready()`
   - [ ] `_process(delta)`
   - [ ] `_exit_tree()`

   <details><summary>Answer</summary>

   `_physics_process(delta)` runs at a fixed 60 ticks a second, the same steps the physics server uses. `_process` runs per rendered frame, and `_ready()` runs once.

   </details>

3. <!-- q: open id="3106101e" -->
   Why make Ada a scene of her own (`player.tscn`) instead of keeping her `ColorRect` inside `main.tscn`?

   <details><summary>Answer</summary>

   Model answer: the main scene then holds an instance pointing at `player.tscn`, so Ada's nodes and script live in one place — fix her once and every instance is fixed, and a second Ada is one drag, not a copy-paste of a node subtree. It also keeps the level scene small: Main holds the sky and a Player, not Ada's insides.

   </details>

## Before moving on
<!-- bite: 8b725b11-ab45-4337-95da-faa2f27ded43 -->

You're done when F5 walks Ada off the right edge in about 3 seconds, and you can say which of `_process` and `_physics_process` you would use for a camera-shake effect and why.

**Next:** [[game-development/engines/godot/04-input-and-running|Input and Running]]. Ada walks by herself; next she needs a collision shape, keys that steer her, and `move_and_slide()` instead of nudging `position`.

## About this lesson
<!-- bite: 9d7fc7a2-3187-4d63-b7e1-c105f433eea8 -->

- **Not run yet:** written from memory of Godot 4 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
