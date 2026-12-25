---
id: ef442bb2-4b35-4322-b370-699658f378d4
---

# A Third-Person Character and Camera

**In a third-person game you see your character from behind.**

## Before you start
<!-- bite: 797aec33-8a19-41ac-905f-888c82e9f30e -->

You have [[game-development/engines/unity/14-the-market-from-a-map|lesson 14]]'s market standing empty, with `SpawnPosition` parsed from `market.txt`. Cinemachine is already installed ([[game-development/engines/unity/07-the-camera|lesson 07]]), and the 2D actions `move_left`/`move_right` exist in code in `PlayerController`; this lesson adds the other pair in the new controller.

After this lesson you will be able to:

- build a `CharacterController` player: capsule body, collider, pivots for facing and camera;
- move camera-relative: input rotated by the rig yaw, body turning to the heading;
- rig a Cinemachine camera behind a yaw node so it follows and shortens when a wall intervenes.

## What camera-relative movement is
<!-- bite: b74c3272-d336-4775-aa2b-5a49c84091c6 -->

When you press W, which way should Ada go?

![A third-person follow camera: the camera sits behind and above the player, eased toward its target position](../../images/gd3-follow-camera.svg)

In 3D, "run forward" cannot mean a fixed world direction, because the camera itself turns. [[game-development/22-3d-cameras-and-character-controllers|[[game-development/22-3d-cameras-and-character-controllers|Core lesson 22]]]]'s answer: read input in the **camera's frame**. The rig here is a `Yaw` node that smoothly turns to face Ada's heading; movement input is rotated by that yaw, so **W always runs away from the camera**, whatever direction that currently is. Ada's visible body turns faster than the camera rig, so she snaps to her heading while the camera swings behind her more lazily — the same lag the Canvas [[game-development/libraries/canvas-threejs/24-a-third-person-camera/index|lesson 24]] tuned with damping.

The rig is built with Cinemachine, which also pulls the camera in when a stall blocks its view of Ada.

## Terms used in this lesson
<!-- bite: 0b5db643-50c4-47b5-88cc-bd5b30ed02a3 -->

1. **CharacterController**: A CharacterController is the 3D cousin of [[game-development/engines/unity/04-input-and-running|lesson 04]]'s Rigidbody2D character: a body your code moves with `Move(velocity * deltaTime)`, colliding with the world, reporting `isGrounded` and controller-collider hits. No rigidbody forces involved — kinematically moved, like the other builds' character bodies.
2. **Yaw**: Yaw is rotation around the vertical ($y$) axis — turning left/right without pitching. The rig's yaw is the heading the camera-relative maths uses.
3. **Camera-relative**: Camera-relative movement rotates the input direction by the camera rig's yaw, so controls stay screen-based (W = away from camera) even as the rig turns.
4. **Virtual camera (3D)**: A CinemachineCamera whose Follow target is the `Yaw` node, positioned behind it by its Follow offset, with camera collision enabled so a stall between camera and player pulls the camera forward instead of clipping through.

## Step 1: forward and back actions
<!-- bite: 7c2ad38a-cc57-490a-b24f-a865fb027717 -->

The four actions live in `MarketPlayer.cs` (Step 3), [[game-development/engines/unity/04-input-and-running|lesson 04]]'s pattern: `move_left` (`<Keyboard>/a`, `<Keyboard>/leftArrow`), `move_right` (`<Keyboard>/d`, `<Keyboard>/rightArrow`), `move_forward` (`<Keyboard>/w`, `<Keyboard>/upArrow`), `move_back` (`<Keyboard>/s`, `<Keyboard>/downArrow`), all `InputActionType.Button`, created in `OnEnable`, disposed in `OnDisable`.

**Done when** the four actions exist in code.

## Step 2: build the MarketPlayer prefab
<!-- bite: 014ce0a7-4cc5-4bfd-8061-629961b314aa -->

New empty GameObject, renamed `MarketPlayer`, saved as `Assets/Prefabs/MarketPlayer.prefab` (drag it into Prefabs, then keep editing the prefab):

- on the root: **Add Component → Character Controller** — set **Radius** 0.4, **Height** 1.7, **Center** $(0,\ 0.85,\ 0)$, **Slope Limit** leave, **Step Offset** 0.3 default. Set the root's **Tag** to **Player** ([[game-development/engines/unity/17-goats-that-find-their-way|lesson 17]]'s goat finds her by it, as in [[game-development/engines/unity/09-goats|lesson 09]]).
- `BodyPivot` (child GameObject), holding:
  - `Body`: **3D Object → Capsule**, **Scale** $(0.7,\ 0.7,\ 0.7)$ (the primitive capsule is 2 m tall, radius 0.5; at 0.7 it is 1.4 m tall, radius 0.35 — inside her 0.4-radius controller), **Position** $(0,\ 0.95,\ 0)$; drag a blue URP Lit material (`PlayerBlue`, make it beside [[game-development/engines/unity/13-into-3d|lesson 13]]'s) onto it;
  - `Face` (**Cube**, Scale $(0.3,\ 0.25,\ 0.18)$, Position $(0,\ 1.35,\ 0.42)$, skin-tone material) — a nose block on the $+Z$ side, so her facing is visible (a capsule alone shows no heading). Delete the cubes' BoxColliders: the CharacterController is her only collider, and stray primitive colliders on the visuals would fight it.
- `Yaw` (child GameObject), holding the virtual camera: add a plain empty child named `PlayerCam` under `Yaw` and **Add Component → Cinemachine Camera** on it (Cinemachine 3 is component-based, so the virtual camera can live inside the prefab like Godot's rig did — every instance rigs its own). Set:
  - **Follow Target**: the `Yaw` GameObject (drag it from the Hierarchy while editing the prefab);
  - the **Follow** component's **Position Offset**: $(0,\ 1.9,\ -6.5)$ relative to Yaw — 6.5 m behind her, 1.9 m up;
  - **Rotation**: Hard Lock to Target, so the camera's orientation is Yaw's — the camera looks where the rig faces;
  - **Camera Collision** (Add Component → Cinemachine → Camera Collision): **Strategy** Pull Camera Forward, **Collision Filter** everything (the stalls' colliders already live on the Default layer) — a hit at 2 m puts the camera 2 m out, not 6.5 m. That shortening is the entire wall behaviour; no camera code.

The rig casts from $(0,\ 1.9)$ on Yaw (which sits at Ada's origin) backwards 6.5 m; unless a stall intervenes, when the collision pulls it in.

![Moving relative to the camera: the input direction rotated by the camera's yaw becomes the world movement direction](../../images/gd3-camera-relative.svg)

**Done when** `MarketPlayer.prefab` saves with `BodyPivot`, the CharacterController, and `Yaw/PlayerCam`, and double-clicking the prefab shows the capsule with the virtual camera's gizmo behind it.

## Step 3: the controller script
<!-- bite: 44b16366-9a31-4182-8d46-018fcbfdbf69 -->

Attach `MarketPlayer.cs` to the prefab root (Add Component → New script):

```csharp
using UnityEngine;
using UnityEngine.InputSystem;

public class MarketPlayer : MonoBehaviour
{
    const float Speed = 4f;
    const float Gravity = 28f;
    const float MaxFall = 20f;
    const float TurnSpeed = 10f;

    InputAction _moveLeft;
    InputAction _moveRight;
    InputAction _moveForward;
    InputAction _moveBack;
    CharacterController _controller;
    Transform _bodyPivot;
    Transform _yawNode;
    float _yawDeg;
    float _bodyYawDeg;
    float _velY;

    void Awake()
    {
        _controller = GetComponent<CharacterController>();
        _bodyPivot = transform.Find("BodyPivot");
        _yawNode = transform.Find("Yaw");
    }

    void OnEnable()
    {
        _moveLeft = new InputAction("move_left", InputActionType.Button, binding: "<Keyboard>/a");
        _moveLeft.AddBinding("<Keyboard>/leftArrow");
        _moveRight = new InputAction("move_right", InputActionType.Button, binding: "<Keyboard>/d");
        _moveRight.AddBinding("<Keyboard>/rightArrow");
        _moveForward = new InputAction("move_forward", InputActionType.Button, binding: "<Keyboard>/w");
        _moveForward.AddBinding("<Keyboard>/upArrow");
        _moveBack = new InputAction("move_back", InputActionType.Button, binding: "<Keyboard>/s");
        _moveBack.AddBinding("<Keyboard>/downArrow");
        _moveLeft.Enable();
        _moveRight.Enable();
        _moveForward.Enable();
        _moveBack.Enable();
    }

    void OnDisable()
    {
        _moveLeft?.Dispose();
        _moveRight?.Dispose();
        _moveForward?.Dispose();
        _moveBack?.Dispose();
    }

    void Update()
    {
        float inputX = _moveRight.ReadValue<float>() - _moveLeft.ReadValue<float>();
        float inputZ = _moveBack.ReadValue<float>() - _moveForward.ReadValue<float>();
        var localMove = new Vector3(inputX, 0f, inputZ);
        Vector3 moveDir = Quaternion.Euler(0f, _yawDeg, 0f) * localMove;
        moveDir.y = 0f;

        if (moveDir.sqrMagnitude > 0.0001f)
        {
            moveDir.Normalize();
            float targetYaw = Mathf.Atan2(moveDir.x, moveDir.z) * Mathf.Rad2Deg;
            _yawDeg = Mathf.LerpAngle(_yawDeg, targetYaw,
                Mathf.Min(1f, TurnSpeed * Time.deltaTime));
            _bodyYawDeg = Mathf.LerpAngle(_bodyYawDeg, targetYaw,
                Mathf.Min(1f, TurnSpeed * 2f * Time.deltaTime));
        }
        _yawNode.rotation = Quaternion.Euler(0f, _yawDeg, 0f);
        _bodyPivot.rotation = Quaternion.Euler(0f, _bodyYawDeg, 0f);

        if (_controller.isGrounded)
            _velY = -0.5f;
        else
            _velY = Mathf.Max(_velY - Gravity * Time.deltaTime, -MaxFall);

        Vector3 velocity = moveDir * Speed;
        velocity.y = _velY;
        _controller.Move(velocity * Time.deltaTime);
    }
}
```

Read it against [[game-development/22-3d-cameras-and-character-controllers|core lesson 22]]. Local input is built so **forward is $-Z$**: pressing W makes `inputZ` $-1$. Multiplying by $R_y(\text{yaw})$ rotates that into world space: camera-relative movement in one line — **W always runs away from the camera**, whatever direction that currently is. The body pivot turns at double rate toward `Atan2(moveDir.x, moveDir.z)` — the yaw that points $+Z$ (her nose) along `moveDir` — while the camera rig follows at half rate, giving the trailing feel. Gravity 28 m/s² is a tuned snappier-than-Earth pull at this scale, capped at 20 m/s fall; grounded velocity $-0.5$ keeps her glued to the floor over small steps.

Two Unity character-controller notes. Movement goes in `Update`, not `FixedUpdate`: a CharacterController is moved kinematically by your code each frame, and `Move` is designed for the render loop (the rigidbody-less cousin of [[game-development/engines/unity/04-input-and-running|lesson 04]]'s split). And `isGrounded` describes the *last* `Move` call — same one-step lag as the other builds' floor tests.

**Done when** `MarketPlayer.cs` attaches to the prefab root and compiles with no errors.

## Step 4: put Ada in the market
<!-- bite: 64d1f221-2693-4980-8133-e6ed001de0db -->

In `Market.cs`: add a `playerPrefab` slot beside `stallPrefab`, instance it at the parsed spawn in `Start()` right after `_place_market()`, and delete the lesson-14 overview camera lines (`Camera.main.transform.LookAt(...)` and the camera position set — the rig's virtual camera now owns the Brain; the scene's Main Camera stays, Brain and all, it just stops being positioned by hand):

```csharp
    public GameObject playerPrefab;   // drag MarketPlayer.prefab here

    // in Start(), after _place_market():
    var player = Instantiate(playerPrefab, transform);
    player.transform.position = SpawnPosition;
```

Drag `MarketPlayer.prefab` into the slot, save, and press **Play** on `Market.unity`.

**Done when** Ada stands at the market's top-left, WASD/arrows run her aisle to aisle with the camera swinging behind, stalls block her, and backing her against a stall pulls the camera in instead of clipping.

## Worked example: input through the yaw
<!-- bite: 1a493010-ba5b-4c25-8b2b-e0250c3c64f7 -->

World movement is the yaw rotation applied to local input. Two cases:

**Formula:** $\text{world} = R_y(\text{yaw}) \cdot \text{local}$

**Case 1 — yaw 0, press W.** Local input is $(0, 0, -1)$ (forward). Rotation by 0 changes nothing: world $= (0, 0, -1)$ — straight north, away from the camera sitting south of her.

**Case 2 — yaw turned $+90°$ after running east, still holding W.** In Unity's left-handed $y$-up space, a $+90°$ yaw turns the rig's forward axis from $-Z$ to $-X$ — so W now runs west in world terms, which *on screen* is still "away from the camera". That is the definition of camera-relative: the keys never change meaning on screen, however the rig has turned.

## Your project so far
<!-- bite: c0dfbf52-4e56-4828-aeb8-778d447efb07 -->

```text
rooftop-runner/
├── Assets/Scenes/Market.unity     Market (Market.cs) → sun, ground, 63 stalls,
│                                  Player instance (prefab rig camera)
├── Assets/Market.cs               + playerPrefab, player at spawn; overview cam gone
└── Assets/Prefabs/MarketPlayer.prefab  (MarketPlayer.cs, CharacterController)
                                  ├── BodyPivot → Body capsule, Face nose
                                  └── Yaw → PlayerCam (CinemachineCamera:
                                      Follow Yaw, offset 0,1.9,-6.5,
                                      Hard Lock, Camera Collision)
```

## Common pitfalls
<!-- bite: 3f464a99-ecba-4051-9296-c759a84407f5 -->

1. **W runs toward the camera.** The local input's Z sign is flipped: `inputZ` is back minus forward, so W gives $-1$ (forward, $-Z$). Writing forward minus back inverts W/S — the rig then rotates *toward* the input heading computed from that same wrong vector, and the chase-your-tail symptom is the camera swinging to face her approach.
2. **The camera clips inside stalls.** Camera Collision was never added (the Follow offset alone positions the camera blind), or its Collision Filter excludes the Default layer the stalls live on. Pull Camera Forward + Default layer is the working set; `Margin` — the collision component's minimum distance — keeps the camera that much off the wall.
3. **Ada rotates but the camera never swings.** Only `BodyPivot` is being turned. The rig turning is `_yawNode.rotation` in the same block — both lines, at their different rates. (Or: the virtual camera's Follow target was left pointing at the scene's old overview GameObject instead of this instance's `Yaw`.)

## Check your understanding
<!-- bite: 0012d8f5-6b99-49f3-8812-caaa48a52f61 -->

Try each one before you open the answer.

1. <!-- q: mcq id="65c0e4c5" -->
   The rig yaw is 0 and the player presses **Left** only. Which way does Ada move in world space?

   - [x] $-X$ — west, to her screen-left
   - [ ] $+X$ — east
   - [ ] $-Z$ — north, away from the camera
   - [ ] She cannot move until the camera turns

   <details><summary>Answer</summary>

   Local input is $(-1, 0, 0)$; yaw 0 leaves it unchanged: $(-1, 0, 0)$, screen-left, which is world west at this heading.

   </details>

2. <!-- q: mcq id="4d62e8c6" -->
   Ada backs against a stall wall. What does camera collision do to the camera?

   - [x] Pulls it closer to Ada so it does not clip into the stall
   - [ ] Nothing — the camera passes through geometry
   - [ ] Rotates the camera to face Ada
   - [ ] Pushes Ada away from the wall

   <details><summary>Answer</summary>

   The collision resolves along the ray from the target to the desired camera position; a hit at 2 m puts the camera 2 m out (less margin), not 6.5 m. That shortening is the built-in wall handling.

   </details>

3. <!-- q: open id="bb83bce5" -->
   Why does the body pivot turn at `TurnSpeed * 2` while the camera yaw turns at `TurnSpeed`?

   <details><summary>Answer</summary>

   Model answer: Ada should face her movement direction promptly, or she appears to slide sideways; the camera should swing behind her more lazily, or every direction change whips the view around. Splitting the rates gives responsive feet and a calm camera — the same lag the Canvas build tuned as damping.

   </details>

## Before moving on
<!-- bite: f229822e-ccaf-4f43-a1b0-e9afb372ef5a -->

You're done when you can run the whole market camera-relative, turn corners without the controls inverting, and back into a stall without the camera clipping.

**Next:** [[game-development/engines/unity/16-crates-and-physics|Crates and Physics]]. Ada walks; next things fall — rigidbody crates that tumble, bounce and can be shoved.

## About this lesson
<!-- bite: 1a632249-cc21-461a-8f22-8e89c63864fc -->

- **Not run yet:** written from memory of Unity 6 / Cinemachine 3 and not run in the editor, so menu and component names may differ a little between versions. Speed 4 m/s is the shared walking speed from the Canvas controller lab.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
