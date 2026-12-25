---
id: 9a55578c-ebfa-4df3-b8c1-e46d988e0f69
---

# Sound and Volume

**A game sounds better when the music sits quietly under everything else.**

## Before you start
<!-- bite: d20bd91f-1a1a-4c46-815f-daa7742324e0 -->

You have [[game-development/engines/unreal/10-goats|lesson 10]]'s game: goat, puffs, hurts and stomps all firing Ada's custom events, but in silence. [[game-development/15-game-audio|Core lesson 15]] covered buses and decibels as ideas.

After this lesson you will be able to:

- generate jump, puff, stomp, hurt and music sounds as WAV files with a short script;
- route sounds through `SC_SFX` and `SC_Music` sound classes mixed at 0 dB and −12 dB;
- play one-shots from gameplay events with Play Sound 2D, and loop music from an Ambient Sound actor.

## What a sound class is
<!-- bite: dc333ea0-a51a-496a-9fde-01ca6d49b8fd -->

How do you turn the music down without touching the effects?

![Two sound classes under the master bus: Music carries the loop, SFX carries one-shot effects, each with its own volume](../../images/gd-audio-buses.svg)

A **bus** is a channel every sound on it passes through together. Turn the Music bus down and the music gets quieter; the jump sound on SFX does not change. Unreal calls the channels **sound classes**, grouped by a **sound mix** that sets each class's volume. The shape is identical to the other builds': two named channels, one knob each.

SFX stays at full volume and Music goes down to a quarter. There is no audio to record or license: we make the four sounds and the music loop as wave files and import them.

## Terms used in this lesson
<!-- bite: d8684b5b-c622-4c75-998f-66d06e46f3f9 -->

1. **Sound Wave**: A Sound Wave is an imported audio file (our generated WAVs) as an asset Unreal can play. It carries a Sound Class assignment.
2. **Sound Class**: A Sound Class is a named channel — `SC_Music`, `SC_SFX` here. Every sound wave belongs to exactly one.
3. **Sound Mix**: A Sound Mix is the set of class volumes applied together. Ours leaves SFX at $1.0$ (0 dB) and turns Music to $0.251$ (−12 dB). The project applies it as the default mix.
4. **Play Sound 2D**: Play Sound 2D is a Blueprint node that plays a sound immediately, with no spatial position — right for UI and character blips.
5. **Ambient Sound actor**: An Ambient Sound actor is a placeable actor holding an AudioComponent that plays its sound (looping, if the wave loops) — our music carrier.

## Step 1: make the sounds
<!-- bite: 4d655e30-b333-45a6-87be-23f3e7203963 -->

Save this script as `make_tones.py` in the project folder (next to the `.uproject`) and run it there. It writes five WAV files into `SoundSrc/` — sine tones at the other builds' frequencies, plus a short note-loop as music:

```python
import math, os, struct, wave

SR = 22050

def write_wav(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        frames = b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples)
        w.writeframes(frames)

def tone(freq, dur, amp=0.8):
    n = int(SR * dur)
    return [amp * math.sin(2 * math.pi * freq * i / SR) for i in range(n)]

os.makedirs("SoundSrc", exist_ok=True)
write_wav("SoundSrc/jump.wav", tone(520.0, 0.15))
write_wav("SoundSrc/puff.wav", tone(880.0, 0.12))
write_wav("SoundSrc/stomp.wav", tone(140.0, 0.20, 0.7))
write_wav("SoundSrc/hurt.wav", tone(220.0, 0.25, 0.6))

notes = [261.6, 329.6, 392.0, 523.3, 392.0, 329.6, 261.6, 196.0]
loop = []
for f in notes:
    loop += tone(f, 0.25, 0.35)
write_wav("SoundSrc/music.wav", loop)
print("wrote 5 sounds to SoundSrc/")
```

```bash
python3 make_tones.py
```

Drag the five WAVs from `SoundSrc/` into `Content/Audio/` in the Content Browser. They import as Sound Waves `SW_Jump`, `SW_Puff`, `SW_Stomp`, `SW_Hurt`, `SW_Music`. (If a file dialog asks about import settings, accept the defaults.) Select `SW_Music` and tick **Looping** in its details so the two-second phrase repeats.

**Done when** five Sound Wave assets exist in Content/Audio and `SW_Music` loops.

## Step 2: the classes and the mix
<!-- bite: 68c9266f-3a28-4088-a4f8-69aae982fb45 -->

1. Create two **Sound Class** assets in `Content/Audio`: `SC_Music` and `SC_SFX`.
2. Assign: `SW_Jump`, `SW_Puff`, `SW_Stomp`, `SW_Hurt` → **Sound Class** `SC_SFX`; `SW_Music` → `SC_Music`. (Select the wave asset; the Sound Class dropdown is in its details.)
3. Create a **Sound Mix** asset, `SM_GameMix`. In its **Sound Class Adjustments**, add one entry: **Sound Class** `SC_Music`, **Volume** $0.251$. Leave SFX out of the mix — an unlisted class plays at its own volume, $1.0$.
4. Apply it: **Edit → Project Settings → Audio → Sound**, set **Default Sound Mix Class** to `SM_GameMix`.

**Done when** the project settings name `SM_GameMix`, and the mix turns Music down while SFX is untouched.

## Worked example: what −12 dB does to the music
<!-- bite: 813ad63f-cc76-42f7-8109-6165b2da526b -->

Unreal's mix takes a linear volume, so the decibel target has to be converted first.

**Formula:** gain $= 10^{\text{dB} / 20}$

**What we know:** Music bus at −12 dB.

**What we want:** gain $= ?$

$$10^{-12/20} = 10^{-0.6} = 0.251$$

The music plays at about a quarter of its recorded volume. For scale, −6 dB is $10^{-0.3} = 0.501$ (half) and 0 dB is $10^0 = 1$ (full) — the SFX class never left full, which is why it is absent from the mix.

![Decibels against gain: 0 dB is 1, -6 dB is 0.501, -12 dB is 0.251, -20 dB is 0.1](../../images/gd-decibels.svg)

## Step 3: music in the level
<!-- bite: 6d87fc12-d162-4dd3-ba30-501085081a72 -->

1. In `L_RooftopRunner`, place an **Ambient Sound** actor (Place Actors panel).
2. In its Details: **Sound** → `SW_Music`, and tick **Auto Activate** (on its AudioComponent) so it starts with the level.

**Done when** the level holds an Ambient Sound actor playing the looping music at load.

## Step 4: one-shots at the events
<!-- bite: 737b4351-c876-488b-9fee-54ba43569ee1 -->

All four sounds fire from places that already exist — no new wiring logic, just a **Play Sound 2D** node (from the targeted Blueprint, with the Sound pin set) added to each:

1. **Jump:** in `BP_Ada`'s Tick jump test, on the branch that calls **Jump**, also play `SW_Jump`.
2. **Puff:** in Ada's `CollectPuff` custom event, play `SW_Puff`.
3. **Stomp:** in `StompBounce`, play `SW_Stomp`.
4. **Hurt:** in `Hurt`, play `SW_Hurt`.

Save, compile everything, press **Play**. The loop starts quietly under everything; jump, puff, stomp and hurt each sound once, at full volume, from the moment they happen.

**Done when** the loop plays under the effects, each one-shot fires from its event, and the music is audibly a quarter-turned-down under the blips.

## Your project so far
<!-- bite: 4a0de509-d887-4557-9c4d-4f45f2774cf1 -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── level1.txt
├── ada-sheet.svg / ada-sheet.png
├── make_tones.py              generates SoundSrc/*.wav
├── SoundSrc/                  jump/puff/stomp/hurt/music WAVs
├── Config/                    settings, including the default sound mix
├── Source/
│   └── RooftopRunner/
│       └── AdaMover.h/.cpp    lesson 04's demonstration (unused in play)
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, TM_Level1, BP_Ada, BP_Camera, BP_Goat,
    │                          6 × BP_Puff, Ambient Sound (SW_Music)
    ├── Blueprints/
    │   ├── BP_Ada             + Play Sound 2D at jump/puff/stomp/hurt
    │   ├── BP_Goat / BP_Puff / BP_Camera
    ├── Audio/
    │   ├── SW_Jump / SW_Puff / SW_Stomp / SW_Hurt   (SC_SFX)
    │   ├── SW_Music                                  (SC_Music, looping)
    │   ├── SC_SFX / SC_Music                         sound classes
    │   └── SM_GameMix                                Music volume 0.251
    ├── Flipbooks/             PB_Idle, PB_Run, PB_Jump, PB_Fall
    ├── Input/                 IA_Move, IA_Jump, IMC_Rooftop
    ├── Textures/              T_RootTile, ada-sheet
    ├── TS_Rooftop / TM_Level1
    └── Materials/             M_Sky, M_Ada, M_Goat, M_Puff
```

Sounds work. Next lesson gives the game its screens: title, HUD, pause, game over, the flag to finish at, and a save file for the best score.

## Common pitfalls
<!-- bite: 64fa0b50-64f9-446f-96f9-134811aa5dfe -->

1. **A player is silent.** Its Sound Class assignment names a class that does not exist (or the wave never got imported, only left in `SoundSrc/`). The class and the wave must agree, and the mix must be the project's default.
2. **The music plays at full volume.** The mix exists but is not the **Default Sound Mix Class** in Project Settings, so nothing applies it. −12 dB is a property of `SM_GameMix` only once Unreal is told to use that mix.
3. **One-shots play twice.** Play Sound 2D was added to both the event that detects the thing *and* the handler — e.g. jump blip in the Tick jump test and again inside a `Jumped` custom event. One node per sound, at the moment of the event, is the rule.

## Check your understanding
<!-- bite: 3d371f1b-91b6-4f3d-8d3b-60463872b9fd -->

Try each one before you open the answer.

1. <!-- q: mcq id="f7a21d1e" -->
   The Music class is mixed at −12 dB. What multiplier is applied to the music's volume?

   - [x] 0.251
   - [ ] 0.12
   - [ ] 0
   - [ ] 12

   <details><summary>Answer</summary>

   Gain $= 10^{-12/20} = 0.251$. Decibels are logarithmic; −12 dB is a quarter volume, not 12% off and not ÷12.

   </details>

2. <!-- q: mcq id="ee18a4da" -->
   Why mix through a sound class instead of just making the music WAV quieter?

   - [x] The class is one knob for the whole music group — every music sound follows, including sounds added later, and the mix is tunable without re-importing audio
   - [ ] WAV files cannot be quiet
   - [ ] Sound classes make audio load faster
   - [ ] Quiet WAVs sound distorted at any volume

   <details><summary>Answer</summary>

   The mix is the group's volume knob, set in one place (`SM_GameMix`) and applied project-wide. Baking quietness into one file would need redoing per sound and would still leave a second music track — a menu theme, say — at full strength.

   </details>

3. <!-- q: open id="70470065" -->
   The jump sound is a sine tone at 520 Hz for 0.15 s. In your own words, why generate sounds like this instead of recording or downloading clips for a teaching game?

   <details><summary>Answer</summary>

   Model answer: generated tones need no recording, licence or download, and the script is exact — same frequencies and durations as every other build, reproducible from the lesson text alone. A downloaded clip could vanish or change; `make_tones.py` always writes the same five files.

   </details>

## Before moving on
<!-- bite: 350b417b-0d53-41db-b8b4-986a4cce88d5 -->

You're done when the loop plays under the effects, each one-shot fires from its event, and you can convert any decibel value to its linear gain.

**Next:** [[game-development/engines/unreal/12-menus-the-hud-and-saving|Menus, the HUD and Saving]]. Sounds work; next the game gets a title screen, lives on screen, a pause menu, a flag to finish at, and a best-score save.

## About this lesson
<!-- bite: 7b430259-a0db-49b0-90ee-0033954af8be -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so asset names may differ a little between versions. The WAV script is plain Python and its output is deterministic.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
