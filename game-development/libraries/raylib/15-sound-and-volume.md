---
id: 14ecba23-a28b-4991-bc4e-4bc6e52fe512
---

# Sound and Volume

**Sound people measure loudness in decibels, but raylib's `SetSoundVolume` wants a plain multiplier between 0 and 1 — so the game keeps a tiny mixer in decibels and converts at the last moment.**

## Before you start
<!-- bite: ac2e3b4a-d0fd-45ae-bd22-7bd5f092cd80 -->

You have [[game-development/libraries/raylib/14-goats-2|Goats 2]]: goats chase, stomps bounce, hurts cost lives — all in silence. Read [[game-development/15-game-audio|Game Audio]], which explains buses, decibels and why each −6 dB roughly halves the signal.

After this lesson you will be able to:

- convert decibels to gain with `mixer.c`, and test it;
- generate short tones and a looping tune as WAV bytes with `tones.c`;
- play them through raylib's audio device at the right volume per bus.

## What decibels are
<!-- bite: 9d5ecf30-7e6d-4a4e-8984-6aecd25c145d -->

How loud is loud? The sounds themselves are generated as WAV data in memory — sine-wave beeps and a little tune — so the game ships no audio files at all. raylib's mixer starts with `InitAudioDevice()`, after the window.

## Terms used in this lesson
<!-- bite: 3a13fa59-c877-41c2-9720-232238c7bbf1 -->

1. **Gain**: Gain is the multiplier applied to a sound's samples: 1.0 is unchanged, 0.5 is half as loud, 0 is silence. raylib's `SetSoundVolume` and `SetMusicVolume` take a gain.
2. **Decibel**: A decibel (dB) is a logarithmic loudness unit: −6 dB is about half the gain, −12 dB about a quarter, −20 dB a tenth. Settings are stored in dB; playback converts with $10^{db/20}$.
3. **Bus**: A bus is a volume knob that several sounds share — here an `sfx` bus and a `music` bus, both under a `master`. raylib has no bus graph, so each sound's volume is the product of its bus and the master, computed through the mixer.
4. **WAV**: WAV is the simplest sound file format — a header plus raw samples. `tones.c` builds WAV bytes in memory and hands them to raylib's `LoadWaveFromMemory(".wav", ...)`, which decodes the header itself.

## Where we stopped
<!-- bite: 31d9bfb9-786b-4127-85e1-aaf79a1961cd -->

Every event — jump, stomp, puff-puff, hurt — happens silently.

## Step 1: the decibel maths
<!-- bite: 786d3f9f-7bd3-4ab1-b51d-2e357e70cf77 -->

Make `mixer.h` and `mixer.c`. It is the same small module in every Rooftop Runner in this vault, because the maths does not care which library plays the sounds:

```c
#ifndef MIXER_H
#define MIXER_H

/* Loudness in decibels, the way sound people talk about it, turned into
   the plain multiplier (gain) that raylib's SetSoundVolume wants. */

typedef enum {
    BUS_MUSIC = 0,
    BUS_SFX
} Bus;

/* A mix is dB per bus, with 0 dB = full volume. */
typedef struct {
    float master;
    float music;
    float sfx;
} Mix;

/* Every -6 dB roughly halves the signal; -20 dB is a tenth. */
float db_to_gain(float db);
float gain_to_db(float gain);

/* The gain a sound really gets: its bus, then the master. */
float effective_gain(const Mix *mix, Bus bus);

#endif
```

```c
#include <math.h>
#include "mixer.h"

float db_to_gain(float db) {
    return powf(10.0f, db / 20.0f);
}

float gain_to_db(float gain) {
    return 20.0f * log10f(gain);
}

float effective_gain(const Mix *mix, Bus bus) {
    float bus_db = (bus == BUS_MUSIC) ? mix->music : mix->sfx;
    return db_to_gain(mix->master + bus_db);
}
```

![Gain = 10 to the power dB over 20: 0 dB is 1, −6 dB is 0.501, −12 dB is 0.251, −20 dB is 0.1](../../images/gd-decibels.svg)

![Sounds go into an sfx bus at 0 dB or a music bus at −12 dB, both into the master gain, then the speakers](../../images/gd-audio-buses.svg)

(raylib cannot route sounds through actual gain nodes the way a browser does; the buses exist as numbers in the `Mix` struct, and every sound's real volume is `effective_gain` of its bus. The picture is the *policy*; `SetSoundVolume` is how raylib enforces it, per sound.)

## Step 2: beeps and a tune, generated
<!-- bite: 923e22d4-9bbe-40c4-b3be-fc31d7fa3cf0 -->

Make `tones.h` and `tones.c`:

```c
#ifndef TONES_H
#define TONES_H

/* Short sound effects and a tune, generated as WAV data in memory.
   No sound files to ship: a sine wave, faded at both ends so it doesn't click. */

#define TONE_RATE 44100         /* samples per second, the mixer's usual rate */

typedef struct {
    float freq;                 /* Hz; 0 is a rest */
    float seconds;
} Note;

/* Write one beep as WAV bytes into out[0..cap). Returns the byte count,
   or 0 if cap is too small. */
int tone_wav(float freq, float seconds, float amp, unsigned char *out, int cap);

/* A tune from notes, as WAV bytes. Returns the byte count, or 0 if cap is too small. */
int melody_wav(const Note *notes, int count, float amp, unsigned char *out, int cap);

#endif
```

```c
#include <math.h>
#include <string.h>
#include "tones.h"

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static void put_u16le(unsigned char *p, unsigned int v) {
    p[0] = (unsigned char)(v & 0xFF);
    p[1] = (unsigned char)((v >> 8) & 0xFF);
}

static void put_u32le(unsigned char *p, unsigned int v) {
    p[0] = (unsigned char)(v & 0xFF);
    p[1] = (unsigned char)((v >> 8) & 0xFF);
    p[2] = (unsigned char)((v >> 16) & 0xFF);
    p[3] = (unsigned char)((v >> 24) & 0xFF);
}

/* A 44-byte WAV header for mono 16-bit samples: enough for any WAV decoder. */
static void write_header(unsigned char *out, int data_bytes) {
    memcpy(out, "RIFF", 4);
    put_u32le(out + 4, 36 + (unsigned int)data_bytes);
    memcpy(out + 8, "WAVE", 4);
    memcpy(out + 12, "fmt ", 4);
    put_u32le(out + 16, 16);                    /* fmt chunk size */
    put_u16le(out + 20, 1);                     /* PCM */
    put_u16le(out + 22, 1);                     /* mono */
    put_u32le(out + 24, TONE_RATE);
    put_u32le(out + 28, TONE_RATE * 2);         /* bytes per second */
    put_u16le(out + 32, 2);                     /* block align */
    put_u16le(out + 34, 16);                    /* bits per sample */
    memcpy(out + 36, "data", 4);
    put_u32le(out + 40, (unsigned int)data_bytes);
}

static int frames_of(float seconds) {
    return (int)(TONE_RATE * seconds);
}

/* Append one faded sine (or silence, when freq is 0) at pos. Returns the new pos. */
static int append_sine(unsigned char *out, int pos, float freq, float seconds, float amp) {
    int n = frames_of(seconds);
    int fade = n / 20 < TONE_RATE / 200 ? n / 20 : TONE_RATE / 200;    /* 5 ms */
    for (int i = 0; i < n; i++) {
        int sample = 0;
        if (freq > 0.0f) {
            float env = 1.0f;
            if (i < fade) {
                env = (float)i / (float)fade;
            } else if (i >= n - fade) {
                env = (float)(n - 1 - i) / (float)fade;
            }
            sample = (int)(amp * 32767.0f * env
                       * sinf(2.0f * (float)M_PI * freq * (float)i / TONE_RATE));
        }
        put_u16le(out + pos, (unsigned int)(short)sample);
        pos += 2;
    }
    return pos;
}

int tone_wav(float freq, float seconds, float amp, unsigned char *out, int cap) {
    int data_bytes = frames_of(seconds) * 2;
    if (cap < 44 + data_bytes) return 0;
    write_header(out, data_bytes);
    return append_sine(out, 44, freq, seconds, amp);
}

int melody_wav(const Note *notes, int count, float amp, unsigned char *out, int cap) {
    int frames = 0;
    for (int i = 0; i < count; i++) frames += frames_of(notes[i].seconds);
    int data_bytes = frames * 2;
    if (cap < 44 + data_bytes) return 0;
    write_header(out, data_bytes);
    int pos = 44;
    for (int i = 0; i < count; i++) {
        pos = append_sine(out, pos, notes[i].freq, notes[i].seconds, amp);
    }
    return pos;
}
```

The fade is not decoration: a sine wave that starts at full volume mid-cycle clicks audibly. Five milliseconds of ramp at each end costs nothing. Note the contract: each function writes into a caller-supplied buffer and returns 0 rather than overflowing it — the sizes in Step 3 are computed from the same arithmetic (`44 + frames × 2`), and the test checks the refusal.

## Step 3: wire it into main.c
<!-- bite: 5f03ffe7-7ff1-4b68-8287-8b3b51977198 -->

Next to `lives`, keep the mix and the four sounds and the music stream. A small helper turns WAV bytes into a `Sound` (and unloads the decoded wave — `LoadSoundFromWave` copies the samples into the audio buffer, so the wave itself is done):

```c
static Mix mix = {0.0f, -12.0f, 0.0f};            /* dB per bus; lesson 17 loads these from the save */
static Sound snd_jump, snd_stomp, snd_puff, snd_hurt;
static Music music;

static void hurt(void) {
    lives--;
    PlaySound(snd_hurt);
    player_spawn(&ada, start_tx, start_ty);
}

static Sound sound_from_wav(unsigned char *buf, int n) {
    Wave wave = LoadWaveFromMemory(".wav", buf, n);
    Sound sound = LoadSoundFromWave(wave);
    UnloadWave(wave);
    return sound;
}

static void apply_volume(void) {
    SetSoundVolume(snd_jump, effective_gain(&mix, BUS_SFX));
    SetSoundVolume(snd_stomp, effective_gain(&mix, BUS_SFX));
    SetSoundVolume(snd_puff, effective_gain(&mix, BUS_SFX));
    SetSoundVolume(snd_hurt, effective_gain(&mix, BUS_SFX));
    SetMusicVolume(music, effective_gain(&mix, BUS_MUSIC));
}
```

After `InitWindow` (which creates the window the audio device hangs off), start the audio device, build the sounds once into static buffers sized from their durations, set their volumes through the mixer, and start the music:

```c
    InitAudioDevice();
    static unsigned char jump_wav[8192], stomp_wav[16384];
    static unsigned char puff_wav[8192], hurt_wav[32768], melody_wav_buf[140000];
    snd_jump = sound_from_wav(jump_wav,
        tone_wav(660.0f, 0.08f, 0.5f, jump_wav, sizeof jump_wav));
    snd_stomp = sound_from_wav(stomp_wav,
        tone_wav(880.0f, 0.10f, 0.5f, stomp_wav, sizeof stomp_wav));
    snd_puff = sound_from_wav(puff_wav,
        tone_wav(1320.0f, 0.05f, 0.5f, puff_wav, sizeof puff_wav));
    snd_hurt = sound_from_wav(hurt_wav,
        tone_wav(110.0f, 0.30f, 0.5f, hurt_wav, sizeof hurt_wav));
    const Note melody[] = {
        {523.0f, 0.18f}, {659.0f, 0.18f}, {784.0f, 0.18f}, {659.0f, 0.18f},
        {0.0f, 0.09f}, {784.0f, 0.18f}, {659.0f, 0.18f}, {523.0f, 0.36f},
    };
    int melody_n = melody_wav(melody, 8, 0.35f, melody_wav_buf, sizeof melody_wav_buf);
    music = LoadMusicStreamFromMemory(".wav", melody_wav_buf, melody_n);
    apply_volume();
    PlayMusicStream(music);
```

The music is a *stream* (`Music`), not a `Sound`: raylib streams it from the buffer a little at a time, and `UpdateMusicStream(music)` must be called every frame to keep feeding it — put it at the top of the frame loop, beside `input_poll`. Unload everything at the end, beside `UnloadTexture`:

```c
    UnloadSound(snd_jump);
    UnloadSound(snd_stomp);
    UnloadSound(snd_puff);
    UnloadSound(snd_hurt);
    UnloadMusicStream(music);
    CloseAudioDevice();
```

Then call the sounds where things happen — the same four events as every other subject's Rooftop Runner:

- **jump**: in `update`, when she leaves the ground upward. Save `was_on_ground` before `player_update`, then after it: `if (was_on_ground && ada.vy < 0.0f) PlaySound(snd_jump);`
- **stomp**: in the stomp branch from [[game-development/libraries/raylib/14-goats-2|lesson 14]], next to `ada.vy = -STOMP_BOUNCE`.
- **puff**: in the puff-puff collect branch from [[game-development/libraries/raylib/08-collisions-1|lesson 08]].
- **hurt**: at the top of `hurt()`, before the respawn.

The Makefile recipe gains `mixer.c` and `tones.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c camera.c anim.c enemy.c combat.c mixer.c tones.c -o rooftop-runner $(LIBS)
```

**Done when** the tune starts when the game opens and loops quietly under everything (0.251 gain — a quarter of full), and each of the four events has its own beep: a rising chirp for jumping, a brighter one for stomping, a high tick for puff-puff, a low thud for hurting.

## Step 4: test it
<!-- bite: a6f12aab-8ed2-44ca-ae7c-5efce5c15301 -->

Make `test_mixer.c` and `test_tones.c`:

```c
#include <math.h>
#include <stdio.h>
#include "mixer.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static int near(float a, float b, float eps) {
    return fabsf(a - b) < eps;
}

int main(void) {
    expect(near(db_to_gain(0.0f), 1.0f, 0.0001f), "0 dB is 1.0");
    expect(near(db_to_gain(-6.0f), 0.501f, 0.001f), "-6 dB is 0.501");
    expect(near(db_to_gain(-12.0f), 0.251f, 0.001f), "-12 dB is 0.251");
    expect(near(db_to_gain(-20.0f), 0.1f, 0.001f), "-20 dB is 0.1");
    expect(near(db_to_gain(-18.0f), 0.126f, 0.001f), "-18 dB is 0.126");

    expect(near(gain_to_db(0.5f), -6.02f, 0.005f), "0.5 is -6.02 dB");

    Mix mix = {-3.0f, -12.0f, -3.0f};              /* master, music, sfx */
    expect(near(effective_gain(&mix, BUS_SFX), 0.501f, 0.001f),
           "sfx at -3 under master -3 is 0.501");
    expect(near(effective_gain(&mix, BUS_MUSIC), db_to_gain(-15.0f), 0.0000001f),
           "music at -12 under master -3 is the -15 dB gain");

    if (failures == 0) printf("all mixer tests passed\n");
    return failures != 0;
}
```

```c
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "tones.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static unsigned int u16le(const unsigned char *p) {
    return p[0] | (p[1] << 8);
}

static unsigned int u32le(const unsigned char *p) {
    return p[0] | (p[1] << 8) | (p[2] << 16) | ((unsigned int)p[3] << 24);
}

static short sample_at(const unsigned char *wav, int i) {
    return (short)u16le(wav + 44 + i * 2);
}

int main(void) {
    static unsigned char buf[32768];
    int n = tone_wav(660.0f, 0.1f, 0.5f, buf, sizeof buf);
    expect(n == 44 + (TONE_RATE / 10) * 2, "0.1 s of samples, plus the header");
    expect(memcmp(buf, "RIFF", 4) == 0 && memcmp(buf + 8, "WAVE", 4) == 0,
           "the header says RIFF/WAVE");
    expect(u16le(buf + 22) == 1 && u16le(buf + 34) == 16, "mono, 16-bit");
    expect(u32le(buf + 24) == TONE_RATE, "sample rate is 44100");
    expect(sample_at(buf, 0) == 0, "faded in from silence");
    int peak = 0;
    for (int i = 0; i < TONE_RATE / 10; i++) {
        int v = sample_at(buf, i);
        if (v < 0) v = -v;
        if (v > peak) peak = v;
    }
    expect(peak > 10000, "the tone is properly loud in the middle");

    Note notes[] = {{440.0f, 0.1f}, {0.0f, 0.05f}, {880.0f, 0.1f}};
    int m = melody_wav(notes, 3, 0.35f, buf, sizeof buf);
    int frames = (int)(TONE_RATE * 0.25f);
    expect(m == 44 + frames * 2, "the melody is a quarter second long");
    int rest_lo = (int)(TONE_RATE * 0.1f);
    int rest_hi = (int)(TONE_RATE * 0.15f);
    int rest_silent = 1;
    for (int i = rest_lo; i < rest_hi; i++) {
        if (sample_at(buf, i) != 0) rest_silent = 0;
    }
    expect(rest_silent, "the 0 Hz note is silence");
    expect(sample_at(buf, rest_hi + 100) != 0, "the note after the rest sounds");

    expect(tone_wav(660.0f, 1.0f, 0.5f, buf, 100) == 0,
           "a too-small buffer is refused, not overflowed");

    if (failures == 0) printf("all tones tests passed\n");
    return failures != 0;
}
```

Compile and run them. Neither needs raylib at all: the maths and the WAV bytes are pure C, which is the point of keeping them out of `main.c`:

```bash
gcc -Wall -Wextra -std=c99 test_mixer.c mixer.c -o test_mixer -lm
./test_mixer
gcc -Wall -Wextra -std=c99 test_tones.c tones.c -o test_tones -lm
./test_tones
```

**Done when** both print their passed lines: 0, −6, −12, −18 and −20 dB; 0.5 as −6.02 dB; the buses adding to 0.501; and a generated tone reading back as 44,100 Hz, 16-bit mono samples starting from silence, with the melody's rest actually silent.

## Your project so far
<!-- bite: 490c0bf5-512e-4ed6-86f7-71a643894ed4 -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── ada-sheet.svg, ada-sheet.png
├── Makefile          ← builds main.c and every module
├── main.c            ← sounds built once, volumes through the mixer, music streaming
├── mixer.h, mixer.c  ← db_to_gain, gain_to_db, effective_gain
├── tones.h, tones.c  ← tone_wav, melody_wav
├── enemy.h, enemy.c, combat.h, combat.c
├── anim.h, anim.c
├── camera.h, camera.c
├── collide.h, collide.c
├── player.h, player.c
├── loop.h, loop.c
├── input.h, input.c
├── level.h, level.c
├── version.c
└── test_*.c
```

## Common pitfalls
<!-- bite: c3d3d6e5-189c-4d69-a465-307dc2c2fc68 -->

1. **Building sounds before `InitAudioDevice()`.** The audio device doesn't exist yet and raylib refuses the loads. After `InitAudioDevice()`, as in Step 3, always — and the device itself comes after `InitWindow`.
2. **A buffer smaller than the tune.** `tone_wav`/`melody_wav` return 0 instead of overflowing, and a 0 handed to `LoadWaveFromMemory` is a silent sound. Size buffers from the durations: 44 header bytes plus $2 \times$ frames.
3. **Forgetting `UpdateMusicStream`.** A `Music` stream that nobody updates plays its first buffer and goes quiet. One call per frame, at the top of the loop.
4. **Setting volume multiplicatively twice.** `SetSoundVolume` *sets* the gain (it doesn't add to it), which is why `apply_volume` can be called any time — [[game-development/libraries/raylib/17-saving-progress|lesson 17]] calls it again after loading the saved volumes.
5. **No fade on a generated tone.** A sine that starts mid-cycle clicks. The 5 ms ramps in `append_sine` are why the beeps sound like beeps.

## Check your understanding
<!-- bite: f52df66f-1c30-47bd-8a8c-de725ee672eb -->

1. <!-- q: exact id="ce998004" answer="0.126" sigfigs="3" -->
   What does `db_to_gain(-18.0f)` return?

   <details><summary>Answer</summary>

   **Formula:** $10^{db/20}$. **What we know:** $db = -18$. $10^{-18/20} = 10^{-0.9} = \mathbf{0.126}$.

   </details>

2. <!-- q: exact id="e5cbc2ae" answer="0.501" sigfigs="3" -->
   The mix has master at −3 dB and sfx at −3 dB. What does `effective_gain(&mix, BUS_SFX)` return?

   <details><summary>Answer</summary>

   **Formula:** $10^{(master + bus)/20}$. **What we know:** $-3 + (-3) = -6$ dB, and $10^{-6/20} = 10^{-0.3} = \mathbf{0.501}$.

   </details>

3. <!-- q: mcq id="8e852a18" -->
   Why do the sounds play through each sound's own `SetSoundVolume` instead of through one shared gain knob?

   - [x] raylib has no bus graph; each Sound carries its own volume, computed from its bus plus the master
   - [ ] Because `SetSoundVolume` is faster
   - [ ] Because sounds can't share a channel
   - [ ] The mixer maths requires it per sound

   <details><summary>Answer</summary>

   raylib's mixer plays `Sound` objects, each with its own volume — there is no master gain node to route through. The buses live in the `Mix` struct, and `effective_gain` folds bus + master into the one number each sound gets.

   </details>

## Before moving on
<!-- bite: b8e3b7f7-e77d-40be-8d98-e84c7a5853cf -->

You're done when the tune loops, every event has a sound, the tests pass, and you can convert any dB setting to the gain `SetSoundVolume` wants.

**Next:** [[game-development/libraries/raylib/16-screens-menus-and-the-hud|Screens, Menus and the HUD]]. The game starts instantly and never ends. It needs a title, a pause and an ending.

## About this lesson
<!-- bite: abdb4539-f575-43ae-a7ff-251b57527194 -->

- **Not run yet:** the game hasn't been run by you, so the tune and beeps are what the code should play, not what you heard. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/15-sound-and-volume/index|Canvas and Three.js 14]] with the same decibel maths and event sounds. Read [[game-development/15-game-audio|the core lesson]] alongside it.
- **Written:** 2026-12-12.
