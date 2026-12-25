---
id: 21f40e8e-561d-49b8-a099-bef4e6c8feea
---

# Shipping Market Maze

**Shipping Market Maze is building it for the desktop and the browser, with its map file, shader and instanced stalls packed in.**

## Before you start
<!-- bite: dec36156-5391-4a3e-bf3e-1bcb79350e5b -->

You have [[game-development/libraries/raylib/30-the-3d-frame-budget|The 3D Frame Budget]]: the complete game, measured. Read [[game-development/19-shipping-a-game|Shipping a Game]], and keep [[game-development/libraries/raylib/19-shipping-rooftop-runner|Shipping Rooftop Runner]] open beside this one — the toolchain steps are the same, and this lesson only re-derives what is different.

After this lesson you will be able to:

- add `release` and `web` targets that ship `market.txt` beside/with the game;
- build the desktop folder and the Emscripten web build, and test both builds;
- put Market Maze on itch.io at its native 1280 × 720.

## What shipping a 3D game involves
<!-- bite: 2d7eddde-1ba0-4fad-8e18-ce0276d9d12d -->

Rooftop Runner shipped from `dist/` and the browser. Market Maze is a bigger game — instanced stalls, a custom shader, a map file. What changes about shipping it?

## Terms used in this lesson
<!-- bite: 44bfb4a1-0f50-4c98-aca9-7ee078910ae1 -->

1. **Release build**: the optimised, stripped binary in `dist/`, built with `-O2 -s`. Same recipe as Rooftop Runner's [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]].
2. **Bundled resource**: Here there is exactly one: `market.txt`. Desktop: copied beside the exe. Web: packed by `--preload-file` into the `.data` file at the same relative path the game already opens.
3. **ASYNCIFY**: the Emscripten flag from [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]] that lets the ordinary `while (!WindowShouldClose())` loop run in the browser. Market Maze's loop is the same shape, so it ships unchanged too.
4. **Embed size**: the size itch.io shows the game canvas at. Market Maze's window is 1280 × 720, so — unlike Rooftop Runner's 960 × 528 upscale — the embed is the native size.

## Where we stopped
<!-- bite: e7e30b81-73a8-4027-a222-864c495208fe -->

The complete Market Maze — walk, collide, crates, goat, list, clock, instancing, F3 overlay — runnable only as `make && ./market-maze` in this folder, with `market.txt` beside it.

## Step 1: the Makefile gains release and web
<!-- bite: bb0c2c9f-f914-483b-99b2-6dc660e75588 -->

`main.c` needs no change. The game already opens `"market.txt"` relative to the working folder, loads its shader from memory (no shader files to ship — [[game-development/libraries/raylib/23-models-materials-and-lights|lesson 23]]'s strings travel inside the binary), and writes no save file, so the browser's wiped-between-visits filesystem costs nothing here. Replace the `Makefile` with the shipping version (every source file you've added since [[game-development/libraries/raylib/20-into-3d|lesson 20]], named once in `SOURCES`):

```text
CFLAGS = -Wall -Wextra -std=c99 $(shell pkg-config --cflags raylib)
LIBS   = $(shell pkg-config --libs raylib) -lm

SOURCES = main.c loop.c space3d.c market.c lighting.c follow3d.c controller3d.c collide3d.c crate.c astar3d.c roundrules.c perf3d.c
HEADERS = loop.h space3d.h market.h lighting.h follow3d.h controller3d.h collide3d.h crate.h astar3d.h roundrules.h perf3d.h

market-maze: $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o market-maze $(LIBS)

# The desktop build people download: optimised, stripped, the map beside the exe.
release:
	mkdir -p dist
	$(CC) -O2 -Wall -Wextra -std=c99 $(shell pkg-config --cflags raylib) $(SOURCES) -o dist/market-maze $(shell pkg-config --libs raylib) -lm -s
	cp market.txt dist/market.txt

# The web build: needs Emscripten and a raylib built for PLATFORM_WEB
# (Rooftop Runner's lesson 19). RAYLIB_SRC points at that raylib clone's src/ folder.
RAYLIB_SRC ?= ../raylib/src
web:
	mkdir -p web-build
	emcc -o web-build/index.html $(SOURCES) -Os -Wall -I$(RAYLIB_SRC) $(RAYLIB_SRC)/libraylib.web.a -DPLATFORM_WEB -sUSE_GLFW=3 -sASYNCIFY -sTOTAL_MEMORY=67108864 -sFORCE_FILESYSTEM=1 --preload-file market.txt

.PHONY: release web clean
clean:
	rm -f market-maze
```

(recipe lines start with a **tab**). Two differences from Rooftop Runner's Makefile, both because Market Maze's assets differ: `dist/` holds just the binary and `market.txt` (no `levels/`, no sprite sheet — [[game-development/libraries/raylib/23-models-materials-and-lights|lesson 23]]'s models are generated in code), and the web preload is the single map file.

**Done when** `make release` produces `dist/market-maze` and `dist/market.txt`.

## Step 2: build for the desktop, and test the folder
<!-- bite: 084143d8-4b32-4553-8652-82e82efcf467 -->

```bash
make release
```

Run it *from inside `dist/`* — the game opens `"market.txt"` relative to where it was launched from, [[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]]'s path rule with your players on the wrong end of it:

```bash
cd dist && ./market-maze && cd ..
```

Then the real test: copy `dist/` somewhere fresh (no raylib project around it), run it there, and play a round — walk, collect all five, get bumped once (−10 s and the goat runs home), shove a crate, exit, win, Enter to restart, F3 for the worst frame.

One build serves one OS, as in Rooftop Runner: for a Windows download run `make release` in the w64devkit terminal from [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]] and upload one zip per platform beside the browser build.

**Done when** the copied-out `dist/` plays a full round with nothing installed beside it.

## Step 3: the web build
<!-- bite: bc221b52-0305-4547-84cc-748155ec94d0 -->

The toolchain is Rooftop Runner [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]]'s, unchanged: Emscripten installed and activated (`source ./emsdk_env.sh` per shell), raylib cloned beside the project, and `make PLATFORM=PLATFORM_WEB -B` in its `src/` producing `libraylib.web.a`. If you did [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]], `emcc --version` and `../raylib/src/libraylib.web.a` already exist; if not, follow that lesson's Step 2 now.

```bash
make web
```

That produces `web-build/`: `index.html`, `index.js`, `index.wasm`, and `index.data` (the preloaded `market.txt`). Test the *build*, served over HTTP from a second terminal:

```bash
python3 -m http.server 8000 --directory web-build
```

Open `http://localhost:8000/` and play the pre-release check on this build: title-free straight into the market (there is no title screen — spawn is the start), a pickup, a bump, the goat running home, the exit refusing early and accepting with the list done, a win, Enter restart, Q/E camera, F3 worst frame. Two things are specific to this game in a browser: the lighting shader (GLSL 330 compiles to WebGL2 under Emscripten — if the market renders black, the browser console's shader log is the first thing to read), and instancing (draw calls are not your friend in a tab either; F3's line should still read 2).

**Done when** every item passes in the browser build.

## Step 4: archive and upload to itch.io
<!-- bite: 6c379899-e26e-45de-8dff-0c356b3ee021 -->

Zip the *contents* of `web-build/` — `index.html` at the zip's top level, the part everyone gets wrong by hand:

```bash
cd web-build && zip -r ../market-maze-web.zip . && cd ..
```

On itch.io: **Upload new project**, Kind of project **HTML**, upload the zip, tick **This file will be played in the browser**. Embed options: **1280 × 720** (the native window size). Description notes: WASD walk, Q/E or arrows turn the camera, Enter restarts a finished round, F3 frame times; goal — collect tomatoes, yam, onions, rice and fish, then reach the exit before the 120 seconds run out, and don't let the goat bump you. Add a screenshot from the follow camera. Save as a **draft**, open the draft link, play once more.

**Done when** Market Maze plays on its itch.io page from spawn to exit, and someone who has never seen it can finish a round without asking you anything.

## Your project so far
<!-- bite: a4c9c253-a476-427f-aab0-5874fafabc85 -->

```text
market-maze-raylib/
├── market.txt        ← the shared map: beside the exe, preloaded for web
├── Makefile          ← make, make release, make web
├── main.c, *.h, *.c  ← the whole game, unchanged since lesson 30
├── dist/             ← desktop build (market-maze + market.txt)
├── web-build/        ← web build (index.html/js/wasm/data)
└── market-maze-web.zip
```

That is the second complete game — Rooftop Runner in [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]]–[[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]], Market Maze in 20–31, the same two games as the Canvas/Three.js, Pygame and Godot subjects, in C.

## Common pitfalls
<!-- bite: 26ab30b2-ece3-4174-83db-de4b2a89828e -->

1. **Running `dist/market-maze` from the project folder.** It opens `market.txt` beside wherever you launched it *from* — run it inside `dist/`, or copy `market.txt` with it, which the `release` target already does.
2. **Zipping the `web-build` folder itself.** itch.io needs `index.html` at the zip top level: zip the contents.
3. **Testing only `make`.** The web build loads the map from a virtual filesystem and compiles your shader to WebGL — different failure modes from the desktop. Test what you ship.
4. **Forgetting `source ./emsdk_env.sh`.** A fresh terminal has no `emcc`. Per-shell, every shell, as in [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]].
5. **A black browser build.** Usually the shader: read the console's shader-compile log before touching numbers. `LoadShaderFromMemory` compiles at startup; a failed compile is logged there, not in your code.
6. **Expecting the desktop binary everywhere.** One OS per build; the web build is the universal one.

## Check your understanding
<!-- bite: 34de5a0b-76d9-4234-aca0-3dac23e4b430 -->

1. <!-- q: mcq id="b4c4fdfe" -->
   The desktop `dist/` folder contains the binary and one more file. Which, and why there?

   - [ ] `levels/level1.txt` — every raylib game ships its levels folder
   - [x] `market.txt` — the game opens it by relative path at startup, beside the exe
   - [ ] `ada-sheet.png` — the sprite sheet is embedded in the map

   <details><summary>Answer</summary>

   `market.txt` is Market Maze's only external asset: models are generated in code and the shader is a string in the binary. [[game-development/libraries/raylib/22-the-market-as-a-grid|Lesson 22]]'s path rule decides its place — beside the exe on desktop, preloaded at the same relative path on web.

   </details>

2. <!-- q: exact id="a8883af0" answer="2" -->
   How many files does `make release` put in `dist/`: the binary plus its bundled resources?

   <details><summary>Answer</summary>

   **2** — `market-maze` and `market.txt`. (Rooftop Runner's `dist/` held three kinds of thing; this game's map is the only file it opens.)

   </details>

3. <!-- q: mcq id="e5ae7c9c" -->
   Which command tells you the web build's shader actually works?

   - [ ] `make` in the project folder
   - [ ] reading the fragment shader again
   - [x] playing the served `web-build` and checking the browser console — the build, served as a host would serve it

   <details><summary>Answer</summary>

   The desktop build compiling says nothing about GLSL→WebGL translation, `--preload-file` paths, or ASYNCIFY in a tab. The pre-release check runs on the shipped artifact, from Step 3 — as in Rooftop Runner's [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]].

   </details>

## Before moving on
<!-- bite: fe0bde96-ae4f-4897-91b6-ba736e0fca38 -->

You're done when Market Maze plays on its itch.io page in the browser and as a desktop download — the second shipped game in this subject, built the raylib way, in C.

Both games are complete. The remaining work in this subject is yours: run every "Not run yet" (the lists are in `labs/README.md`), replay both builds, and fix what your first playthroughs turn up.

**Next:** that's both games, in raylib. [[game-development/31-getting-started|Getting Started]] in the core subject suggests what to build next, and [[game-development/libraries/index|Game Libraries]] builds the same two games in Canvas/Three.js, Pygame and Godot, if you want to see how another tool does it.

## About this lesson
<!-- bite: a94da36f-f7f8-4377-8e3f-713487639fb1 -->

- **Not run yet:** the desktop `release` target is the one command to try first (`make release`, then run `dist/market-maze` from inside `dist/`); the Emscripten web build, serving it, and the itch.io upload are still yours, following Rooftop Runner [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]]'s toolchain steps. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Lesson 31 of 31, the Market Maze finale, in [[game-development/libraries/raylib/index|raylib]].
- **Checked:** the `release` target builds here and the resulting binary runs from `dist/`; the web target is Rooftop Runner [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]]'s recipe with this game's sources and its one bundled file.
- **Written:** 2026-12-12.
