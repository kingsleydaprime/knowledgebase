---
id: ebb8ee7e-491d-4750-99b6-57203446f755
kind: exam
minutes: 120
choose: 4
---

# PHS 122 Mock Exam 3

This mock covers all of PHS 122: simple harmonic motion; damping, resonance and transients; coupled oscillators and normal modes; waves, superposition, interference, diffraction and polarisation; the wave equation; phase and group velocity, echoes, beats and the Doppler effect; sound; light, reflection and refraction; lenses and optical instruments; and wave optics. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator, set to **radians** for $\cos\omega t$ and to **degrees** for angles of light.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², speed of sound in air 340 m/s (unless you must work it out), $c = 3.0 \times 10^8$ m/s, Planck's constant $h = 6.63 \times 10^{-34}$ J s, $R = 8.31$ J/mol K, 0 °C = 273 K, $I_0 = 1.0 \times 10^{-12}$ W/m², near point of the eye 25 cm.

## Question 1

### (a) The resonance tube
<!-- q: open id="b1499944" marks="7" -->

(i) What is at the closed end of a sounding tube, and what is at its open end? (ii) A 500 Hz fork sounds over a tube. The air sings at the lengths 0.165 m and 0.505 m. Find the speed of sound. (iii) Find the end correction. (7 marks)

![Two tubes under a fork of 500 Hz: the air column is 0.165 m long in the first and 0.505 m in the second.](../../physics/images/p122-3-tube.svg)

<details><summary>Solution</summary>

**(i)** A **node** at the closed end (1 mark), an **antinode** at the open one (1 mark).

**(ii)** The two lengths differ by half a wavelength.

$L_1 = 0.165$ m, $L_2 = 0.505$ m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= 2(L_2 - L_1) &&\text{put the values in} \\
&= 2 (0.505 - 0.165) &&\text{subtract in the bracket} \\
&= 2 \times 0.34 &&\text{multiply} \\
&= 0.68 \text{ m}
\end{aligned}$$

This earns (1 mark).

$f = 500$ Hz, $\lambda = 0.68$ m, $v = ?$.

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 500 \times 0.68 &&\text{multiply} \\
&= \mathbf{340 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** The first length is a quarter of a wave, with the correction $c$:

$L_1 = 0.165$ m, $\lambda = 0.680$ m, $c = ?$.

$$\begin{aligned}
L_1 + c &= \frac\lambda4 &&\text{take L₁ from both sides} \\
c &= \frac\lambda4 - L_1 &&\text{put the values in} \\
&= \frac{0.680}{4} - 0.165 &&\text{divide} \\
&= 0.170 - 0.165 &&\text{subtract} \\
&= \mathbf{0.005 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/20-sound|Sound]].

</details>

### (b) A rainbow in glass
<!-- q: open id="15e2a367" marks="8" -->

(i) How does a raindrop make colours? (ii) A prism of 60° turns green light by at least 38.9°. Find $n$. (iii) A thin prism of 6.0° has $n = 1.51$ for red and 1.53 for blue. How wide is its fan of colours? (8 marks)

<details><summary>Solution</summary>

**(i)** It bends each colour by a **different angle**, because $n$ is different for each (1 mark). That is **dispersion** (1 mark).

**(ii)** $A = 60°$, $D = 38.9°$, $n = ?$.

$$\begin{aligned}
n &= \frac{\sin\frac{A + D}{2}}{\sin\frac A2} &&\text{put the values in} \\
&= \frac{\sin\frac{60° + 38.9°}{2}}{\sin\frac{60°}{2}} &&\text{work out the angle on top} \\
&= \frac{\sin 49.45°}{\sin\frac{60°}{2}} &&\text{work out the angle below} \\
&= \frac{\sin 49.45°}{\sin 30°} &&\text{find sin 49.45°} \\
&= \frac{0.7598}{\sin 30°} &&\text{find sin 30°} \\
&= \frac{0.7598}{0.5} &&\text{divide} \\
&= \mathbf{1.52}
\end{aligned}$$

This earns (3 marks).

**(iii)** Use $D = (n - 1)A$ (1 mark). Red: $0.51 \times 6.0° = 3.06°$. Blue: $0.53 \times 6.0° = 3.18°$ (1 mark). The fan is **0.12°** wide (1 mark).

**Revise:** [[physics/23-wave-optics|Wave Optics]].

</details>

## Question 2

### (a) The same push at two speeds
<!-- q: open id="9cdcc8fb" marks="8" -->

(i) What is forced vibration, and at which frequency does the body move? (ii) A 1.0 kg mass on a spring of 400 N/m has $b = 2.0$ kg/s. A force of 4.0 N drives it. Find the amplitude at resonance. (iii) Find the amplitude when it is driven at 10 rad/s. (8 marks)

<details><summary>Solution</summary>

**(i)** The vibration of a body that is **driven by an outside force** (1 mark). It moves at the frequency of the **force** (1 mark).

**(ii)** $k = 400$ N/m, $m = 1.0$ kg, $\omega_0 = ?$.

$$\begin{aligned}
\omega_0 &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{400}{1.0}} &&\text{divide} \\
&= \sqrt{400} &&\text{take the square root} \\
&= 20 \text{ rad/s}
\end{aligned}$$

This earns (1 mark).

$F_0 = 4.0$ N, $b = 2.0$ kg/s, $\omega_0 = 20$ rad/s, $A = ?$.

$$\begin{aligned}
A &= \frac{F_0}{b\omega_0} &&\text{put the values in} \\
&= \frac{4.0}{2.0 \times 20} &&\text{multiply below} \\
&= \frac{4.0}{40} &&\text{divide} \\
&= \mathbf{0.10 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $F_0 = 4.0$ N, $m = 1.0$ kg, $\omega_0 = 20$ rad/s, $\omega = 10$ rad/s, $b = 2.0$ kg/s, $A = ?$.

$$\begin{aligned}
A &= \frac{F_0/m}{\sqrt{(\omega_0^2 - \omega^2)^2 + (b\omega/m)^2}} &&\text{put the values in} \\
&= \frac{4.0/1.0}{\sqrt{(20^2 - 10^2)^2 + (2.0 \times 10/1.0)^2}} &&\text{divide 4.0 by 1.0} \\
&= \frac{4.0}{\sqrt{(20^2 - 10^2)^2 + (2.0 \times 10/1.0)^2}} &&\text{multiply 2.0 by 10} \\
&= \frac{4.0}{\sqrt{(20^2 - 10^2)^2 + (20/1.0)^2}} &&\text{divide 20 by 1.0} \\
&= \frac{4.0}{\sqrt{(20^2 - 10^2)^2 + 20^2}} &&\text{square the first 20} \\
&= \frac{4.0}{\sqrt{(400 - 10^2)^2 + 20^2}} &&\text{square 10} \\
&= \frac{4.0}{\sqrt{(400 - 100)^2 + 20^2}} &&\text{subtract in the bracket} \\
&= \frac{4.0}{\sqrt{300^2 + 20^2}} &&\text{square 300} \\
&= \frac{4.0}{\sqrt{90\,000 + 20^2}} &&\text{square 20} \\
&= \frac{4.0}{\sqrt{90\,000 + 400}} &&\text{add under the root} \\
&= \frac{4.0}{\sqrt{90\,400}} &&\text{take the square root} \\
&= \frac{4.0}{300.7} &&\text{divide} \\
&= \mathbf{0.0133 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

</details>

### (b) A drum with corners
<!-- q: open id="50e8140f" marks="7" -->

(i) Why does a string sound more musical than a drum? (ii) A drum skin is 0.60 m by 0.80 m, and waves run on it at 60 m/s. Find its lowest frequency. (iii) What must the skin do at its edge? (7 marks)

<details><summary>Solution</summary>

**(i)** The notes of a string are **whole-number multiples** of the first one (1 mark). Those of a drum aren't, so they don't fit together (1 mark).

**(ii)** $v = 60$ m/s, $a = 0.60$ m, $b = 0.80$ m, $f_{11} = ?$.

$$\begin{aligned}
f_{11} &= \frac v2\sqrt{\left(\frac1a\right)^2 + \left(\frac1b\right)^2} &&\text{put the values in} \\
&= \frac{60}{2} \sqrt{\left(\frac{1}{0.60}\right)^{2} + \left(\frac{1}{0.80}\right)^{2}} &&\text{divide 60 by 2} \\
&= 30 \sqrt{\left(\frac{1}{0.60}\right)^{2} + \left(\frac{1}{0.80}\right)^{2}} &&\text{divide 1 by 0.60} \\
&= 30 \sqrt{1.667^{2} + \left(\frac{1}{0.80}\right)^{2}} &&\text{square 1.667} \\
&= 30 \sqrt{2.779 + \left(\frac{1}{0.80}\right)^{2}} &&\text{divide 1 by 0.80} \\
&= 30 \sqrt{2.779 + 1.25^{2}} &&\text{square 1.25} \\
&= 30 \sqrt{2.779 + 1.5625} &&\text{add under the root} \\
&= 30 \sqrt{4.3415} &&\text{take the square root} \\
&= 30 \times 2.084 &&\text{multiply} \\
&= \mathbf{62.5 \text{ Hz}}
\end{aligned}$$

This earns (4 marks).

**(iii)** It must stay **still**: the edge is a line of nodes (1 mark).

**Revise:** [[physics/18-the-wave-equation|The Wave Equation]].

</details>

## Question 3

### (a) Grinding a lens
<!-- q: open id="ee3df8f7" marks="7" -->

(i) Give three differences between a converging and a diverging lens. (ii) A lens of glass with $n = 1.60$ bulges on both sides, each with a radius of 24 cm. Find its focal length and its power. (7 marks)

<details><summary>Solution</summary>

**(i)** Converging: **thick** in the middle, brings rays **together**, has a plus $f$ and can make real images. Diverging: **thin** in the middle, **spreads** rays, has a minus $f$ and makes only virtual images (3 marks).

**(ii)** $n = 1.60$, $r_1 = 24$ cm, $r_2 = 24$ cm, $f = ?$.

$$\begin{aligned}
\frac1f &= (n - 1)\left(\frac{1}{r_1} + \frac{1}{r_2}\right) &&\text{put the values in} \\
&= 0.60\left(\frac{1}{24} + \frac{1}{24}\right) &&\text{divide 1 by 24} \\
&= 0.60 \left(0.04167 + \frac{1}{24}\right) &&\text{divide 1 by 24} \\
&= 0.60 (0.04167 + 0.04167) &&\text{add in the bracket} \\
&= 0.60 \times 0.08334 &&\text{multiply} \\
&= 0.050 &&\text{turn both sides over} \\
f &= \mathbf{20 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

$f = 0.20$ m, $P = ?$.

$$\begin{aligned}
P &= \frac1f &&\text{put the values in} \\
&= \frac{1}{0.20} &&\text{divide} \\
&= \mathbf{5.0 \text{ D}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

### (b) Joined trolleys
<!-- q: open id="08b60ef2" marks="8" -->

(i) Describe the two normal modes of two equal trolleys, joined by a spring and held by equal springs to two walls. (ii) Each trolley is 0.10 kg, the wall springs have 10 N/m and the middle one 2.2 N/m. Find the normal frequencies. (iii) Only one trolley is pulled. After how long is all the energy back in it? (8 marks)

<details><summary>Solution</summary>

**(i)** They move **together**, and the middle spring does nothing (1 mark). They move **against** each other, and the middle spring helps to pull back (1 mark).

**(ii)** $k = 10$ N/m, $m = 0.10$ kg, $\omega_1 = ?$.

$$\begin{aligned}
\omega_1^2 &= \frac km &&\text{put the values in} \\
&= \frac{10}{0.10} &&\text{divide} \\
&= 100 &&\text{take the square root of both sides} \\
\omega_1 &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

$k = 10$ N/m, $k_c = 2.2$ N/m, $m = 0.10$ kg, $\omega_2 = ?$.

$$\begin{aligned}
\omega_2^2 &= \frac{k + 2k_c}{m} &&\text{put the values in} \\
&= \frac{10 + 2 \times 2.2}{0.10} &&\text{multiply 2 by 2.2} \\
&= \frac{10 + 4.4}{0.10} &&\text{add on top} \\
&= \frac{14.4}{0.10} &&\text{divide} \\
&= 144 &&\text{take the square root of both sides} \\
\omega_2 &= \mathbf{12 \text{ rad/s}}
\end{aligned}$$

Two marks each (4 marks).

**(iii)** It has crossed over after $\dfrac{\pi}{12 - 10} = 1.57$ s (1 mark). It is back after twice that: **3.14 s** (1 mark).

**Revise:** [[physics/15-coupled-oscillators-and-normal-modes|Coupled Oscillators and Normal Modes]].

</details>

## Question 4

### (a) A wave that comes back
<!-- q: open id="ae52a6b0" marks="8" -->

(i) What are the crest, the amplitude and the period of a wave? (ii) A wave is $y = 0.020\sin(12t + 3.0x)$, in metres and seconds. Find its speed and its wavelength, and say which way it goes. (8 marks)

<details><summary>Solution</summary>

**(i)** Crest: its **highest point**. Amplitude: the greatest distance **from the rest position**. Period: the **time** in which one wave passes (3 marks).

**(ii)** $\omega = 12$ rad/s, $k = 3.0$ rad/m, $v = ?$.

$$\begin{aligned}
v &= \frac\omega k &&\text{put the values in} \\
&= \frac{12}{3.0} &&\text{divide} \\
&= \mathbf{4.0 \text{ m/s}}
\end{aligned}$$

$k = 3.0$ rad/m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac{2\pi}{k} &&\text{put k in} \\
&= \frac{2\pi}{3.0} &&\text{multiply on top} \\
&= \frac{6.283}{3.0} &&\text{divide} \\
&= \mathbf{2.09 \text{ m}}
\end{aligned}$$

Two marks each (4 marks). There is a plus, so it goes to the **left** (1 mark).

**Revise:** [[physics/16-waves|Waves]].

</details>

### (b) Radar and a doctor's scan
<!-- q: open id="bfe956aa" marks="7" -->

(i) Which speed carries the energy of a wave: the phase or the group velocity? What is the other one the speed of? (ii) A police radar uses $2.4 \times 10^{10}$ Hz. By how much does the echo from a car that comes at 25 m/s differ? (iii) A doctor's scanner gets an echo after $8.0 \times 10^{-5}$ s. Sound travels at 1500 m/s in the body. How deep is the organ? (7 marks)

<details><summary>Solution</summary>

**(i)** The **group** velocity (1 mark). The phase velocity is the speed of **one crest** (1 mark).

**(ii)** $v_{\text{car}} = 25$ m/s, $c = 3.0 \times 10^8$ m/s, $f = 2.4 \times 10^{10}$ Hz, $\Delta f = ?$.

$$\begin{aligned}
\Delta f &= \frac{2v_{\text{car}}}{c}\,f &&\text{put the values in} \\
&= \frac{2 \times 25}{3.0 \times 10^8} \times 2.4 \times 10^{10} &&\text{multiply 2 by 25} \\
&= \frac{50}{3.0 \times 10^8} \times 2.4 \times 10^{10} &&\text{divide} \\
&= 1.667 \times 10^{-7} \times 2.4 \times 10^{10} &&\text{multiply} \\
&= \mathbf{4000 \text{ Hz}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $v = 1500$ m/s, $t = 8.0 \times 10^{-5}$ s, $d = ?$.

$$\begin{aligned}
d &= \frac{vt}{2} &&\text{put the values in} \\
&= \frac{1500 \times 8.0 \times 10^{-5}}{2} &&\text{multiply on top} \\
&= \frac{0.12}{2} &&\text{divide} \\
&= \mathbf{0.060 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]].

</details>

## Question 5

### (a) Rice on a sieve
<!-- q: open id="7d9abe95" marks="7" -->

(i) Where in a swing is the acceleration of a body in SHM greatest, and where is its speed greatest? (ii) Rice lies on a flat sieve that moves up and down in SHM with an amplitude of 0.020 m. At which frequency does the rice begin to leave the sieve? (7 marks)

<details><summary>Solution</summary>

**(i)** The acceleration at the **ends** (1 mark), the speed at the **centre** (1 mark).

**(ii)** At the top only gravity can pull the rice down, so it leaves when $\omega^2A$ reaches $g$ (1 mark).

$g = 9.8$ m/s², $A = 0.020$ m, $\omega = ?$.

$$\begin{aligned}
\omega^2A &= g &&\text{divide both sides by A} \\
\omega^2 &= \frac gA &&\text{put the values in} \\
&= \frac{9.8}{0.020} &&\text{divide} \\
&= 490 &&\text{take the square root of both sides} \\
\omega &= 22.1 \text{ rad/s}
\end{aligned}$$

$\omega = 22.1$ rad/s, $f = ?$.

$$\begin{aligned}
f &= \frac{\omega}{2\pi} &&\text{put ω in} \\
&= \frac{22.1}{2\pi} &&\text{multiply below} \\
&= \frac{22.1}{6.283} &&\text{divide} \\
&= \mathbf{3.52 \text{ Hz}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

### (b) From glass into water
<!-- q: open id="bd129d72" marks="8" -->

(i) Give the two conditions for total internal reflection. (ii) Find the critical angle for light that goes from glass ($n = 1.50$) into water ($n = 1.33$). (iii) Red light has a frequency of $4.3 \times 10^{14}$ Hz. Find its wavelength in air. (8 marks)

<details><summary>Solution</summary>

**(i)** The light goes from the **denser** into the less dense medium (1 mark), at **more than the critical angle** (1 mark).

**(ii)** At the critical angle the ray in the water lies at 90°.

$n_2 = 1.33$, $n_1 = 1.50$, $C = ?$.

$$\begin{aligned}
n_1\sin C &= n_2\sin 90° &&\text{sin 90° is 1} \\
n_1\sin C &= n_2 &&\text{divide both sides by n₁} \\
\sin C &= \frac{n_2}{n_1} &&\text{put the values in} \\
&= \frac{1.33}{1.50} &&\text{divide} \\
&= 0.887 &&\text{take the inverse sine} \\
C &= \mathbf{62.5°}
\end{aligned}$$

This earns (3 marks).

**(iii)** $c = 3.0 \times 10^8$ m/s, $f = 4.3 \times 10^{14}$ Hz, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac cf &&\text{put the values in} \\
&= \frac{3.0 \times 10^8}{4.3 \times 10^{14}} &&\text{divide} \\
&= \mathbf{6.98 \times 10^{-7} \text{ m}}
\end{aligned}$$

This earns (3 marks). That is 698 nm.

**Revise:** [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

</details>

## Question 6

### (a) Where should you sit?
<!-- q: open id="113bdd90" marks="8" -->

(i) What is diffraction, and when is it strongest? (ii) Two speakers play 425 Hz in step. A seat is 2.0 m from one and 5.2 m from the other. Is it a loud or a quiet seat? (iii) At one place the two waves have amplitudes of 5.0 and 3.0 units. What are the greatest and the smallest amplitudes that they can make together? Where does the energy go when they cancel? (8 marks)

<details><summary>Solution</summary>

**(i)** The **spreading** of a wave through a gap or round an edge (1 mark), strongest when the gap is about **one wavelength** wide (1 mark).

**(ii)** $v = 340$ m/s, $f = 425$ Hz, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac vf &&\text{put the values in} \\
&= \frac{340}{425} &&\text{divide} \\
&= 0.80 \text{ m}
\end{aligned}$$

This earns (1 mark).

path difference $= 5.2 - 2.0$ m, $\lambda = 0.80$ m, $\text{number of waves} = ?$.

$$\begin{aligned}
\text{number of waves} &= \frac{\text{path difference}}{\lambda} &&\text{put the values in} \\
&= \frac{5.2 - 2.0}{0.80} &&\text{subtract on top} \\
&= \frac{3.2}{0.80} &&\text{divide} \\
&= \mathbf{4.0}
\end{aligned}$$

This earns (1 mark). It is a whole number: **loud** (1 mark).

**(iii)** The greatest is **8.0** and the smallest **2.0** (2 marks). The energy goes to the **loud places** (1 mark).

**Revise:** [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].

</details>

### (b) Grandma's glasses
<!-- q: open id="08574ba5" marks="7" -->

(i) What is accommodation? What is long sight? (ii) Grandma can't see clearly nearer than 75 cm. Find the focal length and the power of the lens that lets her read at 25 cm. (7 marks)

<details><summary>Solution</summary>

**(i)** The change of the eye's lens for **near and far** things (1 mark). In long sight **near things are blurred** (1 mark), because the image would fall **behind** the retina (1 mark).

**(ii)** The book at $u = 25$ cm must seem to stand at $v = -75$ cm.

$u = 25$ cm, $v = -75$ cm, $f = ?$.

$$\begin{aligned}
\frac1f &= \frac1u + \frac1v &&\text{put the values in} \\
&= \frac{1}{25} - \frac{1}{75} &&\text{subtract} \\
&= \frac{2}{75} &&\text{turn both sides over} \\
f &= \mathbf{37.5 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

$f = 0.375$ m, $P = ?$.

$$\begin{aligned}
P &= \frac1f &&\text{put the values in} \\
&= \frac{1}{0.375} &&\text{divide} \\
&= \mathbf{2.67 \text{ D}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

## About this mock exam

We hold no past paper for PHS 122, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/waves_104_mocks.py`.
