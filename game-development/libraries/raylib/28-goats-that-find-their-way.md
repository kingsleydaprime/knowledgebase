---
id: a4e5f382-65d0-4585-91cf-67109da12026
---

# Goats That Find Their Way

**Pathfinding is searching the market's grid for the shortest walkable route, here with A\*, so the goat goes round stalls instead of into them.**

## Before you start
<!-- bite: 184104c5-24ea-4513-b480-aaa32da373b1 -->

You have [[game-development/libraries/raylib/27-crates-with-your-own-physics|Crates with Your Own Physics]]: moving things simulated by hand. Read [[game-development/27-game-ai-1-pathfinding|Game AI 1: Pathfinding]] in the core subject — grids, the heuristic, and why A* settles cells in a useful order.

After this lesson you will be able to:

- run A* on the market grid in `astar3d.c`, with the tie-break written out;
- follow a path cell-centre to cell-centre at 2.5 m/s;
- re-plan twice a second as Ada moves, and say what the expansion count measures.

## What pathfinding is
<!-- bite: 3ae56ca1-6a34-4b60-9c7d-72363be1edd8 -->

The goat is a grey box at cell (9, 7). Ada is at (1, 1), behind 63 stalls. How does the goat get to her without walking into furniture?

## Terms used in this lesson
<!-- bite: bc8611d2-efda-414c-bd87-7f00fc364598 -->

1. **Grid pathfinding**: Pathfinding on the market's cells: nodes are open cells, edges join neighbours (up/down/left/right, cost 1 each). A route is a list of cells from start to goal.
2. **Heuristic (h)**: The heuristic is the guess of cost-to-go: Manhattan distance $|x_1 - x_2| + |y_1 - y_2|$, which never overestimates here (every step costs 1 and moves one axis at most), so A* stays optimal.
3. **f = g + h**: A* settles the open cell with the smallest *f* — cost so far (*g*) plus guess (*h*) — first. Cells are expanded in roughly goal-ward order, so the search usually settles a corridor, not the whole map.
4. **Expanded**: Expanded counts the cells A* settled (popped from open, finalised) before reaching the goal. It's the search's effort meter: 30 of 57 open cells for the goat's route, with the tie-break pinned.

## Where we stopped
<!-- bite: b0d545fe-2afb-4314-aa2f-3b7c1a9b876a -->

Ada walks, collides and shoves crates. The goat stands at (9, 7) forever, a grey box.

## Step 1: A* on the grid
<!-- bite: 3007ccce-3065-4b9b-8f25-857e10e5b967 -->

Make `astar3d.h`:

```c
#ifndef ASTAR3D_H
#define ASTAR3D_H

#include <stdbool.h>
#include "market.h"

/* A* on the market grid: the cheapest route from start to goal, cell by cell.
   The grid is tiny (120 cells), so the open list is a plain scan for the best cell --
   no heap needed, and the tie-break (f, then g, then col, then row) is written out where
   you can see it, which is also what makes the expansion count reproducible in the test. */

#define ASTAR_MAX_CELLS (MARKET_MAX_COLS * MARKET_MAX_ROWS)

typedef struct {
    Cell cells[ASTAR_MAX_CELLS];  /* start first, goal last */
    int length;                   /* number of cells in the path */
    int expanded;                 /* cells settled before the goal was reached */
} Path;

/* Find a path, or false (path->length 0) if the goal is walled off. */
bool astar_find(const Market *market, Cell start, Cell goal, Path *path);

#endif
```

## Step 1b: the implementation (`astar3d.c`)
<!-- bite: 476fba45-ae24-4def-b98f-ce7ed7159c84 -->

Make `astar3d.c`. On a 120-cell grid the "open list" is a scan for the best cell — no heap, and the tie-break is a visible comparison instead of a heap's accident:

```c
#include <string.h>
#include "astar3d.h"

#define INF_COST 1000000

static int manhattan(Cell a, Cell b) {
    int dx = a.col >= b.col ? a.col - b.col : b.col - a.col;
    int dy = a.row >= b.row ? a.row - b.row : b.row - a.row;
    return dx + dy;
}

static int index_of(const Market *market, Cell cell) {
    return cell.row * market->cols + cell.col;
}

bool astar_find(const Market *market, Cell start, Cell goal, Path *path) {
    int n = market->cols * market->rows;
    path->length = 0;
    path->expanded = 0;
    if (market_blocked(market, start.col, start.row) || market_blocked(market, goal.col, goal.row)) {
        return false;
    }

    /* Static scratch: this runs at most twice a second, never re-entrantly. */
    static int g_score[ASTAR_MAX_CELLS];
    static int came_from[ASTAR_MAX_CELLS];
    static unsigned char in_open[ASTAR_MAX_CELLS];
    static unsigned char closed[ASTAR_MAX_CELLS];
    for (int i = 0; i < n; i++) {
        g_score[i] = INF_COST;
        came_from[i] = -1;
        in_open[i] = 0;
        closed[i] = 0;
    }

    int start_i = index_of(market, start);
    g_score[start_i] = 0;
    in_open[start_i] = 1;

    static const int STEP_COL[4] = {1, -1, 0, 0};
    static const int STEP_ROW[4] = {0, 0, 1, -1};

    while (1) {
        /* The open cell with the smallest (f, g, col, row). -1 when the open list is empty. */
        int best = -1;
        for (int row = 0; row < market->rows; row++) {
            for (int col = 0; col < market->cols; col++) {
                int i = row * market->cols + col;
                if (!in_open[i] || closed[i]) continue;
                if (best < 0) {
                    best = i;
                    continue;
                }
                Cell cand = {col, row};
                Cell cur = {best % market->cols, best / market->cols};
                int f_cand = g_score[i] + manhattan(cand, goal);
                int f_cur = g_score[best] + manhattan(cur, goal);
                if (f_cand < f_cur
                    || (f_cand == f_cur && g_score[i] < g_score[best])
                    || (f_cand == f_cur && g_score[i] == g_score[best]
                        && (col < cur.col || (col == cur.col && row < cur.row)))) {
                    best = i;
                }
            }
        }
        if (best < 0) return false;                    /* open list empty: walled off */

        in_open[best] = 0;
        closed[best] = 1;
        path->expanded++;

        Cell cur = {best % market->cols, best / market->cols};
        if (cur.col == goal.col && cur.row == goal.row) {
            /* Walk the came-from chain backwards, then reverse it into the path. */
            int length = 0;
            for (int i = best; i >= 0; i = came_from[i]) length++;
            path->length = length;
            int at = length - 1;
            for (int i = best; i >= 0; i = came_from[i]) {
                path->cells[at--] = (Cell){i % market->cols, i / market->cols};
            }
            return true;
        }

        for (int s = 0; s < 4; s++) {
            Cell next = {cur.col + STEP_COL[s], cur.row + STEP_ROW[s]};
            if (market_blocked(market, next.col, next.row)) continue;
            int ni = index_of(market, next);
            if (closed[ni]) continue;
            int tentative = g_score[best] + 1;
            if (tentative < g_score[ni]) {
                g_score[ni] = tentative;
                came_from[ni] = best;
                in_open[ni] = 1;
            }
        }
    }
}
```

![The goat's route back to Ada: 14 steps, 30 cells settled, the stalls forcing the bends](../../images/gd3-market-path.svg)

Add both files to the Makefile. Two design notes worth stealing: the scratch arrays are `static` inside the function (this runs twice a second from one goat; document the assumption where you make it), and a blocked start or goal is a clean `false`, not a crash — [[game-development/libraries/raylib/29-the-shopping-list-and-the-clock|lesson 29]] will ask for paths to cells that may not always be sensible.

## Step 2: test it
<!-- bite: a88e71f2-d8bf-4ca0-9a1b-53c17c6d5297 -->

Make `test_astar3d.c`. Besides the counts, it checks the path really is a walk — endpoints right, every step one cell straight — because a path with the right length and a teleport in the middle is a bug the count can't see:

```c
#include <stdio.h>
#include "astar3d.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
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

/* A path is honest when it starts and ends right and every step is one cell straight. */
static int path_is_walk(const Path *path, Cell start, Cell goal) {
    if (path->length == 0) return 0;
    if (path->cells[0].col != start.col || path->cells[0].row != start.row) return 0;
    Cell last = path->cells[path->length - 1];
    if (last.col != goal.col || last.row != goal.row) return 0;
    for (int i = 1; i < path->length; i++) {
        int dc = path->cells[i].col - path->cells[i - 1].col;
        int dr = path->cells[i].row - path->cells[i - 1].row;
        if (dc < 0) dc = -dc;
        if (dr < 0) dr = -dr;
        if (dc + dr != 1) return 0;
    }
    return 1;
}

int main(void) {
    Market market;
    expect(market_parse(MARKET_TEXT, &market), "the real market parses");
    Path path;

    /* Goat (9,7) to Ada (1,1): Manhattan distance is |9-1| + |7-1| = 14, and the
       stalls do not force a detour, so the shortest path has 14 steps. */
    Cell goat = market.goats[0];
    expect(astar_find(&market, goat, market.ada, &path), "the goat can reach Ada");
    expect(path_is_walk(&path, goat, market.ada), "the path is a walk from the goat to Ada");
    expect(path.length - 1 == 14, "goat to Ada is 14 steps");
    expect(path.expanded == 30, "30 cells settled before the goal (the tie-break is pinned)");

    /* Ada to the tomatoes (10,1): 13 steps around the stalls. */
    Cell tomato = market.items[0].cell;
    expect(astar_find(&market, market.ada, tomato, &path), "Ada can reach the tomatoes");
    expect(path_is_walk(&path, market.ada, tomato), "the path is a walk to the tomatoes");
    expect(path.length - 1 == 13, "Ada to tomatoes is 13 steps");

    /* A walled-off goal: no path, length 0, no crash. */
    Cell wall = {0, 0};
    expect(!astar_find(&market, market.ada, wall, &path) && path.length == 0,
           "a stall cell as goal finds nothing");

    /* Already there: a one-cell path. */
    expect(astar_find(&market, market.ada, market.ada, &path) && path.length == 1,
           "start equals goal is a one-cell path");

    if (failures == 0) printf("all astar3d tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_astar3d.c astar3d.c market.c space3d.c -o test_astar3d -lm
./test_astar3d
```

**Done when** it prints `all astar3d tests passed`: 14 steps goat-to-Ada (the Manhattan distance, so no detour was forced), **30 cells expanded** — the same count the core subject's Python checker computes, because the tie-break (f, then g, then col, then row) is the same. A different tie-break finds the same 14-step path and settles a different number of cells; pinning the tie-break is what makes the count a testable number instead of a vibe.

## Step 3: the goat follows, re-planning twice a second
<!-- bite: 20a4fbca-bf66-45d6-8ebf-c0fe3885d006 -->

In `main.c`: `#include "astar3d.h"`, a goat model with the lit models, and the follower state:

```c
    Model goat_model = lit_model(GenMeshCube(0.7f, 0.5f, 1.0f), GOAT, light_shader);

    /* The goat: follows an A* path to Ada's cell, re-planned twice a second. */
    Vec3 goat_pos = market_cell_to_world(market.goats[0]);
    float goat_yaw = 0.0f;
    Path goat_path;
    goat_path.length = 0;
    int goat_wp = 0;                                   /* waypoint index in goat_path */
    float goat_replan = 0.5f;                          /* re-plan on the first step */
```

In the step, after the crates: re-plan to Ada's current cell every 0.5 s, otherwise walk towards the current waypoint centre at 2.5 m/s (cell-centre to cell-centre — segments between adjacent centres never clip a stall corner, because both cells are open):

```c
            /* The goat: re-plan to Ada's cell twice a second, walk cell centre to cell centre at 2.5 m/s. */
            goat_replan += (float)LOOP_DT;
            if (goat_replan >= 0.5f) {
                goat_replan = 0.0f;
                Cell from = market_world_to_cell(goat_pos.x, goat_pos.z);
                Cell to = market_world_to_cell(ada_pos.x, ada_pos.z);
                if (astar_find(&market, from, to, &goat_path)) goat_wp = 1;
            }
            if (goat_wp < goat_path.length) {
                Vec3 target = market_cell_to_world(goat_path.cells[goat_wp]);
                float dx = target.x - goat_pos.x;
                float dz = target.z - goat_pos.z;
                float dist = sqrtf(dx * dx + dz * dz);
                float step = 2.5f * (float)LOOP_DT;
                if (dist < step) {
                    goat_pos.x = target.x;
                    goat_pos.z = target.z;
                    goat_wp++;
                } else if (dist > 0.0f) {
                    goat_pos.x += dx / dist * step;
                    goat_pos.z += dz / dist * step;
                    goat_yaw = controller_facing_yaw(vec3_make(dx / dist, 0.0f, dz / dist));
                }
            }
```

Draw the goat turned to its walk direction, head forward by [[game-development/libraries/raylib/21-transforms-with-raymath|lesson 21]]'s sum, blob shadow underneath (replacing the grey cube):

```c
        draw_blob(goat_pos.x, goat_pos.z, 0.55f);
        DrawModelEx(goat_model, (Vector3){goat_pos.x, 0.25f, goat_pos.z}, (Vector3){0.0f, 1.0f, 0.0f},
                    goat_yaw, (Vector3){1.0f, 1.0f, 1.0f}, WHITE);
        Vec3 goat_head = vec3_to_world(vec3_make(0.0f, 0.62f, -0.6f), goat_pos, goat_yaw, 1.0f);
        DrawCubeV(to_raylib(goat_head), (Vector3){0.35f, 0.35f, 0.35f}, GOAT);
```

Add `UnloadModel(goat_model);` at the end.

**Done when** the goat sets off from (9, 7), turns the market's corners without clipping stalls, and re-routes when you dodge: run Ada around a stall and the goat bends its path at the next re-plan, at most half a second stale. At 2.5 m/s it covers the 14-step, 28 m route in 11.2 seconds if Ada stands still — walk away and you'll watch it do considerably better than that.

## Your project so far
<!-- bite: 6f8ec2ac-5c4b-4e42-9b69-ff01f916bb7e -->

```text
market-maze-raylib/
├── Makefile          ← astar3d.c joined SOURCES
├── main.c            ← the goat follows A* paths to Ada, re-planned 2×/s
├── astar3d.h, astar3d.c
└── test_astar3d.c
```

## Common pitfalls
<!-- bite: 45cbcdbd-c9cd-4f8b-94b2-3b7896b884bc -->

1. **Following stale routes.** Re-plan once and Ada can kite the goat into a dead end it then walks to faithfully. The 0.5 s re-plan is the fix; the cost is 30-ish cell scans twice a second.
2. **Waypoint 0 trouble.** `goat_path.cells[0]` is the goat's own cell at plan time — start following at index 1, or the goat walks to where it already stands and wastes a beat each re-plan.
3. **Snapping past the waypoint.** Moving the full step without the `dist < step` case overshoots the centre and oscillates around it. Snap-and-advance is the whole arrival behaviour at this speed.
4. **Heuristic that lies.** Manhattan is admissible on a 4-neighbour grid. Inflate it (weighted A*) and the goat gets faster-but-dumber routes; that's a tuning choice, not a free win — and it changes the expanded count your test pins.

## Check your understanding
<!-- bite: 6ec14829-6581-4837-a03f-c38650b6e609 -->

1. <!-- q: exact id="56de52af" answer="14" -->
   The goat at (9, 7) paths to Ada at (1, 1). How many steps does A* return?

   <details><summary>Answer</summary>

   **14** — the Manhattan distance $|9-1| + |7-1|$, so the stalls force no detour on this route. Asserted in `test_astar3d.c`, along with the walk-validity check.

   </details>

2. <!-- q: exact id="f22fc7b1" answer="30" -->
   How many cells does that search settle (expand) before reaching Ada's cell?

   <details><summary>Answer</summary>

   **30** — of the market's 57 open cells. The count is reproducible only because the tie-break (f, then g, then col, then row) is pinned in code; the core subject's checker gets the same 30.

   </details>

3. <!-- q: mcq id="2874bec4" -->
   Why re-plan twice a second instead of once?

   - [ ] A* is wrong after the first plan, because Ada moved a cell
   - [x] Ada moves up to 4 m/s: a route planned for where she *was* sends the goat to an empty cell, and 0.5 s of staleness is the cheap bound on that mistake
   - [ ] the path array overflows if it lives longer than half a second

   <details><summary>Answer</summary>

   The plan is correct for the goal cell it was computed for; the goal moves. Re-planning bounds the goat's wrongness to half a second of Ada's travel, at a cost of one ~30-cell scan twice a second — nothing, on this grid.

   </details>

## Before moving on
<!-- bite: 0d8e3e91-8073-460c-bc2f-0acaefeb16a3 -->

You're done when the goat hunts Ada around corners, re-routes when she dodges, and 30 expansions is a number you could defend.

**Next:** [[game-development/libraries/raylib/29-the-shopping-list-and-the-clock|The Shopping List and the Clock]] — the goat can chase, but chasing forever isn't a game. Add the list, the 120-second clock, and a goat with a behaviour tree.

## About this lesson
<!-- bite: 346ed7d9-30d5-4d38-bc3a-4e1b2fe865dd -->

- **Not run yet:** the test and the hunting goat are yours to run (`gcc ... test_astar3d.c`, then `make` and try to shake it off). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** step counts, expansion counts and walk-validity are asserted by `test_astar3d.c`; the 30 matches `scripts/diagrams/gamedev3d.py`'s A* on the same grid.
- **Written:** 2026-12-12.
