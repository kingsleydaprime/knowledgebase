---
id: c1f95618-26ab-477b-b78b-76a2c8812565
---

# Menus, the HUD and Saving

**Something has to remember whether the game is running, paused or over.**

## Before you start
<!-- bite: 95c9b7d6-e356-4538-9a85-944325900212 -->

You have [[game-development/engines/unreal/11-sound-and-volume|lesson 11]]'s game: it starts playing immediately, hurts print to the Output Log, and there is no way to finish a run except closing the game. [[game-development/16-game-states-and-menus|Core lesson 16]] covered game states; [[game-development/17-saving-progress|core lesson 17]] covered versioned saves.

After this lesson you will be able to:

- build UMG widgets for the HUD and the title, pause and game-over screens;
- run the game as a state machine (`TITLE`, `PLAYING`, `PAUSED`, `OVER`) in a Blueprint GameMode;
- save a versioned best score with a `SaveGame` object, and ignore saves from other versions.

## What a game state machine is
<!-- bite: 5280f7b4-9d59-4ac7-a6bb-5676d9f8239a -->

What decides whether the world moves or the pause menu shows?

![The game's screens as states: title to playing, playing to paused and back, playing to game over, and restart from pause or game over](../../images/gd-modes.svg)

Four states, and every transition is a named function on the GameMode: `StartGame`, `TogglePause`/`ResumeGame`, `GameOver`, `RestartGame`. The screens are UMG widgets the GameMode creates and shows; the world itself pauses with **Set Game Paused** while a menu is up.

Ada already announces the things the GameMode needs — `Hurt`, `CollectPuff`. This lesson adds Event Dispatchers to those announcements so the GameMode can *listen* instead of polling, the same upward-announcement direction as [[game-development/engines/unreal/10-goats|lesson 10]].

That job belongs to `BP_GameMode`, so the rules move out of the level and into it. The player also gets a flag to finish at, and a best score that is saved.

## Terms used in this lesson
<!-- bite: a5118a58-bc43-4903-80d2-8801557f2c15 -->

1. **GameMode**: A GameMode is the actor that owns a level's rules: which pawn spawns, and — here — the game state, lives and save. One per level, set in World Settings. It does not tick the world; it decides.
2. **UMG Widget**: A UMG widget is a screen-space UI built in the Widget Designer: text, buttons and panels on a CanvasPanel, shown over the 3D view. Our HUD and three screens are widgets.
3. **Event Dispatcher**: An Event Dispatcher is a named announcement on a Blueprint that other Blueprints bind to. Ada's `OnHurt` and `OnPuffCollected` dispatchers call whatever the GameMode bound.
4. **SaveGame**: A SaveGame is a Blueprint class (parent `SaveGame`) whose variables serialise to a named slot with `SaveGameToSlot` and read back with `LoadGameFromSlot`. Ours holds `BestScore` and a `Version`.
5. **Set Game Paused**: Set Game Paused freezes the world (ticks and physics) while menus are up. A focusable widget can still receive key input while paused — that is how the pause menu hears Escape to resume.

## Step 1: BP_RooftopSave, the save format
<!-- bite: 10792251-6900-4e05-be38-1d7e1499a82c -->

1. Create a Blueprint Class with parent **SaveGame**, name it `BP_RooftopSave`.
2. Add variables: **BestScore** (Integer, default $0$), **Version** (Integer, default $1$).
3. Note the rule that makes the version worth having: **Version 1 is the only format this build reads**. A slot written by a future build — version 2, with fields we do not understand — must be ignored whole, never half-trusted.

**Done when** `BP_RooftopSave` exists with the two integer variables.

## Step 2: the widgets
<!-- bite: 9c8050ab-3be6-407e-bcd4-7549c820268f -->

Create four **Widget Blueprint** assets (parent `UserWidget`) in `Content/UI/`. In the Designer, drag the pieces onto the CanvasPanel, tick **Is Variable** on every named piece, and set positions by the numbers given. Graph work comes in Steps 4–6.

- **`WBP_HUD`**: TextBlocks `ScoreText` ("Puff-puff: 0 / 6", at $(8, 8)$), `LivesText` ("Lives: 3", at $(8, 36)$), `BestText` ("Best: 0", at $(8, 64)$), `MessageText` ("Reach the flag!", at $(8, 92)$).
- **`WBP_Title`**: TextBlock "Rooftop Runner" (large font), Button `StartButton` labelled "Start Game", TextBlock "A/D or arrows run · Space jump · Esc pause".
- **`WBP_Pause`**: TextBlock "Paused", Button `ResumeButton` ("Resume"), Button `RestartButton` ("Restart"). Set the widget's **Is Focusable** true — it must hear keys while the game is paused.
- **`WBP_GameOver`**: TextBlock `ResultText` ("Out of lives!"), Button `PlayAgainButton` ("Play Again").

On `WBP_HUD`, add three custom events with one input pin each — **SetScore** (Integer), **SetLives** (Integer), **SetBest** (Integer) — each doing its TextBlock's **Set Text** to the label plus the value (Append + ToString nodes), and **SetMessage** (Text) setting `MessageText` directly. The GameMode will call these; the widget never reads game state itself.

**Done when** the four widgets exist, all pieces are variables, and `WBP_HUD`'s four setter events compile.

## Step 3: BP_GameMode, the state machine's home
<!-- bite: 72cd909d-857b-4211-bfc9-a7074451eea5 -->

Create a Blueprint Class with parent **GameModeBase**, name it `BP_GameMode`:

- **Class Defaults:** **Default Pawn Class** → `BP_Ada`.
- Variables: **State** (`E_GameState` user-defined enum: `TITLE`, `PLAYING`, `PAUSED`, `OVER`; default `TITLE`), **Lives** (Integer, default $3$), **Best** (Integer, default $0$), **SaveObject** (`BP_RooftopSave`, Instance Editable off), **HUD** (`WBP_HUD`), **TitleWidget**, **PauseWidget**, **GameOverWidget** (widget references).

In the level: set **World Settings → GameMode Override** to `BP_GameMode`, place a **PlayerStart** actor at $(48, 0, 110)$ (Ada's spawn — the GameMode spawns her pawn there; the placed lesson-05 instance is deleted, and with it the Auto Possess hack), and delete that placed `BP_Ada`.

**Done when** the level's GameMode Override is `BP_GameMode`, a PlayerStart sits at Ada's spawn, and the old placed Ada is gone.

## Step 4: Ada announces, the GameMode listens and saves
<!-- bite: fce3aa33-742c-4e82-a8ae-f3df46332f70 -->

On `BP_Ada`: add two Event Dispatchers, **OnHurt** and **OnPuffCollected**. Call **OnHurt** at the end of her `Hurt` event (after the respawn), and **OnPuffCollected** at the end of `CollectPuff`.

In `BP_GameMode`:

1. **BeginPlay:** create the save object (**Create Save Game Object**, class `BP_RooftopSave`) into `SaveObject`; **Load Game From Slot** (`RooftopRunner`, user index $0$) → cast to `BP_RooftopSave` → **Branch on its Version == 1**: true sets `Best`, false prints `Ignoring save of version X`. Then create all four widgets (**Create Widget**, owning player = Player Controller 0), `Add to Viewport` each, hide HUD/Pause/GameOver (Visibility → Collapsed), leave Title visible and focused.
2. **Bind Ada:** **Get Player Character (0)** → cast `BP_Ada` → **Bind Event OnHurt** (to the handler below) and **Bind Event OnPuffCollected**.
3. **`OnHurt` handler:** `Lives = Lives − 1`; call the HUD's `SetLives`; read Ada's Score (cast variable or a getter — the cast from step 2 gives it) and set `Best = max(Best, Score)`, `Save(Best)` (below). If `Lives <= 0`: **GameOver("Out of lives!")**.
4. **`OnPuffCollected` handler:** HUD `SetScore` with Ada's Score; if Score is $6$, HUD `SetMessage("All puff-puff! Reach the flag!")`.
5. **`Save` helper function:** set `SaveObject.BestScore = Best`, `SaveObject.Version = 1`, then **Save Game To Slot** (`RooftopRunner`, $0$). Print `Saved best X` in the Output Log so you can see it happen.

**Done when** `BP_GameMode` compiles with the load-or-ignore branch, four widgets created, both bindings, and the save helper.

## Worked example: loading saves from three versions
<!-- bite: 4afdeaa5-f0d9-4fbd-8f2b-8e6e221c89c0 -->

The load branch trusts a slot only when its version matches this build's format.

| Slot contents | Version check | Result |
|---|---|---|
| no file | cast fails / no object | `Best` stays $0$; first run, nothing to ignore |
| `BestScore 6` | $1 == 1$ ✓ | `Best = 6` |
| `BestScore 9` | $2 == 1$ ✗ | ignored whole; `Best` stays $0$ and the log says so |

![A versioned save: write version and score to a file; on load, check the version before trusting anything](../../images/gd-save-flow.svg)

The middle row is the only trusting row. Version 2's `9` might mean something else entirely in its build's format — a version check is not pedantry, it is the difference between reading a save and reading someone else's fields as your own.

## Step 5: the flag
<!-- bite: bb494dc1-5b05-4290-ac06-27b6c646f4da -->

Create `BP_Flag`, parent **Actor**:

- `Pole` (**StaticMeshComponent**): engine cube, scale $(0.06, 0.06, 0.64)$, green material `M_Flag` hex `22C55E`, relative location $(0, 0, 32)$ — a 64 cm pole.
- `Trigger` (**BoxComponent**): extent $(16, 16, 32)$, overlap Pawn only, overlap events on.

Its **On Component Begin Overlap**: cast Other Actor to `BP_Ada`; on success, get the GameMode (**Get Game Mode** → cast `BP_GameMode`) and call its `GameOver` function (Step 6) with `You reached the flag!` — but only if the GameMode's State is `PLAYING` (check the variable before calling; a flag touched during the title screen means nothing).

Place `BP_Flag` at the level's `F` tile $(38, 4)$: location $(1232, 0, 96)$ — feet on that roof's top, pole rising from it.

**Done when** `BP_Flag` compiles and stands at $(1232, 0, 96)$.

## Step 6: states, screens and the pause key
<!-- bite: c2bc1b28-108a-41f4-85f6-644fd00acbe1 -->

Functions on `BP_GameMode` (each sets `State` first, then the screen):

- **`StartGame`** — `State = PLAYING`; Title → Collapsed, HUD → Visible; **Set Game Paused** false; Player Controller **Set Show Mouse Cursor** false. Bind it in BeginPlay to `WBP_Title`'s `StartButton.OnClicked`.
- **`PauseGame`** — `State = PAUSED`; Pause widget → Visible + **Set Keyboard Focus**; Set Game Paused true; mouse cursor true. Bind `ResumeButton.OnClicked` → `ResumeGame`, `RestartButton.OnClicked` → `RestartGame`.
- **`ResumeGame`** — `State = PLAYING`; Pause → Collapsed; Set Game Paused false; mouse cursor false.
- **`GameOver(Result)`** (Text input) — `State = OVER`; `Best = max(Best, AdaScore)`; `Save(Best)`; GameOver widget → Visible with `ResultText` set to the input; Set Game Paused true. Bind `PlayAgainButton.OnClicked` → `RestartGame`.
- **`RestartGame`** — **Open Level** with `/Game/Maps/L_RooftopRunner`. Reloading the map is the clean reset: new pawn, new score, state back to TITLE. (Bind it also to the GameOver screen's button.)

The pause key itself: create `IA_Pause` (Boolean), map **Escape** and **P** in `IMC_Rooftop`. Two listeners, because the world changes under the key:

- On `BP_Ada`, **IA_Pause Started** → cast GameMode → call `PauseGame`. (Fires while playing.)
- On `WBP_Pause`, override **On Key Down**: if the key is Escape or P, call the GameMode's `ResumeGame` (get it via the owning player controller's **Get Game Mode**, cast). (Fires while paused — the widget is focusable, so it still receives keys.)

Finally, the opening frame: in `BP_GameMode.BeginPlay` (Step 4), after creating widgets, **Set Game Paused** true and show the mouse cursor, so the game opens on the title screen with Ada frozen behind it.

**Done when** all five functions exist and compile, both pause listeners are wired, and Play opens on the title screen.

## Step 7: play the whole game
<!-- bite: aab842ed-d4a9-4978-9e5a-80fed43086c6 -->

Save everything and press **Play**. Click **Start Game**: the title collapses, the HUD shows 3 lives and 0/6, and Ada runs. Collect puffs (score climbs), fall in a pit (a life goes, back at spawn), touch the goat's side (same), stomp it (bounce). Press **Esc**: the world freezes, `Paused` shows; **Esc** again resumes. Run to the flag: `You reached the flag!`, best saved. Click **Play Again**: back at the title, fresh lives. Lose all 3 lives in another run: `Out of lives!`. The Output Log shows `Saved best …` at each save.

**Done when** a full run — title, play, pause, flag, game over, restart — works end to end, and the best score survives closing and reopening the editor project.

## Your project so far
<!-- bite: 1105517b-4362-48ba-97af-673be49dcec3 -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── level1.txt
├── ada-sheet.svg / ada-sheet.png
├── make_tones.py / SoundSrc/
├── Config/                    settings, including Paper2D, IMC_Rooftop, sound mix
├── Source/
│   └── RooftopRunner/
│       └── AdaMover.h/.cpp    lesson 04's demonstration (unused in play)
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, TM_Level1, BP_Camera, BP_Goat, 6 × BP_Puff,
    │                          BP_Flag, PlayerStart, Ambient Sound;
    │                          GameMode Override = BP_GameMode
    ├── Blueprints/
    │   ├── BP_Ada             + OnHurt / OnPuffCollected dispatchers
    │   ├── BP_GameMode        state machine, lives, best, save/load, screen control
    │   ├── BP_RooftopSave     SaveGame: BestScore, Version 1
    │   ├── BP_Goat / BP_Puff / BP_Camera / BP_Flag
    ├── UI/
    │   ├── WBP_HUD            Score/Lives/Best/Message setters
    │   ├── WBP_Title          StartButton
    │   ├── WBP_Pause          Resume/Restart, focusable, On Key Down
    │   └── WBP_GameOver       ResultText, PlayAgainButton
    ├── Audio/                 SW_* (SC_SFX/SC_Music), SM_GameMix
    ├── Enums/                 E_GoatState, E_GameState
    ├── Flipbooks/             PB_Idle, PB_Run, PB_Jump, PB_Fall
    ├── Input/                 IA_Move, IA_Jump, IA_Pause, IMC_Rooftop
    ├── Textures/              T_RootTile, ada-sheet
    ├── TS_Rooftop / TM_Level1
    └── Materials/             M_Sky, M_Ada, M_Goat, M_Puff, M_Flag
```

Rooftop Runner is a finished game: title to flag, with saves. Next lesson packages it for other people — a Windows/Linux download on itch.io, because Unreal 5 builds no web export.

## Common pitfalls
<!-- bite: eca3696a-302f-4033-bbda-b73290159418 -->

1. **The pause menu shows but Esc never resumes.** The widget is not **Is Focusable**, or `Set Keyboard Focus` was never called when it showed, so key events go to the (paused) world instead. Focusable + focused is the pair; the Resume button works either way, which hides the bug until you try the key.
2. **Two Ada pawns, or none.** The placed lesson-05 `BP_Ada` instance was left in the level *and* the GameMode spawns its own at the PlayerStart — or the PlayerStart is missing and she spawns at the origin. One spawn path only: GameMode + PlayerStart, instance deleted.
3. **The save loads yesterday's format.** The Version branch was dropped and `BestScore` is trusted from any slot. A version-2 save's fields are not version-1 fields; check `Version == 1` before reading anything, as the worked example's table shows.

## Check your understanding
<!-- bite: 96d6cdb5-efc9-4b81-86ff-d0ca5aaa516c -->

Try each one before you open the answer.

1. <!-- q: mcq id="0a945c16" -->
   A save slot holds `BestScore 9` at Version 2. This build is Version 1. What does the load branch do?

   - [x] Ignores it whole — `Best` stays at its default
   - [ ] Loads 9 — a best score is a best score
   - [ ] Loads 9 and rewrites it as Version 1
   - [ ] Crashes, so the slot must be deleted by hand

   <details><summary>Answer</summary>

   The branch is `Version == 1`: false means the fields are not ours to interpret, so the slot is ignored and `Best` keeps its default. The log line names the version it refused.

   </details>

2. <!-- q: mcq id="b934ba3c" -->
   Why does restarting use Open Level instead of resetting every variable and actor by hand?

   - [x] Reloading the map rebuilds pawn, score, goats and state from the level definition — the clean reset, with nothing left half-reset
   - [ ] Open Level is the only node that can change widgets
   - [ ] Resetting variables by hand cannot change Lives
   - [ ] It preserves the save file between runs

   <details><summary>Answer</summary>

   A reload reconstructs the whole run from saved definitions — every actor, dispatcher binding and widget recreated consistently. Hand-resetting must remember every piece of state, and the one forgotten piece (a destroyed goat, a stale score) becomes next run's bug.

   </details>

3. <!-- q: open id="8197d474" -->
   Esc pauses the game from Ada's input event, but resumes it from the pause widget's key event. In your own words, why are there two listeners for one key?

   <details><summary>Answer</summary>

   Model answer: Set Game Paused freezes the world, including Ada's input events — while paused she never hears the key. The focusable pause widget still receives key input in that state, so it owns the resume half. Each listener covers the half of the toggle its owner is alive for.

   </details>

## Before moving on
<!-- bite: fc12768e-694f-496c-8322-8976c0836091 -->

You're done when a full run works end to end — title, play, pause and resume by Esc, flag, game over, restart — and the best score reloads after reopening the project.

**Next:** [[game-development/engines/unreal/13-shipping-rooftop-runner|Shipping Rooftop Runner]]. The game is finished; next it becomes a downloadable build on an itch.io page.

## About this lesson
<!-- bite: a810ebec-779c-4c1d-8c51-524a519f658e -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so node and widget names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
