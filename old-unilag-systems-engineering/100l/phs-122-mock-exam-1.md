---
id: 8b17ca12-989f-4d15-9512-fe1ecb4f9252
kind: exam
minutes: 120
choose: 4
---

# PHS 122 Mock Exam 1

This mock covers all of PHS 122: simple harmonic motion; damping, resonance and transients; coupled oscillators and normal modes; waves, superposition, interference, diffraction and polarisation; the wave equation; phase and group velocity, echoes, beats and the Doppler effect; sound; light, reflection and refraction; lenses and optical instruments; and wave optics. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator, set to **radians** for $\cos\omega t$ and to **degrees** for angles of light.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², speed of sound in air 340 m/s (unless you must work it out), $c = 3.0 \times 10^8$ m/s, Planck's constant $h = 6.63 \times 10^{-34}$ J s, $R = 8.31$ J/mol K, 0 °C = 273 K, $I_0 = 1.0 \times 10^{-12}$ W/m², near point of the eye 25 cm.

## Question 1

### (a) Two waves and a bat
<!-- q: open id="d5f9386d" marks="8" -->

(i) What is dispersion? Name one kind of wave that shows it and one that doesn't. (ii) One wave has $\omega = 30$ rad/s and $k = 6.0$ rad/m, and another has $\omega = 33$ and $k = 7.0$. Find the phase velocity of each, and the group velocity. (iii) A bat hears its own echo from a wall after 0.040 s. How far away is the wall? (8 marks)

<details><summary>Solution</summary>

**(i)** Waves of different wavelengths travel at **different speeds** (1 mark). Water waves (or light in glass) show it, and sound in air doesn't (1 mark).

**(ii)** $\omega = 30$ rad/s, $k = 6.0$ rad/m, $v_p = ?$.

$$\begin{aligned}
v_p &= \frac\omega k &&\text{put the first wave in} \\
&= \frac{30}{6.0} &&\text{divide} \\
&= \mathbf{5.0 \text{ m/s}}
\end{aligned}$$

$\omega = 33$ rad/s, $k = 7.0$ rad/m, $v_p = ?$.

$$\begin{aligned}
v_p &= \frac\omega k &&\text{put the second wave in} \\
&= \frac{33}{7.0} &&\text{divide} \\
&= \mathbf{4.71 \text{ m/s}}
\end{aligned}$$

$\omega$ goes from 30 to 33 rad/s, $k$ goes from 6.0 to 7.0 rad/m, $v_g = ?$.

$$\begin{aligned}
v_g &= \frac{\Delta\omega}{\Delta k} &&\text{put the differences in} \\
&= \frac{33 - 30}{7.0 - 6.0} &&\text{subtract on top} \\
&= \frac{3}{7.0 - 6.0} &&\text{subtract below} \\
&= \frac{3}{1} &&\text{divide} \\
&= \mathbf{3.0 \text{ m/s}}
\end{aligned}$$

This earns (4 marks): one for each phase velocity and two for the group.

**(iii)** $v = 340$ m/s, $t = 0.040$ s, $d = ?$.

$$\begin{aligned}
d &= \frac{vt}{2} &&\text{put the values in} \\
&= \frac{340 \times 0.040}{2} &&\text{multiply on top} \\
&= \frac{13.6}{2} &&\text{divide} \\
&= \mathbf{6.8 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]].

</details>

### (b) A stamp under a glass
<!-- q: open id="eac6a9cd" marks="7" -->

(i) Describe the three rays that you can use to find the image of a converging lens. (ii) A stamp is 10 cm from a converging lens with $f = 15$ cm. Find the image, its magnification and its kind. (7 marks)

<details><summary>Solution</summary>

**(i)** A ray **parallel** to the axis goes through the far focus (1 mark). A ray through the **centre** goes straight on (1 mark). A ray through the **near focus** comes out parallel (1 mark).

**(ii)** $f = 15$ cm, $u = 10$ cm, $v = ?$.

$$\begin{aligned}
\frac1v &= \frac1f - \frac1u &&\text{put the values in} \\
&= \frac{1}{15} - \frac{1}{10} &&\text{subtract} \\
&= -\frac{1}{30} &&\text{turn both sides over} \\
v &= \mathbf{-30 \text{ cm}}
\end{aligned}$$

This earns (2 marks). Leave out the minus sign for the size.

$v = 30$ cm, $u = 10$ cm, $m = ?$.

$$\begin{aligned}
m &= \frac vu &&\text{put the values in} \\
&= \frac{30}{10} &&\text{divide} \\
&= \mathbf{3}
\end{aligned}$$

This earns (1 mark). It is **virtual** and upright (1 mark).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

## Question 2

### (a) A block at a given time
<!-- q: open id="3874ecc2" marks="7" -->

(i) What are the amplitude, the period and the frequency of a vibration? (ii) A block moves as $x = 0.20\cos 5.0t$, in metres and seconds. Where is it at $t = 0.40$ s, and how fast does it move? (7 marks)

<details><summary>Solution</summary>

**(i)** Amplitude: the **greatest distance** from the centre. Period: the **time** for one complete swing. Frequency: the **number of swings** in one second (3 marks).

**(ii)** $\omega = 5.0$ rad/s, $t = 0.40$ s, $\omega t = ?$.

$$\begin{aligned}
\omega t &= \omega \times t &&\text{put the values in} \\
&= 5.0 \times 0.40 &&\text{multiply} \\
&= 2.0 \text{ rad}
\end{aligned}$$

$A = 0.20$ m, $\omega = 5.0$ rad/s, $t = 0.40$ s, $x = ?$.

$$\begin{aligned}
x &= A\cos\omega t &&\text{put the values in} \\
&= 0.20 \cos(5.0 \times 0.40) &&\text{multiply 5.0 by 0.40} \\
&= 0.20 \cos(2) &&\text{find cos 2} \\
&= 0.20 \times (-0.4161) &&\text{multiply} \\
&= \mathbf{-0.083 \text{ m}}
\end{aligned}$$

$A = 0.20$ m, $\omega = 5.0$ rad/s, $t = 0.40$ s, $v = ?$.

$$\begin{aligned}
v &= -A\omega\sin\omega t &&\text{put the values in} \\
&= -0.20 \times 5.0 \sin(5.0 \times 0.40) &&\text{multiply 5.0 by 0.40} \\
&= -0.20 \times 5.0 \sin(2) &&\text{find sin 2} \\
&= -0.20 \times 5.0 \times 0.9093 &&\text{multiply 0.20 by 5.0} \\
&= -1 \times 0.9093 &&\text{multiply} \\
&= \mathbf{-0.909 \text{ m/s}}
\end{aligned}$$

Two marks each (4 marks). It is on the other side of the centre, and still going away from it.

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

### (b) What colour is the laser?
<!-- q: open id="19b8d607" marks="8" -->

(i) What are coherent sources? Why do two lamps not make fringes? (ii) Laser light goes through two slits 0.35 mm apart. On a screen 1.0 m away, eight fringe spacings take 14.4 mm. Find the wavelength. (8 marks)

<details><summary>Solution</summary>

**(i)** Sources with the same frequency and a **constant phase difference** (1 mark). Lamps give light in short bursts, so their phase difference **changes all the time** (1 mark), and the pattern moves too quickly to see (1 mark).

**(ii)** $\text{whole distance} = 14.4$ mm, $\text{gaps} = 8$, $y = ?$.

$$\begin{aligned}
y &= \frac{\text{whole distance}}{\text{gaps}} &&\text{put the values in} \\
&= \frac{14.4}{8} &&\text{divide} \\
&= 1.8 \text{ mm}
\end{aligned}$$

This earns (1 mark).

$y = 1.8 \times 10^{-3}$ m, $d = 0.35 \times 10^{-3}$ m, $D = 1.0$ m, $\lambda = ?$.

$$\begin{aligned}
y &= \frac{\lambda D}{d} &&\text{multiply both sides by d} \\
yd &= \lambda D &&\text{divide both sides by D} \\
\lambda &= \frac{yd}{D} &&\text{put the values in, in metres} \\
&= \frac{1.8 \times 10^{-3} \times 0.35 \times 10^{-3}}{1.0} &&\text{multiply on top} \\
&= \frac{6.3 \times 10^{-7}}{1.0} &&\text{divide} \\
&= \mathbf{6.3 \times 10^{-7} \text{ m}}
\end{aligned}$$

This earns (4 marks). That is 630 nm, red.

**Revise:** [[physics/23-wave-optics|Wave Optics]].

</details>

## Question 3

### (a) Two waves that are partly in step
<!-- q: open id="4b282c5c" marks="7" -->

(i) When is interference constructive, and when is it destructive? Use the path difference. (ii) Two waves of amplitude 6.0 cm have a phase difference of 60°. Find the amplitude of their sum. (iii) Which phase difference would make them cancel? Explain. (7 marks)

<details><summary>Solution</summary>

**(i)** Constructive when it is $n\lambda$ (1 mark), destructive when it is $(n + \frac12)\lambda$ (1 mark).

**(ii)** $A = 6.0$ cm, $\phi = 60°$, $A_R = ?$.

$$\begin{aligned}
A_R &= 2A\cos\frac\phi2 &&\text{put the values in} \\
&= 2 \times 6.0 \cos\left(\frac{60°}{2}\right) &&\text{divide 60° by 2} \\
&= 2 \times 6.0 \cos 30° &&\text{find cos 30°} \\
&= 2 \times 6.0 \times 0.8660 &&\text{multiply 2 by 6.0} \\
&= 12 \times 0.8660 &&\text{multiply} \\
&= \mathbf{10.4 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

**(iii)** **180°** (1 mark). Then each crest meets a trough, and $\cos 90° = 0$ (1 mark).

**Revise:** [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].

</details>

### (b) A danfo and a pothole
<!-- q: open id="23d4eb1c" marks="8" -->

(i) What are the transient and the steady state of a driven mass? (ii) One corner of a danfo carries 300 kg on a spring with $k = 30\,000$ N/m. Find its natural frequency in rad/s, and the damping constant that makes it critical. (iii) How does it behave when the shock absorber is worn out? (8 marks)

<details><summary>Solution</summary>

**(i)** The transient is the body's **own** swing just after the start, and it **dies away** (2 marks). The steady state is the swing that **stays**, at the driver's frequency (1 mark).

**(ii)** $k = 30\,000$ N/m, $m = 300$ kg, $\omega_0 = ?$.

$$\begin{aligned}
\omega_0 &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{30\,000}{300}} &&\text{divide} \\
&= \sqrt{100} &&\text{take the square root} \\
&= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

$m = 300$ kg, $\omega_0 = 10$ rad/s, $b = ?$.

$$\begin{aligned}
b &= 2m\omega_0 &&\text{put the values in} \\
&= 2 \times 300 \times 10 &&\text{multiply 2 by 300} \\
&= 600 \times 10 &&\text{multiply} \\
&= \mathbf{6000 \text{ kg/s}}
\end{aligned}$$

Two marks each (4 marks).

**(iii)** The damping is light, so it **bounces** several times after each pothole (1 mark).

**Revise:** [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

</details>

## Question 4

### (a) A leaf and a radio
<!-- q: open id="ba9a28b3" marks="7" -->

(i) A leaf floats on a pond, and a wave passes under it. What does the leaf do, and what does this show? (ii) Find the wavelength of a radio station at 1.5 MHz. (iii) A wave has a wavelength of 0.40 m and a frequency of 5.0 Hz. Find its speed and its wave number. (7 marks)

<details><summary>Solution</summary>

**(i)** It bobs up and down and **stays in its place** (1 mark). So the wave carries **energy, not matter** (1 mark).

**(ii)** $v = 3.0 \times 10^8$ m/s, $f = 1.5 \times 10^6$ Hz, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac vf &&\text{put the values in} \\
&= \frac{3.0 \times 10^8}{1.5 \times 10^6} &&\text{divide} \\
&= \mathbf{200 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $f = 5.0$ Hz, $\lambda = 0.40$ m, $v = ?$.

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 5.0 \times 0.40 &&\text{multiply} \\
&= \mathbf{2.0 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

$\lambda = 0.40$ m, $k = ?$.

$$\begin{aligned}
k &= \frac{2\pi}{\lambda} &&\text{put λ in} \\
&= \frac{2\pi}{0.40} &&\text{multiply on top} \\
&= \frac{6.283}{0.40} &&\text{divide} \\
&= \mathbf{15.7 \text{ rad/m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/16-waves|Waves]].

</details>

### (b) A mix of two modes
<!-- q: open id="42b6b469" marks="8" -->

(i) What is a normal mode? (ii) Two equal coupled blocks start from rest at $x_1 = 6.0$ cm and $x_2 = 2.0$ cm. How much of each mode is there? (iii) The normal frequencies are 2.0 and 3.0 rad/s. Where is block 1 after 1.0 s? (8 marks)

<details><summary>Solution</summary>

**(i)** A motion in which all parts vibrate at the **same frequency** and pass the middle **together** (2 marks).

**(ii)** $x_1 = 6.0$ cm, $x_2 = 2.0$ cm, $p = ?$.

$$\begin{aligned}
p &= \frac{x_1 + x_2}{2} &&\text{put the values in} \\
&= \frac{6.0 + 2.0}{2} &&\text{add on top} \\
&= \frac{8}{2} &&\text{divide} \\
&= \mathbf{4.0 \text{ cm}}
\end{aligned}$$

$x_1 = 6.0$ cm, $x_2 = 2.0$ cm, $q = ?$.

$$\begin{aligned}
q &= \frac{x_1 - x_2}{2} &&\text{put the values in} \\
&= \frac{6.0 - 2.0}{2} &&\text{subtract on top} \\
&= \frac{4}{2} &&\text{divide} \\
&= \mathbf{2.0 \text{ cm}}
\end{aligned}$$

This earns (3 marks): 4.0 cm of "together" and 2.0 cm of "against".

**(iii)** $p = 4.0$ cm, $q = 2.0$ cm, $\omega_1 = 4.0$ rad/s, $\omega_2 = 6.0$ rad/s, $t = 0.50$ s, $x_1 = ?$.

$$\begin{aligned}
x_1 &= p\cos\omega_1t + q\cos\omega_2t &&\text{put the values in} \\
&= 4.0 \cos(4.0 \times 0.50) + 2.0 \cos(6.0 \times 0.50) &&\text{multiply 4.0 by 0.50} \\
&= 4.0 \cos(2) + 2.0 \cos(6.0 \times 0.50) &&\text{find cos 2} \\
&= 4.0 \times (-0.4161) + 2.0 \cos(6.0 \times 0.50) &&\text{multiply 4.0 by -0.4161} \\
&= -1.6644 + 2.0 \cos(6.0 \times 0.50) &&\text{multiply 6.0 by 0.50} \\
&= -1.6644 + 2.0 \cos(3) &&\text{find cos 3} \\
&= -1.6644 + 2.0 \times (-0.9900) &&\text{multiply} \\
&= -1.6644 + (-1.98) &&\text{add} \\
&= \mathbf{-3.64 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/15-coupled-oscillators-and-normal-modes|Coupled Oscillators and Normal Modes]].

</details>

## Question 5

### (a) A flute at body heat
<!-- q: open id="a2e52d64" marks="8" -->

(i) Write a formula for the speed of sound in a gas. Which of these change it: the pressure, the temperature, the kind of gas? (ii) Find the speed of sound in the 37 °C air inside a flute ($\gamma = 1.40$, $M = 0.029$ kg/mol). (iii) The flute is open at both ends and 0.60 m long. Find its fundamental with that speed. (8 marks)

<details><summary>Solution</summary>

**(i)** $v = \sqrt{\dfrac{\gamma RT}{M}}$ (1 mark). The **temperature** and the **kind of gas** change it (1 mark), and the pressure doesn't (1 mark).

**(ii)** $\gamma = 1.40$, $R = 8.31$ J/mol K, $T = 310$ K, $M = 0.029$ kg/mol, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac{\gamma RT}{M}} &&\text{put the values in, with T = 310 K} \\
&= \sqrt{\frac{1.40 \times 8.31 \times 310}{0.029}} &&\text{multiply 1.40 by 8.31} \\
&= \sqrt{\frac{11.634 \times 310}{0.029}} &&\text{multiply 11.634 by 310} \\
&= \sqrt{\frac{3606.54}{0.029}} &&\text{divide} \\
&= \sqrt{124\,400} &&\text{take the square root} \\
&= \mathbf{353 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $v = 353$ m/s, $L = 0.60$ m, $f_1 = ?$.

$$\begin{aligned}
f_1 &= \frac{v}{2L} &&\text{put the values in} \\
&= \frac{353}{2 \times 0.60} &&\text{multiply below} \\
&= \frac{353}{1.2} &&\text{divide} \\
&= \mathbf{294 \text{ Hz}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/20-sound|Sound]].

</details>

### (b) A mirror for shaving
<!-- q: open id="1628436d" marks="7" -->

(i) Give one use of a concave mirror and one of a convex mirror. (ii) An object is 20 cm in front of a concave mirror with $f = 12$ cm. Find the place, the size and the kind of the image. (7 marks)

<details><summary>Solution</summary>

**(i)** Concave: a shaving mirror, or a torch (1 mark). Convex: the side mirror of a car, because it shows a **wide view** (1 mark).

**(ii)** $f = 12$ cm, $u = 20$ cm, $v = ?$.

$$\begin{aligned}
\frac1v &= \frac1f - \frac1u &&\text{put the values in} \\
&= \frac{1}{12} - \frac{1}{20} &&\text{subtract} \\
&= \frac{1}{30} &&\text{turn both sides over} \\
v &= \mathbf{30 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

$v = 30$ cm, $u = 20$ cm, $m = ?$.

$$\begin{aligned}
m &= \frac vu &&\text{put the values in} \\
&= \frac{30}{20} &&\text{divide} \\
&= \mathbf{1.5}
\end{aligned}$$

This earns (1 mark). It is **real** and upside down (1 mark).

**Revise:** [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

</details>

## Question 6

### (a) A sound in a hall
<!-- q: open id="40389d58" marks="8" -->

(i) Write the wave equation for a drum skin, and say why it needs two place derivatives. (ii) A sound is $p = 3\sin(x + 2y + 2z - 1020t)$, in pascals, metres and seconds. Find its wave number, its speed and its frequency. (iii) Find its wavelength. (8 marks)

<details><summary>Solution</summary>

**(i)** $\dfrac{\partial^2z}{\partial x^2} + \dfrac{\partial^2z}{\partial y^2} = \dfrac1{v^2}\dfrac{\partial^2z}{\partial t^2}$ (1 mark). A skin can bend in **two directions** (1 mark).

**(ii)** $k_x = 1$ rad/m, $k_y = 2$ rad/m, $k_z = 2$ rad/m, $k = ?$.

$$\begin{aligned}
k &= \sqrt{k_x^2 + k_y^2 + k_z^2} &&\text{put the values in} \\
&= \sqrt{1^{2} + 2^{2} + 2^{2}} &&\text{square 1} \\
&= \sqrt{1 + 2^{2} + 2^{2}} &&\text{square 2} \\
&= \sqrt{1 + 4 + 2^{2}} &&\text{square 2} \\
&= \sqrt{1 + 4 + 4} &&\text{add 4 under the root} \\
&= \sqrt{5 + 4} &&\text{add under the root} \\
&= \sqrt{9} &&\text{take the square root} \\
&= \mathbf{3.0 \text{ rad/m}}
\end{aligned}$$

$\omega = 1020$ rad/s, $k = 3.0$ rad/m, $v = ?$.

$$\begin{aligned}
v &= \frac\omega k &&\text{put the values in} \\
&= \frac{1020}{3.0} &&\text{divide} \\
&= \mathbf{340 \text{ m/s}}
\end{aligned}$$

$\omega = 1020$ rad/s, $f = ?$.

$$\begin{aligned}
f &= \frac{\omega}{2\pi} &&\text{put ω in} \\
&= \frac{1020}{2\pi} &&\text{multiply below} \\
&= \frac{1020}{6.283} &&\text{divide} \\
&= \mathbf{162 \text{ Hz}}
\end{aligned}$$

This earns (4 marks): two for $k$, and one for each of the others.

**(iii)** $k = 3.0$ rad/m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac{2\pi}{k} &&\text{put k in} \\
&= \frac{2\pi}{3.0} &&\text{multiply on top} \\
&= \frac{6.283}{3.0} &&\text{divide} \\
&= \mathbf{2.09 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/18-the-wave-equation|The Wave Equation]].

</details>

### (b) Two pairs of sunglasses
<!-- q: open id="6f054497" marks="7" -->

(i) What is polarisation, and why can't sound be polarised? (ii) Ordinary light of 16 W/m² goes through two polaroids that are 30° apart. What comes out? (iii) At which angle does nothing come out? Why? (7 marks)

![Light of 16 W/m² meets a first polaroid, and then a second one that is turned by 30 degrees.](../../physics/images/p122-1-polaroids.svg)

<details><summary>Solution</summary>

**(i)** Limiting a transverse wave to vibrations in **one direction** (2 marks). Sound is **longitudinal**, so it has no sideways direction to choose (1 mark).

**(ii)** The first polaroid leaves 8.0 W/m² (1 mark).

$I_0 = 8.0$ W/m², $\theta = 30°$, $I = ?$.

$$\begin{aligned}
I &= I_0\cos^2\theta &&\text{put the values in} \\
&= 8.0 \times (\cos 30°)^{2} &&\text{find cos 30°} \\
&= 8.0 \times 0.8660^{2} &&\text{square 0.8660} \\
&= 8.0 \times 0.749956 &&\text{multiply} \\
&= \mathbf{6.0 \text{ W/m}^2}
\end{aligned}$$

This earns (1 mark).

**(iii)** **90°** (1 mark): the light that is left shakes in exactly the direction that the second one stops, and $\cos 90° = 0$ (1 mark).

**Revise:** [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].

</details>

## About this mock exam

We hold no past paper for PHS 122, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/waves_104_mocks.py`.
