---
id: 18c2504f-2f04-4428-bb71-3b93efd11414
---

# Menus, the HUD and Saving

**Pausing a game means stopping the world while the menu keeps working.**

## Before you start
<!-- bite: 094db531-2754-43b8-9281-8e9e6e08056f -->

You have [[game-development/engines/godot/10-sound-and-volume|lesson 10]]'s game: it starts playing immediately, hurts print to Output, and there is no way to finish a run except closing the game. [[game-development/16-game-states-and-menus|Core lesson 16]] designed these screens as a state machine, and [[game-development/17-saving-progress|core lesson 17]] the versioned save; this lesson builds both.

After this lesson you will be able to:

- build HUD labels and menu screens from `Control` nodes under a `CanvasLayer`;
- pause the world with `get_tree().paused` while menus stay alive, using process modes;
- save a versioned best score with `ConfigFile` to `user://`, and ignore saves from other versions.

## What a game state machine is
<!-- bite: b9771df8-802e-4f15-b2a0-d4313f0b6f9e -->

What decides whether the world moves or the pause menu shows?

![The game's screens as states: title to playing, playing to paused and back, playing to game over, and restart from pause or game over](../../images/gd-modes.svg)

Four states, and every transition is a named function in Main: `start_game()`, the pause toggle, `game_over(result)`, `restart_game()`. The screens are Control trees shown or hidden by state; the score and lives are labels updated by `update_hud()`. Nothing in Player or Goat changes its behaviour — they already announce events, and Main now has somewhere visible to put them.

The player also gets a flag to finish at, and the best score is saved to a file in `user://`, so it's still there the next time the game opens.

## Terms used in this lesson
<!-- bite: 6b4b17e8-8e2b-445c-9f50-2e29d2696598 -->

1. **CanvasLayer**: A CanvasLayer draws its children on a screen layer above the game world, unaffected by cameras. HUD labels and menus live on one, so the camera following Ada never carries the score away.
2. **Control**: A Control is Godot's UI node: labels, buttons, panels. Controls size themselves by anchors to their parent — "Full Rect" means fill the screen at any window size.
3. **Process mode**: Process mode decides whether a node runs while the tree is paused. `Inherit` nodes pause with the world; `Always` nodes (menus, pause handling) keep working.
4. **ConfigFile**: A ConfigFile is Godot's key-value save format: sections and keys (`game` → `best`), written with `set_value()` and read back with `get_value()`. Saves go to `user://`, the per-user folder that stays writable in an exported game.

## Step 1: the pause action and process modes
<!-- bite: 07459d30-1204-4470-b9d1-aace56acb668 -->

1. In the Input Map add a `pause` action: **Escape** and **P**.
2. Select the `Main` root in `main.tscn`: in the Inspector under **Process**, set **Mode** to **Always**.
3. Add a **CanvasLayer** child of `Main`, rename it `UI`, and set its **Process Mode** to **Always** too.

Main is the game manager — it must hear the pause key while the world is paused, so it runs Always. Player, goats and tiles stay `Inherit` and freeze. Music is a child of Main, so it inherits Always and plays through the title and pause screens; that is intended here.

**Done when** Main and UI both show Process Mode Always in the Inspector.

## Step 2: HUD labels
<!-- bite: 84157d94-9d69-4fef-bb9c-ed0aa358c998 -->

Under `UI`, add three **Label** children and set their text as placeholders: `ScoreLabel` ("Puff-puff: 0 / 6", offsets Left 8, Top 8), `LivesLabel` ("Lives: 3", Top 28), `BestLabel` ("Best: 0", Top 48). Give them a dark blue font colour (Theme Overrides → Font Color, hex `1A3366`) so they read on the sky. Add a fourth, `MessageLabel`, with **Anchors Preset: Center**, offsets making it 400 × 24 around the centre, **Horizontal Alignment: Center**, text empty.

**Done when** four labels exist under UI at those positions (values are placeholders; code rewrites them).

## Step 3: the three screens
<!-- bite: 81105c49-a193-4dcc-b210-3a7f1f8fb9fa -->

Build each screen the same way: a **Control** with Anchors Preset **Full Rect**, containing a **ColorRect** (Anchors Full Rect, colour hex `0D1426` with alpha A6 — type the 8-digit hex `0D1426A6`), then a **CenterContainer** (Full Rect) holding a **VBoxContainer** with the labels and buttons stacked inside.

- `TitleScreen`: a Label "Rooftop Runner" (Theme Overrides → Font Sizes → Font Size 32), a Button `StartButton` ("Start Game"), and a Label "A/D or arrows run · Space jump · Esc pause".
- `PauseMenu`: untick its **Visible** so it starts hidden. Label "Paused", Button `ResumeButton` ("Resume"), Button `RestartButton` ("Restart").
- `GameOverScreen`: untick **Visible**. Label `ResultLabel` ("Out of lives!"), Button `PlayAgainButton` ("Play Again").

**Done when** `UI` holds the four labels and three screens, with `PauseMenu` and `GameOverScreen` hidden.

## Step 4: a reset Ada can reuse
<!-- bite: b2fed870-c5b0-42a5-a594-1950193e7a66 -->

In `player.gd`, split `hurt()` so restarting can use the same reset without the signal: replace `hurt()`'s body with a call, and add `reset_to_spawn()` above it:

```gdscript
func reset_to_spawn() -> void:
	global_position = spawn_position
	velocity = Vector2.ZERO
	coyote_timer = 0.0
	buffer_timer = 0.0

func hurt() -> void:
	reset_to_spawn()
	hurt.emit()
```

**Done when** `player.gd` compiles and a pit fall still respawns Ada exactly as in [[game-development/engines/godot/09-goats|lesson 09]].

## Step 5: the flag
<!-- bite: ef17ea98-3a10-4e19-8137-e5a2d9fdfc9a -->

In `_place_level()`, add an `F` branch beside `G` and `*`. The flag is built in code — an `Area2D` with a green stripe for a pole and a rectangle shape:

```gdscript
			elif row[x] == "F":
				var flag := Area2D.new()
				flag.position = Vector2(x * TILE_SIZE + 16, y * TILE_SIZE + 16)
				var pole := ColorRect.new()
				pole.position = Vector2(-3, -20)
				pole.size = Vector2(6, 36)
				pole.color = Color(0.2, 0.8, 0.3)
				flag.add_child(pole)
				var flag_shape_node := CollisionShape2D.new()
				var rect := RectangleShape2D.new()
				rect.size = Vector2(16, 36)
				flag_shape_node.shape = rect
				flag.add_child(flag_shape_node)
				add_child(flag)
				flag.body_entered.connect(_on_flag_entered)
```

**Done when** the level's `F` cell grows a green pole in game (reach it later in this lesson to test the win).

## Step 6: states, HUD and the save file in Main
<!-- bite: 902cc439-1150-43e6-a7e8-89645a08729f -->

Add to `main.gd`, at the top with the other variables:

```gdscript
enum State { TITLE, PLAYING, PAUSED, OVER }
const SAVE_PATH := "user://rooftop-runner.cfg"
static var auto_start := false

var state: State = State.TITLE
var lives := 3
var best := 0
```

In `_ready()`, after the music starts, add the button wiring, the save load, and the opening state:

```gdscript
	$Player.hurt.connect(_on_player_hurt)
	$UI/TitleScreen/CenterContainer/VBoxContainer/StartButton.pressed.connect(start_game)
	$UI/PauseMenu/CenterContainer/VBoxContainer/ResumeButton.pressed.connect(resume_game)
	$UI/PauseMenu/CenterContainer/VBoxContainer/RestartButton.pressed.connect(restart_game)
	$UI/GameOverScreen/CenterContainer/VBoxContainer/PlayAgainButton.pressed.connect(restart_game)
	load_game()
	update_hud()
	if auto_start:
		auto_start = false
		start_game()
	else:
		get_tree().paused = true
```

Then add the state functions, replacing `_on_player_hurt()` from [[game-development/engines/godot/09-goats|lesson 09]] (it keeps its sound, and now spends a life):

```gdscript
func start_game() -> void:
	score = 0
	lives = 3
	$Player.reset_to_spawn()
	update_hud()
	$UI/TitleScreen.visible = false
	$UI/GameOverScreen.visible = false
	$UI/PauseMenu.visible = false
	$UI/MessageLabel.text = "Reach the flag!"
	get_viewport().gui_release_focus()
	state = State.PLAYING
	get_tree().paused = false

func resume_game() -> void:
	$UI/PauseMenu.visible = false
	state = State.PLAYING
	get_tree().paused = false

func restart_game() -> void:
	auto_start = true
	get_tree().paused = false
	get_tree().reload_current_scene()

func game_over(result: String) -> void:
	state = State.OVER
	$UI/GameOverScreen/CenterContainer/VBoxContainer/ResultLabel.text = result
	$UI/GameOverScreen.visible = true
	$UI/MessageLabel.text = ""
	best = maxi(best, score)
	save_game()
	get_tree().paused = true

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		if state == State.PLAYING:
			state = State.PAUSED
			$UI/PauseMenu.visible = true
			get_tree().paused = true
		elif state == State.PAUSED:
			resume_game()

func _on_player_hurt() -> void:
	$HurtSfx.play()
	lives -= 1
	update_hud()
	if lives <= 0:
		game_over("Out of lives!")
	else:
		save_game()

func _on_flag_entered(body: Node2D) -> void:
	if state == State.PLAYING and body.is_in_group("player"):
		game_over("You made it!")

func update_hud() -> void:
	$UI/ScoreLabel.text = "Puff-puff: %d / 6" % score
	$UI/LivesLabel.text = "Lives: %d" % lives
	$UI/BestLabel.text = "Best: %d" % best

func save_game() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("game", "version", 1)
	cfg.set_value("game", "best", best)
	var err := cfg.save(SAVE_PATH)
	print("Saved best ", best, " (error ", err, ")")

func load_game() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SAVE_PATH) != OK:
		return
	if int(cfg.get_value("game", "version", 0)) != 1:
		print("Old save ignored")
		return
	best = int(cfg.get_value("game", "best", 0))
```

And add `update_hud()` as the last line of `_on_puff_collected()`.

![A versioned save: write version, score and settings to a file; on load, check the version before trusting anything](../../images/gd-save-flow.svg)

Read the pieces that bite. `restart_game()` reloads the current scene — the clean way to reset every goat and puff — but a reload lands back on the title screen, so `static var auto_start` (which survives scene reloads, unlike instance variables) carries "just start" across the reload. `save_game()` stores only the best score, under an explicit `version` key: [[game-development/17-saving-progress|core lesson 17]]'s rule is that a save from another version is ignored, never crashed on, and `load_game()` shows it. `gui_release_focus()` in `start_game()` matters: a clicked Start button keeps keyboard focus, and the spacebar that jumps would otherwise also "click" the hidden button.

Save and press **F5**. Title screen first, world frozen behind it. Start: run, collect, hurt (lives drop, respawn), Esc pauses, Resume continues, Restart reloads straight into a fresh run. Reach the flag at the level's right end to win; lose all lives to game over; Play Again restarts either way. Close and reopen the game: Best remembers.

**Done when** every button works from its screen, pause freezes Ada mid-jump, and Best survives a restart of the game.

## Worked example: loading saves from three versions
<!-- bite: 3b542be5-9340-4f8a-a59f-f342bfbf7f18 -->

`load_game()` traced on the three files it can meet at `user://rooftop-runner.cfg`:

| File on disk | `load()` | Version check | Result |
|---|---|---|---|
| (no file) | error | skipped | `best` stays 0, silent |
| `version=1, best=4` | OK | $1 = 1$ ✓ | `best = 4`, HUD shows Best: 4 |
| `version=2, best=9` | OK | $2 \ne 1$ ✗ | "Old save ignored", `best` stays 0 |

The third row is the whole point of the version key. A future save with new fields (settings, unlocks) bumps the version; old code reading a new file ignores it instead of misreading it, and new code reading an old file starts clean rather than crashing on missing keys.

## Your project so far
<!-- bite: 736a7aa2-5f79-4649-8f74-ae814d103723 -->

```text
rooftop-runner/
├── main.tscn           Main (Always) → Sky, TileMapLayer, UI, Player, sfx players
│                       UI (CanvasLayer, Always) → HUD labels,
│                       TitleScreen, PauseMenu, GameOverScreen
├── main.gd             state machine, HUD, save/load, flag
└── player.gd           reset_to_spawn() shared by hurt and restart
```

## Common pitfalls
<!-- bite: 17145444-7bce-4420-9168-9d71d9caec3d -->

1. **Buttons do nothing while paused.** The `UI` CanvasLayer (or the button's ancestors) is still `Inherit`, so the whole UI froze with the world. Menus that must work during pause are `Always` — that is what process modes are for.
2. **Pressing Space on the title screen starts, replays, or clicks invisibly.** The Start button kept focus after the click. `gui_release_focus()` in `start_game()` (and `resume_game()`) drops it so Space is only ever a jump.
3. **The save never persists in the exported game.** The path was `res://...`, which is read-only once exported. `user://` is the writable per-user folder — that is where saves belong.

## Check your understanding
<!-- bite: eee8bdbd-7a88-48e4-b854-b1089076377b -->

Try each one before you open the answer.

1. <!-- q: mcq id="53c57813" -->
   Why is `Main`'s process mode set to **Always** while the Player stays **Inherit**?

   - [x] Main handles the pause key and must run while the world is paused; the Player should freeze
   - [ ] Always nodes run faster, and Main does the most work
   - [ ] Inherit nodes cannot receive signals
   - [ ] The editor requires the root to be Always

   <details><summary>Answer</summary>

   Pause is handled in Main's `_input`. If Main paused with the world, Escape could never resume the game. The Player freezing is the point of pausing, so it stays Inherit.

   </details>

2. <!-- q: mcq id="873b6bee" -->
   A save file with `version=2` exists (written by a newer build). This build's `load_game()` runs. What happens?

   - [x] It prints "Old save ignored" and keeps `best = 0`
   - [ ] It loads `best` anyway, because the key exists
   - [ ] It crashes reading an unknown version
   - [ ] It overwrites the file with version 1

   <details><summary>Answer</summary>

   The version check fails ($2 \ne 1$), so the file is ignored whole and defaults stand. Trusting unknown-version data is how saves corrupt games.

   </details>

3. <!-- q: open id="2d543e04" -->
   `restart_game()` uses a `static var auto_start` to skip the title screen after `reload_current_scene()`. Why does a plain instance variable not work here?

   <details><summary>Answer</summary>

   Model answer: reloading the scene frees the current Main instance and creates a new one, so instance variables reset with it — `auto_start` would be false again and the game would land on the title screen. Static variables belong to the script, not the instance, and survive the reload; `_ready()` reads it once, clears it, and starts.

   </details>

## Before moving on
<!-- bite: df695018-2c38-49a9-ab17-4a50192ceae9 -->

You're done when you can play a full loop — title, run, pause, restart, win at the flag, lose on lives, best saved across sessions — without touching the editor.

**Next:** [[game-development/engines/godot/12-shipping-rooftop-runner|Shipping Rooftop Runner]]. The game is complete; next it becomes a Windows executable and a web build on itch.io, the same finish every other subject's Rooftop Runner gets.

## About this lesson
<!-- bite: b285089b-31ad-437b-9f98-9f76371864d3 -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names and editor steps may differ a little between versions. The `ConfigFile` calls were checked against the Godot stable docs on 2026-12-12.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
