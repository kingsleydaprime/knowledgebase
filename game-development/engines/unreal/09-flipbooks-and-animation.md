---
id: b32333cf-b150-4fa1-b22d-308f34f7c9c3
---

# Flipbooks and Animation

**A flipbook makes still pictures look alive by showing them quickly, one after another.**

## Before you start
<!-- bite: a0f42ecf-03c1-4a30-8d5c-eb039b4331a8 -->

You have [[game-development/engines/unreal/08-the-camera|lesson 08]]'s project: animated-by-cube Ada running, jumping and framed by the following camera on the tile rooftops.

After this lesson you will be able to:

- cut four Paper2D flipbooks out of one sprite-sheet texture, with the right frame counts and speeds;
- replace a `StaticMeshComponent` with a `PaperFlipbookComponent` and align its feet to the capsule;
- pick idle/run/jump/fall from velocity and falling state each tick, and flip the sprite to face movement.

## What a sprite sheet is
<!-- bite: 896d09f8-f680-4284-bc87-32c870ea8fe6 -->

![Ada's sprite sheet: 6 columns by 4 rows of 32 by 32 frames; rows are idle, run, jump and fall](../../images/gd-sprite-sheet.svg)

`ada-sheet.svg` is one image holding every pose: 6 columns × 4 rows of 32 × 32 frames, 192 × 128 px in all. Row 0 is idle (2 frames), row 1 is run (6 frames), row 2 is jump (1 frame), row 3 is fall (1 frame). One texture, ten frames, four named animations.

Paper2D's answer to an animation is a **flipbook**: an asset that lists frames (sub-rectangles of a texture), a frames-per-second speed, and whether it loops. A `PaperFlipbookComponent` plays one flipbook; swapping the component's flipbook swaps the pose. That swap, driven by velocity, is the whole animation system for a 2D character.

The blue cube was a stand-in for Ada's $20 \times 28$ collision box. The box still does the colliding, and the sprite is what the player sees.

## Terms used in this lesson
<!-- bite: 2e67684a-3559-4feb-bca1-2a5bd7a508c2 -->

1. **PaperFlipbook**: A flipbook is a Paper2D asset: a list of texture frames, a speed in frames per second, and a loop flag. `PB_Run` is 6 frames at 12 fps, looping.
2. **PaperFlipbookComponent**: The component that draws a flipbook. It replaces `Body` (the cube) on `BP_Ada`; the capsule collision is untouched.
3. **Source region**: A source region is one frame's rectangle inside the sheet texture. Run frame 3 is the $32 \times 32$ square starting at $(96, 32)$ on the sheet.

## Step 1: get the sheet as a texture
<!-- bite: 92cc543d-285e-45e3-bf1d-5f396767fea9 -->

Unreal imports PNG textures reliably; convert the shared SVG at its native size first (one command on Linux/macOS if you have `rsvg-convert`, or any SVG editor's export):

```bash
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/ada-sheet.svg
rsvg-convert -w 192 -h 128 ada-sheet.svg -o ada-sheet.png
```

Import `ada-sheet.png` into `Content/Textures/` (drag it into the Content Browser). Select it and set **Filter** to **Nearest** in its Texture details, so the 32 px frames stay crisp instead of blurring — the native-size assumption below depends on the import coming in at exactly $192 \times 128$.

**Done when** `ada-sheet` sits in Content/Textures at 192 × 128 with Nearest filtering.

## Step 2: four flipbooks from one sheet
<!-- bite: 0d7c1eb8-a62e-44c7-b188-132ce97113b5 -->

Create a **Paper2D → Flipbook** asset for each row, then open it in the Flipbook Editor, set **Source Texture** to `ada-sheet`, **Frame Size** $(32, 32)$, and select that row's cells as its frames:

| Flipbook | Sheet row | Frames | Speed | Loop |
|---|---|---|---|---|
| `PB_Idle` | 0 | 0–1 | 2 fps | yes |
| `PB_Run` | 1 | 0–5 | 12 fps | yes |
| `PB_Jump` | 2 | 0 | 12 fps | no |
| `PB_Fall` | 3 | 0 | 12 fps | no |

Save each. One asset per named pose, exactly like the other builds' animation resources.

**Done when** four flipbook assets exist, each previewing its row's frames at its speed.

## Step 3: Sprite replaces Body
<!-- bite: c3b43fd5-426d-42e1-9972-fa885f0b528b -->

In `BP_Ada`:

1. Delete the `Body` StaticMeshComponent.
2. **Add → Paper Flipbook Component**, name it `Sprite`. Set **Flipbook** to `PB_Run`.
3. Orient and align it:
   - **Relative Rotation Roll ($x$)** $-90°$ — the tile map's rotation from [[game-development/engines/unreal/07-the-level-as-a-tile-map|lesson 07]], laying the sprite's plane into the world $x$–$z$ plane facing the camera;
   - **Relative Location** $(0, 0, 2)$. The frame is 32 cm tall, centred on the component: its bottom sits 16 cm below centre, while the capsule's bottom is 14 cm below centre. Raising the sprite 2 cm puts her feet exactly on the capsule's feet. (The sign is $+2$ here where Godot used $-2$, because $z$ grows up in Unreal and down on Godot's screen.)
4. Compile. The Character's built-in `Mesh` stays empty and hidden; `Sprite` is the visible body now.

**Done when** `BP_Ada` previews as Ada's sprite standing in the capsule, feet aligned, and compiles.

## Step 4: choose the pose every tick
<!-- bite: fdee79af-d131-458f-9f0c-7d4b640b0ddb -->

Extend the existing `Event Tick` in `BP_Ada` (the lesson-06 timers stay). Add a float variable **Facing** (default $1$), then:

1. Get the velocity once: **Get Velocity** (on self, the Character) — a vector. Break it: use its **X** for run/facing, its **Z** for jump vs fall.
2. Pick the desired flipbook:
   - **Is Falling** is true → `PB_Jump` if velocity Z $> 10$, else `PB_Fall`;
   - else if $|$velocity X$| > 10$ → `PB_Run`, and set `Facing` to the sign of velocity X ($1$ or $-1$: **Sign** node, or a branch);
   - else → `PB_Idle`.
3. Swap only on change: compare the desired flipbook with **Get Flipbook** on `Sprite`; if different, **Set Flipbook**. (Setting it every tick restarts the animation at frame 0 — the classic frozen-runner bug.)
4. Flip: set `Sprite`'s **Relative Scale** to (`Facing`, $1$, $1$) whenever Facing changes. Her sheet faces right, so a negative facing mirrors it instead of needing left-facing copies.

**Done when** `BP_Ada` compiles with the velocity-driven choice, the change guard, and the facing flip.

## Step 5: watch her act
<!-- bite: c9873fd2-5528-4e7c-a94c-77c4cf208e4f -->

Save and press **Play**. Stand still (idle breathing), run (legs cycling), jump (rise pose), fall (fall pose), run back left (mirrored).

**Done when** Ada idles, runs, rises, falls and flips correctly, with feet on the capsule's feet throughout.

## Worked example: which frame at time t
<!-- bite: 67912650-e6a3-4e93-87f6-dc250dffffcc -->

A looping flipbook's frame is the elapsed time in the animation times its speed, wrapped by the frame count.

**Formula:** frame $= \lfloor t \times \text{fps} \rfloor \bmod \text{count}$

**What we know:** run animation, 6 frames at 12 fps; $t = 0.30$ s into the run.

**What we want:** frame $= ?$

$$\lfloor 0.30 \times 12 \rfloor \bmod 6 = \lfloor 3.6 \rfloor \bmod 6 = 3$$

Frame 3 of the run row: source square at $(3 \times 32, 1 \times 32) = (96, 32)$ on the sheet. One full run cycle takes $\frac{6}{12} = 0.5$ s, and at 220 cm/s Ada travels 110 cm per cycle — about three and a half tiles per stride loop, which is why the run reads at this speed.

## Your project so far
<!-- bite: ff54fcb6-37fd-4e36-98db-32cb633dac94 -->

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
    │   └── L_RooftopRunner    Sky, TM_Level1, BP_Ada, BP_Camera
    ├── Blueprints/
    │   ├── BP_Ada             Character: capsule + Sprite (PB_*), velocity-picked poses
    │   └── BP_Camera          ortho 640, clamp + FInterpTo follow
    ├── Flipbooks/
    │   ├── PB_Idle            row 0, 2 frames @ 2 fps, looping
    │   ├── PB_Run             row 1, 6 frames @ 12 fps, looping
    │   ├── PB_Jump            row 2, 1 frame
    │   └── PB_Fall            row 3, 1 frame
    ├── Input/                 IA_Move, IA_Jump, IMC_Rooftop
    ├── Textures/              T_RootTile, ada-sheet (192 × 128, Nearest)
    ├── TS_Rooftop / TM_Level1
    └── Materials/             M_Sky, M_Ada
```

Ada has a face now. The level's markers — one goat, six puff-puffs — are still just letters in `level1.txt`. Next lesson places them as Actors and gives the goat a brain.

## Common pitfalls
<!-- bite: 662b7cfa-28bb-44bb-b087-c5fca26e0998 -->

1. **Ada moonwalks in place (run frames cycle, legs frozen at frame 0).** `Set Flipbook` is called every tick, restarting `PB_Run` each frame. Guard the swap with the Get Flipbook comparison from Step 4.
2. **Ada floats 2 cm or sinks 2 cm.** The sprite offset sign came from a $y$-down build: here it is $+2$ on $z$. Feet at capsule bottom ($z$ centre $-14$) is the test — look at her standing on a tile edge.
3. **The sprite is edge-on or backwards.** The Roll $-90°$ from Step 3 is missing or $+90°$: with the wrong sign she faces away from the side camera and mirrors when she should not. Check the preview in `BP_Ada` before blaming the logic.

## Check your understanding
<!-- bite: 0f45656d-82c5-49d9-a914-71add9d09bff -->

Try each one before you open the answer.

1. <!-- q: mcq id="73f573d8" -->
   The run flipbook has 6 frames at 12 fps. At $t = 0.30$ s into the run, which frame shows?

   - [x] Frame 3
   - [ ] Frame 0
   - [ ] Frame 6
   - [ ] Frame 12

   <details><summary>Answer</summary>

   $\lfloor 0.30 \times 12 \rfloor \bmod 6 = 3 \bmod 6 = 3$. The multiply gives the absolute frame count since the loop start; the mod wraps it into the 6-frame cycle.

   </details>

2. <!-- q: mcq id="ea4a15cc" -->
   Why does `BP_Ada` compare the desired flipbook with `Get Flipbook` before calling `Set Flipbook`?

   - [x] Setting the same flipbook every tick restarts it at frame 0, freezing the run cycle
   - [ ] `Set Flipbook` is too slow to call per tick for any other reason
   - [ ] The component refuses being set twice
   - [ ] Blueprints cannot call `Set Flipbook` in Tick

   <details><summary>Answer</summary>

   `Set Flipbook` resets playback. Called every tick, `PB_Run` never advances past its first frame — Ada would slide. The guard pays the swap cost only when the pose actually changes.

   </details>

3. <!-- q: open id="74c7ed9d" -->
   Ada's sheet only faces right. In your own words, how does she come to face left in this lesson, and why is that better than drawing a left-facing sheet?

   <details><summary>Answer</summary>

   Model answer: `Facing` tracks the sign of her horizontal velocity, and `Sprite`'s relative X scale is set to `Facing` — at $-1$ the component mirrors the sprite. That keeps one sheet, one set of flipbooks and one source of truth; a left-facing sheet doubles every frame and can drift out of sync with the right-facing one.

   </details>

## Before moving on
<!-- bite: 3109e6f3-988b-4e85-90ef-bd7af14514e6 -->

You're done when Ada idles breathing, runs with legs moving, rises with the jump pose and falls with the fall pose, and flips when she runs left.

**Next:** [[game-development/engines/unreal/10-goats|Goats: Patrol, Chase and Stomp]]. The level's `G` and `*` markers become Actors: a patrolling goat, puff-puff pickups, and the stomp-or-hurt question every touch must answer.

## About this lesson
<!-- bite: 5cbeeb9d-a166-4118-afa7-24bf3b72a300 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so Flipbook Editor names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
