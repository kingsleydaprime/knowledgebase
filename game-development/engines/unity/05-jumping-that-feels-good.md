---
id: a4f832c8-532e-45fd-8e43-53de7e626ff7
---

# Jumping That Feels Good

**A jump is three decisions: gravity pulling down, an upward velocity when you leave the floor, and small forgiving timers for the player's imperfect timing.** The rigidbody gives you the floor test; the timers are ten lines of your own code, and they are the difference between a jump that feels fair and one that feels broken.

## Before you start
<!-- bite: 6455addb-7b36-4733-b4b5-1039861b09e5 -->

You have lesson 04's project: Ada runs and stops with `linearVelocity` in `FixedUpdate`, floating at one height because nothing pulls her down yet. [[game-development/10-game-feel|Core lesson 10]] explained coyote time, jump buffering and the jump cut; this lesson writes them in C#.

After this lesson you will be able to:

- add gravity and a jump to a Rigidbody2D using a grounded test;
- explain, in steps, how coyote time and jump buffering forgive early and late presses;
- make a tap jump lower than a held jump with the jump cut.

## What a jump is made of
<!-- bite: de984059-7ae9-42fa-9fe9-f8366d3ca407 -->

Unity does not have a "jump" feature. It has a body, a velocity, and the question "is anything under you?" Here the answer comes from the collider: `IsTouchingLayers` against the Ground layer reports whether Ada's box is touching a floor this step. So a jump is just: **if standing on the floor (or nearly) and the player asked recently, set the vertical velocity upward; then let gravity eat that velocity every step.**

Everything after that is timing forgiveness, because real players press jump a few hundredths of a second early or late and blame the game. The next sections build the plain jump first, then bolt on the three kindnesses from [[game-development/10-game-feel|core lesson 10]].

One Unity subtlety decides where the timers live. Input read inside `FixedUpdate` can be **missed entirely** — a press that lands between fixed steps is never seen by the next one — or seen twice. So the jump action's *events* do the remembering: the action's `started` callback sets the buffer timer the moment the key goes down (input is sampled on the render-frame clock), and `FixedUpdate` only *counts the timers down* and fires the jump. That split — events remember, fixed steps decide — is the Unity shape of the same logic other builds write inline.

## Terms used in this lesson
<!-- bite: 661e8df9-ee73-4a7a-9172-12f517106bd4 -->

1. **Gravity**: Gravity is the downward acceleration subtracted from `linearVelocity.y` every step. These lessons use 18 units/s² (1800 px/s² at 100 px per unit) — the same value as every other build — not Unity's default 9.81, because a jump tuned for one number must use that number everywhere. The Rigidbody2D's Gravity Scale stays 0 so the engine's gravity never joins in.
2. **Grounded**: Grounded here means the player's collider is touching anything on the Ground layer: `IsTouchingLayers(groundMask)`. It describes the physics state from the last step, so it is read at the start of a step, like the other builds' floor test.
3. **Coyote time**: Coyote time is a short grace period after leaving the floor during which a jump press still works — here 0.1 s, about 6 steps. It forgives pressing slightly *late*.
4. **Jump buffering**: Jump buffering remembers a jump press made slightly *before* landing, and fires it the moment the body lands — here also 0.1 s. It forgives pressing slightly *early*.

## Step 1: the jump action
<!-- bite: 76b0d3cd-8e4f-48cf-b8cd-a431b8f05ffe -->

Add a third action beside the two from lesson 04 — `jump`, `InputActionType.Button`, bindings `<Keyboard>/space` and `<Keyboard>/w`. Its full wiring is in Step 3's listing; the one new idea is the callbacks:

```csharp
_jump = new InputAction("jump", InputActionType.Button, binding: "<Keyboard>/space");
_jump.AddBinding("<Keyboard>/w");
_jump.performed += ctx => _bufferTimer = BufferTime;
_jump.canceled += ctx =>
{
    if (_rb.linearVelocity.y > 0f)
        _rb.linearVelocity = new Vector2(_rb.linearVelocity.x,
            _rb.linearVelocity.y * JumpCut);
};
_jump.Enable();
```

`performed` fires the moment the press registers and refills the buffer; `canceled` fires on release and applies the jump cut — halving upward speed *if she is still rising* (`linearVelocity.y > 0` in y-up Unity). Both run on the input clock, so no press is lost between fixed steps. In `OnDisable`, unsubscribe and dispose `_jump` beside the other two, or the callbacks leak into the next enabled life.

**Done when** `PlayerController` compiles with the jump action wired to both callbacks.

## Step 2: a floor to jump from
<!-- bite: 81ce1fb2-3ac4-42fa-9083-9acd98579078 -->

A jump needs a floor, and the level is next lesson. So add a temporary one, on a Ground layer (the grounded test needs a layer to ask about):

1. **Project Settings → Tag Manager → Layers**: click the empty slot under Layer 8 and name it `Ground`.
2. In `Main.unity`, create an empty GameObject named `TestFloor`. Add a **Box Collider 2D**, set **Size** to $(6.4,\ 0.16)$, and set the GameObject's **Position** to $(3.2,\ 0.88,\ 0)$, so its top edge is at $0.88 + 0.08 = 0.96$ — exactly where Ada's feet already are — spanning the whole view width with no drawing. Set its **Layer** (top of the Inspector) to **Ground**. It stays invisible; the tile level in lesson 06 replaces it and it is deleted then.

**Done when** Ada, gravity now on in Step 3, lands on the invisible floor and stays there — she stops at the bottom of the sky instead of floating.

## Step 3: gravity, jumping, and the three kindnesses
<!-- bite: b00b2f1f-345d-485a-8988-b87637c0aa77 -->

Replace `PlayerController.cs` with:

```csharp
using UnityEngine;
using UnityEngine.InputSystem;

public class PlayerController : MonoBehaviour
{
    const float RunSpeed = 2.2f;
    const float RunAccel = 20f;
    const float StopDecel = 24f;
    const float Gravity = 18f;        // units/s² (1800 px/s²)
    const float JumpSpeed = 6.2f;     // units/s (620 px/s)
    const float MaxFall = 9f;
    const float CoyoteTime = 0.1f;
    const float BufferTime = 0.1f;
    const float JumpCut = 0.5f;

    InputAction _moveLeft;
    InputAction _moveRight;
    InputAction _jump;
    Rigidbody2D _rb;
    Collider2D _col;
    LayerMask _groundMask;
    float _coyoteTimer;
    float _bufferTimer;

    void Awake()
    {
        _rb = GetComponent<Rigidbody2D>();
        _col = GetComponent<Collider2D>();
        _groundMask = LayerMask.GetMask("Ground");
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
        _jump = new InputAction("jump", InputActionType.Button,
            binding: "<Keyboard>/space");
        _jump.AddBinding("<Keyboard>/w");
        _jump.performed += ctx => _bufferTimer = BufferTime;
        _jump.canceled += ctx =>
        {
            if (_rb.linearVelocity.y > 0f)
                _rb.linearVelocity = new Vector2(_rb.linearVelocity.x,
                    _rb.linearVelocity.y * JumpCut);
        };
        _moveLeft.Enable();
        _moveRight.Enable();
        _jump.Enable();
    }

    void OnDisable()
    {
        _moveLeft?.Dispose();
        _moveRight?.Dispose();
        _jump?.Dispose();
    }

    void FixedUpdate()
    {
        float direction = _moveRight.ReadValue<float>() - _moveLeft.ReadValue<float>();
        float target = direction * RunSpeed;
        float rate = direction != 0f ? RunAccel : StopDecel;
        _rb.linearVelocity = new Vector2(
            Mathf.MoveTowards(_rb.linearVelocity.x, target,
                rate * Time.fixedDeltaTime),
            _rb.linearVelocity.y);

        // The two timers are the kindnesses.
        if (_col.IsTouchingLayers(_groundMask))
            _coyoteTimer = CoyoteTime;
        else
            _coyoteTimer -= Time.fixedDeltaTime;

        _bufferTimer -= Time.fixedDeltaTime;

        if (_bufferTimer > 0f && _coyoteTimer > 0f)
        {
            _rb.linearVelocity = new Vector2(_rb.linearVelocity.x, JumpSpeed);
            _coyoteTimer = 0f;
            _bufferTimer = 0f;
        }

        float vy = Mathf.Max(_rb.linearVelocity.y - Gravity * Time.fixedDeltaTime,
            -MaxFall);
        _rb.linearVelocity = new Vector2(_rb.linearVelocity.x, vy);
    }
}
```

Read it in order. Standing on the floor refills `_coyoteTimer` every step, and walking off an edge starts it counting down from 0.1 — press jump in that window and she still jumps. Pressing jump sets `_bufferTimer` to 0.1 even mid-air (in the action callback, Step 1); if she lands inside that window, the coyote timer refills and the buffered press fires on the landing step. When a jump fires, **both timers are zeroed**, or the same press would jump again on landing. Releasing jump while still rising halves the upward speed — the jump cut, also in the callback — so a tap hops and a hold soars, using the same [[game-development/06-movement-and-gravity|jump numbers as core lesson 06]].

Save, press **Play**, and test all four: held jump, tapped jump, jump pressed just after running off the right edge of the test floor, and jump pressed just before landing.

**Done when** a held jump reaches about 1 unit, a tap is clearly lower, and both edge cases still jump.

## Seeing the coyote time
<!-- bite: dc69f23a-7c7a-4bf4-8a42-b894290a8b1c -->

![Coyote time: after Ada runs off the ledge the jump still works for 6 ticks, 0.1 s at 60 ticks a second](../../images/gd-coyote.svg)

## Worked example: how high is the jump
<!-- bite: c98302ec-cc7e-400a-8256-35cd7a4beab2 -->

Height from a jump speed comes from trading speed for height against gravity: $\text{height} = \dfrac{v^2}{2g}$.

**Formula:** $h = \dfrac{v^2}{2g}$

**What we know:** jump speed $v = 6.2$ units/s, gravity $g = 18$ units/s².

**What we want:** $h = ?$

**Put in the values:**

$$h = \frac{6.2^2}{2 \times 18} = \frac{38.44}{36} = 1.068 \text{ units}$$

That is the continuous formula's answer — 106.8 px at 100 px per unit, exactly the other builds' number. Physics steps in ticks of $\frac{1}{60}$ s applying gravity each step, so the stepped jump peaks a little lower, at **1.017 units (101.7 px) after 20 steps** — the number every build of this game reaches, and the one to tune against. A tap that ends after 5 steps halves the upward speed and peaks at just 0.576 units (57.6 px).

## Your project so far
<!-- bite: 4f00def3-ce75-4816-8d5c-e1cbb33dd470 -->

```text
rooftop-runner/
├── project settings      Fixed Timestep 1/60; Layer 8 = Ground
├── Assets/Scenes/Main.unity
│   ├── Main Camera
│   ├── TestFloor (invisible, temporary — deleted next lesson)
│   └── Player (instance)
├── Assets/Prefabs/Player.prefab  Player → Body, collider, rigidbody
└── Assets/PlayerController.cs    run, gravity, buffered coyote jump, jump cut
```

## Common pitfalls
<!-- bite: 41399348-215c-4479-be1c-7badf6639e58 -->

1. **The jump feels floaty and low.** Unity's own gravity is 9.81 units/s². If the Rigidbody2D's Gravity Scale was left at 1, the engine's gravity adds to this lesson's 18 and the same 6.2 jump speed rises lower and falls faster — every number in this course assumes Gravity Scale 0 plus the script's 18.
2. **Coyote time never expires.** The `else` is missing, so `_coyoteTimer` is reset to 0.1 every step even in mid-air, and Ada can jump at any point in a fall. The timer must only refill while touching the Ground layer.
3. **She jumps again the instant she lands.** A buffered press was not cleared when the jump fired, so landing with `_bufferTimer` still positive re-triggers the jump. Zeroing both timers in the jump block is what prevents it. The Unity cousin of this bug: reading the jump action inside `FixedUpdate` instead of its `performed` callback, which both misses presses and re-reads stale ones.

## Check your understanding
<!-- bite: 027517fa-d03c-4962-b279-2851a02a52f3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a320e84b" -->
   Jump speed is 6.2 units/s and gravity is 18 units/s². What does the formula $h = \frac{v^2}{2g}$ give?

   - [x] 1.068 units
   - [ ] 1.017 units
   - [ ] 0.62 units
   - [ ] 3.44 units

   <details><summary>Answer</summary>

   $h = \frac{6.2^2}{2 \times 18} = \frac{38.44}{36} = 1.068$ units. (1.017 units, 101.7 px, is what the stepped game actually reaches — close, but not the formula's answer.)

   </details>

2. <!-- q: mcq id="bb09375f" -->
   Coyote time is 0.1 s and the fixed step runs 60 times a second. For how many steps after leaving the floor can the player still jump?

   - [x] 6 steps
   - [ ] 1 step
   - [ ] 60 steps
   - [ ] 0.1 steps

   <details><summary>Answer</summary>

   $0.1 \text{ s} \times 60 \text{ steps/s} = 6$ steps. The timer loses $\frac{1}{60}$ s per step, so it reaches 0 after six steps.

   </details>

3. <!-- q: open id="159779f6" -->
   Coyote time and jump buffering are both 0.1 s timers. What different player mistakes does each one forgive, and why is the buffer set by an action callback instead of being read in `FixedUpdate`?

   <details><summary>Answer</summary>

   Model answer: coyote time forgives pressing jump slightly *late* — just after running off a ledge, when the player meant to jump from the edge. Jump buffering forgives pressing slightly *early* — just before landing, when the player wants to jump again the moment they touch down. The buffer is set in the `performed` callback on the input clock because a press sampled only in `FixedUpdate` can fall between two fixed steps and be missed entirely; the callback remembers it immediately, and the fixed step then decides.

   </details>

## Before moving on
<!-- bite: ddf0f170-a1cc-4f19-8fbf-b59524419b41 -->

You're done when a held jump peaks near 1 unit, a tap is visibly lower, and you have felt both the coyote jump off the test floor's edge and the buffered jump on landing.

**Next:** [[game-development/engines/unity/06-the-level-as-a-tilemap|The Level as a TileMap]]. The test floor was invisible and flat; next Ada gets the real level — 40 tiles across, with pits to fall into — built by a Tilemap from the same `level1.txt` every other build uses.

## About this lesson
<!-- bite: 0e391ff4-837f-4c15-a640-e0e219fd7940 -->

- **Not run yet:** written from memory of Unity 6 and not run, so menu names may differ a little between versions. The jump heights are asserted by `scripts/diagrams/gamedev.py`, which runs the same constants.
- **Level:** beginner. Lesson 05 of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
