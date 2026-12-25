---
id: d2c193bc-7dd9-4ff7-83fa-088e08268eb1
---

# Crates and Physics

**Crates make the market feel real because Ada can knock them about.**

## Before you start
<!-- bite: 93f0c9b4-a1c8-46f6-b02d-0c56ceb6c9f5 -->

You have [[game-development/engines/unity/15-a-third-person-character-and-camera|lesson 15]]'s market: Ada runs camera-relative among static stall colliders. [[game-development/26-physics-engines|Core lesson 26]] compared body types; the Canvas build's [[game-development/libraries/canvas-threejs/27-crates-and-a-physics-engine|lesson 27]] uses Rapier's three bodies for exactly this scene.

After this lesson you will be able to:

- build a `Rigidbody` crate: mesh, collider, physic material with bounce and friction;
- place rigidbodies and let the physics engine settle them;
- push a rigidbody from a character controller with an impulse.

## What the three body types are
<!-- bite: 835b1dec-8fc7-4535-9757-5b9548e31d6d -->

Why does a crate fall when a stall doesn't?

![Three kinds of body: static stalls that never move, a kinematic character your code moves, and dynamic crates gravity moves](../../images/gd3-body-types.svg)

The market now demonstrates all three Unity body arrangements at once. **Static colliders** (stalls, ground — a collider with no rigidbody) never move. The **CharacterController** Ada moves only where her code (`Move`) puts her — kinematic by hand. A **Rigidbody** crate is moved by the physics engine itself — gravity, collisions, impulses — and your code only influences it. That third kind is what makes a crate tumble when dropped and bounce when it lands, for free.

There are six crates, stacked near the place where Ada starts, and she can shove them by walking into them.

## Terms used in this lesson
<!-- bite: 69fe7658-e810-46c1-91a2-a789a5f043cd -->

1. **Rigidbody**: A Rigidbody is a dynamic physics body: mass, velocity and angular velocity integrated by the engine. It falls under gravity, collides, bounces and can be pushed, without your code moving it. (No suffix: Unity 3D has one `Rigidbody`, where 2D had `Rigidbody2D`.)
2. **Physic material**: A Physic Material asset sets surface behaviour shared by colliders using it: friction (how much sliding grips) and bounciness (restitution, how much speed a bounce keeps). Both partners' materials combine — the *higher* bounciness and the *average* friction win, which is why one crate material is enough here.
3. **Impulse**: An impulse is an instant change of momentum: `AddForce(J, ForceMode.Impulse)` changes velocity by $\frac{J}{m}$ at once. Walking into a crate applies one; gravity is an acceleration, an impulse is a shove.
4. **Sleeping**: Rigidbodies sleep when they settle, costing no CPU, and wake on contact or impulse. A settled crate stack is sleeping, not frozen — touch it and it wakes.

## Step 1: make the crate prefab
<!-- bite: e5873d43-850d-4a96-a200-87ef9b20810b -->

Create the physic material first: right-click in `Assets/Materials` → **Create → Physic Material**, name it `CratePhysic`. Set **Bounciness** 0.25 (rest of the friction settings default; for the high-grip side tick **Friction Combine** Average — the default — and leave **Dynamic Friction** 0.6 / **Static Friction** 0.6 as they are; the stack settles on the ground's material combine either way).

Then the prefab — an empty GameObject `Crate` in `Market.unity`, with:

- `Body` (**Cube**, Scale $(0.8,\ 0.8,\ 0.8)$, Position $(0,0,0)$ — the root sits at the crate's centre) with a wood-brown URP Lit material (make `CrateWood`, albedo `8A5A33`);
- the Cube's built-in **BoxCollider**, with its **Material** slot set to `CratePhysic`;
- on the **root**: **Add Component → Rigidbody**. Mass 1 (default), leave **Is Kinematic** unticked and **Use Gravity** ticked (this body *wants* the engine's gravity — it is not Ada).

Drag `Crate` into `Assets/Prefabs`, then delete the scene copy.

**Done when** `Crate.prefab` saves with mesh, collider, material and rigidbody. Testing it alone in the scene would drop it onto… nothing — there is no floor under the prefab — so it falls forever. That is correct; add a floor in the test by eye, or just proceed to Step 2 where the market ground is waiting.

## Step 2: stack six crates by the spawn
<!-- bite: 810d883c-8344-4205-a7cc-cf851a05d799 -->

In `Market.cs`, add the slot and a placement block at the end of `Start()`, after the player is instanced:

```csharp
    public GameObject cratePrefab;   // drag Crate.prefab here

    // in Start(), after the player instantiation:
    var crateOffsets = new[]
    {
        new Vector3(2.0f, 0.4f, 0.0f), new Vector3(2.9f, 0.4f, 0.4f), new Vector3(1.2f, 0.4f, 0.7f),
        new Vector3(2.0f, 1.21f, 0.4f), new Vector3(2.6f, 1.21f, -0.3f), new Vector3(2.3f, 2.02f, 0.1f),
    };
    foreach (var offset in crateOffsets)
    {
        var crate = Instantiate(cratePrefab, transform);
        crate.transform.position = SpawnPosition + offset;
    }
```

The $y$ values are crate centres: 0.4 is half of 0.8 (resting on the ground), 1.21 is one crate-height plus a hair above it, 2.02 the third layer. Horizontal gaps of a few centimetres between stacked crates mean they settle with a small drop instead of spawning overlapped — overlapped rigidbodies explode apart as the solver pushes them out, which looks like a bug and is just geometry.

Drag `Crate.prefab` into the slot, save, and press **Play** on `Market.unity`. Watch the stack topple and settle beside Ada's spawn.

**Done when** six crates tumble, bounce once or twice and come to rest on the ground and on each other.

## Step 3: let Ada shove crates
<!-- bite: e285e56f-c860-429f-881a-4bf6fe88a872 -->

A CharacterController does not push rigidbodies by itself — `Move` stops Ada at the crate, and there it ends. The shove is yours to add: the controller reports who it hit, in `OnControllerColliderHit`. Add to `MarketPlayer.cs`:

```csharp
    void OnControllerColliderHit(ControllerColliderHit hit)
    {
        var body = hit.rigidbody;
        if (body == null)
            return;
        Vector3 push = -hit.normal;
        push.y = 0f;
        if (push.sqrMagnitude > 0.0001f)
            body.AddForce(push.normalized * 2.5f, ForceMode.Impulse);
    }
```

`hit.normal` points from the crate's surface toward Ada; negated, it is the direction away from her — the way the crate should go. The impulse is flat (y zeroed) so shoves never launch crates skyward, and 2.5 on a mass-1 crate is an instant 2.5 m/s sideways. `hit.rigidbody` is null for static colliders (stalls, ground), which is exactly the guard that leaves them unmoved.

**Done when** walking into a settled crate shoves it rolling, and dropped crates still land with the Step 2 bounce.

## Worked example: impulse to velocity
<!-- bite: b40ccde8-7a65-46ac-bf81-bc7b29a22244 -->

An impulse changes momentum, and momentum is mass times velocity, so the velocity change is the impulse divided by the mass.

**Formula:** $\Delta v = \dfrac{J}{m}$

**What we know:** impulse $J = 2.5$ (kg·m/s, Unity's units), crate mass $m = 1$.

**What we want:** $\Delta v = ?$

**Put in the values:**

$$\Delta v = \frac{2.5}{1} = 2.5 \text{ m/s}$$

The same shove on a mass-2 crate gives $\frac{2.5}{2} = 1.25$ m/s — half the speed, which is why heavy crates in a game want a bigger impulse or a mass tweak, not more walking-into.

## Your project so far
<!-- bite: b88c6e7e-4279-4ac3-b5cd-cca182e5e0b3 -->

```text
rooftop-runner/
├── Assets/Prefabs/Crate.prefab   Rigidbody + cube (collider, CratePhysic)
├── Assets/Materials/CratePhysic.physicMaterial   bounciness 0.25
├── Assets/Market.cs              + six crates instanced at spawn offsets
└── Assets/MarketPlayer.cs        + shove in OnControllerColliderHit
```

## Common pitfalls
<!-- bite: 832b0aa2-d7db-42c0-9510-95a60ae19203 -->

1. **Crates explode apart on spawn.** Two crates were placed overlapping (centre distance under 0.8). The solver resolves interpenetration violently. Keep the little gaps from Step 2, or accept one frame of physics chaos.
2. **Ada walks through crates.** This is expected behaviour *without* Step 3, not a bug in `Move`: CharacterControllers stop against rigidbodies (they do not pass through), but they do not push them — pushing is manual by design. If she truly passes through, the crate's collider was deleted or the root rigidbody was left **Is Kinematic** unticked but the collider on a child without one — the standard fix is collider on the mesh child, Rigidbody on the root, as built here.
3. **Crates never move when shoved.** The root Rigidbody has **Is Kinematic** ticked (kinematic bodies ignore impulses), or the impulse was applied to a sleeping body *through* a kinematic proxy — `AddForce` with `ForceMode.Impulse` on a dynamic body wakes it; a kinematic body ignores everything. Unticked Is Kinematic is the usual fix.

## Check your understanding
<!-- bite: fdcbc6c0-7c54-4298-a381-2a490f95b599 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9428082e" -->
   A crate has mass 2.0 and Ada's shove applies impulse 2.5. How much does its velocity change?

   - [x] 1.25 m/s
   - [ ] 2.5 m/s
   - [ ] 5.0 m/s
   - [ ] 0.4 m/s

   <details><summary>Answer</summary>

   $\Delta v = \frac{J}{m} = \frac{2.5}{2} = 1.25$ m/s. The mass-1 crates move at the full 2.5 m/s.

   </details>

2. <!-- q: mcq id="65e33bed" -->
   Which arrangements make the market's three body kinds?

   - [x] Static colliders for stalls, CharacterController for Ada, Rigidbody crates
   - [ ] Rigidbody stalls, CharacterController Ada, static crates
   - [ ] CharacterController stalls, Rigidbody Ada, static crates
   - [ ] All three are Rigidbodies with different masses

   <details><summary>Answer</summary>

   Stalls never move (static colliders), Ada moves only by her code (CharacterController), crates are moved by the engine (Rigidbody) — [[game-development/26-physics-engines|core lesson 26]]'s table, live in one scene.

   </details>

3. <!-- q: open id="3aae92ef" -->
   Why does Unity not push rigidbodies automatically when a character walks into them?

   <details><summary>Answer</summary>

   Model answer: because how hard to push is a game decision — a huge character, a light touch, a locked crate — and the engine cannot guess it. `OnControllerColliderHit` reports the collision (rigidbody, normal); the game applies whatever impulse its design wants. Automatic pushing would also fight the character's own movement code.

   </details>

## Before moving on
<!-- bite: 840fb59b-3ef3-4fde-8cbb-ace704835165 -->

You're done when the stack settles beside the spawn, a walk into a crate shoves it at about 2.5 m/s, and you can say which body kind each thing in the market is and why.

**Next:** [[game-development/engines/unity/17-goats-that-find-their-way|Goats That Find Their Way]]. Crates fall where they land; next the goat learns to navigate the maze to Ada by baked NavMesh.

## About this lesson
<!-- bite: 3be361b6-db23-4a97-b956-ca565aabb0fa -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names may differ a little between versions. The Canvas build's Rapier crates ([[game-development/libraries/canvas-threejs/27-crates-and-a-physics-engine|lesson 27]] there) are the design reference; body-kind rules are [[game-development/26-physics-engines|core lesson 26]].
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
