---
id: 81575c03-211f-467c-b40b-8d4b3fe2a9ba
---

# Game States and Menus

The game starts on load and never ends. How do you add a title, pause and endings without flags everywhere?

## Before you start
<!-- bite: d7d90d69-7f22-4fd4-b5e5-23fb9539c22d -->

You've done [[game-development/13-enemy-state-machines|Enemy State Machines]]: the same tool runs the whole game's screens.

After this lesson you will be able to:

- describe a game's screens as modes in a state machine with a transition table;
- make only one mode move the world while every mode still draws;
- draw a HUD in screen space on top of the world.

## What game states are
<!-- bite: 04ec30d1-8e0c-4810-9fbc-9cc8666cb2e7 -->

A game's **modes** (often called game states or screens) are the big situations it can be in: the title screen, playing, paused, won, game over. The game is in exactly one at a time, and events move it between them: pressing Enter on the title starts play, reaching the flag wins.

That's a state machine again, the same idea as the goat, one level up. Writing it as a table of "in this mode, this event goes to that mode" keeps every screen change in one place.

## Think of it like this
<!-- bite: 3bb0f516-a0ca-4a44-934a-28a33d3aedaa -->

A football match: before kick-off, playing, half-time, full-time. The referee's whistle moves it from one to the next, and some whistles mean nothing at the wrong time: you can't call half-time before kick-off. During half-time the pitch stays exactly as it was; play continues from there. Where the picture stops working: a match can't be restarted from full-time, and a game can.

## Terms used in this lesson
<!-- bite: 8ea8e148-cd40-4f0a-82cd-39462455e195 -->

1. **Mode**: A mode is one of the game's big states: title, playing, paused, won or over.
2. **Event**: An event is something that can change the mode: start, pause, resume, reach the flag, lose the last life, back to the title.
3. **Transition table**: A transition table lists, for each mode, which events lead to which mode. An event not in the table is ignored.
4. **HUD**: The HUD (heads-up display) is the information drawn over the game: lives, puff-puff collected, the timer.

## 1. The modes and the table
<!-- bite: 2bd3aad0-91e5-45ed-a681-01b86004d1f1 -->

![The five game modes and the nine events that move between them; only playing moves the world](images/gd-modes.svg)

## 1. The modes and the table: every transition
<!-- bite: a0c0ccb8-5f2d-49e9-9e25-2c113b1a46d7 -->

All nine transitions, as a table:

| Mode | start | pause | resume | reachFlag | loseLastLife | backToTitle |
|---|---|---|---|---|---|---|
| title | → playing | | | | | |
| playing | | → paused | | → won | → over | |
| paused | | | → playing | | | → title |
| won | | | | | | → title |
| over | → playing | | | | | → title |

Nine transitions in all. An event in an empty cell does nothing: "pause" on the title screen is simply ignored. That one rule removes a whole family of bugs, like pausing a game that hasn't started.

## 2. Simulate one mode, draw them all
<!-- bite: 64af5c53-a445-427a-9d44-860490f5fcc3 -->

The loop keeps running in every mode, but only **playing** updates the world:

```ts
function step(dt) {
  if (mode === "playing") updateWorld(dt);   // Ada, goats, timer
  input.endStep();                            // still clear the input every step
}
function draw() {
  drawWorld();                                // drawn in every mode
  drawHud();
  if (mode !== "playing") drawMessage(mode);  // "Paused", "Out of lives"…
}
```

Pausing is just "don't update". The world stays frozen exactly where it was, drawn underneath the "Paused" message, and resuming carries on as if nothing happened. Nothing has to be saved and restored.

## 3. Worked examples: following the table
<!-- bite: b39eac69-f6c4-4a02-a6d0-0397b87ec11a -->

1. **title, start** → playing. The game resets the level, lives and timer as it enters playing from the title.
2. **playing, pause** → paused. Ada freezes mid-jump.
3. **paused, pause** → paused (no entry: ignored).
4. **paused, resume** → playing. She finishes the jump.
5. **playing, loseLastLife** → over. **over, start** → playing, with a fresh level.

## 4. The HUD
<!-- bite: aedb7239-e756-406a-97bc-0a264fd9eedb -->

The HUD is drawn **after** the world and **without** the camera shift ([[game-development/11-cameras|Cameras]]), so it stays fixed while the level scrolls: "Lives 3   Puff-puff 2/6   12.4 s" in the top-left. Keep it small, readable against the sky, and in the same place every frame.

## Common pitfalls
<!-- bite: bab7e903-0e3e-4188-9de5-e4cebb8633b7 -->

1. **Booleans instead of modes.** `paused`, `gameOver`, `onTitle` as separate flags can all be true at once, and the bugs that follow are hard to find. One mode variable can't be two things.
2. **Stopping the loop to pause.** Then nothing draws and input stops being read, so you can't unpause. Keep looping; just don't update.
3. **Resetting on resume.** Reset when entering playing from title or over, not from paused.
4. **Timer running while paused.** The timer is part of the world: update it only in playing.

## Check your understanding
<!-- bite: 83115ae6-d568-4b5a-9f0e-3856987b3371 -->

1. <!-- q: mcq id="a3b4c6d7" -->
   The game is on the title screen and the player presses Escape (the pause event). What happens?

   - [x] nothing: title has no pause transition
   - [ ] the game pauses
   - [ ] the game goes to game over
   - [ ] an error

   <details><summary>Answer</summary>

   An event with no entry for the current mode is ignored.

   </details>

2. <!-- q: exact id="e7f8b9c1" answer="9" -->
   A game has these transitions: title→playing, playing→paused, playing→won, playing→over, paused→playing, paused→title, won→title, over→playing, over→title. How many transitions is that?

   <details><summary>Answer</summary>

   9.

   </details>

3. <!-- q: open id="c1d2f3a5" -->
   Why is pausing "don't update the world" rather than "stop the game loop"?

   <details><summary>Answer</summary>

   The loop must keep running to keep drawing (the frozen world and the "Paused" message) and to keep reading input, so the player can unpause. Skipping only the update freezes the world exactly where it was, with nothing to save or restore.

   </details>

4. <!-- q: mcq id="b5c6e7f9" -->
   Which mode should update the game's timer?

   - [ ] every mode
   - [x] only playing
   - [ ] playing and paused
   - [ ] none: the timer uses the clock

   <details><summary>Answer</summary>

   Only playing. A timer that runs during pause would count time the player wasn't playing.

   </details>

## Before moving on
<!-- bite: 45fd3f59-8862-4d56-933a-a15ba857076e -->

You can follow any sequence of events through the transition table and say which modes move the world.

**Next:** [[game-development/17-saving-progress|Saving Progress]]. The game can be won, and the best time deserves to survive closing the tab.

## Do it in your tool
<!-- bite: 98971aeb-6479-43b1-9fc6-2bced50df4da -->

- [[game-development/libraries/canvas-threejs/15-screens-menus-and-the-hud/index|Canvas and Three.js: Screens, Menus and the HUD]]

## About this lesson
<!-- bite: a5957b6d-4e29-4c01-8179-db188eaec6a5 -->

- **Level:** beginner. Core lesson 16 of [[game-development/index|Game Development]].
- **Checked:** the table's nine transitions and the ignored events are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
