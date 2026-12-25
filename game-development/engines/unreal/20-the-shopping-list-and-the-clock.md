---
id: 0eb6e7bc-1740-4dc5-bd51-e6237064dd27
---

# The Shopping List and the Clock

**The goat only matters when being bumped costs you something.**

## Before you start
<!-- bite: ef0192cf-54d5-4b0f-9e7e-baf4f03b2809 -->

You have [[game-development/engines/unreal/19-behaviour-trees|lesson 19]]'s market: Ada spawned from the builder's `SpawnPoint`, crates to shove, goat navigating with a Behaviour Tree, and `OnBumped` printing. [[game-development/30-tools-and-production|Core lesson 30]] covered round rules; the constants here are the shared ones.

After this lesson you will be able to:

- place coloured item pickups from the builder's item arrays and collect them through a dispatcher;
- run a round state machine (SHOPPING / WON / LOST) with a 120 s clock in a GameMode;
- charge the goat's bump as a flat −10 s penalty, once per bump.

## What a round's states are
<!-- bite: 6bf7c2e0-f602-405c-b644-8de9d4b3d193 -->

What ends a round of Market Maze?

![The goat's behaviour and the round rules share one picture's worth of constants: 120 seconds, minus 10 per bump, items then exit](../../images/gd3-behaviour-tree.svg)

Three states. **Shopping**: clock runs, items collect, goat bumps cost 10 s. **Won**: reached the exit with the full list. **Lost**: clock hit zero. Everything else — HUD text, exit behaviour, the penalty — checks the state before acting. The items themselves are dumb triggers; the GameMode is the only thing that knows the rules.

There are five items on the list, the exit is a green pad, and the clock starts at 120 seconds. The items are placed from the data [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]]'s builder saved.

## Terms used in this lesson
<!-- bite: efc11ebe-a825-45ce-8063-7c9f35e00d3a -->

1. **Round state**: Round state is the small enum — `SHOPPING`, `WON`, `LOST` — that gates every rule: the clock only ticks in `SHOPPING`, bumps only count in `SHOPPING`.
2. **Dispatcher pickup**: A pickup with an Event Dispatcher (`OnCollected`) that fires when Ada overlaps it. The GameMode binds to each spawned item; the item announces, the GameMode updates the list and frees nothing — the item destroys itself.
3. **GameMode (again)**: As in Rooftop Runner's [[game-development/engines/unreal/12-menus-the-hud-and-saving|lesson 12]], the GameMode owns the run: state, clock, remaining list, HUD. This project's GameMode is new: it also owns spawning the items at BeginPlay.

## Step 1: five item materials, BP_Item3D, BP_ExitPad
<!-- bite: a2e70257-fc5e-4a0d-86d5-c03bdcc21288 -->

Create five simple colour Materials ([[game-development/engines/unreal/02-your-first-level|lesson 02]]'s way), in `Content/Materials/`: `M_ItemT` `DB2626` (tomato red), `M_ItemY` `A16108` (yam brown), `M_ItemO` `A854F7` (onion purple), `M_ItemR` `F2F2F1` (rice white), `M_ItemF` `38BCF7` (fish blue).

**`BP_Item3D`** (parent Actor):

- `Body` (**StaticMeshComponent**): engine sphere, scale $(0.56, 0.56, 0.56)$, relative location $(0, 0, 90)$ — a 56 cm ball floating at waist height over its cell.
- `Pickup` (**SphereComponent**): radius $60$, at $(0, 0, 90)$, Overlap Pawn only, overlap events on.
- Variable **Item Code** (String). Event Dispatcher **OnCollected**.
- `Pickup`'s **On Component Begin Overlap**: cast Other Actor to Character; on success **Call OnCollected**, then **Destroy Actor** (self). It frees itself; whoever collected it announces upward first.

**`BP_ExitPad`** (parent Actor):

- `Pad` (**StaticMeshComponent**): engine cylinder, scale $(1.8, 1.8, 0.12)$, green material `M_Flag`-style (make `M_Exit` hex `22C55E`), relative location $(0, 0, 6)$.
- `Trigger` (**BoxComponent**): extent $(90, 90, 50)$, overlap Pawn only.
- Overlap: cast Character → **Get Game Mode** → cast `BP_MarketGameMode` → call its `TryExit` function (Step 3).

**Done when** both Blueprints compile and the five item materials exist.

## Step 2: BP_MarketGameMode and its HUD
<!-- bite: cb66ca44-efe5-4e55-9a51-5747916e0e79 -->

Enum **E_RoundState** (`SHOPPING`, `WON`, `LOST`). Widget **`WBP_MarketHUD`** (UserWidget): TextBlocks `TimeText` ("Time: 120" at $(8,8)$), `ListText` at $(8, 36)$, `MessageText` at $(8, 64)$ — all Is Variable — with setter custom events `SetTime` (Integer), `SetList` (Text), `SetMessage` (Text) doing label + value as in [[game-development/engines/unreal/12-menus-the-hud-and-saving|lesson 12]].

**`BP_MarketGameMode`** (parent GameModeBase):

- Class Defaults: **Default Pawn Class** → the template's `ThirdPersonCharacter`; **Start With Tick Enabled** ticked (the clock lives in Tick).
- Variables: **State** (`E_RoundState`, default `SHOPPING`), **TimeLeft** (Float, default $120$), **Remaining** (Array of String), **HUD** (`WBP_MarketHUD`), **Builder** (`MarketBuilder` reference).
- World Settings → **GameMode Override** = `BP_MarketGameMode`. Place a **PlayerStart** at $(-900, -700, 96)$ — the `P` cell — and delete the Level Blueprint's manual character spawn from [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]] (the GameMode now owns the pawn; the builder still builds the stalls at its own BeginPlay).

**Done when** the GameMode overrides the level, a PlayerStart marks `P`, and the manual spawn chain is deleted.

## Step 3: items, clock, exit and penalty in the GameMode
<!-- bite: 7c485b28-1800-4910-a258-24f761f2881c -->

**BeginPlay:**

1. **Get All Actors Of Class** `MarketBuilder` → first → store in `Builder`.
2. `Remaining` = Builder's `ItemCodes` (**Copy** the array).
3. **For Loop** over `Builder.ItemPoints` (index from $0$): **Spawn Actor** `BP_Item3D` at ItemPoints[i] + $(0, 0, 0)$ (the ball's height is in its component), via the loop's index also **Get** ItemCodes[i]; on the spawned actor **Set Item Code** and set its `Body` material by a **Switch on String** over the code to `M_ItemT/Y/O/R/F`; then **Bind Event OnCollected** on it to the handler below (one binding per item — the loop does it).
4. Create `WBP_MarketHUD`, Add to Viewport, `SetList` with the full list text (helper in Step 4), `SetTime(120)`.

**Handlers and functions:**

- **`OnItemCollected`** (bound per item; input: the item): cast sender to `BP_Item3D` for its code; if `State != SHOPPING`, return. **Remove Item** the code from `Remaining`. HUD `SetMessage`: `Got the <Name>! <n> to go.` (or, at zero remaining: `All items! Get to the green exit!`). HUD `SetList` refreshed.
- **`TryExit`:** if `State != SHOPPING`, return. If `Remaining` is empty → `State = WON`, message `All items! You made it — time to spare!` with the seconds left. Else message names what's missing (`Still need: Yam, Fish`) and state stays SHOPPING.
- **`ApplyBumpPenalty`:** if `State == SHOPPING`: `TimeLeft −= 10`, message `Goat bump! −10 s`.
- **Tick:** if `State == SHOPPING`: `TimeLeft −= DeltaTime`; HUD `SetTime` to **Ceil(TimeLeft)**; if `TimeLeft ≤ 0`: `TimeLeft = 0`, `State = LOST`, message `Out of time! Press R to retry.`

**The penalty's caller:** in `BP_GoatAIController.OnBumped` (it already owns the bump cooldown, so the shot can't double-fire), add after setting the home timer: **Get Game Mode** → cast `BP_MarketGameMode` → **ApplyBumpPenalty**. One caller, one cooldown, one charge.

**Restart:** in the template character's Event Graph add a **Keyboard R** key event → cast GameMode → **RestartRound**: **Open Level** `/Game/Maps/L_Market`. Reloading rebuilds items, list, clock and goat from the builder — the clean reset, as in [[game-development/engines/unreal/12-menus-the-hud-and-saving|lesson 12]].

**Done when** the GameMode compiles with item spawning, both handlers, the clock Tick, and R restarts the round.

## Step 4: names for the list
<!-- bite: 66bc9ad9-7ce3-4338-898e-a5b86ec51a08 -->

A helper function **`ItemName(Code)`** on the GameMode: **Switch on String** — `T`→Tomato, `Y`→Yam, `O`→Onion, `R`→Rice, `F`→Fish, default the code itself. `SetList`'s text builds by looping `Remaining` and appending `☐ Name` lines (crossed-out items simply absent — the list shrinks as you collect, the message counts what's left).

**Done when** `ItemName` compiles and the HUD list shows five named items at start, shrinking as they are collected.

## Step 5: play the round
<!-- bite: 74c04ef1-a87f-4dac-868e-1e25e54ebe43 -->

Save and press **Play**. Collect four items (message counts down, list shrinks), step on the exit early (it names the missing items), take a goat bump (clock drops 10 s, goat runs home), finish the list, exit green: win message with seconds to spare. Press **R**: fresh round. Let the clock die: `Out of time!`.

**Done when** the whole round — items, early exit refusal, bump penalty, win, loss, restart — works in one session.

## Worked example: the clock after a bump
<!-- bite: 0c0d6452-5351-415a-90bf-29c563702f20 -->

The clock is what is left of 120 after elapsed time and flat penalties.

**Formula:** time left $= 120 - \text{elapsed} - 10 \times \text{bumps}$

**What we know:** round 120 s, elapsed 37.5 s, one goat bump.

**What we want:** time left $= ?$

$$120 - 37.5 - 10 = 72.5 \text{ s}$$

Displayed with **Ceil** as 73 — the HUD shows whole seconds counting down, and a displayed 1 means “somewhere in the last second”, which is exactly how a player reads it.

## Your project so far
<!-- bite: 38b2f56c-8733-4f92-bb6b-89f2f2faa596 -->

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
    │   └── L_Market           builder, nav bounds, crates, goat, PlayerStart,
    │                          BP_ExitPad at (-100, 900, 0); GameMode Override set
    ├── Blueprints/
    │   ├── BP_MarketGameMode  round state, clock, items spawn/bind, exit, penalty, R
    │   ├── BP_Item3D          sphere pickup, Item Code, OnCollected dispatcher
    │   ├── BP_ExitPad         green pad → TryExit
    │   ├── BP_GoatAIController + ApplyBumpPenalty call in OnBumped
    │   ├── BP_Goat3D / BP_Crate
    │   └── ThirdPersonCharacter (template) + Keyboard R restart
    ├── AI/                    BB_Goat, BT_Goat
    ├── UI/
    │   └── WBP_MarketHUD      Time/List/Message setters
    ├── Enums/                 E_RoundState
    └── Materials/             stalls/awnings/ground/crate/goat + M_ItemT/Y/O/R/F, M_Exit
```

Market Maze is a game with rules, to win or lose in two minutes. One lesson remains: profile it, instance the stalls, and ship it — the same discipline that shipped Rooftop Runner, now with draw calls to answer for.

## Common pitfalls
<!-- bite: 54f0ebd7-6bfd-4549-9df8-7e55200fb646 -->

1. **Items never collect.** The GameMode binds `OnCollected` *after* the item could already overlap Ada (binding happens in the spawn loop — keep it there, in the same iteration that spawns), or the item's own overlap cast expects the template pawn class instead of generic Character. Generic Character, bind-at-spawn.
2. **The penalty fires twenty times.** `ApplyBumpPenalty` is called from the goat's overlap *and* from `OnBumped`, or the controller's bump cooldown was bypassed. One caller: `OnBumped`, behind its cooldown — Step 3 is explicit about this because the double-charge is the natural first wiring.
3. **The clock shows 119 at start, or never dies.** `SetTime` is fed the raw float (truncated) instead of Ceil, or the LOST check is `TimeLeft == 0` on a float that steps past it. Ceil for display; `≤ 0` for loss — both in Step 3.

## Check your understanding
<!-- bite: c3ff00e4-b004-45fd-a5c7-4f8becb4a3d3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3b046995" -->
   Elapsed time is 37.5 s with one goat bump. What does the clock show?

   - [x] 73
   - [ ] 72
   - [ ] 82
   - [ ] 120

   <details><summary>Answer</summary>

   $120 - 37.5 - 10 = 72.5$, displayed with Ceil as 73. The bump is a flat −10, not scaled by anything.

   </details>

2. <!-- q: mcq id="4548f02a" -->
   Ada steps on the green exit with two items still on the list. What happens?

   - [x] A message naming the missing items; the state stays SHOPPING
   - [ ] She wins anyway — reaching the exit is the goal
   - [ ] She loses — the exit only accepts complete lists, so early means out
   - [ ] Nothing — the exit ignores her until the list is empty

   <details><summary>Answer</summary>

   `TryExit` checks `Remaining` first: not empty, so it names the missing items and the state stays SHOPPING. The exit only wins a complete list.

   </details>

3. <!-- q: open id="4fc56b1a" -->
   Why does the item free itself (`Destroy Actor`) inside its own overlap handler, rather than the GameMode freeing it in the collected handler?

   <details><summary>Answer</summary>

   Model answer: the item knows it was touched and that its one job is done — self-destruction keeps every pickup's lifecycle in one place, so the GameMode handler only maintains rules (list, message, state). If the GameMode freed items, its handler would need the item reference and a destroy call per pickup type; a new pickup kind would need new GameMode code instead of just a new Blueprint.

   </details>

## Before moving on
<!-- bite: 944ce1b8-9fb9-4958-a972-c54baec83ab5 -->

You're done when the full round works — collect, refuse early exit, bump penalty, win with time to spare, lose to the clock, restart with R.

**Next:** [[game-development/engines/unreal/21-performance-and-shipping-market-maze|Performance and Shipping Market Maze]]. The game is complete; next it gets profiled, its 63 stalls become two instanced draws, and it ships.

## About this lesson
<!-- bite: 8d65c3d2-c357-4655-98d3-d2b01bc7d316 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so node names may differ a little between versions.
- **Level:** intermediate. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
