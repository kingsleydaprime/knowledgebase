---
id: c7dc4a42-28a3-4299-903c-0f5e3f9685ef
---

# Your First Scene

**In Godot, every game is built out of scenes.**

## Before you start
<!-- bite: 3569a74e-2858-4006-84f7-88651adf7160 -->

You have the project from [[game-development/engines/godot/01-installing-and-setting-up-godot|Installing and Setting Up Godot]]: `main.tscn` open, a 640 × 352 viewport, and F5 running the empty project.

After this lesson you will be able to:

- add nodes to a scene and set their positions and sizes in the Inspector;
- explain why Ada at $(38, 228)$ is near the bottom of the screen, not the top;
- attach a GDScript to a node and make it print when the game starts.

## What a scene is
<!-- bite: b718015d-9c66-4a3c-8224-7c1d8b996758 -->

A scene is a tree of nodes saved in one file. The one you saved in [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]], `main.tscn`, has a single node in it. Now we add a sky, a box for Ada, and a script that says hello.

Godot's editor is a tree editor. The **Scene** panel on the top left is the tree: the root node at the top, and every node hanging under the node it belongs to. Saving the scene writes that whole tree into `main.tscn`, which is a text file. Running the game means Godot builds the tree in memory and starts it.

Drawing happens in the same tree. A node that knows how to draw — a `ColorRect` is one — paints itself wherever its parent puts it. So "draw the sky and Ada" is really "add two coloured rectangles to the tree, in the right places".

Godot's 2D coordinates start at the top-left corner and $y$ grows **downwards**, so a large $y$ is near the bottom of the screen:

![2D screen coordinates: x grows to the right, y grows downwards from the top-left corner, so the point at 100, 200 is in the lower left](../../images/gd-canvas-coords.svg)

## Terms used in this lesson
<!-- bite: e2c400b8-fd30-4db4-ad36-2ce54dabd914 -->

1. **Node**: A node is one piece of the game — something that can draw, move, collide or hold other nodes. Every node has a type, like `Node2D` or `ColorRect`, and a position.
2. **Scene**: A scene is a saved tree of nodes. A whole level, one character, or a menu can each be their own scene, and a scene can contain another scene inside it.
3. **ColorRect**: A ColorRect is a node that draws one solid rectangle. It is the box we draw Ada with until she gets real sprites in [[game-development/engines/godot/08-sprites-and-animation|lesson 08]].
4. **Script**: A script is GDScript code attached to a node. When the node enters the tree, Godot calls the script's `_ready()` function once.

## Step 1: draw the sky
<!-- bite: 8c325d4c-2cfa-42b3-8d76-7e5a8f99bd86 -->

Open `main.tscn`. Add a child to the root `Node2D`:

1. Select the root in the Scene panel, then click **Add Child Node** (the `+` at the top of the Scene panel).
2. Search for **ColorRect**, select it and click **Create**.
3. Rename it `Sky` (right-click → **Rename Node**, or F2).
4. In the Inspector, under **Layout**, set **Position** to $(0, 0)$ and **Size** to $(640, 352)$ — the whole viewport.
5. Set **Color** to a sky blue, hex `57A6FF`.

The viewport turns blue. The sky is a plain rectangle sitting under everything else, because it was added first and the root draws its children in tree order.

**Done when** the viewport is a full-screen blue rectangle.

## Step 2: draw Ada
<!-- bite: c39d9f46-14e9-4afa-b743-7a5ad376f16a -->

Add a second `ColorRect` child of the root, rename it `Ada`, and set:

- **Position** $(38, 228)$;
- **Size** $(20, 28)$;
- **Color** hex `2B6CB0`, a strong blue.

Ada's box now spans $x = 38$ to $58$ and $y = 228$ to $256$. Because $y$ grows downwards, $y = 228$ in a 352-high viewport is in the lower part of the screen — she stands near the ground line, ready for the level that comes in [[game-development/engines/godot/06-the-level-as-a-tilemap|lesson 06]].

**Done when** a blue box stands on the blue sky in the lower left of the viewport.

## Step 3: Ada's first script
<!-- bite: b59cddc3-7810-4d5f-839d-4837ca71f52d -->

1. Select the `Ada` node and click **Attach Script** (the scroll icon at the top of the Scene panel).
2. Leave the language as GDScript, the path as `res://ada.gd`, and click **Create**.
3. Replace the whole file with:

```gdscript
extends ColorRect

func _ready() -> void:
	print("Ada is on the roof.")
```

The first line says which kind of node this script belongs to. `_ready()` is the function Godot calls once, when the node is ready and the game is about to start. `print` sends a message to the **Output** panel at the bottom of the editor.

Save everything (Ctrl+S), press **F5**, and read the Output panel.

**Done when** the game window opens showing the sky and Ada, and the Output panel says `Ada is on the roof.`

## Your project so far
<!-- bite: b7062cb0-f37b-4b8b-bba8-e90d50216dfd -->

```text
rooftop-runner/
├── project.godot
├── main.tscn       Main (Node2D)
│                   ├── Sky (ColorRect, 640 × 352 at 0, 0)
│                   └── Ada (ColorRect, 20 × 28 at 38, 228) + ada.gd
└── ada.gd
```

This script on Ada is a throwaway: next lesson Ada becomes a scene of her own and this file goes away. It exists to prove that scripts run before anything moves.

## Common pitfalls
<!-- bite: 59f8be80-a8a1-4f0a-91d9-daece3ff8bb7 -->

1. **Ada at the top of the screen.** You read $(38, 228)$ as "228 up". In Godot 2D, $y$ grows down, so 228 is *down* the screen. If she appears at the top, you have the axes backwards.
2. **Ada looks stretched or tiny.** `Size` is the rectangle's size; the four **Offset** values under Layout are the same thing written differently. Edit `Position` and `Size`, not the offsets.
3. **Nothing prints.** The script is attached to `Main` instead of `Ada`, or the scene was never saved. Check which node the script editor header names, and save before F5.

## Check your understanding
<!-- bite: e2f7582f-7cd1-46b2-800e-47e8de78ac14 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cf88d77a" -->
   Ada is a `ColorRect` at Position $(38, 228)$ with Size $(20, 28)$. Where is her bottom-right corner?

   - [x] $(58, 256)$
   - [ ] $(38, 228)$
   - [ ] $(20, 28)$
   - [ ] $(256, 58)$

   <details><summary>Answer</summary>

   Bottom-right is Position + Size: $(38 + 20, 228 + 28) = (58, 256)$.

   </details>

2. <!-- q: mcq id="0547829d" -->
   Which GDScript function runs once when the node enters the tree, before the first frame?

   - [x] `_ready()`
   - [ ] `_physics_process(delta)`
   - [ ] `_draw()`
   - [ ] `_input(event)`

   <details><summary>Answer</summary>

   `_ready()` runs once when the node is ready. `_physics_process` runs 60 times a second, `_draw()` paints, and `_input(event)` waits for the player.

   </details>

3. <!-- q: open id="5c86b9d1" -->
   The viewport is 640 × 352. Ada's top edge is at $y = 228$. In your own words, why does she appear in the lower part of the screen rather than the upper part?

   <details><summary>Answer</summary>

   Model answer: Godot 2D coordinates start at the top-left and $y$ grows downwards, so $y = 228$ is 228 pixels down from the top of a 352-high screen — the lower half. In maths graphs $y$ grows upwards, which is why the same number would put her near the top there.

   </details>

## Before moving on
<!-- bite: da553fdc-a47b-4e57-9d8f-092e4bdfb88f -->

You're done when F5 shows the sky and Ada and the Output panel prints the message once.

**Next:** [[game-development/engines/godot/03-nodes-scenes-and-the-game-loop|Nodes, Scenes and the Game Loop]]. Ada is one node glued into the main scene; next she becomes a scene of her own, and we meet the function's bigger brother, `_physics_process`.

## About this lesson
<!-- bite: 6e9e5629-f4d3-4483-ade0-71e68900381a -->

- **Not run yet:** written from memory of Godot 4 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
