---
id: dad5726b-37e6-4b64-8053-df4d03ee9d8d
kind: exam
minutes: 120
choose: 4
---

# PHS 122 Mock Exam 2

This mock covers all of PHS 122: simple harmonic motion; damping, resonance and transients; coupled oscillators and normal modes; waves, superposition, interference, diffraction and polarisation; the wave equation; phase and group velocity, echoes, beats and the Doppler effect; sound; light, reflection and refraction; lenses and optical instruments; and wave optics. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator, set to **radians** for $\cos\omega t$ and to **degrees** for angles of light.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², speed of sound in air 340 m/s (unless you must work it out), $c = 3.0 \times 10^8$ m/s, Planck's constant $h = 6.63 \times 10^{-34}$ J s, $R = 8.31$ J/mol K, 0 °C = 273 K, $I_0 = 1.0 \times 10^{-12}$ W/m², near point of the eye 25 cm.

## Question 1

### (a) Looking at a germ
<!-- q: open id="ecaf4227" marks="8" -->

(i) What do the objective and the eyepiece of a compound microscope do? (ii) A microscope has $f_o = 0.80$ cm and $f_e = 5.0$ cm. The germ is 0.90 cm from the objective, and the last image is at 25 cm. Find the magnifying power. (iii) Which of the two focal lengths would you change to make it stronger, and how? (8 marks)

<details><summary>Solution</summary>

**(i)** The objective makes a **real, bigger image** inside the tube (1 mark). The eyepiece **magnifies that image** again (1 mark).

**(ii)**

$$\begin{aligned}
\frac{1}{v_o} &= \frac{1}{f_o} - \frac{1}{u_o} &&\text{put the values in} \\
&= \frac{1}{0.80} - \frac{1}{0.90} &&\text{subtract, and turn both sides over} \\
v_o &= 7.2 \text{ cm}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
M &= \frac{v_o}{u_o}\left(1 + \frac{D}{f_e}\right) &&\text{put the values in} \\
&= \frac{7.2}{0.90}\left(1 + \frac{25}{5.0}\right) &&\text{work out both parts} \\
&= 8 \times 6 &&\text{multiply} \\
&= \mathbf{48}
\end{aligned}$$

This earns (3 marks).

**(iii)** Either one: make it **shorter** (1 mark).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

### (b) Tuning a violin
<!-- q: open id="847c49c9" marks="7" -->

(i) How does a stationary wave form on a string? (ii) A string 0.75 m long has a fundamental of 200 Hz. How fast do waves run on it? (iii) It has 0.0020 kg in each metre. Find its tension. (7 marks)

<details><summary>Solution</summary>

**(i)** The wave is **reflected** at the fixed ends (1 mark). The two waves run in **opposite directions** and add up (1 mark).

**(ii)**

$$\begin{aligned}
f_1 &= \frac{v}{2L} &&\text{multiply both sides by 2L} \\
v &= 2Lf_1 &&\text{put the values in} \\
&= 2 \times 0.75 \times 200 &&\text{multiply} \\
&= \mathbf{300 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
v &= \sqrt{\frac T\mu} &&\text{square both sides, and multiply by μ} \\
T &= \mu v^2 &&\text{put the values in} \\
&= 0.0020 \times 300^2 &&\text{work it out} \\
&= \mathbf{180 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].

</details>

## Question 2

### (a) A cube that travels
<!-- q: open id="13aaa3b1" marks="7" -->

(i) What is a partial derivative? (ii) Show that $y = (2x - 6t)^3$ obeys the wave equation, and find its speed. (iii) Which way does it go? (7 marks)

<details><summary>Solution</summary>

**(i)** The derivative with respect to **one variable**, while the others are **held still** (2 marks).

**(ii)** With $x$, each step brings out a 2, and with $t$ a $-6$.

$$\begin{aligned}
\frac{\partial^2y}{\partial x^2} &= 6(2x - 6t) \times 2^2 &&\text{multiply} \\
&= 24(2x - 6t)
\end{aligned}$$

$$\begin{aligned}
\frac{\partial^2y}{\partial t^2} &= 6(2x - 6t) \times (-6)^2 &&\text{multiply} \\
&= 216(2x - 6t)
\end{aligned}$$

$$\begin{aligned}
v^2 &= \frac{216(2x - 6t)}{24(2x - 6t)} &&\text{the brackets cancel} \\
&= 9 &&\text{take the root} \\
v &= \mathbf{3.0}
\end{aligned}$$

One mark for each derivative and two for the speed (4 marks).

**(iii)** There is a minus, so it goes to the **right** (1 mark).

**Revise:** [[physics/18-the-wave-equation|The Wave Equation]].

</details>

### (b) From radio to gamma rays
<!-- q: open id="93c2a9c2" marks="8" -->

(i) Write these in order, from the longest to the shortest waves: X-rays, visible light, radio, ultraviolet, infrared, microwaves. (ii) Light hits a block of glass ($n = 1.60$) at 50° to the normal. Find its angle inside. (iii) In air its wavelength is 640 nm. What is it in the glass? (8 marks)

<details><summary>Solution</summary>

**(i)** Radio, microwaves, infrared, visible light, ultraviolet, X-rays (3 marks). Take off one for each one in the wrong place.

**(ii)**

$$\begin{aligned}
\sin\theta_2 &= \frac{\sin\theta_1}{n} &&\text{put the values in} \\
&= \frac{0.766}{1.60} &&\text{divide, and take the inverse sine} \\
\theta_2 &= \mathbf{28.6°}
\end{aligned}$$

This earns (3 marks).

**(iii)**

$$\begin{aligned}
\lambda_{\text{glass}} &= \frac\lambda n &&\text{put the values in} \\
&= \frac{640}{1.60} &&\text{divide} \\
&= \mathbf{400 \text{ nm}}
\end{aligned}$$

This earns (2 marks). Its frequency, and so its colour, stays the same.

**Revise:** [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

</details>

## Question 3

### (a) A dying swing
<!-- q: open id="247e58ce" marks="7" -->

(i) Where is resonance useful, and where is it dangerous? One example each. (ii) A swing loses 20% of its amplitude in each full swing. What share of its amplitude and of its energy is left after 4 swings? (7 marks)

<details><summary>Solution</summary>

**(i)** Useful: tuning a radio (1 mark). Dangerous: a bridge under marching feet or in the wind (1 mark).

**(ii)** After each swing 0.80 is left (1 mark).

$$\begin{aligned}
\frac{A}{A_0} &= 0.80^n &&\text{put n = 4 in} \\
&= 0.80^4 &&\text{work it out} \\
&= \mathbf{0.41}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\frac{E}{E_0} &= \left(\frac{A}{A_0}\right)^2 &&\text{put the share in} \\
&= 0.4096^2 &&\text{square it} \\
&= \mathbf{0.17}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

</details>

### (b) Wax on a fork, and a fire engine
<!-- q: open id="e76be488" marks="8" -->

(i) Explain how beats come about. (ii) A fork of 260 Hz and a second fork give 6 beats each second. With a little wax on the second fork, the beats become slower. What is the frequency of the second fork without wax? (iii) A fire engine with a 900 Hz siren drives away from you at 30 m/s. What do you hear? (8 marks)

<details><summary>Solution</summary>

**(i)** Two waves of nearly equal frequency are in step, and the sound is loud (1 mark). Then one gets ahead until crest meets trough, and it is soft (1 mark).

**(ii)** It is 254 or 266 Hz (1 mark). The wax **lowers** it, and it comes nearer to 260 (1 mark). So it is **266 Hz** (1 mark).

**(iii)** It goes away: plus below.

$$\begin{aligned}
f' &= f\,\frac{v}{v + v_s} &&\text{put the values in} \\
&= 900 \times \frac{340}{370} &&\text{work it out} \\
&= \mathbf{827 \text{ Hz}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]].

</details>

## Question 4

### (a) A lamp seen through a grating
<!-- q: open id="7fb0e816" marks="8" -->

(i) What is a diffraction grating? What does it do to white light? (ii) A grating has 600 lines per mm. The first order of a lamp is at 20.0°. Find the wavelength. (iii) At what angle is the second order? (8 marks)

![Light falls on a grating, and the first order goes off at 20 degrees.](../../physics/images/p122-2-grating.svg)

<details><summary>Solution</summary>

**(i)** A plate with thousands of **narrow slits** side by side (1 mark). It sends each colour off at its **own angle** (1 mark).

**(ii)**

$$\begin{aligned}
d &= \frac1N &&\text{put N = 600,000 lines per metre in} \\
&= 1.667 \times 10^{-6} \text{ m}
\end{aligned}$$

$$\begin{aligned}
\lambda &= d\sin\theta &&\text{put the values in; here n = 1} \\
&= 1.667 \times 10^{-6} \times \sin 20.0° &&\text{work it out} \\
&= \mathbf{5.70 \times 10^{-7} \text{ m}}
\end{aligned}$$

This earns (4 marks). That is 570 nm.

**(iii)**

$$\begin{aligned}
\sin\theta &= \frac{2\lambda}{d} &&\text{this is twice sin 20.0°} \\
&= 0.684 &&\text{take the inverse sine} \\
\theta_2 &= \mathbf{43.2°}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/23-wave-optics|Wave Optics]].

</details>

### (b) Two places, two speeds
<!-- q: open id="d6e0fc14" marks="7" -->

(i) Prove that a mass on a spring moves in SHM. (ii) A body in SHM moves at 0.80 m/s when it is 0.060 m from the centre, and at 0.60 m/s when it is 0.080 m from it. Find $\omega$ and the amplitude. (7 marks)

<details><summary>Solution</summary>

**(i)** The spring pulls back with $F = -kx$ (1 mark).

$$\begin{aligned}
ma &= -kx &&\text{divide both sides by m} \\
a &= -\frac kmx
\end{aligned}$$

This is $a = -\omega^2x$ with $\omega^2 = \frac km$, a constant (2 marks).

**(ii)** Use $v^2 = \omega^2(A^2 - x^2)$ for both places, and subtract:

$$\begin{aligned}
0.64 - 0.36 &= \omega^2(0.0064 - 0.0036) &&\text{subtract on both sides} \\
0.28 &= 0.0028\,\omega^2 &&\text{divide both sides by 0.0028, and take the root} \\
\omega &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
0.64 &= \omega^2(A^2 - 0.0036) &&\text{put ω² = 100 in, and divide by it} \\
0.0064 &= A^2 - 0.0036 &&\text{add 0.0036 to both sides, and take the root} \\
A &= \mathbf{0.10 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

## Question 5

### (a) One block under another
<!-- q: open id="d78dca54" marks="8" -->

(i) What are coupled oscillators? (ii) A 2.0 kg block hangs from a spring of 50 N/m, and a second one hangs from the first by an equal spring. With $s = \dfrac{m\omega^2}{k}$, the motion gives $s^2 - 3s + 1 = 0$. Find the two normal frequencies in rad/s. (iii) In which one do the blocks move the same way? (8 marks)

<details><summary>Solution</summary>

**(i)** Vibrating bodies that are **joined**, so that the motion of one **affects** the other (2 marks).

**(ii)**

$$\begin{aligned}
s &= \frac{3 \pm \sqrt{9 - 4}}{2} &&\text{work it out with each sign} \\
s_1 &= 0.382 \qquad s_2 = 2.618
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\omega^2 &= s \times \frac km &&\text{put s₁ in, with k/m = 25} \\
\omega_1^2 &= 9.55 &&\text{take the root} \\
\omega_1 &= \mathbf{3.09 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
\omega^2 &= s \times \frac km &&\text{put s₂ in} \\
\omega_2^2 &= 65.5 &&\text{take the root} \\
\omega_2 &= \mathbf{8.09 \text{ rad/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** In the **slower** one (1 mark).

**Revise:** [[physics/15-coupled-oscillators-and-normal-modes|Coupled Oscillators and Normal Modes]].

</details>

### (b) A small loudspeaker
<!-- q: open id="c9e61724" marks="7" -->

(i) Sort these into transverse and longitudinal: light, sound, a wave on a string, WiFi, the squeeze that runs along a spring. (ii) A loudspeaker sends out 2.0 W in all directions. Find the intensity 4.0 m away. (iii) At what distance is it a quarter of that? (7 marks)

<details><summary>Solution</summary>

**(i)** Transverse: light, the string, WiFi (2 marks). Longitudinal: sound, the squeeze in the spring (1 mark).

**(ii)**

$$\begin{aligned}
I &= \frac{P}{4\pi r^2} &&\text{put the values in} \\
&= \frac{2.0}{4\pi \times 16} &&\text{work it out} \\
&= \mathbf{9.95 \times 10^{-3} \text{ W/m}^2}
\end{aligned}$$

This earns (2 marks).

**(iii)** The intensity goes with $\frac1{r^2}$, so a quarter means **twice** the distance (1 mark): **8.0 m** (1 mark).

**Revise:** [[physics/16-waves|Waves]].

</details>

## Question 6

### (a) Sound in a brass rod
<!-- q: open id="fd2ae035" marks="7" -->

(i) What are infrasound and ultrasound? Give one use of ultrasound. (ii) Brass has $E = 1.0 \times 10^{11}$ Pa and a density of 8500 kg/m³. Find the speed of sound in a brass rod. (iii) A knock takes 2.0 ms to run through the rod. How long is the rod? (7 marks)

<details><summary>Solution</summary>

**(i)** Sound below **20 Hz** and above **20 000 Hz** (1 mark). A scan before birth, or sonar (1 mark).

**(ii)**

$$\begin{aligned}
v &= \sqrt{\frac E\rho} &&\text{put the values in} \\
&= \sqrt{\frac{1.0 \times 10^{11}}{8500}} &&\text{divide, and take the root} \\
&= \mathbf{3430 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)**

$$\begin{aligned}
L &= vt &&\text{put the values in} \\
&= 3430 \times 2.0 \times 10^{-3} &&\text{multiply} \\
&= \mathbf{6.86 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/20-sound|Sound]].

</details>

### (b) Mirrors and fibres
<!-- q: open id="178c2d1e" marks="8" -->

(i) Give three facts about the image in a flat mirror. (ii) A ray falls on a mirror, and the mirror is turned by 20°. By how much does the reflected ray turn? (iii) Light inside a glass fibre ($n = 1.50$, in air) meets the wall at 50° to the normal. Does it get out? Show your working. (8 marks)

<details><summary>Solution</summary>

**(i)** Any three (3 marks): it is virtual; it is upright; it has the same size; it is as far behind the mirror as the object is in front; left and right are swapped.

**(ii)** Twice as much (1 mark): **40°** (1 mark).

**(iii)**

$$\begin{aligned}
\sin C &= \frac1n &&\text{put n in} \\
&= \frac{1}{1.50} &&\text{take the inverse sine} \\
C &= \mathbf{41.8°}
\end{aligned}$$

This earns (2 marks). 50° is more than that, so it is **totally reflected** and stays inside (1 mark).

**Revise:** [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

</details>

## About this mock exam

We hold no past paper for PHS 122, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/waves_104_mocks.py`.
