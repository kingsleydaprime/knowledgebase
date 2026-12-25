---
id: 72b0f74e-d480-4036-9e5b-0162a827354d
---

# Into 3D with the Third Person Template

**Starting from a template means starting with a character who can already walk.**

## Before you start
<!-- bite: 6643323a-313a-44c7-8367-5a6fd2f4a5a0 -->

You have shipped Rooftop Runner ([[game-development/engines/unreal/13-shipping-rooftop-runner|lesson 13]]) and a working Unreal 5 install with the C++ toolchain. [[game-development/20-space-and-transforms|Core lesson 20]] covered 3D space; this lesson orients you in the template before we build on it.

After this lesson you will be able to:

- create a project from the Third Person template and say what the template gives you for free;
- read `BP_ThirdPersonCharacter`: its components, its Enhanced Input actions, and its spring-arm camera;
- stand the template character on a market-sized floor in a new level and run it camera-relative.

## What changes in 3D
<!-- bite: 0f62d99c-95fc-4e70-ad01-3270d073c36d -->

![The 3D rendering pipeline: from a corner in the world through the camera to a pixel on the screen](../../images/gd3-pipeline.svg)

Everything from the 2D lessons survives — Actors, components, Tick, Blueprints — but the stage gains a dimension and a body:

- **Z is still up**, and the other two horizontal axes are $x$ (forward, by convention) and $y$ (right). Units are still centimetres: a person is about 180 cm tall, a market cell 200 cm.
- Bodies are **skeletal meshes** driven by an animation blueprint, or capsules with a stand-in mesh — the template ships the mannequin so you never model a person to start.
- The camera is a **spring arm**: a telescoping boom from the character's shoulder, as long as nothing blocks it. It points the view, and movement is relative to where it points.

Market Maze gets a fresh project made from the **Third Person** template, so the walking, the jumping and the spring-arm camera are there from the first minute. In the other engines we build those ourselves.

## Terms used in this lesson
<!-- bite: cdec089f-2928-4ad4-b26b-6c8bf2b74e2a -->

1. **Template project**: A template project is a starter project Unreal ships (Blank, First Person, Third Person…). Choosing Third Person copies in a walking character, its input actions, its mannequin and its level — the rung we stand on, not a blank page.
2. **SkeletalMesh**: A SkeletalMesh is a skinned 3D character mesh whose bones an Anim Blueprint poses. The template's mannequin (`SK_Mannequin`) is one; its capsule does the colliding.
3. **SpringArmComponent**: A spring arm is a component that keeps its child (the camera) at a target distance along a direction, shortened by whatever it hits. Translation collision, no code.
4. **Camera-relative movement**: Movement judged against the camera's yaw, not the world's axes: press W and the character runs where the camera faces, whichever way that is.

## Step 1: make the MarketMaze project
<!-- bite: 071157eb-968c-423a-8e65-fc457ea2924f -->

1. Unreal Project Browser → **Games → Third Person**. Blueprint (we add C++ in [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]] only if the builder wants it outside the project — the template is Blueprint), Desktop, Scalable quality. Name it `MarketMaze` (no spaces, as always) and create.
2. Open it. The template's own map loads: a grey checker floor, some ramps and a sky, built to show the mannequin off.

**Done when** the Third Person template project opens on its demo map.

## Step 2: play the template
<!-- bite: 2eaf3404-5d05-43b1-a0d2-6dd3410cb877 -->

Press **Play**. Click in the viewport to capture the mouse, then:

- **WASD** — run relative to the camera (turn the camera with the mouse and W follows the view);
- **Mouse** — look around; the spring-arm camera swings behind the mannequin;
- **Space** — jump (the template's JumpZVelocity and gravity, tuned for a human-scale body).

Run up a ramp, jump off it, sprint across the checker floor. You are feeling [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]]'s gift: a character that already moves correctly in 3D.

**Done when** you have run, turned the camera, and jumped — all from the template, no code touched.

## Step 3: read BP_ThirdPersonCharacter
<!-- bite: c436b1ef-350c-4235-b49b-73fe113cf793 -->

Open `ThirdPersonCharacter` (Content → Characters/Blueprints, under the template's folders). Tour, do not yet edit:

1. **Components:** `CapsuleComponent` (the body that collides), `Mesh` (the mannequin skeletal mesh, offset so its feet meet the capsule's bottom), `CharacterMovementComponent` (Max Walk Speed, gravity, jump — human defaults), `CameraBoom` (a SpringArmComponent, target arm length a few hundred cm), and `FollowCamera` hanging off the boom's end.
2. **Input:** the template's mapping context `IMC_Default` binds WASD/stick to `IA_Move` (Axis2D), mouse motion to `IA_Look` (Axis2D), Space to `IA_Jump`. In its Event Graph, `BeginPlay` adds the mapping context through the Enhanced Input subsystem, `IA_Move`'s Triggered pin feeds **Add Movement Input** with the camera's forward/right vectors, `IA_Look` adds yaw/pitch to the controller, and `IA_Jump` calls Jump/StopJumping.
3. **The camera-relative trick** is two lines in that graph: forward = camera rotation's forward vector with pitch zeroed, right likewise; movement input = forward × (W−S) + right × (D−A). The yaw node of lesson-chasing cameras in other engines is this character's boom doing the work.

**Done when** you can point at each component and each input action in the template and say what it does.

## Step 4: our own level, market-sized floor
<!-- bite: b39912a9-f2ce-4ab9-9b69-3e162e350090 -->

1. **File → New Level → Empty Level**, save as `Content/Maps/L_Market`. This is Market Maze's map from now on.
2. Add a **Cube**: Location $(0, 0, -50)$, Scale $(24, 20, 1)$ — a $2400 \times 2000$ cm slab (the market's $24 \times 20$ m, from [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]]'s map) with its top at $z = 0$.
3. Drag in the template's `ThirdPersonCharacter` Blueprint. In its class defaults (Details on the Blueprint, Pawn section) tick **Auto Possess Player → Player 0** once, so every placed instance is the player's. Place this instance at $(-900, -700, 96)$ — capsule centre about a body-height above the floor over Ada's market spawn cell ([[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]] computes the exact cell).
4. Save and press **Play**. Run around the bare slab, camera swinging behind you, jump, land.

**Done when** the template character runs camera-relative on the new market floor in `L_Market`.

## Your project so far
<!-- bite: 3cf9dc71-9e77-446c-a6e4-5de9517c4294 -->

```text
MarketMaze/
├── MarketMaze.uproject
├── Config/                    template settings, including IMC_Default
└── Content/
    ├── Maps/
    │   ├── <template map>     the Third Person demo level (kept, unused)
    │   └── L_Market           ground slab 2400 × 2000, ThirdPersonCharacter instance
    └── Characters/
        └── Blueprints/
            └── ThirdPersonCharacter   template pawn (we edit a copy in lesson 15+)
```

An empty slab and a borrowed body. Next lesson builds the actual market on it — 63 stalls from `market.txt`, spawned by a small C++ builder the level calls at BeginPlay.

## Common pitfalls
<!-- bite: 696ef0b6-a823-4573-b7c4-6a011c38bf5f -->

1. **"The template is empty — where is the character?"** You created the project from **Blank** with a third-person *look*, or unticked the template. The character, mannequin and input assets come from choosing **Games → Third Person** in the Project Browser; a Blank project has none of them.
2. **Mouse look does nothing.** The viewport never captured the mouse: click in the game view (after Play) once. The template's look action reads mouse motion only while captured.
3. **The character falls forever in our new level.** The ground slab is missing, below $z = 0$, or the character instance was placed without Auto Possess and no pawn is possessed. Step 4's slab top at $z = 0$ plus the possessed instance is the whole requirement.

## Check your understanding
<!-- bite: 2e24216f-01b8-4943-8660-1308be68552e -->

Try each one before you open the answer.

1. <!-- q: mcq id="e6e30d6e" -->
   The template character runs toward where the camera faces when you press W, even after turning the view. What makes that happen?

   - [x] Movement input built from the camera's forward/right vectors — movement is camera-relative, not world-axis based
   - [ ] The CharacterMovementComponent reads the camera automatically
   - [ ] The spring arm pushes the character forward
   - [ ] WASD is bound directly to location edits

   <details><summary>Answer</summary>

   In `BP_ThirdPersonCharacter`, the `IA_Move` value is combined with the camera boom's forward and right vectors and passed to Add Movement Input. Turn the boom and the same W presses run the other way in world space.

   </details>

2. <!-- q: mcq id="395d2200" -->
   What does the SpringArmComponent (CameraBoom) actually do for the camera?

   - [x] Holds the camera at a target distance behind the character, shortening the arm when geometry blocks it
   - [ ] Rotates the character to face movement direction
   - [ ] Applies the gravity that makes jumps arc
   - [ ] Converts skeletal animation to movement

   <details><summary>Answer</summary>

   The boom casts from the character toward the camera's desired spot; a wall between shortens the arm so the camera stays inside the room instead of clipping through. All camera collision behaviour is that one shortened length.

   </details>

3. <!-- q: open id="3098f611" -->
   Market Maze is made as a *second* project from the template instead of continuing Rooftop Runner. In your own words, why is that the right call here?

   <details><summary>Answer</summary>

   Model answer: the Third Person template is a bundle — mannequin, character Blueprint, input actions, animation blueprint — that only arrives whole when a project is created from it. Rooftop Runner began Blank for Paper2D; grafting the template into it later means chasing each asset. A fresh template project gets the bundle at creation, the way the other builds start their 3D game from the 3D starter.

   </details>

## Before moving on
<!-- bite: 8d1ff62b-c9bd-4f73-815f-4c39d03c45b4 -->

You're done when the template project exists, you can tour its character's components and input, and its mannequin runs camera-relative on `L_Market`'s bare slab.

**Next:** [[game-development/engines/unreal/15-the-market-from-a-map|The Market from a Map]]. The slab becomes the real market: `market.txt` read by a C++ builder, 63 stalls spawned with collision, and every spawn point recorded.

## About this lesson
<!-- bite: 6905fb6d-0e69-4a51-a3a8-414c81916b75 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so template folder names may differ a little between versions and releases.
- **Level:** intermediate. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
