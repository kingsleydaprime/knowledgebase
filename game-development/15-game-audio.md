---
id: 791362ec-e407-4271-bebd-aba195915f44
---

# Game Audio

**Game audio is two kinds of sound.**

## Before you start
<!-- bite: 0c1331fe-3871-4691-95ab-060fbb349036 -->

You've done [[game-development/14-character-collisions|Character Collisions]]: you have events worth hearing (jump, stomp, puff-puff, hurt).

After this lesson you will be able to:

- route sounds through buses so music and effects have separate volumes;
- turn decibels into the gain multiplier audio code uses, and back;
- explain why a game can't play sound until the player does something.

## What game audio is
<!-- bite: 01877936-b3d4-4447-981f-c6973e0d14ba -->

Ada stomps a goat in silence, and players notice. How does a game play sounds, and keep music from drowning them? **Sound effects** (sfx) are short and triggered by events: a jump, a stomp, a coin. **Music** plays in the background, usually looping. Players want to turn each up or down on its own, so a game never sends sounds straight to the speakers. It sends them through **buses**: an sfx bus, a music bus, and a master bus they both feed.

## Think of it like this
<!-- bite: eb8b58ea-5943-4db4-8b78-e22d70b07144 -->

A mixing desk at a church or a party: each microphone and instrument comes in on its own slider, groups of them go to a group slider (all the singers, all the drums), and one master slider at the end sets the whole room. Turning down "drums" doesn't touch the singers. Game buses are exactly those group sliders. Where the picture stops working: a real desk has dozens of channels and effects; a small game needs three sliders.

## Terms used in this lesson
<!-- bite: 0f255ee1-53e6-4f82-b688-75343fbdfd41 -->

1. **Gain**: Gain is the number a sound's signal is multiplied by. 1 leaves it as it is, 0.5 halves it, 0 silences it.
2. **Decibel (dB)**: A decibel is a way of describing a change in loudness on a scale that matches how ears hear. 0 dB means no change; negative is quieter.
3. **Bus**: A bus is a shared volume control that several sounds go through on their way to the speakers.
4. **Autoplay policy**: The autoplay policy is a browser rule (and a phone rule) that a page can't play sound until the user has clicked or pressed a key.

## 1. Buses
<!-- bite: cfda73f1-b430-4646-8b7e-28e900fff545 -->

![Sounds go into an sfx bus at 0 dB or a music bus at minus 12 dB; both go into a master bus, then the speakers](images/gd-audio-buses.svg)

Rooftop Runner's settings:

1. sfx bus at **0 dB** (full).
2. music bus at **−12 dB**, so the music sits behind the effects.
3. master at **0 dB**, the player's overall volume.

A sound's real gain comes from every bus it passes through. In decibels you simply **add** them; in gain you **multiply**. That's why sound people work in decibels.

## 2. Decibels and gain
<!-- bite: 29c8d91b-5c19-40b8-ad5e-89fa3b5a2436 -->

In words: every 20 dB is a factor of 10 in gain, so −20 dB is a tenth. Every −6 dB roughly halves the gain. As a formula:

$$\text{gain} = 10^{\,\text{dB}/20} \qquad\qquad \text{dB} = 20 \log_{10}(\text{gain})$$

![Decibels against gain: 0 dB is 1, minus 6 dB is 0.501, minus 12 dB is 0.251, minus 20 dB is 0.1](images/gd-decibels.svg)

## 3. Worked examples
<!-- bite: d151441d-d3c0-48a4-a1aa-ee4e4ca13f67 -->

**Example 1: the music bus.** −12 dB. gain = 10^(−12/20) = 10^(−0.6) = **0.251**, about a quarter.

**Example 2: halving.** −6 dB. gain = 10^(−0.3) = **0.501**. And back: a gain of exactly 0.5 is 20 × log₁₀(0.5) = **−6.02 dB**.

**Example 3: two buses.** The player turns master down to −6 dB; the music bus is at −12 dB. Add: −6 + (−12) = −18 dB. gain = 10^(−0.9) = **0.126**. Check by multiplying: 0.501 × 0.251 = 0.126.

**Example 4: a tenth.** −20 dB. gain = 10^(−1) = **0.1**.

## 4. Why sliders use decibels
<!-- bite: ce5af686-a36c-44dc-b919-03b5eefb0d02 -->

Ears hear loudness roughly by ratios: going from gain 0.1 to 0.2 sounds like as big a change as 0.5 to 1. A volume slider that moves gain in equal steps seems to do nothing for most of its travel and then everything at the top. A slider in decibels (say −40 to 0 dB) changes loudness evenly along its whole length.

## 5. The autoplay rule
<!-- bite: 61fc2677-7228-4411-87f5-31cff95bbe8c -->

Browsers block sound until the player interacts with the page, so a game can't start its music on load. The usual fix: create (or resume) the audio system on the first key press or click, which in a game is the "press Enter to start" on the title screen. Phones and consoles have similar rules about when audio may start.

## Common pitfalls
<!-- bite: 1328895d-05ba-4ce5-98a1-a0959073bc4d -->

1. **Sounds straight to the speakers.** Then there's no way to set music and effects separately. Always go through buses.
2. **Linear volume sliders.** Use decibels, or the slider feels broken.
3. **Starting music on page load.** It's blocked, often silently. Start audio from the first input.
4. **The same sound every time.** A jump sound repeated exactly a hundred times gets tiring. Vary its pitch by a few percent each time.

## Check your understanding
<!-- bite: 19ddd987-d5e4-4ab5-b523-705e1f090048 -->

1. <!-- q: exact id="a2c3e4f6" answer="0.01" -->
   What gain does −40 dB give?

   <details><summary>Answer</summary>

   10^(−40/20) = 10^(−2) = 0.01.

   </details>

2. <!-- q: mcq id="b4d5f6a8" -->
   A sound passes through a bus at −6 dB and a master at −6 dB. What's its total in decibels?

   - [x] −12 dB
   - [ ] −36 dB
   - [ ] −6 dB
   - [ ] 0 dB

   <details><summary>Answer</summary>

   Decibels add: −6 + (−6) = −12 dB (gain about 0.25).

   </details>

3. <!-- q: open id="c6e7a8b0" -->
   Why can't a browser game start its music the moment the page loads?

   <details><summary>Answer</summary>

   Browsers have an autoplay policy: no sound until the user has interacted with the page. The game starts or resumes its audio on the first key press or click, usually the one that starts the game.

   </details>

## Check your understanding: worked problems
<!-- bite: 0aabd2c4-9643-4ff9-9a98-18f2f980c423 -->

1. <!-- q: exact id="d8f9b0c2" answer="0.708" sigfigs="3" -->
   What gain does −3 dB give?

   <details><summary>Answer</summary>

   10^(−3/20) = 10^(−0.15) = 0.708.

   </details>

2. <!-- q: exact id="e0a1c2d4" answer="-12.04" accept="−12.04|-12.0|−12.0" tolerance="0.05" -->
   A sound's gain is 0.25. How many decibels is that?

   <details><summary>Answer</summary>

   20 × log₁₀(0.25) = 20 × (−0.602) = −12.04 dB.

   </details>

3. <!-- q: exact id="f2b3d4e6" answer="0.1" -->
   Music runs through a bus at −14 dB and a master at −6 dB. What gain does it end up with?

   <details><summary>Answer</summary>

   −14 + (−6) = −20 dB, and 10^(−1) = 0.1.

   </details>

## Before moving on
<!-- bite: b94b97ec-7e3a-4d1b-890c-0f1433c22b34 -->

You can convert between decibels and gain both ways, and add up a sound's buses.

**Next:** [[game-development/16-game-states-and-menus|Game States and Menus]]. The game has sound, a goal and a way to lose. It needs a title screen, a pause, and a "you won".

## Do it in your tool
<!-- bite: 6be0a49b-1c0f-46e4-852a-a54f2b28e04f -->

- [[game-development/libraries/canvas-threejs/15-sound-and-volume/index|Canvas and Three.js: Sound and Volume]]

## Related
<!-- bite: 9221c609-3266-4874-a9cd-e6426c3ed466 -->

- [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]]: the maths behind decibels.
- [[digital-signal-processing/index|Digital Signal Processing]]: what sound is as numbers.

## About this lesson
<!-- bite: e322e413-5513-49b9-9dee-2e331da2c818 -->

- **Level:** beginner. A core lesson of [[game-development/index|Game Development]].
- **Checked:** the gains 0.501, 0.251, 0.1, 0.126 and −6.02 dB are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
