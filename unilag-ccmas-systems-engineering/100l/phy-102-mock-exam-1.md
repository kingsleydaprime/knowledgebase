---
id: 4fa8ea3d-a6b0-4209-ad5c-2bd06d465e76
kind: exam
minutes: 120
choose: 4
---

# PHY 102 Mock Exam 1

This mock covers all of PHY 102: heat, temperature and its scales; the gas laws; the kinetic theory; thermal conductivity; the zeroth, first and second laws of thermodynamics, with heat engines and entropy; elasticity; pressure, buoyancy and Archimedes' principle; Bernoulli's equation; surface tension; and viscosity. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², 0 °C = 273 K, $R = 8.31$ J/mol K, Boltzmann's constant $k = 1.38 \times 10^{-23}$ J/K, pressure of the air $1.01 \times 10^5$ Pa. For water: density 1000 kg/m³, $c = 4200$ J/kg K, $L_f = 336\,000$ J/kg, $L_v = 2\,260\,000$ J/kg, $\gamma = 0.072$ N/m, $\eta = 1.0 \times 10^{-3}$ Pa s.

## Question 1

### (a) A gas in a bottle tells the temperature
<!-- q: open id="9f595efc" marks="7" -->

(i) What is a thermometric property? Give two examples. (ii) The gas in a closed bottle has a pressure of 80 kPa in melting ice and 109 kPa in steam. In a room its pressure is 87.25 kPa. Find the temperature of the room in °C, in K and in °F. (7 marks)

<details><summary>Solution</summary>

**(i)** A property of a substance that **changes in a regular way with temperature** (1 mark). Any two (1 mark): the length of a liquid column, the pressure of a gas, the resistance of a wire, the voltage of a thermocouple.

**(ii)**

$$\begin{aligned}
\theta &= \frac{X_\theta - X_0}{X_{100} - X_0} \times 100 &&\text{put the pressures in} \\
&= \frac{87.25 - 80}{109 - 80} \times 100 &&\text{work it out} \\
&= \mathbf{25 °C}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
T &= \theta + 273 &&\text{put θ in} \\
&= \mathbf{298 \text{ K}}
\end{aligned}$$

$$\begin{aligned}
F &= \frac95\,\theta + 32 &&\text{put θ in} \\
&= \mathbf{77 °F}
\end{aligned}$$

One mark each (2 marks).

**Revise:** [[physics/04-heat-and-temperature|Heat and Temperature]].

</details>

### (b) A bubble from the bottom of a lake
<!-- q: open id="ede497ea" marks="8" -->

(i) State Boyle's law and Charles's law. (ii) A bubble has a volume of 2.0 cm³ at the bottom of a lake, where the pressure is 300 kPa and the temperature is 7 °C. Find its volume just below the surface, where the pressure is 100 kPa and the temperature is 27 °C. (8 marks)

![A small bubble at the bottom of a lake, and a bigger one near the top.](../../physics/images/p102-1-bubble.svg)

<details><summary>Solution</summary>

**(i)** Boyle: at a constant temperature, the volume of a fixed mass of gas is **inversely proportional to its pressure** (2 marks). Charles: at a constant pressure, the volume of a fixed mass of gas is **directly proportional to its kelvin temperature** (2 marks).

**(ii)** $T_1 = 280$ K, and $T_2 = 300$ K (1 mark).

$$\begin{aligned}
\frac{p_1V_1}{T_1} &= \frac{p_2V_2}{T_2} &&\text{multiply both sides by T₂, and divide by p₂} \\
V_2 &= \frac{p_1V_1T_2}{T_1p_2} &&\text{put the values in} \\
&= \frac{300 \times 2.0 \times 300}{280 \times 100} &&\text{work it out} \\
&= \mathbf{6.43 \text{ cm}^3}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/05-the-gas-laws|The Gas Laws]].

</details>

## Question 2

### (a) The gas in a cold drink
<!-- q: open id="92271e1e" marks="7" -->

(i) State three assumptions of the kinetic theory of gases. (ii) Find the rms speed of carbon dioxide at 27 °C. ($M = 0.044$ kg/mol.) (iii) At what temperature does it move twice as fast? (7 marks)

<details><summary>Solution</summary>

**(i)** Any three (3 marks): very many molecules move at random; the molecules take up almost no room; they don't pull or push one another except in collisions; collisions are perfectly elastic; collisions take almost no time.

**(ii)**

$$\begin{aligned}
c_{\text{rms}} &= \sqrt{\frac{3RT}{M}} &&\text{put the values in} \\
&= \sqrt{\frac{3 \times 8.31 \times 300}{0.044}} &&\text{work it out} \\
&= \mathbf{412 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $T$ goes with the square of the speed: $4 \times 300 = \mathbf{1200}$ **K** (1 mark).

**Revise:** [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]].

</details>

### (b) A wall with plaster
<!-- q: open id="7833fb53" marks="8" -->

(i) Define thermal conductivity. (ii) A wall of area 10 m² has 0.15 m of brick ($k = 0.60$ W/m K) and 0.020 m of plaster ($k = 0.16$ W/m K). Its faces are at 34 °C and 22 °C. Find the heat that passes each second, and in one hour. (8 marks)

<details><summary>Solution</summary>

**(i)** The heat that flows **each second through each square metre**, for a temperature gradient of **1 °C per metre** (2 marks).

**(ii)**

$$\begin{aligned}
R_1 &= \frac{L}{kA} &&\text{put the brick in} \\
&= \frac{0.15}{0.60 \times 10} &&\text{divide} \\
&= 0.025 \text{ K/W}
\end{aligned}$$

$$\begin{aligned}
R_2 &= \frac{L}{kA} &&\text{put the plaster in} \\
&= \frac{0.020}{0.16 \times 10} &&\text{divide} \\
&= 0.0125 \text{ K/W}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\frac Qt &= \frac{\theta_1 - \theta_2}{R_1 + R_2} &&\text{put the values in} \\
&= \frac{34 - 22}{0.0375} &&\text{divide} \\
&= \mathbf{320 \text{ W}}
\end{aligned}$$

This earns (2 marks). In one hour: $320 \times 3600 = \mathbf{1.15 \times 10^6}$ **J** (2 marks).

**Revise:** [[physics/07-thermal-conductivity|Thermal Conductivity]].

</details>

## Question 3

### (a) A gas in three steps
<!-- q: open id="47305f61" marks="8" -->

(i) State the first law of thermodynamics. (ii) A gas takes in 2100 J at a constant pressure of $1.2 \times 10^5$ Pa and expands from 3.0 to 8.0 litres. Find its work and its change in internal energy. (iii) It then loses 900 J at a constant volume. Find its work and its change in internal energy. (8 marks)

<details><summary>Solution</summary>

**(i)** The change in the internal energy of a system is the **heat put into it minus the work it does**: $\Delta U = Q - W$ (2 marks).

**(ii)**

$$\begin{aligned}
W &= p\,\Delta V &&\text{put the values in, in Pa and m³} \\
&= 1.2 \times 10^5 \times 5.0 \times 10^{-3} &&\text{multiply} \\
&= \mathbf{600 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
\Delta U &= Q - W &&\text{put the values in} \\
&= 2100 - 600 &&\text{subtract} \\
&= \mathbf{1500 \text{ J}}
\end{aligned}$$

This earns (4 marks).

**(iii)** The volume stays the same, so $W = \mathbf{0}$ (1 mark), and $\Delta U = Q = \mathbf{-900}$ **J** (1 mark).

**Revise:** [[physics/08-the-laws-of-thermodynamics-a-first-look|The Laws of Thermodynamics 1]].

</details>

### (b) An engine and its limit
<!-- q: open id="2f0eb372" marks="7" -->

(i) State the second law of thermodynamics in any one form. (ii) An engine works between 227 °C and 27 °C. Find its highest possible efficiency. (iii) Its real efficiency is 30%. It takes in 8000 J in each cycle. Find its work and the heat it throws away. (7 marks)

<details><summary>Solution</summary>

**(i)** For example: heat can't flow **by itself** from a **colder** body to a **hotter** one (2 marks).

**(ii)**

$$\begin{aligned}
\eta_{\max} &= 1 - \frac{T_c}{T_h} &&\text{put the kelvin temperatures in} \\
&= 1 - \frac{300}{500} &&\text{work it out} \\
&= \mathbf{0.40}
\end{aligned}$$

This earns (2 marks): 40%.

**(iii)**

$$\begin{aligned}
W &= \eta Q_h &&\text{put the values in} \\
&= 0.30 \times 8000 &&\text{multiply} \\
&= \mathbf{2400 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
Q_c &= Q_h - W &&\text{put the values in} \\
&= 8000 - 2400 &&\text{subtract} \\
&= \mathbf{5600 \text{ J}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/28-heat-engines-and-entropy|The Laws of Thermodynamics 2]].

</details>

## Question 4

### (a) A wire that holds a lamp
<!-- q: open id="bb755f64" marks="8" -->

(i) Define Young's modulus. (ii) A steel wire is 2.5 m long, with an area of $5.0 \times 10^{-7}$ m². It holds a street lamp of 60 N. Take $E = 2.0 \times 10^{11}$ Pa. Find the stress, the strain, the extension and the energy stored in the wire. (8 marks)

<details><summary>Solution</summary>

**(i)** The ratio of **tensile stress to tensile strain**, below the elastic limit (2 marks).

**(ii)**

$$\begin{aligned}
\sigma &= \frac FA &&\text{put the values in} \\
&= \frac{60}{5.0 \times 10^{-7}} &&\text{divide} \\
&= \mathbf{1.2 \times 10^8 \text{ Pa}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\varepsilon &= \frac\sigma E &&\text{put the values in} \\
&= \frac{1.2 \times 10^8}{2.0 \times 10^{11}} &&\text{divide} \\
&= \mathbf{6.0 \times 10^{-4}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
e &= \varepsilon L &&\text{put the values in} \\
&= 6.0 \times 10^{-4} \times 2.5 &&\text{multiply} \\
&= \mathbf{1.5 \times 10^{-3} \text{ m}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
W &= \frac12Fe &&\text{put the values in} \\
&= \frac12 \times 60 \times 1.5 \times 10^{-3} &&\text{multiply} \\
&= \mathbf{0.045 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/29-elasticity|Elasticity]].

</details>

### (b) A press for palm fruit
<!-- q: open id="90ac645b" marks="7" -->

(i) State Pascal's principle. (ii) In a hydraulic press the small piston has an area of 0.0015 m² and the big one 0.045 m². The big piston must push with 12 000 N. Find the force on the small one. (iii) The big piston moves 2.0 cm. How far does the small one move? (7 marks)

<details><summary>Solution</summary>

**(i)** Extra pressure on a **closed liquid** is passed on, **unchanged**, to every part of it and to the walls (2 marks).

**(ii)**

$$\begin{aligned}
F_1 &= F_2 \times \frac{A_1}{A_2} &&\text{put the values in} \\
&= 12\,000 \times \frac{0.0015}{0.045} &&\text{work it out} \\
&= \mathbf{400 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**(iii)** The same volume moves on both sides, and the areas are in the ratio 30, so $30 \times 2.0 = \mathbf{60}$ **cm** (2 marks).

**Revise:** [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].

</details>

## Question 5

### (a) A stone in two liquids
<!-- q: open id="9256f40c" marks="8" -->

(i) State Archimedes' principle. (ii) A stone weighs 12.0 N in the air and 7.5 N in water. Find its density. (iii) It weighs 8.4 N in an oil. Find the density of the oil. (8 marks)

<details><summary>Solution</summary>

**(i)** When a body is **wholly or partly** in a fluid, the upthrust on it equals the **weight of the fluid that it displaces** (2 marks).

**(ii)** The upthrust is $12.0 - 7.5 = 4.5$ N (1 mark).

$$\begin{aligned}
\rho &= \frac WU \times \rho_w &&\text{put the values in} \\
&= \frac{12.0}{4.5} \times 1000 &&\text{work it out} \\
&= \mathbf{2670 \text{ kg/m}^3}
\end{aligned}$$

This earns (2 marks).

**(iii)** Now the upthrust is $12.0 - 8.4 = 3.6$ N (1 mark).

$$\begin{aligned}
\rho_o &= \frac{U_o}{U_w} \times \rho_w &&\text{put the values in} \\
&= \frac{3.6}{4.5} \times 1000 &&\text{work it out} \\
&= \mathbf{800 \text{ kg/m}^3}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/10-buoyancy-and-archimedes-principle|Buoyancy and Archimedes' Principle]].

</details>

### (b) A pipe that gets narrow
<!-- q: open id="ba1d8368" marks="7" -->

(i) State Bernoulli's equation, and say what each part means. (ii) Water flows at 3.0 m/s in a level pipe with an area of 12 cm². The pressure is $1.80 \times 10^5$ Pa. The pipe narrows to 4.0 cm². Find the speed and the pressure there. (7 marks)

<details><summary>Solution</summary>

**(i)** $p + \frac12\rho v^2 + \rho gh$ is constant along a streamline (1 mark): the **pressure energy**, the **kinetic energy** and the **potential energy** of each cubic metre (1 mark).

**(ii)**

$$\begin{aligned}
v_2 &= v_1 \times \frac{A_1}{A_2} &&\text{put the values in} \\
&= 3.0 \times \frac{12}{4.0} &&\text{work it out} \\
&= \mathbf{9.0 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
p_2 &= p_1 + \frac12\rho(v_1^2 - v_2^2) &&\text{put the values in} \\
&= 180\,000 + 500 \times (9 - 81) &&\text{work it out} \\
&= \mathbf{144\,000 \text{ Pa}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].

</details>

## Question 6

### (a) Water in a thin tube
<!-- q: open id="149f19ea" marks="7" -->

(i) What is the difference between cohesion and adhesion? (ii) A clean glass tube has a radius of 0.30 mm. How high does water rise in it? (Take $\theta = 0°$.) (iii) Why does mercury go down in the same tube? (7 marks)

<details><summary>Solution</summary>

**(i)** Cohesion is the attraction between molecules of the **same** substance, and adhesion is the attraction between molecules of **different** substances (2 marks).

**(ii)**

$$\begin{aligned}
h &= \frac{2\gamma\cos\theta}{\rho gr} &&\text{put the values in} \\
&= \frac{2 \times 0.072 \times 1}{1000 \times 9.8 \times 0.30 \times 10^{-3}} &&\text{work it out} \\
&= \mathbf{0.049 \text{ m}}
\end{aligned}$$

This earns (3 marks): 4.9 cm.

**(iii)** In mercury **cohesion is stronger** than adhesion to glass (1 mark). Its contact angle is above 90°, so $\cos\theta$ is negative and $h$ too (1 mark).

**Revise:** [[physics/12-surface-tension-and-capillarity|Surface Tension and Capillarity]].

</details>

### (b) A plate on oil
<!-- q: open id="1a19f680" marks="8" -->

(i) Define viscosity, and say what heat does to the viscosity of oil. (ii) A plate of 0.040 m² slides at 0.25 m/s on a film of oil 1.0 mm thick. The oil has $\eta = 0.30$ Pa s. Find the force. (iii) Water flows at 0.15 m/s in a pipe 2.0 cm across. Find its Reynolds number, and say what kind of flow you expect. (8 marks)

<details><summary>Solution</summary>

**(i)** The **resistance of a fluid to flow**, caused by friction between its layers (1 mark). Heat makes it **smaller** (1 mark).

**(ii)**

$$\begin{aligned}
F &= \eta A\,\frac vd &&\text{put the values in} \\
&= 0.30 \times 0.040 \times \frac{0.25}{0.0010} &&\text{work it out} \\
&= \mathbf{3.0 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**(iii)**

$$\begin{aligned}
Re &= \frac{\rho vd}{\eta} &&\text{put the values in} \\
&= \frac{1000 \times 0.15 \times 0.020}{1.0 \times 10^{-3}} &&\text{work it out} \\
&= \mathbf{3000}
\end{aligned}$$

This earns (2 marks). It lies between 2000 and 4000, so the flow may be **either** smooth or turbulent (1 mark).

**Revise:** [[physics/30-viscosity|Viscosity]].

</details>

## About this mock exam

We hold no past paper for PHY 102, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_102_mocks.py`.
