---
id: 9a9dd65a-5f82-4e94-b917-87c5530c47e8
---

# Goats

**Whether Ada beats the goat or gets hurt depends on how they touch.**

## Before you start
<!-- bite: fb2de52b-f463-40b9-a9a6-f2d7eb39fdd4 -->

You have [[game-development/engines/unity/08-sprites-and-animation|lesson 08]]'s project: animated Ada on the tile level, camera following. The level file already marks where everything goes: `G` is the goat's roof, and the six `*` cells are puff-puff.

After this lesson you will be able to:

- build an enemy prefab that senses walls and drops with raycasts;
- run a two-state patrol/chase machine with hysteresis (notice at 1.6 units, give up at 2.4);
- tell a stomp from a hurt by velocity and heights, and collect pickups with trigger colliders and events.

## What the goat senses
<!-- bite: ab4c7db1-1d52-441f-9fb8-01e04381a722 -->

How does a goat know where Ada is, and where the edge of the roof is?

![The goat patrols between the gap at column 9 and the wall at column 15, turning round at each](../../images/gd-goat-patrol.svg)

A patrolling goat has to answer two questions every step: *is there a wall ahead of my feet?* and *is there floor under the space ahead of me?* In the Canvas build those are pixel lookups in the tile grid. In Unity they are two **Physics2D.Raycast** calls per step: short rays the physics engine tests for you. The wall ray points forward at feet height; the floor ray points down-forward. Wall hit, or floor missing, and the goat turns — or, while chasing, stops at the edge instead of running into the pit.

![The goat state machine: patrol becomes chase when Ada is within 160 px on its level; chase goes back to patrol past 240 px, and the gap between 160 and 240 is what stops flickering](../../images/gd-goat-states.svg)

Both rays originate from offsets multiplied by the goat's facing direction, so turning flips both sensors without moving any GameObject. Collisions between Ada and the goat are a separate **trigger collider**'s job, not the body's: overlap events arrive as `OnTriggerEnter2D`, and the stomp rule decides what they mean. Where Godot used signals, Unity code uses C# **events** — same announcement shape, same direction of travel: the goat announces, the game manager decides.

The speeds, the notice distances and the stomp rule are the ones from [[game-development/13-enemy-state-machines|core lesson 13]] and [[game-development/14-character-collisions|core lesson 14]]. The puff-puff pickups use events in the same way.

## Terms used in this lesson
<!-- bite: 37ec608c-062c-4695-b1dc-bb9577773ae3 -->

1. **Raycast**: A raycast is a physics query: from an origin, along a direction, to a maximum distance, against a layer mask. It returns the first collider hit (or nothing). Ours ask only about the Ground layer, so Ada herself can never look like a wall.
2. **State machine**: A state machine is code with a `state` variable and rules for changing it. Ours has two states, `Patrol` and `Chase`, and the rules are the 1.6/2.4-unit distances above.
3. **Hysteresis**: Hysteresis is using different thresholds to enter and leave a state — chase starts at 1.6 units but only ends past 2.4. The gap stops the goat flickering between states when Ada hovers at one distance.
4. **Trigger collider**: A trigger collider (`isTrigger = true`) overlaps things without colliding with them. It generates `OnTriggerEnter2D` events — exactly what pickups and hurt boxes need.
5. **Event**: A C# event is an announcement a class exposes (`public event Action<...> Stomped`) that other classes subscribe to with `+=`. The goat announces; the game manager decides what happens.

## Step 1: make the goat prefab
<!-- bite: 187d6c0d-9fb4-494f-ba8f-e9337d67488e -->

Create an empty GameObject named `Goat` in the Hierarchy, with children and components:

- `Body` (**SpriteRenderer**, no sprite yet — the script builds a grey placeholder, as [[game-development/engines/unity/02-your-first-scene|lesson 02]] did for Ada);
- on the root: **Box Collider 2D** Size $(0.24,\ 0.20)$ (the Canvas goat is 24 × 20 px too), **Rigidbody2D** with Gravity Scale 0 and Freeze Rotation Z ticked — same setup as the player's;
- `HurtBox` (child GameObject) with a **Box Collider 2D**, Size $(0.24,\ 0.20)$, **Is Trigger** ticked.

Save it as a prefab — drag `Goat` into `Assets/Prefabs` — then delete the scene copy (the LevelBuilder instances it from the level file in Step 4). The sensors are not GameObjects this time; they are raycast origins computed in the script, which is the Unity idiom for sensor-by-code.

Attach a script to the root, name it `Goat`:

```csharp
using System;
using UnityEngine;

public class Goat : MonoBehaviour
{
    public event Action<PlayerController> Stomped;
    public event Action<PlayerController> TouchedPlayer;

    const float PatrolSpeed = 0.6f;    // 60 px/s
    const float ChaseSpeed = 1.1f;     // 110 px/s
    const float Notice = 1.6f;         // 160 px
    const float GiveUp = 2.4f;         // 240 px
    const float SameLevel = 0.48f;     // 48 px
    const float Gravity = 18f;
    const float MaxFall = 9f;

    enum State { Patrol, Chase }
    State _state = State.Patrol;
    float _direction = 1f;

    PlayerController _target;
    Rigidbody2D _rb;
    Collider2D _col;
    LayerMask _groundMask;
    HurtBox _hurtBox;

    void Awake()
    {
        _rb = GetComponent<Rigidbody2D>();
        _col = GetComponent<Collider2D>();
        _groundMask = LayerMask.GetMask("Ground");
        _hurtBox = GetComponentInChildren<HurtBox>();
        _hurtBox.Touched += _on_hurt_box_touched;

        var texture = new Texture2D(24, 20);
        var pixels = new Color32[24 * 20];
        for (int i = 0; i < pixels.Length; i++)
            pixels[i] = new Color32(150, 150, 150, 255);
        texture.SetPixels32(pixels);
        texture.Apply();
        var sprite = Sprite.Create(texture, new Rect(0, 0, 24, 20),
            new Vector2(0.5f, 0.5f), 100f);
        GetComponentInChildren<SpriteRenderer>().sprite = sprite;
    }

    void FixedUpdate()
    {
        if (_target == null)
        {
            var found = GameObject.FindWithTag("Player");
            if (found != null)
                _target = found.GetComponent<PlayerController>();
        }

        float speed = PatrolSpeed;
        if (_target != null)
        {
            float dx = _target.transform.position.x - transform.position.x;
            float dy = _target.transform.position.y - transform.position.y;
            bool sees = Mathf.Abs(dy) <= SameLevel;
            if (_state == State.Patrol && sees && Mathf.Abs(dx) <= Notice)
                _state = State.Chase;
            else if (_state == State.Chase && (!sees || Mathf.Abs(dx) > GiveUp))
                _state = State.Patrol;
            if (_state == State.Chase)
            {
                speed = ChaseSpeed;
                if (Mathf.Abs(dx) > 0.04f)
                    _direction = Mathf.Sign(dx);
            }
        }

        transform.localScale = new Vector3(_direction, 1f, 1f);
        bool wallAhead = Physics2D.Raycast(
            (Vector2)transform.position + new Vector2(_direction * 0.12f, -0.04f),
            Vector2.right * _direction, 0.10f, _groundMask);
        bool floorAhead = Physics2D.Raycast(
            (Vector2)transform.position + new Vector2(_direction * 0.13f, 0.09f),
            Vector2.down, 0.14f, _groundMask);

        bool blocked = wallAhead || !floorAhead;
        if (_state == State.Patrol && blocked)
        {
            _direction = -_direction;
            transform.localScale = new Vector3(_direction, 1f, 1f);
        }

        float vx = _direction * speed;
        if (_state == State.Chase && !floorAhead)
            vx = 0f;   // chase stops at the edge instead of diving in

        float vy = _col.IsTouchingLayers(_groundMask)
            ? 0f
            : Mathf.Max(_rb.linearVelocity.y - Gravity * Time.fixedDeltaTime, -MaxFall);
        _rb.linearVelocity = new Vector2(vx, vy);
    }

    void _on_hurt_box_touched(Collider2D other)
    {
        var player = other.GetComponent<PlayerController>();
        if (player == null)
            return;
        Rigidbody2D playerBody = player.GetComponent<Rigidbody2D>();
        float feet = player.transform.position.y - 0.14f;
        float myTop = transform.position.y + 0.10f;
        if (playerBody.linearVelocity.y < 0f && feet >= myTop - 0.04f)
        {
            Stomped?.Invoke(player);
            Destroy(gameObject);
        }
        else
        {
            TouchedPlayer?.Invoke(player);
        }
    }
}
```

And the tiny forwarder on the `HurtBox` child — create `HurtBox.cs` and attach it there:

```csharp
using System;
using UnityEngine;

public class HurtBox : MonoBehaviour
{
    public event Action<Collider2D> Touched;

    void OnTriggerEnter2D(Collider2D other)
    {
        Touched?.Invoke(other);
    }
}
```

The speeds and distances are the shared ones, divided by 100: patrol 0.6, chase 1.1, notice 1.6, give up 2.4, same level within 0.48. Note the chase edge rule: at a drop the goat stops (`vx = 0`) rather than turning, so it waits at the gap — the patrol rule (`blocked` → turn) does not run in chase. And note the raycast mask: only the Ground layer is tested, so the goat's sensors can never mistake Ada's body for a wall — no layer juggling for the player needed, only her **Player tag** (Step 3). One trap in the turning line: `Physics2D.Raycast` returns a `RaycastHit2D`, and a hit struct is truthy exactly when it hit something — `bool wallAhead = Physics2D.Raycast(...)` compiles because the struct has an implicit bool conversion. Readable, but if your Unity version rejects it, write `.collider != null` explicitly; the meaning is identical.

**Done when** `Goat.prefab` saves in `Assets/Prefabs` and both scripts compile with no Console errors.

## Step 2: make the puff prefab
<!-- bite: bb435b24-caa8-4643-b8f7-0a368ce18295 -->

Create an empty GameObject named `Puff` with a **SpriteRenderer** and a **Box Collider 2D** with **Is Trigger** ticked and Size $(0.12,\ 0.12)$. Create `Puff.cs` on it:

```csharp
using System;
using UnityEngine;

public class Puff : MonoBehaviour
{
    public event Action<Puff> Collected;

    void Awake()
    {
        var texture = new Texture2D(12, 12);
        var pixels = new Color32[12 * 12];
        for (int i = 0; i < pixels.Length; i++)
            pixels[i] = new Color32(234, 179, 8, 255);   // gold
        texture.SetPixels32(pixels);
        texture.Apply();
        var sprite = Sprite.Create(texture, new Rect(0, 0, 12, 12),
            new Vector2(0.5f, 0.5f), 100f);
        GetComponent<SpriteRenderer>().sprite = sprite;
    }

    void OnTriggerEnter2D(Collider2D other)
    {
        if (other.CompareTag("Player"))
        {
            Collected?.Invoke(this);
            Destroy(gameObject);
        }
    }
}
```

Drag `Puff` into `Assets/Prefabs`, then delete the scene copy. The puff announces itself once and destroys itself. `Destroy` is deferred to the end of the physics step by Unity, so invoking the event first is safe — the manager still gets its handler call.

**Done when** `Puff.prefab` saves and its script compiles.

## Step 3: teach Ada about hurt, stomp bounce, and pits
<!-- bite: 764f36c4-d5ca-4e3d-8653-de311ca9ec4d -->

First, tag her: open `Player.prefab`, select the root, and set its **Tag** (top of the Inspector) to **Player** — a built-in tag. The goat finds her by it and the puff tests for it.

Then three small edits to `PlayerController.cs`. First, with the fields, add the event and a spawn record; `Awake()` records the spawn (her position in `Main.unity` is the level's `P` cell):

```csharp
    public event Action Hurt;
    public event Action Jumped;

    Vector3 _spawnPosition;

    // in Awake():
    _spawnPosition = transform.position;
```

Second, in `FixedUpdate` at the very end (after all velocity writes), add the pit check — below the level means a fall, and a fall is a hurt:

```csharp
        if (transform.position.y < -0.68f)   // 68 px below the level's bottom edge
            TakeHurt();
```

Third, add the two functions at the end of the class, and fire `Jumped` inside the jump block where the velocity is set ([[game-development/engines/unity/10-sound-and-volume|lesson 10]] needs it):

```csharp
    public void ResetToSpawn()
    {
        transform.position = _spawnPosition;
        _rb.linearVelocity = Vector2.zero;
        _coyoteTimer = 0f;
        _bufferTimer = 0f;
    }

    public void TakeHurt()
    {
        ResetToSpawn();
        Hurt?.Invoke();
    }

    public void StompBounce()
    {
        _rb.linearVelocity = new Vector2(_rb.linearVelocity.x, 4f);
    }
```

**Done when** `PlayerController.cs` compiles with the tag set on the prefab, both events, and all three functions. (A pit fall still respawns her — press Play and run into the first pit to see it.)

## Step 4: place goats and puffs from the level, wired by a game manager
<!-- bite: dd9e9252-118f-4e18-bd64-26bccd03740a -->

Until now `LevelBuilder` has only placed tiles. It now also instances the `G` and `*` markers, and records what it placed. Add to `LevelBuilder`:

```csharp
    public GameObject goatPrefab;   // drag Goat.prefab here
    public GameObject puffPrefab;   // drag Puff.prefab here
    public readonly System.Collections.Generic.List<Goat> Goats = new();
    public readonly System.Collections.Generic.List<Puff> Puffs = new();
```

In the placement loop in `Awake()`, beside the `#` branch:

```csharp
                else if (row[x] == 'G')
                {
                    var goat = Instantiate(goatPrefab).GetComponent<Goat>();
                    goat.transform.position = _cell_centre(x, y);
                    Goats.Add(goat);
                }
                else if (row[x] == '*')
                {
                    var puff = Instantiate(puffPrefab).GetComponent<Puff>();
                    puff.transform.position = _cell_centre(x, y) + new Vector3(0f, -0.04f, 0f);
                    Puffs.Add(puff);
                }
```

with the helper (file row `y` → Unity cell `Rows - 1 - y`, centre-up by half a cell):

```csharp
    Vector3 _cell_centre(int x, int fileY)
    {
        int cellY = Rows - 1 - fileY;
        return new Vector3((x + 0.5f) * 0.32f, (cellY + 0.5f) * 0.32f, 0f);
    }
```

(The puff's $-0.04$ is the other builds' +20 px from the cell's top edge, flipped for y-up: $20$ px from the top is $12$ px from the bottom, i.e. 0.04 below centre.)

Then create `GameManager.cs` and attach it to the same `Level` GameObject. It owns the score and listens, in `Start()` — after every `Awake`, so the placement lists already exist:

```csharp
using UnityEngine;

public class GameManager : MonoBehaviour
{
    int _score;

    void Start()
    {
        var level = GetComponent<LevelBuilder>();
        foreach (var goat in level.Goats)
        {
            goat.Stomped += _on_goat_stomped;
            goat.TouchedPlayer += _on_goat_touched;
        }
        foreach (var puff in level.Puffs)
            puff.Collected += _on_puff_collected;

        var player = GameObject.FindWithTag("Player").GetComponent<PlayerController>();
        player.Hurt += () => Debug.Log("Ada is hurt!");
    }

    void _on_goat_stomped(PlayerController player)
    {
        player.StompBounce();
        Debug.Log("Stomped the goat!");
    }

    void _on_goat_touched(PlayerController player)
    {
        player.TakeHurt();
    }

    void _on_puff_collected(Puff puff)
    {
        _score++;
        Debug.Log($"Puff-puff: {_score} / 6");
    }
}
```

Drag `Goat.prefab` and `Puff.prefab` onto LevelBuilder's new Inspector slots. Notice the direction of calls, because it is the idiom: goats and puffs **announce events up** to the manager, the manager **calls down** to Ada (`StompBounce()`, `TakeHurt()`). Nothing reaches sideways.

Save the scene and press **Play**. Walk right: the goat patrols its roof between the gap and the block, chases when you come within 1.6 units on its level, and stops at the gap rather than diving in. Jump on its head to stomp (bounce 4 units/s up); walk into it at ground level to get hurt and respawn at the start. Running into a pit also respawns you. Grab a puff-puff and the Console counts it.

**Done when** all five behaviours — patrol, chase, edge stop, stomp bounce, hurt/respawn, puff count — happen in one run.

## Worked example: stomp or hurt
<!-- bite: 313738c3-c66b-4627-a47e-a8d90ee7b20a -->

The rule from [[game-development/14-character-collisions|core lesson 14]], traced on three contacts. Ada is 0.2 × 0.28 units, the goat 0.24 × 0.20, with its top at $y = 1.16$ units (236 px from the top of the 352 px screen). Ada's feet are her centre $y - 0.14$.

| Ada's centre $y$ | Feet $y$ | $v_y$ | Rule | Result |
|---|---|---|---|---|
| 2.08 | 1.94 → falling onto the top | $-3$ (falling) | falling and feet $\ge 1.16 - 0.04$ at contact | **stomp** |
| 1.10 | 0.96 | $0$ | not falling | **hurt** |
| 1.24 | 1.10 | $-3$ (falling) | falling but $1.10 < 1.12$ — too deep, she hit its side | **hurt** |

![Stomping a goat from above while falling, versus touching it from the side or standing level, which hurts Ada](../../images/gd-stomp-vs-hurt.svg)

The middle row is why velocity matters: overlapping the goat at ground level with $v_y = 0$ is a hurt even though her feet are below its top. The last row is why depth matters: falling, but already sunk past the goat's top edge — she hit its side on the way down.

## Your project so far
<!-- bite: 5e9c4b7e-984a-428c-857d-2240628aef4b -->

```text
rooftop-runner/
├── Assets/Goat.cs / HurtBox.cs     patrol/chase goat, events Stomped, TouchedPlayer
├── Assets/Puff.cs                  pickup, event Collected
├── Assets/GameManager.cs           score, event handlers, prints
├── Assets/LevelBuilder.cs          + G/* placement, Goats/Puffs lists
└── Assets/PlayerController.cs      + Hurt/Jumped events, ResetToSpawn, TakeHurt, StompBounce
```

## Common pitfalls
<!-- bite: eef0efad-3a34-43e4-b695-34a0266f0b1e -->

1. **The goat turns at Ada instead of chasing her.** The raycasts are testing the Default layer (Ada's body is on it), so patrol reads her as a wall. The mask in the script is Ground only — if it was changed, or the tiles are not on Ground ([[game-development/engines/unity/06-the-level-as-a-tilemap|lesson 06]]'s Tilemap layer), the sensors lie.
2. **The goat walks off the edge while chasing.** The patrol `blocked` turn does not run in chase, and the chase edge stop checks `floorAhead` from the down-forward raycast — if its origin/direction was edited so the ray starts inside the floor or shorter than the step past the edge, there is no stop. Chase the code path, not the prefab.
3. **Stomp never triggers; every touch hurts.** Ada's $v_y$ is read after she has landed (the trigger fires on overlap entry, so read it then), or the feet test uses her centre instead of her bottom. Falling onto the goat is the only stomp: $v_y < 0$ *and* feet at or above its top minus 0.04.

## Check your understanding
<!-- bite: 1418f2b0-2751-4835-ba5f-e3a06f840bd6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2a5fcdcc" -->
   The goat is patrolling and Ada appears 2.0 units away on the same level. What happens?

   - [x] Nothing — 2.0 is past the 1.6 notice distance, so it keeps patrolling
   - [ ] It chases, because 2.0 is less than the 2.4 give-up distance
   - [ ] It chases, because same level is all that matters
   - [ ] It turns round and walks away

   <details><summary>Answer</summary>

   Patrol → chase needs ≤ 1.6 units. The 2.4 rule is the *exit* threshold from chase; being between 1.6 and 2.4, the goat keeps whatever state it already had (hysteresis).

   </details>

2. <!-- q: mcq id="1bf6004e" -->
   Ada falls onto the goat with $v_y = -3$ units/s, and her feet are at the goat's top $+0.02$ units when the trigger fires. What happens?

   - [x] Stomp — falling, and feet $1.18 \ge 1.16 - 0.04$
   - [ ] Hurt — any touch while falling is a hurt
   - [ ] Stomp — any touch from above is a stomp, velocity irrelevant
   - [ ] Nothing — triggers cannot detect falling bodies

   <details><summary>Answer</summary>

   The rule is $v_y < 0$ and feet $\ge \text{top} - 0.04$: she is falling, and her feet are still above the goat's top band, so stomp — Ada bounces at $+4$ units/s and the goat is destroyed.

   </details>

3. <!-- q: open id="70a73cf1" -->
   Why do the goat's wall and floor sensors use raycasts instead of reusing the goat's collider?

   <details><summary>Answer</summary>

   Model answer: the body collider answers "what am I touching right now" for movement; the sensors answer "what is about to happen one step ahead" — a wall at feet height and a drop below the next step. A single body collider cannot see empty space ahead of the goat, and the drop check in particular is about where there is *nothing*.

   </details>

## Before moving on
<!-- bite: 2a1d0585-4feb-4c99-8e7f-4d7d862d5f92 -->

You're done when the goat patrols, chases, stops at its gap, dies to a stomp with a bounce, hurts you at ground level, pits respawn you, and the Console has counted six puff-puff across a full run.

**Next:** [[game-development/engines/unity/10-sound-and-volume|Sound and Volume]]. The game has moves and consequences; next it gets a jump blip, a puff ding, and a mixer to mix them on.

## About this lesson
<!-- bite: fd568f2c-85f8-436a-bf11-380edf4e76e4 -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names may differ a little between versions. The goat speeds, notice distances and stomp rule are the shared ones asserted by `scripts/diagrams/gamedev.py`.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
