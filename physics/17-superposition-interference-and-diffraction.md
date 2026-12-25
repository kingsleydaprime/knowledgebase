---
id: 8d694988-b7ab-4f6c-bd72-ed102a4ba345
---

# Superposition, Interference and Diffraction

**When two waves meet, they add up, and then each one goes on as if nothing had happened.**

## Before you start
<!-- bite: 175a009f-f6d9-4996-b555-94c3e7bab6f5 -->

- You know wavelength, phase, and the speed on a string: [[physics/16-waves|Waves]].
- You can turn a sum of two sines into a product: [[mathematics/03-geometry-trigonometry/04-trigonometry/06-the-factor-formulae|The Factor Formulae]].

**What you will be able to do after this lesson:**

1. Add two waves.
2. Say where two sources are loud and where they are quiet.
3. Find the notes of a string.
4. Explain diffraction and polarisation.

## What superposition is
<!-- bite: 9b837b50-603b-4883-abc4-3c36e396c992 -->

Two friends talk to you at the same time, one from the left and one from the right. Their voices cross in the air, but neither gets broken. Where two waves are at the same place, their displacements simply add.

> **The principle of superposition: when two or more waves meet, the displacement at each point is the sum of the displacements that each wave would give alone.**

The **displacement** is how far the stuff is from its rest, with a plus for up and a minus for down.

![Two pulses run towards each other, add up where they meet, and go on.](images/sup-pulses.svg)

## Worked example 1: adding at one point
<!-- bite: 910f8335-5563-40d3-ab1e-caf27ace4eca -->

**At one moment, wave 1 gives a cork a displacement of +3.0 cm, and wave 2 gives −5.0 cm. Where is the cork? The waves have those amplitudes: what are the greatest and the smallest amplitudes that they can make together?**

$y_1 = 3.0$ cm, $y_2 = -5.0$ cm, $y = ?$.

$$\begin{aligned}
y &= y_1 + y_2 &&\text{put the values in} \\
&= 3.0 + (-5.0) &&\text{add} \\
&= \mathbf{-2.0 \text{ cm}}
\end{aligned}$$

If the crests come together: $3.0 + 5.0 = \mathbf{8.0}$ **cm**. If a crest meets a trough: $5.0 - 3.0 = \mathbf{2.0}$ **cm**.

![+3.0 and −5.0 give −2.0.](images/sup-ex1.svg)

## Interference
<!-- bite: cfb306db-a32a-43be-a5b5-c8f2cde3c0b3 -->

> **Interference is the pattern of strong and weak places that forms when two waves of the same frequency overlap.**

- **Constructive interference:** crest meets crest. The waves are in phase, and the result is big.
- **Destructive interference:** crest meets trough. The waves are out of phase, and they cancel.

The pattern stands still only if the sources are **coherent**.

> **Coherent sources have the same frequency and a phase difference that doesn't change.**

![Crest on crest gives a big wave, and crest on trough gives nothing.](images/sup-inter.svg)

## The path difference decides
<!-- bite: 16c2d401-2ef9-4dfc-b238-a956a5d0b917 -->

Two loudspeakers play the same note. You stand at a place where one is farther away than the other. That extra distance is the **path difference**.

| Path difference | You hear |
| :--- | :--- |
| $0,\ \lambda,\ 2\lambda,\ 3\lambda \dots$ | loud: $n\lambda$ |
| $\frac12\lambda,\ 1\frac12\lambda,\ 2\frac12\lambda \dots$ | quiet: $(n + \frac12)\lambda$ |

Here $n$ is a whole number: 0, 1, 2, and so on.

A whole wavelength extra puts the crests back on top of each other. Half a wavelength extra puts a crest on a trough.

![Rings from two sources: loud lines where crests meet, and quiet lines between them.](images/sup-path.svg)

## Worked example 2: a quiet seat
<!-- bite: cdac1262-92e0-48d8-b029-54127f2fff1f -->

**Two speakers play 680 Hz in step. You sit 4.00 m from one and 5.25 m from the other. Is it loud or quiet there? (Sound travels at 340 m/s.)**

$v = 340$ m/s, $f = 680$ Hz, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac vf &&\text{put the values in} \\
&= \frac{340}{680} &&\text{divide} \\
&= 0.50 \text{ m}
\end{aligned}$$

$\text{path difference} = 5.25 - 4.00$ m, $\lambda = 0.50$ m, $\text{number of waves} = ?$.

$$\begin{aligned}
\text{number of waves} &= \frac{\text{path difference}}{\lambda} &&\text{put the values in} \\
&= \frac{5.25 - 4.00}{0.50} &&\text{subtract on top} \\
&= \frac{1.25}{0.50} &&\text{divide} \\
&= \mathbf{2.5}
\end{aligned}$$

There is a half in it, so a crest meets a trough: it is **quiet**.

![A seat 4.00 m and 5.25 m from two speakers.](images/sup-ex2.svg)

## What if they are partly in step?
<!-- bite: 04cce500-d80f-40a5-961b-bbf48b562523 -->

Let two waves of the same amplitude $A$ have a phase difference $\phi$. The factor formula adds them:

$$\begin{aligned}
A\sin(\omega t) + A\sin(\omega t - \phi) &= 2A\cos\frac\phi2\,\sin\left(\omega t - \frac\phi2\right)
\end{aligned}$$

Don't run! It is still one ordinary sine wave. Its amplitude is the part in front:

$$A_R = 2A\cos\frac\phi2$$

Check it: $\phi = 0$ gives $2A$, and $\phi = 180°$ gives 0. Good.

![The amplitude of the sum against the phase difference: from 2A down to 0.](images/sup-phase.svg)

## Worked example 3: the amplitude of the sum
<!-- bite: ff26e901-847e-48e0-88fb-cd94757c29be -->

**Two waves of amplitude 5.0 mm have a phase difference of (a) 90° and (b) 120°. Find the amplitude of their sum.**

(a) $A = 5.0$ mm, $\phi = 90°$, $A_R = ?$.

$$\begin{aligned}
A_R &= 2A\cos\frac\phi2 &&\text{put the values in} \\
&= 2 \times 5.0 \cos\left(\frac{90°}{2}\right) &&\text{divide 90° by 2} \\
&= 2 \times 5.0 \cos 45° &&\text{find cos 45°} \\
&= 2 \times 5.0 \times 0.7071 &&\text{multiply 2 by 5.0} \\
&= 10 \times 0.7071 &&\text{multiply} \\
&= \mathbf{7.07 \text{ mm}}
\end{aligned}$$

(b) $A = 5.0$ mm, $\phi = 120°$, $A_R = ?$.

$$\begin{aligned}
A_R &= 2A\cos\frac\phi2 &&\text{put the values in} \\
&= 2 \times 5.0 \cos\left(\frac{120°}{2}\right) &&\text{divide 120° by 2} \\
&= 2 \times 5.0 \cos 60° &&\text{find cos 60°} \\
&= 2 \times 5.0 \times 0.5 &&\text{multiply 2 by 5.0} \\
&= 10 \times 0.5 &&\text{multiply} \\
&= \mathbf{5.0 \text{ mm}}
\end{aligned}$$

![Two waves 120° apart and their sum, all with an amplitude of 5.0 mm.](images/sup-ex3.svg)

## Stationary waves
<!-- bite: a7663b2f-c2ee-49c0-937d-5eaa1b51bcc2 -->

Shake a rope that is tied to a wall. The wave comes back from the wall, upside down, and meets the next one. Two equal waves that run in opposite directions make a pattern that doesn't travel.

> **A stationary wave (also: standing wave) forms when two waves of the same frequency and amplitude travel in opposite directions and add up.**

- A **node** is a place that never moves.
- An **antinode** is a place that moves the most.
- From one node to the next is **half a wavelength**.

![A standing wave with its nodes and antinodes.](images/sup-standing.svg)

## The notes of a string
<!-- bite: 0defb5f9-fd37-44bc-891f-9a11b67233a7 -->

Both ends of a guitar string are tied, so they are nodes. The string must hold 1, 2, 3 … half waves:

$$\begin{aligned}
L &= n \times \frac{\lambda}{2} &&\text{multiply both sides by 2} \\
2L &= n\lambda &&\text{divide both sides by n} \\
\lambda &= \frac{2L}{n} &&\text{put it in f = v/λ} \\
f_n &= \mathbf{\frac{nv}{2L}}
\end{aligned}$$

> **The lowest frequency of a string, $f_1 = \frac{v}{2L}$, is its fundamental. The frequencies $2f_1$, $3f_1$ and so on are its harmonics.**

These are the **normal modes** of the string.

![A string with one, two and three loops.](images/sup-harmonics.svg)

## Worked example 4: a string of 80 cm
<!-- bite: 6aa936c1-4597-4761-8b54-77cdee8d099d -->

**A string is 0.80 m long, has $\mu = 0.010$ kg/m, and a tension of 64 N. Find its fundamental and its third harmonic.**

$T = 64$ N, $\mu = 0.010$ kg/m, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac T\mu} &&\text{put the values in} \\
&= \sqrt{\frac{64}{0.010}} &&\text{divide} \\
&= \sqrt{6400} &&\text{take the square root} \\
&= 80 \text{ m/s}
\end{aligned}$$

$v = 80$ m/s, $L = 0.80$ m, $f_1 = ?$.

$$\begin{aligned}
f_1 &= \frac{v}{2L} &&\text{put the values in} \\
&= \frac{80}{2 \times 0.80} &&\text{multiply below} \\
&= \frac{80}{1.6} &&\text{divide} \\
&= \mathbf{50 \text{ Hz}}
\end{aligned}$$

$f_1 = 50$ Hz, $f_3 = ?$.

$$\begin{aligned}
f_3 &= 3f_1 &&\text{put the values in} \\
&= 3 \times 50 &&\text{multiply} \\
&= \mathbf{150 \text{ Hz}}
\end{aligned}$$

![The string with one loop at 50 Hz and three loops at 150 Hz.](images/sup-ex4.svg)

## Worked example 5: a wave between nodes
<!-- bite: 2ab057bd-2eea-4ea6-8698-f702b6aa44cd -->

**A standing wave of 50 Hz has nodes 0.30 m apart. How fast do its waves travel?**

$\text{node to node} = 0.30$ m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= 2 \times \text{node to node} &&\text{put the value in} \\
&= 2 \times 0.30 &&\text{multiply} \\
&= 0.60 \text{ m}
\end{aligned}$$

$f = 50$ Hz, $\lambda = 0.60$ m, $v = ?$.

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 50 \times 0.60 &&\text{multiply} \\
&= \mathbf{30 \text{ m/s}}
\end{aligned}$$

![Nodes 0.30 m apart, and one wavelength of 0.60 m.](images/sup-ex5.svg)

## Diffraction
<!-- bite: af2d9f59-4455-49f0-8376-cad979e1c74c -->

You are in the kitchen, and somebody calls you from the parlour. You can't see them, but you hear them. The sound came round the corner of the door!

> **Diffraction is the spreading of a wave when it goes through a gap or round an obstacle.**

It is strong when the gap is about as wide as **one wavelength**, or smaller. Sound waves are about a metre long, like a door. Light waves are two thousand times smaller than a millimetre. So sound bends round a door, and light doesn't.

![Waves through a wide gap go nearly straight; through a narrow gap they spread out.](images/sup-diff.svg)

## Polarisation
<!-- bite: 7f8121af-43e5-4677-9ae4-8a4daa3e1287 -->

Light shakes in all directions across its path. A **polaroid**, the plastic in some sunglasses, lets only one direction through.

> **Polarisation is the limiting of a transverse wave to vibrations in one direction only.**

Only **transverse** waves can be polarised. Sound can't, because it has no sideways shake to choose from. So polarisation proves that light is transverse.

Ordinary light loses half its intensity in the first polaroid. A second one, turned by an angle $\theta$, leaves

$$I = I_0\cos^2\theta \qquad \text{(Malus' law)}$$

![A rope that shakes up and down goes through an upright slot, and stops at a level one.](images/sup-polar.svg)

## Worked example 6: two polaroids
<!-- bite: 4d508279-803f-437c-9773-0919f6b13f4e -->

**Ordinary light of 8.0 W/m² falls on a polaroid. A second polaroid is turned by 60° from the first. What comes out?**

After the first one: $\dfrac{8.0}{2} = 4.0$ W/m².

$I_0 = 4.0$ W/m², $\theta = 60°$, $I = ?$.

$$\begin{aligned}
I &= I_0\cos^2\theta &&\text{put the values in} \\
&= 4.0 \times (\cos 60°)^{2} &&\text{find cos 60°} \\
&= 4.0 \times 0.5^{2} &&\text{square 0.5} \\
&= 4.0 \times 0.25 &&\text{multiply} \\
&= \mathbf{1.0 \text{ W/m}^2}
\end{aligned}$$

At 90° nothing comes out: the polaroids are **crossed**.

![8.0, then 4.0, then 1.0 W/m² through the two polaroids.](images/sup-ex6.svg)

## Common pitfalls
<!-- bite: ce1b9353-a17c-43a5-8eac-58f2b7e738d6 -->

- **"Waves that cancel are destroyed."** Only at that place. The energy goes to the strong places.
- **"Node to node is one wavelength."** It is **half** of one.
- **Leaving out the minus sign** when you add a trough.
- **"Light doesn't diffract."** It does, when the gap is tiny. [[physics/23-wave-optics|Wave Optics]] shows it.
- **Forgetting the first half in polaroid problems.** Ordinary light loses half before Malus' law starts.

## Check your understanding
<!-- bite: 12545f32-172e-4ecc-af58-7ee47e82ee0a -->

1. <!-- q: mcq id="18ca07f0" -->
   Two waves meet and cancel. Their path difference could be

   - [ ] $\lambda$
   - [ ] $2\lambda$
   - [x] $1\frac12\lambda$
   - [ ] 0

   <details><summary>Answer</summary>

   A half of a wavelength puts a crest on a trough.

   </details>

2. <!-- q: mcq id="466f062d" -->
   Which wave can't be polarised?

   - [ ] light
   - [ ] a radio wave
   - [x] sound
   - [ ] a wave on a rope

   <details><summary>Answer</summary>

   Sound is longitudinal.

   </details>

3. <!-- q: mcq id="309af884" -->
   A gap is 1 m wide. Which wave spreads the most behind it?

   - [x] sound with a wavelength of 1.5 m
   - [ ] sound with a wavelength of 0.05 m
   - [ ] red light
   - [ ] blue light

   <details><summary>Answer</summary>

   The wave whose wavelength is about the size of the gap, or longer, spreads the most.

   </details>

4. <!-- q: open id="6d2c1e83" -->
   Why do two torches never make an interference pattern on a wall?

   <details><summary>Answer</summary>

   They aren't coherent. The light of each torch comes in short bursts, so the phase difference changes millions of times in each second. The pattern jumps about so fast that the eye sees only an even brightness.

   </details>

## Check your understanding: worked problems
<!-- bite: 475da1d1-5c56-46d9-8748-5b2f0427f5f9 -->

1. <!-- q: open id="854ac74b" -->
   Two speakers play 850 Hz in step ($v = 340$ m/s). A listener is 3.0 m from one and 4.2 m from the other. Is it loud or quiet?

   <details><summary>Answer</summary>

   $v = 340$ m/s, $f = 850$ Hz, $\lambda = ?$.

   $$\begin{aligned}
   \lambda &= \frac vf &&\text{put the values in} \\
   &= \frac{340}{850} &&\text{divide} \\
   &= 0.40 \text{ m}
   \end{aligned}$$

   $\text{path difference} = 4.2 - 3.0$ m, $\lambda = 0.40$ m, $\text{number of waves} = ?$.

   $$\begin{aligned}
\text{number of waves} &= \frac{\text{path difference}}{\lambda} &&\text{put the values in} \\
&= \frac{4.2 - 3.0}{0.40} &&\text{subtract on top} \\
&= \frac{1.2}{0.40} &&\text{divide} \\
&= \mathbf{3.0}
\end{aligned}$$

   It is a whole number, so it is **loud**.

   </details>

2. <!-- q: exact id="dd1e26bc" answer="6.93" sigfigs="3" -->
   Two waves of amplitude 4.0 cm have a phase difference of 60°. Find the amplitude of their sum in cm.

   <details><summary>Answer</summary>

   $A = 4.0$ cm, $\phi = 60°$, $A_R = ?$.

   $$\begin{aligned}
   A_R &= 2A\cos\frac\phi2 &&\text{put the values in} \\
   &= 2 \times 4.0 \cos\left(\frac{60°}{2}\right) &&\text{divide 60° by 2} \\
   &= 2 \times 4.0 \cos 30° &&\text{find cos 30°} \\
   &= 2 \times 4.0 \times 0.8660 &&\text{multiply 2 by 4.0} \\
   &= 8 \times 0.8660 &&\text{multiply} \\
   &= \mathbf{6.93 \text{ cm}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="03c29af1" answer="440" -->
   Waves run at 528 m/s on a string 0.60 m long. Find its fundamental frequency in Hz.

   <details><summary>Answer</summary>

   $v = 528$ m/s, $L = 0.60$ m, $f_1 = ?$.

   $$\begin{aligned}
   f_1 &= \frac{v}{2L} &&\text{put the values in} \\
   &= \frac{528}{2 \times 0.60} &&\text{multiply below} \\
   &= \frac{528}{1.2} &&\text{divide} \\
   &= \mathbf{440 \text{ Hz}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="ca2847c9" answer="600" -->
   The fundamental of a string is 150 Hz. What is its fourth harmonic, in Hz?

   <details><summary>Answer</summary>

   $f_1 = 150$ Hz, $f_4 = ?$.

   $$\begin{aligned}
   f_4 &= 4f_1 &&\text{put the values in} \\
   &= 4 \times 150 &&\text{multiply} \\
   &= \mathbf{600 \text{ Hz}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="b272c8df" answer="4.5" -->
   Ordinary light of 12 W/m² goes through two polaroids that are 30° apart. What comes out, in W/m²?

   <details><summary>Answer</summary>

   The first polaroid leaves $\dfrac{12}{2} = 6.0$ W/m².

   $I_0 = 6.0$ W/m², $\theta = 30°$, $I = ?$.

   $$\begin{aligned}
   I &= I_0\cos^2\theta &&\text{put the values in} \\
   &= 6.0 \times (\cos 30°)^{2} &&\text{find cos 30°} \\
   &= 6.0 \times 0.8660^{2} &&\text{square 0.8660} \\
   &= 6.0 \times 0.749956 &&\text{multiply} \\
   &= \mathbf{4.5 \text{ W/m}^2}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 6ea88765-fb62-48eb-85de-b11da5dc9d1e -->

1. <!-- card: id="997289d6" --> State the principle of superposition.

   <details><summary>Answer</summary>

   Where waves meet, the displacement is the sum of the displacements of each wave alone.

   </details>

2. <!-- card: id="69ade57f" --> When is interference constructive?

   <details><summary>Answer</summary>

   When the path difference is $n\lambda$: crest meets crest.

   </details>

3. <!-- card: id="17e210df" --> When is interference destructive?

   <details><summary>Answer</summary>

   When the path difference is $(n + \frac12)\lambda$: crest meets trough.

   </details>

4. <!-- card: id="d4887e7d" --> What are coherent sources?

   <details><summary>Answer</summary>

   Sources with the same frequency and a phase difference that doesn't change.

   </details>

5. <!-- card: id="d2b0ec25" --> What is a stationary wave?

   <details><summary>Answer</summary>

   The sum of two equal waves that travel in opposite directions. Its nodes never move.

   </details>

6. <!-- card: id="a4c8a60e" --> What are the frequencies of a string?

   <details><summary>Answer</summary>

   $f_n = \frac{nv}{2L}$.

   </details>

7. <!-- card: id="dbbb66eb" --> What is diffraction?

   <details><summary>Answer</summary>

   The spreading of a wave through a gap or round an obstacle.

   </details>

8. <!-- card: id="0d6a44ac" --> What does polarisation prove about light?

   <details><summary>Answer</summary>

   That light is a transverse wave.

   </details>

## Before moving on
<!-- bite: 30f22045-0cf6-4802-9463-b33b1709787e -->

You are done when you can, with the lesson closed:

- [ ] Say if a seat is loud or quiet from two distances.
- [ ] Draw the first three modes of a string.
- [ ] Explain why you hear round a corner but can't see round it.

We have added waves with pictures and sines. But how do we know that a sine **may** run along a string at all? One small equation decides which shapes are waves. **Next:** [[physics/18-the-wave-equation|The Wave Equation]].

## Related
<!-- bite: a3ca8a68-63ba-496e-ad65-0d6cb6ff177a -->

- [[physics/23-wave-optics|Wave Optics]]: interference and diffraction with light
- [[physics/20-sound|Sound]]: stationary waves in pipes

## About this lesson
<!-- bite: f488da99-673d-443b-8c18-744e685bb7a5 -->

**Level:** Foundation. **Covers:** superposition, constructive and destructive interference, coherence, path difference, stationary waves, the harmonics of a string, diffraction, polarisation and Malus' law. Every answer is checked, and every picture drawn, by `scripts/diagrams/waves_104.py`.
