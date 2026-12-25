---
id: 88658634-9296-4aec-b8b9-1a2390d64a7c
kind: exam
minutes: 120
choose: 4
---

# LAG-PHY 104 Mock Exam 3

This mock covers all of LAG-PHY 104: simple harmonic motion; damping, resonance and transients; coupled oscillators and normal modes; waves, superposition, interference, diffraction and polarisation; the wave equation; phase and group velocity, echoes, beats and the Doppler effect; sound; light, reflection and refraction; lenses and optical instruments; and wave optics. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator, set to **radians** for $\cos\omega t$ and to **degrees** for angles of light.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², speed of sound in air 340 m/s (unless you must work it out), $c = 3.0 \times 10^8$ m/s, Planck's constant $h = 6.63 \times 10^{-34}$ J s, $R = 8.31$ J/mol K, 0 °C = 273 K, $I_0 = 1.0 \times 10^{-12}$ W/m², near point of the eye 25 cm.

## Question 1

### (a) A wave that stands still
<!-- q: open id="87e1c738" marks="7" -->

(i) How does a stationary wave form? (ii) Show that $y = 0.06\sin 3x\,\cos 12t$ obeys the wave equation, and find the speed of its waves. (iii) How far apart are its nodes? (7 marks)

<details><summary>Solution</summary>

**(i)** Two waves of the **same frequency and amplitude** travel in **opposite directions** and add up (1 mark).

**(ii)** $\frac{\partial^2y}{\partial x^2} = ?$.

$$\begin{aligned}
y &= 0.06\sin 3x\,\cos 12t &&\text{differentiate twice with x: 3 comes out each time, with a minus} \\
\frac{\partial^2y}{\partial x^2} &= -3^2 \times 0.06\sin 3x\,\cos 12t &&\text{square 3} \\
&= -9 \times 0.06\sin 3x\,\cos 12t &&\text{write y for the rest} \\
&= -9y
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = ?$.

$$\begin{aligned}
y &= 0.06\sin 3x\,\cos 12t &&\text{differentiate twice with t: 12 comes out each time, with a minus} \\
\frac{\partial^2y}{\partial t^2} &= -12^2 \times 0.06\sin 3x\,\cos 12t &&\text{square 12} \\
&= -144 \times 0.06\sin 3x\,\cos 12t &&\text{write y for the rest} \\
&= -144y
\end{aligned}$$

$\frac{\partial^2y}{\partial t^2} = -144y$, $\frac{\partial^2y}{\partial x^2} = -9y$, $v = ?$.

$$\begin{aligned}
\frac{\partial^2y}{\partial t^2} &= v^2\,\frac{\partial^2y}{\partial x^2} &&\text{divide both sides by the second derivative with x} \\
v^2 &= \frac{\partial^2y/\partial t^2}{\partial^2y/\partial x^2} &&\text{put the two results in} \\
&= \frac{-144y}{-9y} &&\text{divide; y cancels} \\
&= 16 &&\text{take the square root of both sides} \\
v &= \mathbf{4.0 \text{ m/s}}
\end{aligned}$$

One mark for each derivative and two for the speed (4 marks).

**(iii)** $k = 3$ rad/m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac{2\pi}{k} &&\text{put the values in} \\
&= \frac{2 \pi}{3} &&\text{multiply on top} \\
&= \frac{6.283}{3} &&\text{divide} \\
&= 2.09 \text{ m}
\end{aligned}$$

This earns (1 mark). Nodes are half of that apart: **1.05 m** (1 mark).

**Revise:** [[physics/18-the-wave-equation|The Wave Equation]].

</details>

### (b) A long rope
<!-- q: open id="d52c27a0" marks="8" -->

(i) What is the difference between a mechanical and an electromagnetic wave? (ii) A rope with 0.0040 kg in each metre is pulled with 100 N, and one end is shaken at 79 Hz. Find the speed and the wavelength of the wave. (iii) Find the phase difference between two points 0.50 m apart. (8 marks)

<details><summary>Solution</summary>

**(i)** A mechanical wave needs a **medium**, like sound (1 mark). An electromagnetic one, like light, can cross a **vacuum** (1 mark).

**(ii)** $T = 100$ N, $\mu = 0.0040$ kg/m, $v = ?$.

$$\begin{aligned}
v &= \sqrt{\frac T\mu} &&\text{put the values in} \\
&= \sqrt{\frac{100}{0.0040}} &&\text{divide} \\
&= \sqrt{25\,000} &&\text{take the square root} \\
&= \mathbf{158 \text{ m/s}}
\end{aligned}$$

$v = 158$ m/s, $f = 79$ Hz, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac vf &&\text{put the values in} \\
&= \frac{158}{79} &&\text{divide} \\
&= \mathbf{2.0 \text{ m}}
\end{aligned}$$

Two marks each (4 marks).

**(iii)** $\lambda = 2.0$ m, $\Delta x = 0.50$ m, $\phi = ?$.

$$\begin{aligned}
\phi &= \frac{360°}{\lambda}\,\Delta x &&\text{put the values in} \\
&= \frac{360°}{2.0} \times 0.50 &&\text{divide} \\
&= 180° \times 0.50 &&\text{multiply} \\
&= \mathbf{90°}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/16-waves|Waves]].

</details>

## Question 2

### (a) Driving away from a horn
<!-- q: open id="36ce4d2a" marks="8" -->

(i) Why does a moving source change the frequency that you hear? (ii) You drive at 17 m/s away from a factory horn of 640 Hz. What do you hear? (iii) A wave obeys $\omega = 1.5k^2$. Find its phase and group velocities at $k = 4.0$ rad/m. (8 marks)

<details><summary>Solution</summary>

**(i)** It runs after its own waves, so the crests are **packed together** in front and **stretched** behind (1 mark). More or fewer of them reach you in a second (1 mark).

**(ii)** You go away: minus on top.

$f = 640$ Hz, $v = 340$ m/s, $v_o = 17$ m/s, $f' = ?$.

$$\begin{aligned}
f' &= f\,\frac{v - v_o}{v} &&\text{put the values in} \\
&= 640 \times \frac{340 - 17}{340} &&\text{subtract on top} \\
&= 640 \times \frac{323}{340} &&\text{divide} \\
&= 640 \times 0.95 &&\text{multiply} \\
&= \mathbf{608 \text{ Hz}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $\omega = 1.5k^2$, $k = 4.0$ rad/m, $v_p = ?$.

$$\begin{aligned}
v_p &= \frac\omega k &&\text{put ω in} \\
&= \frac{1.5k^2}{k} &&\text{cancel one k} \\
&= 1.5k &&\text{put k in} \\
&= 1.5 \times 4.0 &&\text{multiply} \\
&= \mathbf{6.0 \text{ m/s}}
\end{aligned}$$

$\omega = 1.5k^2$, $k = 4.0$ rad/m, $v_g = ?$.

$$\begin{aligned}
v_g &= \frac{d\omega}{dk} &&\text{differentiate 1.5k²} \\
&= 3.0k &&\text{put k in} \\
&= 3.0 \times 4.0 &&\text{multiply} \\
&= \mathbf{12 \text{ m/s}}
\end{aligned}$$

This earns (3 marks): one for $v_p$ and two for $v_g$.

**Revise:** [[physics/19-phase-and-group-velocity-beats-and-the-doppler-effect|Phase and Group Velocity, Beats and the Doppler Effect]].

</details>

### (b) A piston in a generator
<!-- q: open id="0cf7d394" marks="7" -->

(i) A ball bounces on a hard floor again and again. Why isn't that SHM? (ii) A piston moves in SHM with an amplitude of 0.040 m, 1200 times each minute. Find its $\omega$, its greatest speed and its greatest acceleration. (7 marks)

<details><summary>Solution</summary>

**(i)** In the air its acceleration is always $g$, so it is **not proportional to the distance** from a centre (2 marks).

**(ii)** $\text{number of waves} = 1200$, $t = 60$ s, $f = ?$.

$$\begin{aligned}
f &= \frac{\text{number of waves}}{t} &&\text{put the values in} \\
&= \frac{1200}{60} &&\text{divide} \\
&= 20 \text{ Hz}
\end{aligned}$$

$f = 20$ Hz, $\omega = ?$.

$$\begin{aligned}
\omega &= 2\pi f &&\text{put f in} \\
&= 2\pi \times 20 &&\text{multiply 2 by π} \\
&= 6.283 \times 20 &&\text{multiply} \\
&= \mathbf{126 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$\omega = 125.7$ rad/s, $A = 0.040$ m, $v_{\text{max}} = ?$.

$$\begin{aligned}
v_{\text{max}} &= \omega A &&\text{put the values in} \\
&= 125.7 \times 0.040 &&\text{multiply} \\
&= \mathbf{5.03 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

$\omega = 125.7$ rad/s, $A = 0.040$ m, $a = ?$.

$$\begin{aligned}
a &= \omega^2A &&\text{put the values in} \\
&= 125.7^2 \times 0.040 &&\text{square 125.7} \\
&= 15\,800 \times 0.040 &&\text{multiply} \\
&= \mathbf{632 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

## Question 3

### (a) A film show
<!-- q: open id="ffb07e75" marks="8" -->

(i) Describe the image that a diverging lens makes of a real object. (ii) A projector lens has $f = 10$ cm, and the screen is 210 cm from it. How far from the lens must the film be, and how many times bigger is the picture? (iii) What happens to the picture on the screen if the film is moved to 9 cm from the lens? (8 marks)

<details><summary>Solution</summary>

**(i)** It is **virtual**, **upright** and **smaller** (2 marks).

**(ii)** $f = 10$ cm, $v = 210$ cm, $u = ?$.

$$\begin{aligned}
\frac1u &= \frac1f - \frac1v &&\text{put the values in} \\
&= \frac{1}{10} - \frac{1}{210} &&\text{subtract} \\
&= \frac{20}{210} &&\text{turn both sides over} \\
u &= \mathbf{10.5 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

$v = 210$ cm, $u = 10.5$ cm, $m = ?$.

$$\begin{aligned}
m &= \frac vu &&\text{put the values in} \\
&= \frac{210}{10.5} &&\text{divide} \\
&= \mathbf{20}
\end{aligned}$$

This earns (2 marks).

**(iii)** It **disappears**: closer than $f$ the image is virtual, and no screen can catch it (1 mark).

**Revise:** [[physics/22-thin-lenses-and-optical-instruments|Thin Lenses and Optical Instruments]].

</details>

### (b) Hot spots in a microwave oven
<!-- q: open id="65ab8547" marks="7" -->

(i) What are a node and an antinode? How far apart are two neighbouring nodes? (ii) In a microwave oven without a turntable, bread is burnt at spots 6.1 cm apart. These are the antinodes of a stationary wave of $2.45 \times 10^9$ Hz. Find the speed of the waves. (iii) What does your answer say about microwaves? (7 marks)

<details><summary>Solution</summary>

**(i)** A node never moves (1 mark), an antinode moves the most (1 mark). Half a wavelength (1 mark).

**(ii)** $\text{node to node} = 0.061$ m, $\lambda = ?$.

$$\begin{aligned}
\lambda &= 2 \times \text{node to node} &&\text{put the value in} \\
&= 2 \times 0.061 &&\text{multiply} \\
&= 0.122 \text{ m}
\end{aligned}$$

This earns (1 mark).

$f = 2.45 \times 10^9$ Hz, $\lambda = 0.122$ m, $v = ?$.

$$\begin{aligned}
v &= f\lambda &&\text{put the values in} \\
&= 2.45 \times 10^9 \times 0.122 &&\text{multiply} \\
&= \mathbf{2.99 \times 10^8 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** It is the speed of light, so they are **electromagnetic waves** (1 mark).

**Revise:** [[physics/17-superposition-interference-and-diffraction|Superposition, Interference and Diffraction]].

</details>

## Question 4

### (a) Hawkers and a long pipe
<!-- q: open id="6235f844" marks="8" -->

(i) What does the sound level in decibels tell, and what is 0 dB? (ii) One hawker makes $1.0 \times 10^{-6}$ W/m² at your ear. Find the level for one hawker, and for ten of them. (iii) Somebody knocks on a steel pipe 680 m away. How long after the sound in the steel (5000 m/s) does the sound in the air reach you? (8 marks)

<details><summary>Solution</summary>

**(i)** How strong a sound is, compared with the **softest sound** we can hear, on a **log** scale (1 mark). 0 dB is that softest sound, $10^{-12}$ W/m² (1 mark).

**(ii)** $I = 1.0 \times 10^{-6}$ W/m², $I_0 = 1.0 \times 10^{-12}$ W/m², $\beta = ?$.

$$\begin{aligned}
\beta &= 10\log_{10}\frac{I}{I_0} &&\text{put the values in} \\
&= 10 \log_{10}\left(\frac{1.0 \times 10^{-6}}{1.0 \times 10^{-12}}\right) &&\text{divide} \\
&= 10 \log_{10}(1\,000\,000) &&\text{take the log} \\
&= 10 \times 6 &&\text{multiply} \\
&= \mathbf{60 \text{ dB}}
\end{aligned}$$

This earns (2 marks). Ten times the intensity adds 10 dB: **70 dB** (1 mark).

**(iii)** In the air: $\dfrac{680}{340} = 2.00$ s (1 mark). In the steel: $\dfrac{680}{5000} = 0.136$ s (1 mark). The gap is **1.86 s** (1 mark).

**Revise:** [[physics/20-sound|Sound]].

</details>

### (b) Find the springs
<!-- q: open id="49711d19" marks="7" -->

(i) How many normal modes do two joined blocks have? Describe them. (ii) Two 2.0 kg blocks between two walls have normal frequencies of 4.0 and 5.0 rad/s. Find the stiffness $k$ of the wall springs and $k_c$ of the middle one. (7 marks)

<details><summary>Solution</summary>

**(i)** Two (1 mark): both move **together**, or **against** each other (1 mark).

**(ii)** $m = 2.0$ kg, $\omega_1 = 4.0$ rad/s, $k = ?$.

$$\begin{aligned}
k &= m\omega_1^2 &&\text{put the values in} \\
&= 2.0 \times 4.0^{2} &&\text{square 4.0} \\
&= 2.0 \times 16 &&\text{multiply} \\
&= \mathbf{32 \text{ N/m}}
\end{aligned}$$

This earns (2 marks).

$k = 32$ N/m, $m = 2.0$ kg, $\omega_2 = 5.0$ rad/s, $k_c = ?$.

$$\begin{aligned}
k + 2k_c &= m\omega_2^2 &&\text{take k from both sides} \\
2k_c &= m\omega_2^2 - k &&\text{divide both sides by 2} \\
k_c &= \frac{m\omega_2^2 - k}{2} &&\text{put the values in} \\
&= \frac{2.0 \times 5.0^2 - 32}{2} &&\text{square 5.0} \\
&= \frac{2.0 \times 25 - 32}{2} &&\text{multiply on top} \\
&= \frac{50 - 32}{2} &&\text{subtract on top} \\
&= \frac{18}{2} &&\text{divide} \\
&= \mathbf{9.0 \text{ N/m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/15-coupled-oscillators-and-normal-modes|Coupled Oscillators and Normal Modes]].

</details>

## Question 5

### (a) A soap bubble and a thin slit
<!-- q: open id="c3495541" marks="7" -->

(i) Why does a soap bubble show colours? (ii) Light of 650 nm goes through a slit 0.050 mm wide. How wide is the bright middle on a screen 1.5 m away? (7 marks)

<details><summary>Solution</summary>

**(i)** Light is reflected from the **front and the back** of the thin skin (1 mark). The two waves **interfere** (1 mark). For each thickness another colour is strong (1 mark).

**(ii)** $\lambda = 650 \times 10^{-9}$ m, $a = 0.050 \times 10^{-3}$ m, $\sin\theta = ?$.

$$\begin{aligned}
\sin\theta &= \frac\lambda a &&\text{put the values in} \\
&= \frac{650 \times 10^{-9}}{0.050 \times 10^{-3}} &&\text{divide} \\
&= 0.013
\end{aligned}$$

This earns (2 marks). The first dark line is $1.5 \times 0.013 = 0.0195$ m from the middle (1 mark). So the bright middle is $2 \times 19.5 = \mathbf{39}$ **mm** wide (1 mark).

**Revise:** [[physics/23-wave-optics|Wave Optics]].

</details>

### (b) A door closer
<!-- q: open id="63aa069a" marks="8" -->

(i) What is critical damping, and why does a door closer need it? (ii) A 0.50 kg mass is on a spring with $k = 50$ N/m. Which damping constant makes it critical? (iii) With $b = 8.0$ kg/s, does it swing? If so, find $\omega'$. (8 marks)

<details><summary>Solution</summary>

**(i)** The smallest damping that **stops the swinging** (1 mark). The door shuts as **quickly** as it can, and doesn't slam back and forth (1 mark).

**(ii)** $k = 50$ N/m, $m = 0.50$ kg, $\omega_0 = ?$.

$$\begin{aligned}
\omega_0 &= \sqrt{\frac km} &&\text{put the values in} \\
&= \sqrt{\frac{50}{0.50}} &&\text{divide} \\
&= \sqrt{100} &&\text{take the square root} \\
&= 10 \text{ rad/s}
\end{aligned}$$

This earns (1 mark).

$m = 0.50$ kg, $\omega_0 = 10$ rad/s, $b = ?$.

$$\begin{aligned}
b &= 2m\omega_0 &&\text{put the values in} \\
&= 2 \times 0.50 \times 10 &&\text{multiply 2 by 0.50} \\
&= 1 \times 10 &&\text{multiply} \\
&= \mathbf{10 \text{ kg/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $b = 8.0$ kg/s, $m = 0.50$ kg, $\gamma = ?$.

$$\begin{aligned}
\gamma &= \frac{b}{2m} &&\text{put the values in} \\
&= \frac{8.0}{2 \times 0.50} &&\text{multiply below} \\
&= \frac{8.0}{1} &&\text{divide} \\
&= 8.0 \text{ per second}
\end{aligned}$$

That is less than $\omega_0$, so it **swings** (1 mark).

$\omega_0 = 10$ rad/s, $\gamma = 8.0$ per second, $\omega' = ?$.

$$\begin{aligned}
\omega' &= \sqrt{\omega_0^2 - \gamma^2} &&\text{put the values in} \\
&= \sqrt{10^{2} - 8.0^{2}} &&\text{square 10} \\
&= \sqrt{100 - 8.0^{2}} &&\text{square 8.0} \\
&= \sqrt{100 - 64} &&\text{subtract under the root} \\
&= \sqrt{36} &&\text{take the square root} \\
&= \mathbf{6.0 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]].

</details>

## Question 6

### (a) What is light?
<!-- q: open id="3760b3ca" marks="8" -->

(i) Give two facts which show that light is a wave, and one which shows that it is made of particles. (ii) Find the energy of one photon of blue light of 450 nm. (iii) How fast is light in diamond ($n = 2.42$)? (8 marks)

<details><summary>Solution</summary>

**(i)** Any two of **interference, diffraction, polarisation** (2 marks). One photon gives all its energy to **one electron**, as in a solar panel (1 mark).

**(ii)** $h = 6.63 \times 10^{-34}$ J s, $c = 3.0 \times 10^8$ m/s, $\lambda = 450 \times 10^{-9}$ m, $E = ?$.

$$\begin{aligned}
E &= \frac{hc}{\lambda} &&\text{put the values in; this is hf with f = c/λ} \\
&= \frac{6.63 \times 10^{-34} \times 3.0 \times 10^8}{450 \times 10^{-9}} &&\text{multiply on top} \\
&= \frac{1.989 \times 10^{-25}}{450 \times 10^{-9}} &&\text{divide} \\
&= \mathbf{4.42 \times 10^{-19} \text{ J}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $c = 3.0 \times 10^8$ m/s, $n = 2.42$, $v = ?$.

$$\begin{aligned}
v &= \frac cn &&\text{put the values in} \\
&= \frac{3.0 \times 10^8}{2.42} &&\text{divide} \\
&= \mathbf{1.24 \times 10^8 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/21-light-reflection-and-refraction|Light, Reflection and Refraction]].

</details>

### (b) A prism of heavy glass
<!-- q: open id="3614327e" marks="7" -->

(i) Why does a prism bend blue light more than red? (ii) A prism of 60° turns yellow light by at least 46°. Find the refractive index of its glass. (iii) A thin prism of 8.0° has $n = 1.50$. By how much does it turn a ray? (7 marks)

![A prism with 60 degrees at the top turns a ray by 46 degrees.](../../physics/images/p104-3-prism.svg)

<details><summary>Solution</summary>

**(i)** Blue light is **slower** in glass (1 mark), so the glass has a **bigger refractive index** for it (1 mark).

**(ii)** $A = 60°$, $D = 46°$, $n = ?$.

$$\begin{aligned}
n &= \frac{\sin\frac{A + D}{2}}{\sin\frac A2} &&\text{put the values in} \\
&= \frac{\sin\frac{60° + 46°}{2}}{\sin\frac{60°}{2}} &&\text{work out the angle on top} \\
&= \frac{\sin 53°}{\sin\frac{60°}{2}} &&\text{work out the angle below} \\
&= \frac{\sin 53°}{\sin 30°} &&\text{find sin 53°} \\
&= \frac{0.7986}{\sin 30°} &&\text{find sin 30°} \\
&= \frac{0.7986}{0.5} &&\text{divide} \\
&= \mathbf{1.60}
\end{aligned}$$

This earns (3 marks).

**(iii)** $n = 1.50$, $A = 8.0°$, $D = ?$.

$$\begin{aligned}
D &= (n - 1)A &&\text{put the values in} \\
&= (1.50 - 1) \times 8.0° &&\text{subtract in the bracket} \\
&= 0.5 \times 8.0° &&\text{multiply} \\
&= \mathbf{4.0°}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/23-wave-optics|Wave Optics]].

</details>

## About this mock exam

We hold no past paper for LAG-PHY 104, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/waves_104_mocks.py`.
