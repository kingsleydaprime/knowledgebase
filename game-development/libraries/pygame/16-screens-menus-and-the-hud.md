---
id: 331df12f-2efd-49a1-b31f-10f276b6d4f3
---

# Screens, Menus and the HUD

**The game's screens are a state machine — title, playing, paused, won, over — with a table of which event moves between which modes, and only `playing` moves the world.**

## Before you start
<!-- bite: 48d0c028-3455-4e8a-844f-1be0b7db8c74 -->

You have [[game-development/libraries/pygame/15-sound-and-volume|Sound and Volume]]: every event has a sound and the tune loops. Read [[game-development/16-game-states-and-menus|Game States and Menus]], which draws the five modes and the nine transitions.

After this lesson you will be able to:

- write the game's modes as a transition table in `modes.py`;
- only update the world while playing, and draw a message in the other modes;
- reset the level when a new game starts, and win at the flag.

## What a screen state machine is
<!-- bite: d07eead8-4955-49ea-b65c-94569d0f7771 -->

What stops the world while the game is paused? Pygame already draws the world every frame whatever the mode; now we teach `update` to stand still, gives Enter and Escape their jobs, and puts a message on screen for every mode but playing. The flag finally ends the game.

## Terms used in this lesson
<!-- bite: 0b5e373c-ea7e-4651-b27d-d4b7b125e16e -->

1. **Mode**: A mode is one named screen-state of the game at a time: `title`, `playing`, `paused`, `won` or `over`. Exactly one is active, always.
2. **Event**: An event here is something that happened to the game — `start`, `pause`, `resume`, `reachFlag`, `loseLastLife`, `backToTitle` — as opposed to a Pygame key event, which is just one way events get produced.
3. **Transition table**: The transition table (`NEXT`) says, per mode, which event goes to which next mode. An event with no entry is ignored, not an error — that one rule keeps menu keys safe in every mode.

## Where we stopped
<!-- bite: 6fbc8b6c-465c-4806-8b8c-1097d49cecce -->

The game starts the moment the window opens, Ada runs for ever, and falling or hurting just quietly sends her back to the start with one fewer life.

## Step 1: the module
<!-- bite: b3bdb2a4-9808-496c-a498-a20a8bf294db -->

Make `modes.py`:

```python
# The game's screens as a state machine: one mode at a time, and a table of
# which event moves to which mode.

NEXT = {
    "title": {"start": "playing"},
    "playing": {"pause": "paused", "reachFlag": "won", "loseLastLife": "over"},
    "paused": {"resume": "playing", "backToTitle": "title"},
    "won": {"backToTitle": "title"},
    "over": {"start": "playing", "backToTitle": "title"},
}


# An event that makes no sense in this mode is ignored, not an error.
def next_mode(mode: str, event: str) -> str:
    return NEXT[mode].get(event, mode)


# Only "playing" moves the world. Every mode still draws.
def simulates(mode: str) -> bool:
    return mode == "playing"
```

![The five game modes and the nine events between them; only playing moves the world](../../images/gd-modes.svg)

## Step 2: a reset(), and modes in main.py
<!-- bite: c7c234b1-f36e-4591-9885-27698ec55f6e -->

Everything you have built at startup so far — level, Ada, goats, puff-puff, flag, camera, animator, lives — moves into one `reset()` function inside `main.py`, so starting a new game is one call. The level itself is parsed once ([[game-development/libraries/pygame/07-the-level-as-a-grid|lesson 07]]); `reset()` rebuilds the *state* from it:

```python
from modes import next_mode, simulates

mode = "title"
level_time = 0.0

def reset() -> None:
    nonlocal ada, goats, puffs, flag_box, cam, anim, lives, level_time
    ada = new_player(*start)
    goats = [new_goat(tx, ty) for tx, ty in find_tiles(level, "G")]
    puffs = [Puff(tx * TILE + 8, ty * TILE + 8) for tx, ty in find_tiles(level, "*")]
    flag_tile = find_tiles(level, "F")[0]
    flag_box = Box(flag_tile[0] * TILE, flag_tile[1] * TILE, TILE, TILE)
    cam = Camera()
    anim = Animator()
    lives = 3
    level_time = 0.0

reset()       # once at startup, so the title screen already has a world behind it
```

(`start` and `flag_tile` are computed once, right after the level loads, as in [[game-development/libraries/pygame/09-collisions-2|lesson 09]]. `Puff` is your lesson-08 dataclass; `Box` comes from `collide.py`.)

## Step 3: keys for the menu
<!-- bite: 240eb53e-8f3e-4090-b821-8188fcfa957b -->

Menu keys are handled in the event loop **before** the game's actions, and never reach `Input`. Pygame reports a held key as repeated `KEYDOWN` events, so a small `menu_down` set guards them: a key already handled does nothing until its `KEYUP`:

```python
menu_down: set[int] = set()

# in the event loop, replacing the plain KEYDOWN/KEYUP feeding of Input:
elif event.type == pygame.KEYDOWN:
    if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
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
```

(`mode` needs `nonlocal mode` in the function whose body this is — here the event loop sits in `main()` itself, so it assigns `main`'s local directly. `reset()` declares its own `nonlocal`s above.)

Reset happens only when coming from `title` or `over` — Enter from `paused` resumes the *same* run by design, and the table makes that one line do both jobs.

## Step 4: update only while playing
<!-- bite: e03e951d-2b99-47ff-9771-2939b208a36d -->

Gate the body of `update(dt)` (everything in it — clock, Ada, goats, puff-puff, camera, animation) behind `simulates(mode)`, add the flag as the win, and update `hurt()` to end the game on the last life:

```python
def hurt() -> None:
    nonlocal lives, ada, mode
    lives -= 1
    sounds["hurt"].play()
    if lives == 0:
        mode = next_mode(mode, "loseLastLife")
    else:
        ada = new_player(*start)


def update(dt: float) -> None:
    nonlocal mode, level_time
    if simulates(mode):
        level_time += dt
        # … everything update() did before …
        if mode == "playing" and overlaps(ada, flag_box):
            mode = next_mode(mode, "reachFlag")
    inp.end_step()          # always, every mode — see pitfall 2
```

In `draw()`, after the HUD from [[game-development/libraries/pygame/11-the-camera|lesson 11]] (now `Lives 3   Puff-puff 2/6   12.4 s`), draw one message for every mode but playing, in screen coordinates as always:

```python
messages = {
    "title": "Rooftop Runner: press Enter",
    "paused": "Paused: Enter to go on, Esc for the title",
    "won": f"Made it in {level_time:.1f} s! Esc for the title",
    "over": "Out of lives: Enter to try again",
}
if mode in messages:
    screen.blit(font.render(messages[mode], True, (17, 24, 39)), (12, HEIGHT // 2))
```

The flag itself needs drawing — you have never drawn it: a green pole on the `F` tile, in the world pass before Ada:

```python
pygame.draw.rect(screen, FLAG, (flag_box.x + 12 - cam_x, flag_box.y, 8, TILE))
```

with `FLAG = (22, 163, 74)` among the colours.

**Done when** the game opens on the title (world frozen behind it), Enter starts it, Escape pauses with Ada frozen mid-air and Enter resumes her, reaching the flag shows your time, and losing the third life shows game over. Enter from game over starts a fresh run at 3 lives.

## Step 5: test it
<!-- bite: f364cc7c-b03e-4574-ad2c-09b63f6a49d9 -->

Make `test_modes.py`:

```python
import unittest

from modes import next_mode, simulates


class TestModes(unittest.TestCase):
    def test_a_whole_game(self):
        mode = "title"
        mode = next_mode(mode, "start")
        self.assertEqual(mode, "playing")
        mode = next_mode(mode, "pause")
        self.assertEqual(mode, "paused")
        mode = next_mode(mode, "resume")
        self.assertEqual(mode, "playing")
        mode = next_mode(mode, "reachFlag")
        self.assertEqual(mode, "won")
        mode = next_mode(mode, "backToTitle")
        self.assertEqual(mode, "title")

    def test_ignored_events(self):
        self.assertEqual(next_mode("title", "pause"), "title")
        self.assertEqual(next_mode("over", "pause"), "over")
        self.assertEqual(next_mode("paused", "start"), "paused")

    def test_game_over_restart_and_loss(self):
        self.assertEqual(next_mode("playing", "loseLastLife"), "over")
        self.assertEqual(next_mode("over", "start"), "playing")

    def test_only_playing_simulates(self):
        for mode in ("title", "paused", "won", "over"):
            self.assertFalse(simulates(mode), mode)
        self.assertTrue(simulates("playing"))


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_modes -v`.

**Done when** the four tests pass: a whole game's modes, ignored events, restarting from game over, and only playing simulating.

## Your project so far
<!-- bite: 0db9edf5-1fae-416c-b825-9d588be32ffd -->

```text
rooftop-runner/
├── main.py       mode; reset(); Enter/Escape guard; update only while playing; messages
├── modes.py      NEXT table, next_mode, simulates
├── … the rest as before
```

## Common pitfalls
<!-- bite: 37692691-5177-44d9-ac94-b8c249f9bd85 -->

1. **Resetting on every entry to playing.** Resuming from pause would restart the level. Reset only when coming from title or over.
2. **Skipping `inp.end_step()` outside playing.** A jump pressed on the pause screen would still be "pressed" the moment play resumes. `end_step` runs every step, in every mode — it sits outside the `if`.
3. **Menu keys reaching the game.** Enter and Escape are handled first and never passed to `Input`; and the `menu_down` guard stops Pygame's key repeat from toggling pause on and off while Escape is held.
4. **Simulating in `draw` instead.** The world freezes because `update` is gated; `draw` runs every frame in every mode, so the frozen world is still exactly where it stopped.

## Check your understanding
<!-- bite: 11e1e279-e5d9-469e-b857-b0810393ff34 -->

1. <!-- q: mcq id="4917e13f" -->
   Starting on the title, these events arrive in order: start, pause, backToTitle. Which mode is the game in at the end?

   - [x] title
   - [ ] paused
   - [ ] playing
   - [ ] over

   <details><summary>Answer</summary>

   title → playing → paused → title: walk the table one event at a time.

   </details>

2. <!-- q: mcq id="2dc2093b" -->
   The game is in "over" and a pause event arrives. What does `next_mode` return?

   - [x] "over"
   - [ ] "paused"
   - [ ] "title"
   - [ ] an error

   <details><summary>Answer</summary>

   "over" has no pause entry, so the event is ignored and the mode stays the same — ignored, not an error, which is what makes the menu keys safe everywhere.

   </details>

3. <!-- q: open id="df3bed0a" -->
   Pausing in this game is one `if` in `update`. Why does the frozen world still appear on screen? Answer in your own words.

   <details><summary>Answer</summary>

   Model answer: the frame loop keeps running and `draw` runs every frame in every mode. Only `update` is skipped, so the world is drawn exactly where it stopped — with the "Paused" message on top. Stopping drawing too would leave a stale window.

   </details>

## Before moving on
<!-- bite: 869b3939-ffac-4a70-b598-83cb71c6af2a -->

You're done when the game has a beginning, a pause and two endings, the tests pass, and you can trace any sequence of events through the table.

**Next:** [[game-development/libraries/pygame/17-saving-progress|Saving Progress]]. "Made it in 41.3 s!" deserves to be remembered.

## About this lesson
<!-- bite: f2989784-4008-48ba-8358-d30add871691 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/16-screens-menus-and-the-hud/index|Canvas and Three.js 15]] with the same table and events.
- **Written:** 2026-12-12.
