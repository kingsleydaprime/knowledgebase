---
id: 6529fc4c-ae0b-419b-a221-54a1ad7f01f7
---

# Menus, the HUD and Saving

**A game isn't finished until it can start, pause and end.**

## Before you start
<!-- bite: dce00f2e-12e4-40e5-a411-a19117e6f434 -->

You have [[game-development/engines/unity/10-sound-and-volume|lesson 10]]'s game: it starts playing immediately, hurts log to the Console, and there is no way to finish a run except closing the game. [[game-development/16-game-states-and-menus|Core lesson 16]] designed these screens as a state machine, and [[game-development/17-saving-progress|core lesson 17]] the versioned save; this lesson builds both.

After this lesson you will be able to:

- build HUD labels and menu screens from a Canvas with TextMeshPro text and Buttons;
- pause the world with `Time.timeScale = 0` while menus stay interactive;
- save a versioned best score as JSON to the persistent data path, and ignore saves from other versions.

## What a game state machine is
<!-- bite: ca450ea2-927e-44e1-b2db-889fc45bed09 -->

What decides whether the world moves or the pause menu shows?

![The game's screens as states: title to playing, playing to paused and back, playing to game over, and restart from pause or game over](../../images/gd-modes.svg)

Four states, and every transition is a named function in GameManager: `StartGame()`, the pause toggle, `GameOver(result)`, `RestartGame()`. The screens are UI panels shown or hidden by state; the score and lives are labels updated by `UpdateHud()`. Nothing in Player, Goat or LevelBuilder changes its behaviour — they already announce events, and GameManager now has somewhere visible to put them.

Unity's pause is one number: `Time.timeScale`. At 0 the fixed steps stop (physics and `FixedUpdate` halt, the world freezes mid-jump), `Update` still runs with `deltaTime` 0, and UI input still works, so menus stay clickable while the world sleeps. AudioSources are unaffected — the music plays through the title screen, as intended here.

The player also gets a flag to finish at, and the best score is saved to a file in `Application.persistentDataPath`, so it's still there the next time the game opens.

## Terms used in this lesson
<!-- bite: e3882043-67ab-4f7f-b818-7aa6de2696e9 -->

1. **Canvas**: A Canvas is Unity's screen-space UI root: everything under it is drawn on screen in fixed positions regardless of cameras. The camera following Ada never carries the score away.
2. **TextMeshProUGUI**: A TMP label is the UI text component (`TextMeshProUGUI`): text, font size and colour set in the Inspector, rewritten from code by assigning `.text`.
3. **timeScale**: `Time.timeScale` scales all game time: 1 is normal speed, 0 stops `FixedUpdate` and physics (the world freezes) while `Update` and UI keep running. It persists across scene loads — set it back to 1 before reloading, or the fresh scene starts frozen.
4. **persistentDataPath**: `Application.persistentDataPath` is the per-user folder that stays writable in a built game (the place saves belong; `Assets`/`res://` equivalents are read-only once built). JSON written there survives closing the game.

## Step 1: the Canvas and HUD labels
<!-- bite: d7d24124-7155-4967-bcab-2d8856ca3343 -->

1. **GameObject → UI → Canvas**. Rename it `UI`. Its Canvas Scaler: **UI Scale Mode → Scale With Screen Size**, **Reference Resolution** $(640,\ 352)$ — so the anchor numbers below are the game's pixels at any window size. (If Unity offers to import TextMeshPro essentials, accept: the template's TMP package needs its font asset once. The Universal 2D template usually ships it already imported.)
2. Under `UI`, create three **UI → Text - TextMeshPro** labels and set text as placeholders, anchored top-left (**Anchor Preset** top-left, the small square stack in the Rect Transform) with these offsets:
   - `ScoreLabel` "Puff-puff: 0 / 6", Pos X 8, Pos Y −8;
   - `LivesLabel` "Lives: 3", Pos Y −28;
   - `BestLabel` "Best: 0", Pos Y −48.
   
   Give all three a dark blue font colour (hex `1A3366`) so they read on the sky.
3. A fourth, `MessageLabel`: anchor **Middle Center**, size 400 × 24, **Horizontal Alignment** Center, text empty.

All four are children of `UI` — the Canvas must be active for any of them to draw, and they inherit nothing from cameras. With GameManager wiring them in Step 5 their placeholder text is rewritten every frame of meaning.

**Done when** `UI` holds four TMP labels at those positions.

## Step 2: the three screens
<!-- bite: e081314a-d4ca-406a-84d3-399ddd684763 -->

Build each screen the same way: a **UI → Panel** (Image component, colour hex `0D1426` with **Alpha** 0.65 — the translucent dark slab), stretched to fill the Canvas (**Anchor Preset** stretch-stretch, offsets 0), containing centred labels and buttons:

- `TitleScreen`: a TMP label "Rooftop Runner" (font size 32), a **UI → Button** `StartButton` ("Start Game"), and a label "A/D or arrows run · Space jump · Esc pause".
- `PauseMenu`: **uncheck its active checkbox** so it starts hidden. Label "Paused", buttons `ResumeButton` ("Resume") and `RestartButton` ("Restart").
- `GameOverScreen`: inactive. Label `ResultLabel` ("Out of lives!"), button `PlayAgainButton` ("Play Again").

Buttons are wired in code (Step 5), so leave their On Click lists empty. Centring: select each child and use the **Anchor Preset** middle-center, then-drag offsets — precise pixels do not matter, readable stack does; a **Vertical Layout Group** on the panel with spacing 10 makes the stack automatic if you would rather align containers than drag.

**Done when** `UI` holds the four labels and three screens, with `PauseMenu` and `GameOverScreen` inactive (greyed in the Hierarchy).

## Step 3: the flag
<!-- bite: a89f3471-f2ed-4b07-85c0-298ae6101f2a -->

The `F` cell of the level finally gets its object. Create `Flag.cs`:

```csharp
using System;
using UnityEngine;

public class Flag : MonoBehaviour
{
    public event Action Reached;

    void OnTriggerEnter2D(Collider2D other)
    {
        if (other.CompareTag("Player"))
            Reached?.Invoke();
    }
}
```

In `LevelBuilder`, add the event and an `F` branch beside `G` and `*` in the placement loop:

```csharp
    public event Action FlagReached;

    // in the loop:
                else if (row[x] == 'F')
                {
                    var flag = new GameObject("Flag");
                    flag.transform.position = _cell_centre(x, y);
                    var pole = flag.AddComponent<SpriteRenderer>();
                    pole.sprite = _solid_sprite(6, 36, new Color32(51, 204, 76, 255));
                    flag.transform.position += new Vector3(0f, 0.08f, 0f);
                    var col = flag.AddComponent<BoxCollider2D>();
                    col.isTrigger = true;
                    col.size = new Vector2(0.16f, 0.36f);
                    flag.AddComponent<Flag>().Reached += () => FlagReached?.Invoke();
                    flag.transform.SetParent(transform);
                }
```

with the small helper (the same solid-texture trick as [[game-development/engines/unity/02-your-first-scene|lesson 02]], kept in one place now):

```csharp
    Sprite _solid_sprite(int w, int h, Color32 color)
    {
        var texture = new Texture2D(w, h);
        var pixels = new Color32[w * h];
        for (int i = 0; i < pixels.Length; i++)
            pixels[i] = color;
        texture.SetPixels32(pixels);
        texture.Apply();
        return Sprite.Create(texture, new Rect(0, 0, w, h),
            new Vector2(0.5f, 0.5f), 100f);
    }
```

Attach `Flag` by code (`AddComponent`) rather than dragging a prefab: the flag is built once, at one cell, like the Godot build builds it. Its pole sprite is 6 × 36 px centred on the cell — the $+0.08$ lifts its centre so the pole's base sits in the cell rather than sinking half below the roofline.

**Done when** pressing Play shows a green pole at the level's right end (reach it later in this lesson to test the win).

## Step 4: the pause action
<!-- bite: 48cdcf18-29c7-4818-9092-14479a0fcb30 -->

GameManager creates its own action in code, [[game-development/engines/unity/05-jumping-that-feels-good|lesson 05]]'s pattern: `pause`, Button, bindings `<Keyboard>/escape` and `<Keyboard>/p`, enabled in `OnEnable`, disposed in `OnDisable`, with its `performed` callback toggling pause. (The full listing is Step 5; this step is why the toggle works even while `Time.timeScale` is 0 — input callbacks run on the unscaled clock, and GameManager's own `Update` still runs, so the manager can always unpause itself.)

**Done when** the action exists in code (Step 5 compiles).

## Step 5: states, HUD and the save file in GameManager
<!-- bite: d0882fb2-5daf-4466-afb6-5b8be52fc05f -->

Replace `GameManager.cs` with the whole file ([[game-development/engines/unity/09-goats|lesson 09]]–[[game-development/engines/unity/10-sound-and-volume|lesson 10]]'s wiring, plus the state machine):

```csharp
using System;
using System.IO;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

public class GameManager : MonoBehaviour
{
    enum State { Title, Playing, Paused, Over }

    [Serializable]
    class SaveData
    {
        public int version = 1;
        public int best;
    }

    static bool _autoStart;   // survives the scene reload in RestartGame()

    // Lesson 10's slots — drag the mixer and five AudioSources here:
    public AudioMixer mixer;
    public AudioSource jumpSfx;
    public AudioSource puffSfx;
    public AudioSource stompSfx;
    public AudioSource hurtSfx;
    public AudioSource musicPlayer;

    // Step 1–2's UI — drag the components here:
    public TMP_Text scoreLabel;
    public TMP_Text livesLabel;
    public TMP_Text bestLabel;
    public TMP_Text messageLabel;
    public TMP_Text resultLabel;
    public GameObject titleScreen;
    public GameObject pauseMenu;
    public GameObject gameOverScreen;
    public Button startButton;
    public Button resumeButton;
    public Button restartButton;
    public Button playAgainButton;

    State _state = State.Title;
    int _score;
    int _lives = 3;
    int _best;
    PlayerController _player;
    InputAction _pause;

    string SavePath => Path.Combine(Application.persistentDataPath,
        "rooftop-runner.json");

    void OnEnable()
    {
        _pause = new InputAction("pause", InputActionType.Button,
            binding: "<Keyboard>/escape");
        _pause.AddBinding("<Keyboard>/p");
        _pause.performed += _ => _toggle_pause();
        _pause.Enable();
    }

    void OnDisable()
    {
        _pause?.Dispose();
    }

    void Start()
    {
        var level = GetComponent<LevelBuilder>();
        foreach (var goat in level.Goats)
        {
            goat.Stomped += _on_goat_stomped;
            goat.TouchedPlayer += _on_goat_touched;
        }
        foreach (var puff in level.Puffs)
            puff.Collected += _on_puff_collected;
        level.FlagReached += _on_flag_reached;

        _player = GameObject.FindWithTag("Player").GetComponent<PlayerController>();
        _player.Hurt += _on_player_hurt;
        _player.Jumped += () => jumpSfx.Play();

        var sfxGroup = mixer.FindMatchingGroups("SFX")[0];
        jumpSfx.outputAudioMixerGroup = sfxGroup;
        puffSfx.outputAudioMixerGroup = sfxGroup;
        stompSfx.outputAudioMixerGroup = sfxGroup;
        hurtSfx.outputAudioMixerGroup = sfxGroup;
        musicPlayer.outputAudioMixerGroup = mixer.FindMatchingGroups("Music")[0];

        jumpSfx.clip = SoundBank.Tone(520f, 0.15f);
        puffSfx.clip = SoundBank.Tone(880f, 0.12f);
        stompSfx.clip = SoundBank.Tone(140f, 0.20f, 22050, 0.7f);
        hurtSfx.clip = SoundBank.Tone(220f, 0.25f, 22050, 0.6f);
        musicPlayer.clip = SoundBank.Melody();
        musicPlayer.loop = true;
        musicPlayer.Play();

        startButton.onClick.AddListener(StartGame);
        resumeButton.onClick.AddListener(ResumeGame);
        restartButton.onClick.AddListener(RestartGame);
        playAgainButton.onClick.AddListener(RestartGame);

        LoadGame();
        UpdateHud();
        if (_autoStart)
        {
            _autoStart = false;
            StartGame();
        }
        else
        {
            Time.timeScale = 0f;   // title screen, world frozen behind it
        }
    }

    public void StartGame()
    {
        _score = 0;
        _lives = 3;
        _player.ResetToSpawn();
        UpdateHud();
        titleScreen.SetActive(false);
        gameOverScreen.SetActive(false);
        pauseMenu.SetActive(false);
        messageLabel.text = "Reach the flag!";
        EventSystem.current.SetSelectedGameObject(null);
        _state = State.Playing;
        Time.timeScale = 1f;
    }

    public void ResumeGame()
    {
        pauseMenu.SetActive(false);
        EventSystem.current.SetSelectedGameObject(null);
        _state = State.Playing;
        Time.timeScale = 1f;
    }

    public void RestartGame()
    {
        _autoStart = true;
        Time.timeScale = 1f;   // timeScale survives scene loads — reset it first
        SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
    }

    void GameOver(string result)
    {
        _state = State.Over;
        resultLabel.text = result;
        gameOverScreen.SetActive(true);
        messageLabel.text = "";
        _best = Mathf.Max(_best, _score);
        SaveGame();
        Time.timeScale = 0f;
    }

    void _toggle_pause()
    {
        if (_state == State.Playing)
        {
            _state = State.Paused;
            pauseMenu.SetActive(true);
            Time.timeScale = 0f;
        }
        else if (_state == State.Paused)
        {
            ResumeGame();
        }
    }

    void _on_player_hurt()
    {
        hurtSfx.Play();
        _lives -= 1;
        UpdateHud();
        if (_lives <= 0)
            GameOver("Out of lives!");
        else
            SaveGame();
    }

    void _on_flag_reached()
    {
        if (_state == State.Playing)
            GameOver("You made it!");
    }

    void _on_goat_stomped(PlayerController player)
    {
        player.StompBounce();
        stompSfx.Play();
    }

    void _on_goat_touched(PlayerController player)
    {
        player.TakeHurt();
    }

    void _on_puff_collected(Puff puff)
    {
        _score++;
        puffSfx.Play();
        UpdateHud();
    }

    void UpdateHud()
    {
        scoreLabel.text = $"Puff-puff: {_score} / 6";
        livesLabel.text = $"Lives: {_lives}";
        bestLabel.text = $"Best: {_best}";
    }

    void SaveGame()
    {
        var data = new SaveData { best = _best };
        File.WriteAllText(SavePath, JsonUtility.ToJson(data));
        Debug.Log($"Saved best {_best}");
    }

    void LoadGame()
    {
        if (!File.Exists(SavePath))
            return;
        var data = JsonUtility.FromJson<SaveData>(File.ReadAllText(SavePath));
        if (data.version != 1)
        {
            Debug.Log("Old save ignored");
            return;
        }
        _best = data.best;
    }
}
```

Then drag the Step 1–2 components into GameManager's slots on the `Level` GameObject, and save the scene. One prerequisite from [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]]'s build list arrives early: **`Main` must be in Build Settings** (File → Build Settings → Scenes In Build) or `LoadScene` cannot find it — add it now (Open Scene → Add). (The Godot build's static carried `auto_start` across a scene reload; a C# `static` field does the same job for the same reason: reloads free instances, not the class.)

Read the pieces that bite. `RestartGame()` reloads the current scene — the clean way to reset every goat and puff — but a reload lands back on the title screen, so the static `_autoStart` carries "just start" across the reload. `Time.timeScale = 1f` before the reload is load-bearing: timeScale is a global that survives the load, so a forgotten reset starts the new run frozen. `SetSelectedGameObject(null)` in `StartGame()` matters: a clicked Start button keeps keyboard selection, and the spacebar that jumps would otherwise also "click" the hidden button. And `SaveGame()` stores only the best score, under an explicit `version` field: [[game-development/17-saving-progress|core lesson 17]]'s rule is that a save from another version is ignored, never crashed on, and `LoadGame()` shows it.

![A versioned save: write version, score and settings to a file; on load, check the version before trusting anything](../../images/gd-save-flow.svg)

Save and press **Play**. Title screen first, world frozen behind it. Start: run, collect, hurt (lives drop, respawn), Esc pauses, Resume continues, Restart reloads straight into a fresh run. Reach the flag at the level's right end to win; lose all lives to game over; Play Again restarts either way. Close and reopen the game: Best remembers.

**Done when** every button works from its screen, pause freezes Ada mid-jump, and Best survives a restart of the game.

## Worked example: loading saves from three versions
<!-- bite: bcae6654-4aef-49df-911d-c4f85345b19d -->

`LoadGame()` traced on the three files it can meet at `rooftop-runner.json` in the persistent data path:

| File on disk | `File.Exists` | Version check | Result |
|---|---|---|---|
| (no file) | false | skipped | `_best` stays 0, silent |
| `{"version":1,"best":4}` | true | $1 = 1$ ✓ | `_best = 4`, HUD shows Best: 4 |
| `{"version":2,"best":9}` | true | $2 \ne 1$ ✗ | "Old save ignored", `_best` stays 0 |

The third row is the whole point of the version field. A future save with new fields (settings, unlocks) bumps the version; old code reading a new file ignores it instead of misreading it, and new code reading an old file starts clean rather than crashing on missing keys.

## Your project so far
<!-- bite: 1108c9d1-1e63-4838-aed0-e1cc5a52c047 -->

```text
rooftop-runner/
├── Assets/Flag.cs               trigger, event Reached
├── Assets/GameManager.cs        state machine, HUD, JSON save/load, flag
├── Assets/LevelBuilder.cs       + F placement, FlagReached event
└── Assets/Scenes/Main.unity     + UI Canvas (HUD + 3 screens), Main in Build Settings
```

## Common pitfalls
<!-- bite: 10ca1bed-d8b6-464e-98ef-068c546569c4 -->

1. **Buttons do nothing while paused.** The click handlers are connected, but the UI's EventSystem/`Update` path is fine at timeScale 0 — so check instead that the buttons' parents are **active**: an inactive screen's buttons receive nothing, and `PauseMenu` shown by `_toggle_pause` must have been set active (Step 2 left it inactive on purpose). The other classic: the scene was reloaded with timeScale still 0 and every button on the *fresh* title screen looks dead — see the `RestartGame` reset.
2. **Pressing Space on the title screen starts, replays, or clicks invisibly.** The Start button kept keyboard selection after the click. `SetSelectedGameObject(null)` in `StartGame()` (and `ResumeGame()`) drops it so Space is only ever a jump.
3. **The save never persists in the built game.** The path was under `Assets` (read-only once built, and the editor's copy is not the player's). `Application.persistentDataPath` is the writable per-user folder — that is where saves belong. In the editor it resolves to a folder under the user's AppData/`~/.config`; the Console log line on save tells you it fired.

## Check your understanding
<!-- bite: c6c7aa2c-44e2-4be4-8b85-ca862747bf36 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c122ee7b" -->
   Why does `RestartGame()` set `Time.timeScale = 1f` *before* loading the scene?

   - [x] timeScale is global and survives scene loads; without the reset the reloaded scene would start frozen at the title screen's 0
   - [ ] LoadScene refuses to run while timeScale is 0
   - [ ] The reload needs a running physics step to free the old scene
   - [ ] timeScale is per-scene and resets itself, so it is only housekeeping

   <details><summary>Answer</summary>

   `Time.timeScale` lives outside any scene. Reloading into the title state (which sets it back to 0 in `Start` if `_autoStart` was forgotten) or a fresh run would inherit the old value — resetting first, then letting `StartGame()` drive the state, keeps exactly one owner of the number. The static `_autoStart` is what makes the reloaded scene skip the title.

   </details>

2. <!-- q: mcq id="b915b577" -->
   A save file with `version=2` exists (written by a newer build). This build's `LoadGame()` runs. What happens?

   - [x] It logs "Old save ignored" and keeps `_best = 0`
   - [ ] It loads `best` anyway, because the field exists
   - [ ] It crashes reading an unknown version
   - [ ] It overwrites the file with version 1

   <details><summary>Answer</summary>

   The version check fails ($2 \ne 1$), so the file is ignored whole and defaults stand. Trusting unknown-version data is how saves corrupt games.

   </details>

3. <!-- q: open id="f85db747" -->
   `RestartGame()` uses a static `_autoStart` to skip the title screen after `LoadScene`. Why does a plain instance field not work here?

   <details><summary>Answer</summary>

   Model answer: loading the scene destroys the current GameManager instance and creates a new one, so instance fields reset with it — `_autoStart` would be false again and the game would land on the title screen. Static fields belong to the class, not the instance, and survive the reload; `Start()` reads it once, clears it, and starts.

   </details>

## Before moving on
<!-- bite: 0c35af07-a6d7-4eba-abbe-7e7fc259d336 -->

You're done when you can play a full loop — title, run, pause, restart, win at the flag, lose on lives, best saved across sessions — without touching the editor.

**Next:** [[game-development/engines/unity/12-shipping-rooftop-runner|Shipping Rooftop Runner]]. The game is complete; next it becomes a Windows executable and a web build on itch.io, the same finish every other subject's Rooftop Runner gets.

## About this lesson
<!-- bite: 62b21222-0952-4ec2-95e2-5f66f264dadd -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names and editor steps may differ a little between versions. The `JsonUtility`, `Time.timeScale` and `persistentDataPath` calls are Unity 6 API as documented.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
