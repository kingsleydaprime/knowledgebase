---
id: 00c306a1-1356-4209-85c7-18db422eb242
---

# Input and Actions

**An action is a named intention — "left", "right", "jump" — and the game asks about actions, never about physical keys.** Pygame reports keys as events (`KEYDOWN`, `KEYUP`) whenever they happen, which is not when our fixed steps run. This lesson puts an `Input` class between the events and the game, so the game can ask three different questions: is it **held**, was it **pressed** this step, was it **released** this step?

## Before you start
<!-- bite: ef45f093-2272-4d0a-a1f6-8f89093265b1 -->

You have [[game-development/libraries/pygame/04-the-game-loop-2|The Game Loop 2]] running: `update(dt)` always gets exactly 1/60 s, called by `Loop.advance`. Read [[game-development/05-input-and-actions|Input and Actions]] in the core course, which explains held, pressed and released and why pressed is cleared after every step.

After this lesson you will be able to:

- turn `KEYDOWN`/`KEYUP` events into a small set of actions with an `Input` class;
- tell a tap from a hold, and stop one press counting in several steps;
- drive Ada's box left and right with actions, and clear one-off events at the end of each step.

## Terms used in this lesson
<!-- bite: 4312359d-5d5b-485a-b5e9-5c4dea9e1a2a -->

1. **Action**: An action is one named thing the player can mean: `"left"`, `"right"`, `"jump"`. Several physical keys can mean the same action — the left arrow and the `A` key are both `"left"`.
2. **Held**: An action is held while its key is down. Holding is a state, true every step the key stays down.
3. **Pressed**: An action was pressed if its key went down since the last step. Pressed is an event, true for exactly one step no matter how long the key stays down.
4. **Released**: An action was released if its key came up since the last step. Like pressed, it is true for exactly one step.

## Where we stopped
<!-- bite: 253f3497-5c5b-47a9-9913-04e338204682 -->

`update(dt)` moves the box steadily right at 220 px/s, called by `advance` in fixed steps. Nobody is steering.

## Step 1: the class
<!-- bite: 19a97686-24e4-40e4-b64c-b6d72bcae08e -->

Make `input.py`:

```python
# Keys become actions. The game asks "is jump held?" or "was jump pressed
# this step?", never "is the space bar down?".
import pygame

KEYMAP = {
    pygame.K_LEFT: "left", pygame.K_a: "left",
    pygame.K_RIGHT: "right", pygame.K_d: "right",
    pygame.K_UP: "jump", pygame.K_w: "jump", pygame.K_SPACE: "jump",
}


class Input:
    def __init__(self) -> None:
        self.held: set[str] = set()
        self.pressed: set[str] = set()    # went down since the last step
        self.released: set[str] = set()   # came up since the last step

    def key_down(self, key: int) -> None:
        action = KEYMAP.get(key)
        if action is None or action in self.held:
            return                        # unmapped key, or already held
        self.held.add(action)
        self.pressed.add(action)

    def key_up(self, key: int) -> None:
        action = KEYMAP.get(key)
        if action is None:
            return
        self.held.discard(action)
        self.released.add(action)

    def is_held(self, action: str) -> bool:
        return action in self.held

    def was_pressed(self, action: str) -> bool:
        return action in self.pressed

    def was_released(self, action: str) -> bool:
        return action in self.released

    def blur(self) -> None:
        """The window lost focus: forget every held key, so nothing sticks."""
        self.held.clear()

    def end_step(self) -> None:
        """Call at the end of every simulation step."""
        self.pressed.clear()
        self.released.clear()
```

Two details carry the lesson:

- The early `return` when the action is already held. Holding a key down must not count as a fresh press every step — and it also means pressing `A` while the left arrow is already held is not a new press of `"left"`.
- `end_step` clears the one-off events. That is what makes "pressed" true for exactly one step.

## Step 2: connect Pygame
<!-- bite: d3bb6b6e-f872-47d1-b950-1ec6b538cdb4 -->

In `main.py`, feed events to the `Input` object instead of only watching for `QUIT`:

```python
from input import Input

# ... in main(), alongside loop = Loop() ...
inp = Input()

# ... in the event loop, next to the QUIT check ...
for event in pygame.event.get():
    if event.type == pygame.QUIT:
        running = False
    elif event.type == pygame.KEYDOWN:
        inp.key_down(event.key)
    elif event.type == pygame.KEYUP:
        inp.key_up(event.key)
    elif event.type == pygame.WINDOWFOCUSLOST:
        inp.blur()
```

`WINDOWFOCUSLOST` matters more than it looks: alt-tab away while holding Right, let go, come back — without the blur clear, Ada runs right forever on a key nobody is holding.

## Step 3: drive the box with actions
<!-- bite: c49bcf27-36ac-4adc-91b7-064c7dc8c0e6 -->

In `update`, steer by actions, then clear the one-off events last:

```python
def update(dt: float) -> None:
    direction = (1 if inp.is_held("right") else 0) - (1 if inp.is_held("left") else 0)
    state["x"] += direction * SPEED * dt
    if inp.was_pressed("jump"):
        print("jump!")
    inp.end_step()
```

(delete the automatic rightward move and wrap from lesson 04; `x` now starts at 100 and stops at the window edges only by itself — clamp it to the window so she cannot walk off: `state["x"] = max(0.0, min(state["x"], WIDTH - 20))` before `end_step`.)

![The jump key goes down on step 2 and up on step 7: held for five steps, pressed only on step 2, released only on step 7](../../images/gd-input-edges.svg)

**Done when** the left/right arrows and A/D move the box both ways, holding Space prints `jump!` **once** (at the press, not over and over), and releasing activates nothing. Jump itself does nothing yet — Ada has no gravity until the next lesson.

## Step 4: test it
<!-- bite: 27012ed7-7c6d-416a-a138-de11dba1bea7 -->

Make `test_input.py`:

```python
import unittest

import pygame

from input import Input


class TestInput(unittest.TestCase):
    def test_press_lasts_one_step(self):
        inp = Input()
        inp.key_down(pygame.K_SPACE)
        self.assertTrue(inp.was_pressed("jump"))
        self.assertTrue(inp.is_held("jump"))
        inp.end_step()
        self.assertFalse(inp.was_pressed("jump"))   # cleared...
        self.assertTrue(inp.is_held("jump"))        # ...but still held

    def test_repeat_is_not_a_press(self):
        inp = Input()
        inp.key_down(pygame.K_LEFT)
        inp.end_step()
        inp.key_down(pygame.K_LEFT)                 # same key again, still held
        self.assertFalse(inp.was_pressed("left"))

    def test_two_keys_one_action(self):
        for key in (pygame.K_w, pygame.K_SPACE, pygame.K_UP):
            inp = Input()
            inp.key_down(key)                       # W, Space and Up all mean jump
            self.assertTrue(inp.was_pressed("jump"))

    def test_release(self):
        inp = Input()
        inp.key_down(pygame.K_d)
        inp.end_step()
        inp.key_up(pygame.K_d)
        self.assertTrue(inp.was_released("right"))
        self.assertFalse(inp.is_held("right"))


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_input -v` in the project folder.

**Done when** all four tests pass: a press lasts one step, a repeat is not a press, W and Space are the same action, and release is seen for exactly one step.

## Your project so far
<!-- bite: acf5c47c-53dc-4da7-aa99-d623ad127d22 -->

```text
rooftop-runner/
├── main.py             events → Input; update() moves by actions
├── input.py            keys → actions; held, pressed, released
├── loop.py
└── test_loop.py, test_input.py
```

## Common pitfalls
<!-- bite: 9c79c1d4-57e6-4d0c-9a34-8585d85b44e6 -->

1. **Reading the keyboard inside `update`.** `pygame.key.get_pressed()` answers "right now", between steps. A tap shorter than a step can vanish before any step sees it. Events queue up and wait — that is why this lesson is built on events, not polling.
2. **Calling `end_step` in the frame loop instead of in `update`.** Then a busy frame (three steps) clears the press after the first step, and the later steps never see it; a frame with no step keeps the press waiting even though the player already let go. Once per step, at the end of `update`, always.
3. **Two keys, one action, sticky state.** Hold the left arrow, then press `A` (ignored — already held), then release the arrow: `key_up` clears `"left"` even though `A` is still down. The fix is counting keys per action, not boolean held sets; it is not needed until two-key play actually bites, but know it is there.
4. **Forgetting `blur()`.** Alt-tab, release the key, alt-tab back: Ada keeps running on a ghost key. The `WINDOWFOCUSLOST` handler is three lines that prevent a very confusing bug.

## Check your understanding
<!-- bite: 5ccb078f-e9ee-423d-8ad5-e07df295f46e -->

1. <!-- q: mcq id="9d830fd5" -->
   Why does `key_down` return early when the action is already held?

   - [x] So holding a key — or pressing a second key for the same action — is not counted as a fresh press
   - [ ] To save memory
   - [ ] Because Pygame sends `KEYDOWN` twice for one press
   - [ ] To allow two keys for one action

   <details><summary>Answer</summary>

   "Pressed" must be true for exactly one step per press. If a repeat `KEYDOWN` (or `A` pressed while the left arrow is held) counted again, the game would see a new press for a key that never went up.

   </details>

2. <!-- q: gap id="0cfe692f" answers="end_step" -->
   In `update`, the one-off events are cleared by calling `inp._____()` as the last line, once per step.

   <details><summary>Answer</summary>

   `inp.end_step()` — once per step, so a press is seen by exactly one step even in a frame that runs several.

   </details>

3. <!-- q: open id="53c95747" -->
   The player taps Space very quickly, entirely inside one frame in which the accumulator runs no step. Is the tap lost? Answer in your own words, naming the mechanism that saves it.

   <details><summary>Answer</summary>

   Model answer: no. The `KEYDOWN` and `KEYUP` events sit in Pygame's queue until the frame loop reads them, `key_down` puts `"jump"` in `pressed`, and nothing clears `pressed` until a step runs and calls `end_step`. So the next step to run sees the press, even though the key is already up. Polling `get_pressed` in `update` would miss this tap entirely.

   </details>

## Before moving on
<!-- bite: a50a3737-8330-4546-aafd-3f85f016cd8a -->

You're done when the box moves both ways on arrows and A/D, Space prints once per press, the four tests pass, and holding Right then alt-tabbing no longer leaves Ada running.

**Next:** [[game-development/libraries/pygame/06-running-and-gravity|Running and Gravity]]. The box slides at a fixed speed and stops dead. Ada should speed up, slow down, fall and jump.

## About this lesson
<!-- bite: a7c05ecb-8da9-4df2-8afd-e7f0b3c13683 -->

- **Not run yet:** the test file hasn't been run, so the outputs here are what they should print, not what they printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 05 of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/04-input-and-actions/index|Canvas and Three.js 04]] with the same rules.
- **Written:** 2026-12-12.
