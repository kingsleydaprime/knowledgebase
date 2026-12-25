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

**(ii)** $\text{real depth} = 24$ cm, $n = 1.33$, $\text{apparent depth} = ?$.

$$\begin{aligned}
\text{apparent depth} &= \frac{\text{real depth}}{n} &&\text{put the values in} \\
&= \frac{24}{1.33} &&\text{divide} \\
&= \mathbf{18.0 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $n_1 = 1.33$, $\theta_1 = 35°$, $n_2 = 1$, $\theta_2 = ?$.

$$\begin{aligned}
n_1\sin\theta_1 &= n_2\sin\theta_2 &&\text{divide both sides by n₂} \\
\sin\theta_2 &= \frac{n_1\sin\theta_1}{n_2} &&\text{put the values in} \\
&= \frac{1.33 \times \sin 35°}{1} &&\text{find sin 35°} \\
&= \frac{1.33 \times 0.5736}{1} &&\text{multiply on top} \\
&= \frac{0.763}{1} &&\text{divide} \\
&= 0.763 &&\text{take the inverse sine} \\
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

**(ii)** $k = 80$ N/m, $m = 0.20$ kg, $\omega = ?$.

$$\begin{aligned}
\omega &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{80}{0.20}} &&\text{divide} \\
&= \sqrt{400} &&\text{take the square root} \\
&= 20 \text{ rad/s}
\end{aligned}$$

$\omega = 20$ rad/s, $f = ?$.

$$\begin{aligned}
f &= \frac{\omega}{2\pi} &&\text{put ω in} \\
&= \frac{20}{2\pi} &&\text{multiply below} \\
&= \frac{20}{6.283} &&\text{divide} \\
&= \mathbf{3.18 \text{ Hz}}
\end{aligned}$$

This earns (3 marks).

$k = 80$ N/m, $A = 0.050$ m, $E = ?$.

$$\begin{aligned}
E &= \tfrac12kA^2 &&\text{put the values in} \\
&= \frac{1}{2} \times 80 \times 0.050^{2} &&\text{divide 1 by 2} \\
&= 0.5 \times 80 \times 0.050^{2} &&\text{square 0.050} \\
&= 0.5 \times 80 \times 0.0025 &&\text{multiply 0.5 by 80} \\
&= 40 \times 0.0025 &&\text{multiply} \\
&= \mathbf{0.10 \text{ J}}
\end{aligned}$$

This earns (2 marks).

$\omega = 20$ rad/s, $A = 0.050$ m, $v_{\text{max}} = ?$.

$$\begin{aligned}
v_{\text{max}} &= \omega A &&\text{put the values in} \\
&= 20 \times 0.050 &&\text{multiply} \\
&= \mathbf{1.0 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

## Question 2

### (a) Pushing a machine
<!-- q: open id="1e894751" marks="8" -->

(i) What is resonance? Give one good and one bad example. (ii) A 2.0 kg mass on a spring with $k = 200$ N/m has a damping constant of 4.0 kg/s. A force of 8.0 N drives it at resonance. Find its amplitude. (iii) Find the time constant of its transient. (8 marks)

<details><summary>Solution</summary>

**(i)** The **very large vibration** when the driving frequency **equals the natural frequency** (1 mark). Good: tuning a radio, or a musical instrument (1 mark). Bad: a bridge under marching soldiers, or a rattling machine (1 mark).

**(ii)** $k = 200$ N/m, $m = 2.0$ kg, $\omega_0 = ?$.

$$\begin{aligned}
\omega_0 &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{200}{2.0}} &&\text{divide} \\
&= \sqrt{100} &&\text{take the square root} \\
&= 10 \text{ rad/s}
\end{aligned}$$

This earns (1 mark).

$F_0 = 8.0$ N, $b = 4.0$ kg/s, $\omega_0 = 10$ rad/s, $A = ?$.

$$\begin{aligned}
A &= \frac{F_0}{b\omega_0} &&\text{put the values in} \\
&= \frac{8.0}{4.0 \times 10} &&\text{multiply below} \\
&= \frac{8.0}{40} &&\text{divide} \\
&= \mathbf{0.20 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $b = 4.0$ kg/s, $m = 2.0$ kg, $\gamma = ?$.

$$\begin{aligned}
\gamma &= \frac{b}{2m} &&\text{put the values in} \\
&= \frac{4.0}{2 \times 2.0} &&\text{multiply below} \\
&= \frac{4.0}{4} &&\text{divide} \\
&= 1.0 \text{ per second}
\end{aligned}$$

This earns (1 mark), so $\tau = \dfrac1\gamma = \mathbf{1.0}$ **s** (1 mark).

**Revise:** [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

</details>

### (b) Blowing across a bottle
<!-- q: open id="f8ff1edd" marks="7" -->

(i) On what do the pitch, the loudness and the quality of a note depend? (ii) A tube closed at one end is 0.425 m long. Find its first two notes. (7 marks)

![A tube of 0.425 m, closed at the right end.](../../physics/images/p104-2-tube.svg)

<details><summary>Solution</summary>

**(i)** Pitch on the **frequency**, loudness on the **amplitude**, quality on the **harmonics** (3 marks).

**(ii)** $v = 340$ m/s, $L = 0.425$ m, $f_1 = ?$.

$$\begin{aligned}
f_1 &= \frac{v}{4L} &&\text{put the values in} \\
&= \frac{340}{4 \times 0.425} &&\text{multiply below} \\
&= \frac{340}{1.7} &&\text{divide} \\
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

**(ii)** $N = 300\,000$ lines per metre, $d = ?$.

$$\begin{aligned}
d &= \frac1N &&\text{put the value in} \\
&= \frac{1}{300\,000} &&\text{divide} \\
&= 3.33 \times 10^{-6} \text{ m}
\end{aligned}$$

$n = 1$, $\lambda = 633 \times 10^{-9}$ m, $d = 3.33 \times 10^{-6}$ m, $\theta_1 = ?$.

$$\begin{aligned}
\sin\theta_1 &= \frac{n\lambda}{d} &&\text{put the values in} \\
&= \frac{1 \times 633 \times 10^{-9}}{3.33 \times 10^{-6}} &&\text{multiply on top} \\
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

**(ii)** $\text{number of waves} = 15$, $t = 30$ s, $f = ?$.

$$\begin{aligned}
f &= \frac{\text{number of waves}}{t} &&\text{put the values in} \\
&= \frac{15}{30} &&\text{divide} \\
&= 0.50 \text{ Hz}
\end{aligned}$$

This earns (1 mark).

$f = 0.50$ Hz, $\lambda = 2.4$ m, $v = ?$.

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

**(ii)** $\omega_1 = 3.5$ rad/s, $\omega_2 = 3.9$ rad/s, $t = ?$.

$$\begin{aligned}
t &= \frac{\pi}{\omega_2 - \omega_1} &&\text{put the values in} \\
&= \frac{\pi}{3.9 - 3.5} &&\text{subtract below} \\
&= \frac{\pi}{0.4} &&\text{divide} \\
&= \mathbf{7.85 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $\omega_1 = 3.5$ rad/s, $g = 9.8$ m/s², $L = ?$.

$$\begin{aligned}
\omega_1^2 &= \frac gL &&\text{multiply both sides by L} \\
\omega_1^2L &= g &&\text{divide both sides by ω₁²} \\
L &= \frac{g}{\omega_1^2} &&\text{put the values in} \\
&= \frac{9.8}{3.5^2} &&\text{square 3.5} \\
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

**(ii)** $v = 340$ m/s, $f = 1700$ Hz, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac vf &&\text{put the values in} \\
&= \frac{340}{1700} &&\text{divide} \\
&= 0.20 \text{ m}
\end{aligned}$$

This earns (1 mark).

path difference $= 3.20 - 2.50$ m, $\lambda = 0.20$ m, $\text{number of waves} = ?$.

$$\begin{aligned}
\text{number of waves} &= \frac{\text{path difference}}{\lambda} &&\text{put the values in} \\
&= \frac{3.20 - 2.50}{0.20} &&\text{subtract on top} \\
&= \frac{0.7}{0.20} &&\text{divide} \\
&= \mathbf{3.5}
\end{aligned}$$

This earns (1 mark). There is a half, so crest meets trough: **quiet** (1 mark).

**(iii)** The first polaroid leaves 5.0 W/m² (1 mark).

$I_0 = 5.0$ W/m², $\theta = 45°$, $I = ?$.

$$\begin{aligned}
I &= I_0\cos^2\theta &&\text{put the values in} \\
&= 5.0 \times (\cos 45°)^{2} &&\text{find cos 45°} \\
&= 5.0 \times 0.7071^{2} &&\text{square 0.7071} \\
&= 5.0 \times 0.5000 &&\text{multiply} \\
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

**(ii)** $k_x = 5$ rad/m, $k_y = 12$ rad/m, $k = ?$.

$$\begin{aligned}
k &= \sqrt{k_x^2 + k_y^2} &&\text{put the values in} \\
&= \sqrt{5^{2} + 12^{2}} &&\text{square 5} \\
&= \sqrt{25 + 12^{2}} &&\text{square 12} \\
&= \sqrt{25 + 144} &&\text{add under the root} \\
&= \sqrt{169} &&\text{take the square root} \\
&= \mathbf{13 \text{ rad/m}}
\end{aligned}$$

$\omega = 39$ rad/s, $k = 13$ rad/m, $v = ?$.

$$\begin{aligned}
v &= \frac\omega k &&\text{put the values in} \\
&= \frac{39}{13} &&\text{divide} \\
&= \mathbf{3.0 \text{ m/s}}
\end{aligned}$$

$k = 13$ rad/m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac{2\pi}{k} &&\text{put k in} \\
&= \frac{2\pi}{13} &&\text{multiply on top} \\
&= \frac{6.283}{13} &&\text{divide} \\
&= \mathbf{0.483 \text{ m}}
\end{aligned}$$

This earns (4 marks): two for $k$, and one for each of the others.

**(iii)** Yes. The second derivatives are 2 and 32.

$\frac{\partial^2y}{\partial t^2} = 32$, $\frac{\partial^2y}{\partial x^2} = 2$, $v = ?$.

$$\begin{aligned}
v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the values in} \\
&= \frac{32}{2} &&\text{divide} \\
&= 16 &&\text{take the square root of both sides} \\
v &= \mathbf{4}
\end{aligned}$$

This earns (1 mark). It goes to the **left** (1 mark).

**Revise:** [[physics/18-the-wave-equation|The Wave Equation]].

</details>

### (b) Glasses for a student
<!-- q: open id="9b8dd99e" marks="7" -->

(i) What is short sight, and which lens helps? (ii) A student can't see clearly beyond 80 cm. Find the focal length and the power of the lens. (iii) A lens of +5.0 D is put against a lens of this power. What is the focal length of the two together? (7 marks)

<details><summary>Solution</summary>

**(i)** Far things are blurred, because the image falls **in front of** the retina (1 mark). A **diverging** lens (1 mark).

**(ii)** Far things must seem to stand at 80 cm: $\frac1u = 0$ and $v = -80$ cm.

$u = \infty$, so $\frac1u = 0$, $v = -80$ cm, $f = ?$.

$$\begin{aligned}
\frac1f &= \frac1u + \frac1v &&\text{put the values in} \\
&= 0 - \frac{1}{80} &&\text{turn both sides over} \\
f &= \mathbf{-80 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

$f = -0.80$ m, $P = ?$.

$$\begin{aligned}
P &= \frac1f &&\text{put the values in} \\
&= \frac{1}{-0.80} &&\text{divide} \\
&= \mathbf{-1.25 \text{ D}}
\end{aligned}$$

This earns (1 mark).

**(iii)** $P_1 = 5.0$ D, $P_2 = -1.25$ D, $P = ?$.

$$\begin{aligned}
P &= P_1 + P_2 &&\text{put the values in} \\
&= 5.0 + (-1.25) &&\text{add} \\
&= 3.75 \text{ D}
\end{aligned}$$

This earns (1 mark)

$P = 3.75$ D, $f = ?$.

$$\begin{aligned}
f &= \frac1P &&\text{put the values in} \\
&= \frac{1}{3.75} &&\text{divide} \\
&= \mathbf{0.267 \text{ m}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

## Question 6

### (a) Echoes and beats
<!-- q: open id="513329b7" marks="7" -->

(i) What is the difference between an echo and reverberation? (ii) A ship sends down a sound, and the echo comes after 0.50 s. Sound travels at 1500 m/s in the sea. How deep is it? (iii) A guitar string and a 320 Hz fork give 4 beats each second. When you loosen the string, the beats get faster. What was the frequency of the string? (7 marks)

<details><summary>Solution</summary>

**(i)** An echo is heard **separately** from the first sound (1 mark). In reverberation the reflections come so soon that they **melt into** it (1 mark).

**(ii)** $v = 1500$ m/s, $t = 0.50$ s, $d = ?$.

$$\begin{aligned}
d &= \frac{vt}{2} &&\text{put the values in} \\
&= \frac{1500 \times 0.50}{2} &&\text{multiply on top} \\
&= \frac{750}{2} &&\text{divide} \\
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

**(ii)** $f_o = 120$ cm, $f_e = 4.0$ cm, $M = ?$.

$$\begin{aligned}
M &= \frac{f_o}{f_e} &&\text{put the values in} \\
&= \frac{120}{4.0} &&\text{divide} \\
&= \mathbf{30}
\end{aligned}$$

This earns (2 marks). The length is $f_o + f_e = \mathbf{124}$ **cm** (1 mark).

**(iii)** $D = 25$ cm, $f = 10$ cm, $M = ?$.

$$\begin{aligned}
M &= 1 + \frac Df &&\text{put the values in} \\
&= 1 + \frac{25}{10} &&\text{divide} \\
&= 1 + 2.5 &&\text{add} \\
&= \mathbf{3.5}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

## About this mock exam

We hold no past paper for LAG-PHY 104, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/waves_104_mocks.py`.
