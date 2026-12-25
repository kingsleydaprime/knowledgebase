---
id: 21c49588-27eb-458d-9d04-8800e436d470
---

# Into 3D

**3D adds one more direction: depth.**

## Before you start
<!-- bite: 616f57f4-9d70-4f1a-9f56-34250d5e2b4d -->

You have [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]]'s shipped Rooftop Runner in Godot. [[game-development/20-space-and-transforms|Core lesson 20]] explained 3D space and transforms, and the Canvas build's Market Maze ([[game-development/libraries/canvas-threejs/20-into-3d|lesson 20]] to [[game-development/libraries/canvas-threejs/31-shipping-market-maze|lesson 31]]) is the reference design: same market map, same speeds, same round rules — built the Godot way here.

After this lesson you will be able to:

- create a `Node3D` scene, a sky `Environment` and a shadow-casting sun;
- place a `MeshInstance3D` with a box mesh and a coloured material;
- aim a `Camera3D` at the origin and rotate an object in `_process`.

## What changes in 3D
<!-- bite: e341cae9-162c-4d8d-8166-a1554d73216e -->

Market Maze begins as a second scene in the same project, with a sky, a sun and one spinning box under a `Node3D` root. Rooftop Runner stays the main scene, and F6 runs the new one on its own.

![The 3D rendering pipeline: from a corner in the world through the camera to a pixel on the screen](../../images/gd3-pipeline.svg)

2D Godot drew nodes where they sat. 3D Godot places every object in a three-dimensional world — position, rotation, scale — and the camera renders whatever its view frustum contains. The **WorldEnvironment** node supplies the sky and ambient light the whole scene shares; a **DirectionalLight3D** is the sun, its parallel rays casting the shadows.

The project renderer stays **Compatibility**, chosen in [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]]: it is the renderer that exports to the web, which [[game-development/engines/godot/19-performance-and-shipping-market-maze|lesson 19]] ships on. Forward+ is prettier on desktop but cannot export to browsers — a real tradeoff, made once, kept all course.

## Terms used in this lesson
<!-- bite: c20a1707-9abb-4c54-aaa5-be3fb8e89dd3 -->

1. **Node3D**: A Node3D is a node with a 3D transform: position Vector3, rotation, scale. Every 3D object hangs under one.
2. **Environment**: The Environment resource holds world-wide look settings: background (here a sky), ambient light, fog. The WorldEnvironment node applies one to the scene's viewports.
3. **DirectionalLight3D**: A DirectionalLight3D is a sun: parallel light from its rotation direction, with optional shadows. Rotating it moves every shadow in the scene at once.
4. **Current camera**: The first Camera3D with **Current** ticked renders the viewport. No current camera means a black screen, however good the scene is.

## Step 1: the scene, sky and sun
<!-- bite: 97381739-2b2b-4981-8e81-46bd38355ec7 -->

1. **Scene → New Scene → 3D Scene**. Rename the root `Market` and save as `market.tscn` in the project root.
2. Add a **WorldEnvironment** child. In the Inspector: **Environment → New Environment**, then **Background: Sky**, then **Sky → New Sky**, **Sky Material → New ProceduralSkyMaterial**. Defaults give a blue gradient sky.
3. Add a **DirectionalLight3D**. Set **Rotation** to $(-48°, -35°, 0)$ in degrees, and tick **Shadow → Enabled**.

**Done when** opening `market.tscn` shows the 3D viewport with a sky gradient and the editor's gizmos lit by a directional light.

## Step 2: ground, box and camera
<!-- bite: 69c13443-dd3c-466f-b193-06e4a6e5c98c -->

1. Add a **MeshInstance3D** named `Ground`: **Mesh → New PlaneMesh**, Size $(24, 20)$ (the market's real size, next lesson), and a material override — **New StandardMaterial3D**, collapsed green-grey albedo hex `8FA382`.
2. Add a **MeshInstance3D** named `SpinBox`: **Mesh → New BoxMesh**, Size $(1.5, 1.5, 1.5)$, position $(0, 0.75, 0)$ — centre half the size above the ground, so it rests on the plane — material override orange hex `E6731A`.
3. Add a **Camera3D**, position $(7, 5, 9)$, and tick **Current**.

**Done when** the 3D viewport shows the orange box on the ground from the placed camera's rough angle (use the camera preview button to check the framing).

## Step 3: aim and spin
<!-- bite: 86f78e1d-8768-41f8-a3f5-2a404b325aa8 -->

Attach `market.gd` to the `Market` root:

```gdscript
extends Node3D

func _ready() -> void:
	$Camera3D.look_at(Vector3(0, 1, 0), Vector3.UP)

func _process(delta: float) -> void:
	$SpinBox.rotate_y(delta * 0.8)
```

`look_at` points the camera's −Z axis (where a camera looks) at the target; it must be called once the camera is inside the tree, which `_ready()` guarantees. `rotate_y` in `_process` is a purely visual spin — no physics body, so the per-frame function is exactly right, unlike Ada's movement in [[game-development/engines/godot/03-nodes-scenes-and-the-game-loop|lesson 03]].

Press **F6** (run the open scene, not the main scene).

**Done when** the market scene runs alone: sky, sun shadows, ground, and the orange box turning slowly in the middle of the frame.

## Your project so far
<!-- bite: 2cbb2ab1-74f0-45de-aede-d9d6e331b7cf -->

```text
rooftop-runner/            (one Godot project, two games)
├── main.tscn              Rooftop Runner (the main scene)
├── player.tscn, goat.tscn, puff.tscn, main.gd, player.gd, sound.gd
└── market.tscn            Market (Node3D) — new
    ├── WorldEnvironment   procedural sky
    ├── DirectionalLight3D sun, shadows on
    ├── Ground             PlaneMesh 24 × 20 (deleted next lesson)
    ├── SpinBox            BoxMesh, spins in _process
    └── Camera3D           current, aimed at the box (replaced in lesson 15)
```

## Common pitfalls
<!-- bite: b6fe7e3a-aaee-41b6-b575-104dd001e82a -->

1. **A grey void instead of sky.** The WorldEnvironment node exists but its Environment resource was never created or assigned. Background must be Sky with a Sky resource inside it — three nested "New" clicks.
2. **Black run window.** No camera is **Current**, or `look_at` ran before the camera entered the tree. Tick Current, and keep `look_at` in `_ready()`.
3. **The box floats or is half-buried.** Its centre is not half its size above the ground. For a 1.5 m box resting on $y = 0$, the centre sits at $y = 0.75$ (position minus half-size = bottom = 0). Centre at 0 buries half the box; at 1.5 it floats 0.75 m in the air.

## Check your understanding
<!-- bite: e27531a4-4187-4be9-87ec-9c2a2e0b4a43 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e44d8902" -->
   The scene runs black even though the box, ground and lights all exist. What is the most likely cause?

   - [x] No Camera3D is marked **Current**
   - [ ] The sun's shadows are enabled
   - [ ] The project renderer is Compatibility
   - [ ] `_process` rotates the box

   <details><summary>Answer</summary>

   Exactly one camera must be current to render. Lights and meshes can all be correct and still invisible behind a black viewport.

   </details>

2. <!-- q: mcq id="a3b27476" -->
   Why does this project stay on the Compatibility renderer for a 3D game?

   - [x] Compatibility is the renderer that exports to the web, and Market Maze ships on itch.io like Rooftop Runner did
   - [ ] Forward+ cannot draw 3D scenes
   - [ ] Compatibility is always faster
   - [ ] The market map needs Compatibility specifically

   <details><summary>Answer</summary>

   Forward+ is the desktop high-end renderer and does not export to browsers. Compatibility covers this game's needs (sky, one shadow light, simple materials) and keeps the web build possible.

   </details>

3. <!-- q: open id="a0aba427" -->
   The spinning box uses `_process`, but Ada's movement uses `_physics_process`. What decides which one a rotation belongs in?

   <details><summary>Answer</summary>

   Model answer: whether a physics body is involved. The box is a visual only — _process at render rate is fine and smooth. Ada is a physics body whose steps must match the physics tick exactly, so her movement belongs in _physics_process, the fixed-step function.

   </details>

## Before moving on
<!-- bite: 39eb0f10-03a0-4b5c-a9a5-2ff91463f74b -->

You're done when F6 runs the market scene alone — sky, shadows, ground, spinning box — and you can say which single tick makes a camera "the" camera.

**Next:** [[game-development/engines/godot/14-the-market-from-a-map|The Market from a Map]]. The empty ground becomes the real market: 63 stalls built from `market.txt`, with a collision body under every one.

## About this lesson
<!-- bite: cb5c1156-14af-4316-aebd-b58d6fd48355 -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
