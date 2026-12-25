---
id: aa469685-f6ff-43f8-b5ae-d55f61df101a
---

# Shipping Rooftop Runner

**Nobody can play your game until you build it.**

## Before you start
<!-- bite: 6e577fb8-5f13-4954-b58b-788692f16eb4 -->

You have [[game-development/engines/unity/11-menus-the-hud-and-saving|lesson 11]]'s complete game and the platform modules from [[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]] (Unity Hub's Installs list shows your editor with Web Build Support and your desktop module ticked). [[game-development/19-shipping-a-game|Core lesson 19]] explained release builds; the Canvas build shipped the same way in its [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|lesson 19]]. `Main` is already in Build Settings from [[game-development/engines/unity/11-menus-the-hud-and-saving|lesson 11]] — `LoadScene` needed it there.

After this lesson you will be able to:

- create Windows and Web **Build Profiles** and build both from the editor;
- set the player name, icon-to-come, and default window size;
- test a WebGL export locally over HTTP instead of `file://`, and put the game on itch.io with the embed sized to the game.

## What shipping means in Unity
<!-- bite: 2d137bec-2cfe-4b60-8f68-6adac21a22ad -->

![The shipping pipeline: export preset picks the platform, the build packs game and engine pieces, then the player runs it](../../images/gd-ship-pipeline.svg)

Unity separates the **editor** (what you build in) from the **player** (the runtime packed into a build). A **Build Profile** is a saved recipe — platform, scenes, output path, options — listed in the Build Profiles window (File → Build Profiles). Two profiles, Windows and Web, cover this game's whole audience: a double-click executable for desktop, and an HTML5/WebGL build for browsers. The renderer chosen in [[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]] (Universal 2D) is a URP renderer, which WebGL supports; what WebGL cannot do is ship a game that needs compute shaders or multithreaded physics assumptions — neither of which this game has, by design.

Everything under `Assets` travels into the build automatically: `level1.txt` as a TextAsset, the sprite sheet, the mixer, the prefabs. That is a real difference from the library builds, where data files had to be copied next to the code by hand.

The web build is the one that goes on itch.io. The profiles are saved with the project, so shipping again next month is one click per profile.

## Terms used in this lesson
<!-- bite: 1112c7d3-fcdb-4533-82c5-1dd4e41bfd2c -->

1. **Build Profile**: A Build Profile is a saved platform recipe in the Build Profiles window: platform, architecture, this profile's scene list, output path and options. Profiles live with the project, so builds are reproducible — click **Build** per profile.
2. **Player Settings**: Player Settings (Project Settings → Player) hold the shipped game's identity and defaults: product name, default window size, icon. They apply to every profile unless a profile overrides them.
3. **WebGL build**: A WebGL build is Unity compiled to WebAssembly plus JavaScript glue: `index.html` and its `.wasm`/`.data`/`.framework.js`/loader files, which browsers fetch over HTTP (hence the local server test — `file://` cannot fetch siblings).

## Step 1: player settings and the profiles
<!-- bite: be068677-6204-4aa6-a374-c3ab4db37300 -->

1. **Project Settings → Player**: set **Product Name** to `Rooftop Runner`. Under **Resolution and Presentation**, untick **Fullscreen** by default and set **Default Screen Width** 640, **Height** 352 — the game's own size, so the desktop window opens at one screenful.
2. **File → Build Profiles**. Click **New Profile**, name it `Windows`. Set **Platform** to **Windows**, **Architecture** to **x86_64**. Confirm `Main` is in the profile's **Scenes** list (add it if the profile starts empty). Leave **Development Build** unticked.
3. Click **New Profile** again, name it `Web`. Set **Platform** to **Web**. Confirm `Main` in its Scenes, Development Build unticked.

**Done when** both profiles are listed with no red warnings about missing modules or scenes.

## Step 2: build and test both
<!-- bite: d978853c-46ec-492d-a5d0-73db4d0244e5 -->

1. With `Windows` selected, set its **Build Path** to `build/windows` and click **Build**. Unity writes `rooftop-runner.exe` and its `_Data` folder there.
2. Double-click the exe: title screen, run, flag, game over — the whole loop outside the editor.
3. With `Web` selected, set **Build Path** to `build/web` and click **Build**. Unity writes `index.html` and its engine files there.
4. Serve it locally (browsers refuse to load a WebGL export from `file://` — the WebAssembly module is fetched, and fetches need HTTP):

```bash
python3 -m http.server 8000 --directory build/web
```

Open `http://localhost:8000`, play a minute, and stop the server with Ctrl+C.

**Done when** the exe runs standalone and the web build plays at the local address with a clean Console (F12).

## Step 3: zip the web build
<!-- bite: 73e18c60-9e85-4b01-aa91-92bee1f76da3 -->

Select the **contents** of `build/web` — `index.html` and its sibling `.wasm`, `.data`, `.framework.js` and loader files — and zip them so `index.html` sits at the **root of the zip**, not inside a folder. Name it `rooftop-runner-web.zip`. Optionally zip the `build/windows` folder's contents the same way as a downloadable Windows build.

Open the zip and check: the first thing inside is `index.html`. itch.io looks for the entry page at the zip root; a nested `web/index.html` is the classic reason a shipped game shows a blank page.

**Done when** the zip's root contains `index.html` beside its engine files.

## Step 4: the itch.io page
<!-- bite: ecbb34c8-c209-454b-939c-0d20b2848840 -->

1. On itch.io, **Create new project** (a free account). Title `Rooftop Runner`, classification **Games**.
2. Upload `rooftop-runner-web.zip`, tick **This file will be played in the browser**, and set the embed size to **1280 × 704** — the game's window size in player settings (640 × 352) at 2×. Tick the fullscreen button option.
3. Add the Windows zip as a second, downloadable file (unticked for browser play).
4. Add a cover image (a screenshot of Ada mid-jump works; itch shows a 630 × 500 crop) and a short description: what it is, controls, made in Unity.
5. Save as **Draft**, open the draft URL in a private window, and play it there — an incognito window proves the page works for strangers, not just for your cookies and cache.
6. Change visibility to **Public** and share the link.

**Done when** the public itch.io URL plays Rooftop Runner in a private window.

## Your project so far
<!-- bite: aacf98e9-5827-4a1c-8592-cc2d7600d617 -->

```text
rooftop-runner/
├── Assets/Scenes/Main.unity
├── build/
│   ├── windows/rooftop-runner.exe (+ _Data folder)
│   └── web/index.html + engine files
└── rooftop-runner-web.zip           contents of build/web, index at root
```

(Build Profiles themselves live in `Assets/Settings/Build Profiles/` inside the project — version them like code; the `build/` outputs are regenerated, never source.)

## Common pitfalls
<!-- bite: a1a9c183-f740-4d58-9971-60a89dd0301e -->

1. **Build fails inside the editor, or the game opens on a black screen.** Usually a platform module was never installed ([[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]]'s Hub ticks: Web Build Support, your desktop module) — the profile warns in red; fix it in **Unity Hub → Installs → ⋮ → Add modules**. A black screen with a *successful* build usually means `Main` is missing from the profile's Scenes list: the player boots with no scene to show.
2. **The web build is a blank page on itch.io but worked in the editor.** Almost always the zip root (Step 3) — itch cannot find `index.html`, or the build was exported with **Development Build** ticked and the loader differs. Re-zip the contents, re-export unticked, re-upload.
3. **itch.io says no HTML file was found.** `index.html` is inside a folder in the zip. Zip the contents of `build/web` themselves so the entry page is at the root.

## Check your understanding
<!-- bite: afd03aea-0e26-4b7d-800b-f022867af929 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d1beacdb" -->
   Why must the WebGL build be tested over `http://localhost:8000` instead of double-clicking `index.html`?

   - [x] The build fetches its `.wasm` and `.data` files, and browsers block those fetches from `file://` pages
   - [ ] The export is broken and only pretends to work over HTTP
   - [ ] `index.html` needs a server-side database
   - [ ] WebGL exports only run on port 8000, by specification

   <details><summary>Answer</summary>

   Local files cannot fetch sibling files under browser security rules. Serving the folder over HTTP is how the test is done — and how itch.io serves it too.

   </details>

2. <!-- q: mcq id="bf6bc346" -->
   The Windows build opens to a black screen, but Play in the editor is perfect. Most likely cause?

   - [x] `Main` is missing from the Windows profile's Scenes list, so the player boots with no start scene
   - [ ] The exe needs the editor installed to run
   - [ ] Product Name was set to "Rooftop Runner" instead of the file name
   - [ ] WebGL support disabled the desktop player

   <details><summary>Answer</summary>

   A successful build with no scenes in its list boots to nothing. The editor always has the open scene; the player has only what the profile listed. Add `Main`, rebuild, retest the exe.

   </details>

3. <!-- q: open id="fb5976e6" -->
   itch.io reports "no HTML file found" after the upload. What is the most likely mistake, and how do you check it in ten seconds?

   <details><summary>Answer</summary>

   Model answer: `index.html` is nested inside a folder in the zip (you zipped the folder instead of its contents). Open the zip: if the first entry is a folder like `web/` instead of `index.html` itself, re-zip the contents.

   </details>

## Before moving on
<!-- bite: 95099859-129a-4ba4-b015-2d5d6bafcca6 -->

You're done when a stranger could open your itch.io link and play the whole game — title, rooftops, goat, flag — in their browser.

**Next:** [[game-development/engines/unity/13-into-3d|Into 3D]]. Rooftop Runner is shipped. The same project now grows its second game: **Market Maze**, in 3D, starting from an empty scene and a spinning cube.

## About this lesson
<!-- bite: a0e6e508-b547-486f-b6b0-dc23ba7490d0 -->

- **Not run yet:** written from memory of Unity 6 and not run, so Build Profiles window layout and option names may differ a little between versions; the itch.io page steps were written against its current dashboard on 2026-12-12.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
