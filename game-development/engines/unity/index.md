# Unity

## What Unity is

**Unity is a game engine you program in C#, used for most indie, mobile and VR games.**

> C#, the largest job market, the biggest asset ecosystem, and a fragmentation problem you should understand before committing.

## Lessons

This subject builds the same two games as [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]], the Unity way, in C#. It has 19 lessons: Rooftop Runner (01–12) and Market Maze (13–19), both shipped to itch.io in the lessons. The ideas behind each step are taught once in [[game-development/index|Game Development]].

### Rooftop Runner (2D)

0. [[game-development/engines/unity/00-introduction|00 — Introduction to Unity]]: what this subject is about and what you will be learning in it.
1. [[game-development/engines/unity/01-installing-and-setting-up-unity|01 — Installing and Setting Up Unity]]: Installing everything and checking it runs.
2. [[game-development/engines/unity/02-your-first-scene|02 — Your First Scene]]: The sky and Ada as GameObjects, and a first C# script.
3. [[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|03 — GameObjects, Components and the Game Loop]]: Components, `Update` vs `FixedUpdate`, and `Time.deltaTime`.
4. [[game-development/engines/unity/04-input-and-running|04 — Input and Running]]: The Input System, and a Rigidbody2D that runs.
5. [[game-development/engines/unity/05-jumping-that-feels-good|05 — Jumping That Feels Good]]: Gravity scale, coyote time, jump buffering and the jump cut.
6. [[game-development/engines/unity/06-the-level-as-a-tilemap|06 — The Level as a Tilemap]]: A Tilemap with a Tilemap Collider 2D, painted from the level.
7. [[game-development/engines/unity/07-the-camera|07 — The Camera]]: Cinemachine following Ada, with a dead zone and confiner.
8. [[game-development/engines/unity/08-sprites-and-animation|08 — Sprites and Animation]]: Slicing the sprite sheet, and an Animator.
9. [[game-development/engines/unity/09-goats|09 — Goats: Patrol, Chase and Stomp]]: A goat prefab, a state machine, and who wins a collision.
10. [[game-development/engines/unity/10-sound-and-volume|10 — Sound and Volume]]: AudioSource, and an AudioMixer for music and effects.
11. [[game-development/engines/unity/11-menus-the-hud-and-saving|11 — Menus, the HUD and Saving]]: UI for menus and the HUD, scenes, and a JSON save file.
12. [[game-development/engines/unity/12-shipping-rooftop-runner|12 — Shipping Rooftop Runner]]: A Web build, and an itch.io page.

### Market Maze (3D)

13. [[game-development/engines/unity/13-into-3d|13 — Into 3D]]: A 3D scene, a camera, meshes and a directional light.
14. [[game-development/engines/unity/14-the-market-from-a-map|14 — The Market from a Map]]: Building the market from `market.txt` with prefabs.
15. [[game-development/engines/unity/15-a-third-person-character-and-camera|15 — A Third-Person Character and Camera]]: A CharacterController, a Cinemachine camera, and moving relative to it.
16. [[game-development/engines/unity/16-crates-and-physics|16 — Crates and Physics]]: Rigidbody crates, colliders, and kinematic bodies.
17. [[game-development/engines/unity/17-goats-that-find-their-way|17 — Goats That Find Their Way]]: A baked NavMesh and NavMeshAgent goats.
18. [[game-development/engines/unity/18-the-shopping-list-and-the-clock|18 — The Shopping List and the Clock]]: The round's rules, the goat's behaviour, and the HUD.
19. [[game-development/engines/unity/19-performance-and-shipping-market-maze|19 — Performance and Shipping Market Maze]]: The Profiler, GPU instancing, and a Web build.

## The model

**GameObject + Component.** A `GameObject` is an empty container with a transform; behaviour comes from components attached to it.

```csharp
using UnityEngine;

public class PlayerController : MonoBehaviour
{
    [SerializeField] private float speed = 5f;   // shows in the inspector, stays private

    private Rigidbody2D _rb;

    void Awake() => _rb = GetComponent<Rigidbody2D>();

    void FixedUpdate()                            // fixed timestep — physics goes here
    {
        var input = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
        _rb.linearVelocity = input.normalized * speed;
    }
}
```

**This is composition over inheritance** → [[programming-fundamentals/13-objects-and-classes|note 13]], and it's the same argument ECS makes more strictly → [[game-development/02-engines-and-the-game-loop|note 02]].

**The lifecycle hooks, in order:** `Awake` → `OnEnable` → `Start` → [`FixedUpdate`] → `Update` → `LateUpdate` → `OnDestroy`.

- **`Update`** — per frame. Input, timers, non-physics logic
- **`FixedUpdate`** — fixed step. **All `Rigidbody` work.** Putting physics in `Update` makes behaviour frame-rate dependent, which is the most common Unity bug there is
- **`LateUpdate`** — after everything else. **Camera following goes here**, or the camera lags a frame behind the thing it's tracking

## The performance rules that actually matter

**`GetComponent` is a lookup, not a field access.** Calling it in `Update` is a per-frame cost. Cache it in `Awake`.

**Instantiate/Destroy allocate.** Spawning bullets every frame produces garbage, and **GC spikes are visible as stutter** → [[game-development/01-what-game-development-actually-is|the 16 ms budget]]. Use **object pooling** — pre-allocate, deactivate and reuse.

**Avoid `Find` and `SendMessage`** — string-based lookups over the whole scene.

**`Update` on 10,000 objects is 10,000 managed→native calls.** Past a certain count, one manager iterating a list beats per-object `Update`.

**The general shape: Unity's convenience APIs are fine at small scale and are the thing you remove when profiling** → [[game-development/30-tools-and-production|profile on target hardware]].

## The fragmentation problem

**Be aware of this before you commit**, because it's the main source of "the tutorial doesn't match my editor":

**Three render pipelines.** Built-in (legacy), **URP** (the default for most projects), **HDRP** (high-end). **Assets and shaders written for one often don't work in another**, and converting is real work. Choose at project start; changing later is painful.

**Two input systems.** The legacy `Input` manager and the newer Input System package. Tutorials use both.

**Two UI systems.** uGUI (canvas-based) and UI Toolkit.

**DOTS/ECS** exists alongside the GameObject model as a separate, much faster, much less ergonomic path.

**None of this is fatal — it's just historical weight.** The practical advice: pick **URP + the new Input System** for a new 2D/3D project, and filter tutorials by date.

## Licensing, and the 2023 lesson

Unity is free below a revenue threshold, then per-seat subscriptions.

**In September 2023 Unity announced a per-install runtime fee, retroactively applicable.** The backlash was severe, studios publicly announced migrations to Godot and Unreal, and **the policy was substantially reversed and then cancelled** in 2024. Leadership changed.

**The lesson isn't "Unity is bad" — it's that licence terms on a proprietary engine are a dependency you don't control**, and that belongs in the trade study before you build on it → [[systems-engineering/08-trade-studies|trade studies]]. Godot's MIT licence is the direct answer to exactly this risk.

## What it does badly

**The fragmentation above** is the main one.

**Build times and iteration** get slow on large projects — domain reload on every script change is a known pain point.

**Source is not available** on standard licences, so when the engine misbehaves you're reading decompiled code or filing a bug.

**Asset Store quality varies enormously.** A cheap asset that "does everything" is frequently a maintenance liability.

## Why it's still usually the right pick for a job

**The job market is the deepest of the three by a wide margin**, especially in mobile, VR/AR and mid-size studios. C# is a genuinely pleasant, well-designed language with excellent tooling → [[languages/07-csharp/index|C#]]. And the asset ecosystem means a prototype that would take a month takes a week.

## About this subject

- **Level:** intermediate.
- **Source:** the Unity documentation; the licensing history from public reporting.
- **Not run yet:** none of the lessons has been built and run in the editor yet; each one says so in its About section, and `labs/README.md` lists them.

## Related
- [[game-development/engines/index|engines/]] · [[game-development/engines/godot/index|Godot]] · [[game-development/engines/unreal/index|Unreal]]
- [[languages/07-csharp/index|C#]] — the language
- [[game-development/interview/index|game dev interview prep]]
