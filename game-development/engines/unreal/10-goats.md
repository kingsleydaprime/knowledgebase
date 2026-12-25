---
id: 375b687f-5ee7-4ae7-a6f5-96a5df7f8a75
---

# Goats: Patrol, Chase and Stomp

**An enemy only needs two moods to feel alive: calm and chasing.**

## Before you start
<!-- bite: cd0af499-8059-45e8-9e92-4e96fa89b2a1 -->

You have [[game-development/engines/unreal/09-flipbooks-and-animation|lesson 09]]'s project: animated Ada on the tile level, camera following. The level file already marks where everything goes: `G` at tile $(12, 7)$ is the goat's roof, and the six `*` cells are the puff-puffs.

After this lesson you will be able to:

- run a two-state patrol/chase machine with hysteresis (notice at 160 cm, give up at 240 cm);
- sense walls and floor edges with line traces in Tick;
- tell a stomp from a hurt by velocity and heights, and collect pickups with overlap events.

## What the goat senses
<!-- bite: c3fd4dcd-10fd-4819-9517-9c46ce9e3b94 -->

How does a goat know where Ada is, and where the edge of the roof is?

![The goat patrols between the gap at column 9 and the wall at column 15, turning round at each](../../images/gd-goat-patrol.svg)

A patrolling goat has to answer two questions every tick: *is there a wall ahead of my feet?* and *is there floor under the space ahead of me?* In Blueprint those are two **line traces** — rays cast from the goat, reported as hit or miss. Both traces start from points offset in the goat's facing direction, so flipping the facing variable flips both rays without moving any of them.

![The goat state machine: patrol becomes chase when Ada is within 160 cm on its level; chase goes back to patrol past 240 cm, and the gap between 160 and 240 is what stops flickering](../../images/gd-goat-states.svg)

Contact is separate from senses. A `BoxComponent` named `HurtBox` overlaps Ada without colliding with her, and its begin-overlap event is where stomp-or-hurt is judged: falling onto the goat from above bounces; touching it any other way hurts.

The two states come from [[game-development/13-enemy-state-machines|core lesson 13]]. The goat and the puff-puff pickups both tell Ada what happened through **custom events**.

## Terms used in this lesson
<!-- bite: fac5d737-6017-4753-b18a-c5712933d668 -->

1. **State machine**: A state machine is variables plus rules for changing them. Ours has two states, `PATROL` and `CHASE`, in a user-defined enum, and the rules are the 160/240 cm distances.
2. **Hysteresis**: Hysteresis is using different thresholds to enter and leave a state — chase starts at 160 cm but only ends past 240 cm. The gap stops the goat flickering between states when Ada hovers at one distance.
3. **Line trace**: A line trace casts a ray between two points and reports what it hits. Our wall and floor traces, against the WorldStatic channel (the tiles), are the goat's eyes.
4. **Overlap event**: An overlap event fires when a component's volume intersects another's, without any collision response. `HurtBox` overlapping Ada is the stomp/hurt trigger; the puff's box overlapping Ada is a collection.
5. **Custom event**: A custom event is a named message you define on a Blueprint (`Hurt`, `StompBounce`, `CollectPuff` on `BP_Ada`) that other Blueprints call on it. Goats and puffs announce; Ada decides what happens to her.

## Step 1: BP_Ada gains the events everything calls
<!-- bite: 069865c4-d963-4da1-baf1-572610eb28cd -->

Before the goat exists, give Ada the three custom events and the pit check (right-click the Event Graph → **Add Custom Event** for each). Variables first: **Spawn Location** (Vector), set in `BeginPlay` to her own **Get Actor Location**; **Score** (Integer, default $0$).

- **`Hurt`** → **Set Actor Location** to `Spawn Location`, then **Launch Character** with velocity $(0, 0, 0)$ and both overrides ticked (kill her momentum wherever she fell). Print `Ada is hurt!`
- **`StompBounce`** → **Launch Character** with velocity $(0, 0, 400)$, Z Override ticked, XY Override unticked (keep her horizontal speed, trade the fall for a 400 cm/s bounce — the $y$-down builds' $-400$, sign flipped for $z$ up).
- **`CollectPuff`** → `Score = Score + 1`, then **Print String** with `Puff-puff: ` + Score + ` / 6` (append nodes) — for now the Output Log is the scoreboard; [[game-development/engines/unreal/12-menus-the-hud-and-saving|lesson 12]] puts it on screen.

Then extend Ada's existing `Event Tick` (the jump timers stay): if her location **Z < −50** (below the level's bottom, i.e. down a pit), call her own **Hurt** event. A fall is a hurt, whoever detected it.

**Done when** `BP_Ada` compiles with the three custom events, `Spawn Location` recorded at BeginPlay, and the pit check in Tick.

## Step 2: make BP_Goat
<!-- bite: 33af9848-3373-4e11-b260-b5b469be6135 -->

Create a **User Defined Enum** `E_GoatState` with entries `PATROL`, `CHASE`. Then a Blueprint Class with parent **Character**, name it `BP_Goat`:

Components:

- `CapsuleComponent`: **Capsule Radius** $12$, **Capsule Half Height** $10$ — the goat's $24 \times 20$ box.
- `Body` (**StaticMeshComponent**): engine cube, scale $(0.24, 0.24, 0.20)$, material grey (make `M_Goat`, hex `6B7280`, the `M_Sky` way), relative location $(0, 0, 0)$.
- `HurtBox` (**BoxComponent**): extent $(14, 14, 12)$ (half-extents, so $28 \times 28 \times 24$ — a little larger than the body), collision **Overlap Pawn only**, **Generate Overlap Events** ticked.

Variables: **State** (`E_GoatState`, default `PATROL`), **Direction** (Float, default $1$).

Movement component: Gravity Scale $1.84$ (same world as Ada), Orient Rotation to Movement **unticked**, Max Walk Speed $60$ (patrol; Tick changes it).

**Done when** `BP_Goat` saves with capsule, body, hurt box, the enum variable and both float variables.

## Step 3: the goat's brain, in Tick
<!-- bite: f499b52f-2718-4b4a-9e6c-5f5edb75a074 -->

In `BP_Goat`'s Event Graph, **Event Tick** does senses, state, then movement. Constants: patrol speed $60$, chase speed $110$, notice $160$, give up $240$, same-level $48$ — the shared numbers.

1. **Locate Ada:** **Get Player Character (0)** → location. Compute `dx = Ada.X − Goat.X`, `dz = Ada.Z − Goat.Z` (Subtract nodes). `SameLevel = |dz| < 48`.
2. **Sense:** build the facing vector $F = (\text{Direction}, 0, 0)$ once (Make Vector). Two **Line Trace By Channel** nodes, channel **WorldStatic**, Trace Complex unticked, **Draw Debug Line** ticked for this lesson (you will see the rays; untick it when they annoy you):
   - *Wall trace:* Start = GoatLocation + $F \times 16 + (0, 0, 10)$; End = GoatLocation + $F \times 30 + (0, 0, 10)$. `Blocked` = its **Blocking Hit**.
   - *Floor trace:* Start = GoatLocation + $F \times 20 + (0, 0, 12)$; End = GoatLocation + $F \times 20 + (0, 0, -20)$. `FloorAhead` = its Blocking Hit.
3. **State rules** (Branch nodes):
   - If `State == PATROL` and `SameLevel` and $|dx| \le 160$: `State = CHASE`.
   - Else if `State == CHASE` and (not `SameLevel` or $|dx| > 240$): `State = PATROL`.
   - In `CHASE`, also set `Direction` to the sign of `dx` — she turns to face Ada.
4. **Move:**
   - Speed: set the movement component's **Max Walk Speed** to $110$ in CHASE, $60$ in PATROL.
   - In `PATROL`: if `Blocked`, `Direction = −Direction`. Then **Add Movement Input** with vector $F$ (rebuilt after any flip).
   - In `CHASE`: **Add Movement Input** with $F$ only if `FloorAhead` — at a drop the goat stops rather than chasing Ada into the pit. (She still turns around in patrol via the wall trace and the roof's step; the edge rule is chase-only, as in the other builds.)

**Done when** `BP_Goat` compiles with the traces, the two state branches, and the speed/input logic.

## Worked example: stomp or hurt
<!-- bite: 61db5e71-5d95-474b-ad59-5e763ffd47f3 -->

The `HurtBox` overlap judges Ada by two facts: is she **falling** (velocity Z below zero — $z$ is up here, so falling means negative), and are her feet at or above the goat's top, within a 4 cm tolerance? The goat stands at centre $(400, 0, 106)$: feet $96$, top $116$. Ada's bottom is her centre Z minus half-height 14.

| Ada centre Z | Ada bottom | Velocity Z | Falling and bottom $\ge 116 - 4$? | Result |
|---|---|---|---|---|
| 132 | 118 | −300 (falling) | falling and $118 \ge 112$ | **stomp** |
| 106 | 92 | 0 | not falling | **hurt** |
| 122 | 108 | −300 (falling) | falling but $108 < 112$ — too deep | **hurt** |

![Stomping a goat from above while falling, versus touching it from the side or standing level, which hurts Ada](../../images/gd-stomp-vs-hurt.svg)

The middle row is why velocity matters: overlapping the goat at ground level with $v_z = 0$ is a hurt even though her feet are below its top. The last row is why depth matters: falling *alongside* the goat and clipping its side is a hurt, not a stomp — she landed beside it, not on it.

## Step 4: stomp or hurt, on overlap
<!-- bite: 4aa3e9e4-b630-4f13-b244-81addbe66bcd -->

On `BP_Goat`, select `HurtBox` in the Components panel and add its **On Component Begin Overlap** event:

1. **Cast** `Other Actor` to `BP_Ada`. If the cast fails, do nothing more (something else touched the goat).
2. From the casted Ada: **Get Velocity** (Z), her location (Z, minus 14 for her bottom), and the goat's top (own location Z + 10).
3. Branch on the worked example's rule — `Velocity Z < 0` **and** `AdaBottom >= GoatTop − 4`:
   - **True (stomp):** call Ada's `StompBounce` custom event, then **Destroy Actor** (self) — the goat is gone.
   - **False (hurt):** call Ada's `Hurt` custom event.

**Done when** the overlap event compiles with the cast, the rule, and both branches wired.

## Step 5: make BP_Puff
<!-- bite: 31ce2738-dae0-4179-8f3f-4927dbd128ac -->

A Blueprint Class with parent **Actor**, name it `BP_Puff`:

- `Body` (**StaticMeshComponent**): engine sphere, scale $(0.12, 0.12, 0.12)$ — the sphere mesh is 100 cm across, so this draws a 12 cm puff — material gold `M_Puff` hex `EAB308`, relative location $(0, 0, 0)$.
- `Pickup` (**SphereComponent**): radius $16$, collision **Overlap Pawn only**, overlap events on.

Its **On Component Begin Overlap** (on `Pickup`): cast Other Actor to `BP_Ada`; on success call her `CollectPuff` event, then **Destroy Actor** (self). The puff announces itself once and frees itself; whoever collects it announces upward, Ada decides.

**Done when** `BP_Puff` saves and compiles.

## Step 6: place goats and puffs from the level
<!-- bite: 986608e0-5375-473e-9fb1-5420bba6eebc -->

The tile map holds no markers, so placement is by the numbers from `level1.txt` — tile centre $(x \times 32 + 16,\ (10 - y) \times 32 + 16)$ for a puff at tile $(x, y)$ counted from the top-left:

- **One `BP_Goat`** at the `G` tile $(12, 7)$: X $400$, and Z $106$ (feet on the row-8 roof top at $96$, capsule half-height $10$ above it).
- **Six `BP_Puff`** instances at the `*` tiles:

| Tile $(x, y)$ | Location $(X, 0, Z)$ |
|---|---|
| (16, 2) | $(528, 0, 272)$ |
| (18, 2) | $(592, 0, 272)$ |
| (29, 3) | $(944, 0, 240)$ |
| (8, 4) | $(272, 0, 208)$ |
| (2, 6) | $(80, 0, 144)$ |
| (30, 6) | $(976, 0, 144)$ |

Save and press **Play**. Walk right: the goat patrols its roof between the pit gap and the step, chases when you come within 160 cm on its level (watch the debug rays), and stops at the gap rather than following you in. Stomp her for a bounce; touch her side and you respawn at the start, wherever you fell. Collect puff-puffs and watch the Output Log count to 6.

**Done when** all the behaviours — patrol, chase, edge stop, stomp bounce, hurt/respawn, puff count — happen in one run.

## Your project so far
<!-- bite: afaaace4-b0b3-42f0-b0ec-73c0e71adc0d -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── level1.txt
├── ada-sheet.svg / ada-sheet.png
├── Config/
├── Source/
│   └── RooftopRunner/
│       └── AdaMover.h/.cpp    lesson 04's demonstration (unused in play)
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, TM_Level1, BP_Ada, BP_Camera, BP_Goat, 6 × BP_Puff
    ├── Blueprints/
    │   ├── BP_Ada             + Hurt/StompBounce/CollectPuff events, Score, pit check
    │   ├── BP_Goat            Character: traces, PATROL/CHASE, HurtBox stomp rule
    │   ├── BP_Puff            Actor: sphere mesh + Pickup overlap → CollectPuff
    │   └── BP_Camera          ortho 640, clamp + FInterpTo follow
    ├── Enums/ (or Content root)
    │   └── E_GoatState        PATROL, CHASE
    ├── Flipbooks/             PB_Idle, PB_Run, PB_Jump, PB_Fall
    ├── Input/                 IA_Move, IA_Jump, IMC_Rooftop
    ├── Textures/              T_RootTile, ada-sheet
    ├── TS_Rooftop / TM_Level1
    └── Materials/             M_Sky, M_Ada, M_Goat, M_Puff
```

The game has moves and consequences, but it starts the instant Play is pressed and has no way to finish. Next lesson adds sound; the lesson after gives it screens, lives and a save file.

## Common pitfalls
<!-- bite: 86359c18-d9c6-4588-bd6e-afa3e31898b3 -->

1. **The goat turns at Ada instead of chasing her.** Her capsule is on the Pawn object type and the traces use WorldStatic — but if a trace channel is set to Pawn (or Visibility with Ada blocking it), patrol reads Ada as a wall. Both traces must be **WorldStatic**, and Ada must not be in the Actors To Ignore... she must be *ignored* by channel selection, not by the ignore list: channel is the fix.
2. **The goat walks off the edge while chasing.** The chase branch calls Add Movement Input unconditionally. The edge stop is the `FloorAhead` gate in Step 3 — without it, patrol's wall-turn does not run in chase, and she marches into the pit after you.
3. **Stomp never triggers; every touch hurts.** Velocity Z is read with the wrong sign ($z$ down thinking: falling is *negative* here), or her bottom uses her centre instead of centre − 14. Falling onto the goat is velocity Z < 0 with bottom at or above top − 4; test both halves against the worked example's table.

## Check your understanding
<!-- bite: 2f17b1f6-fcb9-4ea2-97d2-b74aec0e7665 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b45dcf68" -->
   The goat is patrolling and Ada appears 200 cm away on the same level. What happens?

   - [x] Nothing — 200 is past the 160 notice distance, so it keeps patrolling
   - [ ] It chases — 200 is within the 240 give-up distance
   - [ ] It chases at patrol speed
   - [ ] It turns around

   <details><summary>Answer</summary>

   Patrol → chase needs ≤ 160 cm. The 240 rule is the *exit* threshold from chase; being between 160 and 240, the goat keeps whatever state it already had (hysteresis).

   </details>

2. <!-- q: mcq id="343c3af4" -->
   Ada overlaps the goat with centre Z 132 (bottom 118), velocity Z −300. Goat top is 116. What happens?

   - [x] Stomp — falling, and $118 \ge 116 - 4$
   - [ ] Hurt — any touch while falling is a hurt
   - [ ] Stomp — any touch from above is a stomp, velocity irrelevant
   - [ ] Nothing — overlaps need a collision, not a trigger

   <details><summary>Answer</summary>

   The rule is velocity Z < 0 and bottom $\ge$ top − 4: $−300 < 0$ and $118 \ge 112$, so stomp — Ada bounces at +400 cm/s and the goat is destroyed.

   </details>

3. <!-- q: open id="28ba78a4" -->
   The goat calls Ada's `Hurt` and `StompBounce` events rather than moving her itself. In your own words, why does the announcement-upward direction matter here?

   <details><summary>Answer</summary>

   Model answer: Ada owns her own body — her spawn point, her velocity, her score. The goat only knows a touch happened; Ada knows what a touch *means* for her. If the goat teleported her directly, respawn logic would live in every enemy, and the next hazard would need a copy of it. Announcements up, decisions at home.

   </details>

## Before moving on
<!-- bite: 4609ebc1-740c-42c5-8565-34a4b1e652ea -->

You're done when the goat patrols, chases, stops at its gap, dies to a stomp with a bounce, hurts you at ground level, pits respawn you, and the Output has counted six puff-puff across the level.

**Next:** [[game-development/engines/unreal/11-sound-and-volume|Sound and Volume]]. The game has moves and consequences; next it gets a jump blip, a puff ding, and a mix with a Music channel turned down.

## About this lesson
<!-- bite: 03e94e6a-89e8-4013-9edb-a53e730e6e13 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so node and channel names may differ a little between versions. The goat speeds, notice distances and stomp rule are the shared ones every build asserts.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
