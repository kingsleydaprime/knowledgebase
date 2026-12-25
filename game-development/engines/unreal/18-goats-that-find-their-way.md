---
id: d1c97764-52a3-4bc8-8ac0-ba6b088b38f0
---

# Goats That Find Their Way

**A goat needs to know where the floor is before it can chase anyone.**

## Before you start
<!-- bite: 33d22647-a6e8-43b2-976b-ba803301b34c -->

You have [[game-development/engines/unreal/17-crates-and-chaos-physics|lesson 17]]'s market with crates, and [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]]'s `FloorPoints` — every walkable cell centre in the market. [[game-development/27-game-ai-1-pathfinding|Core lesson 27]] covered navmeshes and string-pulled paths.

After this lesson you will be able to:

- bound and build a Recast navigation mesh over the market, including a runtime Build from C++;
- possess a pawn with a Blueprint AI Controller and steer it with AI Move To;
- run the shared selector: home for 3 s after a bump, chase within 10 m, otherwise wander.

## What a navigation mesh is
<!-- bite: 4f6a21c4-85ff-41e4-bb38-75ba1ed434b3 -->

How does the goat know where it can walk?

![A path through the market aisles from the goat to Ada, routed around the stalls](../../images/gd3-market-path.svg)

A navigation mesh is the floor plan of everywhere an agent can walk, simplified to triangles. The editor builds it from collision geometry inside a **NavMeshBoundsVolume** — the box that says "build navmesh here, nowhere else". Our stalls spawn at BeginPlay, not in the editor, so an editor bake would see an empty slab: [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]]'s builder is extended to call the navigation system's `Build()` right after spawning, in the same BeginPlay. Same bake, honest timing.

![The goat's behaviour selector: run home if it just bumped Ada, else chase inside 10 m, else wander](../../images/gd3-behaviour-tree.svg)

The wander/chase/home choice is a **selector**: first true branch wins. This lesson writes it as Tick logic in the AI Controller. [[game-development/engines/unreal/19-behaviour-trees|Lesson 19]] moves the identical selector into a Behaviour Tree asset — same rules, Unreal's own editor.

Chasing starts when Ada is inside 10 m, and running home lasts 3 seconds after a bump.

## Terms used in this lesson
<!-- bite: 3d781946-f2af-4cbd-b4db-a00a3c212aeb -->

1. **Navigation mesh (RecastNavMesh)**: The baked walkable surface (polygons with an agent radius), generated inside the bounds volume. Path queries run on it.
2. **NavMeshBoundsVolume**: The volume that bounds navmesh generation. Nothing builds outside its box; ours covers the whole $2400 \times 2000$ market.
3. **AI Controller**: An AI Controller is the pawn's brain: it possesses a pawn and issues movement orders (`AI Move To`) without being the pawn. Player controllers possess Ada the same way.
4. **AI Move To**: AI Move To orders the possessed pawn to path over the navmesh to a target (actor or location), close enough being defined by an acceptance radius.

## Step 1: bounds, agent size, and a runtime bake
<!-- bite: c744f9a4-3359-453f-aa80-307d34aea7f9 -->

1. In `L_Market`, place a **NavMeshBoundsVolume**. Adjust its brush (Details → Box Extent, or scale the actor while watching the gizmo) until the box covers $x = -1200$ to $1200$, $y = -1000$ to $1000$, $z = -100$ to $300$.
2. Set the agent size the goat walks with: **Project Settings → Navigation**: **Agent Radius** $40$ (the goat keeps 40 cm of stall clearance), **Agent Height** $120$, **Agent Max Step Height** $40$.
3. Teach the builder the timing. In `MarketBuilder.cpp` add `#include "NavigationSystem.h"` and, at the end of `BeginPlay` (after the stall loop, before/after the `Stalls:` log):

```cpp
	if (UNavigationSystemV1* NavSys = FNavigationSystem::GetCurrent(GetWorld()))
	{
		NavSys->Build();
	}
```

Recompile. `Build()` regenerates the navmesh from the just-spawned stall collision inside the bounds volume — the runtime equivalent of the editor's Build button, sequenced after the geometry exists.

**Done when** the project compiles with the Build call, the bounds volume covers the market, and agent radius is 40.

## Step 2: BP_Goat3D, a Character looking like a goat
<!-- bite: 79f5cc58-2372-46ce-bdd1-6ff3606b8941 -->

Blueprint Class with parent **Character**, name it `BP_Goat3D`:

- `CapsuleComponent`: Radius $50$, Half Height $60$ (a 100 cm wide, 120 cm tall body — the other builds' goat capsule).
- `Body` (**StaticMeshComponent**): engine cube, scale $(0.9, 1.1, 0.9)$, grey `M_Goat` (reuse Rooftop's grey from that project? This is a new project — make `M_Goat3D` hex `6B7280` the lesson-02 way), relative location $(0, 0, -15)$ so the box's bottom meets the capsule's bottom: a body standing on the floor.
- `Face` (**StaticMeshComponent**): engine cube, scale $(0.2, 0.2, 0.2)$, relative location $(55, 0, 5)$ — a nose block on local $+x$, so her facing is visible as she turns to path direction.
- `Trigger` (**BoxComponent**): extent $(60, 60, 60)$, Overlap Pawn only, overlap events on (the bump sensor).

Class Defaults: **AI Controller Class** → (created in Step 3) `BP_GoatAIController`; **Auto Possess AI** → **Placed and Spawned**. Movement component: Max Walk Speed $250$ (2.5 m/s — the shared goat pace), **Orient Rotation to Movement** ticked (she turns along the path, nose first).

**Done when** `BP_Goat3D` saves with capsule, body, face and trigger, and its controller fields are set (controller created next — set the class after Step 3 if the dropdown is empty now).

## Step 3: BP_GoatAIController, the selector in Tick
<!-- bite: 626f4e73-20a0-4ed1-a9f7-fc658bdb1d48 -->

Blueprint Class with parent **AIController**, name it `BP_GoatAIController`. Variables: **Home Point** (Vector), **Home Timer**, **Bump Cooldown**, **Wander Point** (Vectors/Floats), **Wander Timer**, **Repath Timer**.

- **BeginPlay:** `Home Point` = own pawn's location (**Get Pawn** → Get Actor Location).
- **Event Tick:**
  1. Timers: `Home Timer = max(0, Home Timer − DeltaTime)`, same for Bump Cooldown.
  2. Player: **Get Player Character (0)** → location. Distance pawn→player (Vector Length of the difference, Z zeroed so chasing uses ground distance).
  3. Goal by the selector:
     - `Home Timer > 0` → goal = Home Point;
     - else distance ≤ $1000$ → goal = player location;
     - else: `Wander Timer −= DeltaTime`; at ≤ 0, pick a new Wander Point — **Get All Actors Of Class** `MarketBuilder` → its `FloorPoints` array → **Random Integer** in range → **Get** — and reset Wander Timer to $3$. Goal = Wander Point.
  4. Repath: `Repath Timer −= DeltaTime`; at ≤ 0, **AI Move To** (Target Location = goal, Acceptance Radius $50$) and reset Repath Timer to $0.5$.
- **Custom event `OnBumped`:** if `Bump Cooldown ≤ 0`: `Home Timer = 3`, `Bump Cooldown = 1`, Print String `Goat bump!`.

**Done when** the controller compiles with timers, selector, wander pick, repath, and the `OnBumped` event.

## Step 4: the bump, and place the goat
<!-- bite: f4f3aa30-532e-47a4-8e43-7003d3488797 -->

On `BP_Goat3D`'s `Trigger`, **On Component Begin Overlap**: cast Other Actor to **Character**; on success get own controller (**Get Controller** → cast `BP_GoatAIController`) and call `OnBumped`.

Place one `BP_Goat3D` instance at the market's `G` cell $(9, 7)$: $(700, 500, 60)$ (its capsule centre, floor + half-height). Save and press **Play**. The Output Log shows `Stalls: 63` and, a moment later, nothing — the navmesh built silently. Watch the goat: it ambles the aisles toward random floor centres without entering stalls, turns toward you inside 10 m and paths around corners after you, bumps you (Output prints `Goat bump!`), then runs home ignoring you for 3 s.

**Done when** the goat wanders stall-free, chases around corners inside 10 m, prints on a bump, and spends 3 s going home.

## Worked example: the selector, traced
<!-- bite: b41c9351-efc0-4230-9dff-1e1801cf6d4f -->

Three ticks from three different states, same rules:

| Tick state | Home Timer | Distance to Ada | Branch taken | Goal |
|---|---|---|---|---|
| just bumped | 3.0 → counts down | 300 cm | home (first branch wins) | Home Point $(700, 500)$ |
| chasing, Ada around a corner | 0 | 800 cm | chase (≤ 1000) | Ada's location — AI Move To paths round the corner |
| far end of the market | 0 | 1500 cm | wander | a random `FloorPoints` centre, refreshed every 3 s |

The ordering is the lesson: home outranks chase, chase outranks wander. A goat that chased at 300 cm *during* its home timer would be a different animal — the selector's first-match-wins rule is what "runs home for 3 s" means mechanically.

## Your project so far
<!-- bite: 7d45156d-c7e9-4957-8e93-576fcc0bf124 -->

```text
MarketMaze/
├── MarketMaze.uproject
├── market.txt
├── Config/                    navigation: agent radius 40, height 120
├── Source/
│   └── MarketMaze/
│       └── MarketBuilder.h/.cpp   + runtime NavMesh Build() after spawning
└── Content/
    ├── Maps/
    │   └── L_Market           stalls, lights, NavMeshBoundsVolume,
    │                          BP_Goat3D instance at (700, 500, 60)
    ├── Blueprints/
    │   ├── BP_Goat3D          Character: capsule, body+face, Trigger bump sensor
    │   └── BP_GoatAIController AIController: selector Tick, AI Move To, OnBumped
    └── Materials/             M_StallA/B/C, M_AwningA/B/C, M_Ground, M_Crate, M_Goat3D
```

The goat navigates, but its brain is a pile of Tick branches only a programmer can retune. Next lesson moves the identical selector into Unreal's Behaviour Tree editor, where the rules become boxes you can read at a glance.

## Common pitfalls
<!-- bite: 59851ada-b23c-443d-bd9a-5118b663154f -->

1. **The goat stands still forever.** The bake ran before the stalls existed (Build must stay at the *end* of the builder's BeginPlay, after the loop), or no NavMeshBoundsVolume covers the market. Check: Play, then look for the generated RecastNavMesh in the World Outliner.
2. **AI Move To does nothing, no errors.** The pawn is not possessed: `BP_Goat3D`'s AI Controller Class is unset or Auto Possess AI is off, so the controller ticks with no pawn. The goat also needs to be the class the controller expects — possess failures are silent.
3. **Paths clip stall corners, or the goat refuses an aisle.** Agent Radius is larger than the clearance the goat needs — remember aisles here are whole empty 200 cm cells between 170 cm stalls, so radius 40 fits; a radius crept up toward 100 would close cells the goat must cross. Keep awnings NoCollision so the bake sees bodies, not canopies.

## Check your understanding
<!-- bite: 464692c0-ceb5-416e-baac-392d3469a319 -->

Try each one before you open the answer.

1. <!-- q: mcq id="83a4f5b9" -->
   The goat just bumped Ada (Home Timer 3.0) and she is 300 cm away. What does the selector do?

   - [x] Sends the goat home — the home branch is checked first and wins
   - [ ] Chases her — she is inside 10 m
   - [ ] Wanders — it bumped, so it is done
   - [ ] Stops for 3 s

   <details><summary>Answer</summary>

   First match wins: `Home Timer > 0` outranks the chase distance. The goat paths home and ignores Ada until the timer drains — that is what "runs home for 3 s" means.

   </details>

2. <!-- q: mcq id="84a1ca21" -->
   Why does the builder call the navigation system's `Build()` at runtime instead of baking in the editor?

   - [x] The stalls spawn at BeginPlay; an editor bake would build the navmesh of an empty slab
   - [ ] Runtime builds are always faster than editor builds
   - [ ] The editor cannot build navmeshes any more
   - [ ] NavMeshBoundsVolume only works at runtime

   <details><summary>Answer</summary>

   Geometry first, bake second: `Build()` runs after the stall loop in the same BeginPlay that spawned them, so the mesh is built from the collision that actually exists when the goat asks for paths.

   </details>

3. <!-- q: open id="e389e06b" -->
   The navigation rebuilt every 0.5 s via AI Move To repath. In your own words, why not call AI Move To every tick?

   <details><summary>Answer</summary>

   Model answer: a path query is real work (the navmesh search over the whole market), and the goal rarely changes between ticks. Repathing twice a second keeps the goat current — Ada moves, wander points expire — at a fifteenth of the query cost of per-tick calls; per-tick repathing would burn frame budget re-solving a path it mostly already has.

   </details>

## Before moving on
<!-- bite: 12fd006a-493e-4a02-ac6d-714d9f1e8d64 -->

You're done when the goat wanders without entering stalls, chases around corners inside 10 m, prints on a bump, and runs home ignoring you for 3 s.

**Next:** [[game-development/engines/unreal/19-behaviour-trees|Behaviour Trees]]. The selector works; next it moves into Unreal's Behaviour Tree editor, where designers can read and retune it without opening the controller.

## About this lesson
<!-- bite: 17cd9c20-ccf6-4b58-bacd-fc51e53bca92 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so editor names may differ a little between versions. The runtime `Build()` sequencing is the lesson's load-bearing claim — verify `Stalls: 63` precedes any path the goat finds.
- **Level:** intermediate. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
