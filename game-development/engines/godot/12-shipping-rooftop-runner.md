---
id: 22074a29-e5de-4f67-afaf-533f4b135f49
---

# Shipping Rooftop Runner

**One project can become a desktop game and a browser game.**

## Before you start
<!-- bite: 6e049cb9-b201-48ac-aca0-aebe8b6fd8fb -->

You have [[game-development/engines/godot/11-menus-the-hud-and-saving|lesson 11]]'s complete game and the export templates from [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]] (Editor → Manage Export Templates shows your Godot version installed). [[game-development/19-shipping-a-game|Core lesson 19]] explained release builds; the Canvas build shipped the same way in its [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|lesson 19]].

After this lesson you will be able to:

- create Windows and Web export presets and build both from the editor;
- test a web export locally over HTTP instead of `file://`;
- put the game on itch.io with the embed sized to the game.

## What shipping means in Godot
<!-- bite: 9cc22ed4-67a5-4e35-a269-434028724fdd -->

![The shipping pipeline: export preset picks the platform, the build packs game and engine pieces, then the player runs it](../../images/gd-ship-pipeline.svg)

Godot separates the **editor** (what you build in) from the **export templates** (the runtime pieces packed into a build). An **export preset** is a saved recipe — platform, product name, output path, options — listed in Project → Export. Two presets, Windows and Web, cover this game's whole audience: a double-click executable for desktop, and an HTML5 build for browsers. The renderer chosen back in [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]] (Compatibility) is what makes the web build possible at all.

The Windows build packs the whole game into one file, and the web build goes on itch.io. The presets are saved with the project, so shipping again next month is two clicks.

## Terms used in this lesson
<!-- bite: cd28c06c-c5a9-40ae-95f3-a1731029ad60 -->

1. **Export preset**: An export preset is a saved platform recipe in Project → Export: where to build, what to name the product, which options. Presets live in `export_presets.cfg` inside the project, so builds are reproducible.
2. **Export templates**: Export templates are the per-platform runtime pieces downloaded in [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]]. Without them the editor can run the game but cannot build it for Windows or the web.
3. **Embed PCK**: Embed PCK packs the game's data file (`.pck`) inside the Windows executable, so the build is one `.exe` file instead of an exe-plus-data pair.

## Step 1: create the presets
<!-- bite: 1c12863b-6d41-4f8a-b92a-4c93ded417fe -->

1. **Project → Export**, click **Add**, choose **Windows Desktop**, and name the preset `Windows`.
2. Under **Application**, set **Product Name** to `Rooftop Runner`. Leave the icon as the default for now (a custom icon comes from a 256 × 256 PNG set in Project Settings — optional polish, not a blocker). Leave **Embed PCK** ticked.
3. Click **Add** again, choose **Web**, name it `Web`. Under **Variant**, **untick Thread Support**. (Godot's threaded web build needs `SharedArrayBuffer`, which browsers only allow on cross-origin-isolated pages with special headers itch.io does not send. Single-threaded is slightly slower to start and simply works in an iframe.)

**Done when** both presets are listed with no red warnings about missing templates.

## Step 2: export and test both builds
<!-- bite: 0951b10a-65f1-49d8-a285-7738fb6bf92e -->

1. With `Windows` selected, **Export Project**, and save to `build/windows/rooftop-runner.exe`.
2. Double-click the exe: title screen, run, flag, game over — the whole loop outside the editor.
3. With `Web` selected, **Export Project** to `build/web/index.html`.
4. Serve it locally (browsers refuse to load a web export from `file://` — the WebAssembly module is fetched, and fetches need HTTP):

```bash
python3 -m http.server 8000 --directory build/web
```

Open `http://localhost:8000`, play a minute, and stop the server with Ctrl+C.

**Done when** the exe runs standalone and the web build plays at the local address with a clean console (F12).

## Step 3: zip the web build
<!-- bite: fe110306-19f4-4ff6-ba25-8fbb343bcfd2 -->

Select the **contents** of `build/web` — `index.html` and its sibling `.js`, `.wasm`, `.pck` and audio worklet files — and zip them so `index.html` sits at the **root of the zip**, not inside a folder. Name it `rooftop-runner-web.zip`. Optionally zip `rooftop-runner.exe` the same way as a downloadable Windows build.

Open the zip and check: the first thing inside is `index.html`. itch.io looks for the entry page at the zip root; a nested `web/index.html` is the classic reason a shipped game shows a blank page.

**Done when** the zip's root contains `index.html` beside its engine files.

## Step 4: the itch.io page
<!-- bite: 40b520da-9dd9-4eb4-a364-415ec813d76b -->

1. On itch.io, **Create new project** (a free account). Title `Rooftop Runner`, classification **Games**.
2. Upload `rooftop-runner-web.zip`, tick **This file will be played in the browser**, and set the embed size to **1280 × 704** — the game's window size from [[game-development/engines/godot/01-installing-and-setting-up-godot|lesson 01]] (640 × 352 viewport at 2×). Tick the fullscreen button option.
3. Add the Windows zip as a second, downloadable file (unticked for browser play).
4. Add a cover image (a screenshot of Ada mid-jump works; itch shows a 630 × 500 crop) and a short description: what it is, controls, made in Godot.
5. Save as **Draft**, open the draft URL in a private window, and play it there — an incognito window proves the page works for strangers, not just for your cookies and cache.
6. Change visibility to **Public** and share the link.

**Done when** the public itch.io URL plays Rooftop Runner in a private window.

## Your project so far
<!-- bite: e5be7c45-3c8c-4f33-a056-08f4ace7e8d2 -->

```text
rooftop-runner/
├── project.godot
├── export_presets.cfg     Windows and Web recipes live here
├── build/
│   ├── windows/rooftop-runner.exe   (PCK embedded, one file)
│   └── web/index.html + engine files
└── rooftop-runner-web.zip           contents of build/web, index at root
```

## Common pitfalls
<!-- bite: 3da6a781-613f-499c-8258-2bf9c811b7ff -->

1. **Export fails saying templates are missing.** [[game-development/engines/godot/01-installing-and-setting-up-godot|Lesson 01]]'s template download was skipped or is for a different Godot version. Editor → Manage Export Templates → Download and Install, then export again.
2. **The web build is a blank page on itch.io but worked in the editor.** Thread Support was left on: the build needs cross-origin isolation headers itch.io does not send. Unticked in Step 1, re-export, re-zip, re-upload.
3. **itch.io says no HTML file was found.** `index.html` is inside a folder in the zip. Zip the contents of `build/web` themselves so the entry page is at the root.

## Check your understanding
<!-- bite: 929f824f-341b-43a4-8a25-19d37cff178d -->

Try each one before you open the answer.

1. <!-- q: mcq id="1e566d86" -->
   Why is **Thread Support** unticked for the web export that ships to itch.io?

   - [x] The threaded build needs `SharedArrayBuffer` and cross-origin isolation headers that itch.io iframes do not send, so it would load blank
   - [ ] Threads are always slower in browsers
   - [ ] itch.io forbids threaded games by policy
   - [ ] Godot web exports cannot use threads at all

   <details><summary>Answer</summary>

   The single-threaded build trades a little startup speed for simply working in an iframe. Same lesson as every web export: test in the exact embed you ship.

   </details>

2. <!-- q: mcq id="7296d3a6" -->
   Double-clicking `build/web/index.html` shows a blank page, but `http://localhost:8000` plays fine. Why is `file://` not enough?

   - [x] The web export fetches its `.wasm` and `.pck` files, and browsers block those fetches from `file://` pages
   - [ ] The export is broken and only pretends to work over HTTP
   - [ ] `index.html` needs a server-side database
   - [ ] Godot web exports only run on port 8000

   <details><summary>Answer</summary>

   Local files cannot fetch sibling files under browser security rules. Serving the folder over HTTP is how the test is done — and how itch.io serves it too.

   </details>

3. <!-- q: open id="e868b510" -->
   itch.io reports "no HTML file found" after the upload. What is the most likely mistake, and how do you check it in ten seconds?

   <details><summary>Answer</summary>

   Model answer: `index.html` is nested inside a folder in the zip (you zipped the folder instead of its contents). Open the zip: if the first entry is a folder like `web/` instead of `index.html` itself, re-zip the contents.

   </details>

## Before moving on
<!-- bite: 9d054ef0-666b-45b1-884e-92374eb47749 -->

You're done when a stranger could open your itch.io link and play the whole game — title, rooftops, goat, flag — in their browser.

**Next:** [[game-development/engines/godot/13-into-3d|Into 3D]]. Rooftop Runner is shipped. The same project now grows its second game: **Market Maze**, in 3D, starting from an empty `Node3D` scene and a spinning box.

## About this lesson
<!-- bite: e512bd63-bfdf-4cca-96cd-f38832a4a320 -->

- **Not run yet:** written from memory of Godot 4 and not run, so export option names may differ a little between versions; the itch.io page steps were written against its current dashboard on 2026-12-12.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
