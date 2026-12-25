---
id: 3cda0996-774a-4d91-bcda-0277f3ebc51c
---

# Shipping Rooftop Runner

**Players don't need Unreal to play a game made with it.**

## Before you start
<!-- bite: 3ce907b9-90d0-49ec-8b52-e5f036e94d81 -->

You have [[game-development/engines/unreal/12-menus-the-hud-and-saving|lesson 12]]'s finished game: title to flag, pause, saves — all inside the editor so far. [[game-development/19-shipping-a-game|Core lesson 19]] covered what shipping means generally.

After this lesson you will be able to:

- set a project's Packaging build configuration to Shipping for Windows and Linux;
- package, then test the packaged game outside the editor;
- publish a downloadable itch.io page with the build and a screenshot.

## What shipping means in Unreal
<!-- bite: 9780e64a-42b9-491e-80a0-bc6fc9069514 -->

![The shipping pipeline: packaging picks the platform, cooking packs the used assets, the player runs game plus engine runtime](../../images/gd-ship-pipeline.svg)

Pressing Play in the editor proves the *editor* can run your game from source content. Shipping is a stricter test: **cooking** packs only the assets the level actually uses into `.pak` files, the C++ module compiles in **Shipping** configuration (optimised, logging stripped), and the engine runtime ships beside the game. Anything that only worked because the editor had it open — an uncooked asset, a Development-only path — fails here and nowhere else. That is why the packaged build gets its own test.

Unreal 5 has no web export. The itch.io page is therefore a **download**, which suits a desktop engine: the zip contains the game and its runtime, and the player's machine needs only the OS version on the page.

We zip one build for Windows and one for Linux.

## Terms used in this lesson
<!-- bite: fc5c2105-b060-42a0-8bc1-d2bf8f36015e -->

1. **Cooking**: Cooking converts editor assets into packaged form (textures compressed for the target, Blueprints compiled, only referenced assets included). The map, widgets and sounds all cook from `Content/`.
2. **Shipping configuration**: The build configuration — Development (editor-style, debuggable) versus Shipping (optimised game build). Shipping is what players get.
3. **Package**: A package is the folder the packager writes: the executable, the cooked `.pak` files, and the engine binaries. Zipping that folder is the downloadable.

## Step 1: packaging settings
<!-- bite: 816253ea-8ad1-48dc-876b-3d966bf2f8bd -->

1. **Edit → Project Settings → Packaging**. Set **Build Configuration** to **Shipping**.
2. Under **Target Platforms** (packaging page), make sure **Windows** and **Linux** support is installed. On Windows/macOS the Epic Games Launcher offers the platform support components; on Linux the bundled toolchain handles the Linux target. If a platform is missing, install it before packaging — the packager stops and names what's absent.
3. Leave **Include prerequisites** options at their defaults for a desktop zip (the runtime ships in the package).

**Done when** Packaging shows Build Configuration **Shipping** with Windows and Linux available as targets.

## Step 2: package both platforms
<!-- bite: 83dbcc03-6c73-44c4-80aa-c07822a12e7f -->

1. **File → Package Project → Build → Windows** (from your OS, choose the Windows target your installed support offers). Point the output at a new folder beside the project, `RooftopRunner_Packaged/Windows`.
2. Wait for cooking and compiling to finish. The first Shipping build compiles the `RooftopRunner` C++ module from [[game-development/engines/unreal/04-blueprints-and-cpp|lesson 04]] plus cooks every asset — expect minutes, not seconds, and a shader compile on first run.
3. Repeat for **Linux** → `RooftopRunner_Packaged/Linux`.

**Done when** both output folders contain an executable (`RooftopRunner.exe` / the Linux `RooftopRunner` binary) beside `Content/Paks/` and the engine binaries.

## Step 3: test what players get
<!-- bite: 3e489934-de5e-4d27-a241-7216d736798c -->

Copy each packaged folder somewhere *outside* the project (so no editor files can leak in) and run the executable there:

1. The title screen appears, Start works, Ada runs, jumps her rooftops, the goat patrols.
2. Esc pauses and resumes; the flag ends a run; **Play Again** restarts at the title.
3. Close, relaunch: the best score survived — the save slot is written beside the game, in the packaged build's own Saved folder, exactly as it will be on a player's machine.

Then zip each folder (`RooftopRunner_Windows.zip`, `RooftopRunner_Linux.zip`) for upload.

**Done when** both packaged builds complete a full run outside the editor and the best score persists between launches.

## Step 4: the itch.io page
<!-- bite: 41dcfcfe-a824-4a9d-8fd9-02afdca8793d -->

1. On itch.io, create a new project: **Kind of project → Downloadable game**, title *Rooftop Runner*, classification PC / Indie / Platformer.
2. Upload both zips. Mark them **Windows** and **Linux** respectively, and tick "This file will be played in browser / contains sensitive files" as *not* applicable — itch wants to know these are downloads to run, not web embeds.
3. Add a cover image: screenshot the packaged game mid-jump over the rooftops (the editor's High-Res Screenshot in PIE is the easy way).
4. Write the page: one line on the game ("Ada runs the Lagos rooftops collecting puff-puff, stomping goats, racing the flag"), controls (A/D run, Space jump, Esc pause), price **Free** (set $0, no payments setup needed), and the OS requirements matching Step 2's targets.
5. Save as a draft, download your own zips from the page, run them once more — the uploaded bytes are what you tested, now proven by round-trip.

**Done when** the itch.io page offers both platform downloads, shows the gameplay cover, and a fresh download of each zip runs a full game.

## Your project so far
<!-- bite: e01cbfa9-473b-4573-97ac-af04ab2a2cd7 -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── level1.txt / ada-sheet.* / make_tones.py / SoundSrc/
├── Config/  Source/  Content/…
│   └── (the finished game: levels, Blueprints, widgets, audio, tile assets)
└── RooftopRunner_Packaged/
    ├── Windows/               RooftopRunner.exe + Content/Paks + engine binaries
    └── Linux/                 RooftopRunner binary + Content/Paks + engine binaries
```

Rooftop Runner is shipped: a downloadable 2D game, built the Unreal way. The second game starts fresh — a new project from Unreal's Third Person template, where the ready-made character, camera and Enhanced Input setup become Market Maze's foundation.

## Common pitfalls
<!-- bite: a9841af7-7ef1-4211-a9cb-ec74c5e626b2 -->

1. **The packaged game runs but a screen is missing or grey.** Cooking includes only referenced assets; an unreferenced widget or sound the editor reaches interactively may not cook. Reference it from the level or GameMode (our widgets are created by `BP_GameMode`, so they cook) and retest the *packaged* build — PIE cannot catch this.
2. **Packaging fails on a missing platform.** The target's support was never installed (Step 1). The error names the missing component; install it in the Epic Games Launcher (Windows/macOS) rather than debugging the build.
3. **It only works from inside the project folder.** You tested the editor build, or ran the executable with the project still beside it. Test from a copied folder elsewhere (Step 3) — the packaged build must stand alone, saves and all.

## Check your understanding
<!-- bite: 8878b4ff-e7cd-479e-acd0-c447ad95ce8d -->

Try each one before you open the answer.

1. <!-- q: mcq id="75c4ce13" -->
   Why test the packaged build outside the editor instead of trusting Play In Editor?

   - [x] Packaging cooks only referenced assets and compiles Shipping — failures there (missing assets, uncooked content) never appear in PIE
   - [ ] PIE is slower than packaged builds
   - [ ] The editor cannot run Blueprints
   - [ ] Packaged builds use a different language

   <details><summary>Answer</summary>

   PIE runs the editor's copy of everything. The shipped game runs cooked `.pak` files plus a Shipping-compiled module — a different artifact. Bugs unique to that artifact only show when it runs alone.

   </details>

2. <!-- q: mcq id="afab9c7b" -->
   Why does the itch.io page offer downloads instead of "play in browser"?

   - [x] Unreal Engine 5 has no web export, so the game ships as a desktop package with its runtime
   - [ ] itch.io refuses Unreal games in the browser embed
   - [ ] Paper2D only runs on desktop installs
   - [ ] Downloads are always required by Epic's licence

   <details><summary>Answer</summary>

   UE5 dropped its HTML5 target. The package (executable + cooked content + engine runtime) is the Unreal way to ship, so itch hosts it as a downloadable for Windows and Linux.

   </details>

3. <!-- q: open id="8ab9eef6" -->
   The build configuration was switched from Development to Shipping in Step 1. In your own words, what does that switch change about the code the player runs?

   <details><summary>Answer</summary>

   Model answer: Shipping compiles the C++ module optimised with debug/logging code stripped, and pairs it with cooked assets rather than the editor's live content. The player runs a leaner, faster binary — and any behaviour that only existed in the Development/editor build disappears, which is precisely why it must be tested packaged.

   </details>

## Before moving on
<!-- bite: e77df19b-3951-4ef0-8be5-701b018a708c -->

You're done when both platform zips are on the itch.io page, a fresh download of each runs a full game, and the best score persists between launches.

**Next:** [[game-development/engines/unreal/14-into-3d-with-the-third-person-template|Into 3D with the Third Person Template]]. Rooftop Runner is shipped in 2D; Market Maze starts from Unreal's ready-made third-person character and camera in a fresh template project.

## About this lesson
<!-- bite: 6e654fa3-5a41-43fc-8b53-36e334838b10 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so menu names may differ a little between versions. First-package times and shader compiles vary by machine; no duration is promised here.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
