---
id: 82d6e94d-20d4-4f43-9928-eed0a9695ff5
---

# Sound and Volume

Everything happens in silence. How do we make sounds with Web Audio, through buses, past the autoplay rule?

## Before you start
<!-- bite: 94c1de28-6ef0-4ac0-b205-bb413b96f7b4 -->

You've done [[game-development/libraries/canvas-threejs/13-goats-2/index|Goats 2]] and read [[game-development/15-game-audio|Game Audio]], which explains buses, decibels and the autoplay rule.

After this lesson you will be able to:

- convert decibels to gain with `mixer.ts`, and test it;
- build a master bus, a music bus and an sfx bus from Web Audio gain nodes;
- make short sound effects with an oscillator, so the game needs no sound files.

## What Web Audio is
<!-- bite: cb78642c-79fa-4602-adee-d409140bb316 -->

**Web Audio** is the browser's audio system. You make an `AudioContext`, then connect **nodes** into a graph that ends at `audio.destination`, the speakers. A `GainNode` is a volume knob; an `OscillatorNode` makes a tone of a given frequency. Three gain nodes connected together are our three buses.

## Where we stopped
<!-- bite: f0cdf346-2955-4081-8e37-02ac2e26b0f8 -->

Goats chase and get stomped; Ada has lives. No sound.

## Step 1: the decibel maths
<!-- bite: 4554534b-23d9-4804-b847-90df2217ae6d -->

Make `src/mixer.ts`:

```ts
// Loudness in decibels, the way sound people talk about it, turned into
// the plain multiplier (gain) that Web Audio wants.

// Every −6 dB roughly halves the signal; −20 dB is a tenth.
export function dbToGain(db: number): number {
  return 10 ** (db / 20);
}

export function gainToDb(gain: number): number {
  return 20 * Math.log10(gain);
}

export type Mix = { master: number; music: number; sfx: number };   // in dB, 0 = full

// The gain a sound on one bus really gets: its bus, then the master.
export function effectiveGain(mix: Mix, bus: "music" | "sfx"): number {
  return dbToGain(mix.master + mix[bus]);
}
```

![Sounds go into an sfx bus at 0 dB or a music bus at minus 12 dB, both into master, then the speakers](../../../images/gd-audio-buses.svg)

## Step 2: the buses, made on the first key
<!-- bite: 7d9e0c0a-b034-4709-958a-7c8eb609d727 -->

In `main.ts`:

```ts
import { dbToGain } from "./mixer.ts";

let audio: AudioContext | null = null;
let sfxBus: GainNode;

function startAudio(): void {
  if (audio) return;
  audio = new AudioContext();
  const master = audio.createGain();
  master.gain.value = dbToGain(0);
  master.connect(audio.destination);
  sfxBus = audio.createGain();
  sfxBus.gain.value = dbToGain(0);
  sfxBus.connect(master);
  // a music bus is the same, at dbToGain(-12), for when you add a song
}

function beep(freq: number, seconds: number): void {
  if (!audio) return;
  const osc = audio.createOscillator();
  const env = audio.createGain();
  osc.frequency.value = freq * (0.97 + Math.random() * 0.06);   // vary pitch a little each time
  env.gain.value = 0.2;
  osc.connect(env).connect(sfxBus);
  osc.start();
  osc.stop(audio.currentTime + seconds);
}

// at the top of the keydown handler:
startAudio();
```

## Step 2: a sound for each event
<!-- bite: 328aec96-cf1e-4763-af0f-f546cd1f4acc -->

Then call `beep` where things happen: `beep(660, 0.08)` when Ada leaves the ground with `vy < 0`, `beep(880, 0.1)` on a stomp, `beep(1320, 0.05)` on a puff-puff, `beep(110, 0.3)` when hurt.

**Done when** the first key press turns sound on, and each of the four events has its own sound.

## Step 3: test it
<!-- bite: febdb88d-cbce-4cb0-8272-f01440f259ef -->

Copy the lab's test to `src/mixer.test.ts`.

**Done when** the three tests pass: 0, −6, −12 and −20 dB; 0.5 as −6.02 dB; and the buses adding to 0.126.

## Your project so far
<!-- bite: 27d49797-9345-48a9-9cc2-fb3f674255db -->

```text
src/
├── main.ts       AudioContext on the first key; master and sfx buses; beeps on events
├── mixer.ts      dbToGain, gainToDb, effectiveGain
├── … the rest as before
```

## Common pitfalls
<!-- bite: c1b011e7-56a4-4c88-9f00-fd48f5e80d77 -->

1. **Creating the `AudioContext` on page load.** It starts suspended and stays silent. Create it from the key press.
2. **Connecting sounds to `audio.destination`.** They skip the buses, so the volume settings don't reach them.
3. **Reusing an oscillator.** An `OscillatorNode` plays once; make a new one per sound. They're cheap.

## Check your understanding
<!-- bite: 77738f49-5207-4f38-9c38-9c3c700b73cc -->

1. <!-- q: exact id="4d5e6f7b" answer="0.126" sigfigs="3" -->
   What does `dbToGain(-18)` return?

   <details><summary>Answer</summary>

   10^(−18/20) = 10^(−0.9) = 0.126.

   </details>

2. <!-- q: exact id="8f9a0b1d" answer="0.501" sigfigs="3" -->
   The mix has master at −3 dB and sfx at −3 dB. What does `effectiveGain(mix, "sfx")` return?

   <details><summary>Answer</summary>

   −3 + (−3) = −6 dB, and 10^(−0.3) = 0.501.

   </details>

3. <!-- q: mcq id="2b3c4d5f" -->
   Where does the game create its `AudioContext`?

   - [x] in the keydown handler, the first time a key is pressed
   - [ ] when the page loads
   - [ ] in `update`, every step
   - [ ] in `draw`

   <details><summary>Answer</summary>

   On the first key press: browsers only allow sound after the player has done something.

   </details>

## Before moving on
<!-- bite: ad173b15-39f5-45fa-9eda-a65b22481573 -->

You're done when every event has a sound and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/15-screens-menus-and-the-hud/index|Screens, Menus and the HUD]]. The game starts instantly and never ends. It needs a title, a pause and an ending.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/14-sound-and-volume/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py sound-and-volume/typescript` runs the tests and checks this page still shows the same `mixer.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 5d023b57-b9ac-4063-acae-8de5247c3bde -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 14 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
