---
id: 6d3faf4d-04f1-4e17-977c-5364ff841526
---

# Input and Running

**Running well means speeding up, holding a top speed, and braking.**

## Before you start
<!-- bite: 071d6712-c173-4066-a3e3-dbb26a9ea5e0 -->

You have [[game-development/engines/unreal/04-blueprints-and-cpp|lesson 04]]'s project: `BP_Ada` marching on its own, plus the demonstration `AAdaMover`. This lesson deletes the demonstration instance and grows `BP_Ada` up. [[game-development/03-frame-time-and-delta-time|Core lesson 03]] covered delta time; [[game-development/05-input-and-actions|Core lesson 05]] covered input as edges and levels.

After this lesson you will be able to:

- reparent a Blueprint to `Character` and size its capsule to Ada's $20 \times 28$ box;
- create an Enhanced Input action and mapping context, and make them the project's defaults;
- run with `Add Movement Input` at 220 cm/s, accelerating at 2000 cm/s² and braking at 2400 cm/s².

## What the engine does for us now
<!-- bite: ef6c1b03-9638-480f-8a99-1c3a41adf915 -->

`ACharacter` is Unreal's ready-made moving body: a capsule that collides, a `CharacterMovementComponent` that accelerates, brakes, falls and jumps, and a pawn wrapper controllers can possess. We do not write velocity or collision ourselves this time; we set the movement component's numbers (the same numbers every build uses) and feed it a direction.

Enhanced Input is the input system that replaced the legacy key-event nodes. You make **actions** ("move", "jump") with a value type, then a **mapping context** that binds keys to those actions. Game code listens to actions, never to raw keys — so rebinding a key later touches one asset, not every script.

What's left for us is to wire the A and D keys to those actions.

## Terms used in this lesson
<!-- bite: 93f95b0a-0350-4ead-8660-5d3b73abb128 -->

1. **Character**: A Character is a Pawn with a capsule body and a movement component built in. It is the class every walking, running, jumping game body uses.
2. **CapsuleComponent**: The capsule is the character's collision body: a cylinder with round ends. Ours is radius 10 cm, half-height 14 cm — a $20 \times 28$ box, like Ada's other builds.
3. **CharacterMovementComponent**: The movement component integrates velocity, acceleration, braking, gravity and ground detection for a Character. Its settings — Max Walk Speed, Max Acceleration, Braking Deceleration — are Ada's feel.
4. **Input Action**: An Input Action is a named, typed input: `IA_Move` here is a one-axis float, "how far right, from $-1$ to $+1$".
5. **Mapping Context**: A Mapping Context is the table that says which physical keys produce which actions. A/D and the arrow keys all feed `IA_Move`.

## Step 1: BP_Ada becomes a Character
<!-- bite: d63d602c-1c06-481d-957b-b3359304cb87 -->

1. Delete the `AdaMover` instance from the level (the C++ class stays in the project for later lessons; the loose demonstration is over).
2. Right-click `BP_Ada` → **Blueprint Actions → Reparent Blueprint** → choose **Character**. Compile.
3. Open `BP_Ada`. The Components panel now shows `CapsuleComponent` (root), `ArrowComponent`, `CharacterMovementComponent`, `Mesh` and our `Body`.
4. Select `CapsuleComponent` in Details: **Capsule Radius** $10$, **Capsule Half Height** $14$.
5. Delete `Body`'s old Tick movement later in Step 4. For now set `Body`'s relative **Location** to $(0, 0, 0)$ so the cube is centred in the capsule, and leave the built-in `Mesh` empty — an unassigned skeletal mesh draws nothing.

The capsule now *is* Ada's $20 \times 28$ box: 10 cm each side of centre, 14 cm above and below it.

**Done when** `BP_Ada`'s parent class reads **Character** and its capsule measures $20 \times 28$.

## Step 2: the movement numbers
<!-- bite: bb549f24-d967-4737-a6aa-6b93c503fd8f -->

Select `CharacterMovementComponent` in `BP_Ada` and set:

- **Max Walk Speed** $220$
- **Max Acceleration** $2000$
- **Braking Deceleration** $2400$
- **Orient Rotation to Movement**: unticked (Ada's sprite flips in [[game-development/engines/unreal/09-flipbooks-and-animation|lesson 09]]; the actor must not yaw around into the depth axis)
- **Use Controller Rotation Yaw**: unticked (nothing steers her facing yet)

These are the shared numbers: top speed 220 cm/s, acceleration 2000 cm/s², stopping decel 2400 cm/s². Check the source build's [[game-development/engines/unreal/04-blueprints-and-cpp|lesson 04]] for the same figures in pixels.

**Done when** the movement component shows the three numbers and both rotation options unticked.

## Step 3: IA_Move and IMC_Rooftop
<!-- bite: a353f129-d4a8-42c8-83d5-cc60fd30dfac -->

1. In the Content Browser create a folder `Input`. Right-click → **Input → Input Action**, name it `IA_Move`. In Details set **Value Type** to **Axis1D**.
2. Right-click → **Input → Input Mapping Context**, name it `IMC_Rooftop`. Open it and add mappings to `IA_Move`:
   - **D** and **Right Arrow**: plain. Each pushes the axis to $+1$.
   - **A** and **Left Arrow**: select the mapping row → **Modifiers → Add Modifier → Negate**. Each pushes the axis to $-1$.
3. Make it the project's default: **Edit → Project Settings → Input → Default Mapping Contexts**, add `IMC_Rooftop`. Unreal registers a project's default mapping contexts for the local player automatically at start-up, with no code.

**Done when** `IA_Move` is Axis1D, `IMC_Rooftop` maps D/Right to $+1$ and A/Left (Negate) to $-1$, and the project settings list it as a default context.

## Step 4: wire the keys, delete the marching
<!-- bite: 796441c2-f688-4aed-91ec-fe50f21f0719 -->

In `BP_Ada`'s Event Graph:

1. Delete the lesson-03 `Tick → Add Actor World Offset` chain. The movement component moves her now; two movers fighting is the bug this step exists to prevent.
2. Add an **IA_Move** input event node (from the action). Use its **Triggered** pin.
3. From **Triggered**: get the action's value (the node's **Value** pin, a float $-1$ to $1$) into a **Make Vector** node's X (Y and Z stay $0$), then into **Add Movement Input** with **Target** = self.

Read as a sentence: *while the move axis is held, push the character along $+x$ by that much.* On release the axis reads $0$, no input is pushed, and Braking Deceleration stops her.

4. Compile, save, and fix Ada's instance in the level: her capsule centre belongs at $(48, 0, 110)$, feet at $z = 96$.

**Done when** the graph has the `IA_Move` Triggered → Make Vector → Add Movement Input chain and the old Tick march is gone.

## Step 5: a floor to run on
<!-- bite: d065a238-ae1c-4912-b60d-cce5b68f78c4 -->

Ada has gravity (the movement component applies it by default) but nothing to land on. Add [[game-development/engines/unreal/06-jumping-that-feels-good|lesson 06]]'s temporary floor, in the open, to delete next lesson:

1. Add a **Cube** actor to the level, name it `TestFloor`.
2. **Location** $(640, 0, 88)$, **Scale** $(12.8, 0.2, 0.16)$ — a slab 1280 cm wide whose top sits at $z = 88 + 8 = 96$, exactly under Ada's feet.

Save and press **Play**. Hold D: Ada accelerates right and runs the slab's length. Hold A: she stops and runs back. Let go: braking halts her in a few frames. She falls to the slab and stays there.

**Done when** A/D and the arrows run and stop her on the test floor, at full speed within about a tenth of a second.

## Worked example: reaching full speed
<!-- bite: 34336669-9628-4ff2-9b5b-79ea46a03ad8 -->

Acceleration is speed gained per second, so the time to reach full speed is the speed change divided by the acceleration.

**Formula:** time to full speed $= \dfrac{\text{top speed}}{\text{acceleration}}$

**What we know:** top speed $= 220$ cm/s, acceleration $= 2000$ cm/s².

**What we want:** time to full speed $= ?$

**Put in the values:**

$$\frac{220}{2000} = 0.11 \text{ s}$$

At 60 ticks a second the movement component adds roughly $2000 \times \frac{1}{60} \approx 33$ cm/s each tick, so Ada is at full speed after about 7 ticks — fast, but not instant, which is what stops her feeling like a light switch.

![Velocity climbing from 0 to the 220 cap by about 33 each tick, flattening at full speed](../../images/gd-run-speed.svg)

## Your project so far
<!-- bite: 36ffab91-bd2a-47a5-917c-f4558fd30060 -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── Config/                  settings, including the Paper2D plugin and
│                            the default mapping context IMC_Rooftop
├── Source/
│   └── RooftopRunner/
│       ├── AdaMover.h/.cpp    lesson 04's C++ demonstration (unused in play)
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, TestFloor, BP_Ada (Character), CameraActor
    ├── Blueprints/
    │   └── BP_Ada             Character: capsule 20 × 28, Body cube, IA_Move running
    ├── Input/
    │   ├── IA_Move            Input Action, Axis1D
    │   └── IMC_Rooftop        Input Mapping Context, A/D + arrows → IA_Move
    └── Materials/             M_Sky (57A6FF), M_Ada (2B6CB0)
```

Ada runs and stops on a slab. She cannot jump yet — next lesson turns the movement component's gravity and JumpZVelocity up to the shared feel, and adds the forgiving timers.

## Common pitfalls
<!-- bite: e9b823b4-71f7-43c0-9cdd-a8c2588a673d -->

1. **Keys do nothing, and Play shows a grey void.** Either the mapping context is not the project's default, or the player pawn spawned is not `BP_Ada`. The level's World Settings has no GameMode override, so Unreal spawns the default pawn — set **GameMode Override** to a GameMode whose Default Pawn is `BP_Ada`, or place the `BP_Ada` instance and tick its **Auto Possess Player → Player 0** in Details. Use the tick; it is this lesson's intended route.
2. **A runs right.** The **Negate** modifier is on D instead of A (or on neither). The axis must read $-1$ for A/Left and $+1$ for D/Right.
3. **Ada turns to face the depth axis when she runs left.** **Orient Rotation to Movement** is still ticked, so the movement component yaws the whole actor to face travel direction — in a side view that spins her around the $z$ axis into the screen. Untick it (Step 2); the sprite flips in [[game-development/engines/unreal/09-flipbooks-and-animation|lesson 09]].

## Check your understanding
<!-- bite: fd730c01-405d-4d76-87d5-23e8f0b7de10 -->

Try each one before you open the answer.

1. <!-- q: mcq id="70112dc1" -->
   Max Walk Speed is 220 and Max Acceleration is 2000. How long does Ada take to reach full speed from a standstill?

   - [x] 0.11 s
   - [ ] 220 s
   - [ ] 1 s
   - [ ] 2000 s

   <details><summary>Answer</summary>

   Time $= \dfrac{220}{2000} = 0.11$ s. Acceleration divides into the speed change; the top speed is the numerator, never the answer by itself.

   </details>

2. <!-- q: mcq id="8bc78e39" -->
   Why is `BP_Ada` reparented to `Character` instead of staying an `Actor` with a Tick that moves it?

   - [x] Character gives her a colliding capsule and a movement component that accelerates, brakes, falls and detects the ground
   - [ ] Characters render sprites faster than Actors
   - [ ] Actors cannot move in Tick
   - [ ] Only Characters can receive input

   <details><summary>Answer</summary>

   The movement component is the point: velocity, acceleration, braking and floor detection come free and consistent. A hand-rolled Tick move has no collision body, so Ada would pass through the floor and ignore it next lesson.

   </details>

3. <!-- q: open id="fae28e3c" -->
   The player holds D, then releases it. In your own words, which two things happen in sequence, and which setting causes the second?

   <details><summary>Answer</summary>

   Model answer: holding D pushes $+1$ along $x$ every frame, so Max Acceleration climbs her velocity to the 220 cap. On release the axis reads $0$ and no movement input is pushed; Braking Deceleration ($2400$ cm/s²) then bleeds her velocity to zero — in about $220 \div 2400 \approx 0.09$ s.

   </details>

## Before moving on
<!-- bite: e4f1ed14-65ca-4cf1-9b49-36d9eecb9c40 -->

You're done when Ada accelerates, stops quickly on release, and you can time full speed at about 0.11 s from the numbers above.

**Next:** [[game-development/engines/unreal/06-jumping-that-feels-good|Jumping That Feels Good]]. Running works; now gravity at the shared weight, the jump itself, and the three small kindnesses that make it feel right.

## About this lesson
<!-- bite: 1b78ba57-802c-476e-9b50-e69d506f96f1 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
