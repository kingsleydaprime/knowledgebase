---
id: 3c4e7430-832a-4cff-897e-20577a25f553
---

# Installing and Setting Up Godot

**You can have Godot running a few minutes after you download it.**

## Before you start
<!-- bite: 02c22aec-26f2-48ed-8d02-afbe765052b0 -->

You know basic programming: variables, functions, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]]. GDScript, Godot's language, reads a lot like [[languages/06-python/index|Python]]. You've read [[game-development/02-engines-and-the-game-loop|Engines and the Game Loop]].

After this lesson you will be able to:

- download and open Godot 4 on Windows, macOS or Linux;
- make a project, choose its renderer and set its window size;
- find your way round the editor, and install the export templates you'll need to ship.

## What Godot is
<!-- bite: 86e7695a-447b-4df9-9b5b-20d61c16250a -->

In the library subjects we install a language and a library, then write everything ourselves. An engine is one big program with an editor, and the game runs inside it. So how do we get Godot, and how do we set up a project before building anything? You build a game in its editor from **nodes**, small pieces that each do one job, and give them behaviour with **GDScript** scripts. The whole engine is one download of around 100 MB, with nothing else to install.

There are two builds: the **standard** one (GDScript) and the **.NET** one (adds C#). These lessons use the standard build.

Godot is free and open-source under the MIT licence: no fee and no share of your sales, ever.

## Seeing the set-up
<!-- bite: d05db5e1-cf8a-4827-a6aa-0717e89a8518 -->

![Setting up Godot: download it, make a project, set the window size, get export templates, and run once](../../images/gd-setup-godot.svg)

## Terms used in this lesson
<!-- bite: 084921de-b1f2-4bdb-8674-b97c82998c31 -->

1. **Project Manager**: The Project Manager is the window Godot opens first, listing your projects and making new ones.
2. **Renderer**: The renderer is the part of the engine that draws. Godot offers three: Forward+ (desktop, best looking), Mobile, and Compatibility (simplest, runs everywhere including the web).
3. **Export templates**: Export templates are the pieces of Godot that go inside your finished game. The editor needs them to build a game for Windows, the web and so on.
4. **Viewport**: The viewport is the area the game draws into. Its size is the game's own resolution, before scaling to the window.

## Step 1: download Godot
<!-- bite: d8a5d2a8-cd7c-4bf9-9d82-72df81794823 -->

Go to godotengine.org/download and get **Godot 4** (4.3 or later), standard build.

- **Windows:** unzip it anywhere and run `Godot_v4…_win64.exe`.
- **macOS:** open the `.dmg` and drag Godot to Applications.
- **Linux:** unzip and run the `Godot_v4…_linux.x86_64` file (make it executable with `chmod +x` if needed), or install it from Flathub: `flatpak install flathub org.godotengine.Godot`.

Steam and itch.io have it too, which keeps it updated for you.

**Done when** the Project Manager opens.

## Step 2: make the project
<!-- bite: 1e873ff5-a8d9-4376-a3d7-d66c2ca91a1f -->

In the Project Manager, click **Create** (or **New Project**). Name it `rooftop-runner`, choose an empty folder, choose the **Compatibility** renderer, and leave version control on **Git**. Godot writes a `.gitignore` for you.

Compatibility draws everything Rooftop Runner needs, works on old computers, and is the renderer for the web export we'll ship with. Market Maze, the 3D game, can switch to Forward+ later in Project Settings.

**Done when** the editor opens on the new, empty project.

## Step 3: the editor, a quick tour
<!-- bite: c485136b-4011-447e-8380-17c9e569b241 -->

- **Scene** (top left): the tree of nodes in the open scene.
- **FileSystem** (bottom left): every file in the project, under `res://`.
- **Viewport** (centre): the scene itself. The 2D, 3D and Script buttons at the top switch views.
- **Inspector** (right): the selected node's settings.
- **Output** (bottom): `print` messages and errors when the game runs.
- **Play** buttons (top right): F5 runs the main scene, F6 the open one.

**Done when** you can find all six. Click a panel's name to bring it forward if it's hidden.

## Step 4: project settings
<!-- bite: a9cdb0d5-e86d-4d0a-b7b0-f1b61e097666 -->

**Project → Project Settings → Display → Window**:

- Viewport Width **640**, Height **352**: 20 tiles of 32 pixels across, 11 down, the same game size as every Rooftop Runner.
- Window Width Override **1280**, Height Override **704**, so it opens twice as big on a laptop.
- Stretch Mode **canvas_items**, so the game scales up instead of showing more of the level.

Then **Rendering → Textures → Default Texture Filter → Nearest**, which keeps pixel art sharp when it's scaled up.

**Done when** those settings are saved (Project Settings saves as you change them).

## Step 5: export templates and a code editor
<!-- bite: ce2df92c-5c12-4402-8087-e7d08a446ab7 -->

**Editor → Manage Export Templates → Download and Install**. It's a large download for every platform at once; you need it before Rooftop Runner can be shipped, so start it now.

The built-in script editor is enough for these lessons. If you prefer VS Code, install the **godot-tools** extension and set **Editor → Editor Settings → Text Editor → External** to use it.

**Done when** Manage Export Templates shows your Godot version as installed.

## Step 6: check it runs
<!-- bite: e04107e9-3273-4bd0-b489-3677947d134e -->

In the Scene panel choose **2D Scene**, save it as `main.tscn`, and press **F5**. Godot asks for the main scene the first time; pick `main.tscn`.

**Done when** a grey 1280 × 704 window opens and closes cleanly. It's empty, but the engine runs your project.

## Your project so far
<!-- bite: 7e4c177d-e33f-4e7e-b50b-bf3d557950f9 -->

```text
rooftop-runner/
├── project.godot   640 × 352, canvas_items, Compatibility, nearest filtering
├── main.tscn       an empty 2D scene, the main scene
└── .gitignore      written by Godot
```

## Common pitfalls
<!-- bite: ff360f59-f262-4d70-971b-c10393880ac4 -->

1. **The .NET build by mistake.** It needs the .NET SDK, and some versions can't export to the web. Use the standard build for these lessons.
2. **Stretch Mode left on disabled.** The game stays 640 × 352 in a corner of a bigger window instead of scaling up.
3. **Blurry pixel art.** The texture filter is still Linear. Set it to Nearest.

## Check your understanding
<!-- bite: 7859a130-ad8c-4127-bba1-c2f09579501c -->

1. <!-- q: mcq id="3fbc4e4d" -->
   Why does Rooftop Runner use the Compatibility renderer?

   - [x] It runs on the most computers and is the one the web export uses
   - [ ] It's the only renderer that draws 2D
   - [ ] It's the best-looking renderer
   - [ ] It's needed to use GDScript

   <details><summary>Answer</summary>

   Compatibility is the simplest renderer: it works on old hardware and in the browser, which is where the game will ship.

   </details>

2. <!-- q: mcq id="0b765bae" -->
   What are export templates for?

   - [x] They're the parts of Godot packed into your finished game for each platform
   - [ ] Ready-made levels to start from
   - [ ] Plugins for the script editor
   - [ ] Backups of your project

   <details><summary>Answer</summary>

   The editor can't build a game for Windows or the web without them.

   </details>

3. <!-- q: mcq id="371e392b" -->
   The viewport is 640 × 352 and the window opens at 1280 × 704. With Stretch Mode on canvas_items, what does the player see?

   - [x] The same 640 × 352 view, drawn twice as big
   - [ ] Four times as much of the level
   - [ ] A 640 × 352 picture in the window's corner
   - [ ] A stretched, squashed picture

   <details><summary>Answer</summary>

   canvas_items scales the whole game up to fit the window, keeping the view the same.

   </details>

## Before moving on
<!-- bite: 1e5baf82-ffb4-418c-88b4-4a100b326792 -->

You're done when F5 opens your empty project in a window and the export templates are installed.

**Next:** [[game-development/engines/godot/02-your-first-scene|Your First Scene]]. The project is ready; next we build the sky and Ada from nodes and attach our first script.

## About this lesson
<!-- bite: 6a7d5dcd-01af-4332-9396-4df49a9f0079 -->

- **Not run yet:** written from memory of Godot 4 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Lesson 01 of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-09.
