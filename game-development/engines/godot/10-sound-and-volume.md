---
id: 67c71a15-1ac6-4e23-bf9a-1e252348de35
---

# Sound and Volume

**A computer can make its own sounds out of numbers.**

## Before you start
<!-- bite: 058c4341-afe2-4aaa-b458-ce87d5aaa1f2 -->

You have [[game-development/engines/godot/09-goats|lesson 09]]'s game: goat, puffs, hurts and stomps all firing signals into Main, but in silence. [[game-development/15-game-audio|Core lesson 15]] covered buses and decibels; this lesson builds them.

After this lesson you will be able to:

- create Music and SFX buses in the AudioBuses layout and route players to them;
- generate a tone as 16-bit PCM samples and wrap it in an `AudioStreamWav`;
- play sounds from the signal handlers you already have in Main.

## What an audio bus is
<!-- bite: bbf4625c-b0f2-49e2-826b-6a296bcfcc2a -->

How do you turn the music down without touching the effects?

![Two buses under the Master bus: Music carries the loop, SFX carries one-shot effects, each with its own volume](../../images/gd-audio-buses.svg)

A **bus** is a channel every sound on it passes through together. Turn the Music bus down and the music gets quieter; the jump sound on SFX does not change. That is the whole point of [[game-development/15-game-audio|core lesson 15]]'s buses: mix by group, not by hunting every sound. Godot ships one bus, `Master`, which everything must pass through; we add two under it.

SFX stays at full volume and Music goes down 12 dB. There are no audio files to record or license: the four sounds and the music loop are made in code, from a sine wave, a sample count and `AudioStreamWav`.

## Terms used in this lesson
<!-- bite: bf252a7d-a9a8-426a-af41-023d174d76b9 -->

1. **Bus**: A bus is a mixer channel with a name and a volume. Players assigned to the `Music` bus all get quieter together when that bus's volume drops.
2. **AudioStreamPlayer**: An AudioStreamPlayer is a node that plays one assigned audio stream. `play()` starts it (restarting it if it is already playing), and its **Bus** property chooses the channel.
3. **AudioStreamWav**: An AudioStreamWav is raw PCM audio in code: a `data` byte array, a format (`FORMAT_16_BITS` here — two bytes per sample), a `mix_rate`, and optional loop points.
4. **Decibel**: A decibel (dB) is a logarithmic volume unit. Gain g = $10^{\text{dB}/20}$, so 0 dB is full volume, −6 dB is about half (0.501), and −12 dB is about a quarter (0.251) — music sits there so effects stay on top.

## Step 1: make the buses
<!-- bite: 83e6feaf-01aa-42cb-b5b0-11ab4c2fbcdd -->

1. Open the **AudioBuses** panel (the speaker button at the bottom of the editor).
2. Click **Add Bus** twice to create two buses under Master. Rename them `SFX` and `Music` (click a bus name to edit it), and confirm each bus's **Send** is `Master`.
3. Set the **Music** bus volume slider to **−12 dB**. Leave `SFX` at 0 dB.

Godot saves the layout into the project (a `default_bus_layout.tres` appears in the FileSystem panel).

**Done when** the AudioBuses panel shows Master with `Music` (−12 dB) and `SFX` (0 dB) under it.

## Step 2: the tone generator
<!-- bite: 55da253c-876c-4d9b-a89a-212dc5341012 -->

Create `sound.gd` in the project root:

```gdscript
class_name SoundBank
extends RefCounted

static func tone(freq: float, seconds: float, sample_rate: int = 22050, volume: float = 0.5) -> AudioStreamWav:
	var frames := int(seconds * sample_rate)
	var data := PackedByteArray()
	data.resize(frames * 2)
	for i in frames:
		var t := float(i) / sample_rate
		var fade := 1.0 - float(i) / frames
		var sample := sin(TAU * freq * t) * volume * fade
		data.encode_s16(i * 2, int(clampf(sample, -1.0, 1.0) * 32767.0))
	var wav := AudioStreamWav.new()
	wav.format = AudioStreamWav.FORMAT_16_BITS
	wav.mix_rate = sample_rate
	wav.data = data
	return wav

static func melody() -> AudioStreamWav:
	var stream := AudioStreamWav.new()
	stream.format = AudioStreamWav.FORMAT_16_BITS
	stream.mix_rate = 22050
	for freq in [523.25, 659.25, 783.99, 659.25, 523.25, 659.25, 783.99, 1046.5]:
		stream.data.append_array(tone(freq, 0.22, 22050, 0.18).data)
	stream.loop_mode = AudioStreamWav.LOOP_FORWARD
	stream.loop_begin = 0
	stream.loop_end = stream.data.size() / 2
	return stream
```

`tone()` fills `frames = seconds × sample_rate` samples, each a sine value faded to zero at the end (the fade is what stops the click), encoded as a signed 16-bit integer — two bytes per sample, hence `frames * 2` and the `i * 2` stride. `melody()` strings eight tones into one loop: `loop_end` counts **frames**, not bytes, so it is half the byte count — one frame is one sample, two bytes.

**Done when** `sound.gd` compiles (it is not attached to any node; `SoundBank.tone(...)` is called statically).

## Step 3: players in Main, wired to the signals
<!-- bite: 2495c404-31c1-42da-ad86-1f3eee3e0af0 -->

In `main.tscn`, add five **AudioStreamPlayer** children of `Main`: `JumpSfx`, `PuffSfx`, `StompSfx`, `HurtSfx` (Inspector **Bus: SFX**) and `MusicPlayer` (**Bus: Music**). Their streams are assigned in code, so leave the Stream property empty.

First, Ada announces jumps. In `player.gd`, add `signal jumped` beside `signal hurt`, and add `jumped.emit()` right after `velocity.y = -JUMP_SPEED` in the jump block.

Then edit `main.gd`: in `_ready()`, after the hurt connection, assign the streams, connect the jump, and start the music:

```gdscript
	$Player.jumped.connect(_on_player_jumped)
	$JumpSfx.stream = SoundBank.tone(520.0, 0.15)
	$PuffSfx.stream = SoundBank.tone(880.0, 0.12)
	$StompSfx.stream = SoundBank.tone(140.0, 0.20, 22050, 0.7)
	$HurtSfx.stream = SoundBank.tone(220.0, 0.25, 22050, 0.6)
	$MusicPlayer.stream = SoundBank.melody()
	$MusicPlayer.play()
```

And add the jump handler beside the others, plus one `play()` line in each existing handler — `$PuffSfx.play()` at the end of `_on_puff_collected`, `$StompSfx.play()` in `_on_goat_stomped`, `$HurtSfx.play()` in `_on_player_hurt`:

```gdscript
func _on_player_jumped() -> void:
	$JumpSfx.play()
```

Save and press **F5**. The loop starts at −12 dB under everything; jump, puff, stomp and hurt each sound once.

**Done when** all five sounds trigger at the right moments and the music sits audibly underneath the effects.

## Worked example: what −12 dB does to the music volume
<!-- bite: 18af44d4-9699-4ca0-b773-eafdf4e6b2d5 -->

Decibels compress big ratios into small numbers: the volume multiplier is ten raised to $\frac{\text{dB}}{20}$.

**Formula:** gain $= 10^{\text{dB}/20}$

**What we know:** Music bus at −12 dB.

**What we want:** gain $= ?$

**Put in the values:**

$$10^{-12/20} = 10^{-0.6} = 0.251$$

The music plays at about a quarter of its recorded volume. For scale, −6 dB is $10^{-0.3} = 0.501$ (half) and 0 dB is $10^0 = 1$ (full) — the SFX bus never left full.

![Decibels against gain: 0 dB is 1, -6 dB is 0.501, -12 dB is 0.251, -20 dB is 0.1](../../images/gd-decibels.svg)

## Your project so far
<!-- bite: e77f938b-384c-4b81-a445-ce5f8ee7fa0d -->

```text
rooftop-runner/
├── default_bus_layout.tres   Master → Music (-12 dB), SFX (0 dB)
├── sound.gd                  SoundBank.tone() and melody(), static
├── main.tscn                 + JumpSfx, PuffSfx, StompSfx, HurtSfx, MusicPlayer
└── main.gd                   streams assigned in _ready; handlers play them
```

## Common pitfalls
<!-- bite: 751799ac-4c00-4d26-a0d1-0fe3311b445e -->

1. **A player is silent.** Its **Bus** property names a bus that is not in the layout (or a typo: `sfx` is not `SFX`). The bus layout and the player must agree exactly; silent players fail with no error.
2. **The music loop sounds pitched up and ends early.** `loop_end` was set in bytes. It counts frames (samples), which at 16-bit mono is half the byte length.
3. **Every sound clicks at the start.** The fade was removed, so each tone begins mid-swing at full amplitude. The `fade` factor in `tone()` ramps the end down; the start is a sine at zero, which is already click-free.

## Check your understanding
<!-- bite: e47aba1a-ad1a-4b5f-8601-ac644e582e4e -->

Try each one before you open the answer.

1. <!-- q: mcq id="c3bd90c5" -->
   The Music bus is at −12 dB. What multiplier is applied to the music's volume?

   - [x] About 0.251 — a quarter
   - [ ] 0.88 — about 12% quieter
   - [ ] 12 times quieter in a straight line, ÷12 ≈ 0.083
   - [ ] 0 — −12 dB mutes the bus

   <details><summary>Answer</summary>

   Gain $= 10^{-12/20} = 0.251$. Decibels are logarithmic; −12 dB is a quarter volume, not 12% off and not ÷12.

   </details>

2. <!-- q: mcq id="08f5f175" -->
   `tone(880.0, 0.12)` at the default 22050 Hz sample rate produces how many samples, and how many bytes of 16-bit mono data?

   - [x] 2646 samples, 5292 bytes
   - [ ] 2646 samples, 2646 bytes
   - [ ] 22050 samples, 44100 bytes
   - [ ] 105 samples, 210 bytes

   <details><summary>Answer</summary>

   Frames $= 0.12 \times 22050 = 2646$ samples; 16-bit mono is 2 bytes per sample, so $2646 \times 2 = 5292$ bytes.

   </details>

3. <!-- q: open id="10fb5cfe" -->
   Why mix through buses instead of setting a quieter `volume` argument on every music tone?

   <details><summary>Answer</summary>

   Model answer: the bus is one knob for the whole group. Turn Music down once and every music sound follows, including sounds generated later; per-sound volumes would need hunting down and editing one by one, and a new music sound could forget to be quiet. Buses also let the player-facing mix change without touching game code.

   </details>

## Before moving on
<!-- bite: 1c220bf5-5e93-4d0c-b81b-038785c7e6b7 -->

You're done when the loop plays under the effects, each one-shot fires from its signal, and you can convert any bus dB value to its gain.

**Next:** [[game-development/engines/godot/11-menus-the-hud-and-saving|Menus, the HUD and Saving]]. Sounds work; next the game gets a title screen, lives on screen, a pause menu, and a save file that survives closing the game.

## About this lesson
<!-- bite: db344ce4-c5a6-4c7a-88e4-7d35ae32d179 -->

- **Not run yet:** written from memory of Godot 4 and not run in the editor, so menu names may differ a little between versions. The `AudioStreamWav` calls were checked against the Godot stable docs on 2026-12-12.
- **Level:** beginner. Part of [[game-development/engines/godot/index|Godot]].
- **Written:** 2026-12-12.
