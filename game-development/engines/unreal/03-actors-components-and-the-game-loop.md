---
id: 0173dd7e-5832-4fbc-b579-6a509f73e2ee
---

# Actors, Components and the Game Loop

**An Actor is built from parts, and each part does one job.**

## Before you start
<!-- bite: 4aec35d0-fe78-4917-a2ed-fd0607db60c1 -->

You have [[game-development/engines/unreal/02-your-first-level|lesson 02]]'s project: `L_RooftopRunner` with the sky cube, Ada's loose cube and the Level Blueprint printing at start.

After this lesson you will be able to:

- explain what an Actor and a Component are, and why Ada needs both a mesh component and a moving pawn later;
- create a Blueprint Actor, add a `StaticMeshComponent`, and place instances of it;
- move an Actor in `Tick` using `DeltaTime`, and say how far it moves per frame.

## What changes when Ada is her own Actor
<!-- bite: c9391768-814b-41c7-832c-b1ad2d6c999f -->

The parts are called **Components**: a mesh to draw, a body to move, a script to behave. Here the loose cube from [[game-development/engines/unreal/02-your-first-level|lesson 02]] becomes `BP_Ada`, a Blueprint Actor with a mesh component.

A loose cube in the level is one-off: its settings live in the level, and copying it copies data, not behaviour. A Blueprint Actor is a *class*: save the behaviour once, place as many instances as you like, and every instance runs the same script.

![The game loop: read input, update the world, draw, then go round again, about 60 times a second](../../images/gd-game-loop.svg)

Unreal runs the same loop as every engine — input, update, draw, repeat — and `Tick` is your hook into the update half. `Tick` runs once per rendered frame and is handed `DeltaTime`, the seconds since the last frame. That number is the whole secret of frame-rate-independent movement: a speed in cm/s becomes a distance by multiplying by `DeltaTime`, so Ada crosses the level in the same time at 30 fps or 120 fps.

## Terms used in this lesson
<!-- bite: 8b6ef4ac-b4c4-4598-bb9d-f1ae40e5c69b -->

1. **Actor**: An Actor is anything that can exist in a level — a mesh, a camera, a character. Every Actor has a location, a rotation, and a list of components.
2. **Component**: A Component is a part attached to an Actor that does one job: a `StaticMeshComponent` draws a mesh, a `CameraComponent` is a viewpoint. Actors are assembled from components, not built as one blob.
3. **Root Component**: Every Actor has one root component. The Actor's location *is* the root component's location, and other components hang off it.
4. **Blueprint**: A Blueprint is a visual script asset: a class you build by wiring nodes. A Blueprint Actor lets you place instances of your own class in levels.
5. **Tick**: Tick is the per-frame function Unreal calls on Actors that ask for it. It receives `DeltaTime`, the seconds since the previous frame.
6. **DeltaTime**: DeltaTime is the frame's duration in seconds, passed to Tick so movement can be written as speed × time instead of distance per frame.

## Step 1: make BP_Ada
<!-- bite: 80f24eb7-fafe-492b-9c15-64bda06372c7 -->

1. In the Content Browser, right-click → **Blueprint Class**, choose **Actor** as the parent, name it `BP_Ada`.
2. Open it. In the **Components** panel click **Add → Static Mesh Component**. Name it `Body`.
3. Select `Body`. In Details: **Static Mesh** → the engine cube (`/Engine/BasicShapes/Cube`), **Material** → `M_Ada`, **Scale** $(0.2, 0.2, 0.28)$, and under Mobility set **Movable** (a Static mobility component refuses to move at runtime).
4. Compile and save.

`BP_Ada` is now a class: an Actor whose root is empty and whose `Body` draws Ada's $20 \times 28$ box 20 cm deep.

**Done when** `BP_Ada` saves with a `Body` component showing the blue cube in its preview.

## Step 2: print once, then move every frame
<!-- bite: 64be8219-9fee-4996-ad71-f2a78f465e7e -->

In `BP_Ada`'s **Event Graph** (the loose Level Blueprint script from [[game-development/engines/unreal/02-your-first-level|lesson 02]] is deleted in Step 3):

1. From **Event BeginPlay**, add **Print String** with `Ada is on the roof.` — the same message, now owned by Ada herself.
2. From **Event Tick** (its pin gives you `DeltaTime`), build this chain:
   - **Get Actor Location** → break it apart, or use **Add Actor World Offset** with the offset vector $(220 \times \text{DeltaTime}, 0, 0)$. Make the multiply with a **Multiply** node: constant `220`, times the Tick's `DeltaTime` pin.
3. Compile.

Read it as a sentence: *every frame, move the Actor right by speed × time.* At full speed Ada crosses the 1280 cm level in about $1280 \div 220 \approx 5.8$ s.

**Done when** `BP_Ada` compiles with the print in `BeginPlay` and the `220 × DeltaTime` move in `Tick`.

## Worked example: how far per tick
<!-- bite: e85345cf-455f-4308-b48d-811d30d8dfdf -->

Movement in Tick is speed times the frame's duration.

**Formula:** distance this tick $= \text{speed} \times \Delta t$

**What we know:** speed $= 220$ cm/s, frame time $\Delta t = \frac{1}{60}$ s (60 frames a second).

**What we want:** distance this tick $= ?$

**Put in the values:**

$$220 \times \frac{1}{60} = 3.67 \text{ cm}$$

Each tick moves Ada 3.67 cm right. Sixty ticks move her $60 \times 3.67 = 220$ cm — exactly one second at 220 cm/s, whatever the frame rate. That is why `DeltaTime` is multiplied in and a bare `+3.67` never is: at 30 fps the bare version would move her half as far in a second.


## Step 3: place BP_Ada, remove the loose cube
<!-- bite: 92612087-28fc-491a-b54e-617c65c639b6 -->

1. In `L_RooftopRunner`, delete the loose `Ada` cube from [[game-development/engines/unreal/02-your-first-level|lesson 02]].
2. Drag `BP_Ada` from the Content Browser into the viewport, drop it at $(48, 0, 110)$ — type the location in Details, where the cube stood.
3. Open the **Level Blueprint** and delete the `BeginPlay → Print String` chain (Ada prints for herself now). Leave the Level Blueprint empty.
4. Save and press **Play**.

Ada marches right across the sky at 220 cm/s and off the level's right edge, printing once at start.

**Done when** Play shows the sky, BP_Ada walking right at a steady pace, and one `Ada is on the roof.` line in the Output Log.

## Your project so far
<!-- bite: 976c8e0d-6113-4fa6-92e9-8646b05ac027 -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── Config/                  settings, including the Paper2D plugin
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, BP_Ada instance, CameraActor
    ├── Blueprints/
    │   └── BP_Ada             Actor: Body (StaticMeshComponent, cube, M_Ada)
    └── Materials/             M_Sky (57A6FF), M_Ada (2B6CB0)
```

Ada moves, but she moves whether you are there or not, and she has no body the world can push on. Next lesson writes this same behaviour in C++ to see what the two ways of programming buy you; the lesson after that gives Ada keys and a character body.

## Common pitfalls
<!-- bite: a2fc6f7b-35c9-4938-95ab-728ef9ac9f2d -->

1. **Ada does not move, but Tick runs.** `Body`'s Mobility is still **Static**. Static components are baked for performance and ignore runtime movement. Set it to **Movable**.
2. **Ada moves twice as fast on a 120 Hz screen.** The offset is a bare `3.67` (or worse, `220`) with no `DeltaTime` multiply. Speed means cm *per second*; only `× DeltaTime` turns it into cm per frame.
3. **Two `Ada is on the roof.` lines.** The Level Blueprint chain from [[game-development/engines/unreal/02-your-first-level|lesson 02]] was never deleted, so both scripts print. Ada's own `BeginPlay` is the one that stays.

## Check your understanding
<!-- bite: 6467b0c5-0ab9-4511-95c3-305bce8f95b7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6856cbf4" -->
   `BP_Ada`'s Tick moves the Actor by $220 \times \text{DeltaTime}$ cm. At 30 frames a second, how far does Ada move in one second?

   - [x] 220 cm
   - [ ] 110 cm
   - [ ] 440 cm
   - [ ] 3.67 cm

   <details><summary>Answer</summary>

   Each tick at 30 fps lasts $\frac{1}{30}$ s and moves her $220 \times \frac{1}{30} = 7.33$ cm; thirty ticks give $220$ cm. The `DeltaTime` multiply is what makes the per-second distance frame-rate independent.

   </details>

2. <!-- q: mcq id="04392854" -->
   What is the difference between an Actor and a Component in Unreal?

   - [x] An Actor is the placeable thing in the level; Components are the parts attached to it that draw, move or collide
   - [ ] An Actor is the script; a Component is the level file
   - [ ] They are two words for the same thing
   - [ ] A Component can exist in a level without an Actor

   <details><summary>Answer</summary>

   Actors live in levels and own components. `BP_Ada` is the Actor; its `Body` StaticMeshComponent is the part that draws the cube. Components cannot float in a level on their own — they belong to an Actor.

   </details>

3. <!-- q: open id="887383e1" -->
   Tick receives `DeltaTime`. In your own words, why does multiplying speed by `DeltaTime` — instead of adding a fixed distance per frame — make Ada move at the same real-world speed on a slow and a fast screen?

   <details><summary>Answer</summary>

   Model answer: `DeltaTime` is how long this frame lasts. On a slow screen each frame lasts longer, so speed × `DeltaTime` moves Ada further per frame; on a fast screen frames are shorter and each move is smaller. Distance per second stays speed × time = the same either way, while a fixed per-frame step would run twice as fast at twice the frame rate.

   </details>

## Before moving on
<!-- bite: d3439a5b-32aa-45fa-8b63-9277d80ea281 -->

You're done when BP_Ada walks right at 220 cm/s, prints once, and you can compute her per-tick distance at any frame rate.

**Next:** [[game-development/engines/unreal/04-blueprints-and-cpp|Blueprints and C++]]. Ada walks the same way in both languages; next we write her movement twice — once as Blueprint nodes, once as C++ — and decide when each belongs.

## About this lesson
<!-- bite: b7c2fc23-98c3-4c5b-bf4a-993fa223ba59 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
