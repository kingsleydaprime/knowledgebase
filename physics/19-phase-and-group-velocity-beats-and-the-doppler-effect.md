---
id: b728127b-44a2-43ea-b780-e44e49cbba5f
---

# Phase and Group Velocity, Beats and the Doppler Effect

**A group of waves can travel at one speed while the crests inside it travel at another.**

## Before you start
<!-- bite: 85d07cb6-1f53-41a1-81fc-ed9680b1302a -->

- You know $k$, $\omega$ and $v = \dfrac\omega k$: [[physics/16-waves|Waves]].
- You can add two waves: [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].
- You can differentiate: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

**What you will be able to do after this lesson:**

1. Find a phase velocity and a group velocity.
2. Measure a distance with an echo.
3. Find a frequency from beats.
4. Say why a siren changes its note as it passes you.

## What the two speeds are
<!-- bite: 6c958c2e-db8f-4610-bf2b-d8f1cbff283b -->

Throw a stone into still water, and watch the ring of waves. Pick one crest and follow it. It runs forward through the ring, and at the front it disappears! New crests are born at the back. The crest is faster than the ring.

> **The phase velocity is the speed of one crest: $v_p = \dfrac\omega k$.**

> **The group velocity is the speed of the whole group of waves: $v_g = \dfrac{d\omega}{dk}$.**

The **energy** travels with the group.

![A packet of waves: one crest is marked, and it moves faster than the packet.](images/dop-packet.svg)

## Where the group comes from
<!-- bite: d09154e3-6ff6-4bea-8e59-83603dd7109b -->

Add two waves with slightly different $\omega$ and $k$. The factor formula gives a quick wave inside a slow one:

$$y = 2A\cos\left(\frac{\Delta k}{2}x - \frac{\Delta\omega}{2}t\right)\sin(kx - \omega t)$$

- The $\sin$ part is the **fast** wave, with the average $k$ and $\omega$. Its speed is $\dfrac\omega k$.
- The $\cos$ part is the slow outline, called the **envelope**. Its speed is $\dfrac{\Delta\omega}{\Delta k}$.

$\Delta$ means "the difference between the two". For a very small difference, $\dfrac{\Delta\omega}{\Delta k}$ becomes the derivative $\dfrac{d\omega}{dk}$.

![Two waves of nearly the same length add up to groups inside an envelope.](images/dop-groups.svg)

## Dispersion: who is in a hurry?
<!-- bite: 9fe54d6d-c13b-4f87-b393-995d0796830b -->

> **Dispersion is what happens when waves of different wavelengths travel at different speeds.**

- **No dispersion:** all waves have the same speed. Then $\omega = vk$, and $v_g = v_p$. Sound in air is like this. Good, or a band would sound terrible from far away.
- **With dispersion:** $v_g$ and $v_p$ are different, and a group spreads out as it goes. Water waves, and light in glass, are like this.

![ω against k: a straight line without dispersion, and a curve with it.](images/dop-disp.svg)

## Worked example 1: two waves make a group
<!-- bite: fba43a4f-7c5b-4f93-8617-9567c9f8266c -->

**One wave has $\omega = 50$ rad/s and $k = 10$ rad/m. Another has $\omega = 54$ and $k = 11$. Find the phase velocity of each, and the group velocity.**

wave 1 has $\omega = 50$ rad/s and $k = 10$ rad/m, wave 2 has $\omega = 54$ rad/s and $k = 11$ rad/m, $v_p = ?$.

$$\begin{aligned}
v_p &= \frac\omega k &&\text{put wave 1 in} \\
&= \frac{50}{10} &&\text{divide} \\
&= \mathbf{5.0 \text{ m/s}} &&\text{now wave 2} \\
v_p &= \frac\omega k &&\text{put wave 2 in} \\
&= \frac{54}{11} &&\text{divide} \\
&= \mathbf{4.9 \text{ m/s}}
\end{aligned}$$

$\omega$ goes from 50 to 54 rad/s, $k$ goes from 10 to 11 rad/m, $v_g = ?$.

$$\begin{aligned}
v_g &= \frac{\Delta\omega}{\Delta k} &&\text{put the differences in} \\
&= \frac{54 - 50}{11 - 10} &&\text{subtract on top} \\
&= \frac{4}{11 - 10} &&\text{subtract below} \\
&= \frac{4}{1} &&\text{divide} \\
&= \mathbf{4.0 \text{ m/s}}
\end{aligned}$$

The crests run at about 5 m/s, but the group only makes 4 m/s.

![The points (10, 50) and (11, 54), with the slope 4.0 between them.](images/dop-ex1.svg)

## Worked example 2: waves on the deep sea
<!-- bite: bcd71e24-b8cd-46f5-9e6e-293ea8346701 -->

**In deep water, $\omega^2 = gk$. Find $v_p$ and $v_g$ for waves with $\lambda = 10$ m. ($g = 9.8$ m/s²)**

$\lambda = 10$ m, $k = ?$.

$$\begin{aligned}
k &= \frac{2\pi}{\lambda} &&\text{put λ in} \\
&= \frac{2\pi}{10} &&\text{multiply on top} \\
&= \frac{6.283}{10} &&\text{divide} \\
&= 0.628 \text{ rad/m}
\end{aligned}$$

$g = 9.8$ m/s², $k = 0.628$ rad/m, $v_p = ?$.

$$\begin{aligned}
v_p &= \frac\omega k &&\text{put ω = √(gk) in} \\
&= \sqrt{\frac gk} &&\text{put the values in} \\
&= \sqrt{\frac{9.8}{0.628}} &&\text{divide} \\
&= \sqrt{15.61} &&\text{take the square root} \\
&= \mathbf{3.95 \text{ m/s}}
\end{aligned}$$

For the group, differentiate $\omega = \sqrt g\,k^{1/2}$:

$v_p = 3.949$ m/s, $v_g = ?$.

$$\begin{aligned}
v_g &= \frac{d\omega}{dk} &&\text{differentiate the square root of gk} \\
&= \frac12\sqrt{\frac gk} &&\text{the root is v_p} \\
&= \frac{v_p}{2} &&\text{put the value in} \\
&= \frac{3.949}{2} &&\text{divide} \\
&= \mathbf{1.97 \text{ m/s}}
\end{aligned}$$

On deep water the group always goes at **half** the speed of its crests.

![A crest makes 3.95 m in a second, and the group 1.97 m.](images/dop-ex2.svg)

## Echoes
<!-- bite: 1cde7e19-c64c-4ea2-8809-e630559eacfb -->

Shout "Hello!" at a big wall far away. The wall answers.

> **An echo is a sound that is reflected back and heard again, separate from the first one.**

The sound goes there **and back**, so it travels twice the distance:

$$2d = vt$$

The ear keeps a sound for about 0.1 s. An echo that comes sooner melts into the first sound: we call that **reverberation**, the long ringing in an empty church. So a wall must be at least $\dfrac{340 \times 0.1}{2} = 17$ m away for an echo.

Bats, doctors with ultrasound, and ships with sonar all measure distance in this way.

![A person claps; the sound goes to a cliff and back.](images/dop-echo.svg)

## Worked example 3: how far is the cliff?
<!-- bite: 8ec81e3a-9282-4493-97a8-ecf9c32b7914 -->

**You clap, and the echo comes after 1.2 s. The speed of sound is 340 m/s. How far away is the cliff?**

$v = 340$ m/s, $t = 1.2$ s, $d = ?$.

$$\begin{aligned}
2d &= vt &&\text{divide both sides by 2} \\
d &= \frac{vt}{2} &&\text{put the values in} \\
&= \frac{340 \times 1.2}{2} &&\text{multiply on top} \\
&= \frac{408}{2} &&\text{divide} \\
&= \mathbf{204 \text{ m}}
\end{aligned}$$

![There and back in 1.2 s: 204 m each way.](images/dop-ex3.svg)

## Beats
<!-- bite: 0d9707c8-4e97-43e3-b912-83582467fdc7 -->

Two flute players try to play the same note, but one is slightly off. You hear one note that goes loud, soft, loud, soft: "wa-wa-wa-wa".

> **Beats are the regular rise and fall in loudness that you hear when two sounds of nearly equal frequency are played together.**

The two waves start in step. Then the quicker one gets ahead, until its crests meet the troughs of the other: silence. A little later they are in step again. This happens as many times in a second as the difference of the frequencies:

$$f_{\text{beat}} = |f_1 - f_2|$$

The two bars mean: leave out a minus sign.

![Two waves of nearly the same frequency, and their sum that swells and fades.](images/dop-beats.svg)

## Worked example 4: tune the guitar
<!-- bite: 7ea55726-1e19-4efd-b140-5baaeb85d1ca -->

**A tuning fork gives 440 Hz. Together with a guitar string you hear 5 beats each second. You tighten the string a little, and the beats become faster. What was the frequency of the string?**

5 beats means the string gives either $440 + 5 = 445$ Hz or $440 - 5 = 435$ Hz. Which one?

Tightening makes the frequency of the string **go up**.

- From 435 it would come **nearer** to 440: fewer beats.
- From 445 it would go **farther** away: more beats.

The beats became faster, so the string gave **445 Hz**.

![435 and 445 on a line, on each side of 440.](images/dop-ex4.svg)

## The Doppler effect
<!-- bite: 4515f536-3aa3-4787-acfd-b337a1d89a07 -->

An ambulance comes: "nee-naw, nee-naw". The moment it passes you, the note drops. The driver changed nothing!

> **The Doppler effect is the change in the frequency that you hear when the source and you move towards or away from each other.**

When the source comes towards you, it runs after its own waves. The crests get packed together, so more of them reach you in a second. Behind it, they are stretched.

![Rings from a moving ambulance: close together in front, and far apart behind.](images/dop-siren.svg)

## The Doppler formula
<!-- bite: 82362c20-1ab7-4e10-b255-125641eb8b97 -->

$$f' = f\,\frac{v \pm v_o}{v \mp v_s}$$

- $f'$ is what you hear, and $f$ is what the source sends.
- $v$ is the speed of the sound, $v_o$ is the speed of the **observer** (you), and $v_s$ is the speed of the **source**.

Don't memorise the signs. **Think:**

- **Coming nearer** must make $f'$ **bigger**: use $+$ on top, $-$ below.
- **Going away** must make $f'$ **smaller**: use $-$ on top, $+$ below.

![Four cases: nearer gives a higher note, and away gives a lower one.](images/dop-signs.svg)

## Worked example 5: the ambulance
<!-- bite: 9a83cf5f-9067-4c7e-9539-135934140be7 -->

**A siren of 800 Hz moves at 34 m/s. You stand still. What do you hear (a) when it comes, and (b) when it goes away? ($v = 340$ m/s)**

(a) It comes nearer, so we need a bigger answer: minus below.

$f = 800$ Hz, $v = 340$ m/s, $v_s = 34$ m/s, $f' = ?$.

$$\begin{aligned}
f' &= f\,\frac{v}{v - v_s} &&\text{put the values in} \\
&= 800 \times \frac{340}{340 - 34} &&\text{subtract below} \\
&= 800 \times \frac{340}{306} &&\text{divide} \\
&= 800 \times 1.111 &&\text{multiply} \\
&= \mathbf{889 \text{ Hz}}
\end{aligned}$$

(b) It goes away: plus below.

$f = 800$ Hz, $v = 340$ m/s, $v_s = 34$ m/s, $f' = ?$.

$$\begin{aligned}
f' &= f\,\frac{v}{v + v_s} &&\text{put the values in} \\
&= 800 \times \frac{340}{340 + 34} &&\text{add below} \\
&= 800 \times \frac{340}{374} &&\text{divide} \\
&= 800 \times 0.9091 &&\text{multiply} \\
&= \mathbf{727 \text{ Hz}}
\end{aligned}$$

![889 Hz in front, 800 Hz inside, 727 Hz behind.](images/dop-ex5.svg)

## Worked example 6: you are the one who moves
<!-- bite: c15f6edb-6b08-4ca8-8798-1a1acaa60e11 -->

**You drive at 20 m/s towards a church bell of 680 Hz. What do you hear?**

You come nearer: plus on top. The bell stands still, so $v_s = 0$.

$f = 680$ Hz, $v = 340$ m/s, $v_o = 20$ m/s, $f' = ?$.

$$\begin{aligned}
f' &= f\,\frac{v + v_o}{v} &&\text{put the values in} \\
&= 680 \times \frac{340 + 20}{340} &&\text{add on top} \\
&= 680 \times \frac{360}{340} &&\text{divide} \\
&= 680 \times 1.059 &&\text{multiply} \\
&= \mathbf{720 \text{ Hz}}
\end{aligned}$$

![A car drives towards a bell, and meets more crests in each second.](images/dop-ex6.svg)

## Worked example 7: a police radar
<!-- bite: 4c2a16ec-fb62-45e6-9853-432b96f160e8 -->

**A radar sends waves of $1.0 \times 10^{10}$ Hz to a car that comes at 30 m/s. By how much does the frequency of the echo change?**

The car is first an observer that comes nearer, and then a source that comes nearer. For speeds much smaller than the wave speed $c$, both changes together give

$v_{\text{car}} = 30$ m/s, $c = 3.0 \times 10^8$ m/s, $f = 1.0 \times 10^{10}$ Hz, $\Delta f = ?$.

$$\begin{aligned}
\Delta f &= \frac{2v_{\text{car}}}{c}\,f &&\text{put the values in} \\
&= \frac{2 \times 30}{3.0 \times 10^8} \times 1.0 \times 10^{10} &&\text{multiply 2 by 30} \\
&= \frac{60}{3.0 \times 10^8} \times 1.0 \times 10^{10} &&\text{divide} \\
&= 2 \times 10^{-7} \times 1.0 \times 10^{10} &&\text{multiply} \\
&= \mathbf{2000 \text{ Hz}}
\end{aligned}$$

The radar mixes the echo with its own wave and counts the **beats**: 2000 in each second. So it knows the speed. Doctors watch the blood in the heart in the same way.

![The radar wave goes to the car and comes back 2000 Hz higher.](images/dop-ex7.svg)

## Common pitfalls
<!-- bite: d4437e0d-96d3-4479-9db5-8e54af4d0ce7 -->

- **Forgetting the "and back" of an echo.** Divide by 2.
- **"The Doppler effect makes the sound faster."** The speed of sound stays the same. The **frequency** that you hear changes.
- **"The siren gets louder, so it gets higher."** Loudness and frequency are two different things.
- **Choosing 435 or 445 by luck.** One beat count gives two answers. You need a second fact.
- **Using $\frac\omega k$ for the group.** The group needs the **slope**, $\frac{d\omega}{dk}$.

## Check your understanding
<!-- bite: 2452b0bc-964a-40cd-9191-4fd8758ada88 -->

1. <!-- q: mcq id="b60e4760" -->
   For which waves are the phase and group velocities equal?

   - [ ] waves on deep water
   - [ ] light in glass
   - [x] waves without dispersion
   - [ ] all waves

   <details><summary>Answer</summary>

   Without dispersion $\omega = vk$, so $\frac\omega k$ and $\frac{d\omega}{dk}$ are both $v$.

   </details>

2. <!-- q: mcq id="2cac0c89" -->
   A train whistles and moves away from you. The note that you hear is

   - [ ] higher than the driver hears
   - [x] lower than the driver hears
   - [ ] the same
   - [ ] louder

   <details><summary>Answer</summary>

   The crests are stretched behind the train, so fewer reach you in a second.

   </details>

3. <!-- q: mcq id="f45b2dff" -->
   Two sounds of 300 Hz and 304 Hz play together. How many beats do you hear each second?

   - [ ] 2
   - [x] 4
   - [ ] 302
   - [ ] 604

   <details><summary>Answer</summary>

   $304 - 300 = 4$.

   </details>

4. <!-- q: open id="6f4dd56a" -->
   Why does an empty hall ring, but the same hall full of people doesn't?

   <details><summary>Answer</summary>

   Hard walls reflect the sound again and again, and these reflections come so quickly that they melt into one long sound: reverberation. People and their clothes soak the sound up, so little comes back.

   </details>

## Check your understanding: worked problems
<!-- bite: 8de02587-3464-41a0-9f4b-83f4fc554dd4 -->

1. <!-- q: exact id="5d9d2813" answer="1200" -->
   A ship sends a sound down to the sea floor, and the echo comes back after 1.6 s. Sound in sea water travels at 1500 m/s. How deep is the sea there, in metres?

   <details><summary>Answer</summary>

   $v = 1500$ m/s, $t = 1.6$ s, $d = ?$.

   $$\begin{aligned}
d &= \frac{vt}{2} &&\text{put the values in} \\
&= \frac{1500 \times 1.6}{2} &&\text{multiply on top} \\
&= \frac{2400}{2} &&\text{divide} \\
&= \mathbf{1200 \text{ m}}
\end{aligned}$$

   </details>

2. <!-- q: open id="90200407" -->
   A wave obeys $\omega = 3k^2$. Find its phase velocity and its group velocity at $k = 2$ rad/m.

   <details><summary>Answer</summary>

   $\omega = 3k^2$, $k = 2$ rad/m, $v_p = ?$.

   $$\begin{aligned}
   v_p &= \frac\omega k &&\text{put ω in} \\
   &= \frac{3k^2}{k} &&\text{cancel one k} \\
   &= 3k &&\text{put k in} \\
   &= 3 \times 2 &&\text{multiply} \\
   &= \mathbf{6 \text{ m/s}}
   \end{aligned}$$

   $\omega = 3k^2$, $k = 2$ rad/m, $v_g = ?$.

   $$\begin{aligned}
   v_g &= \frac{d\omega}{dk} &&\text{differentiate} \\
   &= 6k &&\text{put k in} \\
   &= 6 \times 2 &&\text{multiply} \\
   &= \mathbf{12 \text{ m/s}}
   \end{aligned}$$

   Here the group is **faster** than its crests.

   </details>

3. <!-- q: exact id="c46e04fb" answer="259" -->
   A fork of 256 Hz and a second fork give 3 beats each second. When you put wax on the second fork, which lowers its note, the beats get slower. Find the frequency of the second fork in Hz.

   <details><summary>Answer</summary>

   It is 253 or 259 Hz. The wax lowers it. The beats get slower, so it comes nearer to 256. So it was above: **259 Hz**.

   </details>

4. <!-- q: exact id="87d176c8" answer="660" -->
   A train with a 600 Hz horn comes at 30 m/s towards you, on a day when sound travels at 330 m/s. What do you hear, in Hz?

   <details><summary>Answer</summary>

   $f = 600$ Hz, $v = 330$ m/s, $v_s = 30$ m/s, $f' = ?$.

   $$\begin{aligned}
   f' &= f\,\frac{v}{v - v_s} &&\text{put the values in} \\
   &= 600 \times \frac{330}{330 - 30} &&\text{subtract below} \\
   &= 600 \times \frac{330}{300} &&\text{divide} \\
   &= 600 \times 1.1 &&\text{multiply} \\
   &= \mathbf{660 \text{ Hz}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="b0d020a5" answer="450" -->
   You ride a motorbike at 34 m/s away from a horn of 500 Hz. Sound travels at 340 m/s. What do you hear, in Hz?

   <details><summary>Answer</summary>

   You go away: minus on top.

   $f = 500$ Hz, $v = 340$ m/s, $v_o = 34$ m/s, $f' = ?$.

   $$\begin{aligned}
f' &= f\,\frac{v - v_o}{v} &&\text{put the values in} \\
&= 500 \times \frac{340 - 34}{340} &&\text{subtract on top} \\
&= 500 \times \frac{306}{340} &&\text{divide} \\
&= 500 \times 0.9 &&\text{multiply} \\
&= \mathbf{450 \text{ Hz}}
\end{aligned}$$

   </details>

## Flashcards
<!-- bite: d0e1206f-633b-4716-bb09-a7479a018486 -->

1. <!-- card: id="a3967190" --> What is the phase velocity?

   <details><summary>Answer</summary>

   The speed of one crest: $v_p = \frac\omega k$.

   </details>

2. <!-- card: id="dc25df95" --> What is the group velocity?

   <details><summary>Answer</summary>

   The speed of the whole group, and of its energy: $v_g = \frac{d\omega}{dk}$.

   </details>

3. <!-- card: id="c5f29240" --> What is dispersion?

   <details><summary>Answer</summary>

   Waves of different wavelengths travel at different speeds.

   </details>

4. <!-- card: id="b1f03855" --> How do you find a distance from an echo?

   <details><summary>Answer</summary>

   $d = \frac{vt}{2}$, because the sound goes there and back.

   </details>

5. <!-- card: id="dc8f54ad" --> What is the beat frequency?

   <details><summary>Answer</summary>

   $|f_1 - f_2|$.

   </details>

6. <!-- card: id="568464ed" --> What is the Doppler effect?

   <details><summary>Answer</summary>

   The change in the frequency you hear when the source and you move towards or away from each other.

   </details>

7. <!-- card: id="14b9a8f7" --> How do you choose the signs in the Doppler formula?

   <details><summary>Answer</summary>

   Coming nearer must make $f'$ bigger, and going away must make it smaller.

   </details>

## Before moving on
<!-- bite: 5819c88c-f5db-4e93-ab64-df06375b1757 -->

You are done when you can, with the lesson closed:

- [ ] Say which speed carries the energy.
- [ ] Explain beats with crests and troughs.
- [ ] Choose the Doppler signs by thinking, with no book.

You have used 340 m/s for sound all this time. Where does that number come from, and why is it 5000 m/s in a railway line? **Next:** [[physics/20-sound|Sound]].

## Related
<!-- bite: ab786af0-eefd-4022-a2ab-5b508d3f0ff5 -->

- [[physics/23-wave-optics|Wave Optics]]: dispersion splits white light into colours
- [[physics/18-the-wave-equation|The Wave Equation]]: the waves that have no dispersion

## About this lesson
<!-- bite: b6c18347-6953-4514-b16a-bad8888749d6 -->

**Level:** Foundation. **Covers:** phase and group velocity, dispersion, echoes and reverberation, beats, and the Doppler effect for a moving source, a moving observer and an echo. Every answer is checked, and every picture drawn, by `scripts/diagrams/waves_104.py`.
