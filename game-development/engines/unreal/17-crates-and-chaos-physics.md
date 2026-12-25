---
id: d82ec123-87bc-44a4-a372-0afd964bade7
---

# Crates and Chaos Physics

**Not everything in a game should be able to move.**

## Before you start
<!-- bite: 30b6e98c-92b8-402e-8636-3c523f9cd5f4 -->

You have [[game-development/engines/unreal/16-materials-and-lights|lesson 16]]'s lit market with the template character running its aisles. [[game-development/26-physics-engines|Core lesson 26]] compared body types.

After this lesson you will be able to:

- build a simulated-physics crate: mesh, collision, mass, and a physical material with bounce and friction;
- say which body kind each thing in the market is — static, character, or simulated — and why;
- shove a dynamic body from a character with an impulse, and compute the velocity it gains.

## What the three body types are
<!-- bite: ac553c0a-6b87-47b4-807e-f5844ca3e8a8 -->

Why does a crate fall when a stall doesn't?

![Three kinds of body: static stalls that never move, a kinematic character your code moves, and dynamic crates gravity moves](../../images/gd3-body-types.svg)

**StaticMeshActor stalls** never move: mobility Static, collision baked, the physics engine treats them as immovable facts. **The Character** is moved by its movement component — kinematic in spirit: code (and input) decides where it goes, and it collides its way there. **Simulated crates** are dynamic bodies: Chaos, Unreal's physics engine, works out their velocity, gravity, spinning and collisions every step; nobody tells them where to be.

The crate is the new kind. Everything about it is settings: simulate physics on, a mass, a surface with bounce and friction. Chaos does the rest, including sleeping — settled crates cost nothing until something touches them.

There are six crates, stacked near the place where Ada starts, and she can shove them by walking into them.

## Terms used in this lesson
<!-- bite: 1e4cb0c2-4a8e-4dd2-91a1-21b693582de9 -->

1. **Simulate Physics**: Simulate Physics is the StaticMeshComponent switch that makes the mesh a dynamic physics body instead of a placed prop. The component must also be **Movable**.
2. **Mass**: Mass (in kg here) is how much velocity change an impulse buys: $\Delta v = \dfrac{J}{m}$. Our crates are mass $1$.
3. **Physical Material**: A Physical Material asset sets surface behaviour shared by bodies using it: Friction (grip in sliding) and Restitution (bounciness, kept velocity on impact). Ours: friction $0.9$, restitution $0.25$.
4. **Impulse**: An impulse is an instant change of momentum. `AddImpulse` on the crate body changes its velocity by $\dfrac{J}{m}$ at once — Ada's shove.

## Step 1: make BP_Crate
<!-- bite: 5489e35d-1750-45c5-967e-12787d200a83 -->

Create a Material `M_Crate` (wood brown `92400E`, [[game-development/engines/unreal/02-your-first-level|lesson 02]]'s way, Roughness $0.9$ per [[game-development/engines/unreal/16-materials-and-lights|lesson 16]]) and a **Physical Material** asset `PM_Crate` (right-click → **Material → Physical Material**): **Friction** $0.9$, **Restitution** $0.25$.

Then a Blueprint Class with parent **Actor**, name it `BP_Crate`:

- `Body` (**StaticMeshComponent**): engine cube, scale $(0.8, 0.8, 0.8)$ — an 80 cm crate — material `M_Crate`, **Phys Material** slot `PM_Crate`.
- On `Body`: Mobility **Movable**; under Physics, tick **Simulate Physics**, tick **Override Mass** and set **Mass in Kg** $1$. Below **Collision**, leave the preset blocking (crates must collide with stalls, floor and Ada).
- `Trigger` (**BoxComponent**): extent $(48, 48, 48)$ — a shove-sensor a hand larger than the crate — collision **Overlap Pawn only**, overlap events on. It exists for Step 3.

**Done when** `BP_Crate` saves with a movable, physics-simulated body, physical material assigned, and a trigger box.

## Step 2: stack six crates by the spawn
<!-- bite: ff8815c5-aebf-42be-819c-b458e62eab37 -->

In `L_Market`, place six `BP_Crate` instances east of Ada's spawn $(-900, -700)$. Crate centres (80 cm cubes: resting centre height $40$, each layer one crate-height plus a hair above):

| Instance | Location $(x, y, z)$ |
|---|---|
| ground 1 | $(-600, -700, 40)$ |
| ground 2 | $(-510, -700, 40)$ |
| ground 3 | $(-555, -605, 40)$ |
| layer 2 | $(-600, -700, 121)$ |
| layer 2 | $(-510, -700, 121)$ |
| layer 3 | $(-555, -653, 202)$ |

Centres are 90 cm apart horizontally and 81 cm vertically — every pair clears the 80 cm crate size, so nothing spawns interpenetrating. Save and press **Play**: the stack tumbles, bounces its restitution's worth, and settles — the upper crates may slide off and come to rest on the ground, which is physics keeping score honestly.

**Done when** six crates settle beside the spawn, none exploded apart at start.

## Step 3: let Ada shove crates
<!-- bite: aa538d1d-ae83-411a-9040-c8b0f29e46f1 -->

A Character's movement component does not push dynamic bodies for you — it stops Ada at the crate, and there it ends. The shove is yours: on `BP_Crate`'s `Trigger`, handle **On Component Begin Overlap**:

1. Cast `Other Actor` to **Character**. (The template pawn is a Character; the cast is the generic test.)
2. Direction: crate location minus character location, zero its Z, **Normalize** it. (Away from Ada — the way the crate should go.)
3. On `Body`: **Add Impulse** with Impulse = direction × $250$, **bVelocity Change unticked**. 250 is in Unreal's impulse units (kg·cm/s): on a mass-1 crate that is a $250$ cm/s change — the worked example below.

Flattening the impulse ($z = 0$ on the direction) is deliberate: shoves roll crates along the floor, gravity does the vertical.

**Done when** `BP_Crate` compiles with the overlap shove, and walking into a settled crate in Play pushes it away at walking-plus speed.

## Worked example: impulse to velocity
<!-- bite: 760b9f86-4c9f-403d-b630-90892d51f1f5 -->

An impulse changes momentum, and momentum is mass times velocity, so the velocity change is the impulse divided by the mass.

**Formula:** $\Delta v = \dfrac{J}{m}$

**What we know:** impulse $J = 250$ (kg·cm/s, Unreal's units — i.e. 2.5 kg·m/s), crate mass $m = 1$ kg.

**What we want:** $\Delta v = ?$

$$\Delta v = \frac{250}{1} = 250 \text{ cm/s} = 2.5 \text{ m/s}$$

The same shove on a mass-2 crate gives $\frac{250}{2} = 125$ cm/s — half the speed, which is why heavy crates in a game want a bigger impulse or a mass tweak, not more walking-into-it. It is also why **Velocity Change** stays unticked on the node: ticked, every body — mass 1 or mass 20 — would leave at the impulse value as a pure velocity, and mass would mean nothing.

## Your project so far
<!-- bite: 902c4ee9-ba52-40fa-8307-acf613959a3f -->

```text
MarketMaze/
├── MarketMaze.uproject
├── market.txt
├── Config/
├── Source/
│   └── MarketMaze/
│       └── MarketBuilder.h/.cpp
└── Content/
    ├── Maps/
    │   └── L_Market           63 stalls, lights, template character spawn,
    │                          6 × BP_Crate instances by the spawn
    ├── Blueprints/
    │   └── BP_Crate           Actor: Body (simulated, mass 1, PM_Crate) + Trigger
    ├── Materials/
    │   └── M_StallA/B/C, M_AwningA/B/C, M_Ground, M_Crate
    └── PhysicalMaterials/
        └── PM_Crate           friction 0.9, restitution 0.25
```

Crates fall where they land. The goat in the next lesson has to *find* Ada through this same market — around stalls, down aisles — which is navigation, not physics.

## Common pitfalls
<!-- bite: f793a2a4-557b-44e5-a4c7-908f0833c132 -->

1. **Crates hang in the air, frozen.** Simulate Physics is unticked, or the body's Mobility is Static (static components cannot simulate). Both together: Mobility Movable **and** Simulate Physics on.
2. **Crates explode apart on spawn.** Two crates were placed overlapping (centre distance under 80 cm). The solver resolves interpenetration violently. Keep the lesson's gaps: 90 cm across, 81 cm up.
3. **Ada walks through crates, or through the shove.** The Trigger's collision is not Overlap Pawn (or overlap events are off), so Step 3 never fires. A character stopping at a crate with no push is the *expected* result without the trigger code — pushing is a game decision, not engine default.

## Check your understanding
<!-- bite: 34736f12-c612-4fe8-9c42-fee265a0de16 -->

Try each one before you open the answer.

1. <!-- q: mcq id="502a78df" -->
   A crate has mass 2 kg and Ada's shove applies impulse 250 (kg·cm/s). How much does its velocity change?

   - [x] 125 cm/s
   - [ ] 250 cm/s
   - [ ] 500 cm/s
   - [ ] 2.5 cm/s

   <details><summary>Answer</summary>

   $\Delta v = \dfrac{J}{m} = \dfrac{250}{2} = 125$ cm/s. The mass-1 crates move at the full 250 cm/s; mass divides, it does not add.

   </details>

2. <!-- q: mcq id="aa2e0c1d" -->
   Which assignment of body kinds is the market's?

   - [x] StaticMeshActor stalls, Character, simulated-physics crates
   - [ ] Character stalls, StaticMeshActor Ada, simulated crates
   - [ ] Simulated stalls, Character Ada, static crates
   - [ ] All three are simulated with different masses

   <details><summary>Answer</summary>

   Stalls never move (static), Ada moves only by her movement component (character), crates are moved by Chaos (simulated) — [[game-development/26-physics-engines|core lesson 26]]'s three kinds, all present in one level.

   </details>

3. <!-- q: open id="dea406ca" -->
   Why doesn't the template character push crates over by simply walking into them?

   <details><summary>Answer</summary>

   Model answer: because how hard to push is a game decision — a huge character, a light touch, a locked crate — and the engine cannot guess it. CharacterMovement reports the block; the Trigger plus AddImpulse in `BP_Crate` is the game's own answer, sized by the impulse maths above.

   </details>

## Before moving on
<!-- bite: 55dec5ba-41d8-44b9-b0fa-e4f6a577315d -->

You're done when the stack settles beside the spawn, a walk into a crate shoves it at about 250 cm/s, and you can say which body kind each thing in the market is and why.

**Next:** [[game-development/engines/unreal/18-goats-that-find-their-way|Goats That Find Their Way]]. Crates fall where they land; next the goat learns navigation — a nav mesh baked from the stalls, and an AI controller that paths it through the aisles.

## About this lesson
<!-- bite: 8208e4c8-867b-4539-88a9-85a774fa44ff -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so menu names may differ a little between versions. Chaos behaviour (bounce heights, settling) is emergent; the lesson asserts placement, mass and impulse maths, which are inputs, not outcomes.
- **Level:** intermediate. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
