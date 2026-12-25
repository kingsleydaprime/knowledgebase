---
id: cdc9b8c3-d8e5-4113-aada-ea0a3ef12940
---

# Saving Progress

**The save is a small text file — `save.txt`, next to `main.c` in the project folder — carrying a version number, your best time on level 1, puff-puff collected over all runs, and the volume settings.**

## Before you start
<!-- bite: a1febfa8-8f3d-4d9b-8520-7450cb521888 -->

You have [[game-development/libraries/raylib/16-screens-menus-and-the-hud|Screens, Menus and the HUD]]: the game has a title, a pause, a win and a game over — and forgets everything when the window closes. Read [[game-development/17-saving-progress|Saving Progress]], which explains versions, migration and falling back to a fresh save.

After this lesson you will be able to:

- save and load a versioned text save with `save.c`;
- upgrade a version 1 save to version 2;
- test saving without a window, because `save.c` never touches the filesystem itself.

## What the save file is
<!-- bite: 6a6e5d2c-51c5-48d4-aac1-4e54373d7c46 -->

How does the game remember your best time? Versioned, because a save from an older game must upgrade instead of break; forgiving, because a save cut in half by a crash must become a fresh one instead of crashing the game on every launch after. Plain C has no JSON library in the standard library, so the file is `key=value` lines — the same shape, the same rules, parsed with `strstr` and `strtod`.

## Terms used in this lesson
<!-- bite: 73b51fe8-09cf-4cb6-82d1-e5525b6a211d -->

1. **Save file**: The save file is `save.txt` in the project folder: one `key=value` line per field, written at the flag and read at startup.
2. **Version**: The save's `version=` line (2, today) says which shape the data is in. Loading negotiates: version 2 is used as-is, version 1 is upgraded, anything else becomes a fresh save.
3. **Migration**: Migration is the code that upgrades an older save's shape to the current one — here, one `bestTime` becoming `best.level1`.
4. **Fresh save**: A fresh save is the empty, valid save used when there is nothing saved, or when what is saved cannot be understood. It is the game's unfailing fallback.

## Where we stopped
<!-- bite: afb90b72-a169-4db6-9f8b-da1b879ac365 -->

Finishing the level shows your time and nothing keeps it. Close the window and the best time, the puff-puff total and the volumes are all gone.

## Step 1: the module
<!-- bite: 5dc0a1b3-0da8-4385-944d-a76cc1f07b40 -->

Make `save.h` and `save.c`. They deal in strings and structs only — reading and writing the file is `main.c`'s job, which is what makes the whole thing testable with no window and no files:

```c
#ifndef SAVE_H
#define SAVE_H

#include <stdbool.h>

/* Saving progress as a small versioned text file. A save from an older
   version is upgraded; a broken save is replaced by a fresh one instead
   of crashing the game. This module deals in strings only — reading and
   writing the file is main.c's job, which is what makes it testable
   with no window and no files. */

#define SAVE_VERSION 2

typedef struct {
    int version;
    bool has_best;              /* is best_level1 a real time? */
    float best_level1;          /* fastest finish of level 1, seconds */
    int puff_puff;              /* collected over all runs */
    float music_db;             /* dB, as in mixer.h */
    float sfx_db;
} Save;

void save_fresh(Save *save);

/* Parse save text into *save. Anything broken or unknown becomes a fresh save. */
void save_parse(const char *text, Save *save);

/* Write *save as text into out[0..cap). Returns the byte count. */
int save_format(const Save *save, char *out, int cap);

/* Record a finish; returns true if it's a new best. */
bool save_record_finish(Save *save, float seconds);

#endif
```

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "save.h"

void save_fresh(Save *save) {
    save->version = SAVE_VERSION;
    save->has_best = false;
    save->best_level1 = -1.0f;
    save->puff_puff = 0;
    save->music_db = -12.0f;
    save->sfx_db = 0.0f;
}

/* The number after "key=" in text, or 0 (and *found false) when absent. */
static double number_after(const char *text, const char *key, int *found) {
    const char *p = strstr(text, key);
    if (!p) {
        *found = 0;
        return 0.0;
    }
    *found = 1;
    return strtod(p + strlen(key), NULL);
}

void save_parse(const char *text, Save *save) {
    save_fresh(save);
    int found;
    int version = (int)number_after(text, "version=", &found);
    if (!found) return;                         /* not a save at all: stay fresh */

    if (version == 1) {
        /* v1 knew one level, as a single bestTime. */
        double best = number_after(text, "bestTime=", &found);
        if (found) {
            save->has_best = true;
            save->best_level1 = (float)best;
        }
        return;
    }
    if (version != SAVE_VERSION) return;        /* from the future: stay fresh */

    double best = number_after(text, "best.level1=", &found);
    if (found) {
        save->has_best = true;
        save->best_level1 = (float)best;
    }
    double puff = number_after(text, "puffPuff=", &found);
    if (found) save->puff_puff = (int)puff;
    double music = number_after(text, "volume.music=", &found);
    if (found) save->music_db = (float)music;
    double sfx = number_after(text, "volume.sfx=", &found);
    if (found) save->sfx_db = (float)sfx;
}

int save_format(const Save *save, char *out, int cap) {
    int n = snprintf(out, (size_t)cap, "version=%d\n", SAVE_VERSION);
    if (save->has_best) {
        n += snprintf(out + n, (size_t)(cap - n), "best.level1=%.1f\n",
                      (double)save->best_level1);
    }
    n += snprintf(out + n, (size_t)(cap - n), "puffPuff=%d\n", save->puff_puff);
    n += snprintf(out + n, (size_t)(cap - n), "volume.music=%g\n",
                  (double)save->music_db);
    n += snprintf(out + n, (size_t)(cap - n), "volume.sfx=%g\n",
                  (double)save->sfx_db);
    return n;
}

bool save_record_finish(Save *save, float seconds) {
    if (save->has_best && save->best_level1 <= seconds) return false;
    save->has_best = true;
    save->best_level1 = seconds;
    return true;
}
```

![Loading a save: nothing saved is a fresh save, version 2 is used, version 1 is upgraded, anything broken or unknown is a fresh save](../../images/gd-save-flow.svg)

Notice `save_parse` cannot fail: it starts from `save_fresh`, and every key it finds only *improves* on the fresh values. Garbage in, fresh save out — there is no error path to forget.

## Step 2: load it, save at the flag, show the best
<!-- bite: b6402771-b3a6-449d-bb1b-ccccad2fff36 -->

In `main.c`, a `Save` next to the mixer (`static Save save;`), and two small file helpers (the same `fopen`/`fread` shape as `level_load`):

```c
static void load_save_file(void) {
    save_fresh(&save);
    FILE *file = fopen("save.txt", "rb");
    if (!file) return;                          /* first run ever: no file yet */
    char text[1024];
    size_t read = fread(text, 1, sizeof text - 1, file);
    fclose(file);
    text[read] = '\0';
    save_parse(text, &save);
}

static void write_save_file(void) {
    char text[512];
    int n = save_format(&save, text, sizeof text);
    FILE *file = fopen("save.txt", "wb");
    if (!file) return;                          /* a read-only folder: lose the best, don't crash */
    fwrite(text, 1, (size_t)n, file);
    fclose(file);
}
```

Call `load_save_file()` before the sounds are built, and let the saved volumes take over from [[game-development/libraries/raylib/15-sound-and-volume|lesson 15]]'s literals, then `apply_volume()` as before:

```c
    load_save_file();
    mix.music = save.music_db;                  /* the saved volumes take over */
    mix.sfx = save.sfx_db;
```

(`load_save_file` already forgives broken *content* — `save_parse` returns a fresh save — and the early `return` forgives a missing *file*. Two different failures, two different guards.)

Write it back at the flag — the only place it is written — and count puff-puff into the same save as they are collected:

```c
        if (mode == MODE_PLAYING
                && box_overlaps((Box){ada.x, ada.y, ada.w, ada.h}, flag_box)) {
            save_record_finish(&save, level_time);
            write_save_file();
            mode = mode_next(mode, EV_REACH_FLAG);
        }
```

```c
                save.puff_puff++;
```

And on the title message from [[game-development/libraries/raylib/16-screens-menus-and-the-hud|lesson 16]], add the best:

```c
        char won[64], title[96];
        if (save.has_best) {
            snprintf(title, sizeof title, "Rooftop Runner: press Enter   Best %.1f s",
                     (double)save.best_level1);
        } else {
            snprintf(title, sizeof title, "Rooftop Runner: press Enter");
        }
```

(replacing the title string literal in the `switch` with the `title` buffer). The Makefile recipe gains `save.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c camera.c anim.c enemy.c combat.c mixer.c tones.c modes.c save.c -o rooftop-runner $(LIBS)
```

**Done when** a finish shows on the title screen as your best, survives closing and reopening the game, and only changes when you beat it. To see the upgrade work by hand: close the game, replace `save.txt` with a version 1 file (`version=1` and `bestTime=60`), reopen it — the title shows "Best 60.0 s", and the next finish rewrites the file as version 2.

## Step 3: test it
<!-- bite: 97fc9b52-9057-4285-87b4-b18981021ad4 -->

Make `test_save.c`:

```c
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "save.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static int same_save(const Save *a, const Save *b) {
    return a->version == b->version && a->has_best == b->has_best
        && fabsf(a->best_level1 - b->best_level1) < 0.001f
        && a->puff_puff == b->puff_puff
        && fabsf(a->music_db - b->music_db) < 0.001f
        && fabsf(a->sfx_db - b->sfx_db) < 0.001f;
}

int main(void) {
    char buf[512];

    Save fresh;
    save_fresh(&fresh);
    save_format(&fresh, buf, sizeof buf);
    Save round_trip;
    save_parse(buf, &round_trip);
    expect(same_save(&round_trip, &fresh), "a fresh save survives a round trip");

    Save v1;
    save_parse("version=1\nbestTime=52\n", &v1);
    expect(v1.has_best && fabsf(v1.best_level1 - 52.0f) < 0.001f,
           "v1 bestTime becomes best.level1");
    expect(fabsf(v1.music_db + 12.0f) < 0.001f && fabsf(v1.sfx_db) < 0.001f,
           "v1 gains the default volumes");

    Save v1_none;
    save_parse("version=1\n", &v1_none);
    expect(!v1_none.has_best, "v1 with no best time has none");

    Save broken;
    save_parse("version=99\n", &broken);
    expect(same_save(&broken, &fresh), "an unknown version becomes a fresh save");
    save_parse("not a save at all", &broken);
    expect(same_save(&broken, &fresh), "garbage becomes a fresh save");

    Save save;
    save_fresh(&save);
    expect(save_record_finish(&save, 30.5f), "first finish sets the best");
    expect(!save_record_finish(&save, 31.0f), "a slower finish does not");
    expect(save_record_finish(&save, 29.0f), "a faster finish does");
    save.puff_puff = 7;
    save_format(&save, buf, sizeof buf);
    printf("---\n%s---\n", buf);
    Save again;
    save_parse(buf, &again);
    expect(again.has_best && fabsf(again.best_level1 - 29.0f) < 0.001f
           && again.puff_puff == 7,
           "the best time and puff total survive the file");

    if (failures == 0) printf("all save tests passed\n");
    return failures != 0;
}
```

Compile and run it (no raylib, no files — `save.c` deals in strings):

```bash
gcc -Wall -Wextra -std=c99 test_save.c save.c -o test_save -lm
./test_save
```

The test prints the formatted save between the `---` lines — that is the whole file format, five lines, and the thing your finished game writes at the flag.

**Done when** it prints that save, then `all save tests passed`: a round-trip, a v1 upgrade, a v1 with no best time, broken and unknown saves becoming fresh, and a best time that only ever improves.

## Your project so far
<!-- bite: cde5ed93-8169-4dec-836d-886c1a11484d -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── ada-sheet.svg, ada-sheet.png
├── save.txt          ← your best time, puff-puff total and volumes (created at the first finish)
├── Makefile          ← builds main.c and every module
├── main.c            ← load on start; save_record_finish and write at the flag; best on the title
├── save.h, save.c    ← the versioned save: save_fresh, save_parse, save_format, save_record_finish
├── modes.h, modes.c
├── mixer.h, mixer.c
├── tones.h, tones.c
├── enemy.h, enemy.c, combat.h, combat.c
├── anim.h, anim.c
├── camera.h, camera.c
├── collide.h, collide.c
├── player.h, player.c
├── loop.h, loop.c
├── input.h, input.c
├── level.h, level.c
├── version.c
└── test_*.c
```

## Common pitfalls
<!-- bite: 32749577-c133-4581-8b39-b1577ac9ed4a -->

1. **Parsing without a fallback.** One broken save — a crash mid-write, a hand-edited file — and the game never starts again for that player. `save_parse` must always leave a valid save behind, whatever it was fed.
2. **Reading and writing files inside `save.c`.** Then it can't be tested without touching the disk, and the path policy (next to the game, in the project folder) is buried where changing it is hardest. Strings in, struct out.
3. **Saving every frame (or every puff).** Save at the flag, where something worth keeping changed; writing to disk in the loop is slow, and a crash mid-frame is how files get cut in half in the first place.

## Check your understanding
<!-- bite: f06dac99-d415-4eef-9241-aa8a92b4e375 -->

1. <!-- q: exact id="8d07db0f" answer="52" -->
   `save_parse` is given a version 1 text: `bestTime` is `52`. What is `best_level1` in the save it returns?

   <details><summary>Answer</summary>

   **52**: the version 1 branch copies `bestTime` into `best_level1` — the one level v1 knew about becomes the `best.level1` entry of v2. (In the file it is written back as the `best.level1=52.0` line.)

   </details>

2. <!-- q: mcq id="2557ac4c" -->
   The best time for level1 is 30.5. What does `save_record_finish(&save, 31.0f)` return?

   - [ ] true
   - [x] false

   <details><summary>Answer</summary>

   False: 31 is slower than 30.5, so nothing is recorded and the best stays. (A *faster* time returns true — the finish screen could celebrate it.)

   </details>

3. <!-- q: mcq id="b92b6717" -->
   `save.txt` holds a half-written file, cut off when the computer lost power, and `save_parse` is given what is there. What does it leave in the save?

   - [x] a fresh save
   - [ ] the half it can read
   - [ ] a crash on the next launch

   <details><summary>Answer</summary>

   `save_parse` starts from `save_fresh` and only overwrites fields it finds and understands; with no recognisable `version=` it returns the fresh save untouched, and the game starts normally with an empty best time.

   </details>

## Before moving on
<!-- bite: 1a48eb0c-1f60-40f4-a800-961c384af9d4 -->

You're done when best times survive restarts, a hand-made version 1 file upgrades in place, and the tests pass.

**Next:** [[game-development/libraries/raylib/18-performance|Performance]]. The game is complete. Next, check it keeps to its 16.67 ms.

## About this lesson
<!-- bite: 42f5296f-aaf7-47b9-87ed-6b7c8dba9ba0 -->

- **Not run yet:** the game hasn't been run by you, so the saved best time is what the code should keep, not what you saw survive a restart. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/17-saving-progress/index|Canvas and Three.js 16]] with the same save shape and numbers. Read [[game-development/17-saving-progress|the core lesson]] alongside it.
- **Written:** 2026-12-12.
