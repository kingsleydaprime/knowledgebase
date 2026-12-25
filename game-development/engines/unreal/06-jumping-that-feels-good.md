---
id: 3e7e1518-df3d-4db0-aa10-f0fc31164094
---

# Jumping That Feels Good

**Unreal can make Ada jump, but it can't make the jump feel good by itself.**

## Before you start
<!-- bite: 0ca434bc-04ed-4721-b3eb-b6840b5edf20 -->

You have [[game-development/engines/unreal/05-input-and-running|lesson 05]]'s project: Ada the Character running and stopping on a temporary floor slab, with no jump yet. [[game-development/10-game-feel|Core lesson 10]] covered why jumps feel good or floaty.

After this lesson you will be able to:

- set gravity and jump velocity on the movement component to the shared numbers;
- explain, in ticks, how coyote time and jump buffering forgive early and late presses;
- make a tap jump lower than a held jump with the jump cut.

## What a jump is made of
<!-- bite: b5abe339-96ad-4364-b3f1-ba2e056976cb -->

Unreal does not have a "jump" feature either: it has a body, a velocity, and the question "is anything under you?" `IsFalling` on the movement component answers that from the capsule's contact with the floor. A jump is setting the upward velocity once, at the moment the body leaves the ground, and letting gravity take it back.

Everything after that is timing forgiveness, because real players press jump a few hundredths of a second early or late and blame the game. The next section names the three pieces: coyote time, jump buffering and the jump cut. The engine does the jump cut for us, and the other two are ours to add. Gravity and the upward speed are just settings on the movement component.

![The jump arc step by step: the formula says 106.8, the stepped game reaches about 102 after 20 steps, at gravity 1800](../../images/gd-jump-arc.svg)

## Terms used in this lesson
<!-- bite: e3b50e37-59e1-46c0-965d-f755fd22ddc2 -->

1. **GravityScale**: GravityScale multiplies the movement component's base gravity (980 cm/s² in Unreal). The shared feel for Rooftop Runner is 1800 cm/s², so ours is $1800 \div 980 \approx 1.84$.
2. **JumpZVelocity**: JumpZVelocity is the upward velocity, in cm/s, the movement component gives the character on a jump. Ours is 620 — the same speed every other build jumps with.
3. **Coyote time**: Coyote time is a short grace period after leaving the floor during which a jump press still works — here 0.1 s, about 6 ticks at 60 fps. It forgives pressing jump slightly *late*, just after running off an edge.
4. **Jump buffering**: Jump buffering remembers a jump press made slightly *before* landing, and fires it the moment the body lands — here also 0.1 s. It forgives pressing jump slightly *early*.
5. **Jump cut**: The jump cut is the engine shortening the jump when the button is released early: the movement component reins in the upward velocity, so a tap jumps lower than a hold.

## Step 1: the jump action
<!-- bite: 1d637c4e-907d-4ed5-b08c-4d1bbed8c800 -->

1. Create `IA_Jump` (Input Action, **Boolean**) in `Content/Input`.
2. Open `IMC_Rooftop` and add a mapping: **Space → IA_Jump**.

**Done when** `IMC_Rooftop` binds Space to `IA_Jump`.

## Step 2: gravity and jump velocity
<!-- bite: c27e628a-bc15-4543-bf99-ae4c7d4d8be9 -->

Select `CharacterMovementComponent` in `BP_Ada` and set:

- **Gravity Scale** $1.84$ ($1800 \div 980 = 1.837$, rounded — see the worked example below);
- **Jump Z Velocity** $620$
- **Jump Max Count** $1$ (no double jump to forgive later);

Those are movement-component settings; the Character's own defaults stay as [[game-development/engines/unreal/05-input-and-running|lesson 05]] left them.

**Done when** the movement component shows Gravity Scale 1.84 and Jump Z Velocity 620.

## Worked example: the gravity scale, and how high the jump goes
<!-- bite: 77178255-55aa-43d7-8887-6e5ad065e7ed -->

Two numbers to derive before wiring anything: the scale, and the height it buys.

**Gravity scale.** Wanted gravity is 1800 cm/s²; the base is 980.

**Formula:** GravityScale $= \dfrac{\text{wanted gravity}}{\text{base gravity}}$

**What we know:** wanted $= 1800$ cm/s², base $= 980$ cm/s².

**What we want:** GravityScale $= ?$

$$\frac{1800}{980} = 1.837 \approx 1.84$$

**Jump height.** Height from a jump speed comes from trading speed for height against gravity: $\text{height} = \dfrac{v^2}{2g}$.

**What we know:** jump speed $v = 620$ cm/s, gravity $g = 1800$ cm/s².

**What we want:** height $= ?$

$$h = \frac{620^2}{2 \times 1800} = \frac{384400}{3600} = 106.8 \text{ cm}$$

That is the continuous formula's answer. The game steps in ticks, applying gravity before each move, so the stepped jump peaks a little lower — near 102 cm in the other builds, about 6 ticks to hold the coyote window and 0.34 s up to the peak either way. A 32 cm tile is a third of the jump, so Ada clears a one-tile step easily and a three-tile wall not at all — remember that in [[game-development/engines/unreal/07-the-level-as-a-tile-map|lesson 07]]'s level.

## Step 3: coyote time, buffering and the jump cut
<!-- bite: e069cca5-3d16-4e63-b3f6-e5d20cd0bb2c -->

In `BP_Ada`, add two float variables, **Coyote Timer** and **Buffer Timer**, both default $0$.

**The timers (Event Tick).** Add an **Event Tick** node — this Tick only runs the timers and the jump test; it moves nothing:

1. **Is Falling** (on the Character Movement component — drag from `CharacterMovement`, find **Is Falling**). If *not* falling, set `Coyote Timer = 0.1`; else set `Coyote Timer = Coyote Timer − DeltaTime`.
2. Every tick, `Buffer Timer = Buffer Timer − DeltaTime`.
3. Then the jump test: if `Buffer Timer > 0` **and** `Coyote Timer > 0`, call **Jump**, and clear both timers to $0$.

**The press and the release.** Add the **IA_Jump** input event node:

- **Started** pin → set `Buffer Timer = 0.1`. (Do not call Jump here: the press is remembered, and Tick fires it when the timers agree.)
- **Completed** pin → **Stop Jumping**. With the button released, the movement component stops honouring the jump and reins in the upward velocity — the jump cut, built in. A tap therefore jumps lower than a hold, with no extra code.

Read the Tick as a sentence: *standing refills the coyote timer; walking off an edge starts it draining; a press anywhere near the ground is buffered for a tenth of a second; when both kindnesses overlap, jump once and spend both.*

**Done when** `BP_Ada` compiles with the two timers, the Tick test, and the Started/Completed pins wired.

## Seeing the coyote time
<!-- bite: adc8f754-8648-494e-bd17-1fc6ce2c2f85 -->

![Coyote time: after Ada runs off the ledge the jump still works for 6 ticks, 0.1 s at 60 ticks a second](../../images/gd-coyote.svg)

## Step 4: feel it
<!-- bite: 8c66cacd-45ef-41e0-870e-94594c3d6f50 -->

Save and press **Play**. Work through four checks:

1. **Held jump:** hold Space — Ada peaks near 100 cm.
2. **Tap jump:** tap Space — she peaks visibly lower (the cut).
3. **Coyote jump:** run right off the test floor's edge and press Space a beat *after* leaving it — she jumps anyway.
4. **Buffered jump:** fall beside the floor and press Space just *before* landing — she jumps the instant her feet touch.

**Done when** all four feel different and correct: held high, tap low, coyote forgiving late, buffer forgiving early.

## Your project so far
<!-- bite: f644a267-2833-40e8-881f-f9c652da81bb -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── Config/                  settings, including Paper2D and IMC_Rooftop
├── Source/
│   └── RooftopRunner/
│       └── AdaMover.h/.cpp    lesson 04's demonstration (unused in play)
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, TestFloor, BP_Ada (Character), CameraActor
    ├── Blueprints/
    │   └── BP_Ada             + gravity 1.84, jump 620, coyote/buffer timers, jump cut
    ├── Input/
    │   ├── IA_Move            Axis1D
    │   ├── IA_Jump            Boolean (Space)
    │   └── IMC_Rooftop        A/D + arrows → IA_Move, Space → IA_Jump
    └── Materials/             M_Sky (57A6FF), M_Ada (2B6CB0)
```

Ada jumps nicely off a slab that is about to be deleted. Next lesson replaces the slab with the real level — a Paper2D tile map built from the shared `level1.txt`.

## Common pitfalls
<!-- bite: 5e76f419-6aee-49b9-aa0e-0462176974e2 -->

1. **The jump feels floaty and low.** Gravity Scale is still $1.0$, so gravity is Unreal's 980 cm/s² instead of our 1800. At 980 the same 620 jump would peak $620^2 \div (2 \times 980) \approx 196$ cm — nearly double height, and slow. The 1.84 is the lesson.
2. **Coyote time never expires.** The `Coyote Timer` refill runs every tick regardless of falling (the Is Falling branch is inverted or missing), so Ada can jump at any point in a fall. Refill belongs only in the *not falling* branch.
3. **She jumps again the instant she lands.** A buffered press was not cleared when the jump fired, so landing with `Buffer Timer` still positive re-triggers. Clear both timers inside the jump test.

## Check your understanding
<!-- bite: e11d49b8-80f3-4a4f-bf1b-2a8b0f607f19 -->

Try each one before you open the answer.

1. <!-- q: exact id="f0f5f20d" answer="106.8" sigfigs="3" -->
   Jump speed is 620 cm/s and gravity is 1800 cm/s². What does the formula $h = \dfrac{v^2}{2g}$ give?

   <details><summary>Answer</summary>

   $h = \dfrac{620^2}{2 \times 1800} = \dfrac{384400}{3600} = 106.8$ cm. (The tick-stepped game peaks a little lower, near 102 cm — close, but not the formula's number.)

   </details>

2. <!-- q: mcq id="608f0279" -->
   Coyote time is 0.1 s and the game ticks about 60 times a second. For how many ticks after leaving the floor can the player still jump?

   - [x] About 6 ticks
   - [ ] 1 tick
   - [ ] 60 ticks
   - [ ] Until she lands

   <details><summary>Answer</summary>

   $0.1 \text{ s} \times 60 = 6$ ticks. The timer drains by `DeltaTime` each tick while falling, so it spends its tenth of a second in roughly six frames.

   </details>

3. <!-- q: open id="5256368e" -->
   Coyote time and jump buffering are both 0.1 s timers. What different player mistakes does each one forgive?

   <details><summary>Answer</summary>

   Model answer: coyote time forgives pressing jump slightly *late* — just after running off a ledge, when the player meant to jump from the edge. Jump buffering forgives pressing jump slightly *early* — just before landing, when the player is mashing jump on the way down. One looks backwards from the edge, the other forwards to the floor.

   </details>

## Before moving on
<!-- bite: 7f0a35dd-4fa0-4261-915c-6e4e7209076e -->

You're done when a held jump peaks near 100 cm, a tap is visibly lower, and you have felt both the coyote jump off the test floor's edge and the buffered jump on landing.

**Next:** [[game-development/engines/unreal/07-the-level-as-a-tile-map|The Level as a Tile Map]]. The slab is deleted and the real rooftops go in, painted into a Paper2D tile map row by row from `level1.txt`.

## About this lesson
<!-- bite: b04ae258-4551-41cb-8216-8f9b33a6692c -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so node names may differ a little between versions. The height formula is asserted by `scripts/diagrams/gamedev.py`, which draws the jump arc.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
