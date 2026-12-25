---
id: de422dab-70bb-4138-86bd-2d2da245efa2
---

# The Level as a Grid

**A tile map is a level written as rows of text: one character per tile, `#` for solid rooftop, `.` for empty sky.**

## Before you start
<!-- bite: 5f6fc389-f7d9-445a-9f8e-8f20f5d5bfa9 -->

You have [[game-development/libraries/raylib/06-running-and-gravity|Running and Gravity]]: Ada runs, jumps and lands on a flat floor at $y = 288$. Read [[game-development/07-tile-maps|Tile Maps]], which explains the grid, the pixel-to-tile maths, and why the sides of the map behave as walls.

After this lesson you will be able to:

- download the level file into the project and load it with `fopen`;
- parse it into a `Level` and look tiles up by tile or pixel coordinates;
- draw every rooftop tile and the puff-puff from the text, with no coordinates written by hand.

## What a tile map is
<!-- bite: 4f9e2312-365b-44e1-9164-7d374ee0a59c -->

How do you write a level down? Ada runs over a flat line at $y = 288$. The real level is 40 tiles wide and 11 tall, with rooftops, gaps, puff-puff to collect, a goat, a flag and her starting point — all in one text file you can edit in any editor. Now we load it, answers questions about it, and draws it. Colliding with it is [[game-development/libraries/raylib/08-collisions-1|lesson 08]]–[[game-development/libraries/raylib/09-collisions-2|lesson 09]].

## Terms used in this lesson
<!-- bite: cb8ee330-2956-46e7-9eec-6edd43a3ad41 -->

1. **Tile**: A tile is one square cell of the grid, 32 × 32 pixels in this game. The window is $640 / 32 = 20$ tiles across and $352 / 32 = 11$ down, which is why the window height is 352 and not a rounder number.
2. **Grid coordinates**: Grid coordinates (`tx`, `ty`) count tiles from the top-left: tile $(0, 0)$ is the first character of the first row, and its pixels span $x = 0$ to $31$, $y = 0$ to $31$.
3. **Solid**: A tile is solid if Ada cannot pass through it. In this level: exactly the `#` tiles — and, by the rules in `level_tile_at`, the columns outside the left and right edges of the map.

## Where we stopped
<!-- bite: 6da1e275-e83d-473b-8925-7468c1876411 -->

Ada runs and jumps on a flat floor line at $y = 288$, drawn as one brown strip across the bottom.

## Step 1: get the level
<!-- bite: 935812ba-4e2b-4857-abc8-fd058ea8d8e9 -->

From the project folder:

```bash
mkdir levels
curl -o levels/level1.txt https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/level1.txt
```

(On Windows the same `curl` works in Windows Terminal and modern PowerShell; in an old PowerShell without it, open the link in a browser and Save-as `levels\level1.txt`.)

The file is 11 rows of 40 characters. `#` is rooftop, `.` is sky, `*` is puff-puff, `P` is Ada's start, `G` is a goat's home, `F` is the flag:

![Level 1 as a 40 by 11 grid of 32 px tiles, with rooftops, puff-puff, a goat, the flag and Ada's start; pixel (100, 200) is in tile (3, 6)](../../images/gd-level-grid.svg)

Look at the bottom three rows: rooftops with two gaps. Ada will fall through those gaps in [[game-development/libraries/raylib/08-collisions-1|lesson 08]]. Until then she is still held up by the flat floor — she will visually sink 32 px into the top rooftop row, and [[game-development/libraries/raylib/08-collisions-1|lesson 08]] is exactly the fix.

## Step 2: the module
<!-- bite: 653db1aa-698a-4946-a914-a4dcdc8e3d69 -->

Make `level.h`:

```c
#ifndef LEVEL_H
#define LEVEL_H

#include <stdbool.h>

/* The level is a grid of 32-pixel tiles, written as text. */

#define TILE 32
#define LEVEL_MAX_COLS 64
#define LEVEL_MAX_ROWS 32

typedef struct {
    char rows[LEVEL_MAX_ROWS][LEVEL_MAX_COLS + 1];
    int cols;
    int height;
} Level;

bool level_parse(Level *level, const char *text);
bool level_load(Level *level, const char *path);
int level_to_tile(float px);
char level_tile_at(const Level *level, int tx, int ty);
bool level_is_solid(const Level *level, int tx, int ty);
/* Copy every tile of one kind into txs[]/tys[] (at most max), return the count. */
int level_find_tiles(const Level *level, char kind, int *txs, int *tys, int max);

#endif
```

## Step 2: the implementation (`level.c`)
<!-- bite: 94a45654-0531-4f68-93fa-c39c439a5b15 -->

`level.c` is the grid itself: parse text into rows, then answer tile and pixel questions about it with the outside-the-map rules built in.

```c
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "level.h"

bool level_parse(Level *level, const char *text) {
    level->cols = 0;
    level->height = 0;
    const char *p = text;
    while (*p != '\0') {
        const char *end = strchr(p, '\n');
        int len = end ? (int)(end - p) : (int)strlen(p);
        while (len > 0 && (p[len - 1] == '\r' || p[len - 1] == ' ')) len--;
        if (len == 0) {                 /* a blank line (or the file's last newline) */
            if (end) p = end + 1;
            continue;
        }
        if (len > LEVEL_MAX_COLS || level->height >= LEVEL_MAX_ROWS) {
            fprintf(stderr, "level is too big for this game\n");
            return false;
        }
        if (level->height == 0) {
            level->cols = len;
        } else if (len != level->cols) {
            fprintf(stderr, "every row needs %d tiles, one has %d\n",
                    level->cols, len);
            return false;
        }
        memcpy(level->rows[level->height], p, (size_t)len);
        level->rows[level->height][len] = '\0';
        level->height++;
        p = end ? end + 1 : p + len;
    }
    return level->height > 0;
}

bool level_load(Level *level, const char *path) {
    FILE *file = fopen(path, "rb");
    if (!file) {
        fprintf(stderr, "could not open %s\n", path);
        return false;
    }
    static char text[16384];
    size_t read = fread(text, 1, sizeof text - 1, file);
    fclose(file);
    text[read] = '\0';
    return level_parse(level, text);
}

/* Which tile a pixel coordinate falls in. floorf rounds down, including for
   negative pixels, which is what the walls rely on: a plain (int) cast of
   -1.0f / 32 would truncate toward zero and give tile 0. */
int level_to_tile(float px) {
    return (int)floorf(px / TILE);
}

char level_tile_at(const Level *level, int tx, int ty) {
    if (tx < 0 || tx >= level->cols) return '#';    /* the sides are walls */
    if (ty < 0) return '.';                          /* sky above the map */
    if (ty >= level->height) return '.';             /* a drop below it */
    return level->rows[ty][tx];
}

bool level_is_solid(const Level *level, int tx, int ty) {
    return level_tile_at(level, tx, ty) == '#';
}

int level_find_tiles(const Level *level, char kind, int *txs, int *tys, int max) {
    int found = 0;
    for (int ty = 0; ty < level->height; ty++) {
        for (int tx = 0; tx < level->cols; tx++) {
            if (level->rows[ty][tx] == kind && found < max) {
                txs[found] = tx;
                tys[found] = ty;
                found++;
            }
        }
    }
    return found;
}
```

Three rules to notice, because [[game-development/libraries/raylib/08-collisions-1|lesson 08]]–[[game-development/libraries/raylib/09-collisions-2|lesson 09]] lean on all of them:

- **Rows first:** `rows[ty][tx]`. Swapping them is the classic tile-map bug; everything still "works" and the level comes out transposed.
- **Outside is defined, not an error:** left and right of the map are walls (`"#"`), above the map is sky, below it is a drop (`"."`). Ada can never leave the level sideways, and pits are lethal by falling out of the world, not by hitting an exception.
- **Ragged rows are refused at load.** A row one character short fails loudly here, at startup, instead of silently shifting every tile after it. Trimming `\r` and spaces off each row's end also eats the carriage return a level saved with Windows line endings carries.

`level_load` reads the whole file into a buffer and hands it to `level_parse`, which is why the test in Step 4 can parse a string literal with no file at all. Splitting load from parse is the C version of the same trick.

## Step 3: draw the level
<!-- bite: d289d26c-633e-4bde-b41b-f6b53748f875 -->

In `main.c`, add `#include "level.h"`, a `PUFF` colour next to the others, and load the level once at the top of `main`, before the window opens:

```c
static const Color PUFF = {250, 204, 21, 255};    /* puff-puff yellow */
```

```c
    Level level;
    if (!level_load(&level, "levels/level1.txt")) return 1;

    InitWindow(WIDTH, HEIGHT, "Rooftop Runner");
```

(`level_load` already printed why it failed, so `main` just exits. The path is relative to wherever you launch the game from — run it from the project folder, as `make && ./rooftop-runner` does, or the load fails with "could not open".)

Then replace the rooftop-strip drawing with the tiles. A small helper above `main` draws the level, and the frame loop calls it where the strip was:

```c
static void draw_level(const Level *level) {
    for (int ty = 0; ty < level->height; ty++) {
        for (int tx = 0; tx < level->cols; tx++) {
            if (level_is_solid(level, tx, ty)) {
                DrawRectangle(tx * TILE, ty * TILE, TILE, TILE, ROOF);
            }
        }
    }
    int txs[128], tys[128];
    int puff = level_find_tiles(level, '*', txs, tys, 128);
    for (int i = 0; i < puff; i++) {
        DrawRectangle(txs[i] * TILE + 8, tys[i] * TILE + 8, 16, 16, PUFF);
    }
}
```

```c
        ClearBackground(SKY);
        draw_level(&level);
        DrawRectangle((int)lroundf(ada.x), (int)lroundf(ada.y), ada.w, ada.h, ADA);
```

The puff-puff is inset 8 px in its tile so it reads as a collectable, not a tile. The Makefile recipe gains `level.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c -o rooftop-runner $(LIBS)
```

**Done when** the window shows the left half of level 1 — 20 of its 40 columns, since the window is 20 tiles wide and the camera does not exist yet: rooftops with two gaps, floating platforms, and yellow puff-puff squares on them. Ada still floats on her old flat floor line, sunk into the rooftops; collisions come in [[game-development/libraries/raylib/08-collisions-1|lesson 08]].

## Step 4: test it
<!-- bite: d6c2bf63-2ca9-4966-810b-e65706609cde -->

Make `test_level.c` with a small fixture level in the test (so the test needs no file):

```c
#include <stdio.h>
#include "level.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static const char *FIXTURE = "..*..\n#*..*\n#####";

int main(void) {
    Level level;
    expect(level_parse(&level, FIXTURE), "the fixture parses");
    expect(level.cols == 5 && level.height == 3, "the fixture is 5 by 3");

    expect(level_to_tile(100.0f) == 3, "tile of pixel 100 is 3");
    expect(level_to_tile(0.0f) == 0, "tile of pixel 0 is 0");
    expect(level_to_tile(-1.0f) == -1, "tile of pixel -1 is -1 (floor, not truncation)");

    expect(level_tile_at(&level, -1, 1) == '#', "left of the map is a wall");
    expect(level_tile_at(&level, 99, 1) == '#', "right of the map is a wall");
    expect(level_tile_at(&level, 2, -1) == '.', "above the map is sky");
    expect(level_tile_at(&level, 2, 99) == '.', "below the map is a drop");
    expect(level_is_solid(&level, 0, 2), "a # tile is solid");
    expect(!level_is_solid(&level, 0, 0), "a . tile is not solid");

    int txs[8], tys[8];
    int found = level_find_tiles(&level, '*', txs, tys, 8);
    expect(found == 3, "three puff-puff in the fixture");
    expect(found == 3 && txs[0] == 2 && tys[0] == 0
           && txs[1] == 1 && tys[1] == 1 && txs[2] == 4 && tys[2] == 1,
           "puff-puff at (2,0), (1,1), (4,1)");

    Level ragged;
    expect(!level_parse(&ragged, "####\n##"), "ragged rows are refused");

    if (failures == 0) printf("all level tests passed\n");
    return failures != 0;
}
```

Compile and run it in the project folder, and also check the real file loads. The ragged-row check prints its refusal line (`every row needs 4 tiles, one has 2`) to `stderr` on purpose — that line is the loud failure working, and the test still passes:

```bash
gcc -Wall -Wextra -std=c99 test_level.c level.c -o test_level -lm
./test_level
```

For the real level, run the game: if `levels/level1.txt` is missing or ragged it exits at once with the reason printed, and if it opens you are looking at the loaded grid.

**Done when** the test prints `all level tests passed` and the game shows the left half of level 1.

## Your project so far
<!-- bite: f2e4da81-61b9-4af0-b0c2-26a36557931b -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── version.c         ← prints raylib's version: the install works (lesson 01)
├── Makefile          ← builds main.c, loop.c, input.c, player.c and level.c
├── main.c            ← the frame loop: poll, fixed steps, draw the level and ada
├── loop.h, loop.c
├── input.h, input.c
├── player.h, player.c
├── level.h           ← TILE, the Level struct, the grid questions
├── level.c           ← load, parse, look tiles up by tile or pixel
└── test_loop.c, test_input.c, test_player.c, test_level.c
```

The level is on screen but Ada still falls through it (well — onto her old flat line, through the tiles). Colliding with the grid is the next lesson.

## Common pitfalls
<!-- bite: 78027e46-8a5e-429f-8ada-4950339bf0d1 -->

1. **`rows[tx][ty]`.** Rows come first: `rows[ty][tx]`. The transposed version compiles, runs, and draws a level nobody designed.
2. **Pixels where tiles belong.** `level_tile_at(level, x, y)` with pixel coordinates instead of `level_to_tile(x)` first returns answers for the wrong cells, worst near the right edge where the outside-wall rule kicks in 32× too early.
3. **Truncating negative pixels to tiles.** `(int)(px / TILE)` rounds toward zero, so pixel $-1$ lands in tile 0 instead of tile $-1$ — and the side walls leak. `floorf` rounds down, which is what "which tile is this pixel in" means.
4. **Paths relative to wherever you launched from.** `"levels/level1.txt"` breaks when you run the game from another folder. Run it from the project folder (the lessons always do); anchoring a path to the program's own location is a shipping concern, [[game-development/libraries/raylib/19-shipping-rooftop-runner|lesson 19]].

## Check your understanding
<!-- bite: eef597c3-82a2-4ee3-bf1b-d28e443b839b -->

1. <!-- q: exact id="72574c66" answer="3" -->
   A level tile is 32 px. Which tile does pixel $x = 100$ fall in?

   <details><summary>Answer</summary>

   $100 / 32 = 3.125$, rounded down: tile **3** (pixels 96 to 127). This is `level_to_tile(100.0f)`.

   </details>

2. <!-- q: exact id="44089133" answer="-1" -->
   In C, `(int)(-1.0f / 32)` truncates toward zero. What does `(int)floorf(-1.0f / 32)` give instead, and which one is the tile pixel $-1$ actually lies in?

   <details><summary>Answer</summary>

   **-1**. Pixel $-1$ sits just left of tile 0, in the tile spanning pixels $-32$ to $-1$ — tile $-1$. Flooring rounds down to it; truncation gives 0, which would put a pixel left of the map inside the map's first column and break the side walls.

   </details>

3. <!-- q: open id="bdd48b2b" -->
   `level_tile_at` returns `'#'` outside the left and right edges but `'.'` above and below. Why the difference? What would break if the sides returned `'.'` too?

   <details><summary>Answer</summary>

   Model answer: the sides are walls so Ada can never leave the level sideways — with `'.'` there, she could run off either end of the map into empty space. Above the map is open sky she may jump into, and below it is a drop she may fall into (pits are lethal by falling out of the world). The outside answers are game rules, not errors, which is why they are defined in the lookup instead of crashing.

   </details>

## Before moving on
<!-- bite: a78f2123-2a2f-42f8-9fed-08036d04ee0b -->

You're done when `./test_level` passes, the game draws the left half of level 1 with its puff-puff, and you can say which tile pixel (100, 200) is in ((3, 6)) and why the sides of the map are walls.

**Next:** [[game-development/libraries/raylib/08-collisions-1|Collisions 1: Boxes That Overlap]]. The tiles are drawn; now Ada collides with them instead of sinking through.

## About this lesson
<!-- bite: cc8c7cea-e62a-474e-a681-2c87c0086ff8 -->

- **Not run yet:** the game hasn't been run by you, so the drawn level is what the code should show, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]]. Read [[game-development/07-tile-maps|the core lesson]] alongside it.
- **Written:** 2026-12-12.
