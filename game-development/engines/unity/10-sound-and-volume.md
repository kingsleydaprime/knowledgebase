---
id: 9eb1091c-864a-4ce2-a49b-b0d38adda6f1
---

# Sound and Volume

**Music and sound effects each need their own volume.**

## Before you start
<!-- bite: 14c68a4b-70ee-4124-8032-33fa7ee97a8e -->

You have [[game-development/engines/unity/09-goats|lesson 09]]'s game: goat, puffs, hurts and stomps all firing events into GameManager, but in silence. [[game-development/15-game-audio|Core lesson 15]] covered buses and decibels; this lesson builds them.

After this lesson you will be able to:

- create Music and SFX groups in an AudioMixer and route AudioSources to them;
- generate a tone as float samples and wrap it in an `AudioClip`;
- play sounds from the event handlers you already have in GameManager.

## What a mixer group is
<!-- bite: d8030a09-5e85-4a56-83ea-6d1ede9a9e90 -->

How do you turn the music down without touching the effects?

![Two buses under the Master bus: Music carries the loop, SFX carries one-shot effects, each with its own volume](../../images/gd-audio-buses.svg)

A **mixer group** is a channel every sound routed to it passes through together (the Godot build's bus, by Unity's name). Turn the Music group down and the music gets quieter; the jump sound on SFX does not change. That is the whole point of [[game-development/15-game-audio|core lesson 15]]'s buses: mix by group, not by hunting every sound. Unity ships one group, `Master`, which everything must pass through; we add two under it.

SFX stays at full volume and Music goes down 12 dB. There are no audio files to record or license: the four sounds and the music loop are made in code, from a sine wave, a sample count and `AudioClip.Create`.

## Terms used in this lesson
<!-- bite: 5b36d0b7-67ab-4986-9f5b-f6055db61451 -->

1. **AudioMixer group**: A mixer group is a channel with a name and a volume. AudioSources assigned to the `Music` group all get quieter together when that group's volume drops.
2. **AudioSource**: An AudioSource is the component that plays an assigned `AudioClip`. `Play()` starts it (restarting it if it is already playing), and its **Mixer Group** property — or `outputAudioMixerGroup` in code — chooses the channel.
3. **AudioClip**: An `AudioClip.Create(name, lengthSamples, channels, frequency, stream)` makes raw audio in code: you fill `lengthSamples` float samples per channel with `SetData`. Unity clips carry no loop points — looping is the AudioSource's job (`loop = true` repeats the whole clip), which the melody below is built around.
4. **Decibel**: A decibel (dB) is a logarithmic volume unit. Gain g = $10^{\text{dB}/20}$, so 0 dB is full volume, −6 dB is about half (0.501), and −12 dB is about a quarter (0.251) — music sits there so effects stay on top.

## Step 1: make the mixer groups
<!-- bite: 30d17b83-30c9-4aad-8229-84a13134d4f4 -->

1. In the Project panel, right-click → **Create → Audio → Audio Mixer**, name it `GameAudio`, and double-click it to open the **Audio Mixer** window.
2. Click **Add Group** twice to create two groups under Master. Rename them `SFX` and `Music` (click a group name to edit it), and confirm each group's **Send** is `Master`.
3. Select the `Music` group and set its volume slider to **−12 dB**. Leave `SFX` at 0 dB.

Unity saves the mixer as an asset (`GameAudio.mixer`) with the layout inside it.

**Done when** the Audio Mixer window shows Master with `Music` (−12 dB) and `SFX` (0 dB) under it.

## Step 2: the tone generator
<!-- bite: 77b62b5b-7168-4839-aeab-8a22f84aafb0 -->

Create `SoundBank.cs` in `Assets` — a plain static class, attached to nothing:

```csharp
using System;
using UnityEngine;

public static class SoundBank
{
    static float[] _tone_data(float freq, float seconds, int sampleRate, float volume)
    {
        int frames = Mathf.RoundToInt(seconds * sampleRate);
        var data = new float[frames];
        for (int i = 0; i < frames; i++)
        {
            float t = (float)i / sampleRate;
            float fade = 1f - (float)i / frames;
            data[i] = Mathf.Sin(2f * Mathf.PI * freq * t) * volume * fade;
        }
        return data;
    }

    public static AudioClip Tone(float freq, float seconds,
        int sampleRate = 22050, float volume = 0.5f)
    {
        float[] data = _tone_data(freq, seconds, sampleRate, volume);
        var clip = AudioClip.Create("tone", data.Length, 1, sampleRate, false);
        clip.SetData(data, 0);
        return clip;
    }

    public static AudioClip Melody()
    {
        int sampleRate = 22050;
        float[] notes = { 523.25f, 659.25f, 783.99f, 659.25f,
                          523.25f, 659.25f, 783.99f, 1046.5f };
        float noteSeconds = 0.22f;
        int noteFrames = Mathf.RoundToInt(noteSeconds * sampleRate);
        var data = new float[noteFrames * notes.Length];
        for (int n = 0; n < notes.Length; n++)
            Array.Copy(_tone_data(notes[n], noteSeconds, sampleRate, 0.18f),
                0, data, n * noteFrames, noteFrames);
        var clip = AudioClip.Create("melody", data.Length, 1, sampleRate, false);
        clip.SetData(data, 0);
        return clip;
    }
}
```

`_tone_data()` fills `frames = seconds × sampleRate` samples, each a sine value faded to zero at the end (the fade is what stops the click), as floats in $[-1, 1]$. `Tone()` wraps one such array in a clip. `Melody()` strings eight tones into one clip that an AudioSource loops whole (`loop = true` repeats the clip start-to-finish — there are no loop points to set in Unity, so the seam at the loop point is just the last tone's fade into the first tone's zero-crossing start, which the fades make click-free).

**Done when** `SoundBank.cs` compiles (it is not attached to any GameObject; `SoundBank.Tone(...)` is called statically, as [[game-development/engines/unity/09-goats|lesson 09]]'s manager calls it next).

## Step 3: sources in the manager, wired to the events
<!-- bite: 5ce854f6-b380-46ec-b259-fd9d820771a8 -->

In `Main.unity`, add five **AudioSource** components to the `Level` GameObject (Add Component → Audio Source, five times). Give each a role in code instead of fighting the Inspector's identical rows: declare the fields on `GameManager` and drag the five components into them (select a component's header in the Inspector and drag it onto the slot):

```csharp
    public AudioMixer mixer;
    public AudioSource jumpSfx;
    public AudioSource puffSfx;
    public AudioSource stompSfx;
    public AudioSource hurtSfx;
    public AudioSource musicPlayer;
```

First, Ada announces jumps. `PlayerController` already declares `public event Action Jumped;` ([[game-development/engines/unity/09-goats|lesson 09]]) — fire it inside the jump block in `FixedUpdate`, right where the upward velocity is set: `Jumped?.Invoke();`.

Then edit `GameManager.Start()`: after the existing wiring, assign the mixer groups, the clips, and start the music:

```csharp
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

        player.Jumped += () => jumpSfx.Play();
```

And add one `Play()` line to each existing handler — `puffSfx.Play()` at the end of `_on_puff_collected`, `stompSfx.Play()` in `_on_goat_stomped`, `hurtSfx.Play()` in the hurt handler. Drag `GameAudio` into the **Mixer** slot and the five sources into theirs.

Save and press **Play**. The loop starts at −12 dB under everything; jump, puff, stomp and hurt each sound once.

**Done when** all five sounds trigger at the right moments and the music sits audibly underneath the effects.

## Worked example: what −12 dB does to the music volume
<!-- bite: f9651ba0-1392-442a-aace-5c7e52ab078d -->

Decibels compress big ratios into small numbers: the volume multiplier is ten raised to $\frac{\text{dB}}{20}$.

**Formula:** gain $= 10^{\text{dB}/20}$

**What we know:** Music group at −12 dB.

**What we want:** gain $= ?$

**Put in the values:**

$$10^{-12/20} = 10^{-0.6} = 0.251$$

The music plays at about a quarter of its recorded volume. For scale, −6 dB is $10^{-0.3} = 0.501$ (half) and 0 dB is $10^0 = 1$ (full) — the SFX group never left full.

![Decibels against gain: 0 dB is 1, -6 dB is 0.501, -12 dB is 0.251, -20 dB is 0.1](../../images/gd-decibels.svg)

## Your project so far
<!-- bite: ba504c3f-24df-4b84-b504-d6a7300d6285 -->

```text
rooftop-runner/
├── Assets/GameAudio.mixer        Master → Music (-12 dB), SFX (0 dB)
├── Assets/SoundBank.cs           Tone() and Melody(), static
├── Assets/Scenes/Main.unity      Level += 5 AudioSources (via GameManager slots)
└── Assets/GameManager.cs         groups+clips assigned in Start; handlers play them
```

## Common pitfalls
<!-- bite: 5b1a2f83-6ac4-4e10-8806-76c36b71c6d2 -->

1. **A player is silent.** Its output group names a group that is not in the mixer (or a typo: `"sfx"` is not `"SFX"` — `FindMatchingGroups` returns an empty array and the `[0]` throws in the Console, so read it first). The mixer and the code must agree exactly; silent players fail with no error of their own.
2. **The music loop sounds pitched or ends with a click.** The clip was built at the wrong sample rate relative to its data count, or a tone's fade was removed so each segment starts mid-swing at full amplitude. `_tone_data`'s fade ramps the end down; the start is a sine at zero, which is already click-free — and a looped `AudioSource` repeats the *whole clip*, so there are no loop points to mis-set.
3. **Every sound plays twice on jump.** `Jumped` was both invoked in the jump block *and* subscribed to the action's `performed` callback in the controller. One announcement, one subscription — the event is fired in `FixedUpdate` where the jump actually happens; the callback in [[game-development/engines/unity/05-jumping-that-feels-good|lesson 05]] only remembers the press.

## Check your understanding
<!-- bite: f3bdecee-f1db-416d-9529-41d90e52f01f -->

Try each one before you open the answer.

1. <!-- q: mcq id="20de4b3e" -->
   The Music group is at −12 dB. What multiplier is applied to the music's volume?

   - [x] About 0.251 — a quarter
   - [ ] 0.88 — about 12% quieter
   - [ ] 12 times quieter in a straight line, ÷12 ≈ 0.083
   - [ ] 0 — −12 dB mutes the group

   <details><summary>Answer</summary>

   Gain $= 10^{-12/20} = 0.251$. Decibels are logarithmic; −12 dB is a quarter volume, not 12% off and not ÷12.

   </details>

2. <!-- q: mcq id="57bf9391" -->
   `Tone(880f, 0.12f)` at the default 22050 Hz sample rate produces how many samples per channel?

   - [x] 2646 samples
   - [ ] 2646 samples… of 2-byte data, 5292 bytes
   - [ ] 22050 samples
   - [ ] 105 samples

   <details><summary>Answer</summary>

   Frames $= 0.12 \times 22050 = 2646$ samples. (The Godot build stores the same tone as 16-bit PCM — 5292 bytes; Unity's `SetData` takes float samples, 4 bytes each in memory, and the *clip* is what counts: 2646 samples at 22050 Hz is 0.12 s either way.)

   </details>

3. <!-- q: open id="8d503303" -->
   Why mix through groups instead of setting a quieter `volume` argument on every music tone?

   <details><summary>Answer</summary>

   Model answer: the group is one knob for the whole group. Turn Music down once and every music sound follows, including sounds generated later; per-sound volumes would need hunting down and editing one by one, and a new music sound could forget to be quiet. Groups also let the player-facing mix change without touching game code — the mixer asset is editable in the Audio Mixer window at runtime volumes.

   </details>

## Before moving on
<!-- bite: bdd188ba-8b4d-4d55-a3a5-80e00da149dc -->

You're done when the loop plays under the effects, each one-shot fires from its event, and you can convert any group dB value to its gain.

**Next:** [[game-development/engines/unity/11-menus-the-hud-and-saving|Menus, the HUD and Saving]]. Sounds work; next the game gets a title screen, lives on screen, a pause menu, and a save file that survives closing the game.

## About this lesson
<!-- bite: cfc844e2-23fc-4734-9c72-f7f43bb468f2 -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names may differ a little between versions. The `AudioClip.Create`/`SetData` calls are Unity 6 API as documented.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
