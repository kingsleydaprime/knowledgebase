---
id: b46cfbf4-9815-454c-997e-82767a0e2d48
kind: exam
minutes: 120
choose: 4
---

# LAG-PHY 104 Mock Exam 1

This mock covers all of LAG-PHY 104: simple harmonic motion; damping, resonance and transients; coupled oscillators and normal modes; waves, superposition, interference, diffraction and polarisation; the wave equation; phase and group velocity, echoes, beats and the Doppler effect; sound; light, reflection and refraction; lenses and optical instruments; and wave optics. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator, set to **radians** for $\cos\omega t$ and to **degrees** for angles of light.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², speed of sound in air 340 m/s (unless you must work it out), $c = 3.0 \times 10^8$ m/s, Planck's constant $h = 6.63 \times 10^{-34}$ J s, $R = 8.31$ J/mol K, 0 °C = 273 K, $I_0 = 1.0 \times 10^{-12}$ W/m², near point of the eye 25 cm.

## Question 1

### (a) A body that goes to and fro
<!-- q: open id="7221d934" marks="7" -->

(i) Define simple harmonic motion. (ii) A body moves in SHM with an amplitude of 0.12 m and a period of $0.50\pi$ s. Find its greatest speed, and its speed 0.072 m from the centre. (7 marks)

<details><summary>Solution</summary>

**(i)** Motion in which the acceleration is **proportional to the distance from a fixed point** and always **points towards that point** (2 marks).

**(ii)** $T = 0.50\pi$ s, $\omega = ?$.

$$\begin{aligned}
\omega &= \frac{2\pi}{T} &&\text{put the period in} \\
&= \frac{2\pi}{0.50\pi} &&\text{cancel π} \\
&= \frac{2}{0.50} &&\text{divide} \\
&= 4.0 \text{ rad/s}
\end{aligned}$$

$\omega = 4.0$ rad/s, $A = 0.12$ m, $v_{\text{max}} = ?$.

$$\begin{aligned}
v_{\text{max}} &= \omega A &&\text{put the values in} \\
&= 4.0 \times 0.12 &&\text{multiply} \\
&= \mathbf{0.48 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$A = 0.12$ m, $x = 0.072$ m, $\omega = 4.0$ rad/s, $v = ?$.

$$\begin{aligned}
v^2 &= \omega^2(A^2 - x^2) &&\text{put the values in} \\
&= 4.0^2 \times (0.12^2 - 0.072^2) &&\text{square 4.0} \\
&= 16 \times (0.12^2 - 0.072^2) &&\text{square 0.12} \\
&= 16 \times (0.0144 - 0.072^2) &&\text{square 0.072} \\
&= 16 \times (0.0144 - 0.00518) &&\text{subtract in the bracket} \\
&= 16 \times 0.00922 &&\text{multiply} \\
&= 0.1475 &&\text{take the square root of both sides} \\
v &= \mathbf{0.384 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

### (b) A pendulum in a quiet room
<!-- q: open id="5939a982" marks="8" -->

(i) What is damping? Describe light, critical and heavy damping, in one line each. (ii) The amplitude of a pendulum falls from 10 cm to 5.0 cm in 14 s. Find its damping rate $\gamma$. (iii) What is the amplitude after 28 s? (8 marks)

<details><summary>Solution</summary>

**(i)** The loss of energy from a vibrating body by friction or drag (1 mark). **Light:** it swings, and the swings get smaller. **Critical:** it comes back as fast as possible without swinging. **Heavy:** it creeps back slowly (3 marks).

**(ii)** $A_0 = 10$ cm, $A = 5.0$ cm, $t = 14$ s, $\gamma = ?$.

$$\begin{aligned}
A &= A_0e^{-\gamma t} &&\text{divide both sides by A₀} \\
\frac{A}{A_0} &= e^{-\gamma t} &&\text{take ln of both sides} \\
\ln\frac{A}{A_0} &= -\gamma t &&\text{divide both sides by −t} \\
\gamma &= -\frac{\ln(A/A_0)}{t} &&\text{put the values in} \\
&= -\frac{\ln(5.0/10)}{14} &&\text{divide 5.0 by 10} \\
&= -\frac{\ln 0.50}{14} &&\text{take ln} \\
&= \frac{0.693}{14} &&\text{divide} \\
&= \mathbf{0.0495 \text{ 1/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** Another 14 s halves it again: **2.5 cm** (1 mark).

**Revise:** [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

</details>

## Question 2

### (a) Two blocks and three springs
<!-- q: open id="c7195299" marks="8" -->

(i) What is a normal mode? (ii) Two 0.25 kg blocks are joined to walls by springs of 16 N/m and to each other by a spring of 4.5 N/m. Find the two normal frequencies in rad/s. (iii) Only one block is pulled and let go. After how long has all the energy crossed over to the other? (8 marks)

![Two blocks of 0.25 kg between two walls, with springs of 16, 4.5 and 16 N/m.](../../physics/images/p104-1-blocks.svg)

<details><summary>Solution</summary>

**(i)** A motion in which all parts of the system vibrate at the **same frequency** and pass through the middle **at the same time** (2 marks).

**(ii)** $k = 16$ N/m, $m = 0.25$ kg, $\omega_1 = ?$.

$$\begin{aligned}
\omega_1^2 &= \frac km &&\text{put the values in} \\
&= \frac{16}{0.25} &&\text{divide} \\
&= 64 &&\text{take the square root of both sides} \\
\omega_1 &= \mathbf{8.0 \text{ rad/s}}
\end{aligned}$$

$k = 16$ N/m, $k_c = 4.5$ N/m, $m = 0.25$ kg, $\omega_2 = ?$.

$$\begin{aligned}
\omega_2^2 &= \frac{k + 2k_c}{m} &&\text{put the values in} \\
&= \frac{16 + 2 \times 4.5}{0.25} &&\text{multiply 2 by 4.5} \\
&= \frac{16 + 9.0}{0.25} &&\text{add on top} \\
&= \frac{25}{0.25} &&\text{divide} \\
&= 100 &&\text{take the square root of both sides} \\
\omega_2 &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

Two marks each (4 marks).

**(iii)** $\omega_1 = 8.0$ rad/s, $\omega_2 = 10$ rad/s, $t = ?$.

$$\begin{aligned}
t &= \frac{\pi}{\omega_2 - \omega_1} &&\text{put the values in} \\
&= \frac{\pi}{10 - 8.0} &&\text{subtract below} \\
&= \frac{\pi}{2} &&\text{divide} \\
&= \mathbf{1.57 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/15-coupled-oscillators-and-normal-modes|Coupled Oscillators and Normal Modes]].

</details>

### (b) Read the wave
<!-- q: open id="04e73b51" marks="7" -->

(i) What is the difference between a transverse and a longitudinal wave? Give one example of each. (ii) A wave is $y = 0.030\sin(50t - 2.5x)$, in metres and seconds. Find its amplitude, wavelength and speed, and say which way it goes. (7 marks)

<details><summary>Solution</summary>

**(i)** In a transverse wave the particles vibrate **at right angles** to the way the wave travels (1 mark), and in a longitudinal one **along** it (1 mark). Light or a rope; sound (1 mark).

**(ii)** The amplitude is **0.030 m** (1 mark).

$k = 2.5$ rad/m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac{2\pi}{k} &&\text{put k = 2.5 in} \\
&= \frac{2\pi}{2.5} &&\text{multiply on top} \\
&= \frac{6.283}{2.5} &&\text{divide} \\
&= \mathbf{2.51 \text{ m}}
\end{aligned}$$

$\omega = 50$ rad/s, $k = 2.5$ rad/m, $v = ?$.

$$\begin{aligned}
v &= \frac\omega k &&\text{put the values in} \\
&= \frac{50}{2.5} &&\text{divide} \\
&= \mathbf{20 \text{ m/s}}
\end{aligned}$$

One mark each (2 marks). There is a minus, so it goes to the **right** (1 mark).

**Revise:** [[physics/16-waves|Waves]].

</details>

## Question 3

### (a) A guitar string
<!-- q: open id="23700d7c" marks="8" -->

(i) State the principle of superposition, and say what coherent sources are. (ii) A string 0.60 m long has a mass of 1.5 g and a tension of 90 N. Find its fundamental and its second harmonic. (8 marks)

<details><summary>Solution</summary>

**(i)** Where waves meet, the displacement is the **sum** of the displacements of the single waves (2 marks). Coherent sources have the same frequency and a **phase difference that doesn't change** (1 mark).

**(ii)** $m = 0.0015$ kg, $L = 0.60$ m, $\mu = ?$.

$$\begin{aligned}
\mu &= \frac mL &&\text{put the values in} \\
&= \frac{0.0015}{0.60} &&\text{divide} \\
&= 0.0025 \text{ kg/m}
\end{aligned}$$

This earns (1 mark).

$T = 90$ N, $\mu = 0.0025$ kg/m, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac T\mu} &&\text{put the values in} \\
&= \sqrt{\frac{90}{0.0025}} &&\text{divide} \\
&= \sqrt{36\,000} &&\text{take the square root} \\
&= 190 \text{ m/s}
\end{aligned}$$

$v = 189.7$ m/s, $L = 0.60$ m, $f_1 = ?$.

$$\begin{aligned}
f_1 &= \frac{v}{2L} &&\text{put the values in} \\
&= \frac{189.7}{2 \times 0.60} &&\text{multiply below} \\
&= \frac{189.7}{1.2} &&\text{divide} \\
&= \mathbf{158 \text{ Hz}}
\end{aligned}$$

This earns (3 marks). The second harmonic is $2f_1 = \mathbf{316}$ **Hz** (1 mark).

**Revise:** [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].

</details>

### (b) Is it a wave?
<!-- q: open id="1fc8af39" marks="7" -->

(i) Write the wave equation in one dimension and in three dimensions. (ii) Show that $y = 0.05\sin(4x - 24t)$ obeys it, and find the speed. (7 marks)

<details><summary>Solution</summary>

**(i)** $\dfrac{\partial^2y}{\partial x^2} = \dfrac1{v^2}\dfrac{\partial^2y}{\partial t^2}$ (1 mark), and $\dfrac{\partial^2p}{\partial x^2} + \dfrac{\partial^2p}{\partial y^2} + \dfrac{\partial^2p}{\partial z^2} = \dfrac1{v^2}\dfrac{\partial^2p}{\partial t^2}$ (1 mark).

**(ii)** Each step with $x$ brings out a 4, and each step with $t$ a $-24$. Two steps turn $\sin$ into $-\sin$.

$\frac{\partial^2y}{\partial x^2} = ?$.

$$\begin{aligned}
y &= 0.05\sin(4x - 24t) &&\text{differentiate twice with x: 4 comes out each time, with a minus} \\
\frac{\partial^2y}{\partial x^2} &= -4^2 \times 0.05\sin(4x - 24t) &&\text{square 4} \\
&= -16 \times 0.05\sin(4x - 24t) &&\text{write y for the rest} \\
&= -16y
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = ?$.

$$\begin{aligned}
y &= 0.05\sin(4x - 24t) &&\text{differentiate twice with t: 24 comes out each time, with a minus} \\
\frac{\partial^2y}{\partial t^2} &= -24^2 \times 0.05\sin(4x - 24t) &&\text{square 24} \\
&= -576 \times 0.05\sin(4x - 24t) &&\text{write y for the rest} \\
&= -576y
\end{aligned}$$

This earns (3 marks).

$\frac{\partial^2y}{\partial t^2} = -576y$, $\frac{\partial^2y}{\partial x^2} = -16y$, $v = ?$.

$$\begin{aligned}
\frac{\partial^2y}{\partial t^2} &= v^2\,\frac{\partial^2y}{\partial x^2} &&\text{divide both sides by the second derivative with x} \\
v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the two results in} \\
&= \frac{-576y}{-16y} &&\text{divide; y cancels} \\
&= 36 &&\text{take the square root of both sides} \\
v &= \mathbf{6.0 \text{ m/s}}
\end{aligned}$$

The ratio is a constant, so it is a wave (2 marks).

**Revise:** [[physics/18-the-wave-equation|The Wave Equation]].

</details>

## Question 4

### (a) Waves on the ocean, and two forks
<!-- q: open id="df256d63" marks="8" -->

(i) Define phase velocity and group velocity. (ii) In deep water $\omega^2 = gk$. Find both velocities for waves of length 40 m. (iii) Forks of 512 Hz and 508 Hz ring together. What do you hear, and why? (8 marks)

<details><summary>Solution</summary>

**(i)** Phase velocity: the speed of **one crest**, $\frac\omega k$. Group velocity: the speed of the **whole group** and its energy, $\frac{d\omega}{dk}$ (2 marks).

**(ii)** $\lambda = 40$ m, $k = ?$.

$$\begin{aligned}
k &= \frac{2\pi}{\lambda} &&\text{put the values in} \\
&= \frac{2 \pi}{40} &&\text{multiply on top} \\
&= \frac{6.283}{40} &&\text{divide} \\
&= 0.157 \text{ rad/m}
\end{aligned}$$

$g = 9.8$ m/s², $k = 0.1571$ rad/m, $v_p = ?$.

$$\begin{aligned}
v_p &= \sqrt{\frac gk} &&\text{put the values in} \\
&= \sqrt{\frac{9.8}{0.1571}} &&\text{divide} \\
&= \sqrt{62.38} &&\text{take the square root} \\
&= \mathbf{7.90 \text{ m/s}}
\end{aligned}$$

$v_p = 7.90$ m/s, $v_g = ?$.

$$\begin{aligned}
v_g &= \frac12\sqrt{\frac gk} &&\text{the root is v_p} \\
&= \frac{v_p}{2} &&\text{put the value in} \\
&= \frac{7.90}{2} &&\text{divide} \\
&= \mathbf{3.95 \text{ m/s}}
\end{aligned}$$

Two marks each (4 marks).

**(iii)** **4** beats each second (1 mark): the waves are in step, then out of step, then in step again, so the sound rises and falls (1 mark).

**Revise:** [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]].

</details>

### (b) Sound in oxygen
<!-- q: open id="4acd61a4" marks="7" -->

(i) Why does sound travel faster in steel than in air? (ii) Find the speed of sound in oxygen at 27 °C ($\gamma = 1.40$, $M = 0.032$ kg/mol). (iii) The pressure of the oxygen is doubled at the same temperature. What happens to the speed? Why? (7 marks)

<details><summary>Solution</summary>

**(i)** Steel is much **stiffer**, so a push is passed on far more quickly (1 mark). It is denser too, but the stiffness wins (1 mark).

**(ii)** $\gamma = 1.40$, $R = 8.31$ J/mol K, $T = 300$ K, $M = 0.032$ kg/mol, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac{\gamma RT}{M}} &&\text{put the values in, with T = 300 K} \\
&= \sqrt{\frac{1.40 \times 8.31 \times 300}{0.032}} &&\text{multiply 1.40 by 8.31} \\
&= \sqrt{\frac{11.634 \times 300}{0.032}} &&\text{multiply 11.634 by 300} \\
&= \sqrt{\frac{3490.2}{0.032}} &&\text{divide} \\
&= \sqrt{109\,100} &&\text{take the square root} \\
&= \mathbf{330 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** **Nothing** (1 mark). The density doubles as well, so $\frac p\rho$ stays the same (1 mark).

**Revise:** [[physics/20-sound|Sound]].

</details>

## Question 5

### (a) Light in a fibre
<!-- q: open id="73d31457" marks="7" -->

(i) State the two laws of refraction. (ii) Give the two conditions for total internal reflection. (iii) Find the critical angle of a fibre of glass with $n = 1.48$, in air. (7 marks)

<details><summary>Solution</summary>

**(i)** $n_1\sin\theta_1 = n_2\sin\theta_2$ (1 mark). The incident ray, the refracted ray and the normal lie in **one plane** (1 mark).

**(ii)** The light goes from a **denser** to a **less dense** medium (1 mark), and its angle is **bigger than the critical angle** (1 mark).

**(iii)** $n = 1.48$, $C = ?$.

$$\begin{aligned}
\sin C &= \frac1n &&\text{put n in} \\
&= \frac{1}{1.48} &&\text{take the inverse sine} \\
C &= \mathbf{42.5°}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

</details>

### (b) A lens and its image
<!-- q: open id="3949a48e" marks="8" -->

(i) What is the difference between a real and a virtual image? (ii) An object stands 18 cm from a converging lens with $f = 12$ cm. Find where the image is, its magnification, and what kind of image it is. (iii) Find the power of the lens. (8 marks)

<details><summary>Solution</summary>

**(i)** Rays **really meet** at a real image, so a screen can catch it (1 mark). They only **seem** to come from a virtual one (1 mark).

**(ii)** $f = 12$ cm, $u = 18$ cm, $v = ?$.

$$\begin{aligned}
\frac1v &= \frac1f - \frac1u &&\text{put the values in} \\
&= \frac{1}{12} - \frac{1}{18} &&\text{subtract} \\
&= \frac{1}{36} &&\text{turn both sides over} \\
v &= \mathbf{36 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

$v = 36$ cm, $u = 18$ cm, $m = ?$.

$$\begin{aligned}
m &= \frac vu &&\text{put the values in} \\
&= \frac{36}{18} &&\text{divide} \\
&= \mathbf{2}
\end{aligned}$$

This earns (1 mark). It is **real** and upside down (1 mark).

**(iii)** $f = 0.12$ m, $P = ?$.

$$\begin{aligned}
P &= \frac1f &&\text{put f in, in metres} \\
&= \frac{1}{0.12} &&\text{divide} \\
&= \mathbf{8.33 \text{ D}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

## Question 6

### (a) Two slits
<!-- q: open id="c89c83b6" marks="8" -->

(i) State Huygens' principle. (ii) Light of 550 nm goes through slits 0.30 mm apart to a screen 1.2 m away. Find the fringe spacing, and the distance from the middle to the fifth bright fringe. (iii) Violet light is used instead. What changes? (8 marks)

<details><summary>Solution</summary>

**(i)** Every point on a wavefront is a source of **small secondary waves**; the new wavefront is the line that **touches them all** in front (2 marks).

**(ii)** $\lambda = 550 \times 10^{-9}$ m, $D = 1.2$ m, $d = 0.30 \times 10^{-3}$ m, $y = ?$.

$$\begin{aligned}
y &= \frac{\lambda D}{d} &&\text{put the values in, in metres} \\
&= \frac{550 \times 10^{-9} \times 1.2}{0.30 \times 10^{-3}} &&\text{multiply on top} \\
&= \frac{6.6 \times 10^{-7}}{0.30 \times 10^{-3}} &&\text{divide} \\
&= 2.2 \times 10^{-3} \text{ m} &&\text{change to mm} \\
&= \mathbf{2.2 \text{ mm}}
\end{aligned}$$

This earns (3 marks). The fifth is at $5 \times 2.2 = \mathbf{11}$ **mm** (1 mark).

**(iii)** Violet has a **shorter** wavelength (1 mark), so the fringes come **closer together** (1 mark).

**Revise:** [[physics/23-wave-optics|Wave Optics]].

</details>

### (b) An okada passes
<!-- q: open id="31c82b47" marks="7" -->

(i) What is the Doppler effect? (ii) An okada sounds its 420 Hz horn as it passes you at 20 m/s. What do you hear before and after it passes? (iii) By how much does the note drop? (7 marks)

<details><summary>Solution</summary>

**(i)** The change in the **frequency that you hear** when the source and you move **towards or away from** each other (2 marks).

**(ii)** Before, it comes nearer:

$f = 420$ Hz, $v = 340$ m/s, $v_s = 20$ m/s, $f' = ?$.

$$\begin{aligned}
f' &= f\,\frac{v}{v - v_s} &&\text{put the values in} \\
&= 420 \times \frac{340}{340 - 20} &&\text{subtract below} \\
&= 420 \times \frac{340}{320} &&\text{divide} \\
&= 420 \times 1.0625 &&\text{multiply} \\
&= \mathbf{446 \text{ Hz}}
\end{aligned}$$

After, it goes away:

$f = 420$ Hz, $v = 340$ m/s, $v_s = 20$ m/s, $f' = ?$.

$$\begin{aligned}
f' &= f\,\frac{v}{v + v_s} &&\text{put the values in} \\
&= 420 \times \frac{340}{340 + 20} &&\text{add below} \\
&= 420 \times \frac{340}{360} &&\text{divide} \\
&= 420 \times 0.9444 &&\text{multiply} \\
&= \mathbf{397 \text{ Hz}}
\end{aligned}$$

Two marks each (4 marks).

**(iii)** $446 - 397 = \mathbf{49}$ **Hz**, or 50 Hz with the unrounded numbers (1 mark).

**Revise:** [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]].

</details>

## About this mock exam

We hold no past paper for LAG-PHY 104, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/waves_104_mocks.py`.
