---
id: 84e3c6b1-22f1-4bf1-9846-0a24f82cd660
---

# The Market as a Grid

**The market grid is a text file of 12 by 10 cells whose characters place the 63 stalls, five items, Ada, the goat and the exit.**

## Before you start
<!-- bite: 8df4ea52-953b-4fee-9e7a-950d0be5dcce -->

You have [[game-development/libraries/raylib/21-transforms-with-raymath|Transforms with raymath]]: vectors, turning, and parent transforms. Read [[game-development/07-tile-maps|Tile Maps]] in the core subject — a level as text, and why grid games keep the text.

After this lesson you will be able to:

- parse `market.txt` into stalls, items, Ada, the goat and the exit, refusing a ragged row;
- convert cells to world positions and back, at 2 m a cell;
- draw the whole market from the one file the other subjects also use.

## What the market grid is
<!-- bite: 4be8dfd2-df8f-49bb-a7af-f4d9c8c3705c -->

One hand-placed stall was a demo. The real market has 63 stalls, five shopping items, a goat and an exit — where does the game get them all?

## Terms used in this lesson
<!-- bite: 8c0cb4be-e7f0-47a3-8290-2c7edb3cac63 -->

1. **Cell**: A cell is one square of the map grid — 2 m by 2 m here. The map is 12 by 10 cells; the world it makes is 24 m by 20 m.
2. **World position**: A cell's world position is the centre of that square on the floor: cell (col, row) is at $(2 \cdot col + 1,\ 0,\ 2 \cdot row + 1)$ metres.
3. **Blocked**: A cell is blocked when nothing may stand there: a stall (`#`), or any cell outside the map. "Outside is blocked" is what keeps Ada and the goat on the map with no extra code.
4. **Ragged row**: A row whose length differs from the first row's. [[game-development/libraries/raylib/07-the-level-as-a-grid|Lesson 07]] refused those for Rooftop Runner; the market keeps the refusal, because a shifted row silently moves every stall after it.

## Where we stopped
<!-- bite: 08f784d3-5217-4858-9041-76e44cc583aa -->

One demo stall turning with its sign in the middle of the window. No market.

## Step 1: get the map, make the module
<!-- bite: 19d9bbe0-92a0-418a-84b9-9b2530a617c6 -->

Copy the shared map into the project folder (the same file the Canvas, Pygame and Godot subjects use — one market, four programs):

```bash
cp ../../game-development/data/market.txt .
```

(Adjust the path to wherever your vault checkout is; the rule is [[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]]'s: the file sits beside the exe, and the game opens it by its relative name.)

![The Market Maze map from above: 12 by 10 cells of 2 m, stalls in brown, five shopping-list items, Ada top-left, a goat, and the exit at the bottom](../../images/gd3-market-map.svg)

Make `market.h`:

```c
#ifndef MARKET_H
#define MARKET_H

#include <stdbool.h>
#include "space3d.h"

/* The market map: text into stalls, items and starts; cells to and from world positions.
   12 by 10 cells, each 2 m square: the same market.txt as the other subjects. */

#define MARKET_CELL 2.0f          /* metres per cell */
#define MARKET_MAX_COLS 64
#define MARKET_MAX_ROWS 64
#define MARKET_MAX_STALLS 512
#define MARKET_MAX_ITEMS 32
#define MARKET_MAX_GOATS 16

typedef struct {
    int col;
    int row;
} Cell;

typedef struct {
    Cell cell;
    char code;                    /* T, Y, O, R or F */
} MarketItem;

typedef struct {
    int cols;
    int rows;
    char grid[MARKET_MAX_ROWS][MARKET_MAX_COLS + 1];
    Cell stalls[MARKET_MAX_STALLS];
    int stall_count;
    MarketItem items[MARKET_MAX_ITEMS];
    int item_count;
    Cell ada;
    Cell goats[MARKET_MAX_GOATS];
    int goat_count;
    Cell exit_cell;
} Market;

/* Parse the map text. False (and nothing else to use) if a row is the wrong
   width or there is no P or E: the level-07 refusal, kept. */
bool market_parse(const char *text, Market *market);

/* The centre of a cell on the floor (y = 0), and the cell a floor position is in. */
Vec3 market_cell_to_world(Cell cell);
Cell market_world_to_cell(float x, float z);

/* Outside the map counts as blocked, so nothing walks off the edge. */
bool market_blocked(const Market *market, int col, int row);

/* What an item code is, for the HUD list in lesson 29. NULL for any other code. */
const char *market_item_name(char code);

#endif
```

## Step 1b: the implementation (`market.c`)
<!-- bite: 4ed084d4-0bfe-4f64-b51e-02b99eda8765 -->

Make `market.c`:

```c
#include <math.h>
#include <string.h>
#include "market.h"

bool market_parse(const char *text, Market *market) {
    memset(market, 0, sizeof *market);
    int col = 0, row = 0;
    int cols = -1;
    int have_ada = 0, have_exit = 0;
    const char *p = text;
    while (*p) {
        char ch = *p++;
        if (ch == '\r') continue;                    /* Windows line endings */
        if (ch == '\n') {
            if (col == 0) continue;                  /* blank lines at the edges */
            if (cols < 0) {
                cols = col;
                if (cols > MARKET_MAX_COLS) return false;
            } else if (col != cols) {
                return false;                        /* a ragged row: refuse, say nothing else */
            }
            market->grid[row][col] = '\0';
            row++;
            if (row >= MARKET_MAX_ROWS) return false;
            col = 0;
            continue;
        }
        if (col >= MARKET_MAX_COLS) return false;
        market->grid[row][col] = ch;
        Cell cell = {col, row};
        if (ch == '#') {
            if (market->stall_count >= MARKET_MAX_STALLS) return false;
            market->stalls[market->stall_count++] = cell;
        } else if (market_item_name(ch)) {
            if (market->item_count >= MARKET_MAX_ITEMS) return false;
            market->items[market->item_count].cell = cell;
            market->items[market->item_count].code = ch;
            market->item_count++;
        } else if (ch == 'P') {
            market->ada = cell;
            have_ada = 1;
        } else if (ch == 'G') {
            if (market->goat_count >= MARKET_MAX_GOATS) return false;
            market->goats[market->goat_count++] = cell;
        } else if (ch == 'E') {
            market->exit_cell = cell;
            have_exit = 1;
        }
        col++;
    }
    if (col > 0) {                                   /* last row, no trailing newline */
        if (cols < 0) cols = col;
        else if (col != cols) return false;
        market->grid[row][col] = '\0';
        row++;
    }
    if (cols < 0 || row == 0 || !have_ada || !have_exit) return false;
    market->cols = cols;
    market->rows = row;
    return true;
}

Vec3 market_cell_to_world(Cell cell) {
    return vec3_make(cell.col * MARKET_CELL + MARKET_CELL / 2.0f, 0.0f,
                     cell.row * MARKET_CELL + MARKET_CELL / 2.0f);
}

Cell market_world_to_cell(float x, float z) {
    Cell cell = {(int)floorf(x / MARKET_CELL), (int)floorf(z / MARKET_CELL)};
    return cell;
}

bool market_blocked(const Market *market, int col, int row) {
    if (row < 0 || row >= market->rows || col < 0 || col >= market->cols) return true;
    return market->grid[row][col] == '#';
}

const char *market_item_name(char code) {
    switch (code) {
        case 'T': return "tomatoes";
        case 'Y': return "yam";
        case 'O': return "onions";
        case 'R': return "rice";
        case 'F': return "fish";
        default: return NULL;
    }
}
```

Add `market.c` to `SOURCES`, `market.h` to `HEADERS`.

## Step 2: test it
<!-- bite: 4e5b2d05-eafa-4716-8f04-21c3b4fffc92 -->

Make `test_market.c` with the real map text embedded (so the test needs no file):

```c
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "market.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static int close3(Vec3 a, Vec3 b) {
    return fabsf(a.x - b.x) < 0.001f && fabsf(a.y - b.y) < 0.001f && fabsf(a.z - b.z) < 0.001f;
}

static const char *MARKET_TEXT =
    "############\n"
    "#P.....#..T#\n"
    "#.##.#.#.#.#\n"
    "#.##.#...#.#\n"
    "#....###.#.#\n"
    "#Y#.......O#\n"
    "#.#.##.##..#\n"
    "#...#R..#G.#\n"
    "#F#...#....#\n"
    "#####E######\n";

static const char *RAGGED_TEXT =
    "####\n"
    "#P.#\n"
    "#E#\n";

int main(void) {
    Market market;
    expect(market_parse(MARKET_TEXT, &market), "the real market parses");
    expect(market.cols == 12 && market.rows == 10, "12 by 10 cells");
    expect(market.stall_count == 63, "63 stalls");
    expect(market.item_count == 5, "5 shopping-list items");
    expect(market.ada.col == 1 && market.ada.row == 1, "Ada starts at cell (1, 1)");
    expect(market.goat_count == 1 && market.goats[0].col == 9 && market.goats[0].row == 7,
           "one goat at cell (9, 7)");
    expect(market.exit_cell.col == 5 && market.exit_cell.row == 9, "the exit is at cell (5, 9)");

    /* Item codes in map order: the lesson-29 list. */
    char codes[6] = {0};
    for (int i = 0; i < market.item_count; i++) codes[i] = market.items[i].code;
    expect(strcmp(codes, "TYORF") == 0, "items are T, Y, O, R, F in map order");
    expect(strcmp(market_item_name('T'), "tomatoes") == 0, "T is tomatoes");
    expect(market_item_name('P') == NULL, "P is not an item");

    /* Cells to and from world (2 m cells, centres half a cell in). */
    expect(close3(market_cell_to_world(market.ada), vec3_make(3.0f, 0.0f, 3.0f)),
           "Ada's cell centre is world (3, 0, 3)");
    expect(close3(market_cell_to_world(market.exit_cell), vec3_make(11.0f, 0.0f, 19.0f)),
           "the exit centre is world (11, 0, 19)");
    Cell tomato_cell = market.items[0].cell;
    expect(close3(market_cell_to_world(tomato_cell), vec3_make(21.0f, 0.0f, 3.0f)),
           "the tomatoes are at world (21, 0, 3)");
    Cell back = market_world_to_cell(7.9f, 4.1f);
    expect(back.col == 3 && back.row == 2, "world (7.9, 4.1) is cell (3, 2)");
    Cell neg = market_world_to_cell(-0.5f, 3.0f);
    expect(neg.col == -1 && neg.row == 1, "world (-0.5, 3) is cell (-1, 1), off the map");

    /* Blocked: stalls, and everything outside. */
    expect(market_blocked(&market, 0, 0), "a stall cell is blocked");
    expect(!market_blocked(&market, 1, 1), "Ada's cell is open");
    expect(market_blocked(&market, -1, 1) && market_blocked(&market, 12, 1)
           && market_blocked(&market, 1, -1) && market_blocked(&market, 1, 10),
           "outside the map is blocked on every side");

    /* The refusal: a ragged row is rejected whole (lesson 07's rule, kept). */
    Market bad;
    expect(!market_parse(RAGGED_TEXT, &bad), "a ragged row is refused");

    if (failures == 0) printf("all market tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_market.c market.c space3d.c -o test_market -lm
./test_market
```

**Done when** it prints `all market tests passed`, including the ragged-row refusal. (Yes, the first version of this test called a square map ragged and put the exit in the wrong column — the test caught the *test*, which is why the numbers are asserted, not eyeballed.)

## Step 3: build the market from the map
<!-- bite: 6566c63e-0120-4a6b-8675-bde2f50dc320 -->

Replace `main.c`'s demo. Everything is still a plain cube or sphere for now — models and light come next lesson.

```c
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "raylib.h"
#include "loop.h"
#include "market.h"
#include "space3d.h"

#define WIDTH 1280
#define HEIGHT 720

static const Color SKY = {186, 230, 253, 255};       /* pale blue */
static const Color STALL = {180, 83, 9, 255};         /* stall brown */
static const Color FLOOR = {243, 244, 246, 255};      /* pale floor */
static const Color ADA_COLOUR = {249, 115, 22, 255};  /* Ada orange */
static const Color GOAT = {107, 114, 128, 255};       /* goat grey, for now */
static const Color EXIT_COLOUR = {22, 163, 74, 255};  /* exit green */

/* The whole map file as text, or NULL (lesson 07's path rule: beside the exe). */
static const char *read_map_file(const char *path) {
    static char buffer[4096];
    FILE *file = fopen(path, "rb");
    if (!file) return NULL;
    size_t read = fread(buffer, 1, sizeof buffer - 1, file);
    fclose(file);
    buffer[read] = '\0';
    return buffer;
}

static Vector3 to_raylib(Vec3 v) {
    return (Vector3){v.x, v.y, v.z};
}

static Color item_colour(char code) {
    switch (code) {
        case 'T': return (Color){220, 38, 38, 255};
        case 'Y': return (Color){161, 98, 7, 255};
        case 'O': return (Color){168, 85, 247, 255};
        case 'R': return (Color){245, 245, 244, 255};
        case 'F': return (Color){56, 189, 248, 255};
        default: return WHITE;
    }
}

int main(void) {
    const char *text = read_map_file("market.txt");
    Market market;
    if (!text || !market_parse(text, &market)) {
        printf("could not load market.txt: keep it beside the exe, 12 wide, every row the same length\n");
        return 1;
    }

    InitWindow(WIDTH, HEIGHT, "Market Maze: the market");

    Camera3D camera = {0};
    camera.position = (Vector3){12.0f, 18.0f, 27.0f};  /* high, south of the market, looking north */
    camera.target = (Vector3){12.0f, 0.0f, 10.0f};
    camera.up = (Vector3){0.0f, 1.0f, 0.0f};
    camera.fovy = 60.0f;
    camera.projection = CAMERA_PERSPECTIVE;

    Loop loop;
    loop_init(&loop);

    while (!WindowShouldClose()) {
        /* Nothing moves yet: the loop only keeps the window honest. */
        (void)loop_advance(&loop, GetFrameTime());

        BeginDrawing();
        ClearBackground(SKY);
        BeginMode3D(camera);
        DrawPlane((Vector3){12.0f, 0.0f, 10.0f}, (Vector2){24.0f, 20.0f}, FLOOR);
        for (int i = 0; i < market.stall_count; i++) {
            Vector3 centre = to_raylib(market_cell_to_world(market.stalls[i]));
            centre.y = 0.9f;
            DrawCubeV(centre, (Vector3){1.8f, 1.8f, 1.8f}, STALL);
        }
        for (int i = 0; i < market.item_count; i++) {
            Vector3 centre = to_raylib(market_cell_to_world(market.items[i].cell));
            centre.y = 0.5f;
            DrawSphere(centre, 0.3f, item_colour(market.items[i].code));
        }
        Vec3 ada_pos = market_cell_to_world(market.ada);
        DrawCubeV((Vector3){ada_pos.x, 0.6f, ada_pos.z}, (Vector3){0.6f, 1.2f, 0.6f}, ADA_COLOUR);
        Vec3 goat_pos = market_cell_to_world(market.goats[0]);
        DrawCubeV((Vector3){goat_pos.x, 0.35f, goat_pos.z}, (Vector3){0.7f, 0.7f, 0.9f}, GOAT);
        Vec3 exit_pos = market_cell_to_world(market.exit_cell);
        DrawCubeV((Vector3){exit_pos.x, 0.05f, exit_pos.z}, (Vector3){1.8f, 0.1f, 1.8f}, EXIT_COLOUR);
        EndMode3D();
        EndDrawing();
    }

    CloseWindow();
    return 0;
}
```

**Done when** the whole market is on screen from above — 63 stalls, five coloured items, Ada top-left, the goat, and the green exit pad on the bottom row — built from `market.txt` alone. Delete the file and rerun to see the refusal message; that is [[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]]'s path rule, still true.

## Your project so far
<!-- bite: a24784a9-9267-4409-9223-7dc1f8861782 -->

```text
market-maze-raylib/
├── Makefile          ← market.c joined SOURCES
├── main.c            ← the market drawn from market.txt, from above
├── market.h, market.c
├── market.txt        ← the shared map, beside the exe
└── test_market.c
```

## Common pitfalls
<!-- bite: 1bee7d07-765a-488d-b582-bf32a39b0c15 -->

1. **Cell corners, not centres.** `cell.col * 2` is the cell's edge; actors stand at the centre, half a cell in. Ada at (2, 0, 2) instead of (3, 0, 3) is standing in a wall corner.
2. **Truncating negative world positions.** `(int)(-0.5f / 2.0f)` is 0, not −1 — C truncates towards zero. `floorf` is what makes off-the-map cells come out negative, and `market_blocked` expects that.
3. **Forgetting the file beside the exe.** `market.txt` opens relative to where you *launch* the game from. Downloaded to a different folder, the refusal prints and nothing draws.
4. **Expecting the second row to set the width.** The first row's length is the width; every later row must match it or the parse refuses the whole map.

## Check your understanding
<!-- bite: 92a7353d-28f0-492a-a056-74212de96ed4 -->

1. <!-- q: exact id="55189912" answer="63" -->
   How many stalls does `market.txt` contain?

   <details><summary>Answer</summary>

   **63** cells hold `#` — asserted by `test_market.c`, and the same 63 the other subjects draw.

   </details>

2. <!-- q: mcq id="5fa8621e" -->
   Ada starts at cell (1, 1). Where in the world does she stand?

   - [ ] (2, 0, 2) — the cell's corner
   - [x] (3, 0, 3) — the cell's centre, half a 2 m cell in on each axis
   - [ ] (1, 0, 1) — the cell numbers used as metres

   <details><summary>Answer</summary>

   $1 \times 2 + 1 = 3$ on both axes. Actors stand at centres so a radius around them stays inside their own cell.

   </details>

3. <!-- q: exact id="de897014" answer="24" -->
   The market is 12 cells wide at 2 m a cell. How wide is it in the world, in metres?

   <details><summary>Answer</summary>

   $12 \times 2 = \mathbf{24}$ m (and 20 m the other way) — which is why the floor plane is drawn 24 by 20, centred at (12, 0, 10).

   </details>

## Before moving on
<!-- bite: 5248224d-154b-4300-8c07-e8e789b48fb0 -->

You're done when the market from the picture is on your screen, built by the file alone.

**Next:** [[game-development/libraries/raylib/23-models-materials-and-lights|Models, Materials and Lights]] — flat cubes today; a sun, shaded faces and shadows next.

## About this lesson
<!-- bite: cbd9850a-c215-4d68-bf22-8eda85726c36 -->

- **Not run yet:** the test and the game are yours to run (`gcc ... test_market.c`, then `make && ./market-maze` with `market.txt` beside the exe). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** every count and conversion is asserted by `test_market.c`; the same numbers are asserted for the shared pictures in `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-12.
