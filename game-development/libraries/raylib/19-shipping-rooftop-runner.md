---
id: fa2e9db0-c863-437b-99b2-67098ec6dbcd
---

# Shipping Rooftop Runner

**Shipping a raylib game means making the same folder run in places `make && ./rooftop-runner` cannot go: a browser tab (C compiled to WebAssembly with Emscripten) and a desktop folder someone else can download.**

## Before you start
<!-- bite: 20ec105f-3383-486f-8508-17b7d319d1ff -->

You have [[game-development/libraries/raylib/18-performance|Performance]]: the complete game, measured. Read [[game-development/19-shipping-a-game|Shipping a Game]], which lists the steps, the classic build bugs and the pre-release check.

After this lesson you will be able to:

- add `release` and `web` targets to the Makefile;
- build a web version with Emscripten, test the build locally, and archive it for itch.io;
- build a desktop folder with an optimised, stripped binary and zip it for download.

## What shipping a game means
<!-- bite: aa8411e7-5289-4b3a-a5eb-ae906a7c283e -->

How does someone else play your game? The game code does not change — raylib's web build can even keep the `while (!WindowShouldClose())` loop, with Emscripten's ASYNCIFY flag — and then both builds are test-what-you-ship exercises: play the build, not the source.

## Terms used in this lesson
<!-- bite: 4af9e9c3-cb19-44c4-a397-24b6d246be04 -->

1. **Emscripten**: Emscripten is the toolchain that compiles C to WebAssembly for the browser; its compiler is `emcc`, a drop-in replacement for `gcc` with extra flags. The SDK is installed once and activated per shell.
2. **ASYNCIFY**: ASYNCIFY is an Emscripten flag that lets ordinary synchronous C — a blocking `while` loop that never returns — run inside the browser's event loop, at a small speed cost. It is what lets this game's loop ship unchanged.
3. **Bundled resource**: A bundled resource is a data file (`levels/level1.txt`, `ada-sheet.png`) that must travel inside the build. On the desktop they sit beside the exe; on the web, `--preload-file` packs them into the `.data` file the browser loads into its virtual filesystem, at the same relative paths the game already opens.
4. **Release build**: A release build is the optimised binary players get: `-O2` for speed, `-s` to strip the symbol table, built into its own `dist/` folder with its assets.

## Where we stopped
<!-- bite: 7ee87499-02e3-49e9-8f87-4fe5939aaa15 -->

The complete game: title, play, goats, sound, saves, frame-time overlay — runnable only as `make && ./rooftop-runner` in this folder, with raylib installed by the system package manager.

## Step 1: the Makefile gains SOURCES, release and web
<!-- bite: 9602d34e-811b-471f-bf47-d74ede8c36ed -->

The recipe has named every source file by hand since [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]]; at fifteen files that is one long line to keep in sync, and this lesson adds two more builds that need the same list. Introduce `SOURCES` and `HEADERS` variables and rewrite the recipe in terms of them — nothing about the build changes:

```text
SOURCES = main.c loop.c input.c player.c level.c collide.c camera.c anim.c enemy.c combat.c mixer.c tones.c modes.c save.c perf.c
HEADERS = loop.h input.h player.h level.h collide.h camera.h anim.h enemy.h combat.h mixer.h tones.h modes.h save.h perf.h

rooftop-runner: $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o rooftop-runner $(LIBS)
```

(remember: recipe lines start with a **tab**, as always). Then append the two shipping targets:

```text
# The desktop build people download: optimised, stripped, assets beside the exe.
release:
	mkdir -p dist/levels
	$(CC) -O2 -Wall -Wextra -std=c99 $(shell pkg-config --cflags raylib) $(SOURCES) -o dist/rooftop-runner $(shell pkg-config --libs raylib) -lm -s
	cp levels/level1.txt dist/levels/level1.txt
	cp ada-sheet.png dist/ada-sheet.png

# The web build: needs Emscripten and a raylib built for PLATFORM_WEB
# (lesson 19). RAYLIB_SRC points at that raylib clone's src/ folder.
RAYLIB_SRC ?= ../raylib/src
web:
	mkdir -p web-build
	emcc -o web-build/index.html $(SOURCES) -Os -Wall -I$(RAYLIB_SRC) $(RAYLIB_SRC)/libraylib.web.a -DPLATFORM_WEB -sUSE_GLFW=3 -sASYNCIFY -sTOTAL_MEMORY=67108864 -sFORCE_FILESYSTEM=1 --preload-file levels --preload-file ada-sheet.png

.PHONY: release web
```

`main.c` needs no change for either build: the window, audio device, save file and asset paths are already relative to the working folder, which is what both builds provide (a real folder on desktop, the preloaded virtual filesystem on web). One honest limitation follows from that: in the browser the virtual filesystem is wiped between visits, so `save.txt` does not keep your best time there — the desktop build below keeps it. The `if (!file) return` guards in [[game-development/libraries/raylib/17-saving-progress|lesson 17]]'s helpers are what turn that limitation into "best time forgotten" instead of a crash.

**Done when** `make release` produces `dist/rooftop-runner` (plus `dist/levels/level1.txt` and `dist/ada-sheet.png`), and running it *from inside `dist/`* plays the whole game.

## Step 2: the web toolchain
<!-- bite: c7b9b843-d8d4-4dec-abb5-5ab6d2ab0196 -->

The web build needs raylib compiled for the browser, which the system package from [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]] does not provide. Three one-time steps:

**1. Install Emscripten.** From the [emsdk releases](https://github.com/emscripten-core/emsdk), clone the SDK somewhere stable (next to this project is fine; it is large):

```bash
git clone https://github.com/emscripten-core/emsdk.git ../emsdk
cd ../emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh
cd -          # back to the project folder; emcc is now on the PATH in this shell
```

(`source ./emsdk_env.sh` adjusts *this* shell only — run it again in any new terminal before `make web`. On Windows, the emsdk folder has an `emcmdprompt.bat` that does the same job in its own prompt window.)

**2. Clone raylib's source** beside the project, if you don't have it already — the web target's `RAYLIB_SRC` defaults to `../raylib/src`:

```bash
git clone https://github.com/raysan5/raylib.git ../raylib
```

**3. Build raylib for the web.** In the clone's `src/` folder, one make builds `libraylib.web.a`:

```bash
cd ../raylib/src
make PLATFORM=PLATFORM_WEB -B
cd -          # back to the project folder
```

That produces the static library the `web` target links. (Older raylib versions name it `libraylib.a`, and the Makefile's paths for Windows differ — raylib's own `src/Makefile` comments cover both; point `RAYLIB_SRC` at the folder holding whichever archive yours produced.)

**Done when** `emcc --version` prints a version in the project folder's shell, and `../raylib/src/libraylib.web.a` exists.

## Step 3: build for the web, and test the build
<!-- bite: 963ee4ce-6716-4b83-a0db-de85c46dffe6 -->

```bash
make web
```

The result is `web-build/`: `index.html`, `index.js`, `index.wasm`, and `index.data` (the preloaded `levels/` folder and `ada-sheet.png`). Test the *build*, served the way a host would serve it — from the project folder, in a second terminal (browsers refuse to load WebAssembly from a `file://` page):

```bash
python3 -m http.server 8000 --directory web-build
```

Open `http://localhost:8000/` and play the **pre-release check** on this build, not on `make && ./rooftop-runner`: title, a stomp, a hurt, a fall, pause, game over, the flag, the tune after the first frame, and F3's worst frame. Sound in particular deserves the check: browsers only start audio after the first user gesture, and raylib's `InitAudioDevice` handles the resume — but *hearing* the tune loop is the proof, not the code.

![Shipping: the project folder goes through Emscripten into a web build for itch.io, and through the release target into a desktop folder](../../images/gd-ship-pipeline.svg)

**Done when** every item in the check passes in the browser build.

## Step 4: archive and upload to itch.io
<!-- bite: df14223d-795b-435b-92bf-076d62a98ea7 -->

Zip the *contents* of `web-build/` — with `index.html` at the zip's top level, which is the part everyone gets wrong by hand:

```bash
cd web-build && zip -r ../web.zip . && cd ..
```

On itch.io: **Upload new project**, Kind of project **HTML**, upload `web.zip` and tick **This file will be played in the browser**. Under embed options set the size to **960 × 528** (the 640 × 352 canvas shown 1.5× larger). Write the controls in the description: arrows or A/D to run, Space, W or up to jump, Enter to start and resume, Esc to pause, F3 for frame times. Add a screenshot. Save as a **draft** first, open the draft link and play it once more.

**Done when** the game plays on its itch.io page from the title to the flag, and someone who has never seen it can start without asking you anything.

## Step 5: build for the desktop
<!-- bite: e7ce6526-af0e-4b26-85fd-d0d24468d31b -->

```bash
make release
zip -r rooftop-runner-linux.zip dist
```

The result is a `dist/` folder: the optimised, stripped binary plus `levels/` and `ada-sheet.png` beside it — everything the game opens, at the relative paths it opens them at. Run it from inside `dist/` (or zip the folder and unzip elsewhere and run from there): `save.txt` is written next to the binary, so the best time survives restarts in the desktop build even though the web build forgets it.

One build serves one operating system: this binary runs on this OS and architecture only. For a Windows download, run `make release` in the w64devkit terminal from [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]] (the `-o dist/rooftop-runner` becomes a `.exe` there, and everything else in the target works as-is); for macOS and for Windows-from-Linux there are cross-compilers, but the honest route is building on each OS and uploading one zip per platform to the same itch.io page, as downloadable builds beside the browser one.

**Done when** the unzipped desktop build plays from title to flag in a fresh folder with no raylib installed on the machine — and your best time survives a restart in it.

## Your project so far
<!-- bite: 4e893d0f-1cdf-422f-9e60-48b25346f99d -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── ada-sheet.svg, ada-sheet.png
├── save.txt          ← your best time, puff-puff total and volumes
├── Makefile          ← make, make release, make web
├── main.c, *.h, *.c  ← the whole game, unchanged since lesson 18
├── web-build/        ← the web build (index.html, index.js, index.wasm, index.data)
├── web.zip           ← the itch.io upload
├── dist/             ← the desktop build (binary + levels/ + ada-sheet.png)
└── version.c, test_*.c
```

That's a complete, shipped 2D game, every part of which you wrote — the same Rooftop Runner as the Canvas, Pygame and Godot subjects, in C.

## Common pitfalls
<!-- bite: b6665060-2efd-4198-b345-f18503a286fc -->

1. **Running the web build from `file://`.** Browsers block WebAssembly and the preloaded data from a local file page. Serve `web-build/` over HTTP, as Step 3 does — and as itch.io will.
2. **Zipping the `web-build` folder itself.** itch.io looks for `index.html` at the zip's top level. Zip the contents (`cd web-build && zip -r ../web.zip .`), not the folder.
3. **Testing only `make`.** The web and desktop builds load resources, fonts and sounds differently — most famously save persistence. Test what you ship, from its built form.
4. **Forgetting `source ./emsdk_env.sh`.** A fresh terminal has no `emcc` on its PATH and `make web` fails with "command not found". The env script is per-shell; run it when you open the shell.
5. **Expecting one build for every OS.** A Linux ELF does not run on Windows or macOS. Build per OS (the web build is the universal one), or lean on the browser build for everyone else.
6. **Running the desktop build from the wrong folder.** The game opens `"levels/level1.txt"` relative to wherever it was launched *from*. Unzip, step into the folder, then run — [[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]]'s path rule, now with your players on the wrong end of it.

## Check your understanding
<!-- bite: 67bc197a-dd90-4ed7-ba23-a1d6f63db112 -->

1. <!-- q: mcq id="1eb78279" -->
   What does the `-sASYNCIFY` flag do for the web build?

   - [x] lets the ordinary blocking `while (!WindowShouldClose())` loop run inside the browser's event loop
   - [ ] makes the WebAssembly load faster
   - [ ] runs the game on two browser threads at once
   - [ ] enables the audio device

   <details><summary>Answer</summary>

   ASYNCIFY rewrites the compiled code so a synchronous loop yields control to the browser each time it would block (on drawing, on sound), instead of freezing the tab. Without it, this game's loop would need restructuring into a per-frame callback — raylib's web examples do exactly that restructuring when ASYNCIFY is off.

   </details>

2. <!-- q: mcq id="9ef58a4f" -->
   Which command should the pre-release check be played on?

   - [ ] `make && ./rooftop-runner`
   - [x] the Emscripten build in `web-build`, served over HTTP
   - [ ] `./test_player`

   <details><summary>Answer</summary>

   The build, served as a host would serve it. Resource paths, the filesystem and audio all behave differently there — that difference is the point of testing it.

   </details>

3. <!-- q: exact id="c53438e9" answer="960" -->
   The game window is 640 × 352 and the itch.io embed shows it 1.5 times larger. How wide should the embed be, in pixels?

   <details><summary>Answer</summary>

   **Formula:** $640 \times 1.5$. **What we know:** window width 640, scale 1.5. $640 \times 1.5 = \mathbf{960}$ (and $352 \times 1.5 = 528$ high).

   </details>

## Before moving on
<!-- bite: b578192d-59ed-481f-82d9-c031976cbb13 -->

You're done when Rooftop Runner plays on its itch.io page in the browser and as a desktop download. Send the link to someone.

**Next:** Market Maze — the 3D game in real 3D with raylib's `Camera3D` — comes in [[game-development/libraries/raylib/20-into-3d|lesson 20]]–[[game-development/libraries/raylib/31-shipping-market-maze|lesson 31]]. Meanwhile, [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games]] in the core subject is the bridge: what drawing costs, and how games fake what they can't afford.

## Related
<!-- bite: 06e877ae-2ccb-4b2b-8eae-df424b7fe073 -->

- [[game-development/19-shipping-a-game|Shipping a Game]]: the check, and why shipping small matters.

## About this lesson
<!-- bite: cc0ed751-f17b-442d-9856-d0aa3ba3992f -->

- **Not run yet:** the web and desktop builds here are written from the raylib and Emscripten documentation, not run by you — the desktop `release` target is the one command to try first (`make release`, then run `dist/rooftop-runner` from inside `dist/`), and the Emscripten toolchain install, the web build, playing it in a browser and uploading to itch.io are still yours to do. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]], the Rooftop Runner finale, following [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|Canvas and Three.js 18]]. Read [[game-development/19-shipping-a-game|the core lesson]] alongside it.
- **Written:** 2026-12-12.
