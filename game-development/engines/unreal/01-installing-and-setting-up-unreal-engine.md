---
id: 3432c78a-268c-4c5b-b26a-42d9909282c8
---

# Installing and Setting Up Unreal Engine

**Installing Unreal takes patience and a lot of free disk space.**

## Before you start
<!-- bite: 02311454-bfef-4df9-9287-62c6c1ec2ab1 -->

You know basic programming: variables, functions, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]]. Unreal's code is C++ and its visual scripting is Blueprints. You've read [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]].

Unreal asks a lot of a computer: a graphics card with up-to-date drivers, 16 GB of memory or more, and tens of gigabytes of free disk space.

After this lesson you will be able to:

- install Unreal Engine 5 on Windows, macOS or Linux;
- install the C++ toolchain Unreal needs on each system;
- make a project with the Paper2D plugin for Rooftop Runner, find your way round the editor, and play it.

## What Unreal Engine is
<!-- bite: 1b6c3630-8e32-48b3-9090-6f4d1744caf2 -->

Unreal is made by Epic Games and known for the best-looking 3D. It is also the largest of the three engines: a big download, an Epic account, and a C++ toolchain if you want to write code. What do we actually need, and how do we set up a project before building anything? You build **levels** from **Actors** and program them in **C++** or in **Blueprints**, code drawn as boxes joined by wires. It's free to use; Epic takes a royalty on a game's sales above a high threshold (check its current terms).

Unreal is 3D-first. For Rooftop Runner we turn on **Paper2D**, its built-in plugin for 2D sprites and tile maps.

## Seeing the set-up
<!-- bite: 63c2ecff-3312-48f5-a77a-03888d72ab1b -->

![Setting up Unreal: an Epic account, the engine, a C++ toolchain, a blank project with Paper2D, and Play once](../../images/gd-setup-unreal.svg)

## Terms used in this lesson
<!-- bite: da64cccf-d11b-4ff3-9c74-5255a8b90d7f -->

1. **Epic Games Launcher**: The Epic Games Launcher is the program that installs Unreal Engine versions on Windows and macOS.
2. **Toolchain**: A toolchain is the compiler and tools that turn C++ into a program. Unreal needs one for C++ projects.
3. **Plugin**: A plugin is an optional part of the engine you switch on per project, such as Paper2D.
4. **Play In Editor (PIE)**: Play In Editor runs the game inside the editor window, so you can test without building it.

## Step 1 on Windows
<!-- bite: a82369d6-03e4-4859-95a8-c2063080e768 -->

1. Make an **Epic Games account** at epicgames.com.
2. Install the **Epic Games Launcher**, open it, go to **Unreal Engine → Library**, click **+** and install the newest **5.x** version.
3. For C++, install **Visual Studio 2022** (Community is free). In its installer tick the **Game development with C++** workload, which includes what Unreal needs.

**Done when** the Launcher's Library shows the engine as installed and its **Launch** button opens the Unreal Project Browser.

## Step 1 on macOS
<!-- bite: a4d28e79-d243-45ff-bb6c-f0357414d483 -->

1. Make an Epic Games account and install the **Epic Games Launcher**.
2. In **Unreal Engine → Library**, install the newest **5.x**.
3. For C++, install **Xcode** from the App Store and open it once to finish its setup.

**Done when** **Launch** opens the Unreal Project Browser.

## Step 1 on Linux
<!-- bite: cb0b882a-b662-4681-bbd6-a3ca16ddcf0d -->

There's no Launcher on Linux. Sign in at unrealengine.com/linux and download the latest **Linux Unreal Engine** build (a large zip). Unzip it to a folder with plenty of space, then run:

```bash
./Engine/Binaries/Linux/UnrealEditor
```

The zip comes with its own clang toolchain, so C++ projects build without installing a compiler. You need up-to-date Vulkan graphics drivers.

**Done when** the Unreal Project Browser opens.

## Step 2: make the project
<!-- bite: a60b502a-d649-4ecb-8c37-1dd4f87f3b7f -->

In the Project Browser choose **Games → Blank**. On the right: **Blueprint** (we add C++ in a later lesson), target **Desktop**, quality **Scalable**, and **no Starter Content**. Name it `RooftopRunner` (no spaces or dashes: C++ will use the name) and create it.

**Done when** the editor opens on an empty level.

## Step 3: switch on Paper2D
<!-- bite: 242b8773-6f7b-4e8a-a0c3-171ca826d4b4 -->

**Edit → Plugins**, search for **Paper2D**, make sure it's ticked, and restart the editor if it asks. Paper2D gives us sprites, flipbook animation and tile maps.

**Done when** right-clicking in the Content Browser shows a **Paper2D** menu.

## Step 4: the editor, a quick tour
<!-- bite: 077acbe1-37b7-4def-a511-20f6edc1b992 -->

- **Viewport** (centre): the level. Hold the right mouse button and use WASD to fly round it.
- **Outliner** (top right): every Actor in the level.
- **Details** (bottom right): the selected Actor's components and settings.
- **Content Browser** (bottom, Ctrl+Space): your project's assets.
- **Play** (the green arrow on the toolbar): Play In Editor. Esc stops.

Unreal measures in **centimetres**, with **z up**. That's different from Godot and Unity, and it matters when we place things.

**Done when** you can find all five and fly round the viewport.

## Step 5: check it runs
<!-- bite: d2c4d89a-3edf-43f8-ac03-53df35a43d81 -->

Press **Play**, walk about with WASD and the mouse, then press **Esc**.

Then **Edit → Project Settings → Packaging** and note where **Build** settings live: we'll package Rooftop Runner for Windows or Linux there at the end. Unreal 5 no longer builds for the web, so our itch.io page will offer a download instead of playing in the browser.

**Done when** Play In Editor starts and stops without errors in the **Output Log** (Window → Output Log).

## Your project so far
<!-- bite: 318504c6-6619-4bf1-8769-522bacdca4a0 -->

```text
RooftopRunner/
├── RooftopRunner.uproject   the project file: double-click to open
├── Config/                  settings, including the Paper2D plugin
├── Content/                 your levels, sprites and Blueprints
└── (Saved/, Intermediate/, DerivedDataCache/: made by Unreal, never put in git)
```

## Common pitfalls
<!-- bite: 17f6b847-35e9-4193-9777-d13d544d8344 -->

1. **Too little disk space.** Unreal installs, compiles shaders and caches heavily. Install it on your biggest drive.
2. **A C++ project with no toolchain.** It won't open. Start as a Blueprint project; add C++ once Visual Studio or Xcode is set up.
3. **Spaces in the project name.** C++ classes take the project's name, and spaces or dashes break them.

## Check your understanding
<!-- bite: a90a3535-cdb4-45fa-af23-3798b6bcf042 -->

1. <!-- q: mcq id="a28a9c0d" -->
   Rooftop Runner is a 2D game. Which plugin gives Unreal its 2D sprites and tile maps?

   - [x] Paper2D
   - [ ] Niagara
   - [ ] Chaos
   - [ ] Lumen

   <details><summary>Answer</summary>

   Paper2D is Unreal's built-in 2D plugin. Niagara is effects, Chaos is physics, and Lumen is lighting.

   </details>

2. <!-- q: mcq id="c9a03da2" -->
   Which way is up in Unreal, and in what unit?

   - [x] z is up, in centimetres
   - [ ] y is up, in metres
   - [ ] y is down, in pixels
   - [ ] z is up, in metres

   <details><summary>Answer</summary>

   Unreal uses centimetres with z up. Godot's 3D and Unity use y up.

   </details>

3. <!-- q: mcq id="9902eaf8" -->
   Why will Rooftop Runner's itch.io page be a download, not a game in the browser?

   - [x] Unreal 5 doesn't build games for the web
   - [ ] itch.io doesn't allow Unreal games
   - [ ] Paper2D only works on Windows
   - [ ] Web games can't use Blueprints

   <details><summary>Answer</summary>

   Unreal 5 dropped its web export, so the game is packaged for Windows or Linux and downloaded.

   </details>

## Before moving on
<!-- bite: 23777cf3-c576-4739-acb0-11ead8a2952a -->

You're done when your blank project with Paper2D plays in the editor.

**Next:** [[game-development/engines/unreal/02-your-first-level|Your First Level]]. The project is ready; next we place the sky and Ada and print our first message from a Blueprint.

## About this lesson
<!-- bite: 5545994f-f6aa-4cf6-bec7-9291e59c3559 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so screens and menu names may differ a little between versions.
- **Level:** beginner. Lesson 01 of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-09.
