---
id: fea70507-911f-4dd9-9dca-7bbf159dc329
---

# Saving Progress

**The save is a small JSON file — `save.json`, next to `main.py` — carrying a version number, your best time per level, puff-puff collected over all runs, and the volume settings.**

## Before you start
<!-- bite: 9f5fb808-3d62-418b-9317-7bdd7cff266c -->

You have [[game-development/libraries/pygame/16-screens-menus-and-the-hud|Screens, Menus and the HUD]]: the game has a title, a pause, a win and a game over — and forgets everything when the window closes. Read [[game-development/17-saving-progress|Saving Progress]], which explains versions, migration and falling back to a fresh save.

After this lesson you will be able to:

- save and load a versioned JSON save with `save.py`;
- upgrade a version 1 save to version 2;
- test saving without a window, because `save.py` never touches the filesystem itself.

## What the save file is
<!-- bite: 17dc107c-1119-4314-8ebc-28c6caba889a -->

How does the game remember your best time? Versioned, because a save from an older game must upgrade instead of break; forgiving, because a save cut in half by a crash must become a fresh one instead of crashing the game on every launch after.

## Terms used in this lesson
<!-- bite: 3e936fae-8c56-4b33-ad74-220c81147bdc -->

1. **Save file**: The save file is `save.json` in the project folder: one JSON object with the save's data, written at the flag and read at startup.
2. **Version**: The save's `version` field (2, today) says which shape the data is in. Loading negotiates: version 2 is used as-is, version 1 is upgraded, anything else becomes a fresh save.
3. **Migration**: Migration is the code that upgrades an older save's shape to the current one — here, one `bestTime` becoming `bestTimes.level1`.
4. **Fresh save**: A fresh save is the empty, valid save used when there is nothing saved, or when what is saved cannot be understood. It is the game's unfailing fallback.

## Where we stopped
<!-- bite: 403d89dd-0278-4c29-a777-2925069dd99f -->

Finishing the level shows your time and nothing keeps it. Close the window and the best time, the puff-puff total and the volumes are all gone.

## Step 1: the module
<!-- bite: 390ce8da-c3cc-42fa-bf6a-9c7bb99a1fa6 -->

Make `save.py`. It deals in strings and dicts only — reading and writing the file is `main.py`'s job, which is what makes the whole thing testable with no window and no files:

```python
# Saving progress as versioned JSON. A save from an older version is upgraded;
# a broken save is replaced by a fresh one instead of crashing the game.
import json

SAVE_VERSION = 2


def fresh_save() -> dict:
    return {
        "version": SAVE_VERSION,
        "bestTimes": {},                                  # level name -> fastest finish, seconds
        "puffPuff": 0,                                    # collected over all runs
        "volume": {"music": -12, "sfx": 0},               # dB
    }


def migrate(data: dict) -> dict:
    """Bring a parsed save of any known version up to SAVE_VERSION."""
    if data.get("version") == 2:
        return data
    if data.get("version") == 1:
        save = fresh_save()
        if data.get("bestTime") is not None:
            save["bestTimes"]["level1"] = data["bestTime"]   # v1 only had one level
        return save
    raise ValueError(f"unknown save version {data.get('version')!r}")


def loads(text: str) -> dict:
    """Parse save text. Anything broken or unknown becomes a fresh save."""
    try:
        return migrate(json.loads(text))
    except (ValueError, TypeError, AttributeError):
        return fresh_save()   # corrupt or from the future: start again rather than crash


def dumps(save: dict) -> str:
    return json.dumps(save)


# Record a finish; returns True if it's a new best.
def record_finish(save: dict, level: str, seconds: float) -> bool:
    best = save["bestTimes"].get(level)
    if best is not None and best <= seconds:
        return False
    save["bestTimes"][level] = seconds
    return True
```

![Loading a save: nothing saved is a fresh save, version 2 is used, version 1 is upgraded, anything broken or unknown is a fresh save](../../images/gd-save-flow.svg)

## Step 2: load it, save at the flag, show the best
<!-- bite: c763a2ee-9ff9-475f-8110-0ebd0e5eac89 -->

In `main.py`, after the level loads (the path is anchored to the project folder, as in [[game-development/libraries/pygame/07-the-level-as-a-grid|lesson 07]]):

```python
from save import dumps, fresh_save, loads, record_finish

SAVE_PATH = Path(__file__).parent / "save.json"

try:
    save = loads(SAVE_PATH.read_text(encoding="utf-8"))
except OSError:
    save = fresh_save()              # first run ever: no file yet

# the saved volumes take over from lesson 15's literals, then apply:
mix["music"] = save["volume"]["music"]
mix["sfx"] = save["volume"]["sfx"]
apply_volume()
```

(`loads` already forgives broken *content*; the `try` here forgives a missing *file*. Two different failures, two different guards.)

Write it back at the flag — the only place it is written — and count puff-puff into the same save as they are collected:

```python
def write_save() -> None:
    try:
        SAVE_PATH.write_text(dumps(save), encoding="utf-8")
    except OSError:
        pass          # a read-only folder: lose the best time, don't crash

# where Ada reaches the flag, before changing mode:
record_finish(save, "level1", level_time)
write_save()
mode = next_mode(mode, "reachFlag")

# where a puff-puff is collected (lesson 08's branch):
save["puffPuff"] += 1
```

And on the title message from [[game-development/libraries/pygame/16-screens-menus-and-the-hud|lesson 16]], add the best:

```python
best = save["bestTimes"].get("level1")
"Rooftop Runner: press Enter" + (f"   Best {best:.1f} s" if best is not None else "")
```

**Done when** a finish shows on the title screen as your best, survives closing and reopening the game, and only changes when you beat it. To see the upgrade work by hand: close the game, replace `save.json` with `{"version": 1, "bestTime": 60}`, reopen it — the title shows "Best 60.0 s", and the next finish rewrites the file as version 2.

## Step 3: test it
<!-- bite: 8269885b-8952-4a18-a588-61e8de202374 -->

Make `test_save.py`:

```python
import unittest

from save import dumps, fresh_save, loads, record_finish


class TestSave(unittest.TestCase):
    def test_nothing_saved_yet(self):
        save = fresh_save()
        self.assertEqual(loads(dumps(save)), save)

    def test_v1_upgrade(self):
        save = loads('{"version": 1, "bestTime": 52}')
        self.assertEqual(save["bestTimes"]["level1"], 52)
        self.assertEqual(save["volume"], {"music": -12, "sfx": 0})

    def test_v1_with_no_best_time(self):
        save = loads('{"version": 1, "bestTime": null}')
        self.assertEqual(save["bestTimes"], {})

    def test_broken_and_unknown(self):
        self.assertEqual(loads('{"version": 2, "bestTi'), fresh_save())
        self.assertEqual(loads('{"version": 99}'), fresh_save())
        self.assertEqual(loads("not json"), fresh_save())

    def test_best_time_round_trip(self):
        save = fresh_save()
        self.assertTrue(record_finish(save, "level1", 30.5))
        self.assertFalse(record_finish(save, "level1", 31))
        self.assertTrue(record_finish(save, "level1", 29))
        again = loads(dumps(save))
        self.assertEqual(again["bestTimes"]["level1"], 29)


if __name__ == "__main__":
    unittest.main()
```

Run `python -m unittest test_save -v`.

**Done when** the five tests pass: a round-trip, a v1 upgrade, a v1 with no best time, broken and unknown saves becoming fresh, and a best time that only ever improves.

## Your project so far
<!-- bite: 8ccc4f20-58f3-4df1-87e8-a2d5fdd02b92 -->

```text
rooftop-runner/
├── save.json       your best time, puff-puff total and volumes (created at the first finish)
├── main.py         load on start; recordFinish and write at the flag; best on the title
├── save.py         versioned save: fresh_save, migrate, loads, dumps, record_finish
├── … the rest as before
```

## Common pitfalls
<!-- bite: b7411c28-47a5-432c-a301-9de5ff1f3d2c -->

1. **`json.loads` without the `try`.** One broken save — a crash mid-write, a hand-edited file — and the game never starts again for that player. `loads` must never raise.
2. **Reading and writing files inside `save.py`.** Then it can't be tested without touching the disk, and the path policy (next to `main.py`) is buried where changing it is hardest. Strings in, dicts out.
3. **Saving every frame (or every puff).** Save at the flag, where something worth keeping changed; writing to disk in the loop is slow, and a crash mid-frame is how files get cut in half in the first place.

## Check your understanding
<!-- bite: 132f2308-33d5-4e84-969b-410bbe2f807c -->

1. <!-- q: exact id="bb6f6c41" answer="52" -->
   `loads` is given `{"version": 1, "bestTime": 52}`. What is `bestTimes.level1` in the save it returns?

   <details><summary>Answer</summary>

   **52**: `migrate` copies the version 1 `bestTime` into `bestTimes.level1` — the one level v1 knew about becomes the `level1` entry of v2's table.

   </details>

2. <!-- q: mcq id="e8396a3d" -->
   The best time for level1 is 30.5. What does `record_finish(save, "level1", 31)` return?

   - [ ] true
   - [x] false

   <details><summary>Answer</summary>

   False: 31 is slower than 30.5, so nothing is recorded and the best stays. (A *faster* time returns True — the finish screen could celebrate it.)

   </details>

3. <!-- q: mcq id="2794d55e" -->
   `save.json` holds `{"version": 2, "bestTi`, cut off when the computer lost power. What does `loads` return?

   - [x] a fresh save
   - [ ] the half it can read
   - [ ] None
   - [ ] an exception

   <details><summary>Answer</summary>

   `json.loads` raises, the `except` returns `fresh_save()`, and the game starts normally with an empty best-times table.

   </details>

## Before moving on
<!-- bite: 48c77c9a-7dcb-4a51-91c7-5284c6736785 -->

You're done when best times survive restarts, a hand-made version 1 file upgrades in place, and the tests pass.

**Next:** [[game-development/libraries/pygame/18-performance|Performance]]. The game is complete. Next, check it keeps to its 16.67 ms.

## About this lesson
<!-- bite: 176b6237-cd9c-409b-9511-77b0011bfe51 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/17-saving-progress/index|Canvas and Three.js 16]] with the same save shape and numbers.
- **Written:** 2026-12-12.
