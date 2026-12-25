---
id: 0b311810-8c0a-469f-a776-d9f6284484b5
---

# Sound

**Sound is a push that runs through a gas, a liquid or a solid, and it runs fastest in the stiffest one.**

## Before you start
<!-- bite: 5a5c9a8b-994b-49e2-8ed4-be3c5870c768 -->

- You know longitudinal waves and $v = f\lambda$: [[physics/16-waves|Waves]].
- You know nodes, antinodes and harmonics: [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].
- You know the bulk modulus and Young's modulus: [[physics/29-elasticity|Elasticity]].
- You know kelvin and the gas constant $R$: [[physics/05-the-gas-laws|The Gas Laws]].

**What you will be able to do after this lesson:**

1. Find the speed of sound in a gas, a liquid and a solid.
2. Use decibels.
3. Find the notes of open and closed pipes.

## What sound is
<!-- bite: 2897c335-df5a-4cf9-ae6d-d57c39e9ac17 -->

Put your hand on a loudspeaker. It shakes. When it moves out, it squeezes the air in front of it. When it moves back, it leaves the air thin. These squeezes run away from it to your ear, and shake your eardrum.

> **Sound is a longitudinal mechanical wave: a series of compressions and rarefactions that travels through a medium.**

- A **compression** is a place of high pressure, and a **rarefaction** is one of low pressure.
- **Mechanical** means that it needs a medium. In a vacuum there is silence.

![A loudspeaker sends squeezed and thin layers of air, with a graph of the pressure.](images/snd-what.svg)

## Which sounds can we hear?
<!-- bite: 3917e914-3c8c-4158-85f9-0112fac55d17 -->

| Frequency | Name | Who uses it |
| :--- | :--- | :--- |
| below 20 Hz | **infrasound** | elephants, earthquakes |
| 20 Hz to 20 000 Hz | **audible sound** | you (babies hear the high ones best) |
| above 20 000 Hz | **ultrasound** | bats, dogs, a scan before birth |

![The range of frequencies: infrasound, audible sound and ultrasound.](images/snd-range.svg)

## What fixes the speed
<!-- bite: 231505c4-fce1-408e-8fb8-158eac2bdd1f -->

Every formula for the speed of sound has the same shape:

$$v = \sqrt{\frac{\text{stiffness}}{\text{density}}}$$

A stiff medium pushes back hard, so the push is passed on quickly. A dense one is heavy to move, so it is slow.

| Medium | Speed of sound |
| :--- | :-: |
| air, 0 °C | 331 m/s |
| water | about 1500 m/s |
| steel | about 5000 m/s |

"But steel is much denser than air!" True. But it is about a million times stiffer, and that wins.

![Three bars: air 331, water 1480 and steel 5050 m/s.](images/snd-speeds.svg)

## Sound in a gas
<!-- bite: 6cdd87b5-983b-4c2d-8a3a-e377332520b3 -->

> **The speed of sound in a gas is $v = \sqrt{\dfrac{\gamma p}{\rho}} = \sqrt{\dfrac{\gamma RT}{M}}$.**

- $p$ is the pressure, and $\rho$ is the density.
- $\gamma$ ("gamma") is a number for the kind of gas: 1.40 for air. The squeezes are so quick that the gas gets hot inside them, and $\gamma$ takes care of that.
- $T$ is the temperature in **kelvin**, and $M$ is the mass of one mole, in kg.

Look at the second form. There is no pressure in it! If you double the pressure, the density doubles too. So the speed depends only on the **gas** and its **temperature**.

![Hot air carries sound faster: the speed against the temperature.](images/snd-temp.svg)

## Worked example 1: a cold and a hot day
<!-- bite: 375ddf18-f8df-468e-9afa-0dc7e7e78ff2 -->

**Find the speed of sound in air at 0 °C and at 27 °C. ($\gamma = 1.40$, $M = 0.029$ kg/mol, $R = 8.31$ J/mol K)**

$\gamma = 1.40$, $R = 8.31$ J/(mol K), $T = 273$ K, $M = 0.029$ kg/mol, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac{\gamma RT}{M}} &&\text{put T = 273 K in} \\
&= \sqrt{\frac{1.40 \times 8.31 \times 273}{0.029}} &&\text{multiply 1.40 by 8.31} \\
&= \sqrt{\frac{11.634 \times 273}{0.029}} &&\text{multiply 11.634 by 273} \\
&= \sqrt{\frac{3176}{0.029}} &&\text{divide} \\
&= \sqrt{109\,500} &&\text{take the square root} \\
&= \mathbf{331 \text{ m/s}}
\end{aligned}$$

$\gamma = 1.40$, $R = 8.31$ J/(mol K), $T = 300$ K, $M = 0.029$ kg/mol, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac{\gamma RT}{M}} &&\text{put T = 300 K in} \\
&= \sqrt{\frac{1.40 \times 8.31 \times 300}{0.029}} &&\text{multiply 1.40 by 8.31} \\
&= \sqrt{\frac{11.634 \times 300}{0.029}} &&\text{multiply 11.634 by 300} \\
&= \sqrt{\frac{3490.2}{0.029}} &&\text{divide} \\
&= \sqrt{120\,400} &&\text{take the square root} \\
&= \mathbf{347 \text{ m/s}}
\end{aligned}$$

Each degree adds about 0.6 m/s.

![331 m/s in the cold and 347 m/s in the heat.](images/snd-ex1.svg)

## Worked example 2: when does it reach 400 m/s?
<!-- bite: d376545d-9ebf-4317-9e37-d5e80fc970fe -->

**Sound travels at 331 m/s in air at 273 K. At what temperature does it travel at 400 m/s?**

$v$ goes with $\sqrt T$:

$T_1 = 273$ K, $v_2 = 400$ m/s, $v_1 = 331$ m/s, $T_2 = ?$.

$$\begin{aligned}
\frac{v_2}{v_1} &= \sqrt{\frac{T_2}{T_1}} &&\text{square both sides} \\
\left(\frac{v_2}{v_1}\right)^2 &= \frac{T_2}{T_1} &&\text{multiply both sides by T₁} \\
T_2 &= T_1\left(\frac{v_2}{v_1}\right)^2 &&\text{put the values in} \\
&= 273 \times \left(\frac{400}{331}\right)^2 &&\text{divide 400 by 331} \\
&= 273 \times 1.2085^{2} &&\text{square 1.2085} \\
&= 273 \times 1.4605 &&\text{multiply} \\
&= \mathbf{399 \text{ K}}
\end{aligned}$$

That is 126 °C.

![The curve of the speed, with 331 at 273 K and 400 at 399 K.](images/snd-ex2.svg)

## Sound in liquids and solids
<!-- bite: 8bb107fa-60bb-4a21-a858-f242faaf4b6e -->

A liquid is stiff against **squeezing**, so its stiffness is the bulk modulus $K$. In a long thin rod, it is Young's modulus $E$.

$$\begin{aligned}
\text{liquid: } v &= \sqrt{\frac K\rho} \\
\text{rod: } v &= \sqrt{\frac E\rho}
\end{aligned}$$

A solid can do one more thing: it can carry a **sideways** shake too, because its layers hold on to each other. So an earthquake sends two waves through the ground. The longitudinal one is quicker and knocks first. The transverse one comes later, and it does the damage.

![Water is squeezed from all sides, and a rod along its length.](images/snd-media.svg)

## Worked example 3: water and steel
<!-- bite: d97719b0-2ce7-4e1e-8174-d5d4b5680190 -->

**Find the speed of sound in water ($K = 2.2 \times 10^9$ Pa, 1000 kg/m³) and in a steel rail ($E = 2.0 \times 10^{11}$ Pa, 7850 kg/m³).**

$K = 2.2 \times 10^9$ Pa, $\rho = 1000$ kg/m³, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac K\rho} &&\text{put the water in} \\
&= \sqrt{\frac{2.2 \times 10^9}{1000}} &&\text{divide} \\
&= \sqrt{2\,200\,000} &&\text{take the square root} \\
&= \mathbf{1480 \text{ m/s}}
\end{aligned}$$

$E = 2.0 \times 10^{11}$ Pa, $\rho = 7850$ kg/m³, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac E\rho} &&\text{put the steel in} \\
&= \sqrt{\frac{2.0 \times 10^{11}}{7850}} &&\text{divide} \\
&= \sqrt{2.548 \times 10^7} &&\text{take the square root} \\
&= \mathbf{5050 \text{ m/s}}
\end{aligned}$$

![A fish and a rail with their speeds.](images/snd-ex3.svg)

## Worked example 4: one blow, two sounds
<!-- bite: f9613b93-7d08-4479-91c9-3a3fc6d4980a -->

**A man strikes a rail 1020 m from you. You hear the blow twice: first through the steel, then through the air. How long is the gap? (340 m/s in air, 5050 m/s in steel)**

$d = 1020$ m, $v = 340$ m/s, $t = ?$.

$$\begin{aligned}
t &= \frac dv &&\text{put the air in} \\
&= \frac{1020}{340} &&\text{divide} \\
&= 3.00 \text{ s}
\end{aligned}$$

$d = 1020$ m, $v = 5050$ m/s, $t = ?$.

$$\begin{aligned}
t &= \frac dv &&\text{put the steel in} \\
&= \frac{1020}{5050} &&\text{divide} \\
&= 0.20 \text{ s}
\end{aligned}$$

The gap is $3.00 - 0.20 = \mathbf{2.80}$ **s**.

![A hammer on a rail: 0.20 s through the steel, 3.00 s through the air.](images/snd-ex4.svg)

## Pitch, loudness and quality
<!-- bite: f9d5fbad-3f67-497d-a86b-49395c47092f -->

You can tell a talking drum from a trumpet with your eyes closed. Three things describe a musical sound:

1. **Pitch**: This is how high or low the note is. It depends on the **frequency**.
2. **Loudness**: This is how strong the sound seems. It depends on the **amplitude**.
3. **Quality** (also: timbre): This is what makes two instruments sound different on the same note. It depends on the **harmonics** that come with the fundamental.

![Three pairs of waves: more waves for pitch, taller for loudness, another shape for quality.](images/snd-three.svg)

## Decibels
<!-- bite: 83016eb1-9806-4d52-96d2-9102bdac326e -->

The loudest sound you can stand is a million million times as strong as the softest one you can hear. Such numbers are no fun. So we count the zeros instead:

$$\beta = 10\log_{10}\frac{I}{I_0}$$

- $\beta$ ("beta") is the **sound level** in decibels (dB).
- $I_0 = 1.0 \times 10^{-12}$ W/m² is the softest sound that a person can hear.

**Ten times** the intensity adds **10 dB**. Twice the intensity adds 3 dB.

A whisper has 30 dB, talk 60 dB, a generator beside you 90 dB. Above 85 dB, all day long, your ears get damaged.

![A ladder of sounds from 0 to 120 dB.](images/snd-db.svg)

## Worked example 5: the generator next door
<!-- bite: 8eb8d5af-ed80-4f31-8694-42680acafa55 -->

**A generator gives $1.0 \times 10^{-5}$ W/m² at your window. Find its level. The neighbour starts a second one, just the same. What is the level now?**

$I = 1.0 \times 10^{-5}$ W/m², $I_0 = 1.0 \times 10^{-12}$ W/m², $\beta = ?$.

$$\begin{aligned}
\beta &= 10\log_{10}\frac{I}{I_0} &&\text{put the values in} \\
&= 10\log_{10}\frac{1.0 \times 10^{-5}}{1.0 \times 10^{-12}} &&\text{divide} \\
&= 10\log_{10}10^7 &&\text{work out the power} \\
&= 10 \log_{10}(1 \times 10^7) &&\text{take the log} \\
&= 10 \times 7 &&\text{multiply} \\
&= \mathbf{70 \text{ dB}}
\end{aligned}$$

$I = 2.0 \times 10^{-5}$ W/m², $I_0 = 1.0 \times 10^{-12}$ W/m², $\beta = ?$.

$$\begin{aligned}
\beta &= 10\log_{10}\frac{I}{I_0} &&\text{put the values in} \\
&= 10 \log_{10}\left(\frac{2.0 \times 10^{-5}}{1.0 \times 10^{-12}}\right) &&\text{divide} \\
&= 10 \log_{10}(2 \times 10^7) &&\text{take the log} \\
&= 10 \times 7.301 &&\text{multiply} \\
&= \mathbf{73 \text{ dB}}
\end{aligned}$$

Two generators are **not** 140 dB. That would be a jet engine in your ear.

![70 dB for one generator and 73 dB for two.](images/snd-ex5.svg)

## Pipes that sing
<!-- bite: ccfd0fcb-ff3a-46ec-b904-df3eedbfaca9 -->

Blow across a bottle, and the air inside makes a stationary wave. The rule for the ends:

- At a **closed** end, the air can't move: a **node**.
- At an **open** end, it moves the most: an **antinode**.

| Pipe | Shortest wave that fits | Fundamental | Harmonics |
| :--- | :--- | :--- | :--- |
| **open** at both ends | $L = \frac\lambda2$ | $f_1 = \dfrac{v}{2L}$ | all: 1, 2, 3, 4 … |
| **closed** at one end | $L = \frac\lambda4$ | $f_1 = \dfrac{v}{4L}$ | only odd: 1, 3, 5 … |

So if you close one end of a pipe, its note drops by half: one octave.

The antinode sits a little outside the open end. This small extra length is the **end correction**.

![Open and closed pipes with their first two modes.](images/snd-pipes.svg)

## Worked example 6: one pipe, two ways
<!-- bite: b91ad23d-2021-4b28-8fad-1512c644e765 -->

**A pipe is 0.25 m long. Find its fundamental and the next note (a) open at both ends, and (b) closed at one end. ($v = 340$ m/s; no end correction.)**

(a) $v = 340$ m/s, $L = 0.25$ m, $f_1 = ?$.

$$\begin{aligned}
f_1 &= \frac{v}{2L} &&\text{put the values in} \\
&= \frac{340}{2 \times 0.25} &&\text{multiply below} \\
&= \frac{340}{0.5} &&\text{divide} \\
&= \mathbf{680 \text{ Hz}}
\end{aligned}$$

The next one is $2f_1 = \mathbf{1360}$ **Hz**.

(b) $v = 340$ m/s, $L = 0.25$ m, $f_1 = ?$.

$$\begin{aligned}
f_1 &= \frac{v}{4L} &&\text{put the values in} \\
&= \frac{340}{4 \times 0.25} &&\text{multiply below} \\
&= \frac{340}{1} &&\text{divide} \\
&= \mathbf{340 \text{ Hz}}
\end{aligned}$$

The next one is $3f_1 = \mathbf{1020}$ **Hz**, because only odd ones fit.

![The open pipe at 680 Hz and the closed one at 340 Hz.](images/snd-ex6.svg)

## Common pitfalls
<!-- bite: 1b289b3a-e69f-432a-9691-fab7bea0d090 -->

- **Celsius in $\sqrt{\frac{\gamma RT}{M}}$.** Use kelvin.
- **"More pressure makes sound faster."** Not in a gas: the density grows with it.
- **Adding decibels.** Add the **intensities**, and then take the log.
- **Giving a closed pipe a second harmonic.** It has only odd ones.
- **"Sound travels best in air."** It is slowest there.

## Check your understanding
<!-- bite: bb421a3c-eb15-471e-983c-d746a2b95f5e -->

1. <!-- q: mcq id="352131c5" -->
   In which one does sound travel fastest?

   - [ ] a vacuum
   - [ ] air
   - [ ] water
   - [x] steel

   <details><summary>Answer</summary>

   Steel is by far the stiffest. In a vacuum there is no sound at all.

   </details>

2. <!-- q: mcq id="a7edf75d" -->
   The air pressure rises, but the temperature stays the same. The speed of sound

   - [ ] rises
   - [ ] falls
   - [x] stays the same
   - [ ] doubles

   <details><summary>Answer</summary>

   The density rises in step with the pressure, so $\frac p\rho$ doesn't change.

   </details>

3. <!-- q: mcq id="e3cf7391" -->
   A flute and a trumpet play the same note equally loud. They sound different because of their

   - [ ] frequency
   - [ ] amplitude
   - [x] harmonics
   - [ ] speed

   <details><summary>Answer</summary>

   That is the quality, and it comes from the harmonics.

   </details>

4. <!-- q: open id="5767f3b0" -->
   You see lightning, and count 6 seconds until the thunder. How far away was it, and why does this work?

   <details><summary>Answer</summary>

   Light arrives almost at once. The sound needs the 6 s: $340 \times 6 = 2040$ m, so about 2 km.

   </details>

## Check your understanding: worked problems
<!-- bite: 4df0b5a6-e59e-40c4-a036-1010be8e5523 -->

1. <!-- q: exact id="abc8d7a9" answer="1007" sigfigs="3" -->
   Find the speed of sound in helium at 20 °C, in m/s. ($\gamma = 1.667$, $M = 0.0040$ kg/mol, $R = 8.31$ J/mol K, 0 °C = 273 K)

   <details><summary>Answer</summary>

   $\gamma = 1.667$, $R = 8.31$ J/(mol K), $T = 293$ K, $M = 0.0040$ kg/mol, $v = ?$.

   $$\begin{aligned}
v &= \sqrt{\frac{\gamma RT}{M}} &&\text{put the values in} \\
&= \sqrt{\frac{1.667 \times 8.31 \times 293}{0.0040}} &&\text{multiply 1.667 by 8.31} \\
&= \sqrt{\frac{13.85 \times 293}{0.0040}} &&\text{multiply 13.85 by 293} \\
&= \sqrt{\frac{4058.05}{0.0040}} &&\text{divide} \\
&= \sqrt{1\,015\,000} &&\text{take the square root} \\
&= \mathbf{1007 \text{ m/s}}
\end{aligned}$$

   That's why a voice full of helium sounds like a cartoon.

   </details>

2. <!-- q: exact id="cf61ea8c" answer="5000" -->
   A rod has $E = 7.0 \times 10^{10}$ Pa and a density of 2800 kg/m³. Find the speed of sound in it, in m/s.

   <details><summary>Answer</summary>

   $E = 7.0 \times 10^{10}$ Pa, $\rho = 2800$ kg/m³, $v = ?$.

   $$\begin{aligned}
v &= \sqrt{\frac E\rho} &&\text{put the values in} \\
&= \sqrt{\frac{7.0 \times 10^{10}}{2800}} &&\text{divide} \\
&= \sqrt{2.5 \times 10^7} &&\text{take the square root} \\
&= \mathbf{5000 \text{ m/s}}
\end{aligned}$$

   </details>

3. <!-- q: exact id="0f5da90a" answer="60" -->
   A sound has an intensity of $1.0 \times 10^{-6}$ W/m². Find its level in dB. ($I_0 = 1.0 \times 10^{-12}$ W/m²)

   <details><summary>Answer</summary>

   $I = 1.0 \times 10^{-6}$ W/m², $I_0 = 1.0 \times 10^{-12}$ W/m², $\beta = ?$.

   $$\begin{aligned}
   \beta &= 10\log_{10}\frac{I}{I_0} &&\text{put the values in} \\
   &= 10 \log_{10}\left(\frac{1.0 \times 10^{-6}}{1.0 \times 10^{-12}}\right) &&\text{divide} \\
   &= 10 \log_{10}(1\,000\,000) &&\text{take the log} \\
   &= 10 \times 6 &&\text{multiply} \\
   &= \mathbf{60 \text{ dB}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="64269965" -->
   A pipe closed at one end is 0.17 m long. Find its first two notes ($v = 340$ m/s).

   <details><summary>Answer</summary>

   $v = 340$ m/s, $L = 0.17$ m, $f_1 = ?$.

   $$\begin{aligned}
   f_1 &= \frac{v}{4L} &&\text{put the values in} \\
   &= \frac{340}{4 \times 0.17} &&\text{multiply below} \\
   &= \frac{340}{0.68} &&\text{divide} \\
   &= \mathbf{500 \text{ Hz}}
   \end{aligned}$$

   The next one is $3f_1 = \mathbf{1500}$ **Hz**.

   </details>

5. <!-- q: exact id="40cf0b1e" answer="0.85" -->
   The fundamental of a pipe that is open at both ends is 200 Hz. Sound travels at 340 m/s. How long is the pipe, in metres?

   <details><summary>Answer</summary>

   $v = 340$ m/s, $f_1 = 200$ Hz, $L = ?$.

   $$\begin{aligned}
   f_1 &= \frac{v}{2L} &&\text{multiply both sides by L} \\
   Lf_1 &= \frac v2 &&\text{divide both sides by f₁} \\
   L &= \frac{v}{2f_1} &&\text{put the values in} \\
   &= \frac{340}{2 \times 200} &&\text{multiply below} \\
   &= \frac{340}{400} &&\text{divide} \\
   &= \mathbf{0.85 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 613ab795-8b09-4d72-b60f-b4e2787f4bea -->

1. <!-- card: id="d09f2919" --> What is sound?

   <details><summary>Answer</summary>

   A longitudinal mechanical wave of compressions and rarefactions.

   </details>

2. <!-- card: id="5380c8e5" --> What is the speed of sound in a gas?

   <details><summary>Answer</summary>

   $v = \sqrt{\frac{\gamma p}{\rho}} = \sqrt{\frac{\gamma RT}{M}}$.

   </details>

3. <!-- card: id="3641f422" --> What is it in a liquid, and in a rod?

   <details><summary>Answer</summary>

   $\sqrt{\frac K\rho}$ and $\sqrt{\frac E\rho}$.

   </details>

4. <!-- card: id="e20e4408" --> Pitch, loudness and quality depend on what?

   <details><summary>Answer</summary>

   Frequency, amplitude and harmonics.

   </details>

5. <!-- card: id="1e95dbc6" --> What is the sound level in decibels?

   <details><summary>Answer</summary>

   $\beta = 10\log_{10}\frac{I}{I_0}$, with $I_0 = 10^{-12}$ W/m².

   </details>

6. <!-- card: id="86f7f06c" --> What is the fundamental of an open pipe?

   <details><summary>Answer</summary>

   $f_1 = \frac{v}{2L}$, with all harmonics.

   </details>

7. <!-- card: id="178c8df5" --> What is the fundamental of a closed pipe?

   <details><summary>Answer</summary>

   $f_1 = \frac{v}{4L}$, with odd harmonics only.

   </details>

## Before moving on
<!-- bite: a8293c70-eaab-4f94-bb42-92429e6bc130 -->

You are done when you can, with the lesson closed:

- [ ] Say why sound is faster in steel than in air.
- [ ] Say what two equal sources do to the decibels.
- [ ] Draw the first two modes of an open and of a closed pipe.

You saw the lightning six seconds before you heard it. So what is light, that it can be so fast, and why does a straw look broken in a glass? **Next:** [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

## Related
<!-- bite: 8eab280a-fe13-4533-8dee-e884dcd6f72f -->

- [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2: Mechanics and Resonance]]: the resonance tube
- [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]]: echoes and sirens

## About this lesson
<!-- bite: acdf8faf-83ed-4b65-8806-573ed6187796 -->

**Level:** Foundation. **Covers:** sound as a pressure wave, its speed in gases, liquids and solids, the effect of temperature, pitch, loudness and quality, decibels, and vibrating air in open and closed pipes. Every answer is checked, and every picture drawn, by `scripts/diagrams/waves_104.py`.
