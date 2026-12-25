---
id: 4be4a9a2-bad2-419c-b182-5f9eb46ca3de
---

# Shipping Rooftop Runner

**Shipping a Pygame game means making the same folder run in places `python main.py` cannot go: a browser tab (pygbag, Python compiled to WebAssembly) and a desktop double-click (PyInstaller).**

## Before you start
<!-- bite: 83136df7-f54b-4b3c-8daa-a0dbca86024b -->

You have [[game-development/libraries/pygame/18-performance|Performance]]: the complete game, measured. Read [[game-development/19-shipping-a-game|Shipping a Game]], which lists the steps, the classic build bugs and the pre-release check.

After this lesson you will be able to:

- make `main.py` pygbag-ready with an async entry point and a `resource_path` helper;
- build a web version with pygbag, test the build locally, and archive it for itch.io;
- build a desktop version with PyInstaller and zip it for download.

## What shipping a game means
<!-- bite: 4c26736b-0e9f-4778-8971-3fa98643f165 -->

How does someone else play your game? The game code does not change; the entry point gains `async`, bundled files gain a path helper, and then both builds are test-what-you-ship exercises — play the build, not the source.

## Terms used in this lesson
<!-- bite: 7a65f471-29a2-4bc1-83d1-b68cdbcde1d5 -->

1. **pygbag**: pygbag is the tool that packages a Pygame project folder into a web build: `index.html` plus an `.apk` archive of your code and assets, with the Python WASM runtime loaded from a CDN.
2. **PyInstaller**: PyInstaller is the tool that freezes a Python program into an executable for the operating system you build it on — a folder with an exe inside, on Windows/Mac/Linux alike.
3. **Bundled resource**: A bundled resource is a data file (`levels/level1.txt`, `ada-sheet.svg`) that must travel inside the build. PyInstaller only includes files you declare with `--add-data`; pygbag packs the project folder (skipping `.venv/`).
4. **Async entry point**: An async entry point is a `main()` declared `async def` that awaits `asyncio.sleep(0)` once per frame, handing control back to the browser so the tab stays responsive. On the desktop the same code runs unchanged.

## Where we stopped
<!-- bite: 1ad52f7f-45df-4bd2-a04a-fa2d11b4a7eb -->

The complete game: title, play, goats, sound, saves, frame-time overlay — runnable only as `python main.py` inside this folder, with this venv.

## Step 1: make main.py build-ready
<!-- bite: 29b564e7-8479-43fa-91a3-80f88297fa27 -->

Two changes, both small, neither of which changes how the game plays on your machine:

**Async.** pygbag runs your loop inside the browser's event loop, so the loop must be a coroutine that yields once per frame:

```python
import asyncio

async def main() -> None:
    # … the whole game, as now …

    while running:
        # … events, advance, draw, flip …
        await asyncio.sleep(0)       # hand control back to the browser, every frame

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())              # replaces the old main() call — nothing runs after this line
```

**Bundled paths.** `Path(__file__).parent / "save.json"` ([[game-development/libraries/pygame/17-saving-progress|lesson 17]]) is right for the source run and for a PyInstaller *folder* build, but a one-file build unpacks to a temporary folder that is deleted at exit — bundled files and saves need different treatment. One helper, used for the two bundled inputs:

```python
import sys

def resource_path(*parts: str) -> Path:
    """A file bundled with the game, whether run from source or from a build."""
    return Path(getattr(sys, "_MEIPASS", ROOT)).joinpath(*parts)
```

(`sys._MEIPASS` exists only inside a PyInstaller bundle — the folder it unpacked to. From source, the helper falls back to the project folder. The save file deliberately does *not* use it: saves are written, bundles are read, and the write is already guarded with `try/except OSError` from [[game-development/libraries/pygame/17-saving-progress|lesson 17]].)

Apply `resource_path` where `levels/level1.txt` and `ada-sheet.svg` are loaded, add `await asyncio.sleep(0)` after `flip()`, and the game still runs exactly as before with `python main.py` — test that now, before building anything. The whole file, as it should now stand, is the next two steps (compare yours line by line).

## Step 2: the whole main.py, part 1
<!-- bite: 5e06c5ab-0b95-493a-9484-9f1eae66d1ba -->

```python
# Rooftop Runner: the pygame side. Everything the game decides lives in the other
# modules; this file reads the keyboard, runs the loop, plays sounds and draws.
import asyncio
import io
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import pygame

from anim import FRAME, ANIMS, Animator, pick_anim, source_rect, tick
from camera import VIEW_H, VIEW_W, Camera, follow
from collide import Box, overlaps
from combat import STOMP_BOUNCE, touch
from enemy import new_goat, update_goat
from input import Input
from level import TILE, find_tiles, is_solid, parse_level
from loop import Loop
from mixer import effective_gain
from modes import next_mode, simulates
from perf import FrameStats, visible_columns
from player import new_player, update_player
from save import dumps, fresh_save, loads, record_finish
from tones import make_melody, make_tone

SKY = (125, 211, 252)      # light blue
ROOF = (180, 83, 9)        # rooftop brown
PUFF = (250, 204, 21)      # puff-puff yellow
FLAG = (22, 163, 74)       # flag green
GOAT = (107, 114, 128)     # goat grey, for now
INK = (17, 24, 39)         # HUD text

ROOT = Path(__file__).parent
SAVE_PATH = ROOT / "save.json"


def resource_path(*parts: str) -> Path:
    """A file bundled with the game, whether run from source or from a build."""
    return Path(getattr(sys, "_MEIPASS", ROOT)).joinpath(*parts)


@dataclass
class Puff:
    x: float
    y: float
    w: int = 16
    h: int = 16
    got: bool = False


async def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((VIEW_W, VIEW_H))
    pygame.display.set_caption("Rooftop Runner")
    clock = pygame.time.Clock()
    loop = Loop()
    inp = Input()
    font = pygame.font.Font(None, 20)
    stats = FrameStats(120)              # the last two seconds of frame times
    show_stats = False

    # Ada's sprite sheet, cut into frames (and a flipped copy of each, made once)
    sheet = pygame.image.load_sized_svg(resource_path("ada-sheet.svg"), (192, 128)).convert_alpha()
    frames = {}
    for name, (row, count, _fps) in ANIMS.items():
        pieces = []
        for i in range(count):
            frame = sheet.subsurface((i * FRAME, row * FRAME, FRAME, FRAME))
            pieces.append((frame, pygame.transform.flip(frame, True, False)))
        frames[name] = pieces

    # The save, and the volume it remembers (dB per bus, master on top)
    try:
        save = loads(SAVE_PATH.read_text(encoding="utf-8"))
    except OSError:
        save = fresh_save()
    mix = {"master": 0, **save["volume"]}

    # Sounds, generated as WAV data: no sound files to ship
    sounds = {
        "jump": pygame.mixer.Sound(file=io.BytesIO(make_tone(660, 0.08))),
        "stomp": pygame.mixer.Sound(file=io.BytesIO(make_tone(880, 0.10))),
        "puff": pygame.mixer.Sound(file=io.BytesIO(make_tone(1320, 0.05))),
        "hurt": pygame.mixer.Sound(file=io.BytesIO(make_tone(110, 0.30))),
    }
    music = pygame.mixer.Sound(file=io.BytesIO(make_melody([
        (523, 0.18), (659, 0.18), (784, 0.18), (659, 0.18),
        (0, 0.09), (784, 0.18), (659, 0.18), (523, 0.36),
    ])))

    def apply_volume() -> None:
        for sound in sounds.values():
            sound.set_volume(effective_gain(mix, "sfx"))
        music.set_volume(effective_gain(mix, "music"))

    apply_volume()
    music.play(loops=-1)

    # The level, parsed once
    level = parse_level(resource_path("levels", "level1.txt").read_text(encoding="utf-8"))
    start = find_tiles(level, "P")[0]

    # ---- the world, rebuilt by reset() ----
    mode = "title"
    ada = new_player(*start)
    goats = [new_goat(tx, ty) for tx, ty in find_tiles(level, "G")]
    puffs = [Puff(tx * TILE + 8, ty * TILE + 8) for tx, ty in find_tiles(level, "*")]
    flag_tile = find_tiles(level, "F")[0]
    flag_box = Box(flag_tile[0] * TILE, flag_tile[1] * TILE, TILE, TILE)
    cam = Camera()
    anim = Animator()
    lives = 3
    level_time = 0.0

    def reset() -> None:
        nonlocal ada, goats, puffs, flag_box, cam, anim, lives, level_time
        ada = new_player(*start)
        goats = [new_goat(tx, ty) for tx, ty in find_tiles(level, "G")]
        puffs = [Puff(tx * TILE + 8, ty * TILE + 8) for tx, ty in find_tiles(level, "*")]
        flag_box = Box(flag_tile[0] * TILE, flag_tile[1] * TILE, TILE, TILE)
        cam = Camera()
        anim = Animator()
        lives = 3
        level_time = 0.0

    def write_save() -> None:
        try:
            SAVE_PATH.write_text(dumps(save), encoding="utf-8")
        except OSError:
            pass                      # a read-only home (browser build): lose the best time, don't crash

    def hurt() -> None:
        nonlocal ada, lives, mode
        lives -= 1
        sounds["hurt"].play()
        if lives == 0:
            mode = next_mode(mode, "loseLastLife")
        else:
            ada = new_player(*start)

    # ---- one fixed step ----
    def update(dt: float) -> None:
        nonlocal mode, level_time
        if simulates(mode):
            level_time += dt
            prev_bottom = ada.y + ada.h        # BEFORE Ada moves
            was_on_ground = ada.on_ground
            update_player(ada, inp, level, dt)
            if was_on_ground and ada.vy < 0:
                sounds["jump"].play()
            for goat in goats:
                update_goat(goat, ada, level, dt)
                hit = touch(ada, prev_bottom, goat)
                if hit == "stomp":
                    goat.alive = False
                    ada.vy = -STOMP_BOUNCE
                    sounds["stomp"].play()
                elif hit == "hurt":
                    hurt()
            for puff in puffs:
                if not puff.got and overlaps(ada, puff):
                    puff.got = True
                    save["puffPuff"] += 1
                    sounds["puff"].play()
            if ada.y > level.height * TILE:
                hurt()
            if mode == "playing" and overlaps(ada, flag_box):
                record_finish(save, "level1", level_time)
                write_save()
                mode = next_mode(mode, "reachFlag")
            follow(cam, ada, level.cols * TILE)
            tick(anim, pick_anim(ada), dt)
        inp.end_step()
```

## Step 3: the whole main.py, part 2
<!-- bite: 9e3fc7f1-b410-40e4-be69-f0909d35e4e6 -->

```python
    # ---- one frame's picture ----
    def draw() -> None:
        screen.fill(SKY)
        cam_x = round(cam.x)
        first, last = visible_columns(cam.x, VIEW_W, level.cols)
        for tx in range(first, last + 1):
            for ty in range(level.height):
                if is_solid(level, tx, ty):
                    pygame.draw.rect(screen, ROOF, (tx * TILE - cam_x, ty * TILE, TILE, TILE))
        for puff in puffs:
            if not puff.got:
                pygame.draw.rect(screen, PUFF, (round(puff.x) - cam_x, round(puff.y), puff.w, puff.h))
        pygame.draw.rect(screen, FLAG, (flag_box.x + 12 - cam_x, flag_box.y, 8, TILE))
        for goat in goats:
            if goat.alive:
                pygame.draw.rect(screen, GOAT, (round(goat.x) - cam_x, round(goat.y), goat.w, goat.h))
        sx, sy = source_rect(anim)
        normal, flipped = frames[anim.name][sx // FRAME]
        picture = normal if ada.facing >= 0 else flipped
        screen.blit(picture, (round(ada.x + ada.w / 2) - FRAME // 2 - cam_x,
                              round(ada.y + ada.h - FRAME)))
        got = sum(1 for puff in puffs if puff.got)
        hud = font.render(f"Lives {lives}   Puff-puff {got}/{len(puffs)}   {level_time:.1f} s",
                          True, INK)
        screen.blit(hud, (12, 10))
        best = save["bestTimes"].get("level1")
        messages = {
            "title": "Rooftop Runner: press Enter" + (f"   Best {best:.1f} s" if best is not None else ""),
            "paused": "Paused: Enter to go on, Esc for the title",
            "won": f"Made it in {level_time:.1f} s! Esc for the title",
            "over": "Out of lives: Enter to try again",
        }
        if mode in messages:
            screen.blit(font.render(messages[mode], True, INK), (12, VIEW_H // 2))
        if show_stats:
            line = font.render(
                f"worst {stats.worst():.1f} ms   over budget {stats.over_budget()}/120", True, INK)
            screen.blit(line, (12, VIEW_H - 24))

    # ---- the frame loop ----
    menu_down: set[int] = set()          # menu keys already handled (key repeat guard)
    running = True
    while running:
        t0 = time.perf_counter()
        frame_time = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F3:
                    if event.key not in menu_down:
                        menu_down.add(event.key)
                        show_stats = not show_stats
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if event.key not in menu_down:
                        menu_down.add(event.key)
                        before = mode
                        mode = next_mode(mode, "resume" if mode == "paused" else "start")
                        if before in ("title", "over") and mode == "playing":
                            reset()
                elif event.key == pygame.K_ESCAPE:
                    if event.key not in menu_down:
                        menu_down.add(event.key)
                        mode = next_mode(mode, "pause" if mode == "playing" else "backToTitle")
                else:
                    inp.key_down(event.key)
            elif event.type == pygame.KEYUP:
                menu_down.discard(event.key)
                inp.key_up(event.key)
            elif event.type == pygame.WINDOWFOCUSLOST:
                inp.blur()
                menu_down.clear()

        loop.advance(frame_time, update)
        draw()
        pygame.display.flip()
        stats.add((time.perf_counter() - t0) * 1000)
        await asyncio.sleep(0)           # hand control back to the browser, every frame

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
```

## Step 4: build for the web, and test the build
<!-- bite: 60b6e48b-71bc-4616-9db9-e63c69ae1a35 -->

Install the two builders into the project venv (build tools are not runtime dependencies — `requirements.txt` keeps only `pygame-ce`):

```bash
pip install pygbag pyinstaller
```

Build with the game's own size (pygbag's template defaults to 1280 × 720):

```bash
pygbag --build --width 640 --height 352 .
```

The result is `build/web/`: `index.html`, `favicon.png`, and `rooftop-runner.apk` (your code and assets, tests included — harmless, and a reason to keep the folder tidy). Test the *build*, served the way a host would serve it — from the project folder, in a second terminal:

```bash
python -m http.server 8000 --directory build/web
```

Open `http://localhost:8000/` and play the **pre-release check** on this build, not on `python main.py`: title, a stomp, a hurt, a fall, pause, game over, the flag, the tune after the first frame, your best time, and F3's worst frame.

![Shipping: the project folder goes through pygbag into a web build for itch.io, and through PyInstaller into a desktop folder](../../images/gd-ship-pipeline.svg)

**Done when** every item in the check passes in the browser build.

## Step 5: archive and upload to itch.io
<!-- bite: ac414911-5255-4ca6-a3f9-35c7d52113e5 -->

`--archive` makes the itch-shaped zip directly — `build/web.zip`, with `index.html` at its top level, which is the part everyone gets wrong by hand:

```bash
pygbag --archive --width 640 --height 352 .
```

On itch.io: **Upload new project**, Kind of project **HTML**, upload `build/web.zip` and tick **This file will be played in the browser**. Under embed options set the size to **960 × 528** (the 640 × 352 canvas shown 1.5× larger). Write the controls in the description: arrows or A/D to run, Space, W or up to jump, Enter to start and resume, Esc to pause, F3 for frame times. Add a screenshot. Save as a **draft** first, open the draft link and play it once more.

One honest limitation to know about the web build: its filesystem does not keep your `save.json` between visits (the apk is unpacked read-only into a virtual disk), so the best time resets each session there. The desktop build below keeps it. The `try/except OSError` in `write_save` is what turns that limitation into "best time forgotten" instead of a crash.

**Done when** the game plays on its itch.io page from the title to the flag, and someone who has never seen it can start without asking you anything.

## Step 6: build for the desktop
<!-- bite: 4bdf82b5-e832-47aa-82f9-3d47d6a50c21 -->

PyInstaller builds for the machine it runs on — build on Windows for Windows players, on a Mac for Mac players. Declare the bundled resources, keep the default one-folder shape (it starts fast, and `save.json` lives next to the game folder, keeping your best time):

```bash
pyinstaller --windowed --name rooftop-runner --add-data "levels:levels" --add-data "ada-sheet.svg:." main.py
```

(`--windowed` stops a console window opening behind the game on Windows and macOS. PyInstaller 6 takes `:` as the `--add-data` separator on every platform; older docs you will meet show `;`, which was the pre-6 Windows separator. Repeat `--add-data` per folder.)

The result is `dist/rooftop-runner/` — an executable plus an `_internal/` folder holding Python, Pygame and your declared data. Run it (double-click, or from a terminal without `--windowed` if it ever exits instantly — the console shows the error, usually a missing `--add-data`). Zip the **folder** to share it, and upload that zip to the same itch.io page as a downloadable build for Windows/Mac/Linux, one zip per OS you built on.

**Done when** the desktop build plays from title to flag with no Python installed on the machine-code path you test with — and your best time survives a restart in the folder build.

## Your project so far
<!-- bite: 15a08878-cc65-47b8-b202-ed2c3e23501f -->

```text
rooftop-runner/
├── main.py, *.py modules, levels/level1.txt, ada-sheet.svg, save.json
├── build/web/          the web build (index.html, favicon.png, rooftop-runner.apk)
├── build/web.zip       the itch.io upload
├── dist/rooftop-runner/  the desktop build (exe + _internal/)
└── requirements.txt    pygame-ce — the only runtime dependency
```

That's a complete, shipped 2D game, every part of which you wrote — the same Rooftop Runner as the Canvas and Godot subjects, in Python.

## Common pitfalls
<!-- bite: 9b43c810-b978-4164-a68f-b235f637fc27 -->

1. **Forgetting the async conversion.** A synchronous `main()` either fails to build or freezes the tab: the browser never gets control back. `await asyncio.sleep(0)` once per frame, after `flip()`, is the whole fix.
2. **Zipping the `build` folder itself.** itch.io looks for `index.html` at the zip's top level. `pygbag --archive` exists precisely so you cannot get this wrong.
3. **Testing only `python main.py`.** The web and desktop builds load resources, fonts and sounds differently — most famously save persistence. Test what you ship, from its built form.
4. **Saving into the bundle.** Files written under `sys._MEIPASS` vanish when a one-file build exits (it is a temp folder). Bundled files are read-only inputs; the save is written next to `main.py` from source, beside the folder build on desktop, and simply not kept in the browser build.
5. **Expecting one build for every OS.** PyInstaller freezes for the platform it runs on. A Windows exe does not run on macOS; build per OS, or lean on the web build as the universal one.

## Check your understanding
<!-- bite: cf06611b-7f38-4c32-a1e0-9b7013ff5322 -->

1. <!-- q: mcq id="3097a3c8" -->
   What does `await asyncio.sleep(0)` in the frame loop do for the web build?

   - [x] hands control back to the browser once per frame, so the tab stays responsive
   - [ ] sleeps the game for one second per frame
   - [ ] makes the desktop build faster
   - [ ] pauses the game when the tab loses focus

   <details><summary>Answer</summary>

   It yields to the browser's event loop without waiting for any time to pass. Without it the browser tab freezes on the first frame; on the desktop the same line is harmless.

   </details>

2. <!-- q: mcq id="67d45578" -->
   Which command should the pre-release check be played on?

   - [ ] `python main.py`
   - [x] the pygbag build in `build/web`, served over HTTP
   - [ ] `python -m unittest`

   <details><summary>Answer</summary>

   The build, served as a host would serve it. Resource paths, the filesystem and audio all behave differently there — that difference is the point of testing it.

   </details>

3. <!-- q: exact id="5e4b2206" answer="960" -->
   The canvas is 640 × 352 and the itch.io embed shows it 1.5 times larger. How wide should the embed be, in pixels?

   <details><summary>Answer</summary>

   **Formula:** $640 \times 1.5$. **What we know:** canvas width 640, scale 1.5. $640 \times 1.5 = \mathbf{960}$ (and $352 \times 1.5 = 528$ high).

   </details>

## Before moving on
<!-- bite: 7da011e3-90ad-4d51-bf20-ae19cc316dcd -->

You're done when Rooftop Runner plays on its itch.io page in the browser and as a desktop download. Send the link to someone.

**Next:** Market Maze — the 3D game as a raycaster in Pygame — comes in [[game-development/libraries/pygame/20-into-3d-casting-rays|lesson 20]]–[[game-development/libraries/pygame/27-shipping-market-maze|lesson 27]]. Meanwhile, [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games]] in the core subject is the bridge: what drawing costs, and how games fake what they can't afford.

## Related
<!-- bite: 5072de6e-0750-4b64-b1ed-8ef586391c48 -->

- [[game-development/19-shipping-a-game|Shipping a Game]]: the check, and why shipping small matters.

## About this lesson
<!-- bite: 538031cb-33e8-4714-b160-d6c54af459e1 -->

- **Not run by you yet:** the pygbag and PyInstaller builds here were re-run in the 2026-12-12 run-queue session against the lesson code (web build and archive produced, desktop build starts headless), but playing the web build and uploading to itch.io are still yours to do — the lesson stays in labs/README.md, "Labs not run yet", until then.
- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], the Rooftop Runner finale, following [[game-development/libraries/canvas-threejs/19-shipping-rooftop-runner|Canvas and Three.js 18]].
- **Written:** 2026-12-12.
