---
id: 89b6c181-cb3f-4bcc-94cc-25aaff67ec65
---

# GameObjects, Components and the Game Loop

**In Unity, anything a game needs more than one of becomes a prefab.**

## Before you start
<!-- bite: b02d3caf-76e4-437f-b1d9-d058331d2693 -->

You have [[game-development/engines/unity/02-your-first-scene|lesson 02]]'s project: `Main.unity` with the sky-blue camera and `Ada` standing in the lower left, printing her message on Play.

After this lesson you will be able to:

- create a prefab, save it, and instance it into a scene;
- say what `Update` and `FixedUpdate` are each for;
- move an object by `speed × deltaTime` and predict how far it goes.

## What changes when Ada is her own prefab
<!-- bite: 013d3161-6cf3-4f0f-b2da-f6e277dc8ab6 -->

In [[game-development/engines/unity/02-your-first-scene|lesson 02]] Ada was one GameObject inside `Main.unity`. That works for exactly one Ada. The moment a game needs three goats, an Ada buried in the level scene means copying that object three times and fixing bugs three times.

A prefab of her own fixes that. `Player.prefab` holds the `Player` root and its `Body` child. The main scene does not hold a copy; it holds an **instance** — a live copy placed in the scene, pointing back at `Player.prefab`. Change the prefab once and every instance changes. Place the prefab again and you get a second Ada for free.

![The game loop: read input, update the world, draw, then go round again, about 60 times a second](../../images/gd-game-loop.svg)

Unity runs that loop for you, in two flavours. `Update()` runs once per rendered frame — as fast as the monitor draws, 60, 144 or whatever the screen does. `FixedUpdate()` runs on a **fixed timestep** you set in Project Settings → Time (*Fixed Timestep*), the physics rate. Bodies that collide with the world belong in the fixed step, so their movement steps are always the same size. That is the fixed timestep from [[game-development/04-the-fixed-timestep|core lesson 04]], built into the engine.

One deliberate deviation from Unity's default: its Fixed Timestep ships at 0.02 s (50 steps a second), but every build of this game in this vault steps at 60 Hz so the jump numbers compare across engines. Step 2 sets it to $1/60$ s.

So Ada becomes a `Player` root with a drawn child, placed in the main scene and moved every physics step. The goat, the puff-puff and the flag will each be their own prefab too, so take this one slowly.

## Terms used in this lesson
<!-- bite: 1ea79e93-f34f-404f-945a-22b31e2ce1d6 -->

1. **Prefab**: A prefab is a saved GameObject (with its children and components) that scenes instance. It is Unity's scene-instance idea from [[game-development/engines/index|the engines comparison]]: one definition, many placed copies.
2. **Instance**: An instance is a prefab placed in a scene. It still points at its prefab file, so edits to the prefab appear in every instance, while per-instance overrides (like its position) stay its own.
3. **Delta time**: Delta time is the time in seconds since the last call — `Time.fixedDeltaTime` in `FixedUpdate`, `Time.deltaTime` in `Update`. Multiplying speed by delta turns "units per second" into "units this step", so movement is the same speed on every screen.
4. **Transform**: The Transform is the component every GameObject has: position, rotation and scale in the scene. A child's Transform is relative to its parent's, which is why `Body` can sit at $(0,0)$ under `Player` and still follow her everywhere.

## Step 1: make the Player prefab
<!-- bite: 11336447-fcce-4146-9c49-47e0858548c7 -->

1. In the Hierarchy, create an empty GameObject and rename it `Player`. Create a child GameObject under it, rename it `Body`, and add a **SpriteRenderer** to `Body`. Leave Body's Transform at $(0,0,0)$: the sprite's pivot is its centre, so the drawing is centred on the Player's origin already.
2. Create a folder `Assets/Prefabs`, then drag the `Player` GameObject from the Hierarchy into that folder. Unity writes `Player.prefab` and turns the scene copy into an instance of it (its name goes bold-blue in the Hierarchy).

The prefab's root position is her **centre** — remember that, because every position from here on is her centre, not a corner. Nothing is drawn yet: the sprite comes from the script in Step 2, because we have no sprite asset until [[game-development/engines/unity/08-sprites-and-animation|lesson 08]]. (In a shipped game you would assign a sprite asset in the Inspector; building one in code keeps this subject's assets readable in one place, the same reason the Godot build constructs its TileSet in code.)

**Done when** `Assets/Prefabs/Player.prefab` exists and opening it (double-click) shows `Player` with its `Body` child.

## Step 2: move Ada in the fixed step
<!-- bite: 62e351cb-46e1-4a2c-aa29-92457bf4ebf8 -->

First, the shared 60 Hz physics rate: **Project Settings → Time → Fixed Timestep**, set to `0.016667` (type it in; seconds). Unity's 0.02 default would run every stepped number in this course at 50 Hz instead of 60.

Attach a script to the `Player` root — **Add Component → New script**, name it `PlayerController` — and replace the file with:

```csharp
using UnityEngine;

public class PlayerController : MonoBehaviour
{
    const float Speed = 2.2f;   // units per second (220 px/s at 100 px per unit)

    void Awake()
    {
        var texture = new Texture2D(20, 28);
        var pixels = new Color32[20 * 28];
        for (int i = 0; i < pixels.Length; i++)
            pixels[i] = new Color32(43, 108, 176, 255);
        texture.SetPixels32(pixels);
        texture.Apply();
        var sprite = Sprite.Create(texture, new Rect(0, 0, 20, 28),
            new Vector2(0.5f, 0.5f), 100f);
        GetComponentInChildren<SpriteRenderer>().sprite = sprite;
    }

    void FixedUpdate()
    {
        transform.position += Vector3.right * Speed * Time.fixedDeltaTime;
    }
}
```

`transform.position += Vector3.right * Speed * Time.fixedDeltaTime` moves the centre rightwards by speed × delta this step: 2.2 units per second, whatever the step rate. The placeholder sprite code is [[game-development/engines/unity/02-your-first-scene|lesson 02]]'s, moved into `Awake()` so the prefab carries her drawing with it; [[game-development/engines/unity/08-sprites-and-animation|lesson 08]] deletes it when the Animator arrives. She has no collider yet — the editor will not warn, because nothing here pretends to collide; `position +=` just moves.

**Done when** `PlayerController.cs` compiles with no errors in the Console.

## Worked example: how far per step
<!-- bite: d5a2f624-53be-4e6c-8d6e-54ade6136854 -->

The distance moved in one fixed step is the speed times the step's length.

**Formula:** distance per step $= \text{speed} \times \Delta t$

**What we know:** speed $= 2.2$ units/s. The fixed step runs 60 times a second, so $\Delta t = \frac{1}{60}$ s.

**What we want:** distance per step $= ?$

**Put in the values:**

$$2.2 \times \frac{1}{60} = 0.0367 \text{ units per step}$$

In one second, 60 steps × 0.0367 = **2.2 units** — the speed we asked for, on any monitor. Crossing the 6.4-unit-wide view takes $6.4 \div 2.2 = 2.91$ s.

## Step 3: instance Player in Main
<!-- bite: 059a8da4-d58a-47a9-b25a-803fd2dd0a4f -->

1. Open `Main.unity`. Delete the old `Ada` GameObject, and delete `HelloAda.cs` from the Project panel (right-click → Delete) — its job is done.
2. Drag `Player.prefab` from `Assets/Prefabs` into the Scene view. An instance appears at the centre.
3. Select the instance in the Hierarchy and set its **Position** to $(0.48,\ 1.10,\ 0)$ in the Inspector.

$(0.48,\ 1.10)$ is Ada's centre, exactly where [[game-development/engines/unity/02-your-first-scene|lesson 02]] put her. Save the scene, then press **Play**.

**Done when** Ada walks steadily right and leaves the right edge of the screen after about 3 seconds.

## Your project so far
<!-- bite: 062c916c-91f8-42d8-bb3a-7c4073667f23 -->

```text
rooftop-runner/
├── Assets/Scenes/Main.unity
│   ├── Main Camera (Solid Color sky, Size 1.76, at 3.2, 1.76)
│   └── Player (instance of Player.prefab, at 0.48, 1.10)
├── Assets/Prefabs/Player.prefab
│   └── Body (SpriteRenderer, sprite built in Awake)
└── Assets/PlayerController.cs   walks right at 2.2 units/s in FixedUpdate
```

## Common pitfalls
<!-- bite: 4d4305a9-35e3-4acb-b526-0f84b8f71eb3 -->

1. **Moving the body in `Update`.** The script works and the speed is right, but anything that must collide belongs in the fixed step: `Update` runs at the monitor's rate, so the body would be shoved between physics steps and collide badly once shapes exist. Rule of the course, and the most common Unity beginner bug: physics in `FixedUpdate`, never in `Update` → [[game-development/engines/unity/index|Unity model]].
2. **Ada half off-screen at the bottom left.** The instance kept the prefab's own position $(0,0)$, which is her centre at the world origin — half of her sticks out of the corner. Instances get their position from the scene that holds them; set it there.
3. **Two Adas.** The old `Ada` GameObject was not deleted, so the old box stands still while the new Ada walks away from it.

## Check your understanding
<!-- bite: 8e2401fb-3988-4f51-ac7a-5da86a37d863 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2efc79cd" -->
   `Speed` is 2.2 and `FixedUpdate` runs 60 times a second. How far does Ada move in one step?

   - [x] 0.0367 units
   - [ ] 2.2 units
   - [ ] 0.27 units
   - [ ] 60 units

   <details><summary>Answer</summary>

   Distance per step $= \text{speed} \times \Delta t = 2.2 \times \frac{1}{60} = 0.0367$ units. After 60 steps she has moved 2.2 units, one second's worth.

   </details>

2. <!-- q: mcq id="396a54f9" -->
   Code that moves a physics body belongs in which function?

   - [x] `FixedUpdate()`
   - [ ] `Start()`
   - [ ] `Update()`
   - [ ] `Awake()`

   <details><summary>Answer</summary>

   `FixedUpdate()` runs at the fixed timestep the physics engine uses, so movement steps match collision steps exactly. `Update()` runs per rendered frame at the monitor's rate, and `Start()`/`Awake()` run once.

   </details>

3. <!-- q: open id="7bae1893" -->
   Why make Ada a prefab of her own (`Player.prefab`) instead of keeping her GameObject inside `Main.unity`?

   <details><summary>Answer</summary>

   Model answer: the main scene then holds an instance pointing at `Player.prefab`, so Ada's GameObjects and script live in one place — fix her once and every instance is fixed, and a second Ada is one drag, not a copy-paste of a subtree. It also keeps the level scene small: Main holds the camera and a Player, not Ada's insides.

   </details>

## Before moving on
<!-- bite: eee0d0fa-14e1-4e0b-bf59-581f5028875a -->

You're done when Play walks Ada off the right edge in about 3 seconds, and you can say which of `Update` and `FixedUpdate` you would use for a camera-shake effect and why.

**Next:** [[game-development/engines/unity/04-input-and-running|Input and Running]]. Ada walks by herself; next she needs a collider, keys that steer her, and a Rigidbody2D instead of nudging `position`.

## About this lesson
<!-- bite: f04c605b-093a-47f0-9b2a-9f6ab2b41680 -->

- **Not run yet:** written from memory of Unity 6 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
