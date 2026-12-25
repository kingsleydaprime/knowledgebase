---
id: 71cfab12-6ed2-4af9-98c8-48a07b9c31a9
kind: exam
minutes: 120
choose: 4
---

# LAG-PHY 104 Mock Exam 2

This mock covers all of LAG-PHY 104: simple harmonic motion; damping, resonance and transients; coupled oscillators and normal modes; waves, superposition, interference, diffraction and polarisation; the wave equation; phase and group velocity, echoes, beats and the Doppler effect; sound; light, reflection and refraction; lenses and optical instruments; and wave optics. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator, set to **radians** for $\cos\omega t$ and to **degrees** for angles of light.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², speed of sound in air 340 m/s (unless you must work it out), $c = 3.0 \times 10^8$ m/s, Planck's constant $h = 6.63 \times 10^{-34}$ J s, $R = 8.31$ J/mol K, 0 °C = 273 K, $I_0 = 1.0 \times 10^{-12}$ W/m², near point of the eye 25 cm.

## Question 1

### (a) A coin in a bucket
<!-- q: open id="ab0d4cef" marks="7" -->

(i) State the two laws of reflection. (ii) A coin lies under 24 cm of water ($n = 1.33$). How deep does it seem from straight above? (iii) A ray from the coin meets the surface at 35° to the normal. At what angle does it leave the water? (7 marks)

<details><summary>Solution</summary>

**(i)** The angle of incidence **equals** the angle of reflection (1 mark). Both rays and the normal lie in **one plane** (1 mark).

**(ii)**

$$\begin{aligned}
\text{apparent depth} &= \frac{\text{real depth}}{n} &&\text{put the values in} \\
&= \frac{24}{1.33} &&\text{divide} \\
&= \mathbf{18.0 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
n_1\sin\theta_1 &= n_2\sin\theta_2 &&\text{put the values in; air has n = 1} \\
1.33 \times \sin 35° &= \sin\theta_2 &&\text{work out the left side} \\
0.763 &= \sin\theta_2 &&\text{take the inverse sine} \\
\theta_2 &= \mathbf{49.7°}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

</details>

### (b) A mass on a spring
<!-- q: open id="6f25f7c2" marks="8" -->

(i) Describe how the energy changes during one swing of a mass on a spring. (ii) A 0.20 kg mass hangs on a spring with $k = 80$ N/m and swings with an amplitude of 0.050 m. Find its frequency, its total energy and its greatest speed. (8 marks)

<details><summary>Solution</summary>

**(i)** At the ends all of it is **potential**, in the spring (1 mark). At the centre all of it is **kinetic**, and the sum stays the same (1 mark).

**(ii)**

$$\begin{aligned}
\omega &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{80}{0.20}} &&\text{divide, and take the root} \\
&= 20 \text{ rad/s}
\end{aligned}$$

$$\begin{aligned}
f &= \frac{\omega}{2\pi} &&\text{put ω in} \\
&= \frac{20}{2\pi} &&\text{divide} \\
&= \mathbf{3.18 \text{ Hz}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
E &= \tfrac12kA^2 &&\text{put the values in} \\
&= \tfrac12 \times 80 \times 0.0025 &&\text{multiply} \\
&= \mathbf{0.10 \text{ J}}
\end{aligned}$$

This earns (2 marks). The greatest speed is $\omega A = 20 \times 0.050 = \mathbf{1.0}$ **m/s** (1 mark).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

## Question 2

### (a) Pushing a machine
<!-- q: open id="1e894751" marks="8" -->

(i) What is resonance? Give one good and one bad example. (ii) A 2.0 kg mass on a spring with $k = 200$ N/m has a damping constant of 4.0 kg/s. A force of 8.0 N drives it at resonance. Find its amplitude. (iii) Find the time constant of its transient. (8 marks)

<details><summary>Solution</summary>

**(i)** The **very large vibration** when the driving frequency **equals the natural frequency** (1 mark). Good: tuning a radio, or a musical instrument (1 mark). Bad: a bridge under marching soldiers, or a rattling machine (1 mark).

**(ii)** $\omega_0 = \sqrt{\dfrac{200}{2.0}} = 10$ rad/s (1 mark).

$$\begin{aligned}
A &= \frac{F_0}{b\omega_0} &&\text{put the values in} \\
&= \frac{8.0}{4.0 \times 10} &&\text{divide} \\
&= \mathbf{0.20 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $\gamma = \dfrac{b}{2m} = \dfrac{4.0}{4.0} = 1.0$ per second (1 mark), so $\tau = \dfrac1\gamma = \mathbf{1.0}$ **s** (1 mark).

**Revise:** [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

</details>

### (b) Blowing across a bottle
<!-- q: open id="f8ff1edd" marks="7" -->

(i) On what do the pitch, the loudness and the quality of a note depend? (ii) A tube closed at one end is 0.425 m long. Find its first two notes. (7 marks)

![A tube of 0.425 m, closed at the right end.](../../physics/images/p104-2-tube.svg)

<details><summary>Solution</summary>

**(i)** Pitch on the **frequency**, loudness on the **amplitude**, quality on the **harmonics** (3 marks).

**(ii)**

$$\begin{aligned}
f_1 &= \frac{v}{4L} &&\text{put the values in} \\
&= \frac{340}{4 \times 0.425} &&\text{divide} \\
&= \mathbf{200 \text{ Hz}}
\end{aligned}$$

This earns (2 marks). Only odd harmonics fit (1 mark), so the next one is $3f_1 = \mathbf{600}$ **Hz** (1 mark).

**Revise:** [[physics/20-sound|Sound]].

</details>

## Question 3

### (a) The colours of a CD
<!-- q: open id="f6ae196c" marks="8" -->

(i) What is dispersion? Which colour does a prism bend the least, and which the most? (ii) A grating has 300 lines per mm. Red light of 633 nm falls on it. Find the angle of the first order, and the highest order that you can see. (8 marks)

<details><summary>Solution</summary>

**(i)** The splitting of white light into its colours, because the refractive index depends on the **wavelength** (2 marks). Red the least, violet the most (1 mark).

**(ii)**

$$\begin{aligned}
d &= \frac1N &&\text{put N = 300,000 lines per metre in} \\
&= 3.33 \times 10^{-6} \text{ m}
\end{aligned}$$

$$\begin{aligned}
\sin\theta &= \frac{n\lambda}{d} &&\text{put n = 1 in} \\
&= \frac{633 \times 10^{-9}}{3.33 \times 10^{-6}} &&\text{divide} \\
&= 0.190 &&\text{take the inverse sine} \\
\theta_1 &= \mathbf{10.9°}
\end{aligned}$$

This earns (3 marks). A sine can't be more than 1, so $n$ can't be more than $\dfrac{1}{0.190} = 5.27$. The highest order is **5** (2 marks).

**Revise:** [[physics/23-wave-optics|Wave Optics]].

</details>

### (b) Waves on the lagoon, and a loudspeaker
<!-- q: open id="bea7844b" marks="7" -->

(i) What is a wave? What do its frequency and its wavelength mean? (ii) 15 waves pass a post in 30 s, and the crests are 2.4 m apart. Find the speed. (iii) A small loudspeaker gives 0.045 W/m² at 4.0 m. What does it give at 12 m? (7 marks)

<details><summary>Solution</summary>

**(i)** A disturbance that carries **energy without carrying matter** (1 mark). Frequency: the number of waves that pass each second (1 mark). Wavelength: the distance from crest to crest (1 mark).

**(ii)** $f = \dfrac{15}{30} = 0.50$ Hz (1 mark).

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 0.50 \times 2.4 &&\text{multiply} \\
&= \mathbf{1.2 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**(iii)** 3 times as far, so $3^2 = 9$ times as weak (1 mark): $\dfrac{0.045}{9} = \mathbf{0.0050}$ **W/m²** (1 mark).

**Revise:** [[physics/16-waves|Waves]].

</details>

## Question 4

### (a) Two pendulums on one string
<!-- q: open id="e085dc7c" marks="7" -->

(i) Two equal pendulums hang from one loose string, and only one is set swinging. Describe what happens next. (ii) Their normal frequencies are 3.5 and 3.9 rad/s. After how long has the energy crossed over? (iii) In the slower mode each one swings like a free pendulum. How long is each thread? (7 marks)

<details><summary>Solution</summary>

**(i)** The first one swings less and less, and the second more and more (1 mark), until the first one **stops** (1 mark). Then the energy comes **back** (1 mark).

**(ii)**

$$\begin{aligned}
t &= \frac{\pi}{\omega_2 - \omega_1} &&\text{put the values in} \\
&= \frac{\pi}{0.40} &&\text{divide} \\
&= \mathbf{7.85 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
\omega_1^2 &= \frac gL &&\text{multiply both sides by L, and divide by ω₁²} \\
L &= \frac{g}{\omega_1^2} &&\text{put the values in} \\
&= \frac{9.8}{12.25} &&\text{divide} \\
&= \mathbf{0.80 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/15-coupled-oscillators-and-normal-modes|Coupled Oscillators and Normal Modes]].

</details>

### (b) Doors, speakers and sunglasses
<!-- q: open id="541dab3a" marks="8" -->

(i) What is diffraction? Why do you hear round a door but not see round it? (ii) Two speakers play 1700 Hz in step. You are 2.50 m from one and 3.20 m from the other. Is it loud or quiet? (iii) Ordinary light of 10 W/m² goes through two polaroids that are 45° apart. What comes out? (8 marks)

<details><summary>Solution</summary>

**(i)** The **spreading** of a wave through a gap or round an obstacle (1 mark). It is strong when the gap is about **one wavelength** wide (1 mark). Sound waves are as long as a door is wide, and light waves are far shorter (1 mark).

**(ii)** $\lambda = \dfrac{340}{1700} = 0.20$ m (1 mark).

$$\begin{aligned}
\text{number of waves} &= \frac{\text{path difference}}{\lambda} &&\text{put the values in} \\
&= \frac{3.20 - 2.50}{0.20} &&\text{divide} \\
&= \mathbf{3.5}
\end{aligned}$$

This earns (1 mark). There is a half, so crest meets trough: **quiet** (1 mark).

**(iii)** The first polaroid leaves 5.0 W/m² (1 mark).

$$\begin{aligned}
I &= I_0\cos^2\theta &&\text{put the values in} \\
&= 5.0 \times \cos^2 45° &&\text{work it out} \\
&= \mathbf{2.5 \text{ W/m}^2}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].

</details>

## Question 5

### (a) A wave over a pond
<!-- q: open id="43fc4de5" marks="8" -->

(i) What does each side of the wave equation of a string measure? (ii) A wave is $z = 0.02\sin(5x + 12y - 39t)$, in metres and seconds. Find its wave number, speed and wavelength. (iii) Is $y = (x + 4t)^2$ a wave? If so, how fast is it, and which way does it go? (8 marks)

<details><summary>Solution</summary>

**(i)** The left side: how **bent** the string is (1 mark). The right side: the **acceleration** of that bit of string (1 mark).

**(ii)**

$$\begin{aligned}
k &= \sqrt{k_x^2 + k_y^2} &&\text{put the values in} \\
&= \sqrt{25 + 144} &&\text{add, and take the root} \\
&= \mathbf{13 \text{ rad/m}}
\end{aligned}$$

$$\begin{aligned}
v &= \frac\omega k &&\text{put the values in} \\
&= \frac{39}{13} &&\text{divide} \\
&= \mathbf{3.0 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
\lambda &= \frac{2\pi}{k} &&\text{put k in} \\
&= \frac{2\pi}{13} &&\text{divide} \\
&= \mathbf{0.483 \text{ m}}
\end{aligned}$$

This earns (4 marks): two for $k$, and one for each of the others.

**(iii)** Yes. The second derivatives are 2 and 32, and $v^2 = \dfrac{32}{2} = 16$, so $v = \mathbf{4}$ (1 mark). It goes to the **left** (1 mark).

**Revise:** [[physics/18-the-wave-equation|The Wave Equation]].

</details>

### (b) Glasses for a student
<!-- q: open id="9b8dd99e" marks="7" -->

(i) What is short sight, and which lens helps? (ii) A student can't see clearly beyond 80 cm. Find the focal length and the power of the lens. (iii) A lens of +5.0 D is put against a lens of this power. What is the focal length of the two together? (7 marks)

<details><summary>Solution</summary>

**(i)** Far things are blurred, because the image falls **in front of** the retina (1 mark). A **diverging** lens (1 mark).

**(ii)** Far things must seem to stand at 80 cm: $\frac1u = 0$ and $v = -80$ cm.

$$\begin{aligned}
\frac1f &= \frac1u + \frac1v &&\text{put the values in} \\
&= 0 - \frac{1}{80} &&\text{turn both sides over} \\
f &= \mathbf{-80 \text{ cm}}
\end{aligned}$$

This earns (2 marks). $P = \dfrac{1}{-0.80} = \mathbf{-1.25}$ **D** (1 mark).

**(iii)** $P = 5.0 - 1.25 = 3.75$ D (1 mark), so $f = \dfrac{1}{3.75} = \mathbf{0.267}$ **m** (1 mark).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

## Question 6

### (a) Echoes and beats
<!-- q: open id="513329b7" marks="7" -->

(i) What is the difference between an echo and reverberation? (ii) A ship sends down a sound, and the echo comes after 0.50 s. Sound travels at 1500 m/s in the sea. How deep is it? (iii) A guitar string and a 320 Hz fork give 4 beats each second. When you loosen the string, the beats get faster. What was the frequency of the string? (7 marks)

<details><summary>Solution</summary>

**(i)** An echo is heard **separately** from the first sound (1 mark). In reverberation the reflections come so soon that they **melt into** it (1 mark).

**(ii)**

$$\begin{aligned}
d &= \frac{vt}{2} &&\text{put the values in} \\
&= \frac{1500 \times 0.50}{2} &&\text{work it out} \\
&= \mathbf{375 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iii)** It is 316 or 324 Hz (1 mark). Loosening **lowers** it, and it goes farther from 320 (1 mark). So it was **316 Hz** (1 mark).

**Revise:** [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]].

</details>

### (b) A telescope and a magnifying glass
<!-- q: open id="ebaddb36" marks="8" -->

(i) What does the objective of a telescope do, and what does its eyepiece do? (ii) A telescope has $f_o = 120$ cm and $f_e = 4.0$ cm. Find its magnifying power and its length, for relaxed eyes. (iii) Find the magnifying power of a magnifying glass with $f = 10$ cm, with the image at 25 cm. (8 marks)

<details><summary>Solution</summary>

**(i)** The objective makes a **real image** of the far thing at its focus (1 mark). The eyepiece works as a **magnifying glass** for that image (1 mark).

**(ii)**

$$\begin{aligned}
M &= \frac{f_o}{f_e} &&\text{put the values in} \\
&= \frac{120}{4.0} &&\text{divide} \\
&= \mathbf{30}
\end{aligned}$$

This earns (2 marks). The length is $f_o + f_e = \mathbf{124}$ **cm** (1 mark).

**(iii)**

$$\begin{aligned}
M &= 1 + \frac Df &&\text{put the values in} \\
&= 1 + \frac{25}{10} &&\text{work it out} \\
&= \mathbf{3.5}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

## About this mock exam

We hold no past paper for LAG-PHY 104, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/waves_104_mocks.py`.
