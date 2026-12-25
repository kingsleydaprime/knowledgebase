---
id: 00222bf9-51fd-497e-af67-2506a8907e9e
---

# Input and Running

**Holding a key tells Ada which way to go, and your code decides how fast.**

## Before you start
<!-- bite: 293f2cc1-eaae-4d1d-b86f-fad6cd0b0779 -->

You have [[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|lesson 03]]'s project: `Player` walks right at 2.2 units/s by nudging `position` in `FixedUpdate`, with no collider and nothing to collide with.

After this lesson you will be able to:

- give a GameObject a `BoxCollider2D` the size of its drawing and a `Rigidbody2D` to move it;
- define named actions in the Input System package and read them without raw keycodes;
- run with acceleration and stopping, setting `linearVelocity` in `FixedUpdate`.

## What the engine does for us now
<!-- bite: 51ec7b91-7384-4c7a-b726-a5a7b8412c9c -->

[[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|Lesson 03]] moved Ada with `position += ...`. That teleports her a few hundredths of a unit every step, and nothing checks what she lands on. It was fine with no walls and no level.

Now she gains the two things every Unity character has: a **collider** (the rectangle the physics engine collides with — the same 20 × 28 box idea as [[game-development/08-collision-detection|core lesson 08]], here 0.2 × 0.28 units) and a **Rigidbody2D**, the body the physics engine moves for you. You set the velocity you want each step; the engine sweeps the shape, stops it at collisions, slides it along surfaces, and reports what it hit. That sliding is [[game-development/09-collision-response|core lesson 09]] done for us.

Keys stop being raw keycodes too. The **Input System** package turns physical keys into named **actions** — `move_left` can mean the A key today and a gamepad stick tomorrow, and the code never changes. That is [[game-development/05-input-and-actions|core lesson 05]]: keys into actions. These lessons build the actions in code rather than as an `.inputactions` asset in the editor, for the same reason as [[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|lesson 03]]'s sprite: the layout is then readable text in one file, and diffable in git. The editor asset is the same actions drawn as a tree; everything after this lesson reads actions identically either way.

What's left for your code is the decisions. Hold right and Ada speeds up to her running speed; let go and she slows to a stop.

## Terms used in this lesson
<!-- bite: 118475a9-514e-4bcd-97c9-c594fd1d6b32 -->

1. **Collider2D**: A collider is the geometry the physics engine tests for this body. `BoxCollider2D` holds a size — here 0.2 × 0.28, exactly Ada's drawn size — and centred on the GameObject, like her sprite.
2. **Rigidbody2D**: A Rigidbody2D is the physics body attached to the same GameObject. Unity moves it from its velocity; Gravity Scale 0 here switches off the engine's gravity because [[game-development/engines/unity/05-jumping-that-feels-good|lesson 05]] applies this course's tuned gravity itself.
3. **Action**: An action is a named input in the Input System, like `move_left`. Bindings (keys) attach to actions; code asks about actions, never about raw keycodes.
4. **linearVelocity**: `linearVelocity` is `Rigidbody2D`'s velocity in units per second (Unity 6 renamed `velocity` to `linearVelocity`; the old name still works but warns). You set the velocity you want each fixed step; the engine works out the movement and collisions.

## Step 1: give Ada a collider and a rigidbody
<!-- bite: 931b00f0-0755-4337-b3ca-9dab64ab77fd -->

Open `Player.prefab` (double-click it in the Project panel) and select the `Player` root:

1. **Add Component → Box Collider 2D**. Set **Size** to $(0.2,\ 0.28)$. Its Offset stays $(0,0)$ — centred, like `Body`.
2. **Add Component → Rigidbody 2D**, and set:
   - **Body Type**: Dynamic (the default);
   - **Gravity Scale**: $0$ — [[game-development/engines/unity/05-jumping-that-feels-good|lesson 05]] adds this course's gravity by hand, not Unity's default 9.81;
   - **Constraints**: tick **Freeze Rotation → Z**, so she can never tip over;
   - **Collision Detection**: Continuous (at these speeds Discrete would do, but tunnelling through a thin floor is the classic beginner bug, and Continuous is the habit).

The green outline in the Scene view is Ada's collision box, exactly over her blue body.

**Done when** the prefab's Player root shows both components, and saving returns you to `Main.unity` with the warning-free prefab (uninflated: instances update everywhere).

## Step 2: define the actions
<!-- bite: d5255f29-7456-4f57-9202-a40372c27366 -->

The Universal 2D template ships with the **Input System** package installed — check **Window → Package Manager → Unity Registry** lists `Input System` as installed; if not, install the latest 1.x there. (If a dialog asks about restarting to switch the active input handler, accept: this course uses the new Input System throughout, never the legacy Input Manager.)

The actions themselves are created in Step 3's code, part of `PlayerController`: one `InputActionType.Button` for `move_left` (bindings `<Keyboard>/a` and `<Keyboard>/leftArrow`) and one for `move_right` (`<Keyboard>/d`, `<Keyboard>/rightArrow`). A button action reads back $1$ while any of its bindings is held, $0$ otherwise, so direction is their difference — the same subtraction [[game-development/05-input-and-actions|core lesson 05]] used for `get_axis`.

**Done when** the Input System package shows as installed in the Package Manager.

## Step 3: run with velocity
<!-- bite: 6c2169dc-394c-4ab0-88e3-9d3875dddd00 -->

Replace `PlayerController.cs` with:

```csharp
using UnityEngine;
using UnityEngine.InputSystem;

public class PlayerController : MonoBehaviour
{
    const float RunSpeed = 2.2f;      // units per second (220 px/s)
    const float RunAccel = 20f;       // units per second squared (2000 px/s²)
    const float StopDecel = 24f;      // units per second squared (2400 px/s²)

    InputAction _moveLeft;
    InputAction _moveRight;
    Rigidbody2D _rb;

    void Awake()
    {
        _rb = GetComponent<Rigidbody2D>();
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

    void OnEnable()
    {
        _moveLeft = new InputAction("move_left", InputActionType.Button,
            binding: "<Keyboard>/a");
        _moveLeft.AddBinding("<Keyboard>/leftArrow");
        _moveRight = new InputAction("move_right", InputActionType.Button,
            binding: "<Keyboard>/d");
        _moveRight.AddBinding("<Keyboard>/rightArrow");
        _moveLeft.Enable();
        _moveRight.Enable();
    }

    void OnDisable()
    {
        _moveLeft?.Dispose();
        _moveRight?.Dispose();
    }

    void FixedUpdate()
    {
        float direction = _moveRight.ReadValue<float>() - _moveLeft.ReadValue<float>();
        float target = direction * RunSpeed;
        float rate = direction != 0f ? RunAccel : StopDecel;
        float vx = Mathf.MoveTowards(_rb.linearVelocity.x, target,
            rate * Time.fixedDeltaTime);
        _rb.linearVelocity = new Vector2(vx, _rb.linearVelocity.y);
    }
}
```

The constants are the same ones the [[game-development/index|core lessons]] and every other build use, divided by 100 px per unit: top speed 2.2 units/s, acceleration 20 units/s², stopping deceleration 24 units/s². `linearVelocity.x` climbs toward $\pm 2.2$ while a key is held and falls back to 0 when released — `Mathf.MoveTowards` does both with a cap, so she never overshoots. `linearVelocity.y` is passed through untouched: it stays 0 for now, so Ada floats at her height; gravity is next lesson.

Actions are created in `OnEnable` and disposed in `OnDisable` — the lifecycle pair for things that must exist exactly while the component is enabled. (Creating them in `Awake` and skipping `Dispose` also works for one player; the pair is the habit that survives spawning and pooling.)

Save, press **Play** in the main scene, and run.

**Done when** A/D and the arrow keys run Ada left and right with a short ramp up and a quicker stop, and the Console is error-free.

## Worked example: reaching full speed
<!-- bite: 5e08528d-8fee-4496-9878-fe4cbbe74536 -->

Acceleration is speed gained per second, so the time to reach full speed is the speed change divided by the acceleration.

**Formula:** time to full speed $= \dfrac{\text{top speed}}{\text{acceleration}}$

**What we know:** top speed $= 2.2$ units/s, acceleration $= 20$ units/s².

**What we want:** time to full speed $= ?$

**Put in the values:**

$$\frac{2.2}{20} = 0.11 \text{ s}$$

Each step adds $20 \times \frac{1}{60} = 0.33$ units/s of velocity, so Ada is at full speed after about 7 steps — fast, but not instant, which is what stops her feeling like she teleports. Stopping from 2.2 at 24 units/s² takes $\frac{2.2}{24} \approx 0.09$ s.

## Your project so far
<!-- bite: 4cdcf39d-f06a-4cd4-9dd0-a75dbbdaaa8a -->

```text
rooftop-runner/
├── Assets/Scenes/Main.unity      Main Camera, Player (instance)
├── Assets/Prefabs/Player.prefab  Player (PlayerController, Rigidbody2D,
│                                 │      BoxCollider2D 0.2 × 0.28)
│                                 └── Body (SpriteRenderer)
└── Assets/PlayerController.cs    runs and stops with the keys; no gravity yet
```

## Common pitfalls
<!-- bite: 84438cab-46ee-43cc-91b8-2f5d5e608253 -->

1. **Ada never moves and the Console shows errors.** Usually the active input handler is still the legacy Input Manager, so `UnityEngine.InputSystem` types do not resolve — or an action name/binding string is mistyped: `"<Keyboard>/a"` is a literal path, and a typo silently binds nothing. Read the error text before guessing.
2. **Nothing happens on one key only.** That binding was never added: an action with one binding knows only one key. `AddBinding` is what added the arrows beside A/D.
3. **She tips over or sinks slowly.** Freeze Rotation Z was missed (she topples when she lands), or Gravity Scale was left at the default 1 instead of 0, so Unity's gravity already pulls her down before [[game-development/engines/unity/05-jumping-that-feels-good|lesson 05]]'s tuned gravity exists. Both are one checkbox each; both look like physics bugs.

## Check your understanding
<!-- bite: 012a3c98-fc25-44d0-8c24-f6794de7479b -->

Try each one before you open the answer.

1. <!-- q: mcq id="935e0895" -->
   Both `move_left` and `move_right` read $1$ (both keys held). What is `direction`?

   - [x] $0$
   - [ ] $-1$
   - [ ] $1$
   - [ ] An error, because two actions conflict

   <details><summary>Answer</summary>

   Direction is the difference of the two action values: $1 - 1 = 0$, so Ada brakes when both are held — the same as neither.

   </details>

2. <!-- q: mcq id="c0253d80" -->
   `linearVelocity.x` is $0$ and the player holds right. `RunAccel` is 20 and `Time.fixedDeltaTime` is $\frac{1}{60}$ s. What is `linearVelocity.x` after one step?

   - [x] 0.33
   - [ ] 2.2
   - [ ] 20
   - [ ] 0.0367

   <details><summary>Answer</summary>

   `MoveTowards(0, 2.2, 20 × 1/60) = MoveTowards(0, 2.2, 0.33) = 0.33`. The 0.0367 is the *distance* moved in one step at full speed, not the velocity gained.

   </details>

3. <!-- q: open id="2dfe6d54" -->
   Why switch from `transform.position += ...` to setting `linearVelocity` on a Rigidbody2D, now that a collider exists?

   <details><summary>Answer</summary>

   Model answer: `position +=` teleports the shape each step and ignores everything in the way — with a shape present it would tunnel through walls and floors. A Rigidbody2D's velocity is swept by the physics engine: it stops at collisions, slides along surfaces, and reports what it hit, which is what jumping (next lesson) needs.

   </details>

## Before moving on
<!-- bite: 5ef5c9a9-ff56-49bd-9881-af1dafdba917 -->

You're done when Ada accelerates, stops quickly on release, and you can time full speed at about 0.11 s from the numbers above.

**Next:** [[game-development/engines/unity/05-jumping-that-feels-good|Jumping That Feels Good]]. Running works; now gravity, the jump itself, and the three small kindnesses — coyote time, jump buffering and the jump cut — that [[game-development/10-game-feel|core lesson 10]] explained.

## About this lesson
<!-- bite: e00a3248-77ce-49da-b443-c9be5070da94 -->

- **Not run yet:** written from memory of Unity 6 and not run, so menu names may differ a little between versions. The Input System binding paths and `linearVelocity` rename are Unity 6 API as documented.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
