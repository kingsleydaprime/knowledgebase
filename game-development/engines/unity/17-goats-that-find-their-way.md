---
id: dc1ce7b8-ca7a-4e23-850e-96e27bebb979
---

# Goats That Find Their Way

**A goat can't walk straight to Ada when there are stalls in the way.**

## Before you start
<!-- bite: 55f156ad-2b9a-46a6-8864-fac6b026e67d -->

You have [[game-development/engines/unity/16-crates-and-physics|lesson 16]]'s market with crates. Everything needed is already built: stall colliders for the bake, `FloorPoints` parsed in [[game-development/engines/unity/14-the-market-from-a-map|lesson 14]], and Ada tagged `Player` since [[game-development/engines/unity/15-a-third-person-character-and-camera|lesson 15]].

After this lesson you will be able to:

- bake a NavMesh from colliders with a `NavMeshSurface` and `BuildNavMesh()`;
- steer a `NavMeshAgent` with `SetDestination`;
- implement the goat's three-choice behaviour (home / chase / wander) from the Canvas build's round rules.

## What a navigation mesh is
<!-- bite: 5ec3691f-2998-421c-9b0b-a224c4fca593 -->

How does the goat know where it can walk?

![A path through the market aisles from the goat to Ada, routed around the stalls](../../images/gd3-market-path.svg)

A NavMesh is the floor plan of everywhere an agent can walk, simplified to triangles. The **AI Navigation** package bakes it from collision geometry: feed it the stall colliders and the ground, and it produces the walkable surface with the stalls carved out (inflated by the agent radius, so paths keep clearance). A `NavMeshAgent` then plans routes on that surface (`SetDestination(goal)` in, steering handled by the agent, every frame). Your code stays dumb: re-issue the destination twice a second and let the agent walk.

The behaviour on top is the Canvas round's, unchanged: bumped Ada within the last 3 seconds → run home; Ada within 10 m → chase; else wander to a random floor cell. A selector over three branches, tried in order.

![The goat's behaviour selector: run home if it just bumped Ada, else chase inside 10 m, else wander](../../images/gd3-behaviour-tree.svg)

Where Godot's agent needed a separate node steering a character body, Unity's `NavMeshAgent` **is** the mover: it owns the root's position (its internal transform syncs to the mesh), so the goat prefab has no CharacterController and no velocity code of its own. The selector and the steering cadence stay identical; only the path source and the legs change.

[[game-development/27-game-ai-1-pathfinding|Core lesson 27]] found paths with A\* on a grid. Here Unity finds the path for you while the game runs.

## Terms used in this lesson
<!-- bite: 7fdce98d-8dc8-4630-8387-b4a44ce36a8f -->

1. **NavMesh**: A NavMesh is the baked walkable surface (triangles), with agent settings like radius — the clearance kept from obstacles. The `NavMeshSurface` component owns one for its scene (or area).
2. **NavMeshAgent**: A NavMeshAgent is the navigator attached to a moving body. Set a destination with `SetDestination`; the agent steers, avoids (optionally), and exposes `velocity`, `remainingDistance` and `pathStatus`.
3. **Bake**: Baking builds the NavMesh from geometry. `NavMeshSurface.BuildNavMesh()` builds synchronously in code — exact for this market, and callable after the stalls are instanced, which is why it runs from `Market.Start`.
4. **Wander target**: A wander target is a random walkable point chosen periodically so an idle agent patrols without a fixed route. Ours picks from [[game-development/engines/unity/14-the-market-from-a-map|lesson 14]]'s `FloorPoints`.

## Step 1: the navigation surface
<!-- bite: 682d9b0c-b9de-4dff-9b68-ebab436fbe16 -->

1. **Window → Package Manager → Unity Registry → AI Navigation**: install the latest 1.x (it brings `NavMeshSurface` and the Agent Type settings). Let it compile.
2. On the `Market` GameObject in `Market.unity`, **Add Component → NavMeshSurface**. Defaults are the working set: **Agent Type** Humanoid (radius 0.5 — Ada's capsule is 0.4, so the goat keeps slightly wider clearance; the aisles here are 2 m wide, ample either way), **Collect Objects → All** with **Use Geometry → Colliders**, so the stall BoxColliders and ground cube define the obstacles. (The **Build** button in the Inspector bakes now for editor preview; Step 2 also bakes from code at startup, so the shipped build never depends on the editor bake.)
3. In `Market.cs`, at the end of `Start()` — after `_place_market()` instanced every stall, and *before* the goat is placed in Step 3 — add:

```csharp
        GetComponent<UnityEngine.AI.Navigation.NavMeshSurface>().BuildNavMesh();
```

The bake must see the stalls. Building synchronously here removes the race entirely: no threaded bake finishing whenever it finishes, no agent querying a half-built mesh.

**Done when** the scene holds the surface and running it shows no navigation errors in the Console.

## Step 2: make the goat3d prefab and script
<!-- bite: 955f0757-1b42-4597-b09d-54177b4f7f49 -->

New empty GameObject, renamed `Goat3D`, saved as `Assets/Prefabs/Goat3D.prefab`:

- on the root: **Add Component → NavMesh Agent** — set **Height** 1.4, **Radius** 0.5 (matching the bake's Humanoid agent);
- `BodyPivot` holding `Body`: **Capsule**, Scale $(1,\ 0.6,\ 1)$ (the 2 m primitive at 0.6 Y is 1.2 m tall, radius 0.5), Position $(0,\ 0.8,\ 0)$, grey material — and a `Face` nose cube at $(0,\ 1.0,\ 0.55)$ like Ada's. Delete the primitives' colliders (the agent needs none and extra colliders would fight the bake's "All colliders" collection).

Attach `Goat3D.cs` to the root:

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

public class Goat3D : MonoBehaviour
{
    public event Action<Goat3D> Bumped;

    const float Speed = 2.5f;
    const float Notice = 10f;
    const float HomeTime = 3f;

    public List<Vector3> FloorPoints;

    Transform _target;
    NavMeshAgent _agent;
    Transform _bodyPivot;
    Vector3 _wanderPoint;
    float _repathTimer;
    float _homeTimer;
    float _wanderTimer;
    float _bumpCooldown;

    void Awake()
    {
        _agent = GetComponent<NavMeshAgent>();
        _bodyPivot = transform.Find("BodyPivot");
        _agent.speed = Speed;
    }

    void Update()
    {
        if (_target == null)
        {
            var found = GameObject.FindWithTag("Player");
            if (found != null)
                _target = found.transform;
        }
        _homeTimer = Mathf.Max(0f, _homeTimer - Time.deltaTime);
        _bumpCooldown = Mathf.Max(0f, _bumpCooldown - Time.deltaTime);

        Vector3 goal = _wanderPoint;
        if (_homeTimer > 0f)
        {
            goal = _home;   // set by SetHome() at placement
        }
        else if (_target != null && Vector3.Distance(transform.position, _target.position) <= Notice)
        {
            goal = _target.position;
        }
        else
        {
            _wanderTimer -= Time.deltaTime;
            if (_wanderTimer <= 0f && FloorPoints != null && FloorPoints.Count > 0)
            {
                _wanderPoint = FloorPoints[UnityEngine.Random.Range(0, FloorPoints.Count)];
                goal = _wanderPoint;
                _wanderTimer = 3f;
            }
        }

        _repathTimer -= Time.deltaTime;
        if (_repathTimer <= 0f)
        {
            _agent.SetDestination(goal);
            _repathTimer = 0.5f;
        }

        Vector3 velocity = _agent.velocity;
        if (velocity.sqrMagnitude > 0.01f)
        {
            float targetYaw = Mathf.Atan2(velocity.x, velocity.z) * Mathf.Rad2Deg;
            float currentYaw = _bodyPivot.rotation.eulerAngles.y;
            float yaw = Mathf.LerpAngle(currentYaw, targetYaw,
                Mathf.Min(1f, 8f * Time.deltaTime));
            _bodyPivot.rotation = Quaternion.Euler(0f, yaw, 0f);
        }

        if (_target != null && _bumpCooldown <= 0f &&
            Vector3.Distance(transform.position, _target.position) < 1f)
        {
            Bumped?.Invoke(this);
            _homeTimer = HomeTime;
            _bumpCooldown = 1f;
            _repathTimer = 0f;
        }
    }

    Vector3 _home;

    public void SetHome(Vector3 home)
    {
        _home = home;
        _wanderPoint = home;
    }
}
```

The selector is the first branch block exactly as the Canvas round defines it: home for 3 s after a bump, chase within 10 m, otherwise wander to a fresh random floor cell every 3 s. Repathing twice a second is the Canvas build's cadence too — the target may move, the path need not be replanned every frame. Speed 2.5 m/s is the Canvas market goat's speed. Note the legs: the agent moves the root, so all this code decides *destinations* and turns the visible pivot toward the agent's actual velocity.

**Done when** `Goat3D.prefab` saves and the script compiles.

## Step 3: place the goat and connect the bump
<!-- bite: e249f1dd-88a0-4db5-8bf4-f9b8b1766bac -->

In `Market.cs`: add the slot, and after the bake line in `Start()` (bake first — the agent must find a mesh the moment it is enabled):

```csharp
    public GameObject goatPrefab;   // drag Goat3D.prefab here

    // in Start(), after BuildNavMesh():
    var goat = Instantiate(goatPrefab, transform).GetComponent<Goat3D>();
    goat.transform.position = GoatPosition;
    goat.FloorPoints = FloorPoints;
    goat.SetHome(GoatPosition);
    goat.Bumped += _on_goat_bumped;
```

```csharp
    void _on_goat_bumped(Goat3D goat)
    {
        Debug.Log("Goat bumped Ada!");
    }
```

Order matters for two reasons: the bake runs before the goat exists (its agent would log "not on a NavMesh" warnings and freeze otherwise), and the player is instanced before the goat's first `Update` looks the Player tag up — [[game-development/engines/unity/15-a-third-person-character-and-camera|lesson 15]]'s placement already precedes this block.

Drag `Goat3D.prefab` into the slot, save, and press **Play**. The goat wanders the aisles without entering stalls, turns toward you inside 10 m and paths around corners after you, bumps you (Console prints), then runs home and ignores you for 3 seconds.

**Done when** all four behaviours happen in one run.

## Worked example: the selector, traced
<!-- bite: 9f4f635e-e24b-46b7-a91a-7bdfdb85729b -->

The three-branch choice with the Canvas round's constants (notice 10 m, home 3 s):

| Seconds since bump | Distance to Ada | Branch | Goal |
|---|---|---|---|
| 0.5 | 3 m | **home** (bump $< 3$ s wins) | goat's home cell |
| 5.0 | 8 m | **chase** ($8 \le 10$) | Ada's position |
| 5.0 | 15 m | **wander** | a random floor cell |

Order is the lesson: the bump timer is checked *first*, so a goat that just caught you disengages even with Ada beside it — the bump cooldown plus the home run is what makes the $-10$ s penalty in [[game-development/engines/unity/18-the-shopping-list-and-the-clock|lesson 18]] a single event, not a machine-gun of penalties while the goat stands on you.

## Your project so far
<!-- bite: 37d86872-31ff-418a-9b1d-9d52e0845d98 -->

```text
rooftop-runner/
├── Assets/Scenes/Market.unity     + NavMeshSurface on Market (Humanoid, colliders)
├── Assets/Market.cs               + BuildNavMesh() after placement,
│                                    goat instanced at GoatPosition, FloorPoints handed over
└── Assets/Prefabs/Goat3D.prefab   NavMeshAgent + Goat3D.cs
                                   selector: home / chase / wander, event Bumped
```

## Common pitfalls
<!-- bite: ec1475ca-e38c-4b41-9f56-6c1692a9b749 -->

1. **The goat stands still forever.** The bake ran before the stalls existed, or the goat was instanced before the bake (`BuildNavMesh()` is after `_place_market()` and before the goat — keep that order), or the agent's **Enabled** was left off in the prefab. A goat with no mesh under it logs warnings and does not move; the Console names it.
2. **Paths clip stall corners.** The bake's agent radius (Humanoid 0.5) is larger than a gap the goat must pass, or the bake collected *renderers* instead of colliders and carved the awnings' overhang into the walkable area. Colliders + the default radius is the working set for these 2 m aisles.
3. **The goat's first target is itself.** `_wanderPoint` defaults to `Vector3.zero` — the market centre — until the first wander roll. `SetHome` seeds it with the home cell at placement, so the opening seconds walk it home-ward, not centre-ward; if that seeding is dropped, know why the opening looks odd.

## Check your understanding
<!-- bite: 440ebcb3-8aa2-4b5d-a8b1-9527db9e678b -->

Try each one before you open the answer.

1. <!-- q: mcq id="5110806c" -->
   The goat bumped Ada 1 second ago and she is 4 m away. Which branch runs?

   - [x] **home** — the bump timer is checked first, and 1 s < 3 s
   - [ ] **chase** — she is inside the 10 m notice radius
   - [ ] **wander** — bumps do not affect the goat
   - [ ] It depends on the repath timer

   <details><summary>Answer</summary>

   Selector order: home (bump < 3 s) beats chase (≤ 10 m) beats wander. The goat disengages after a bump even with Ada right there.

   </details>

2. <!-- q: mcq id="a86b15e7" -->
   Why is `SetDestination` refreshed only twice a second instead of every frame?

   - [x] The path to a moving target does not need replanning every frame; twice a second tracks her well at a fraction of the cost
   - [ ] `SetDestination` can only be called twice a second by the engine
   - [ ] Calling it every frame makes the goat slower
   - [ ] The navigation system rejects frequent updates

   <details><summary>Answer</summary>

   Repathing is the expensive part (a graph search over the mesh). At 2.5 m/s the goat moves 1.25 m between repaths — plenty fresh — and [[game-development/libraries/canvas-threejs/28-goats-that-find-their-way/index|lesson 28]]'s Canvas build replans at the same cadence.

   </details>

3. <!-- q: open id="e0306913" -->
   Unity also offers grid A\* (`NavGrid` in newer AI Navigation, or a hand-rolled grid search) — which would fit this market's cells directly. Why bake a NavMesh here instead?

   <details><summary>Answer</summary>

   Model answer: the NavMesh path is the general engine skill — baked from colliders, it works for any level shape, slopes and remodels, not just uniform grids. A grid search is the better tool when the world *is* a clean grid you fully control (and [[game-development/27-game-ai-1-pathfinding|core lesson 27]]'s skill transfers directly); the NavMesh is what production Unity games use for free-form 3D levels. Tradeoff, not right/wrong — the selector and steering code above stay identical either way, only the path source changes.

   </details>

## Before moving on
<!-- bite: 647596f3-9b7f-4a87-8e10-75a222bbdc5a -->

You're done when the goat wanders without entering stalls, chases around corners inside 10 m, prints on a bump, and runs home ignoring you for 3 seconds.

**Next:** [[game-development/engines/unity/18-the-shopping-list-and-the-clock|The Shopping List and the Clock]]. The goat has a job now in the round's rules: collect all five items, reach the exit, beat the 120-second clock.

## About this lesson
<!-- bite: 54944a23-99e3-4e86-9cb2-7bfa733e9486 -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names may differ a little between versions. The `NavMeshSurface.BuildNavMesh()` and `NavMeshAgent.SetDestination` calls are Unity 6 AI Navigation API as documented; the round constants (120 s, −10 s, 3 s home, 10 m notice, goat 2.5 m/s) are the shared ones from the Canvas build's round lab.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
