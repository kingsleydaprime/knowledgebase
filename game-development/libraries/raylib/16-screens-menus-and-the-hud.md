---
id: fd779309-b45c-43ab-b995-5dfcfecb3ae6
---

# Screens, Menus and the HUD

**The game's screens are a state machine — title, playing, paused, won, over — with a table of which event moves between which modes, and only `playing` moves the world.**

## Before you start
<!-- bite: 2df57776-008b-4098-868f-1a8f52c736cb -->

You have [[game-development/libraries/raylib/15-sound-and-volume|Sound and Volume]]: every event has a sound and the tune loops. Read [[game-development/16-game-states-and-menus|Game States and Menus]], which draws the five modes and the nine transitions.

After this lesson you will be able to:

- write the game's modes as a transition table in `modes.c`;
- only update the world while playing, and draw a message in the other modes;
- reset the level when a new game starts, and win at the flag.

## What a screen state machine is
<!-- bite: de7db8dd-fcda-458b-885c-778f72e5cbe5 -->

What stops the world while the game is paused? raylib already draws the world every frame whatever the mode; now we teach `update` to stand still, gives Enter and Escape their jobs, and puts a message on screen for every mode but playing. The flag finally ends the game.

## Terms used in this lesson
<!-- bite: ff4ffe5a-f97a-437e-aff9-2226556d838e -->

1. **Mode**: A mode is one named screen-state of the game at a time: `MODE_TITLE`, `MODE_PLAYING`, `MODE_PAUSED`, `MODE_WON` or `MODE_OVER`. Exactly one is active, always.
2. **Event**: An event here is something that happened to the game — `EV_START`, `EV_PAUSE`, `EV_RESUME`, `EV_REACH_FLAG`, `EV_LOSE_LAST_LIFE`, `EV_BACK_TO_TITLE` — as opposed to a raylib key press, which is just one way events get produced.
3. **Transition table**: The transition table (`NEXT` in `modes.c`) says, per mode, which event goes to which next mode. An event with no entry is ignored, not an error — that one rule keeps menu keys safe in every mode.

## Where we stopped
<!-- bite: ffa6e18b-7bd7-4c84-87b2-09ee8d03dc44 -->

The game starts the moment the window opens, Ada runs for ever, and falling or hurting just quietly sends her back to the start with one fewer life.

## Step 1: the module
<!-- bite: e643eef7-5144-4355-a1b6-2b4ca5c0838b -->

Make `modes.h` and `modes.c`:

```c
#ifndef MODES_H
#define MODES_H

#include <stdbool.h>

/* The game's screens as a state machine: one mode at a time, and a table of
   which event moves to which mode. */

typedef enum {
    MODE_TITLE = 0,
    MODE_PLAYING,
    MODE_PAUSED,
    MODE_WON,
    MODE_OVER,
    MODE_COUNT
} Mode;

typedef enum {
    EV_START = 0,
    EV_PAUSE,
    EV_RESUME,
    EV_REACH_FLAG,
    EV_LOSE_LAST_LIFE,
    EV_BACK_TO_TITLE,
    EV_COUNT
} ModeEvent;

/* An event that makes no sense in this mode is ignored, not an error. */
Mode mode_next(Mode mode, ModeEvent event);

/* Only MODE_PLAYING moves the world. Every mode still draws. */
bool mode_simulates(Mode mode);

#endif
```

```c
#include "modes.h"

/* NEXT[mode][event]: the mode to move to, or the same mode when the event
   means nothing there. Rows are MODE_TITLE, MODE_PLAYING, MODE_PAUSED,
   MODE_WON, MODE_OVER; columns EV_START, EV_PAUSE, EV_RESUME,
   EV_REACH_FLAG, EV_LOSE_LAST_LIFE, EV_BACK_TO_TITLE. */
static const Mode NEXT[MODE_COUNT][EV_COUNT] = {
    {MODE_PLAYING, MODE_TITLE,   MODE_TITLE,   MODE_TITLE,   MODE_TITLE,   MODE_TITLE},    /* title */
    {MODE_PLAYING, MODE_PAUSED,  MODE_PLAYING, MODE_WON,     MODE_OVER,    MODE_PLAYING},  /* playing */
    {MODE_PAUSED,  MODE_PAUSED,  MODE_PLAYING, MODE_PAUSED,  MODE_PAUSED,  MODE_TITLE},    /* paused */
    {MODE_WON,     MODE_WON,     MODE_WON,     MODE_WON,     MODE_WON,     MODE_TITLE},    /* won */
    {MODE_PLAYING, MODE_OVER,    MODE_OVER,    MODE_OVER,    MODE_OVER,    MODE_TITLE},    /* over */
};

Mode mode_next(Mode mode, ModeEvent event) {
    return NEXT[mode][event];
}

bool mode_simulates(Mode mode) {
    return mode == MODE_PLAYING;
}
```

The table is a 2D array indexed by `[mode][event]`, with each row repeating its own mode wherever an event means nothing there — that repetition *is* the "ignored, not an error" rule, written out in full.

![The five game modes and the nine events between them; only playing moves the world](../../images/gd-modes.svg)

## Step 2: a reset_game(), and modes in main.c
<!-- bite: 9592c052-37e9-4bf7-a324-5dc2c9a9b15d -->

Everything you have built at startup so far — Ada, goats, puff-puff, flag, camera, animator, lives — goes through one `reset_game()` function in `main.c`, so starting a new game is one call. The level itself is parsed once ([[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]]); `reset_game()` rebuilds the *state* from it:

```c
static Mode mode;
static float level_time;
static Box flag_box;
```

```c
static void reset_game(void) {
    player_spawn(&ada, start_tx, start_ty);
    int txs[16], tys[16];
    goat_count = level_find_tiles(&level, 'G', txs, tys, 16);
    for (int i = 0; i < goat_count; i++) {
        goat_spawn(&goats[i], txs[i], tys[i]);
    }
    for (int i = 0; i < puff_count; i++) puffs[i].got = false;
    camera_init(&cam);
    animator_init(&anim);
    lives = 3;
    level_time = 0.0f;
}
```

(`start_tx`/`start_ty` are computed once, right after the level loads, as in [[game-development/libraries/raylib/09-collisions-2|lesson 09]]; the flag's tile likewise, into `flag_box`. The goat spawn that used to sit in `main` moves into `reset_game` — delete it there. `reset_game()` is called once at startup, so the title screen already has a world behind it.)

## Step 3: keys for the menu
<!-- bite: 808388cb-3f2b-4989-b797-4ac875466734 -->

Menu keys are handled in `main`'s frame loop **before** `input_poll`, and never reach `Input`. raylib's `IsKeyPressed` is true for exactly the frame a key went down — no key-repeat events to guard against — so one `if` per menu key is the whole handler:

```c
        if (IsKeyPressed(KEY_ENTER) || IsKeyPressed(KEY_KP_ENTER)) {
            Mode before = mode;
            mode = mode_next(mode, mode == MODE_PAUSED ? EV_RESUME : EV_START);
            if ((before == MODE_TITLE || before == MODE_OVER) && mode == MODE_PLAYING) {
                reset_game();
            }
        }
        if (IsKeyPressed(KEY_ESCAPE)) {
            mode = mode_next(mode, mode == MODE_PLAYING ? EV_PAUSE : EV_BACK_TO_TITLE);
        }
```

Reset happens only when coming from `title` or `over` — Enter from `paused` resumes the *same* run by design, and the table makes that one line do both jobs.

## Step 4: update only while playing
<!-- bite: 5368f4ec-c5bf-47be-91fd-7b1fbd935959 -->

Gate the body of `update()` (everything in it — clock, Ada, goats, puff-puff, camera, animation) behind `mode_simulates(mode)`, add the flag as the win, and update `hurt()` to end the game on the last life:

```c
static void hurt(void) {
    lives--;
    PlaySound(snd_hurt);
    if (lives == 0) {
        mode = mode_next(mode, EV_LOSE_LAST_LIFE);
    } else {
        player_spawn(&ada, start_tx, start_ty);
    }
}
```

```c
    if (mode_simulates(mode)) {
        level_time += dt;
        float prev_bottom = ada.y + ada.h;          /* BEFORE Ada moves */
```

Indent the whole existing body one level inside that `if` (everything down to the camera and animation lines), add the flag as the win, and leave `input_end_step` *outside* it:

```c
        if (mode == MODE_PLAYING
                && box_overlaps((Box){ada.x, ada.y, ada.w, ada.h}, flag_box)) {
            mode = mode_next(mode, EV_REACH_FLAG);
        }
```

```c
    input_end_step(&input);
```

In the draw code, after the HUD from [[game-development/libraries/raylib/11-the-camera|lesson 11]] (now `Lives 3   Puff-puff 2/6   12.4 s`), draw one message for every mode but playing, in screen coordinates as always:

```c
        const char *message = NULL;
        char won[64];
        switch (mode) {
            case MODE_TITLE:  message = "Rooftop Runner: press Enter"; break;
            case MODE_PAUSED: message = "Paused: Enter to go on, Esc for the title"; break;
            case MODE_WON:
                snprintf(won, sizeof won, "Made it in %.1f s! Esc for the title",
                         (double)level_time);
                message = won;
                break;
            case MODE_OVER:   message = "Out of lives: Enter to try again"; break;
            default: break;
        }
        if (message) DrawText(message, 12, HEIGHT / 2, 20, INK);
```

The flag itself needs drawing — you have never drawn it: a green pole on the `F` tile, in the world pass before the goats:

```c
        DrawRectangle((int)flag_box.x + 12, (int)flag_box.y, 8, TILE, FLAG);
```

with `FLAG` among the colours, and the HUD line gains the clock:

```c
        snprintf(hud, sizeof hud, "Lives %d   Puff-puff %d/%d   %.1f s",
                 lives, got, puff_count, (double)level_time);
```

The Makefile recipe gains `modes.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c camera.c anim.c enemy.c combat.c mixer.c tones.c modes.c -o rooftop-runner $(LIBS)
```

**Done when** the game opens on the title (world frozen behind it), Enter starts it, Escape pauses with Ada frozen mid-air and Enter resumes her, reaching the flag shows your time, and losing the third life shows game over. Enter from game over starts a fresh run at 3 lives.

## Step 5: test it
<!-- bite: 3970596c-6834-4f9a-8d1d-e7c0f4e80c88 -->

Make `test_modes.c`:

```c
#include <stdio.h>
#include "modes.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

int main(void) {
    Mode mode = MODE_TITLE;
    mode = mode_next(mode, EV_START);
    expect(mode == MODE_PLAYING, "title --start--> playing");
    mode = mode_next(mode, EV_PAUSE);
    expect(mode == MODE_PAUSED, "playing --pause--> paused");
    mode = mode_next(mode, EV_RESUME);
    expect(mode == MODE_PLAYING, "paused --resume--> playing");
    mode = mode_next(mode, EV_REACH_FLAG);
    expect(mode == MODE_WON, "playing --reachFlag--> won");
    mode = mode_next(mode, EV_BACK_TO_TITLE);
    expect(mode == MODE_TITLE, "won --backToTitle--> title");

    expect(mode_next(MODE_TITLE, EV_PAUSE) == MODE_TITLE, "pause on the title is ignored");
    expect(mode_next(MODE_OVER, EV_PAUSE) == MODE_OVER, "pause on game over is ignored");
    expect(mode_next(MODE_PAUSED, EV_START) == MODE_PAUSED, "start while paused is ignored");

    expect(mode_next(MODE_PLAYING, EV_LOSE_LAST_LIFE) == MODE_OVER,
           "losing the last life ends the game");
    expect(mode_next(MODE_OVER, EV_START) == MODE_PLAYING,
           "Enter on game over starts again");

    expect(!mode_simulates(MODE_TITLE), "title does not simulate");
    expect(!mode_simulates(MODE_PAUSED), "paused does not simulate");
    expect(!mode_simulates(MODE_WON), "won does not simulate");
    expect(!mode_simulates(MODE_OVER), "over does not simulate");
    expect(mode_simulates(MODE_PLAYING), "only playing simulates");

    if (failures == 0) printf("all modes tests passed\n");
    return failures != 0;
}
```

Compile and run it (no raylib flags — the table is pure C):

```bash
gcc -Wall -Wextra -std=c99 test_modes.c modes.c -o test_modes -lm
./test_modes
```

**Done when** it prints `all modes tests passed`: a whole game's modes, ignored events, restarting from game over, and only playing simulating.

## Your project so far
<!-- bite: 87745f44-118c-4e33-b6ac-d3ac93ed0936 -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── ada-sheet.svg, ada-sheet.png
├── Makefile          ← builds main.c and every module
├── main.c            ← mode; reset_game(); Enter/Escape; update only while playing; messages
├── modes.h, modes.c  ← the NEXT table, mode_next, mode_simulates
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
<!-- bite: 3cd7090c-4b8d-4b65-8bd2-0bdc604336be -->

1. **Resetting on every entry to playing.** Resuming from pause would restart the level. Reset only when coming from title or over.
2. **Skipping `input_end_step()` outside playing.** A jump pressed on the pause screen would still be "pressed" the moment play resumes. `input_end_step` runs every step, in every mode — it sits outside the `if`.
3. **Menu keys reaching the game.** Enter and Escape are handled first and never passed to `Input` — and because they are read with `IsKeyPressed` once per frame, holding Escape does not strobe pause on and off.
4. **Simulating in the draw code instead.** The world freezes because `update` is gated; drawing runs every frame in every mode, so the frozen world is still exactly where it stopped.

## Check your understanding
<!-- bite: 3101a152-0b74-45f5-96e0-cf653856082e -->

1. <!-- q: mcq id="4292fa6c" -->
   Starting on the title, these events arrive in order: start, pause, backToTitle. Which mode does `mode_next` end in?

   - [x] title
   - [ ] paused
   - [ ] playing
   - [ ] over

   <details><summary>Answer</summary>

   title → playing → paused → title: walk the table one event at a time.

   </details>

2. <!-- q: mcq id="08ba5bf9" -->
   The game is in `MODE_OVER` and a pause event arrives. What does `mode_next` return?

   - [x] `MODE_OVER`
   - [ ] `MODE_PAUSED`
   - [ ] `MODE_TITLE`
   - [ ] an error

   <details><summary>Answer</summary>

   "over" has no pause entry, so the event is ignored and the mode stays the same — ignored, not an error, which is what makes the menu keys safe everywhere.

   </details>

3. <!-- q: open id="a94233df" -->
   Pausing in this game is one `if` in `update`. Why does the frozen world still appear on screen? Answer in your own words.

   <details><summary>Answer</summary>

   Model answer: the frame loop keeps running and drawing runs every frame in every mode. Only `update` is skipped, so the world is drawn exactly where it stopped — with the "Paused" message on top. Stopping drawing too would leave a stale window.

   </details>

## Before moving on
<!-- bite: 2c1dfe14-d8bf-4ab8-aad5-d40ee2d7bc86 -->

You're done when the game has a beginning, a pause and two endings, the tests pass, and you can trace any sequence of events through the table.

**Next:** [[game-development/libraries/raylib/17-saving-progress|Saving Progress]]. "Made it in 41.3 s!" deserves to be remembered.

## About this lesson
<!-- bite: 13063b10-0196-4648-9190-cb830387443e -->

- **Not run yet:** the game hasn't been run by you, so the title, pause and endings are what the code should show, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/16-screens-menus-and-the-hud/index|Canvas and Three.js 15]] with the same table and events. Read [[game-development/16-game-states-and-menus|the core lesson]] alongside it.
- **Written:** 2026-12-12.
