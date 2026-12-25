---
id: d825ca21-728d-493f-9350-0c9eab419525
---

# The Shopping List and the Clock

**A game needs a way to win and a way to lose.**

## Before you start
<!-- bite: 2fb7b292-c7f0-427f-9114-4f31a59d6ca4 -->

You have [[game-development/engines/unity/17-goats-that-find-their-way|lesson 17]]'s market: Ada, crates, goat with selector, and `_on_goat_bumped()` printing. This lesson replaces that print with the penalty, and adds the HUD, the items and the exit.

After this lesson you will be able to:

- build pickup trigger prefabs and place them from parsed markers;
- run a round state (shopping / won / lost) with a countdown and a hit penalty;
- show list, clock and messages on a Canvas HUD updated from game state.

## What a round's states are
<!-- bite: a164eff8-62c6-4fb6-a75e-7741f2e56e53 -->

What ends a round of Market Maze?

![The goat's behaviour and the round rules share one picture's worth of constants: 120 seconds, minus 10 per bump, items then exit](../../images/gd3-behaviour-tree.svg)

Three states. **Shopping**: clock runs, items collect, goat bumps cost 10 s. **Won**: reached the exit with the full list. **Lost**: clock hit zero. Everything that can happen — item collected, exit entered, goat bumped, clock ticked — is an event or a timer line arriving in `Market.cs`, which owns the state, the remaining list, and the HUD text. The goat already runs home after a bump ([[game-development/engines/unity/17-goats-that-find-their-way|lesson 17]]); the penalty is just Market listening properly.

There are five items on the list, the exit is a green pad, and the clock starts at 120 seconds. These are the same rules as [[game-development/28-game-ai-2-behaviour-trees-and-utility|core lesson 28]].

## Terms used in this lesson
<!-- bite: 56a0088e-c907-48f6-af7d-24df70ac5fb5 -->

1. **Round state**: Round state is the small enum — `Shopping`, `Won`, `Lost` — that gates every rule: the clock only ticks in `Shopping`, bumps only count in `Shopping`, the exit only wins with a complete list.
2. **Trigger pickup**: A trigger pickup is a volume with `isTrigger = true`: `OnTriggerEnter2D`-style entry in 3D fires when Ada walks in, the item announces `Collected`, and destroys itself. No collision response — she walks through and it vanishes.
3. **HUD label**: A HUD label is a `TextMeshProUGUI` under a Canvas ([[game-development/engines/unity/11-menus-the-hud-and-saving|lesson 11]]). Time, list and message are three labels rewritten from state every change.
4. **Scene reload restart**: Restarting by reloading the current scene rebuilds items, goat and clock from `market.txt` — the clean reset ([[game-development/engines/unity/11-menus-the-hud-and-saving|lesson 11]]'s `static` carry is not needed here; there is no title screen to skip).

## Step 1: make the item prefab
<!-- bite: 140464a3-945a-46ab-936f-26b4bb851afe -->

New empty GameObject, renamed `Item3D`, saved as `Assets/Prefabs/Item3D.prefab`:

- `Mesh` (**Sphere**, Position $(0,\ 0.9,\ 0)$, Scale $(0.56,\ 0.56,\ 0.56)$ — the primitive sphere is radius 0.5, so at 0.56 it is a 0.28-radius ball), no material yet (assigned per instance in code);
- on the root: **Sphere Collider**, **Is Trigger** ticked, **Radius** 0.45, **Center** $(0,\ 0.9,\ 0)$.

Attach `Item3D.cs` to the root:

```csharp
using System;
using UnityEngine;

public class Item3D : MonoBehaviour
{
    public event Action<Item3D> Collected;

    public string Code = "";

    public void SetColor(Material material)
    {
        transform.Find("Mesh").GetComponent<MeshRenderer>().sharedMaterial = material;
    }

    void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Player"))
        {
            Collected?.Invoke(this);
            Destroy(gameObject);
        }
    }
}
```

`SetColor` looks the mesh up by path rather than caching it in `Awake`, because Market colours the item right after instantiating it — the fetch-by-path works in both orders. The item destroys itself after announcing; Market cannot collect it twice because it no longer exists. (Unity's `Destroy` is deferred to the end of the frame's physics step, so invoking the event first is safe.)

**Done when** `Item3D.prefab` saves and the script compiles.

## Step 2: the HUD in Market.unity
<!-- bite: 8793fd3c-3a85-421d-b3ee-1293150d5954 -->

Add a **UI → Canvas** named `UI` with **Canvas Scaler** Reference Resolution $(960,\ 540)$, and three **Text - TextMeshPro** labels: `TimeLabel` (anchored top-left, offsets 8, −8, text "Time: 120"), `ListLabel` (offsets 8, −28), and `MessageLabel` (anchor Middle Center, size 480 × 24, Horizontal Alignment Center). Dark text colour `1A3366` as in [[game-development/engines/unity/11-menus-the-hud-and-saving|lesson 11]]. (The TMP import from [[game-development/engines/unity/11-menus-the-hud-and-saving|lesson 11]] covers this scene too — same project.)

**Done when** the three labels exist under `UI`.

## Step 3: items, exit, state and clock in Market.cs
<!-- bite: 85521edf-410a-400f-b582-35c57a9f6850 -->

Add the restart key first: in `Update`, poll the Input System keyboard directly — `Keyboard.current.rKey.wasPressedThisFrame` (add `using UnityEngine.InputSystem;` and `using UnityEngine.SceneManagement;` at the top of the file, beside the existing usings) — no action asset needed for one key. ([[game-development/engines/unity/11-menus-the-hud-and-saving|Lesson 11]]'s pause action exists because it must fire while time is frozen; this restart reloads unconditionally, and a polled read is enough. It is the one place this course polls a key instead of subscribing an action — say so in code review, don't copy it blindly.)

Then the constants, state and new Inspector slots at the top of `Market.cs` (`itemPrefab` and the three HUD labels are dragged in from Steps 1–2), and the five shared item materials built once:

```csharp
    const float RoundSeconds = 120f;
    const float HitPenalty = 10f;

    public GameObject itemPrefab;       // drag Item3D.prefab here
    public TMPro.TMP_Text timeLabel;    // drag Step 2's labels here
    public TMPro.TMP_Text listLabel;
    public TMPro.TMP_Text messageLabel;

    static readonly Dictionary<string, string> ItemNames = new()
    {
        { "T", "Tomato" }, { "Y", "Yam" }, { "O", "Onion" }, { "R", "Rice" }, { "F", "Fish" },
    };
    static readonly Dictionary<string, Color> ItemColours = new()
    {
        { "T", new Color(0.86f, 0.15f, 0.15f) }, { "Y", new Color(0.63f, 0.38f, 0.03f) },
        { "O", new Color(0.66f, 0.33f, 0.97f) }, { "R", new Color(0.96f, 0.96f, 0.95f) },
        { "F", new Color(0.22f, 0.74f, 0.97f) },
    };

    enum RoundState { Shopping, Won, Lost }
    RoundState _state = RoundState.Shopping;
    float _timeLeft = RoundSeconds;
    readonly List<string> _remaining = new();
    readonly Dictionary<string, Material> _itemMaterials = new();
```

At the end of `Start()` (after the goat placement — and the goat's `Bumped` connection from [[game-development/engines/unity/17-goats-that-find-their-way|lesson 17]] stays as it is, one connection; this step only replaces what the handler *does*), place items and exit:

```csharp
        _place_items();
        _place_exit();
        _update_hud();
```

Add the placement, state and handler functions:

```csharp
    Material _make_material(Color color)
    {
        var shader = Shader.Find("Universal Render Pipeline/Lit");
        var material = new Material(shader);
        material.color = color;
        material.SetFloat("_Smoothness", 0.9f);
        return material;
    }

    void _place_items()
    {
        foreach (var item in Items)
        {
            if (!_itemMaterials.TryGetValue(item.Code, out var material))
            {
                material = _make_material(ItemColours[item.Code]);
                _itemMaterials[item.Code] = material;
            }
            var node = Instantiate(itemPrefab).GetComponent<Item3D>();
            node.Code = item.Code;
            node.SetColor(material);
            node.transform.position = item.World;
            node.transform.SetParent(transform);
            _remaining.Add(item.Code);
            node.Collected += _on_item_collected;
        }
    }

    void _place_exit()
    {
        var exit = new GameObject("Exit");
        exit.transform.position = ExitPosition;
        exit.transform.SetParent(transform);
        var col = exit.AddComponent<BoxCollider>();
        col.isTrigger = true;
        col.size = new Vector3(1.6f, 1f, 1.6f);
        col.center = new Vector3(0f, 0.5f, 0f);
        var pad = GameObject.CreatePrimitive(PrimitiveType.Cube);
        pad.name = "Pad";
        pad.transform.position = new Vector3(0f, 0.05f, 0f);
        pad.transform.localScale = new Vector3(1.6f, 0.1f, 1.6f);
        pad.GetComponent<MeshRenderer>().sharedMaterial = _make_material(new Color(0.25f, 0.75f, 0.35f));
        pad.transform.SetParent(exit.transform);
        exit.AddComponent<ExitPad>().Entered += _on_exit_entered;
    }

    void Update()
    {
        if (Keyboard.current.rKey.wasPressedThisFrame)
        {
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
            return;
        }
        if (_state == RoundState.Shopping)
        {
            _timeLeft = Mathf.Max(0f, _timeLeft - Time.deltaTime);
            if (_timeLeft <= 0f)
                _finish(false, "The market has closed!");
            _update_hud();
        }
    }

    void _on_item_collected(Item3D item)
    {
        if (_state != RoundState.Shopping)
            return;
        _remaining.Remove(item.Code);
        if (_remaining.Count == 0)
            messageLabel.text = "All items! Get to the green exit!";
        else
            messageLabel.text = $"Got the {ItemNames[item.Code]}! {_remaining.Count} to go.";
        _update_hud();
    }

    void _on_exit_entered()
    {
        if (_state != RoundState.Shopping)
            return;
        if (_remaining.Count == 0)
            _finish(true, "Shopping done!");
        else
            messageLabel.text = $"You still need: {string.Join(", ", _remaining)}";
    }

    void _on_goat_bumped(Goat3D goat)
    {
        if (_state != RoundState.Shopping)
            return;
        _timeLeft = Mathf.Max(0f, _timeLeft - HitPenalty);
        messageLabel.text = "Goat bump! -10 seconds";
        if (_timeLeft <= 0f)
            _finish(false, "The market has closed!");
        _update_hud();
    }

    void _finish(bool won, string message)
    {
        _state = won ? RoundState.Won : RoundState.Lost;
        messageLabel.text = message;
        _update_hud();
    }

    void _update_hud()
    {
        timeLabel.text = $"Time: {Mathf.CeilToInt(_timeLeft)}";
        var lines = "Shopping list:";
        foreach (var code in ItemNames.Keys)
        {
            string mark = _remaining.Contains(code) ? "[ ]" : "[x]";
            lines += $"\n{mark} {ItemNames[code]}";
        }
        listLabel.text = lines;
    }
```

And the exit's trigger forwarder, mirroring [[game-development/engines/unity/11-menus-the-hud-and-saving|lesson 11]]'s `Flag` — create `ExitPad.cs`:

```csharp
using System;
using UnityEngine;

public class ExitPad : MonoBehaviour
{
    public event Action Entered;

    void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Player"))
            Entered?.Invoke();
    }
}
```

Notes on the traps inside. `_remaining` is filled during `_place_items`, after `SetColor` — any order where the item is coloured before it can be walked into works, because `SetColor` fetches the mesh by path, not an `Awake`-cached reference. The goat-bump handler is [[game-development/engines/unity/17-goats-that-find-their-way|lesson 17]]'s, with its `Debug.Log` replaced by the penalty — and it guards on `Shopping`, so bumps after the round ends are free. The clock ticks in `Update` on Market, but only in `Shopping`. The scene reload for **R** needs `Market` in Build Settings — Step 1 of [[game-development/engines/unity/13-into-3d|lesson 13]] already put it there (restart is exactly why that step exists).

Drag labels into the three new slots (`timeLabel`, `listLabel`, `messageLabel`), plus `itemPrefab` into its slot. Save and press **Play**. Collect four items (message counts down), step on the exit early (it lists what is missing), take a goat bump (−10 s on the clock), finish the list, exit to win. Press **R** to restart. To test losing without waiting two minutes, temporarily set `RoundSeconds` to 15, run the clock out, then put 120 back.

**Done when** a full round can be won and lost, bumps cost exactly 10 seconds once each, and **R** restarts cleanly.

## Worked example: the clock after a bump
<!-- bite: 56dc324a-2502-4d21-aa54-1ad81c7c0d65 -->

**Formula:** time left $= \text{round seconds} - \text{elapsed} - \text{penalties}$

**What we know:** round 120 s, elapsed 37.5 s, one goat bump at −10 s.

**What we want:** time left $= ?$

**Put in the values:**

$$120 - 37.5 - 10 = 72.5 \text{ s}$$

The HUD shows `Time: 73` (it rounds up with `CeilToInt`, so the last second displays until it truly expires). Every further bump subtracts another 10; the state flips to `Lost` the tick the result reaches 0.

## Your project so far
<!-- bite: 12c2d0d3-28bb-4c77-85ff-9fd52b02d829 -->

```text
rooftop-runner/
├── Assets/Prefabs/Item3D.prefab    sphere pickup, event Collected, SetColor()
├── Assets/ExitPad.cs               trigger, event Entered
├── Assets/Scenes/Market.unity      + UI (Time/List/Message labels)
└── Assets/Market.cs                round state, items+exit placement,
                                     clock, -10s penalty, restart on R
```

## Common pitfalls
<!-- bite: f4a1c29c-f058-4adf-bb9c-10197f20073d -->

1. **Items never collect.** The item was coloured and positioned but its trigger is off, or Ada is not tagged **Player** on the *MarketPlayer* prefab ([[game-development/engines/unity/15-a-third-person-character-and-camera|lesson 15]] Step 2 — the 2D player's tag does not carry into this scene's prefab). Both trigger and tag are one checkbox each; both fail silently — the Console will not tell you a compare missed. Check the shape (`isTrigger` on the root Sphere Collider) and the tag together.
2. **The penalty fires twenty times.** `_on_goat_bumped` is subscribed twice ([[game-development/engines/unity/17-goats-that-find-their-way|lesson 17]]'s connection plus Step 3's), or the `Shopping` guard was dropped and the round-over goat keeps taxing a finished clock. One connection, guarded handler.
3. **Restart throws or does nothing.** `Market` is missing from Build Settings ([[game-development/engines/unity/13-into-3d|lesson 13]] Step 1), so `LoadScene` cannot resolve the index — or the reload happened while an exception in `Start` left `_remaining` half-filled. The Console names the scene error; read it first.

## Check your understanding
<!-- bite: a2174b3f-4c97-48d6-8055-267c4b334d82 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f4f1a0a2" -->
   Elapsed time is 37.5 s with one goat bump. What does the clock show?

   - [x] 73 seconds (72.5 rounded up)
   - [ ] 82 seconds
   - [ ] 72 seconds
   - [ ] 110 seconds

   <details><summary>Answer</summary>

   $120 - 37.5 - 10 = 72.5$, displayed with `CeilToInt` as 73. The bump is a flat −10, not scaled by anything.

   </details>

2. <!-- q: mcq id="e9990273" -->
   Ada steps on the green exit with two items still on the list. What happens?

   - [x] A message lists what is missing; the round continues
   - [ ] She wins anyway — reaching the exit is the goal
   - [ ] She loses 10 seconds, like a goat bump
   - [ ] The exit refuses her by pushing her out

   <details><summary>Answer</summary>

   `_on_exit_entered` checks `_remaining.Count == 0` first: not empty, so it names the missing items and the state stays `Shopping`. The exit only wins a complete list.

   </details>

3. <!-- q: open id="8636f75b" -->
   Why does the item destroy itself (`Destroy(gameObject)`) inside its own trigger handler, rather than Market destroying it in the `Collected` handler?

   <details><summary>Answer</summary>

   Model answer: either place works for a single collection, but self-destruction makes double-collection impossible by construction — the item is gone the instant it announces. It also keeps the rule "a pickup exists once" inside the pickup, so Market never has to track which items are still alive. (In Unity the destroy is deferred to the end of the physics step/frame cleanup, so invoking the event first is safe.)

   </details>

## Before moving on
<!-- bite: ddb3e6fb-e20e-48dd-a66a-d289d25a3800 -->

You're done when a full round wins and loses correctly, a bump costs exactly ten seconds once, and **R** deals a fresh market.

**Next:** [[game-development/engines/unity/19-performance-and-shipping-market-maze|Performance and Shipping Market Maze]]. The game is complete; next it gets fast (one instanced draw for 63 stalls) and shipped to itch.io.

## About this lesson
<!-- bite: 141f7b6d-8714-4c71-b177-f03bfd8fa11e -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names may differ a little between versions. The round numbers (120 s, −10 s, five items, exit rule) are the shared ones asserted by `scripts/diagrams/gamedev3d.py`, from the Canvas build's round lab.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
