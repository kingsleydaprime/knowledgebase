---
id: ecfec4cb-acfa-4561-9469-35ef21cb6a6c
---

# Performance and Shipping Market Maze

**A game can look exactly the same and still run much faster.**

## Before you start
<!-- bite: ec93b3b6-5e72-4ea0-b07c-1c1916343c97 -->

You have [[game-development/engines/godot/18-the-shopping-list-and-the-clock|lesson 18]]'s complete Market Maze and [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]]'s shipping flow (presets, local HTTP test, zip root rule, itch page). [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Core lesson 23]] covered draw calls and instancing; this lesson applies them.

After this lesson you will be able to:

- read FPS, physics time and draw calls in the Debugger profiler;
- replace per-object meshes with two `MultiMeshInstance3D` draws, keeping collision bodies;
- export Market Maze to the web without overwriting Rooftop Runner's build.

## What a draw call is
<!-- bite: 83fac4e9-c24c-4ba9-8788-a6a9e8165079 -->

Why do 126 little meshes cost so much?

![Instancing: many copies of one mesh drawn in a single call, one per instance instead of one call per object](../../images/gd3-instancing.svg)

[[game-development/engines/godot/14-the-market-from-a-map|Lesson 14]] built every stall as body + collision + mesh + awning: correct, simple, and roughly 126 draw calls for the market alone — one per mesh, before crates, goat, items and player. A draw call is the CPU handing one object to the GPU; 126 tiny ones cost more in hand-off overhead than 2 big ones. **Instancing** draws many copies of one mesh in a single call: a `MultiMesh` holds the mesh plus a list of transforms, and one `MultiMeshInstance3D` node draws them all.

Physics does not care: stall collision bodies stay exactly as they are. MultiMesh is purely the drawing.

This is the one optimisation a market this size needs: the stalls go from 126 draw calls to 2. The profiler shows the frame before and after it, and then Market Maze goes on itch.io beside Rooftop Runner, the way [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]] did it.

## Terms used in this lesson
<!-- bite: 7d839579-90ae-47d5-8c90-4ca4ed6ebf74 -->

1. **Draw call**: A draw call is one instruction from CPU to GPU to draw one object (or one instanced batch). Total draw calls shows in the profiler's monitors.
2. **MultiMesh**: A MultiMesh is a mesh plus an array of instance transforms (and optionally colours). Set `transform_format` to `TRANSFORM_3D`, assign `mesh`, set `instance_count`, then `set_instance_transform()` per copy.
3. **Profiler**: The Debugger profiler (bottom panel) records live FPS, physics and process times, and memory. The Monitors tab shows counters including total draw calls — measure before and after, never guess.

## Step 1: measure the baseline
<!-- bite: af2757b4-75bf-4a65-8062-03503f96c24a -->

Press **F6** on `market.tscn`. Open the **Debugger** panel at the bottom, find the **Monitors** tab, and note **Render → Total Draw Calls** (scroll the monitor list). Also glance at **FPS** and **Physics Process** time in the Profiler tab while you walk Ada through the busiest aisle.

Write the draw-call number down — it is your before picture. (Exact values vary by machine and Godot version; the *drop* after Step 2 is the lesson.)

**Done when** you have a recorded baseline draw-call count for the un-instanced market.

## Step 2: one draw for stalls, one for awnings
<!-- bite: 8c2e1a5a-c914-4dd1-89a3-8c2dc9134362 -->

First change where the visual transforms are collected. In `_make_stall()`, keep the body and collision shape, but replace the two mesh creations with transform recording. The function needs somewhere to record to — add two member arrays beside `floor_points`:

```gdscript
var stall_transforms: Array[Transform3D] = []
var awning_transforms: Array[Transform3D] = []
```

Replace the mesh half of `_make_stall()` (everything after the shape is added to the body) with:

```gdscript
	stall_transforms.append(Transform3D(Basis.IDENTITY, world + Vector3(0, 1.3, 0)))
	awning_transforms.append(Transform3D(Basis.IDENTITY, world + Vector3(0, 2.75, 0)))
```

(The `body_material`/`awning_material` parameters are no longer used by `_make_stall` — leave them in the signature for now, or remove them and their arguments together; unused parameters are only warnings.)

Then add the builder, called at the end of `_place_market()` — after the stall loop, so both arrays are complete:

```gdscript
	_build_visuals()
```

```gdscript
func _build_visuals() -> void:
	var stall_mesh := BoxMesh.new()
	stall_mesh.size = Vector3(1.7, 2.6, 1.7)
	stall_mesh.material = _mat(Color(0.62, 0.45, 0.30))
	var stalls := MultiMesh.new()
	stalls.transform_format = MultiMesh.TRANSFORM_3D
	stalls.mesh = stall_mesh
	stalls.instance_count = stall_transforms.size()
	for i in stall_transforms.size():
		stalls.set_instance_transform(i, stall_transforms[i])
	var stalls_node := MultiMeshInstance3D.new()
	stalls_node.multimesh = stalls
	add_child(stalls_node)

	var awning_mesh := BoxMesh.new()
	awning_mesh.size = Vector3(1.9, 0.15, 1.9)
	awning_mesh.material = _mat(Color(0.85, 0.35, 0.25))
	var awnings := MultiMesh.new()
	awnings.transform_format = MultiMesh.TRANSFORM_3D
	awnings.mesh = awning_mesh
	awnings.instance_count = awning_transforms.size()
	for i in awning_transforms.size():
		awnings.set_instance_transform(i, awning_transforms[i])
	var awnings_node := MultiMeshInstance3D.new()
	awnings_node.multimesh = awnings
	add_child(awnings_node)
```

Three rules in that order — format, mesh, **then** `instance_count`, then transforms — because setting the count allocates the transform array; setting transforms before the count throws them away. The tradeoff is visible: all stalls now share one colour and all awnings another ([[game-development/engines/godot/14-the-market-from-a-map|lesson 14]]'s six-material variety is gone). The upgrade path is `use_colors = true` on the MultiMesh plus `set_instance_color()` per instance — one draw call, per-instance colours. Try it if the single colour bothers you.

One setting first, before measuring: the project viewport is still Rooftop Runner's 640 × 352. For a 3D game, set **Project Settings → Display → Window**: Viewport Width 960, Height 540, Window Width Override 1280, Height Override 720. (This changes the project, not the already-exported Rooftop Runner build from [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]].)

Save, press **F6**, and re-read the draw-call monitor.

**Done when** the market looks the same, Ada still bumps into every stall, and total draw calls have dropped by roughly the stall count — about 120 fewer (63 stalls + 63 awnings became 2).

## Step 3: export Market Maze without clobbering Rooftop Runner
<!-- bite: 9c3b5460-166a-418c-895a-7bd792952da8 -->

Reuse [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]]'s flow with one difference: the existing `Web` preset points at `build/web/`, which holds Rooftop Runner's upload. In **Project → Export**:

1. Select the `Web` preset, set **Application → Product Name** to `Market Maze` if the preset asks, and change the export path to `build/market-web/index.html`. (Or duplicate the preset as `Market Web` — either way, Rooftop Runner's files stay where [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]] left them.)
2. Confirm **Variant → Thread Support** is still unticked (it carried over from [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]]'s preset).
3. **Export Project**, then serve and test as in [[game-development/engines/godot/12-shipping-rooftop-runner|lesson 12]]: `python3 -m http.server 8000 --directory build/market-web`, play a full round at `http://localhost:8000`.
4. Zip the **contents** of `build/market-web` (index.html at the zip root) as `market-maze-web.zip`.
5. On itch.io, create a new project page `Market Maze`, upload the zip with "played in the browser" ticked, embed size **1280 × 720**, cover screenshot from the overhead market view, visibility Draft → test in a private window → Public.

**Done when** the public itch.io URL plays Market Maze — full round, goat and all — in a private window, and Rooftop Runner's page still plays too.

## Worked example: counting the saving
<!-- bite: d382302f-e421-4021-8139-ce9f94ed833a -->

**Formula:** draws saved $= (\text{stalls} \times \text{meshes per stall}) - \text{multimesh draws}$

**What we know:** 63 stalls, 2 meshes each (body + awning), replaced by 2 MultiMesh draws.

**What we want:** draws saved $= ?$

**Put in the values:**

$$63 \times 2 - 2 = 124$$

About **124 fewer draw calls** every frame — the stall visuals went from 126 draws to 2, while collision bodies (which are not draws at all) did not change. On a small market a laptop will not notice; the habit — measure, instance the repeated thing, measure again — is the same one [[game-development/23-graphics-for-games-1-the-3d-frame-budget|core lesson 23]] teaches for a thousand-object scene.

## Your project so far
<!-- bite: 96e63dc5-65d5-4ff2-b458-85452cfd47e9 -->

```text
rooftop-runner/                    (still one project, now two shipped games)
├── main.tscn                      Rooftop Runner — itch.io (lesson 12)
├── market.tscn                    Market Maze — itch.io (this lesson)
├── market.gd                      + stall/awning transforms, _build_visuals()
├── build/web/                     Rooftop Runner web export (untouched)
└── build/market-web/              Market Maze web export
```

## Common pitfalls
<!-- bite: 739fc0cc-6aa0-40e4-8f93-bab28898e5a5 -->

1. **No stalls drawn at all.** `instance_count` was set before `mesh`, or transforms were written before setting the count (setting the count reallocates and clears). The order in Step 2 — format, mesh, count, transforms — is load-bearing.
2. **Stalls draw in the wrong place.** Transforms were recorded in stall-local space (just $(0, 1.3, 0)$) instead of world space, so all 63 instances stack at the origin. The recorded transform must include the stall's world position — the MultiMeshInstance sits at the Market root.
3. **Rooftop Runner's itch build vanished.** The shared `Web` preset was re-exported over `build/web/` with Market Maze's files. Point Market Maze's export at `build/market-web/` (Step 3) and the lesson-12 build and zip stay intact.

## Check your understanding
<!-- bite: ef2aac70-dcb8-4a6f-8a97-072acdb81636 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f82ec3b7" -->
   Why must `instance_count` be set before calling `set_instance_transform()`?

   - [x] Setting the count allocates the transform array; transforms written before it are discarded
   - [ ] The engine sorts transforms by index at count time
   - [ ] `set_instance_transform` requires the final count to validate indices — any order works, but count-first is the documented habit
   - [ ] MultiMesh only stores transforms when the count is a multiple of 63

   <details><summary>Answer</summary>

   Assigning `instance_count` (re)allocates the buffer sized for that many instances. Write transforms into a buffer that does not exist yet and they are lost — hence mesh, then count, then transforms.

   </details>

2. <!-- q: mcq id="e9981e03" -->
   How many draw calls do the market's stall visuals cost after Step 2?

   - [x] 2 — one for stall bodies, one for awnings
   - [ ] 63 — one per stall, batched by the GPU driver for free
   - [ ] 126 — instancing changes transforms, not draws
   - [ ] 0 — MultiMesh draws without draw calls

   <details><summary>Answer</summary>

   Each MultiMeshInstance3D is a single draw of many instances: $2$ draws total, replacing $63 \times 2 = 126$.

   </details>

3. <!-- q: open id="2e9cf86a" -->
   Ada still collides with every stall after instancing. Why, in one or two sentences?

   <details><summary>Answer</summary>

   Model answer: instancing only changed the drawing. The 63 `StaticBody3D` collision bodies and their shapes from [[game-development/engines/godot/14-the-market-from-a-map|lesson 14]] are untouched — MultiMeshInstance3D has no collision of its own and never had any; the bodies were always separate nodes that physics tests independently of what is drawn.

   </details>

## Before moving on
<!-- bite: d11b1552-822a-4ff0-bfef-84f097a0bfeb -->

You're done when the profiler shows the drop you predicted, Market Maze plays on its public itch.io page, and Rooftop Runner's page still plays beside it.

**Next:** the Godot subject is complete. Pick the next track the same way this one was picked — [[game-development/libraries/index|Pygame or raylib]], or [[game-development/engines/unity/index|Unity]] (written, same two games) or [[game-development/engines/unreal/index|Unreal]] (scaffolded and waiting). Or take the projects ladder in [[game-development/projects|Game Development Projects]] and go and finish something of your own: a jam entry is worth more than any subject's last lesson.

## About this lesson
<!-- bite: 24b5f23e-3510-4986-9b78-074aec0a0195 -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names and exact monitor labels may differ a little between versions. The `MultiMesh` calls were checked against the Godot stable docs on 2026-12-12; the stall count (63) is counted from `market.txt`.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
