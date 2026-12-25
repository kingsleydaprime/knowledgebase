---
id: 656575d5-8958-4abf-b43e-1dcb69123819
---

# Sprites and Animation

**Ada's picture should always match what her body is doing.**

## Before you start
<!-- bite: c363ca72-300e-4d2c-8e68-90eaeede8d9a -->

You have [[game-development/engines/unity/07-the-camera|lesson 07]]'s project: Ada runs, jumps and the camera follows, drawn as a placeholder texture built in `PlayerController.Awake()`. [[game-development/12-sprites-and-animation|Core lesson 12]] explained sprite sheets; the Canvas build's [[game-development/libraries/canvas-threejs/12-sprites-and-animation/index|lesson 12]] uses the same sheet, the same frame layout, and the same animation speeds.

After this lesson you will be able to:

- import a sprite sheet at 100 pixels per unit and slice it into 32 × 32 frames;
- build animation clips and an AnimatorController with parameters and transitions;
- drive idle/run/jump/fall from velocity and grounded state, and flip the sprite to face movement.

## What a sprite sheet is
<!-- bite: efb207a2-aa83-4863-b110-e1f84d88d9e9 -->

![Ada's sprite sheet: 6 columns by 4 rows of 32 by 32 frames; rows are idle, run, jump and fall](../../images/gd-sprite-sheet.svg)

`ada-sheet.svg` is one image holding every pose: 6 columns × 4 rows of 32 × 32 frames, 192 × 128 px in all. Row 0 is idle (2 frames), row 1 is run (6 frames), row 2 is jump (1 frame), row 3 is fall (1 frame). An animation is just "this row, these frames, at this speed" — the same data the Canvas build keeps in its `ANIMS` table.

The one Unity wrinkle: Godot and Pygame rasterise SVG natively, Unity does not import SVG as a sprite reliably — so the sheet is rasterised once, to PNG, as part of Step 1. One-time conversion, after which the PNG is the asset the project versions.

Ada stops being a blue box here. The sheet is sliced into frames, the frames become clips, and an **Animator** picks the clip: idle, run, jump or fall. You draw that choice as a state machine in the Animator window instead of writing a chain of `if` lines.

## Terms used in this lesson
<!-- bite: 2e95066d-2fd4-4571-b3d5-bc6cbc6b8961 -->

1. **Sprite**: A sprite is a picture drawn in the world. A sliced sheet's frames are each a Sprite asset; the Animator swaps which sprite a `SpriteRenderer` shows, many times a second for animation.
2. **Animation clip**: A clip is a timed sequence: which sprite at which second. Idle is frames 0–1 of row 0 at 2 fps; run is row 1's 6 frames at 12 fps.
3. **AnimatorController**: The AnimatorController is the state machine asset: states (Idle, Run, Jump, Fall), parameters (the values code sets), and transitions with conditions between states. Assign it to the `Animator` component.
4. **Parameter**: A parameter is a value — float, bool, trigger — that code writes and transition conditions read. Ours: `AbsSpeedX` and `VelY` (floats) and `Grounded` (bool), all set from the Rigidbody2D each step.

## Step 1: get the sheet, as a PNG
<!-- bite: a4a4e7d1-c219-42a2-956b-f4a56c8377c8 -->

Download the shared sheet into the project root, beside `Player.prefab`'s folder:

```bash
curl -o ada-sheet.svg https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/ada-sheet.svg
rsvg-convert -w 192 -h 128 ada-sheet.svg -o ada-sheet.png
```

The conversion needs `rsvg-convert` (the `librsvg2-bin` package on Debian/Ubuntu); Inkscape does the same job (`inkscape ada-sheet.svg --export-filename=ada-sheet.png -w 192 -h 128`); if neither is at hand, open the SVG in a browser-based editor and export a 192 × 128 PNG. Move or copy `ada-sheet.png` into `Assets/` (the `.svg` can stay out of the project — Unity would only import it as a texture nobody uses). Then select `ada-sheet.png` in the Project panel and set in the Inspector:

- **Texture Type**: Sprite (2D and UI); **Sprite Mode**: Multiple;
- **Pixels Per Unit**: 100 (the template default — the conversion this whole course is built on);
- **Filter Mode**: Point, **Compression**: None — pixel art stays crisp instead of being blurred and squeezed.

Click **Apply**. The sheet must land at exactly 192 × 128: the slices in Step 2 are placed by pixel, and a 384-wide export would halve every frame's world size at the same PPU.

**Done when** `ada-sheet.png` shows in the Project panel as a Multiple sprite, 192 × 128.

## Step 2: slice the sheet
<!-- bite: f5c6f0ee-38d1-4e5f-af16-712e57823ae6 -->

1. Select `ada-sheet.png` and open the **Sprite Editor** (button at the top of the Inspector).
2. **Slice → Grid By Cell Size**, set **Pixel X** and **Pixel Y** to 32, and click **Slice**. Unity cuts 6 × 4 = 24 sprites named `ada-sheet_0` … `ada-sheet_23`, numbered left-to-right, top-to-bottom across rows — **row-major from the top-left**.
3. Close the Sprite Editor and **Apply**.

Row-major numbering is the layout to memorise: idle is sprites 0–1, run is 6–11, jump is 12, fall is 18. (The bottom row of a sheet starts at index 18 because Unity numbers from the top of the image while the world grows up — the same flip as the Tilemap lesson.)

**Done when** the Project panel expands `ada-sheet.png` into 24 sliced sprites.

## Step 3: clips and the Animator
<!-- bite: d54fb9ee-a758-48a3-af06-de62b73214aa -->

1. In the Project panel, right-click → **Create → Animator Controller**, name it `AdaAnimator`. Double-click it to open the Animator window; it starts with one **Entry** node and an empty **Any State** — no states yet.
2. Make the four clips. For each row: select its sprites in the Project panel (click the first, Shift-click the last), then open the **Animation** window (**Window → Animation**) and click **Create** beside the clip name field, naming it `idle`, `run`, `jump`, `fall`. Unity creates a clip holding the selected sprites in order. Then open each clip (double-click) and set **Samples** in its Animation curve header: idle $2$, run $12$, jump and fall $12$ (one frame — the speed is harmless).
3. Drag the four clips into the Animator window to create four states. Right-click **idle → Set as Layer Default**.
4. Add parameters (the parameters list at the window's top-left): `AbsSpeedX` (Float), `VelY` (Float), `Grounded` (Bool).
5. Add transitions, each with **Has Exit Time** unticked and **Transition Duration** 0 drawn from the first state to the second (drag from a state's edge):
   - Idle → Run: `Grounded` is true **and** `AbsSpeedX` Greater $0.1$;
   - Run → Idle: `Grounded` is true **and** `AbsSpeedX` Less $0.1$;
   - Idle → Jump and Run → Jump: `Grounded` is false **and** `VelY` Greater $0$;
   - Jump → Fall: `VelY` Less $0$;
   - Fall → Idle and Fall → Run: `Grounded` is true (the destination then re-sorts idle/run by speed next frame — or add both speed conditions and skip an intermediate frame; choose the two-condition version if the one-frame idle flicker on landing bothers you).
6. Select `Body` in `Player.prefab` (edit the prefab), **Add Component → Animator**, and drag `AdaAnimator` into its **Controller** slot. Delete the placeholder texture block from `Awake()` in `PlayerController.cs` (the `Texture2D`/`Sprite.Create` lines) — the Animator now owns her picture. Also delete the SpriteRenderer's own Sprite assignment if the prefab still carries one: the Animator writes it every frame.

That is the whole machine: four states, three parameters, conditions on velocity and floor contact — the same selection the other builds write as an if-chain, drawn instead. Transitions with duration 0 and no exit time mean the state follows the parameters immediately, every frame the Animator evaluates.

**Done when** the Animator window shows four states wired as above, and Body's Animator component references `AdaAnimator`.

## Step 4: drive the Animator from the controller
<!-- bite: 46772f47-9f57-4346-8971-60a0af4a4f3c -->

Add to `PlayerController.cs`: cached references, a `facing` memory set in `FixedUpdate`, and the parameter writes after the velocity is set each step. The timing lines from [[game-development/engines/unity/04-input-and-running|lesson 04]]–[[game-development/engines/unity/05-jumping-that-feels-good|lesson 05]] stay exactly as they are; the new code sits at the end of `FixedUpdate` (after the velocity writes), with two fields and an `Awake` fetch:

```csharp
    Animator _animator;
    SpriteRenderer _sprite;
    float _facing = 1f;

    // in Awake():
    _animator = GetComponentInChildren<Animator>();
    _sprite = GetComponentInChildren<SpriteRenderer>();
```

```csharp
    // at the end of FixedUpdate(), after the velocity writes:
    if (direction != 0f)
        _facing = direction;
    _sprite.flipX = _facing < 0f;
    _animator.SetFloat("AbsSpeedX", Mathf.Abs(_rb.linearVelocity.x));
    _animator.SetFloat("VelY", _rb.linearVelocity.y);
    _animator.SetBool("Grounded", _col.IsTouchingLayers(_groundMask));
```

Three things to notice. `_facing` updates only while a direction is pressed, so she keeps facing the way she last ran — the same memory variable as the other builds; setting it from the no-input case would snap her right at every stop. `flipX` mirrors the sprite, because the sheet faces right and left-facing copies would double the asset. And the parameters are the *state the transitions read*: speed magnitude for idle/run (direction is the sprite's business, not the Animator's), vertical velocity's sign for jump/fall, and the lesson-05 grounded test for the floor.

Save and press **Play**. Run, jump, stop, run back left.

**Done when** Ada breathes at idle, runs with legs moving, rises with the jump pose and falls with the fall pose, and flips when she runs left.

## Worked example: which frame at time t
<!-- bite: 6b1aff66-9e8a-4766-b301-7706b4f664c1 -->

The frame index is the elapsed time in the animation times its speed, wrapped by the frame count.

**Formula:** frame $= \lfloor t \times \text{fps} \rfloor \bmod \text{count}$

**What we know:** run animation, 6 frames at 12 fps; $t = 0.30$ s into the run.

**What we want:** frame $= ?$

**Put in the values:**

$$\lfloor 0.30 \times 12 \rfloor \bmod 6 = 3$$

Frame 3 of the run row: sprite `ada-sheet_9` (row 1 begins at index 6). One full run cycle takes $\frac{6}{12} = 0.5$ s, and at 2.2 units/s Ada covers $2.2 \times 0.5 = 1.1$ units per cycle — a bit over three tiles per stride loop, which is why the run cycle and the run speed have to be tuned together.

## Your project so far
<!-- bite: 35139fff-6a86-43a7-b0af-7ab5cc0b3427 -->

```text
rooftop-runner/
├── Assets/ada-sheet.png          192 × 128, sliced 6 × 4 (sprites _0 … _23)
├── Assets/AdaAnimator.controller Idle / Run / Jump / Fall + 3 parameters
├── Assets/idle.anim, run.anim, jump.anim, fall.anim
└── Assets/Prefabs/Player.prefab  Player (PlayerController)
                                  └── Body (SpriteRenderer + Animator)
```

## Common pitfalls
<!-- bite: 427e328a-0442-42cc-9488-897fef8805a2 -->

1. **Ada is the wrong size or blurry.** The PNG imported at a size other than 192 × 128 (a 2× export), or Pixels Per Unit is not 100, or Filter Mode is not Point. All three are Inspector numbers from Step 1; fix the import, not the scene.
2. **She plays run while standing, or never leaves idle.** A transition condition is inverted (Greater/Less), **Has Exit Time** is still ticked so transitions wait for the clip's end, or a parameter name in code (`"AbsSpeedX"`) does not match the Animator's exactly — strings, not references, so a typo fails silently.
3. **She runs backwards but still faces right.** `flipX` is never set, or `_facing` is overwritten by the no-input case (direction 0). Update facing only while a direction is pressed, then apply it every step.

## Check your understanding
<!-- bite: 9fca178d-fcc0-4cc7-9905-6b6a4cf286e7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="063cdd3a" -->
   The run animation has 6 frames at 12 fps. At $t = 0.45$ s into the run, which frame is showing?

   - [x] Frame 5
   - [ ] Frame 3
   - [ ] Frame 0
   - [ ] Frame 11

   <details><summary>Answer</summary>

   $\lfloor 0.45 \times 12 \rfloor \bmod 6 = \lfloor 5.4 \rfloor = 5$. A full cycle is 0.5 s, so 0.45 s is near the end of the first loop.

   </details>

2. <!-- q: mcq id="76adfa93" -->
   Ada is grounded and `AbsSpeedX` is 0. Which state is the Animator in?

   - [x] Idle
   - [ ] Run
   - [ ] Fall
   - [ ] Jump

   <details><summary>Answer</summary>

   Grounded with `AbsSpeedX < 0.1` matches the Idle transitions. Run needs speed above 0.1, and Jump/Fall need `Grounded` false.

   </details>

3. <!-- q: open id="8a2f954d" -->
   Why do the transitions have **Has Exit Time** unticked and duration 0?

   <details><summary>Answer</summary>

   Model answer: exit time means "leave only when the clip reaches this point" — with it ticked, a one-frame jump pose would hold for its whole (tiny) cycle before falling could start, and a two-frame idle at 2 fps would take a second to leave. The state must follow the body's actual state immediately: rising is jump *now*, grounded-and-still is idle *now*. Duration 0 removes the cross-fade that would blend poses the game never shows.

   </details>

## Before moving on
<!-- bite: 2509402a-de60-4884-b13d-be47e7cdcb93 -->

You're done when all four animations play in the right states, she flips on direction change, and you can compute the frame at any $t$ from the formula above.

**Next:** [[game-development/engines/unity/09-goats|Goats]]. Ada looks alive; next something in the world starts moving too — a goat with patrol and chase states, puff-puff to collect, and stomp-or-hurt collisions.

## About this lesson
<!-- bite: 8697363e-12ba-4ee0-8d3a-bf4657d0948f -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names may differ a little between versions. The sheet layout and speeds are the shared ones asserted by `scripts/diagrams/gamedev.py`.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
