---
id: 4677efcd-ee1f-4264-a527-be3180f18e5e
---

# Shipping Market Maze

**Shipping Market Maze is the same two moves as Rooftop Runner in [[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]]: make the entry point async and load `market.txt` through a path helper, then build for the browser with pygbag (640×480 this time) and for the desktop with PyInstaller.**

## Before you start
<!-- bite: 13834656-1477-4066-8a8c-c07776a7aabc -->

You have [[game-development/libraries/pygame/26-the-shopping-list-and-the-clock|The Shopping List and the Clock]]: a complete, winnable, losable game. Read [[game-development/19-shipping-a-game|Shipping a Game]] again with this build in hand, and [[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]] for the pygbag and PyInstaller moves themselves — they are the same commands, pointed at a new folder.

After this lesson you will be able to:

- make this `main.py` build-ready with an async entry point and `resource_path`;
- build and test the web version with pygbag at 640×480, and archive it for itch.io;
- build the desktop version with PyInstaller, bundling `market.txt`.

## What shipping Market Maze involves
<!-- bite: f45b0280-af70-4e6b-973c-9eaa30abc62a -->

What changes when you ship the second game? The game in `main.py` below is the assembled game of [[game-development/libraries/pygame/20-into-3d-casting-rays|lesson 20]]–[[game-development/libraries/pygame/26-the-shopping-list-and-the-clock|lesson 26]], nothing added — now we change how it *starts*, not how it plays. The one honest difference from the desktop game: a browser tab has nowhere persistent to keep a save, and this game keeps none, so the web build loses nothing.

## Terms used in this lesson
<!-- bite: af782b28-0bf1-4277-b1c1-d1abd189df41 -->

1. **pygbag**: pygbag is the tool that packages a Pygame project folder into a web build — `index.html` plus a packaged archive of your code and assets, with the Python runtime loaded for the browser. [[game-development/libraries/pygame/19-shipping-rooftop-runner|Lesson 19]] used it at 640×352; this game is 640×480.
2. **PyInstaller**: PyInstaller freezes a Python program into an executable for the operating system you build it on. Files it must carry are declared with `--add-data`; everything else about the build is [[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]]'s.
3. **Bundled resource**: A bundled resource is a data file the game reads at runtime — here `market.txt`, at the project root. pygbag packs the folder; PyInstaller includes only what you declare.

## Where we stopped
<!-- bite: 14d1198f-7efc-43ab-a8ef-21e0d00a0055 -->

A complete game, runnable only as `python main.py` inside `market-maze-pygame/` with this venv: title-less, instant-start, clock, list, goat — and no way to hand it to anyone.

## Step 1: the whole main.py, part 1
<!-- bite: f71ad768-af61-40d6-bc6c-4322d625a66e -->

Replace `main.py` with the assembled game. Part 1 — imports, the build-ready path helper, the loaded market, and the reset:

```python
# Market Maze: the pygame side. Everything the game decides lives in the other
# modules; this file reads the keyboard, draws the walls and sprites, shows the HUD.
import asyncio
import math
import random
import sys
from pathlib import Path

import pygame

from collide3d import try_move
from goat import Goat, step_towards
from market import ITEM_NAMES, blocked, centre, parse_market
from player3d import TURN_SPEED, WALK_SPEED, Player3D, rotate
from round import BUMP_RANGE, PICKUP_RANGE, collect, goat_bump, goat_choice, new_round, reach_exit, tick
from sprites import in_front_of_wall, project
from view import VIEW_H, VIEW_W, draw_walls

ITEM_COLOURS = {"T": (220, 38, 38), "Y": (161, 98, 7), "O": (168, 85, 247),
                "R": (245, 245, 244), "F": (56, 189, 248)}


def resource_path(name):
    # Where a bundled file lives: next to this file in a source run, inside the
    # bundle in a PyInstaller build (lesson 19's helper, same as Rooftop Runner).
    base = getattr(sys, "_MEIPASS", Path(__file__).parent)
    return Path(base) / name


market = parse_market(resource_path("market.txt").read_text())
ROWS = market.rows


def reset():
    start = centre(market.ada)
    player = Player3D(start[0], start[1])
    items = [(code, *centre((col, row))) for code, col, row in market.items]
    return player, Goat(market.goats[0]), new_round([code for code, _, _ in market.items]), items, None


def wander_cell():
    free = [(c, r) for r in range(len(ROWS)) for c in range(market.cols) if not blocked(market, c, r)]
    return random.choice(free)
```

Two of these lines are the whole build-readiness change, and both are [[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]]'s: `asyncio` (the loop becomes a coroutine — part 2), and `resource_path("market.txt")` instead of a bare `"market.txt"`, so the map is found next to the game in a source run and inside the bundle in a build. Everything else is [[game-development/libraries/pygame/20-into-3d-casting-rays|lesson 20]]–[[game-development/libraries/pygame/26-the-shopping-list-and-the-clock|lesson 26]] verbatim: the clamped step, the rules gated on `shopping`, the selector-driven goat, the items and goat sprites depth-tested, the HUD.

## Step 2: the whole main.py, part 2
<!-- bite: b48e2018-9a2a-47ee-8415-7c09f607d898 -->

```python
async def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((VIEW_W, VIEW_H))
    pygame.display.set_caption("Market Maze")
    font = pygame.font.Font(None, 24)
    big = pygame.font.Font(None, 48)
    clock = pygame.time.Clock()
    player, goat, rnd, items, wander = reset()
    taken = set()
    running = True

    while running:
        dt = min(clock.tick() / 1000, 0.05)      # seconds, clamped so a stall can't tunnel her
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN and rnd.state != "shopping":
                player, goat, rnd, items, wander = reset()
                taken = set()

        if rnd.state == "shopping":
            keys = pygame.key.get_pressed()
            turn = (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
            move = (1 if keys[pygame.K_UP] or keys[pygame.K_w] else 0) \
                 - (1 if keys[pygame.K_DOWN] or keys[pygame.K_s] else 0)
            rotate(player, turn * TURN_SPEED * dt)
            try_move(ROWS, player,
                     player.dir_x * move * WALK_SPEED * dt,
                     player.dir_y * move * WALK_SPEED * dt)

            tick(rnd, dt)
            for code, ix, iy in items:
                if code not in taken and math.hypot(ix - player.x, iy - player.y) < PICKUP_RANGE:
                    taken.add(code)
                    collect(rnd, code)
            if (math.floor(player.x), math.floor(player.y)) == market.exit:
                reach_exit(rnd)

            goat.since_bump += dt
            gap = math.hypot(goat.x - player.x, goat.y - player.y)
            if gap < BUMP_RANGE and goat.since_bump >= 3:
                goat_bump(rnd)
                goat.since_bump = 0
            choice = goat_choice(goat.since_bump, gap)
            if choice == "home":
                goal = goat.home
            elif choice == "chase":
                goal = (math.floor(player.x), math.floor(player.y))
            else:
                if wander is None or (math.floor(goat.x), math.floor(goat.y)) == wander:
                    wander = wander_cell()
                goal = wander
            step_towards(goat, market, goal, dt)

        depths = draw_walls(screen, ROWS, player.x, player.y,
                            player.dir_x, player.dir_y, player.plane_x, player.plane_y)
        for code, ix, iy in items:
            if code in taken:
                continue
            proj = project(player, ix, iy)
            if proj and in_front_of_wall(depths, proj[0], proj[1]):
                screen_x, _, size = proj
                s = size * 0.35
                pygame.draw.rect(screen, ITEM_COLOURS[code],
                                 (screen_x - s / 2, VIEW_H / 2 - s / 2, s, s))
        proj = project(player, goat.x, goat.y)
        if proj and in_front_of_wall(depths, proj[0], proj[1]):
            screen_x, _, size = proj
            w, h = size * 0.8, size * 0.55
            bottom = VIEW_H / 2 + size / 2
            pygame.draw.rect(screen, (229, 231, 235), (screen_x - w / 2, bottom - h, w, h))
            pygame.draw.rect(screen, (229, 231, 235), (screen_x - w * 0.2, bottom - h - size * 0.25, w * 0.4, size * 0.25))
            pygame.draw.rect(screen, (17, 24, 39), (screen_x - 4, bottom - h - size * 0.18, 4, 4))
            pygame.draw.rect(screen, (17, 24, 39), (screen_x + 2, bottom - h - size * 0.18, 4, 4))

        if rnd.state == "won":
            msg = big.render("You made it! Press Enter", True, (17, 24, 39))
        elif rnd.state == "lost":
            msg = big.render("The market closed. Press Enter", True, (17, 24, 39))
        else:
            msg = font.render(f"{math.ceil(rnd.time_left)} s · " + ", ".join(
                ("✓" if code in rnd.got else "") + ITEM_NAMES[code] for code in rnd.needed), True, (17, 24, 39))
        screen.blit(msg, (12, 10))
        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
```

Run it from the source first:

```bash
python main.py
```

**Done when** the assembled game plays exactly as [[game-development/libraries/pygame/26-the-shopping-list-and-the-clock|lesson 26]] left it — the async entry point changes nothing on the desktop, which is the point: test the source, then build it.

## Step 3: build for the web, and test the build
<!-- bite: 204cc70b-9091-482c-b810-a569803de961 -->

```bash
pip install pygbag
pygbag --build --width 640 --height 480 .
```

The result is `build/web/` (`index.html` at its top). Serve it locally ([[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]]'s test-server step) and play the pre-release check from [[game-development/19-shipping-a-game|Shipping a Game]]: load with no console errors, walk to the tomatoes, get bumped by the goat and watch 10 s come off, lose a round on purpose, press Enter and win the restart. A build that isn't played is a rumour.

**Done when** a round can be won and lost in the browser build.

## Step 4: archive and upload to itch.io
<!-- bite: 85c2f5e0-1dae-45e5-80d5-b7ded46e5fa7 -->

```bash
pygbag --archive --width 640 --height 480 .
```

This produces `build/web.zip` with `index.html` at the zip's top level — the shape itch.io wants. Create the project page ([[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]]'s whole checklist: title, description, controls — arrows/WASD here — tags, the 640×480 frame), upload the zip as an HTML game, draft first, play it on the page, then publish.

**Done when** Market Maze plays on its itch.io page from the first item to the exit.

## Step 5: build for the desktop
<!-- bite: 6feeb26f-ddb7-4857-bbd9-af8bf42a6cfa -->

```bash
pip install pyinstaller
pyinstaller --windowed --name market-maze --add-data "market.txt:." main.py
```

`market.txt` sits at the project root, so it bundles to the bundle's root (`"."`), where `resource_path` looks for it via `_MEIPASS`. Run `dist/market-maze/` and play one full round; zip the folder for the itch.io download (one zip per OS you built on, as in [[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]]).

**Done when** the desktop build plays a full round with no Python on the path you test with, map loaded from inside the bundle.

## Your project so far
<!-- bite: f00665c4-56aa-4c7c-b7a8-3c6ae4df3b07 -->

```text
market-maze-pygame/
├── main.py             the assembled game, async entry point, resource_path
├── rays.py, market.py, view.py, player3d.py, collide3d.py
├── astar.py, goat.py, sprites.py, round.py, market.txt
├── build/web/          the web build (index.html at the top)
├── build/web.zip       the itch.io upload
├── dist/market-maze/   the desktop build (exe + _internal/ with market.txt)
└── test_*.py
```

That is both games shipped — Rooftop Runner and Market Maze, in Python, built the Pygame way.

## Common pitfalls
<!-- bite: 73888ef9-acf8-4c15-a5b8-324b9c1470f4 -->

1. **Building at Rooftop Runner's size.** `--width 640 --height 352` from [[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]] crops this game's 640×480 view. The build dimensions are the game's dimensions: 640×480.
2. **Forgetting `--add-data "market.txt:."`.** The bundle builds happily and exits instantly with a missing file. [[game-development/libraries/pygame/19-shipping-rooftop-runner|Lesson 19]]'s rule: if it exits instantly, run it from a terminal without `--windowed` and read the error.
3. **Testing only the source.** `python main.py` passing proves the source; the build is a different program (async entry, bundled paths). Play the build — win a round in it.

## Check your understanding
<!-- bite: fab27679-05b5-4017-aa0c-023261756755 -->

1. <!-- q: exact id="4435482a" answer="480" -->
   pygbag needs the game's size at build time. What height does this build use, and why not [[game-development/libraries/pygame/19-shipping-rooftop-runner|lesson 19]]'s 352?

   <details><summary>Answer</summary>

   $\mathbf{480}$ — `VIEW_H` is 480 for Market Maze (its raycast view), so `--height 480`; 352 was Rooftop Runner's window.

   </details>

2. <!-- q: exact id="211172a3" answer="market.txt" -->
   Which file must the PyInstaller build declare with `--add-data`?

   <details><summary>Answer</summary>

   $\mathbf{market.txt}$ — the only bundled resource, loaded at startup through `resource_path`. Without it the build exits instantly on a missing file.

   </details>

3. <!-- q: exact id="a449e7c1" answer="0" -->
   After the async conversion, how many times per frame does the loop hand control back to the browser (`await asyncio.sleep(0)`)?

   <details><summary>Answer</summary>

   **Once**, every frame, after the flip — the single yield that keeps a browser tab responsive. Zero would freeze the tab; the desktop runs the same code unchanged.

   </details>

## Before moving on
<!-- bite: d394216f-f892-448d-902d-b06d431c07f6 -->

You're done when the web build on itch.io and the desktop build both play a full round — won or lost — and the source still passes every `test_*.py`.

**Next:** that's both games, in Pygame. [[game-development/31-getting-started|Getting Started]] in the core subject suggests what to build next, and [[game-development/libraries/index|Game Libraries]] builds the same two games in raylib, if you want to see how another tool does it.

## About this lesson
<!-- bite: b601dc7d-7a52-468b-bace-29cf9bfb8ecf -->

- **Not run by you yet:** the tests and both builds (pygbag web build and archive, PyInstaller desktop) were re-run in the 2026-12-12 run-queue session against the lesson code, and the desktop binary starts headless, but playing the web build and uploading to itch.io are still yours to do — the lesson stays in labs/README.md, "Labs not run yet", until then.
- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/31-shipping-market-maze|Canvas and Three.js 30]] — same assembled game, shipped by pygbag and PyInstaller instead of Vite.
- **Written:** 2026-12-12.
