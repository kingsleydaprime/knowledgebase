---
id: 8e0594b8-2b25-46d5-ae94-b5feb4908d5b
---

# Performance and Shipping Market Maze

**Measure first, because the slow part is often not the part you guessed.**

## Before you start
<!-- bite: 02617851-f494-489d-b6eb-bc3a2cb3e985 -->

You have [[game-development/engines/unity/18-the-shopping-list-and-the-clock|lesson 18]]'s complete Market Maze and [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]]'s shipping flow (Build Profiles, local HTTP test, zip root rule, itch page). [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Core lesson 23]] covered draw calls and instancing; this lesson applies them.

After this lesson you will be able to:

- read FPS, frame time and draw calls in the Profiler and Frame Debugger;
- replace per-colour stall meshes with two GPU-instanced draws, keeping colliders;
- export Market Maze to the web without overwriting Rooftop Runner's build.

## What a draw call is
<!-- bite: 8da8165a-f646-422a-9110-1f3eee4fab7a -->

Why do 126 little meshes cost so much?

![Instancing: many copies of one mesh drawn in a single call, one per instance instead of one call per object](../../images/gd3-instancing.svg)

[[game-development/engines/unity/14-the-market-from-a-map|Lesson 14]] built every stall as body + collider + mesh + awning: correct, simple, and roughly 126 draw calls for the market alone — one per mesh, before crates, goat, items and player. A draw call is the CPU handing one object to the GPU; 126 tiny ones cost more in hand-off overhead than 2 big ones. **GPU instancing** draws many copies of one mesh with one material in a single call: tick **Enable GPU Instancing** on the material, give every stall body that one material (and every awning the second), and Unity batches all 63 into one draw each.

Physics does not care: stall colliders stay exactly as they are. Instancing is purely the drawing.

This is the one optimisation a market this size needs. The Profiler shows the frame before and after it, and then Market Maze goes on itch.io beside Rooftop Runner, the way [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]] did it.

## Terms used in this lesson
<!-- bite: 9af497f7-a99f-4b56-b704-a33bb2bb391e -->

1. **Draw call**: A draw call is one instruction from CPU to GPU to draw one object (or one instanced batch). Total draw calls shows in the Profiler's Rendering module and the Frame Debugger's draw-call list.
2. **GPU instancing**: GPU instancing draws many instances of one mesh+material in a single call. It needs the *same* material (with **Enable GPU Instancing** ticked) and the same mesh on every renderer in the batch.
3. **Profiler**: The Profiler window (**Window → Analysis → Profiler**) records live FPS, CPU frame time and rendering stats. The **Frame Debugger** (**Window → Analysis → Frame Debugger**) lists every draw call in a frame by name — measure before and after, never guess.

## Step 1: measure the baseline
<!-- bite: d3afc0ce-9803-4ffe-a7ee-c6eed3161fc1 -->

Open `Market.unity`, press **Play**, and open the **Profiler** (Window → Analysis → Profiler). Let it run a few seconds in the busiest aisle (spawn, crates and goat all active): note **FPS** and the CPU frame time. Then open the **Frame Debugger** (Window → Analysis → Frame Debugger), tick **Enable**, and count/skim the draw-call list — the stalls and awnings appear as dozens of `Draw Mesh` entries, one per renderer with its material name.

Write the draw-call number down — it is your before picture. (Exact values vary by machine and Unity version; the *drop* after Step 2 is the lesson.)

**Done when** you have a recorded baseline draw-call count for the un-instanced market.

## Step 2: one instanced draw for stalls, one for awnings
<!-- bite: c996f4f3-cf27-4788-abca-a04c868e2a03 -->

1. **Materials first.** Select `StallA` in `Assets/Materials` and tick **Enable GPU Instancing** in its Inspector — this becomes *the* stall material. Do the same for `AwningA` → *the* awning material. (The other four materials retire from this scene; the assets can stay for later use.)
2. **One material everywhere.** In `Market.cs`, the slots change from arrays to singles, and `_make_stall` stops cycling:

```csharp
    public Material stallMaterial;    // StallA (GPU instancing on)
    public Material awningMaterial;   // AwningA (GPU instancing on)
```

```csharp
    void _make_stall(Vector3 world)
    {
        var stall = Instantiate(stallPrefab, transform);
        stall.transform.position = world;
        stall.transform.Find("Body").GetComponent<MeshRenderer>().sharedMaterial =
            stallMaterial;
        stall.transform.Find("Awning").GetComponent<MeshRenderer>().sharedMaterial =
            awningMaterial;
    }
```

with the call site losing its two indices — from `_make_stall(world, (x + y) % 3, (x * 2 + y) % 3);` to `_make_stall(world);` — and the old `stallMaterials`/`awningMaterials` array fields deleted. Drag `StallA`/`AwningA` into the new slots.

3. **No other change.** The Body colliders, the awning (collider-less), positions — untouched. Instancing only changed which material every renderer shares.

The tradeoff is visible: all stalls now share one colour and all awnings another ([[game-development/engines/unity/14-the-market-from-a-map|lesson 14]]'s six-material variety is gone). The upgrade path that keeps the batching is a **MaterialPropertyBlock** per renderer with a tint colour — one instanced draw, per-instance colours. Try it if the single colour bothers you.

One setting first, before measuring: the project's player window is still Rooftop Runner's 640 × 352. For a 3D game, set **Project Settings → Player → Resolution and Presentation**: Default Screen Width 960, Height 540 (this changes the project default, not the already-exported Rooftop Runner build from [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]] — its zip is untouched, and its profile can override back if rebuilt).

Save, press **Play**, and re-read the Frame Debugger's draw-call list.

**Done when** the market looks the same (one colour per part), Ada still bumps into every stall, and the stall/awning draws have collapsed to about 2 — roughly 124 fewer than baseline.

## Step 3: export Market Maze without clobbering Rooftop Runner
<!-- bite: bfdaaa1d-d8b3-4fd5-9c25-2db2cae024da -->

Reuse [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]]'s flow with one difference: [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]]'s `Web` profile points at `build/web/`, which holds Rooftop Runner's upload. In **File → Build Profiles**:

1. Click **New Profile**, name it `Market Web`. Set **Platform** to **Web**, confirm **Scenes** lists `Market` (and *not* `Main` — this profile ships the market game alone), Development Build unticked, **Build Path** `build/market-web`.
2. **Build**, then serve and test as in [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]]: `python3 -m http.server 8000 --directory build/market-web`, play a full round at `http://localhost:8000`.
3. Zip the **contents** of `build/market-web` (index.html at the zip root) as `market-maze-web.zip`.
4. On itch.io, create a new project page `Market Maze`, upload the zip with "played in the browser" ticked, embed size **1280 × 720**, cover screenshot from the overhead market view, visibility Draft → test in a private window → Public.

**Done when** the public itch.io URL plays Market Maze — full round, goat and all — in a private window, and Rooftop Runner's page still plays too.

## Worked example: counting the saving
<!-- bite: 6d8a5882-342e-4f5f-a582-feb6f54b62c0 -->

**Formula:** draws saved $= (\text{stalls} \times \text{meshes per stall}) - \text{instanced draws}$

**What we know:** 63 stalls, 2 meshes each (body + awning), replaced by 2 instanced draws.

**What we want:** draws saved $= ?$

**Put in the values:**

$$63 \times 2 - 2 = 124$$

About **124 fewer draw calls** every frame — the stall visuals went from 126 draws to 2, while colliders (which are not draws at all) did not change. On a small market a laptop will not notice; the habit — measure, instance the repeated thing, measure again — is the same one [[game-development/23-graphics-for-games-1-the-3d-frame-budget|core lesson 23]] teaches for a thousand-object scene.

## Your project so far
<!-- bite: 20e43419-8ba9-404c-b35d-86015126e5b3 -->

```text
rooftop-runner/                    (still one project, now two shipped games)
├── Assets/Scenes/Main.unity       Rooftop Runner — itch.io (lesson 12)
├── Assets/Scenes/Market.unity     Market Maze — itch.io (this lesson)
├── Assets/Market.cs               stall/awning slots now single instanced materials
├── build/web/                     Rooftop Runner web export (untouched)
└── build/market-web/              Market Maze web export
```

## Common pitfalls
<!-- bite: 4449f6c3-4a30-4253-9722-7b77ab81b75c -->

1. **Nothing batches; the count barely moves.** GPU Instancing is ticked on only one of the two materials, or a stall still carries one of the retired materials (the prefab's own assigned material defaults every new instance until `Market.cs` overwrites it — check the Step 2 slots were dragged in). Same mesh + same material + instancing on, on *every* renderer in the batch, or the batch splits.
2. **Stalls draw in the wrong colour order / all one material where variety was expected.** That is the tradeoff working as designed (one material per batch). The MaterialPropertyBlock tint is the upgrade path named in Step 2; re-adding per-stall materials re-splits the batch back to 126.
3. **Rooftop Runner's itch build vanished.** The lesson-12 `Web` profile was rebuilt over `build/web/` with Market Maze's files. Point Market Maze's export at `build/market-web/` (Step 3, its own profile) and the lesson-12 build and zip stay intact.

## Check your understanding
<!-- bite: 311acb4c-d10e-47a1-bc04-e29ead891b21 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0d6f9589" -->
   Why must every stall body renderer share the *same* material (with GPU Instancing ticked) for the batch to collapse to one draw?

   - [x] GPU instancing draws one mesh with one material many times; a different material per renderer is a different batch — a different draw call
   - [ ] The engine sorts transforms by material at build time
   - [ ] Different materials still batch, but count-first is the documented habit
   - [ ] Instancing only stores transforms when the count is a multiple of 63

   <details><summary>Answer</summary>

   An instanced draw is one (mesh, material) pair drawn N times. Change the material and you have a new pair — Unity must issue another draw. Same material on all 63 bodies is what makes 63 draws into 1.

   </details>

2. <!-- q: mcq id="dbd6a035" -->
   How many draw calls do the market's stall visuals cost after Step 2?

   - [x] 2 — one instanced draw for bodies, one for awnings
   - [ ] 63 — one per stall, batched by the GPU driver for free
   - [ ] 126 — instancing changes transforms, not draws
   - [ ] 0 — GPU instancing draws without draw calls

   <details><summary>Answer</summary>

   Each instanced batch is a single draw of many instances: $2$ draws total, replacing $63 \times 2 = 126$.

   </details>

3. <!-- q: open id="cfd1328e" -->
   Ada still collides with every stall after instancing. Why, in one or two sentences?

   <details><summary>Answer</summary>

   Model answer: instancing only changed the drawing material. The stall BoxColliders from [[game-development/engines/unity/14-the-market-from-a-map|lesson 14]] are untouched — a MeshRenderer's material has no collision of its own and never had any; the colliders were always separate components that physics tests independently of what is drawn.

   </details>

## Before moving on
<!-- bite: d8a6b87e-24db-418a-9d29-f5f1206b0259 -->

You're done when the Frame Debugger shows the drop you predicted, Market Maze plays on its public itch.io page, and Rooftop Runner's page still plays beside it.

**Next:** the Unity subject is complete. Pick the next track the same way this one was picked — [[game-development/engines/godot/index|Godot]] (written, same two games), [[game-development/libraries/index|Pygame or raylib]], or [[game-development/engines/unreal/index|Unreal]] — scaffolded and waiting. Or take the projects ladder in [[game-development/projects|Game Development Projects]] and go and finish something of your own: a jam entry is worth more than any subject's last lesson.

## About this lesson
<!-- bite: 5b7ec3c2-bd7a-4a28-8c62-70205b614c58 -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names and exact Profiler labels may differ a little between versions. The stall count (63) is counted from `market.txt`.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
