---
id: 8fde2bd0-0864-4068-a95c-e28f1feeeb83
---

# Sound and Volume

**Sound people measure loudness in decibels, but Pygame's `set_volume` wants a plain multiplier between 0 and 1 — so the game keeps a tiny mixer in decibels and converts at the last moment.**

## Before you start
<!-- bite: d36a976b-d598-421d-ab35-1704e532db0b -->

You have [[game-development/libraries/pygame/14-goats-2|Goats 2]]: goats chase, stomps bounce, hurts cost lives — all in silence. Read [[game-development/15-game-audio|Game Audio]], which explains buses, decibels and why each −6 dB roughly halves the signal.

After this lesson you will be able to:

- convert decibels to gain with `mixer.py`, and test it;
- generate short tones and a looping tune as WAV bytes with `tones.py`;
- play them through Pygame's mixer at the right volume per bus.

## What decibels are
<!-- bite: 546aa025-f184-4523-b34f-de228674fa85 -->

How loud is loud? There is no browser autoplay rule to work around here: Pygame's mixer starts with `pygame.init()`. The sounds themselves are generated as WAV data in memory — sine-wave beeps and a little tune — so the game ships no audio files at all.

## Terms used in this lesson
<!-- bite: 8a929843-5164-43c5-991a-3868cde3d730 -->

1. **Gain**: Gain is the multiplier applied to a sound's samples: 1.0 is unchanged, 0.5 is half as loud, 0 is silence. Pygame's `set_volume` takes a gain.
2. **Decibel**: A decibel (dB) is a logarithmic loudness unit: −6 dB is about half the gain, −12 dB about a quarter, −20 dB a tenth. Settings are stored in dB; playback converts with $10^{db/20}$.
3. **Bus**: A bus is a volume knob that several sounds share — here an `sfx` bus and a `music` bus, both under a `master`. Pygame has no bus graph, so each sound's volume is the product of its bus and the master, computed through the mixer.
4. **WAV**: WAV is the simplest sound file format — a header plus raw samples. `tones.py` builds WAV bytes in memory and hands them to `pygame.mixer.Sound(file=...)`, which decodes the header itself.

## Where we stopped
<!-- bite: f5347609-ac89-428c-a48b-f0f702e855e2 -->

Every event — jump, stomp, puff-puff, hurt — happens silently.

## Step 1: the decibel maths
<!-- bite: 4ff0930f-5dee-4dad-812c-b1784a5b4d0d -->

Make `mixer.py`. It is the same small module in every Rooftop Runner in this vault, because the maths does not care which library plays the sounds:

```python
# Loudness in decibels, the way sound people talk about it, turned into
# the plain multiplier (gain) that pygame's set_volume wants.
import math

# Every -6 dB roughly halves the signal; -20 dB is a tenth.
def db_to_gain(db: float) -> float:
    return 10 ** (db / 20)


def gain_to_db(gain: float) -> float:
    return 20 * math.log10(gain)


# The gain a sound really gets: its bus, then the master. A mix is
# {"master": dB, "music": dB, "sfx": dB} with 0 dB = full volume.
def effective_gain(mix: dict, bus: str) -> float:
    return db_to_gain(mix["master"] + mix[bus])
```

![Gain = 10 to the power dB over 20: 0 dB is 1, −6 dB is 0.501, −12 dB is 0.251, −20 dB is 0.1](../../images/gd-decibels.svg)

![Sounds go into an sfx bus at 0 dB or a music bus at −12 dB, both into the master gain, then the speakers](../../images/gd-audio-buses.svg)

(Pygame cannot route sounds through actual gain nodes the way a browser does; the buses exist as numbers in the mix dict, and every sound's real volume is `effective_gain` of its bus. The picture is the *policy*; `set_volume` is how Pygame enforces it, per sound.)

## Step 2: beeps and a tune, generated
<!-- bite: 21300cf4-f7ee-4e60-862e-a3a126522f20 -->

Make `tones.py`:

```python
# Short sound effects and a tune, generated as WAV data in memory.
# No sound files to ship: a sine wave, faded at both ends so it doesn't click.
import io
import math
import struct
import wave

RATE = 44100          # samples per second, the mixer's usual rate


def _wav(samples: list[int]) -> bytes:
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)             # 16-bit samples
        w.setframerate(RATE)
        w.writeframes(struct.pack(f"<{len(samples)}h", *samples))
    return out.getvalue()


def _sine(freq: float, seconds: float, amp: float = 0.5) -> list[int]:
    n = int(RATE * seconds)
    fade = min(n // 20, RATE // 200)          # 5 ms fade in and out
    samples = []
    for i in range(n):
        env = 1.0
        if i < fade:
            env = i / fade
        elif i >= n - fade:
            env = (n - 1 - i) / fade
        samples.append(int(amp * 32767 * env * math.sin(2 * math.pi * freq * i / RATE)))
    return samples


def make_tone(freq: float, seconds: float) -> bytes:
    """One beep, as WAV bytes ready for pygame.mixer.Sound(file=...)."""
    return _wav(_sine(freq, seconds))


def make_melody(notes: list[tuple[float, float]]) -> bytes:
    """A tune from (frequency, seconds) notes, as WAV bytes. 0 Hz is a rest."""
    samples: list[int] = []
    for freq, seconds in notes:
        if freq == 0:
            samples += [0] * int(RATE * seconds)
        else:
            samples += _sine(freq, seconds, amp=0.35)
    return _wav(samples)
```

The fade is not decoration: a sine wave that starts at full volume mid-cycle clicks audibly. Five milliseconds of ramp at each end costs nothing.

## Step 3: wire it into main.py
<!-- bite: bf61b9a3-f409-4820-84bc-a626c1fed1b1 -->

After `pygame.init()` (which starts the mixer), build the sounds once, set their volumes through the mixer, and start the music looping:

```python
import io

from mixer import effective_gain
from tones import make_melody, make_tone

mix = {"master": 0, "music": -12, "sfx": 0}     # dB per bus; lesson 17 loads these from the save

sounds = {
    "jump": pygame.mixer.Sound(file=io.BytesIO(make_tone(660, 0.08))),
    "stomp": pygame.mixer.Sound(file=io.BytesIO(make_tone(880, 0.10))),
    "puff": pygame.mixer.Sound(file=io.BytesIO(make_tone(1320, 0.05))),
    "hurt": pygame.mixer.Sound(file=io.BytesIO(make_tone(110, 0.30))),
}
music = pygame.mixer.Sound(file=io.BytesIO(make_melody([
    (523, 0.18), (659, 0.18), (784, 0.18), (659, 0.18),
    (0, 0.09), (784, 0.18), (659, 0.18), (523, 0.36),
])))


def apply_volume() -> None:
    for sound in sounds.values():
        sound.set_volume(effective_gain(mix, "sfx"))
    music.set_volume(effective_gain(mix, "music"))


apply_volume()
music.play(loops=-1)          # loop the tune for ever (until the program ends)
```

Then call the sounds where things happen — the same four events as every other subject's Rooftop Runner:

- **jump**: in `update`, when she leaves the ground upward. You already save `was_on_ground` nowhere yet — add it before `update_player`, then after it: `if was_on_ground and ada.vy < 0: sounds["jump"].play()`.
- **stomp**: in the stomp branch from [[game-development/libraries/pygame/14-goats-2|lesson 14]], next to `ada.vy = -STOMP_BOUNCE`.
- **puff**: in the puff-puff collect branch from [[game-development/libraries/pygame/08-collisions-1|lesson 08]].
- **hurt**: at the top of `hurt()`.

**Done when** the tune starts when the game opens and loops quietly under everything (0.251 gain — a quarter of full), and each of the four events has its own beep: a rising chirp for jumping, a brighter one for stomping, a high tick for puff-puff, a low thud for hurting.

## Step 4: test it
<!-- bite: 78ba6bfa-551a-4c42-8293-c946df4ad6ae -->

Make `test_mixer.py` and `test_tones.py`:

```python
import unittest

from mixer import db_to_gain, effective_gain, gain_to_db


class TestMixer(unittest.TestCase):
    def test_db_to_gain(self):
        self.assertAlmostEqual(db_to_gain(0), 1.0)
        self.assertAlmostEqual(db_to_gain(-6), 0.501, places=3)
        self.assertAlmostEqual(db_to_gain(-12), 0.251, places=3)
        self.assertAlmostEqual(db_to_gain(-20), 0.1, places=3)
        self.assertAlmostEqual(db_to_gain(-18), 0.126, places=3)

    def test_gain_to_db(self):
        self.assertAlmostEqual(gain_to_db(0.5), -6.02, places=2)

    def test_buses_add(self):
        mix = {"master": -3, "music": -12, "sfx": -3}
        self.assertAlmostEqual(effective_gain(mix, "sfx"), 0.501, places=3)
        self.assertAlmostEqual(effective_gain(mix, "music"), db_to_gain(-15), places=9)
```

```python
import struct
import unittest
import wave
from io import BytesIO

from tones import RATE, make_melody, make_tone


def read_wav(data):
    with wave.open(BytesIO(data), "rb") as w:
        frames = w.getnframes()
        params = (w.getnchannels(), w.getsampwidth(), w.getframerate())
        raw = w.readframes(frames)
    return params, struct.unpack(f"<{frames}h", raw)


class TestTones(unittest.TestCase):
    def test_tone_shape(self):
        params, samples = read_wav(make_tone(660, 0.1))
        self.assertEqual(params, (1, 2, RATE))
        self.assertEqual(len(samples), RATE // 10)
        self.assertEqual(samples[0], 0)                    # faded in from silence
        self.assertGreater(max(abs(s) for s in samples), 10_000)

    def test_melody_length_and_rest(self):
        params, samples = read_wav(make_melody([(440, 0.1), (0, 0.05), (880, 0.1)]))
        self.assertEqual(len(samples), int(RATE * 0.25))
        rest = samples[int(RATE * 0.1): int(RATE * 0.15)]
        self.assertTrue(all(s == 0 for s in rest))
```

Run `python -m unittest test_mixer test_tones -v`. Neither test needs Pygame: the maths and the WAV bytes are pure Python, which is the point of keeping them out of `main.py`.

**Done when** the five tests pass: 0, −6, −12, −18 and −20 dB; 0.5 as −6.02 dB; the buses adding to 0.501; and a generated tone reading back as 44,100 Hz, 16-bit mono samples starting from silence.

## Your project so far
<!-- bite: 7a55c522-cf05-444d-9bb5-c4777b7a4bdd -->

```text
rooftop-runner/
├── main.py       sounds built once, volumes through the mixer, music looping
├── mixer.py      db_to_gain, gain_to_db, effective_gain
├── tones.py      make_tone, make_melody
├── … the rest as before
```

## Common pitfalls
<!-- bite: f222c4e6-0eb4-41bd-b8d5-7a60d4f1d4ab -->

1. **Passing WAV bytes to `Sound(buffer=...)`.** `buffer` expects raw samples in the mixer's format, not a WAV file — the header bytes would play as noise. WAV data goes through `Sound(file=BytesIO(...))`, which decodes it properly.
2. **Creating sounds before `pygame.init()`.** The mixer doesn't exist yet; `pygame.mixer.Sound` raises. After `init()`, as in Step 3, always.
3. **Setting volume multiplicatively twice.** `set_volume` *sets* the gain (it doesn't add to it), which is why `apply_volume` can be called any time — [[game-development/libraries/pygame/17-saving-progress|lesson 17]] calls it again after loading the saved volumes.
4. **No fade on a generated tone.** A sine that starts mid-cycle clicks. The 5 ms ramps in `_sine` are why the beeps sound like beeps.

## Check your understanding
<!-- bite: 1d5359fe-0e8c-4304-913d-357502e21c30 -->

1. <!-- q: exact id="ba0272b3" answer="0.126" sigfigs="3" -->
   What does `db_to_gain(-18)` return?

   <details><summary>Answer</summary>

   **Formula:** $10^{db/20}$. **What we know:** $db = -18$. $10^{-18/20} = 10^{-0.9} = \mathbf{0.126}$.

   </details>

2. <!-- q: exact id="451f22cc" answer="0.501" sigfigs="3" -->
   The mix has master at −3 dB and sfx at −3 dB. What does `effective_gain(mix, "sfx")` return?

   <details><summary>Answer</summary>

   **Formula:** $10^{(master + bus)/20}$. **What we know:** $-3 + (-3) = -6$ dB, and $10^{-6/20} = 10^{-0.3} = \mathbf{0.501}$.

   </details>

3. <!-- q: mcq id="001658a0" -->
   Why do the sounds play through each sound's own `set_volume` instead of through one shared gain knob?

   - [x] Pygame has no bus graph; each Sound carries its own volume, computed from its bus plus the master
   - [ ] Because `set_volume` is faster
   - [ ] Because sounds can't share a channel
   - [ ] The mixer maths requires it per sound

   <details><summary>Answer</summary>

   Pygame's mixer plays `Sound` objects, each with its own volume — there is no master gain node to route through. The buses live in the mix dict, and `effective_gain` folds bus + master into the one number each sound gets.

   </details>

## Before moving on
<!-- bite: 79f9a35c-813e-4aa2-9b18-c057c9c3ffe4 -->

You're done when the tune loops, every event has a sound, the tests pass, and you can convert any dB setting to the gain `set_volume` wants.

**Next:** [[game-development/libraries/pygame/16-screens-menus-and-the-hud|Screens, Menus and the HUD]]. The game starts instantly and never ends. It needs a title, a pause and an ending.

## About this lesson
<!-- bite: 1f445c03-4be1-457d-ab1d-44ff92591366 -->

- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]], following [[game-development/libraries/canvas-threejs/15-sound-and-volume/index|Canvas and Three.js 14]] with the same decibel maths and event sounds.
- **Written:** 2026-12-12.
