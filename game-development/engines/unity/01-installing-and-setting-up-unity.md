---
id: c7237cb4-a8ac-4965-8046-0bf6a3830faa
---

# Installing and Setting Up Unity

**Unity Hub keeps every version of Unity you install in one place.**

## Before you start
<!-- bite: 69eaf949-e36f-4277-ace3-e7d670945af1 -->

You know basic programming: variables, functions, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]]. Unity's language is [[languages/07-csharp/index|C#]]. You've read [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]]. You'll need a good few gigabytes of free disk space.

After this lesson you will be able to:

- install Unity Hub, a Unity 6 editor and the build modules for desktop and the web;
- connect a code editor so C# scripts open with autocomplete;
- make a 2D project, find your way round the editor, and run it.

## What Unity is
<!-- bite: 32970195-e02b-4a60-b79f-b75c197d88d1 -->

Unity is a big engine with an account, a launcher, several editor versions and a separate code editor. Which of those do we need, and how do we set them up before building anything? Unity is behind most indie and mobile games and a lot of VR, and it's the engine with the most jobs. You build a scene from **GameObjects** and give them behaviour with **components**, many of them C# scripts you write.

Unity comes in pieces. **Unity Hub** is a small launcher that installs editor versions and opens projects. The **editor** is the engine itself, one version per project. **Modules** add the ability to build for a platform, such as the web. The personal licence is free below a revenue limit; check Unity's current terms when you sign up.

## Seeing the set-up
<!-- bite: 1bccafed-08ca-4347-b27e-9370082019d4 -->

![Setting up Unity: the Hub and an account, the editor with build modules, a code editor, a 2D project, and Play once](../../images/gd-setup-unity.svg)

## Terms used in this lesson
<!-- bite: a412096b-c7d6-40fe-8273-5f9b49649299 -->

1. **Unity Hub**: Unity Hub is the launcher that installs Unity editors and lists your projects.
2. **LTS**: LTS means Long-Term Support: an editor version that gets bug fixes for about two years. Learn on an LTS.
3. **Module**: A module is an optional part of an editor install, such as Web Build Support or Linux Build Support.
4. **Template**: A template is a starting project. **Universal 2D** sets up a 2D project with the Universal Render Pipeline.

## Step 1: Unity Hub and an account
<!-- bite: b6b67951-8a98-4e3c-a90c-6ddaca549cbb -->

Download **Unity Hub** from unity.com/download.

- **Windows and macOS:** run the installer.
- **Linux:** Unity officially supports Ubuntu; follow the Linux page at unity.com, which adds Unity's package repository and installs `unityhub` with `apt`. On other distributions, Unity Hub's Flathub package (`com.unity.UnityHub`) usually works, though Unity doesn't support it.

Open the Hub, sign in or make a Unity account, and accept a **Personal** licence when it asks.

**Done when** the Hub is open and signed in.

## Step 2: the editor and its modules
<!-- bite: 4f9b886f-fd80-4370-abc9-5e8cd5359a3c -->

In the Hub, **Installs → Install Editor**, and pick the newest **Unity 6 LTS** (6000.0 or later). On the modules screen, tick:

- **Web Build Support**, for itch.io;
- the build support for your own system (Windows, Mac or Linux);
- **Microsoft Visual Studio Community** on Windows, if you don't have a code editor yet.

This is a large download. Let it finish before going on.

**Done when** the editor version shows under Installs with those modules.

## Step 3: a code editor
<!-- bite: 7f3535e0-fb6d-4806-bb57-0c43de9ef39b -->

Unity opens C# scripts in an external editor. Pick one:

- **Visual Studio** (Windows): installed with the module above.
- **VS Code** (any system): install it, plus the **Unity** extension from Microsoft, which brings C# support with it.
- **JetBrains Rider** (any system): free for non-commercial use.

You'll connect it to the project in Step 5.

**Done when** your chosen editor is installed.

## Step 4: make the project
<!-- bite: 2fcac0e0-6856-461d-9d3f-91346e3d0ae9 -->

In the Hub, **Projects → New project**. Choose the Unity 6 editor, the **Universal 2D** template, name it `rooftop-runner`, pick a folder, and create it. The first open takes a few minutes while Unity imports everything.

**Done when** the editor opens with an empty scene.

## Step 5: the editor, a quick tour
<!-- bite: b27faff2-43bd-46fa-b3a4-75ad3f8fb0bc -->

- **Hierarchy** (left): the GameObjects in the open scene.
- **Scene** view (centre): where you place and move things.
- **Game** view (tab beside Scene): what the camera sees when the game runs.
- **Inspector** (right): the selected GameObject's components and settings.
- **Project** and **Console** (bottom): your files, and messages and errors.
- **Play** (top centre): runs the game inside the editor.

Then **Edit → Preferences → External Tools** (Unity → Settings on a Mac), and set **External Script Editor** to your code editor.

**Done when** you can find all six, and the external editor is set.

## Step 6: check it runs
<!-- bite: 3f386d7c-9977-486b-82a4-7197067391d1 -->

In the Game view's aspect drop-down, click **+** and add a Fixed Resolution of **640 × 352** named "Rooftop Runner", so the Game view shows the same 20 × 11 tiles as every other Rooftop Runner. Press **Play**, then Play again to stop.

**Done when** the Game view turns the camera's background colour while playing, and the Console shows no errors.

## Your project so far
<!-- bite: 88b7e763-68cc-47e4-933d-d6f09ef281be -->

```text
rooftop-runner/
├── Assets/            your scenes, scripts and art go here
├── Packages/          Unity's packages for this project
├── ProjectSettings/   settings, including the build modules used
└── (Library/, Temp/: made by Unity, never put in git)
```

## Common pitfalls
<!-- bite: 27574c24-678c-405a-aee4-2968b2296e8f -->

1. **A non-LTS editor.** Tutorials and packages lag behind the newest tech releases. Stay on the LTS.
2. **Missing Web Build Support.** You find out when shipping. Add modules later from **Installs → ⚙ → Add modules**.
3. **`Library/` in git.** It's huge and Unity rebuilds it. Use Unity's standard `.gitignore` (GitHub's "Unity" template).

## Check your understanding
<!-- bite: beb80289-f46e-4925-9c98-983b9b112f35 -->

1. <!-- q: mcq id="ec65f64c" -->
   What does Unity Hub do?

   - [x] Installs editor versions and modules, and opens projects
   - [ ] Runs the game in the browser
   - [ ] Compiles C# scripts
   - [ ] Stores your projects online

   <details><summary>Answer</summary>

   The Hub is the launcher. The engine itself is the editor version it installs.

   </details>

2. <!-- q: mcq id="c642d2b7" -->
   You want to put the game on itch.io in the browser. Which module must the editor have?

   - [x] Web Build Support
   - [ ] Android Build Support
   - [ ] Documentation
   - [ ] Language packs

   <details><summary>Answer</summary>

   Web Build Support builds the game for the browser, which is what itch.io plays.

   </details>

3. <!-- q: mcq id="5431ca5a" -->
   Which folder should never go into git?

   - [x] Library
   - [ ] Assets
   - [ ] ProjectSettings
   - [ ] Packages

   <details><summary>Answer</summary>

   Library is Unity's own cache, rebuilt from Assets. It's large and different on every machine.

   </details>

## Before moving on
<!-- bite: 3c7e7602-8390-4cc5-a120-8ba44c61f877 -->

You're done when your 2D project plays in the editor and scripts will open in your code editor.

**Next:** [[game-development/engines/unity/02-your-first-scene|Your First Scene]]. The project is ready; next we colour the sky, place Ada, and write our first C# script.

## About this lesson
<!-- bite: c89507ad-766d-4018-95e3-9b33094dc8b7 -->

- **Not run yet:** written from memory of Unity 6 and not run, so screens and menu names may differ a little between versions.
- **Level:** beginner. Lesson 01 of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-09.
