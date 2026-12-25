---
id: 72c42a1d-4386-4dcc-9dfe-24d4bae443d2
---

# Behaviour Trees

**A behaviour tree lets you see how a character makes up its mind.**

## Before you start
<!-- bite: 919dcef6-7391-4e12-948b-9d854fcab1ff -->

You have [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]]'s goat: AI Controller Tick running the selector and calling AI Move To. [[game-development/28-game-ai-2-behaviour-trees-and-utility|Core lesson 28]] covered behaviour trees as a concept; this lesson is the editor.

After this lesson you will be able to:

- create a Blackboard with typed keys and a Behaviour Tree asset bound to it;
- build a selector tree with decorator-gated sequences for home, chase and wander;
- run the tree from the AI Controller and feed it from Tick, replacing the hand-written selector.

## What a behaviour tree is
<!-- bite: a9766500-683f-4fc2-b556-ea87d92de3f6 -->

How does the goat choose what to do next?

![The goat's behaviour selector as a tree: home if it just bumped Ada, else chase inside 10 m, else wander](../../images/gd3-behaviour-tree.svg)

A Behaviour Tree is a flowchart the engine ticks. A **Selector** tries its children in order; the first that is *running* or *succeeds* wins, and the rest never start that tick. A **Sequence** runs its children in order and must complete all of them. **Decorators** are conditions hung on a node: "only run this branch while HomeTimer > 0". **Tasks** are the leaves that act — here, one task matters: **Move To**.

Our tree is [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]]'s selector, literally:

```text
Selector
├── Sequence  [Decorator: HomeTimer > 0]
│   └── Move To (HomeLocation)
├── Sequence  [Decorator: DistanceToPlayer ≤ 1000]
│   └── Move To (TargetPlayer)
└── Move To (WanderLocation)
```

First match wins, exactly as the Tick branches did. The difference is who can read it.

The AI Controller keeps its timers and its sensing, and writes what it knows into a **blackboard** the tree reads. A designer can then change the goat without touching code.

## Terms used in this lesson
<!-- bite: 1088514b-65e6-4d00-979a-ee4e4747804a -->

1. **Blackboard**: A Blackboard is shared, typed memory for one AI: named keys with values (`HomeTimer: Float`, `TargetPlayer: Object`). The controller writes senses into it; the tree reads decisions from it.
2. **Behaviour Tree**: A Behaviour Tree is the asset (`.bt` in the editor) holding the node graph — selectors, sequences, decorators, tasks — ticked by the controller that owns the blackboard.
3. **Decorator**: A decorator is a condition on a node, evaluated to decide whether the branch may run. Ours gate the home and chase sequences on float comparisons.
4. **Observer abort**: When a decorator's condition flips false while its branch runs, the observer setting decides what happens: **Self** abort stops that branch immediately, so the selector falls through to the next. HomeTimer expiring mid-walk must abort home — that is this setting.

## Step 1: BB_Goat, the memory
<!-- bite: 4f55b395-fff0-4c2d-8da2-c1e6f4a50f70 -->

1. In `Content/AI/`, create a **Blackboard** asset, `BB_Goat`. Open it and add keys (the **+** in the Keys panel):
   - `TargetPlayer` — **Object** (Actor subclass: Character/Pawn — pick Actor to keep it simple);
   - `HomeLocation`, `WanderLocation` — **Vector**;
   - `HomeTimer`, `DistanceToPlayer` — **Float**.
2. Save. Key names and types are the contract both the tree and the controller code against.

**Done when** `BB_Goat` holds five keys of the stated types.

## Step 2: BT_Goat, the selector drawn
<!-- bite: 5bdc5a6a-d802-4d77-b1f6-2a37ce5ebf13 -->

1. Create a **Behaviour Tree** asset, `BT_Goat`. In its editor Details set **Blackboard Asset** to `BB_Goat`.
2. Build the tree (right-click canvas → node menus; drag child nodes onto the root):
   - **Root → Selector** (the root's first child).
   - Under it, three children in order: **Sequence**, **Sequence**, **Move To**.
   - First Sequence → **Move To** task. On the task, set its target to the blackboard: the task's **Blackboard Key** input → `HomeLocation`.
   - Second Sequence → **Move To** task → **Blackboard Key** → `TargetPlayer` (an Actor key — this task chases a moving target and repaths as it moves).
   - Third child: **Move To** → `WanderLocation`.
3. Decorators: select each Sequence → **Add Decorator → Blackboard-based Condition** (the comparison decorator):
   - First Sequence: Key `HomeTimer`, Condition **Greater Than**, value $0$. Set its **Observer Aborts** to **Self**.
   - Second Sequence: Key `DistanceToPlayer`, Condition **Less Than or Equal**, value $1000$. Observer Aborts **Self**.
4. Compile the tree (the editor's compile button — errors name the offending node), save.

**Done when** `BT_Goat` compiles showing the three-branch selector with both decorators gating their sequences.

## Step 3: the controller feeds the blackboard and runs the tree
<!-- bite: d6a49ce6-93aa-43b4-a672-23ff665dc98e -->

Reopen `BP_GoatAIController` and change its job from *deciding* to *sensing*:

1. **Delete** the lesson-18 selector chain and its **AI Move To** call. The tree issues movement now. Keep: `HomeTimer`/`Bump Cooldown` countdowns in Tick, the wander-point picking (it now writes a key instead of a goal), and `OnBumped` (sets `HomeTimer = 3`).
2. **BeginPlay**, after setting Home Point: **Run Behavior Tree** (self = the AI Controller, Behaviour Tree = `BT_Goat`).
3. **Tick** additions — get the blackboard once (**Get Blackboard Component**, from the controller) and write keys every tick (or when they change):
   - `TargetPlayer` ← **Get Player Character (0)**;
   - `DistanceToPlayer` ← ground distance pawn→player (the lesson-18 computation);
   - `HomeTimer` ← the countdown variable;
   - `WanderLocation` ← the wander pick (refreshed on its 3 s timer, unchanged logic).
   Use the component's **Set Blackboard Value as Object / Vector / Float** nodes to match each key's type.
4. `OnBumped` also writes `HomeTimer = 3` to the blackboard key — the tree's decorator sees it next tick.

Compile and save.

**Done when** the controller compiles with Run Behavior Tree in BeginPlay, four key writes in Tick, and no AI Move To call of its own.

## Step 4: same goat, drawn brain
<!-- bite: 411059d2-8fdc-467c-8a6c-a216e635dfe2 -->

Press **Play** (open the Behaviour Tree editor alongside — it highlights the running branch live):

1. The goat wanders — bottom branch lit.
2. Walk within 10 m — the chase Sequence lights, the goat paths around corners after you.
3. Let it bump you — the home Sequence takes over within a tick, the goat heads to $(700, 500)$ ignoring you, and after 3 s the decorator fails, the branch aborts itself, and wander/chase resume by distance.

**Done when** all three branches light in the editor in turn, with identical behaviour to [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]].

## Worked example: one tick, three states
<!-- bite: acc85aa6-3c44-4222-afaa-09fa2e328ee2 -->

The tree re-evaluates the selector every tick; the decorators are the branch conditions of [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]]'s table, redrawn:

| Blackboard now | Home decorator ($>0$) | Chase decorator ($\le 1000$) | Running branch | Leaf target |
|---|---|---|---|---|
| HomeTimer 2.4, Distance 300 | pass | (not reached) | home Sequence | HomeLocation |
| HomeTimer 0, Distance 800 | fail | pass | chase Sequence | TargetPlayer (moving) |
| HomeTimer 0, Distance 1500 | fail | fail | bare Move To | WanderLocation |

Same numbers, same winner — the table from [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]] with the Tick branches replaced by decorator evaluations. That identity is the proof the move to a tree changed the *representation*, not the animal.

## Your project so far
<!-- bite: 4703aa2a-c61c-43da-b2f1-2f5491007451 -->

```text
MarketMaze/
├── MarketMaze.uproject
├── market.txt
├── Config/
├── Source/
│   └── MarketMaze/
│       └── MarketBuilder.h/.cpp   + runtime NavMesh Build()
└── Content/
    ├── Maps/
    │   └── L_Market           stalls, lights, nav bounds, goat, crates
    ├── AI/
    │   ├── BB_Goat            blackboard: TargetPlayer, Home/WanderLocation,
    │   │                      HomeTimer, DistanceToPlayer
    │   └── BT_Goat            Selector: home (decorated) → chase (decorated) → wander
    ├── Blueprints/
    │   ├── BP_Goat3D          Character with Trigger bump sensor
    │   └── BP_GoatAIController  feeds blackboard keys, Run Behavior Tree,
    │                            keeps timers/wander pick/OnBumped
    └── Materials/             …
```

The goat's rules are now a picture designers can retune. Next lesson makes the market a game with rules — the shopping list, the exit, and the clock the goat's bumps tax.

## Common pitfalls
<!-- bite: baec1980-cda2-4ee4-9bd2-e3cc26f6faa0 -->

1. **The tree never runs.** `Run Behavior Tree` is missing, points at the wrong BT asset, or BeginPlay ran before possession (controller without pawn runs nothing useful). The editor's live highlight shows nothing — check the node exists and the pawn is possessed first ([[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]]'s Auto Possess fields).
2. **Move To chases a point in the air, or errors on the key.** The task's Blackboard Key type mismatches: `HomeLocation`/`WanderLocation` are Vector keys for location targets; `TargetPlayer` is an Object key for the chasing task. Swap them and the task fails its compile check or picks stale points.
3. **The goat stays in home after the timer expires.** The home decorator's **Observer Aborts** is None, so the running branch is never interrupted when its condition goes false. It must be **Self** — the branch aborts itself and the selector falls through the same tick.

## Check your understanding
<!-- bite: 12300eec-a2ee-4701-9b2a-82db5e609733 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e99450cd" -->
   HomeTimer is 2.4 and DistanceToPlayer is 300. Which branch runs?

   - [x] Home — the first Sequence's decorator passes, and the selector stops there
   - [ ] Chase — 300 is within 1000
   - [ ] Whichever Move To was running before
   - [ ] Both home and chase, in sequence

   <details><summary>Answer</summary>

   A Selector tries children in order and the first running/succeeding child wins. HomeTimer $> 0$ passes, so the home Sequence runs and the chase branch is never even evaluated that tick.

   </details>

2. <!-- q: mcq id="2039246a" -->
   What does the AI Controller's Tick do now, after the move to a Behaviour Tree?

   - [x] Senses and writes blackboard keys (distance, timers, wander point); the tree decides movement
   - [ ] Nothing — controllers do not tick once a tree runs
   - [ ] Calls AI Move To itself, in parallel with the tree
   - [ ] Rebuilds the navmesh every tick

   <details><summary>Answer</summary>

   The controller is the sensorium: it owns timers, picks wander points and knows where Ada is. The tree owns the decision rules. Deleting the old AI Move To call is what makes that split real instead of duplicated.

   </details>

3. <!-- q: open id="6e60bc81" -->
   The home decorator uses Observer Aborts = Self. In your own words, what breaks if it is left at None?

   <details><summary>Answer</summary>

   Model answer: when HomeTimer drains to 0 mid-walk, the condition is false but the branch keeps running — the goat stays glued to its home path past its 3 s, possibly forever (Move To succeeds on arrival, the Sequence completes, and only then does the selector re-decide). Self-abort stops the branch the tick the condition fails, so chase/wander take over immediately.

   </details>

## Before moving on
<!-- bite: 4317c8cf-9fa7-42d4-908a-459f555ef798 -->

You're done when the Behaviour Tree editor lights home, chase and wander in turn during one Play session, matching [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]]'s behaviour exactly.

**Next:** [[game-development/engines/unreal/20-the-shopping-list-and-the-clock|The Shopping List and the Clock]]. The goat has a job now in the round's rules: collect five items, reach the exit, beat 120 seconds — and every bump costs 10 of them.

## About this lesson
<!-- bite: ed3e4af9-818a-4ed4-adaf-580d1be292ca -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so editor names may differ a little between versions.
- **Level:** intermediate. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
