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

**(ii)** $f_o = 0.80$ cm, $u_o = 0.90$ cm, $v_o = ?$.

$$\begin{aligned}
\frac{1}{v_o} &= \frac{1}{f_o} - \frac{1}{u_o} &&\text{put the values in} \\
&= \frac{1}{0.80} - \frac{1}{0.90} &&\text{divide 1 by 0.80} \\
&= 1.25 - \frac{1}{0.90} &&\text{divide 1 by 0.90} \\
&= 1.25 - 1.1111 &&\text{subtract} \\
&= 0.1389 &&\text{turn both sides over} \\
v_o &= 7.2 \text{ cm}
\end{aligned}$$

This earns (2 marks).

$v_o = 7.2$ cm, $u_o = 0.90$ cm, $D = 25$ cm, $f_e = 5.0$ cm, $M = ?$.

$$\begin{aligned}
M &= \frac{v_o}{u_o}\left(1 + \frac{D}{f_e}\right) &&\text{put the values in} \\
&= \frac{7.2}{0.90}\left(1 + \frac{25}{5.0}\right) &&\text{divide 25 by 5.0} \\
&= \frac{7.2}{0.90}(1 + 5) &&\text{add in the bracket} \\
&= \frac{7.2}{0.90} \times 6 &&\text{divide} \\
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

**(ii)** $L = 0.75$ m, $f_1 = 200$ Hz, $v = ?$.

$$\begin{aligned}
f_1 &= \frac{v}{2L} &&\text{multiply both sides by 2L} \\
v &= 2Lf_1 &&\text{put the values in} \\
&= 2 \times 0.75 \times 200 &&\text{multiply 2 by 0.75} \\
&= 1.5 \times 200 &&\text{multiply} \\
&= \mathbf{300 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $\mu = 0.0020$ kg/m, $v = 300$ m/s, $T = ?$.

$$\begin{aligned}
v &= \sqrt{\frac T\mu} &&\text{square both sides} \\
v^2 &= \frac T\mu &&\text{multiply both sides by μ} \\
T &= \mu v^2 &&\text{put the values in} \\
&= 0.0020 \times 300^2 &&\text{square 300} \\
&= 0.0020 \times 90\,000 &&\text{multiply} \\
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

$\frac{\partial^2y}{\partial x^2} = ?$.

$$\begin{aligned}
y &= (2x - 6t)^3 &&\text{differentiate with x: 3 and 2 come out} \\
\frac{\partial y}{\partial x} &= 3(2x - 6t)^2 \times 2 &&\text{multiply 3 by 2} \\
&= 6(2x - 6t)^2 &&\text{differentiate again: 2 and 2 come out} \\
\frac{\partial^2y}{\partial x^2} &= 6 \times 2(2x - 6t) \times 2 &&\text{multiply the numbers} \\
&= 24(2x - 6t)
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = ?$.

$$\begin{aligned}
y &= (2x - 6t)^3 &&\text{differentiate with t: 3 and −6 come out} \\
\frac{\partial y}{\partial t} &= 3(2x - 6t)^2 \times (-6) &&\text{multiply 3 by −6} \\
&= -18(2x - 6t)^2 &&\text{differentiate again: 2 and −6 come out} \\
\frac{\partial^2y}{\partial t^2} &= -18 \times 2(2x - 6t) \times (-6) &&\text{multiply the numbers} \\
&= 216(2x - 6t)
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = 216(2x - 6t)$, $\frac{\partial^2y}{\partial x^2} = 24(2x - 6t)$, $v = ?$.

$$\begin{aligned}
\frac{\partial^2y}{\partial t^2} &= v^2\,\frac{\partial^2y}{\partial x^2} &&\text{divide both sides by the second derivative with x} \\
v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the two results in} \\
&= \frac{216(2x - 6t)}{24(2x - 6t)} &&\text{divide; the brackets cancel} \\
&= 9 &&\text{take the square root of both sides} \\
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

**(ii)** $\theta_1 = 50°$, $n = 1.60$, $\theta_2 = ?$.

$$\begin{aligned}
\sin\theta_2 &= \frac{\sin\theta_1}{n} &&\text{put the values in} \\
&= \frac{\sin 50°}{1.60} &&\text{find sin 50°} \\
&= \frac{0.7660}{1.60} &&\text{divide} \\
&= 0.4788 &&\text{take the inverse sine} \\
\theta_2 &= \mathbf{28.6°}
\end{aligned}$$

This earns (3 marks).

**(iii)** $\lambda = 640$ nm, $n = 1.60$, $\lambda_{\text{glass}} = ?$.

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

$n = 4$, $\frac{A}{A_0} = ?$.

$$\begin{aligned}
\frac{A}{A_0} &= 0.80^n &&\text{put n = 4 in} \\
&= 0.80^4 &&\text{work out the power} \\
&= \mathbf{0.41}
\end{aligned}$$

This earns (2 marks).

$\frac{A}{A_0} = 0.4096$, $\frac{E}{E_0} = ?$.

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

$f = 900$ Hz, $v = 340$ m/s, $v_s = 30$ m/s, $f' = ?$.

$$\begin{aligned}
f' &= f\,\frac{v}{v + v_s} &&\text{put the values in} \\
&= 900 \times \frac{340}{340 + 30} &&\text{add below} \\
&= 900 \times \frac{340}{370} &&\text{divide} \\
&= 900 \times 0.9189 &&\text{multiply} \\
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

**(ii)** $N = 600\,000$ lines per metre, $d = ?$.

$$\begin{aligned}
d &= \frac1N &&\text{put the value in} \\
&= \frac{1}{600\,000} &&\text{divide} \\
&= 1.667 \times 10^{-6} \text{ m}
\end{aligned}$$

$d = 1.667 \times 10^{-6}$ m, $\theta = 20.0°$, $\lambda = ?$.

$$\begin{aligned}
\lambda &= d\sin\theta &&\text{put the values in} \\
&= 1.667 \times 10^{-6} \sin 20.0° &&\text{find sin 20.0°} \\
&= 1.667 \times 10^{-6} \times 0.3420 &&\text{multiply} \\
&= \mathbf{5.70 \times 10^{-7} \text{ m}}
\end{aligned}$$

This earns (4 marks). That is 570 nm.

**(iii)** $\lambda = 5.70 \times 10^{-7}$ m, $d = 1.667 \times 10^{-6}$ m, $\theta_2 = ?$.

$$\begin{aligned}
\sin\theta_2 &= \frac{2\lambda}{d} &&\text{put the values in} \\
&= \frac{2 \times 5.70 \times 10^{-7}}{1.667 \times 10^{-6}} &&\text{multiply on top} \\
&= \frac{1.14 \times 10^{-6}}{1.667 \times 10^{-6}} &&\text{divide} \\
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

$v_1 = 0.80$ m/s at $x_1 = 0.060$ m, $v_2 = 0.60$ m/s at $x_2 = 0.080$ m, $\omega = ?$.

$$\begin{aligned}
v_1^2 - v_2^2 &= \omega^2(x_2^2 - x_1^2) &&\text{put the values in} \\
0.80^2 - 0.60^2 &= \omega^2(0.080^2 - 0.060^2) &&\text{work out the squares} \\
0.64 - 0.36 &= \omega^2(0.0064 - 0.0036) &&\text{subtract on both sides} \\
0.28 &= 0.0028\,\omega^2 &&\text{divide both sides by 0.0028} \\
\omega^2 &= 100 &&\text{take the square root of both sides} \\
\omega &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$v_1 = 0.80$ m/s, $x_1 = 0.060$ m, $\omega = 10$ rad/s, $A = ?$.

$$\begin{aligned}
v_1^2 &= \omega^2(A^2 - x_1^2) &&\text{divide both sides by ω²} \\
\frac{v_1^2}{\omega^2} &= A^2 - x_1^2 &&\text{add x₁² to both sides} \\
A^2 &= \frac{v_1^2}{\omega^2} + x_1^2 &&\text{put the values in} \\
&= \frac{0.80^2}{10^2} + 0.060^2 &&\text{square 0.80} \\
&= \frac{0.64}{10^2} + 0.060^2 &&\text{square 10} \\
&= \frac{0.64}{100} + 0.060^2 &&\text{square 0.060} \\
&= \frac{0.64}{100} + 0.0036 &&\text{divide} \\
&= 0.0064 + 0.0036 &&\text{add} \\
&= 0.0100 &&\text{take the square root of both sides} \\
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

**(ii)** $s = ?$.

$$\begin{aligned}
s &= \frac{3 \pm \sqrt{9 - 4}}{2} &&\text{subtract under the root} \\
&= \frac{3 \pm \sqrt5}{2} &&\text{take the square root} \\
&= \frac{3 \pm 2.236}{2} &&\text{take the minus sign first} \\
s_1 &= \frac{3 - 2.236}{2} &&\text{subtract on top} \\
&= \frac{0.764}{2} &&\text{divide} \\
&= 0.382 &&\text{now take the plus sign} \\
s_2 &= \frac{3 + 2.236}{2} &&\text{add on top} \\
&= \frac{5.236}{2} &&\text{divide} \\
&= 2.618
\end{aligned}$$

This earns (2 marks).

$s_1 = 0.382$, $k = 50$ N/m, $m = 2.0$ kg, $\omega_1 = ?$.

$$\begin{aligned}
\omega_1^2 &= s_1 \times \frac km &&\text{put the values in} \\
&= 0.382 \times \frac{50}{2.0} &&\text{divide} \\
&= 0.382 \times 25 &&\text{multiply} \\
&= 9.55 &&\text{take the square root of both sides} \\
\omega_1 &= \mathbf{3.09 \text{ rad/s}}
\end{aligned}$$

$s_2 = 2.618$, $k = 50$ N/m, $m = 2.0$ kg, $\omega_2 = ?$.

$$\begin{aligned}
\omega_2^2 &= s_2 \times \frac km &&\text{put the values in} \\
&= 2.618 \times \frac{50}{2.0} &&\text{divide} \\
&= 2.618 \times 25 &&\text{multiply} \\
&= 65.45 &&\text{take the square root of both sides} \\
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

**(ii)** $P = 2.0$ W, $r = 4.0$ m, $I = ?$.

$$\begin{aligned}
I &= \frac{P}{4\pi r^2} &&\text{put the values in} \\
&= \frac{2.0}{4 \pi \times 4.0^{2}} &&\text{square 4.0} \\
&= \frac{2.0}{4 \pi \times 16} &&\text{multiply 4 by π} \\
&= \frac{2.0}{12.566 \times 16} &&\text{multiply below} \\
&= \frac{2.0}{201.056} &&\text{divide} \\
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

**(ii)** $E = 1.0 \times 10^{11}$ Pa, $\rho = 8500$ kg/m³, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac E\rho} &&\text{put the values in} \\
&= \sqrt{\frac{1.0 \times 10^{11}}{8500}} &&\text{divide} \\
&= \sqrt{1.176 \times 10^7} &&\text{take the square root} \\
&= \mathbf{3430 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $v = 3430$ m/s, $t = 2.0 \times 10^{-3}$ s, $L = ?$.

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

**(iii)** $n = 1.50$, $C = ?$.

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
