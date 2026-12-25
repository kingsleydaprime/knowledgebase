---
id: 737ca880-959c-424a-a146-0689529d5333
---

# Performance and Shipping Market Maze

**Make one change at a time, and measure before and after each one.**

## Before you start
<!-- bite: 366dc4c1-e228-47b4-97c7-cb39cc9f60f8 -->

You have [[game-development/engines/unreal/20-the-shopping-list-and-the-clock|lesson 20]]'s complete Market Maze: rules, clock, goat, crates — unprofiled. [[game-development/30-tools-and-production|Core lesson 30]] covered profiling on target hardware; [[game-development/18-performance-and-the-frame-budget|core lesson 18]] the 16.7 ms budget at 60 fps.

After this lesson you will be able to:

- read frame times and draw calls with `stat unit` in the running game, and capture deeper traces with Unreal Insights;
- replace per-stall actors with Instanced Static Mesh components in the builder, preserving colours and collision;
- package and ship Market Maze for Windows and Linux.

## What a draw call is
<!-- bite: 008ece93-f153-420a-b39e-1a5f65910ad7 -->

Why do 126 little meshes cost so much?

![Instancing: many copies of one mesh drawn in a single call, one per instance instead of one call per object](../../images/gd3-instancing.svg)

[[game-development/engines/unreal/15-the-market-from-a-map|Lesson 15]] spawned every stall as its own Actor — 63 bodies and 63 awnings, each a separate draw call: the graphics thread issues 126 near-identical drawing commands per frame for cubes. The market does not need 126 commands; it needs the same cube 126 times. An **Instanced Static Mesh** component holds a list of transforms for one mesh and draws them all in one call per material. Three stall colours and three awning colours make six components — six draws for the whole built market.

![The frame budget: at 60 frames a second the whole frame — game, draw and GPU — must fit in about 16.7 ms](../../images/gd-frame-budget.svg)

`stat unit` and Unreal Insights do the measuring. After that, the project goes on itch.io.

## Terms used in this lesson
<!-- bite: fd6643ac-6f9f-41dd-b4af-1ab77463b51e -->

1. **Draw call**: A draw call is one instruction to draw one mesh (per material section). 126 stall Actors are ≥126 draw calls before anything else draws.
2. **Instanced Static Mesh (ISM)**: An ISM component stores many instance transforms of one mesh and draws them in a single call. Collision, when enabled, exists per instance.
3. **stat unit**: `stat unit` is the in-game console command (press `~` in a Play session) reporting Frame, Game, Draw and GPU times in milliseconds — Unreal's frame breakdown at a glance.
4. **Unreal Insights**: Unreal Insights is Epic's standalone profiler shipped with the engine: capture a running game session and inspect CPU/GPU timelines frame by frame, where `stat unit` only gives the headline numbers.

## Step 1: measure the baseline
<!-- bite: d5181361-5a20-4693-ad92-54b191552c6c -->

1. Press **Play** in `L_Market`. Press `~` for the console, type `stat unit`, Enter. Read the four numbers (they will jitter; note the typical Draw time and frame time from a stationary view of the whole market).
2. Write them down as this lesson's baseline — stall Actors included, exactly as [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]] left them.
3. Optional but recommended, the deeper instrument: launch **Unreal Insights** from the engine's binaries (`Engine/Binaries/<Platform>/UnrealInsights`), start a capture, Play a few seconds in the editor, stop the capture, and look at the frame timeline's Draw Thread activity. You are looking for the same truth `stat unit` told you, in chapters: draw submission is a visible slice of frame time before this lesson, and should shrink after Step 2.

**Done when** you have a written baseline (frame ms, draw ms, and the expected ≥126 stall draws at 60 fps worth of budget) from `stat unit`.

## Step 2: six components instead of 126 Actors
<!-- bite: 58fce08c-d0d4-4644-868c-47bae616c6c8 -->

Edit `MarketBuilder.cpp`'s `#` branch. Replace the two `SpawnCube` calls for stalls and awnings with instanced components created once, before the cell loop:

1. Before the loop (after loading assets), create the field:

```cpp
	AActor* Field = World->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator);
	UInstancedStaticMeshComponent* StallISM[3] = {};
	UInstancedStaticMeshComponent* AwningISM[3] = {};
	for (int32 i = 0; i < 3; ++i)
	{
		auto MakeISM = [&](UMaterialInterface* Mat, bool Collide) -> UInstancedStaticMeshComponent*
		{
			UInstancedStaticMeshComponent* ISM = Cast<UInstancedStaticMeshComponent>(
				Field->AddComponentByClass(UInstancedStaticMeshComponent::StaticClass(),
					true, FTransform::Identity, false));
			ISM->SetStaticMesh(Cube);
			if (Mat) ISM->SetMaterial(0, Mat);
			ISM->SetCollisionEnabled(Collide ? ECollisionEnabled::QueryAndPhysics
				: ECollisionEnabled::NoCollision);
			return ISM;
		};
		StallISM[i] = MakeISM(StallMats[i], true);
		AwningISM[i] = MakeISM(AwningMats[i], false);
	}
```

2. In the `#` branch, replace the two spawns with instance adds (same transforms [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]] used — location, zero rotation, scale in the transform):

```cpp
			StallISM[(Col + Row) % 3]->AddInstance(
				FTransform(At + FVector(0.f, 0.f, 130.f), FRotator::ZeroRotator,
					FVector(1.7f, 1.7f, 2.6f)));
			AwningISM[(Col * 2 + Row) % 3]->AddInstance(
				FTransform(At + FVector(0.f, 0.f, 275.f), FRotator::ZeroRotator,
					FVector(1.9f, 1.9f, 0.15f)));
			++StallCount;
```

The ground keeps its `SpawnCube`. Recompile, save, Play: the market looks identical (same colours, same cycling), `Stalls: 63` still prints, Ada still collides with stall bodies, and the goat's navmesh still builds — `Build()` runs after the loop, instances included.

3. Re-open the console, `stat unit` again, same viewpoint. Compare Draw time and count the change in the worked example's terms.

**Done when** the market renders identically with six ISM components, stalls still collide, the goat still paths, and the new `stat unit` numbers are written next to the baseline.

## Worked example: counting the saving
<!-- bite: b8010c48-d232-4f56-b1c6-d6cc9a048725 -->

Draw calls saved are counted, not felt.

** stalls before:** $63$ stall bodies $+ 63$ awnings $= 126$ draw calls (one per Actor, before crates, goat, mannequin and sky).

**After:** $3$ stall-colour ISM components $+ 3$ awning-colour ISM components $= 6$ draw calls.

$$126 - 6 = 120 \text{ draw calls saved}$$

At 60 fps the frame budget is $\frac{1000}{60} \approx 16.7$ ms for *everything* — game logic, draw submission and GPU. 120 fewer draw calls is 120 fewer submissions the Draw thread issues every frame, which is exactly the slice `stat unit`'s Draw time measures. Measure it there; a saving you cannot see in the numbers did not happen, however good the code looks.

## Step 3: retest the whole game
<!-- bite: 22f69245-da98-452b-adcc-6cb078746115 -->

Performance changes that alter collision or navigation are game changes, so rerun [[game-development/engines/unreal/20-the-shopping-list-and-the-clock|lesson 20]]'s checklist against the instanced market: stalls block Ada and the crates; the goat wanders, chases and homes (its navmesh built from instance collision); five items collect; an early exit refuses; a bump costs 10 s; R restarts.

**Done when** the full round plays identically on the instanced market.

## Step 4: package and ship
<!-- bite: 403b9354-0a80-4a1f-88d0-17bab947742b -->

The lesson-13 drill, second project:

1. **Project Settings → Packaging**: Build Configuration **Shipping**; Windows and Linux targets available.
2. **File → Package Project → Build** for each platform, into `MarketMaze_Packaged/Windows` and `…/Linux`. (The template mannequin and animation assets cook because the pawn class references them; the first build compiles the `MarketMaze` module and cooks the template content.)
3. Copy both folders outside the project, run each executable: title-free straight into the market (this game starts playing), collect, bump, exit, R-restart. Confirm the goat paths in the *packaged* build — navmesh generation at runtime is part of the artifact now.
4. Zip (`MarketMaze_Windows.zip`, `MarketMaze_Linux.zip`) and create the itch.io page: **Market Maze**, downloadable, cover screenshot from the packaged build, controls (WASD + mouse, Space jump, R restart), free.

**Done when** both zips are on the page, a fresh download of each plays a full round, and the page names its controls.

## Your project so far
<!-- bite: ab3adabd-75ad-46ea-bdb1-0a17df1036b6 -->

```text
MarketMaze/
├── MarketMaze.uproject
├── market.txt
├── Config/                    navigation + Lumen rendering settings
├── Source/
│   └── MarketMaze/
│       └── MarketBuilder.h/.cpp   spawns ground + 6 ISM components (63 stalls,
│                                  63 awnings as instances), runtime Build()
└── Content/
    ├── Maps/
    │   └── L_Market           builder, lights, nav bounds, goat, crates, exit,
    │                          PlayerStart; GameMode Override set
    ├── Blueprints/            BP_MarketGameMode, BP_Item3D, BP_ExitPad,
    │                          BP_Goat3D, BP_GoatAIController, BP_Crate,
    │                          ThirdPersonCharacter (template)
    ├── AI/                    BB_Goat, BT_Goat
    ├── UI/                    WBP_MarketHUD
    └── Materials/             stalls, awnings, ground, crate, goat, items, exit
```

Both games are shipped: Rooftop Runner in Paper2D and Blueprints-plus-C++, Market Maze in 3D from the template — built, profiled, and on itch.io. That is the Unreal subject complete: Actors and components, the pawn/controller split, Blueprints beside C++ where each belongs, and both games carried through to players.

## Common pitfalls
<!-- bite: 4adffeb8-7ecf-4815-aa96-8bbd8e51d7a3 -->

1. **Giant cubes where stalls were.** Instances added with identity scale (100 cm cubes at stall centres, overlapping) instead of the lesson-15 scales in the transform. The scale lives in the `FTransform`, not on a component — check the AddInstance calls.
2. **All stalls one colour.** One ISM component was created and given `StallMats[0]` for every instance. The cycling needs the three components per kind; a single-colour market compiles and runs fine, which is why this pitfall survives to playtesting.
3. **The goat walks through stalls after instancing.** The navmesh bake ignored the ISM components' collision (or `Build()` moved). Verify in the packaged build, not just PIE: if the bake misses instances, the stalls need collision-bearing instances registered for navigation — check the generated RecastNavMesh actor after Play, and confirm each StallISM has QueryAndPhysics enabled before debugging the goat.

## Check your understanding
<!-- bite: af0d18a7-2157-4ece-880d-eefd01368267 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3cfbb371" -->
   Before instancing, the market's stalls cost 63 + 63 draw calls. After, with three colours each of stall and awning ISM components, they cost:

   - [x] 6 draw calls — 120 saved
   - [ ] 2 draw calls — one per kind, colours merged
   - [ ] 126 draw calls — instancing changes only memory
   - [ ] 0 draw calls — instanced meshes are not drawn

   <details><summary>Answer</summary>

   One draw call per ISM component: $3 + 3 = 6$. Saving $126 - 6 = 120$ submissions per frame. Colours survive because each keeps its own component.

   </details>

2. <!-- q: mcq id="5625a620" -->
   `stat unit` shows the Draw time fell after Step 2 but the frame time barely moved. What is the honest conclusion?

   - [x] The saving is real but the frame was not draw-bound; the remaining time is elsewhere (GPU, game thread) — report the numbers, do not exaggerate
   - [ ] Instancing did nothing and should be reverted
   - [ ] `stat unit` is broken after instancing
   - [ ] The frame time must be the GPU's fault, full stop

   <details><summary>Answer</summary>

   Profiling is measurement, not vibes: the Draw slice shrank by the expected amount, and other slices dominate what is left. That is a successful, honestly-reported optimisation — and it tells you where the next bottleneck actually is.

   </details>

3. <!-- q: open id="f07adb9b" -->
   Why does this lesson ship Market Maze from a packaged-build test rather than trusting the editor Play session where instancing was verified?

   <details><summary>Answer</summary>

   Model answer: the shipped artifact differs from the editor session — cooked assets, Shipping module, runtime navmesh Build, no editor-only paths. [[game-development/engines/unreal/13-shipping-rooftop-runner|Lesson 13]]'s rule applies unchanged: failures unique to packaging (uncooked template assets, a bake that only worked in PIE) are invisible until the packaged game runs alone, so the packaged build gets the full round test.

   </details>

## Before moving on
<!-- bite: 32bba98c-6f53-49a6-8767-4808268baef0 -->

You're done when the baseline and post-instancing `stat unit` numbers are written down, the counting example matches them, and both platform zips play a full round from the itch.io page.

**Subject complete.** Rooftop Runner ([[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]]–[[game-development/engines/unreal/13-shipping-rooftop-runner|lesson 13]]) and Market Maze (14–21) are both shipped the Unreal way; the [[game-development/engines/index|engines index]] places this subject beside [[game-development/engines/godot/index|Godot]] and [[game-development/engines/unity/index|Unity]], which build the same two games in their own idioms.

## About this lesson
<!-- bite: d0da7c7c-864b-4753-ba0b-794287adbacf -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so menu names may differ a little between versions. No frame-time number is promised — the lesson's claims are the counted draw calls and the procedure for measuring them on your machine.
- **Level:** intermediate. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
