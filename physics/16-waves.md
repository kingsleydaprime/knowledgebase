---
id: 42a4a76a-f662-4a4d-815f-3ac51f03f910
---

# Waves

**A wave carries energy from one place to another, but the stuff it goes through stays behind.**

## Before you start
<!-- bite: 968a7d7f-bb32-4bbf-9dfa-684904bbf29d -->

- You know amplitude, period, frequency and $\omega$: [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].
- You know that joined bodies pass a push on: [[physics/15-coupled-oscillators-and-normal-modes|Coupled Oscillators and Normal Modes]].

**What you will be able to do after this lesson:**

1. Tell transverse waves from longitudinal ones.
2. Use $v = f\lambda$.
3. Read the equation of a wave.
4. Find the speed of a wave on a string, and how strong a wave is far from its source.

## What a wave is
<!-- bite: c889278e-1bf8-4a74-84ca-09afc2209a85 -->

At the stadium, people do "the wave". You stand up and sit down. Then your neighbour does. The wave runs round the whole stadium, but nobody leaves their seat!

> **A wave is a disturbance that travels and carries energy from place to place, without carrying matter along.**

A **disturbance** is any small change: a shake, a push, a rise in pressure. **Matter** is the stuff itself. A leaf on a pond bobs up and down when a wave goes by, and it stays where it was.

![People in a row stand up one after the other: the wave moves right, and the people don't.](images/wav-stadium.svg)

## Transverse and longitudinal waves
<!-- bite: 62c01bd1-d937-49b1-b62b-fd601f4fe2e7 -->

> **In a transverse wave, the particles vibrate at right angles to the way the wave travels.**

> **In a longitudinal wave, the particles vibrate along the way the wave travels.**

- **Transverse:** a rope that you shake up and down, ripples on water (nearly), and light.
- **Longitudinal:** a long spring that you push and pull, and sound. The squeezed parts are **compressions**. The stretched parts are **rarefactions**.

![A rope with humps, and a spring with squeezed and stretched parts.](images/wav-kinds.svg)

## Does it need something to travel in?
<!-- bite: 6b945454-9c1b-4158-ade2-933f7c3b0a29 -->

- **Mechanical waves** need a **medium**, the stuff that shakes. Sound, water waves and waves on strings are mechanical. There is no sound on the moon, because there is no air.
- **Electromagnetic waves** need nothing. Light crosses empty space from the sun to us in about 8 minutes. Radio, WiFi, X-rays and light are one family. In empty space they all travel at $c = 3.0 \times 10^8$ m/s.

![A bell in a jar without air is silent, but you can still see it.](images/wav-medium.svg)

## The words you need
<!-- bite: 79e0c760-8b94-4e51-94da-eb51894e01af -->

1. **Crest**: This is the highest point. The lowest point is the **trough**.
2. **Amplitude** ($A$): This is the greatest distance of a particle from its resting place. It isn't the distance from trough to crest.
3. **Wavelength** ($\lambda$, "lambda"): This is the distance from one crest to the next, in metres.
4. **Period** ($T$): This is the time in which one whole wave goes past.
5. **Frequency** ($f$): This is the number of waves that go past in each second, in hertz. $f = \dfrac1T$.

![A wave with its amplitude, wavelength, crest and trough marked.](images/wav-words.svg)

## The wave formula
<!-- bite: 64380356-dc03-4eac-b4aa-48c470307880 -->

In one period, the wave moves on by exactly one wavelength.

$$\begin{aligned}
\text{speed} &= \frac{\text{distance}}{\text{time}} &&\text{use one wavelength and one period} \\
v &= \frac{\lambda}{T} &&\text{write f for 1/T} \\
v &= \mathbf{f\lambda}
\end{aligned}$$

> **The speed of a wave is its frequency times its wavelength.**

The **source** fixes $f$, and the **medium** fixes $v$. The wavelength then has no choice.

![Two pictures of the same wave, one period apart: it has moved by one wavelength.](images/wav-speed.svg)

## Worked example 1: a radio station
<!-- bite: eb055979-1e7b-44cd-837a-19ce3baca04b -->

**A station sends at 100 MHz. How long is one wave?**

$v = 3.0 \times 10^{8}$ m/s, $f = 1.0 \times 10^{8}$ Hz, $\lambda = ?$.

$$\begin{aligned}
v &= f\lambda &&\text{divide both sides by f} \\
\lambda &= \frac vf &&\text{put the values in, with 100 MHz = 1.0 × 10⁸ Hz} \\
&= \frac{3.0 \times 10^8}{1.0 \times 10^8} &&\text{divide} \\
&= \mathbf{3.0 \text{ m}}
\end{aligned}$$

That is why a car radio aerial is about a metre long and not a kilometre: it is a part of a wave.

![A radio mast with waves of 3.0 m.](images/wav-ex1.svg)

## Worked example 2: a canoe on the lagoon
<!-- bite: 502d8e9a-83e6-478f-b14e-791439c02824 -->

**A canoe goes up and down 12 times in 30 s. The crests are 1.5 m apart. How fast are the waves?**

$\text{number of waves} = 12$, $\text{time} = 30$ s, $f = ?$.

$$\begin{aligned}
f &= \frac{\text{number of waves}}{\text{time}} &&\text{put the values in} \\
&= \frac{12}{30} &&\text{divide} \\
&= 0.40 \text{ Hz}
\end{aligned}$$

$f = 0.40$ Hz, $\lambda = 1.5$ m, $v = ?$.

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 0.40 \times 1.5 &&\text{multiply} \\
&= \mathbf{0.60 \text{ m/s}}
\end{aligned}$$

![A canoe on waves with crests 1.5 m apart.](images/wav-ex2.svg)

## A wave in one equation
<!-- bite: 56f1fa45-8599-4af3-a1d8-d9528d53b1a7 -->

Shake the end of a rope with $y = A\sin\omega t$. A point farther along does the same, but **later**. So:

$$y = A\sin(\omega t - kx)$$

- $y$ is how far the rope is from its rest, at the place $x$ and the time $t$.
- $\omega = 2\pi f$ says how fast it shakes in **time**.
- $k = \dfrac{2\pi}{\lambda}$ is the **wave number**. It says how tightly the wave is packed in **space**. It is not a spring's $k$!

Divide the two, and you get the speed: $v = \dfrac{\omega}{k}$.

A minus between $\omega t$ and $kx$ means the wave goes to the **right**. A plus means it goes to the left.

![y against x at one moment, and y against t at one place.](images/wav-eq.svg)

## Worked example 3: read the equation
<!-- bite: 396c938e-af0b-4c51-86ac-a98035b1ffcd -->

**A wave is $y = 0.050\sin(8\pi t - 4\pi x)$, in metres and seconds. Find its amplitude, frequency, wavelength, speed and direction.**

Compare it with $y = A\sin(\omega t - kx)$: $A = \mathbf{0.050}$ **m**, $\omega = 8\pi$ and $k = 4\pi$.

$\omega = 8\pi$ rad/s, $f = ?$.

$$\begin{aligned}
f &= \frac{\omega}{2\pi} &&\text{put ω in} \\
&= \frac{8\pi}{2\pi} &&\text{cancel π} \\
&= \frac{8}{2} &&\text{divide} \\
&= \mathbf{4.0 \text{ Hz}}
\end{aligned}$$

$k = 4\pi$ rad/m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac{2\pi}{k} &&\text{put k in} \\
&= \frac{2\pi}{4\pi} &&\text{cancel π} \\
&= \frac{2}{4} &&\text{divide} \\
&= \mathbf{0.50 \text{ m}}
\end{aligned}$$

$f = 4.0$ Hz, $\lambda = 0.50$ m, $v = ?$.

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 4.0 \times 0.50 &&\text{multiply} \\
&= \mathbf{2.0 \text{ m/s}}
\end{aligned}$$

There is a minus, so it goes to the **right**.

![The wave at t = 0 and a little later: it moves to the right.](images/wav-ex3.svg)

## Phase: how far through the swing?
<!-- bite: c9bae993-4976-4c8d-b20b-2f9ac4526561 -->

> **The phase of a point says which part of its swing it is in. One whole wave is $2\pi$ radians, or 360°.**

Two points that are a distance $\Delta x$ apart on a wave have a phase difference of

$$\phi = \frac{2\pi}{\lambda}\,\Delta x$$

- A whole wavelength apart: they move together, **in phase**.
- Half a wavelength apart: one is up when the other is down, **out of phase**.

![Points one wavelength apart move together; points half a wavelength apart move opposite ways.](images/wav-phase.svg)

## Worked example 4: two corks
<!-- bite: b5345350-dca6-48e3-99bf-9d2df0883ac2 -->

**Two corks float 0.15 m apart on waves of wavelength 0.60 m. Find their phase difference.**

$\lambda = 0.60$ m, $\Delta x = 0.15$ m, $\phi = ?$.

$$\begin{aligned}
\phi &= \frac{2\pi}{\lambda}\,\Delta x &&\text{put the values in} \\
&= \frac{2\pi}{0.60} \times 0.15 &&\text{multiply} \\
&= \frac{0.30\pi}{0.60} &&\text{divide 0.30 by 0.60} \\
&= \mathbf{\frac{\pi}{2} \text{ rad}}
\end{aligned}$$

That is 90°, a quarter of a swing. When one cork is at the top, the other is in the middle.

![Two corks a quarter of a wave apart.](images/wav-ex4.svg)

## The speed on a string
<!-- bite: 503a9059-d056-4590-9047-54057c331ec8 -->

A tight string pulls each piece back quickly, and a heavy string is slow to move. So:

$$v = \sqrt{\frac{T}{\mu}}$$

- $T$ here is the **tension**, the pull in the string, in newtons.
- $\mu$ ("mu") is the mass of each metre of string, in kg/m.

That's why a player tightens a string to make it sound higher, and why the thick strings of a guitar are the low ones.

![A string under tension T, with a mass of μ in each metre.](images/wav-string.svg)

## Worked example 5: a pulse on a rope
<!-- bite: 55ae9635-febb-419b-83e2-cfdb7c1901c3 -->

**A rope 2.0 m long has a mass of 20 g. It is pulled with 64 N. How fast does a wave run along it?**

$\text{mass} = 0.020$ kg, $\text{length} = 2.0$ m, $\mu = ?$.

$$\begin{aligned}
\mu &= \frac{\text{mass}}{\text{length}} &&\text{put the values in, in kg} \\
&= \frac{0.020}{2.0} &&\text{divide} \\
&= 0.010 \text{ kg/m}
\end{aligned}$$

$T = 64$ N, $\mu = 0.010$ kg/m, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac T\mu} &&\text{put the values in} \\
&= \sqrt{\frac{64}{0.010}} &&\text{divide} \\
&= \sqrt{6400} &&\text{take the square root} \\
&= \mathbf{80 \text{ m/s}}
\end{aligned}$$

![A 2.0 m rope with a pulse at 80 m/s.](images/wav-ex5.svg)

## How strong is a wave?
<!-- bite: c594047b-4eb1-4414-8315-f7ea9e7a83f2 -->

> **The intensity of a wave is the energy that it carries each second through each square metre. Its unit is W/m².**

It goes with the **square** of the amplitude: twice the amplitude, four times the intensity.

A lamp or a loudspeaker sends its power $P$ out in all directions. At a distance $r$ it is spread over a ball of area $4\pi r^2$:

$$I = \frac{P}{4\pi r^2}$$

Twice as far away, only a quarter is left. This is the **inverse square law**.

![A source with one square at r and four squares at 2r.](images/wav-sphere.svg)

## Worked example 6: a lamp in the yard
<!-- bite: 44bf36dd-4747-4c17-8bb1-44c3b4627d5c -->

**A lamp gives out 100 W in all directions. Find the intensity 5.0 m and 10 m away.**

$P = 100$ W, $r = 5.0$ m, $I = ?$.

$$\begin{aligned}
I &= \frac{P}{4\pi r^2} &&\text{put the values in} \\
&= \frac{100}{4 \pi \times 5.0^{2}} &&\text{square 5.0} \\
&= \frac{100}{4 \pi \times 25} &&\text{multiply 4 by π} \\
&= \frac{100}{12.57 \times 25} &&\text{multiply below} \\
&= \frac{100}{314.25} &&\text{divide} \\
&= \mathbf{0.318 \text{ W/m}^2}
\end{aligned}$$

$P = 100$ W, $r = 10$ m, $I = ?$.

$$\begin{aligned}
I &= \frac{P}{4\pi r^2} &&\text{put the values in} \\
&= \frac{100}{4 \pi \times 10^{2}} &&\text{square 10} \\
&= \frac{100}{4 \pi \times 100} &&\text{multiply 4 by π} \\
&= \frac{100}{12.57 \times 100} &&\text{multiply below} \\
&= \frac{100}{1257} &&\text{divide} \\
&= \mathbf{0.0796 \text{ W/m}^2}
\end{aligned}$$

Twice the distance gave a quarter of the intensity.

![Two bars: 0.318 at 5.0 m, and 0.0796 at 10 m.](images/wav-ex6.svg)

## Common pitfalls
<!-- bite: 46137c17-9538-46ed-8aa5-91bbbcba313e -->

- **"The water moves to the shore with the wave."** The wave moves on. The water goes round in its place.
- **Measuring the amplitude from trough to crest.** Measure from the middle.
- **"A louder sound is a faster sound."** The speed depends on the medium, not on the amplitude.
- **Mixing up the two $T$s and the two $k$s.** $T$ is a period or a tension, and $k$ a wave number or a stiffness. Look at the units.
- **Reading $\lambda$ from a graph against time.** That graph shows the **period**.

## Check your understanding
<!-- bite: 0a701a9d-1528-47c0-aa9a-80748dd6bb2e -->

1. <!-- q: mcq id="052c757b" -->
   Which one is a longitudinal wave?

   - [ ] light
   - [ ] a wave on a guitar string
   - [x] sound in air
   - [ ] a radio wave

   <details><summary>Answer</summary>

   In sound, the air moves to and fro along the way the sound travels.

   </details>

2. <!-- q: mcq id="3c2a6a72" -->
   A wave goes from deep into shallow water and slows down. Its frequency

   - [ ] goes up
   - [ ] goes down
   - [x] stays the same
   - [ ] becomes zero

   <details><summary>Answer</summary>

   The source fixes the frequency. The wavelength gets shorter.

   </details>

3. <!-- q: mcq id="dbcfb63e" -->
   A wave is $y = 3\sin(20t + 5x)$. Which way does it go?

   - [ ] to the right
   - [x] to the left
   - [ ] up
   - [ ] it stands still

   <details><summary>Answer</summary>

   There is a plus between the two terms.

   </details>

4. <!-- q: open id="8b7ba6e0" -->
   How would you show that a water wave carries energy but not water?

   <details><summary>Answer</summary>

   Put a leaf or a cork on the water. It bobs up and down when the wave passes, so it got energy. But it stays in the same place, so the water didn't travel.

   </details>

## Check your understanding: worked problems
<!-- bite: 13f49844-a50c-4ac1-a85f-6fda65de0247 -->

1. <!-- q: exact id="8163c085" answer="1.36" -->
   A sound of 250 Hz travels at 340 m/s. Find its wavelength in metres.

   <details><summary>Answer</summary>

   $v = 340$ m/s, $f = 250$ Hz, $\lambda = ?$.

   $$\begin{aligned}
   v &= f\lambda &&\text{divide both sides by f} \\
   \lambda &= \frac vf &&\text{put the values in} \\
   &= \frac{340}{250} &&\text{divide} \\
   &= \mathbf{1.36 \text{ m}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="9d448348" -->
   A wave is $y = 0.020\sin(30t - 6x)$, in metres and seconds. Find its amplitude and its speed.

   <details><summary>Answer</summary>

   $A = \mathbf{0.020}$ **m**, $\omega = 30$ and $k = 6$.

   $\omega = 30$ rad/s, $k = 6$ rad/m, $v = ?$.

   $$\begin{aligned}
   v &= \frac{\omega}{k} &&\text{put the values in} \\
   &= \frac{30}{6} &&\text{divide} \\
   &= \mathbf{5.0 \text{ m/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="e91f90ec" answer="40" -->
   A string has a mass of 0.025 kg in each metre, and a tension of 40 N. Find the speed of a wave on it, in m/s.

   <details><summary>Answer</summary>

   $T = 40$ N, $\mu = 0.025$ kg/m, $v = ?$.

   $$\begin{aligned}
v &= \sqrt{\frac T\mu} &&\text{put the values in} \\
&= \sqrt{\frac{40}{0.025}} &&\text{divide} \\
&= \sqrt{1600} &&\text{take the square root} \\
&= \mathbf{40 \text{ m/s}}
\end{aligned}$$

   </details>

4. <!-- q: exact id="560273d0" answer="180" -->
   Two points on a wave are 0.40 m apart, and the wavelength is 0.80 m. Find the phase difference in degrees.

   <details><summary>Answer</summary>

   $\Delta x = 0.40$ m, $\lambda = 0.80$ m, $\phi = ?$.

   $$\begin{aligned}
   \phi &= \frac{360°}{\lambda}\,\Delta x &&\text{put the values in} \\
   &= \frac{360°}{0.80} \times 0.40 &&\text{divide} \\
   &= 450° \times 0.40 &&\text{multiply} \\
   &= \mathbf{180°}
   \end{aligned}$$

   They are out of phase.

   </details>

5. <!-- q: exact id="89ebb9ff" answer="0.02" -->
   The intensity 3.0 m from a small source is 0.18 W/m². Find it 9.0 m from the source, in W/m².

   <details><summary>Answer</summary>

   The distance is 3 times as big, so the intensity is $3^2 = 9$ times as small.

   $I_1 = 0.18$ W/m², $I_2 = ?$.

   $$\begin{aligned}
   I_2 &= \frac{I_1}{3^2} &&\text{put the values in} \\
   &= \frac{0.18}{3^{2}} &&\text{square 3} \\
   &= \frac{0.18}{9} &&\text{divide} \\
   &= \mathbf{0.020 \text{ W/m}^2}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 046daa18-6d4c-45e5-ba63-40ad6e3198de -->

1. <!-- card: id="88c00aa2" --> What is a wave?

   <details><summary>Answer</summary>

   A disturbance that travels and carries energy without carrying matter along.

   </details>

2. <!-- card: id="98402285" --> What is a transverse wave?

   <details><summary>Answer</summary>

   One in which the particles vibrate at right angles to the way the wave travels, like light.

   </details>

3. <!-- card: id="35129a3d" --> What is a longitudinal wave?

   <details><summary>Answer</summary>

   One in which the particles vibrate along the way the wave travels, like sound.

   </details>

4. <!-- card: id="a983754f" --> State the wave formula.

   <details><summary>Answer</summary>

   $v = f\lambda$.

   </details>

5. <!-- card: id="a05beaab" --> What is the wave number?

   <details><summary>Answer</summary>

   $k = \frac{2\pi}{\lambda}$.

   </details>

6. <!-- card: id="e3b83850" --> What is the speed of a wave on a string?

   <details><summary>Answer</summary>

   $v = \sqrt{\frac T\mu}$, with the tension $T$ and the mass of each metre $\mu$.

   </details>

7. <!-- card: id="975d9813" --> State the inverse square law.

   <details><summary>Answer</summary>

   $I = \frac{P}{4\pi r^2}$: twice as far, a quarter of the intensity.

   </details>

## Before moving on
<!-- bite: 52f165c6-f655-4a72-8eca-2bdaa7be70cf -->

You are done when you can, with the lesson closed:

- [ ] Give two transverse and two longitudinal waves.
- [ ] Read $A$, $f$, $\lambda$ and $v$ from an equation.
- [ ] Say what the source fixes and what the medium fixes.

One wave is easy. But throw two stones into the same pond, and their ripples run into each other. Do they bounce? Do they break? **Next:** [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].

## Related
<!-- bite: 9047a333-e3e1-441b-b2a1-f27da64f93bb -->

- [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2: Mechanics and Resonance]]: measure the speed of sound with a tube
- [[physics/20-sound|Sound]]: the wave that we hear

## About this lesson
<!-- bite: 91632df0-488e-4add-998f-db41c0c16023 -->

**Level:** Foundation. **Covers:** transverse and longitudinal waves, mechanical and electromagnetic waves, amplitude, wavelength, frequency, $v = f\lambda$, the equation of a progressive wave, phase, the speed on a string, intensity and the inverse square law. Every answer is checked, and every picture drawn, by `scripts/diagrams/waves_104.py`.
